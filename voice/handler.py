"""The turn handler: the voice agent's one path into the session core.

What was heard may hold background speech around the cook's command, or no command at all
(decision 019). The last of its sentences or clauses that the rules accept goes to `respond` once, so a
spoken command and a typed one behave the same, and its reply comes back to be spoken. With no
command in it, `respond` isn't called and nothing is said.
"""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol

from cooking.commands import is_command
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


# Speech-to-text joins background speech and a command with a full stop or a comma alike.
_CLAUSE_END = re.compile(r"(?<=[.!?,;])\s+")


def command_in(transcript: str, recipe: Recipe) -> str | None:
    """The last sentence or clause of `transcript` that the rules take as a command, if any."""
    return next((c for c in reversed(_CLAUSE_END.split(transcript.strip())) if is_command(c, recipe)), None)


def handle(session: Session, transcript: str, *, now_ns: int, respond: Respond = core_respond) -> Reply | None:
    command = command_in(transcript, session.recipe)
    return None if command is None else respond(session, command, now_ns=now_ns)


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
