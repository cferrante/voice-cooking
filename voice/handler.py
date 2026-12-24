"""The turn handler: the voice agent's one path into the session core.

What was heard may hold background speech around the cook's words, or nothing for the assistant at
all. The last of its sentences or clauses that is a command goes to `respond` once (decision 019), so
a spoken command and a typed one behave the same, and its reply comes back to be spoken. With no
command in it, the last question goes instead (decision 028). With neither, `respond` isn't called
and nothing is said.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol

from cooking.commands import clauses, is_command, last_question
from cooking.commands import respond as core_respond
from cooking.recipe import Recipe
from cooking.session import Reply, Session
from voice.interfaces import Synthesizer, Transcriber


class Respond(Protocol):
    """`respond`'s shape, so a test can pass a stand-in."""

    def __call__(self, session: Session, said: str, *, now_ns: int) -> Reply: ...


@dataclass(frozen=True)
class VoiceTurn:
    transcript: str
    reply: Reply
    audio: Iterator[bytes]  # the reply spoken, at the synthesizer's sample rate


def command_in(transcript: str, recipe: Recipe) -> str | None:
    """The last sentence or clause of `transcript` that the rules take as a command, if any."""
    return next((c for c in reversed(clauses(transcript)) if is_command(c, recipe)), None)


def handle(session: Session, transcript: str, *, now_ns: int, respond: Respond = core_respond) -> Reply | None:
    said = command_in(transcript, session.recipe) or last_question(transcript, session.recipe)
    return None if said is None else respond(session, said, now_ns=now_ns)


def voice_turn(
    session: Session,
    pcm: bytes,
    transcriber: Transcriber,
    synthesizer: Synthesizer,
    *,
    now_ns: int,
    respond: Respond = core_respond,
) -> VoiceTurn | None:
    transcript = transcriber.transcribe(pcm)
    reply = handle(session, transcript, now_ns=now_ns, respond=respond)
    if reply is None:
        return None
    return VoiceTurn(transcript, reply, synthesizer.synthesize(reply.text))
