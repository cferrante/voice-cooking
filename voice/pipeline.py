"""The Pipecat pipeline and its glue (decision 016): the only module that imports Pipecat
(decision 017). It turns the page's wire format into Pipecat frames and back, and drives one
`Conversation` per page.

Silero voice detection marks each utterance; the conversation answers it on its own worker
thread, as speech to text and text to speech block. When what was heard holds a command, any
reply still being made or played stops first (decision 019): it is closed, Pipecat drops the
audio it holds, and the page drops what it holds. Speech with no command stops nothing: the reply
to a question waits until the one playing ends, and only the newest waits (decision 028).

While timers run, a task waits for whichever ends next and has it spoken, stopping any reply as a
command would (decision 025). An end that comes while another is being announced waits for that one,
and only a command cuts an announcement short; one that comes while someone is speaking waits until
they finish, or their own command would cut it short (decision 043). The task ends with the page.
"""

import asyncio
import itertools
from collections.abc import Awaitable, Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from loguru import logger
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams, VADState
from pipecat.frames.frames import (
    Frame,
    InputAudioRawFrame,
    InputTransportMessageFrame,
    OutputAudioRawFrame,
    OutputTransportMessageFrame,
    OutputTransportMessageUrgentFrame,
    StartFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.audio.vad_processor import VADProcessor
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.serializers.base_serializer import FrameSerializer
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams, FastAPIWebsocketTransport
from pipecat.workers.runner import WorkerRunner

from voice import timer_watch, utterance, wire
from voice.conversation import Conversation, Event, Heard, Said, Speak
from voice.microphone import (
    MESSAGE_NAMES,
    OWN_VOICE,
    OWN_VOICE_SHARE,
    START_S,
    VOLUME_LIMIT,
    Microphone,
    Notice,
    OwnVoice,
    Reading,
)

SPEECH_HOLDS_NS = 5_000_000_000  # the longest a timer's end waits for speech: a television's may never stop
READINGS_PER_LEVEL = 3  # the page is sent every third level: one each 96 ms


class WireSerializer(FrameSerializer):
    """Frames to and from the page's wire format (`voice.wire`)."""

    async def serialize(self, frame: Frame) -> str | bytes | None:
        if isinstance(frame, OutputAudioRawFrame):
            return frame.audio
        if isinstance(frame, OutputTransportMessageFrame | OutputTransportMessageUrgentFrame):
            fields = dict(frame.message)
            return wire.encode(fields.pop("type"), **fields)
        return None

    async def deserialize(self, data: str | bytes) -> Frame | None:
        try:
            message = wire.decode(data)
        except wire.WireError as problem:
            logger.warning(f"refused a message from the page: {problem}")
            return None
        if isinstance(message, wire.Audio):
            return InputAudioRawFrame(audio=message.pcm, sample_rate=wire.SAMPLE_RATE, num_channels=wire.CHANNELS)
        return InputTransportMessageFrame(message={"type": message.type, **message.fields})


def to_page(message_type: str, /, **fields: Any) -> OutputTransportMessageUrgentFrame:
    return OutputTransportMessageUrgentFrame(message={"type": message_type, **fields})


class Detector(SileroVADAnalyzer):
    """Pipecat's speech detector, which also tells what it made of each 32 ms of sound. It decides
    as before: the overrides only look. Two of them are private to Pipecat, so an
    update may change them; tests/test_voice_detector.py would then fail.

    `tell` is called on the detector's own thread."""

    def __init__(self, tell: Callable[[Reading], None]) -> None:
        super().__init__(params=VADParams(start_secs=START_S, stop_secs=utterance.SILENCE_S, min_volume=VOLUME_LIMIT))
        self._tell = tell
        self._speech = False
        self._measured: list[tuple[bool, float, bool]] = []

    def voice_confidence(self, buffer: bytes) -> float:
        confidence = super().voice_confidence(buffer)
        self._speech = bool(confidence >= self.params.confidence)
        return confidence

    def _get_smoothed_volume(self, audio: bytes) -> float:
        level = super()._get_smoothed_volume(audio)
        self._measured.append((self._speech, level, not any(audio)))
        return level

    def _run_analyzer(self, buffer: bytes) -> VADState:
        state = super()._run_analyzer(buffer)
        hearing = state in (VADState.SPEAKING, VADState.STOPPING)
        for speech, level, silent in self._measured:
            self._tell(
                Reading(speech=speech, level=level, silent=silent, hearing=hearing, limit=self.params.min_volume)
            )
        self._measured.clear()
        return state


class MicrophoneWatch:
    """Tells the page the microphone's level, and when the cook isn't heard (decision 029).

    It runs as a task of its own: the processor waits while speech is turned into text, and a level
    sent in line with the audio would wait too, then arrive in a burst."""

    def __init__(self, send: Callable[[Frame], Awaitable[None]], playing: Callable[[], bool]) -> None:
        self._send, self._playing = send, playing
        self._rules = Microphone()
        self._readings: asyncio.Queue[Reading] = asyncio.Queue()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._showing = ""  # the message on the page, for the log
        self._own_voice: OwnVoice | None = None  # with the box for earphones ticked, once a reply is heard

    def tell(self, reading: Reading) -> None:
        """Takes a reading from the detector's thread; one from before `run` is dropped."""
        if self._loop is not None:
            self._loop.call_soon_threadsafe(self._readings.put_nowait, reading)

    def reply_heard(self, *, earphones: bool, echo_cancellation: bool) -> None:
        """The page has begun to play the session's first reply. Only the page knows when: what is sent
        to it is heard a little later. `earphones` is its box, and `echo_cancellation` what the browser
        says it does."""
        logger.info(f"session: echo cancellation {'on' if echo_cancellation else 'off'}")
        if earphones:
            self._own_voice = OwnVoice()

    async def run(self) -> None:
        """Sends what each reading calls for, until cancelled."""
        self._loop = asyncio.get_running_loop()
        failed = False
        for count in itertools.count():
            reading = await self._readings.get()
            try:
                await self._follow(reading, with_level=count % READINGS_PER_LEVEL == 0)
            except Exception:  # whatever it is, the next level is still worth sending
                if not failed:  # logged once: it could come with every level, 10 times a second
                    logger.exception("microphone: a level or message couldn't be sent")
                failed = True

    async def _follow(self, reading: Reading, *, with_level: bool) -> None:
        if with_level:
            await self._send(to_page("level", level=round(reading.level, 3), limit=reading.limit))
        if self._own_voice is not None and (first := self._own_voice.read(reading, playing=self._playing())):
            if first.share is None:
                logger.info("first reply: too short to judge")
            else:
                logger.info(f"first reply: {first.share:.0%} taken for speech, warning at {OWN_VOICE_SHARE:.0%}")
            if first.own_voice:
                await self._send(to_page("own_voice", text=OWN_VOICE))
        for event in self._rules.read(reading, playing=self._playing()):
            if isinstance(event, Notice):
                change, name = "shown" if event.text else "cleared", MESSAGE_NAMES[event.text or self._showing]
                self._showing = event.text
                await self._send(to_page("microphone", text=event.text))
                logger.info(f"microphone: message {change}, {name}, level {reading.level:.2f}")
            else:
                heard = "heard" if event.heard else "not heard"
                logger.info(f"microphone: speech {heard}, highest level {event.peak:.2f}, limit {reading.limit:.2f}")


class CookingProcessor(FrameProcessor):
    """Feeds the cook's audio and voice detection to the conversation and sends what it yields."""

    def __init__(self, conversation: Conversation, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        super().__init__()
        self._sleep = sleep
        self._talk = conversation
        self._thread = ThreadPoolExecutor(max_workers=1, thread_name_prefix="conversation")
        self._reply: asyncio.Task[None] | None = None
        self._waiting: asyncio.Task[None] | None = None  # a question's turn, until its reply starts
        self._playing_until = 0  # when the audio sent so far ends, on the conversation's clock
        self._timer: asyncio.Task[None] | None = None  # waits for the next timer's end
        self._announcing: asyncio.Task[None] | None = None  # the turn that is making an announcement
        self._announced_until = 0  # when the announcement sent so far ends, on the conversation's clock
        conversation.announcing = self.announcing
        self._speaking = False  # someone is speaking, as the voice detection hears it
        self._claiming = asyncio.Lock()  # held while one turn stops the reply playing and takes its place
        self._turns: set[asyncio.Task[None]] = set()  # every turn under way, answered or not yet
        self.microphone = MicrophoneWatch(lambda frame: self.push_frame(frame), self.playing)
        self._watching: asyncio.Task[None] | None = None  # sends the microphone's level and messages

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InputAudioRawFrame):
            await self._on_thread(self._talk.audio, frame.audio)
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            await self.speech_started()
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            await self.speech_stopped()
        elif isinstance(frame, InputTransportMessageFrame):
            await self._told(frame.message)
        else:
            await self.push_frame(frame, direction)
            if isinstance(frame, StartFrame):
                self._watching = asyncio.create_task(self.microphone.run())
                self._reply = asyncio.create_task(self._send(self._talk.greeting()))

    async def _told(self, message: dict[str, Any]) -> None:
        """Takes a control message from the page."""
        if message.get("type") == "ping":
            await self.push_frame(to_page("pong", t=message.get("t")))
        elif message.get("type") == "reply_heard":
            earphones, echo_cancellation = message.get("earphones"), message.get("echo_cancellation")
            if isinstance(earphones, bool) and isinstance(echo_cancellation, bool):
                self.microphone.reply_heard(earphones=earphones, echo_cancellation=echo_cancellation)
            else:
                logger.warning("refused a message from the page: reply_heard needs two booleans")

    async def speech_started(self) -> None:
        self._speaking = True
        await self._on_thread(self._talk.speech_started)
        await self.push_frame(to_page("speech_started"))

    async def speech_stopped(self) -> None:
        # Detection reports the end after the silence that marks it, so the wait is timed from when
        # the speech itself ended.
        ended = self._talk.clock_ns() - int(utterance.SILENCE_S * 1e9)
        self._start_turn(await self._on_thread(self._talk.speech_stopped, ended), ended)
        self._speaking = False

    def playing(self) -> bool:
        """Whether a reply is being made or played."""
        making = self._reply is not None and not self._reply.done()
        return making or self._playing_until > self._talk.clock_ns()

    def announcing(self) -> bool:
        """Whether a timer's end is being made or played."""
        return self._announcing is not None or self._announced_until > self._talk.clock_ns()

    async def _on_thread(self, call: Any, *args: Any) -> Any:
        """Runs on the conversation's one thread, after whatever it is doing."""
        return await asyncio.get_running_loop().run_in_executor(self._thread, call, *args)

    def _start_turn(self, events: Any, ended_ns: int | None = None) -> asyncio.Task[None]:
        """Answers the cook, who stopped speaking at `ended_ns`, or tells a timer's end, in the
        background; kept until done so cleanup can wait for it."""
        turn = asyncio.create_task(self._send(events, ended_ns))
        self._turns.add(turn)
        turn.add_done_callback(self._turns.discard)
        return turn

    async def _send(self, events: Any, ended_ns: int | None = None) -> None:
        try:
            while (event := await self._on_thread(next, events, None)) is not None:
                if isinstance(event, Heard) and event.interrupts:
                    async with self._claiming:
                        reason = "a command was heard" if event.kind == "command" else "a timer ended"
                        if event.kind == "command" and ended_ns is not None:
                            reason += f", {(self._talk.clock_ns() - ended_ns) / 1e9:.2f} s after it ended"
                        await self._interrupt(reason)  # before this reply, so only the earlier one stops
                        self._reply = asyncio.current_task()
                        self._announcing = self._reply if event.announces else None
                if isinstance(event, Heard) and event.waits:
                    # Claimed before anything else runs, so whatever interrupts from here on finds it.
                    earlier, self._waiting = self._waiting, asyncio.current_task()
                    await self._cancel(earlier)
                await self._push_event(event)
                if isinstance(event, Heard) and event.waits:
                    await self._wait_for_silence()
        except asyncio.CancelledError:
            await self._on_thread(events.close)  # logs the turn the cook cut short
            raise
        finally:
            if self._announcing is asyncio.current_task():
                self._announcing = None

    async def _wait_for_silence(self) -> None:
        """Holds a question's turn until no reply is being made or played, then makes it the reply. A
        timer's end that is due goes first, and drops it (decision 043)."""
        while True:
            ends = await self._on_thread(self._talk.timer_ends_ns)
            if self._reply is not None and not self._reply.done():
                await asyncio.wait({self._reply})
            elif (left := self._playing_until - self._talk.clock_ns()) > 0:
                await self._sleep(left / 1e9)
            elif ends is not None and ends <= self._talk.clock_ns():
                await asyncio.sleep(0.01)
            else:
                break
        self._waiting, self._reply = None, asyncio.current_task()

    async def _push_event(self, event: Event) -> None:
        if isinstance(event, Heard):
            await self.push_frame(to_page("heard", text=event.text, kind=event.kind))
        elif isinstance(event, Said):
            self._announcing = asyncio.current_task() if event.announces else None
            view = await self._on_thread(self._talk.view)  # the step page's view (step 003, AC 8)
            await self.push_frame(to_page("reply", text=event.text, **view))
            await self._watch_timer()
        elif isinstance(event, Speak):
            length = len(event.pcm) // wire.SAMPLE_BYTES * 1_000_000_000 // event.sample_rate
            self._playing_until = max(self._playing_until, self._talk.clock_ns()) + length
            if self._announcing is not None:
                self._announced_until = self._playing_until
            frame = OutputAudioRawFrame(audio=event.pcm, sample_rate=event.sample_rate, num_channels=1)
            await self.push_frame(frame)

    async def _watch_timer(self) -> None:
        """Waits again for the next timer's end, which this turn may have changed."""
        if self._timer is not None:
            self._timer.cancel()
        self._timer = asyncio.create_task(self._watch())

    async def _watch(self) -> None:
        """Announces each timer's end as it comes, until none is left. It speaks nothing itself, so a
        command that stops an announcement doesn't stop the watch."""
        while (ends := await self._on_thread(self._talk.timer_ends_ns)) is not None:
            await timer_watch.announce_at_end(ends, self._talk.clock_ns, self._announce, self._sleep)

    async def _announce(self) -> None:
        """Has the earliest end told, once no other is being announced and nobody is speaking."""
        ends = await self._on_thread(self._talk.timer_ends_ns)
        if ends is None:
            return
        waited = False
        while self.announcing() or (self._speaking and self._talk.clock_ns() < ends + SPEECH_HOLDS_NS):
            left = self._announced_until - self._talk.clock_ns()
            waited = waited or self.announcing()
            await (self._sleep(left / 1e9) if left > 0 else asyncio.sleep(0.01))  # else nothing tells how long
        async with self._claiming:
            # The cook's turn may have told this end, or be about to: then no reply is stopped for it.
            ends = await self._on_thread(self._talk.timer_ends_ns)
            if ends is None or ends > self._talk.clock_ns() or self.announcing():
                return  # the watch looks again
            if waited:  # the page may still be playing the last of the other one, so it isn't told to stop
                waiting, self._waiting = self._waiting, None
                await self._cancel(waiting)
            if not waited or self.playing():
                await self._interrupt("a timer ended")
            self._announcing = self._reply = self._start_turn(self._talk.timer_end())

    async def _interrupt(self, reason: str) -> None:
        """Stops the reply being made, if any, and the audio of any reply still playing."""
        playing = self.playing()
        waiting, self._waiting = self._waiting, None
        await self._cancel(waiting)  # first, or the reply's end would start it
        await self._cancel(self._reply)
        self._playing_until = self._announced_until = 0
        self._announcing = None
        await self.broadcast_interruption()  # Pipecat drops the reply audio it holds
        await self.push_frame(to_page("stop"))  # and the page drops what it holds
        if playing:  # a command said in silence stops nothing, and its time would mislead
            logger.info(f"reply stopped: {reason}")

    @staticmethod
    async def _cancel(task: asyncio.Task[None] | None) -> None:
        """Cancels another turn, if it is under way, and waits until it has closed, which logs it."""
        if task is None or task.done() or task is asyncio.current_task():
            return
        task.cancel()
        await asyncio.wait({task})  # unlike awaiting it, lets this turn be cancelled meanwhile

    async def cleanup(self) -> None:
        tasks = {task for task in (self._reply, self._timer, self._watching, *self._turns) if task is not None}
        for task in tasks:
            task.cancel()
        # Each finishes before the thread shuts: a reply cut short closes on it, which logs its turn.
        await asyncio.gather(*tasks, return_exceptions=True)
        await super().cleanup()
        self._thread.shutdown(wait=False, cancel_futures=True)


async def run(websocket: Any, origins: list[str], conversation: Conversation) -> None:
    """Run one page's pipeline on an accepted FastAPI WebSocket until the page disconnects; typed
    `Any` so that this module imports no web framework (decision 017)."""
    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_in_sample_rate=wire.SAMPLE_RATE,
            audio_out_enabled=True,
            audio_out_sample_rate=wire.SAMPLE_RATE,
            serializer=WireSerializer(),
            allowed_origins=origins,
        ),
    )
    cooking = CookingProcessor(conversation)
    vad = VADProcessor(vad_analyzer=Detector(cooking.microphone.tell))
    worker = PipelineWorker(
        Pipeline([transport.input(), vad, cooking, transport.output()]),
        params=PipelineParams(audio_in_sample_rate=wire.SAMPLE_RATE, audio_out_sample_rate=wire.SAMPLE_RATE),
        enable_rtvi=False,
        idle_timeout_secs=None,
    )

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(_transport: Any, _websocket: Any) -> None:
        await worker.cancel(reason="the page disconnected")

    runner = WorkerRunner(handle_sigint=False)
    await runner.add_workers(worker)
    await runner.run()
