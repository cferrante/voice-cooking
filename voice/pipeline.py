"""The Pipecat pipeline and its glue (decision 016): the only module that imports Pipecat
(decision 017). It turns the page's wire format into Pipecat frames and back.

Row 002.4 runs the echo spike: Silero voice detection, then each utterance played back once,
with no speech models.
"""

import time
from typing import Any

from loguru import logger
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import (
    Frame,
    InputAudioRawFrame,
    InputTransportMessageFrame,
    OutputAudioRawFrame,
    OutputTransportMessageFrame,
    OutputTransportMessageUrgentFrame,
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

from voice import utterance, wire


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


def to_page(kind: str, **fields: Any) -> OutputTransportMessageUrgentFrame:
    return OutputTransportMessageUrgentFrame(message={"type": kind, **fields})


class EchoProcessor(FrameProcessor):
    """Plays each utterance back once (`voice.utterance`); answers a ping with a pong."""

    def __init__(self) -> None:
        super().__init__()
        self._echo = utterance.Utterance()

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, InputAudioRawFrame):
            self._echo.audio(frame.audio)
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            self._echo.speech_started()
            await self.push_frame(to_page("speech_started"))
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            stopped = time.perf_counter()
            utterance = self._echo.speech_stopped()
            if utterance:
                await self.push_frame(
                    OutputAudioRawFrame(audio=utterance, sample_rate=wire.SAMPLE_RATE, num_channels=wire.CHANNELS)
                )
                delay_ms = round((time.perf_counter() - stopped) * 1000, 1)
                seconds = round(len(utterance) / wire.MAX_AUDIO_BYTES, 2)
                logger.info(f"echo: {seconds} s played back, {delay_ms} ms after voice detection stopped")
                await self.push_frame(to_page("reply_started", seconds=seconds, delay_ms=delay_ms))
        elif isinstance(frame, InputTransportMessageFrame):
            if frame.message.get("type") == "ping":
                await self.push_frame(to_page("pong", t=frame.message.get("t")))
        else:
            await self.push_frame(frame, direction)


async def run_echo(websocket: Any, origins: list[str]) -> None:
    """Run the echo pipeline on an accepted FastAPI WebSocket until the page disconnects; typed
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
    vad = VADProcessor(vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=utterance.SILENCE_S)))
    worker = PipelineWorker(
        Pipeline([transport.input(), vad, EchoProcessor(), transport.output()]),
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
