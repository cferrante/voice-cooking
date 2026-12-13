"""The turn handler: the voice agent's one path into the session core.

A transcript goes to `respond` once, as a typed line does in text mode, so voice and text behave
the same; the reply text comes back to be spoken. A blank transcript (noise, a cough) is not a
turn: `respond` isn't called and nothing is said.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from cooking.commands import respond as core_respond
from cooking.session import Reply, Session
from voice.interfaces import Synthesizer, Transcriber

Respond = Callable[[Session, str], Reply]


@dataclass(frozen=True)
class VoiceTurn:
    transcript: str
    reply: Reply
    audio: Iterator[bytes]  # the reply spoken, at the synthesizer's sample rate


def handle(session: Session, transcript: str, respond: Respond = core_respond) -> Reply | None:
    if not transcript.strip():
        return None
    return respond(session, transcript)


def voice_turn(
    session: Session,
    pcm: bytes,
    transcriber: Transcriber,
    synthesizer: Synthesizer,
    respond: Respond = core_respond,
) -> VoiceTurn | None:
    transcript = transcriber.transcribe(pcm)
    reply = handle(session, transcript, respond)
    if reply is None:
        return None
    return VoiceTurn(transcript, reply, synthesizer.synthesize(reply.text))
