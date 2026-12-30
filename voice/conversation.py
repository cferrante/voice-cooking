"""One cook's conversation with the agent: a session, the speech interfaces and the turn log.
Pure: no Pipecat, no audio device; the pipeline drives it and sends what it yields to the page.

On connecting, the recipe's start is spoken, as text mode prints it, and isn't a turn. Each
utterance is then transcribed and logged as a voice turn; one that holds a command, or a question,
is answered through `respond` once (`voice.handler`) and spoken, and any other gets no reply
(decisions 019 and 028). The command is applied before anything is yielded, so a reply the cook cuts
short (the pipeline closes the generator) has still moved the session and is still logged. A reply
dropped before it is told is logged as empty.
"""

import time
from collections.abc import Callable, Generator, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal

from cooking.aloud import aloud
from cooking.recipe import SCRAMBLED_EGGS, Recipe
from cooking.session import UNANSWERED, End, Session
from cooking.timer import Timer
from cooking.turnlog import Turn
from voice.handler import handle
from voice.interfaces import Synthesizer, Transcriber
from voice.utterance import Utterance


@dataclass(frozen=True)
class Heard:
    text: str  # what was heard
    kind: Literal["command", "question", "other"]  # a question is one the assistant can't answer
    interrupts: bool = False  # its reply stops one playing: a command's, or a timer's end told first
    announces: bool = False  # a timer's end is told first

    @property
    def waits(self) -> bool:
        """Whether its reply is spoken only once the one playing ends (decision 028)."""
        return self.kind == "question" and not self.interrupts


@dataclass(frozen=True)
class Said:
    text: str  # the reply about to be spoken
    announces: bool = False  # it is a timer's end, which only a command may stop (decision 043)


@dataclass(frozen=True)
class Speak:
    pcm: bytes  # a chunk of the reply spoken, 16-bit mono
    sample_rate: int


Event = Heard | Said | Speak


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _shown(timer: Timer) -> dict[str, Any]:
    return {"name": timer.name, "step": timer.step, "sentence": timer.sentence}


class Conversation:
    def __init__(
        self,
        transcriber: Transcriber,
        synthesizer: Synthesizer,
        write_turn: Callable[[Turn], None],
        clock_ns: Callable[[], int] = time.perf_counter_ns,
        now: Callable[[], str] = _now,
        recipe: Recipe = SCRAMBLED_EGGS,
    ) -> None:
        self.session = Session(recipe)
        self._transcriber, self._synthesizer = transcriber, synthesizer
        self._write_turn, self._clock, self._now = write_turn, clock_ns, now
        self._names = recipe.names()  # what the cook may ask about
        self._utterance = Utterance()
        # Whether a timer's end is being heard, which only the pipeline knows; it replaces this.
        self.announcing: Callable[[], bool] = lambda: False
        self._claimed_ns = -1  # the cook's turn under way tells every end up to then, so nothing else does
        self._done: list[Timer] = []  # those announced and not started again since, for the page

    def greeting(self) -> Iterator[Event]:
        reply = self.session.start()
        yield Said(reply.text)
        yield from self._spoken(reply.text)

    def audio(self, pcm: bytes) -> None:
        self._utterance.audio(pcm)

    def speech_started(self) -> None:
        self._utterance.speech_started()

    def speech_stopped(self, ended_ns: int) -> Generator[Event]:
        """The turn for the utterance that ended at `ended_ns` (on `clock_ns`): nothing for silence
        or a blank transcript. `stt_us` times the transcribing alone; `reply_start_us` and
        `turn_us` are from `ended_ns`, so they are the cook's wait.

        The utterance is taken now, while the turn runs only when its events are read: the
        pipeline reads them later, and by then the cook may be speaking again."""
        return self._turn(self._utterance.speech_stopped(), ended_ns)

    def _turn(self, pcm: bytes, ended_ns: int) -> Generator[Event]:
        if not pcm:
            return
        hearing = self._clock()
        transcript = self._transcriber.transcribe(pcm, self._names)
        heard = self._clock()
        if not transcript.strip():
            return
        before = self.session.step
        announcing = self.announcing()
        reply = handle(self.session, transcript, now_ns=heard)
        started = {timer.name for timer in self.session.running(heard)}
        self._done = [timer for timer in self._done if timer.name not in started]
        matched = self._clock()
        first: int | None = None
        told = False
        kind: Literal["command", "question", "other"] = "other"
        if reply is not None:
            kind = "question" if reply.action in UNANSWERED else "command"
        # Timers that ended while the cook spoke are told first, as text mode does (decision 025). Each
        # leaves the session only as it is told, so one that this turn doesn't reach is told later.
        # Speech that isn't a command leaves them waiting for the announcement that is playing.
        ends_ns = self.session.next_end_ns()
        tells = ends_ns is not None and ends_ns <= heard and (kind == "command" or not announcing)
        if tells:
            self._claimed_ns = heard
        try:
            yield Heard(transcript, kind, interrupts=kind == "command" or tells, announces=tells)
            while tells and (done := self.session.timer_done(heard)) is not None:
                yield from self._end(done, before)
            if reply is None:
                return
            told = True
            yield Said(reply.text)
            for chunk in self._spoken(reply.text):
                if first is None:
                    first = self._clock()
                yield chunk
        finally:
            self._claimed_ns = -1
            ended = self._clock()
            self._write_turn(
                Turn(
                    time=self._now(),
                    recipe=self.session.recipe.title,
                    input=transcript,
                    action="unknown" if reply is None else reply.action,
                    reply=reply.text if reply is not None and told else "",
                    step_before=before,
                    step_after=self.session.step,
                    match_us=(matched - heard) // 1000,
                    turn_us=(ended - ended_ns) // 1000,
                    source="voice",
                    stt_us=(heard - hearing) // 1000,
                    reply_start_us=((first or ended) - ended_ns) // 1000,
                )
            )

    @property
    def clock_ns(self) -> Callable[[], int]:
        """The monotonic clock the timer runs on: the one its start was read from."""
        return self._clock

    def timer_ends_ns(self) -> int | None:
        """When the next timer ends, on `clock_ns`, leaving out any that the cook's turn is telling;
        None with no other timer."""
        return self.session.next_end_ns(self._claimed_ns)

    def timer_end(self) -> Generator[Event]:
        """The earliest timer's end, said and spoken, once it has come; nothing before, nor while the
        cook's turn is telling ends."""
        done = self.session.timer_done(self._clock()) if self._claimed_ns < 0 else None
        if done is not None:
            yield from self._end(done, self.session.step)

    def _end(self, done: End, step: int) -> Generator[Event]:
        """One timer's end. It isn't the cook's turn, so it is logged as a timer line, once, even when
        a command cuts it short. `step` is where the cook was."""
        # One started again while its end waited is shown only as it runs now.
        if all(timer.name != done.timer.name for timer in self.session.timers):
            self._done.append(done.timer)
        try:
            yield Said(done.text, announces=True)
            yield from self._spoken(done.text)
        finally:
            self._write_turn(
                Turn.timer_done(
                    time=self._now(),
                    recipe=self.session.recipe.title,
                    reply=done.text,
                    step=step,
                    timer_step=done.timer.step,
                )
            )

    def view(self) -> dict[str, Any]:
        """What the page shows: the recipe's name, the current step, every timer and the ingredients.
        The timers that run come first, the next to end before the others, then those that have ended.
        Time left is in milliseconds, not a clock time: the page counts from when it is told."""
        now = self._clock()
        timers = sorted(self.session.timers, key=lambda timer: (timer.ends_ns, timer.step))
        return {
            "recipe": self.session.recipe.title,
            "step": self.session.step,
            "total": self.session.total,
            "step_text": self.session.current(),
            "timers": [
                *({**_shown(timer), "left_ms": max(0, timer.ends_ns - now) // 1_000_000} for timer in timers),
                *({**_shown(timer), "done": True} for timer in self._done),
            ],
            "ingredients": [ingredient.line for ingredient in self.session.recipe.ingredients],
        }

    def _spoken(self, text: str) -> Iterator[Speak]:
        """`text` said aloud, its amounts in words; the page and the log are given `text` itself."""
        rate = self._synthesizer.sample_rate
        for pcm in self._synthesizer.synthesize(aloud(text)):
            yield Speak(pcm, rate)
