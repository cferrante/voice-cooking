"""The turn handler: a transcript in, `respond` called once, the reply text out; and a
voice turn through stand-in speech-to-text and text-to-speech, with no audio or model (AC 2)."""

from collections.abc import Iterator, Sequence

import pytest

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Reply, Session
from voice.handler import handle, voice_turn
from voice.interfaces import Synthesizer, Transcriber


class CountingRespond:
    """`respond`, counting its calls."""

    def __init__(self) -> None:
        self.calls: list[str] = []

    def __call__(self, session: Session, said: str, *, now_ns: int) -> Reply:
        self.calls.append(said)
        return respond(session, said, now_ns=now_ns)


class StandInTranscriber:
    """Hears whatever it was told to; records the audio it was given."""

    def __init__(self, text: str) -> None:
        self.text, self.heard = text, b""

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        self.heard = pcm
        return self.text


class StandInSynthesizer:
    """Speaks each reply as its UTF-8 bytes, in two chunks."""

    sample_rate = 16_000

    def synthesize(self, text: str) -> Iterator[bytes]:
        data = text.encode()
        yield data[: len(data) // 2]
        yield data[len(data) // 2 :]


def started() -> Session:
    session = Session(SCRAMBLED_EGGS)
    session.start()
    return session


def test_handle_calls_respond_once_and_returns_its_reply() -> None:  # AC 2
    session, counting = started(), CountingRespond()
    reply = handle(session, "Next.", now_ns=0, respond=counting)
    assert counting.calls == ["Next."]
    assert reply is not None and reply.action == "next"
    assert reply == respond(started(), "next", now_ns=0)  # the same as a typed "next" in text mode


def test_a_blank_transcript_is_not_a_turn() -> None:  # AC 2
    session, counting = started(), CountingRespond()
    assert handle(session, "  ", now_ns=0, respond=counting) is None
    assert counting.calls == []


def test_speech_with_no_command_gets_no_reply() -> None:  # AC 14, decision 019
    session, counting = started(), CountingRespond()
    assert handle(session, "We have several reports on the incident.", now_ns=0, respond=counting) is None
    assert counting.calls == [] and session.step == 1


def test_a_how_much_that_is_not_about_an_ingredient_gets_no_reply() -> None:  # AC 5, decision 028
    session, counting = started(), CountingRespond()
    assert handle(session, "How much does it cost?", now_ns=0, respond=counting) is None
    assert counting.calls == []


@pytest.mark.parametrize(
    ("heard", "action"),
    [
        ("How many eggs go in?", "not_understood"),
        ("How much butter goes in?", "not_understood"),
        ("How much flour?", "not_found"),
        ("Good night. How long do I cook it for?", "not_understood"),
        ("How do I stir it? How much flour?", "not_found"),  # the last question
    ],
)
def test_a_question_the_rules_cannot_answer_is_told_so(heard: str, action: str) -> None:  # AC 3
    session, counting = started(), CountingRespond()
    reply = handle(session, heard, now_ns=0, respond=counting)
    assert reply is not None and reply.action == action
    assert len(counting.calls) == 1 and session.step == 1


@pytest.mark.parametrize(
    "heard",
    ["Next. How much flour?", "How much flour? Next.", "How do I stir it, next.", "Next. How many eggs go in?"],
)
def test_a_command_wins_over_a_question(heard: str) -> None:  # AC 4
    session, counting = started(), CountingRespond()
    assert handle(session, heard, now_ns=0, respond=counting) == respond(started(), "next", now_ns=0)
    assert len(counting.calls) == 1 and session.step == 2


def test_the_command_sentence_is_picked_out_of_what_was_heard() -> None:  # AC 14, decision 019
    session, counting = started(), CountingRespond()
    reply = handle(session, "Good night. Next.", now_ns=0, respond=counting)
    assert counting.calls == ["Next."]
    assert reply == respond(started(), "next", now_ns=0)


@pytest.mark.parametrize("heard", ["Good night, next.", "Okay; next", "Good night. Next."])
def test_a_command_joined_by_a_comma_is_picked_out(heard: str) -> None:  # AC 14, decision 019
    # Speech-to-text often joins background speech and the command with a comma.
    session, counting = started(), CountingRespond()
    assert handle(session, heard, now_ns=0, respond=counting) == respond(started(), "next", now_ns=0)
    assert len(counting.calls) == 1


def test_a_clause_must_still_match_the_rules_exactly() -> None:  # AC 14, decision 019
    session, counting = started(), CountingRespond()
    assert handle(session, "Next time, we will go back to the house.", now_ns=0, respond=counting) is None
    assert counting.calls == []


def test_the_last_command_said_is_the_one_answered() -> None:  # AC 14, decision 019
    session, counting = started(), CountingRespond()
    handle(session, "Next. Go back!", now_ns=0, respond=counting)
    assert counting.calls == ["Go back!"]


def test_a_voice_turn_goes_through_both_interfaces() -> None:  # AC 2
    session, counting = started(), CountingRespond()
    transcriber, synthesizer = StandInTranscriber("how much butter?"), StandInSynthesizer()
    turn = voice_turn(session, b"\x01\x00\x02\x00", transcriber, synthesizer, now_ns=0, respond=counting)
    assert transcriber.heard == b"\x01\x00\x02\x00"
    assert counting.calls == ["how much butter?"]
    assert turn is not None
    assert turn.transcript == "how much butter?" and turn.reply.action == "how_much"
    assert b"".join(turn.audio) == turn.reply.text.encode()


def test_a_voice_turn_that_hears_nothing_says_nothing() -> None:  # AC 2
    session, counting = started(), CountingRespond()
    assert (
        voice_turn(session, b"\x00\x00", StandInTranscriber(""), StandInSynthesizer(), now_ns=0, respond=counting)
        is None
    )
    assert counting.calls == []


def test_the_stand_ins_meet_the_interfaces() -> None:  # AC 2
    transcriber: Transcriber = StandInTranscriber("next")
    synthesizer: Synthesizer = StandInSynthesizer()
    assert isinstance(transcriber, Transcriber) and isinstance(synthesizer, Synthesizer)
