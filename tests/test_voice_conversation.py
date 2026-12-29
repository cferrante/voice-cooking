"""One cook's conversation: the start spoken on connecting, then each utterance heard,
answered through `respond` once, spoken, and logged as a voice turn. Pure: stand-in speech, a
fake clock, no Pipecat, no model (AC 2, AC 3, AC 5, AC 6)."""

from collections.abc import Generator, Iterator, Sequence

import pytest

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
from cooking.session import Session
from cooking.turnlog import Turn
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.conversation import Conversation, Event, Heard, Said, Speak

MS = 1_000_000  # nanoseconds


class Clock:
    """A clock the test moves: each reading is 10 ms after the last."""

    def __init__(self) -> None:
        self.ns = 0

    def __call__(self) -> int:
        self.ns += 10 * MS
        return self.ns


def conversation(heard: str = "next") -> tuple[Conversation, list[Turn]]:
    turns: list[Turn] = []
    talk = Conversation(
        StandInTranscriber(heard),
        StandInSynthesizer(),
        turns.append,
        clock_ns=Clock(),
        now=lambda: "2026-12-13T10:00:00+00:00",
    )
    return talk, turns


def say(talk: Conversation, speech: bytes = b"\x01\x00" * 160) -> Generator[Event]:
    talk.speech_started()
    talk.audio(speech)
    return talk.speech_stopped(ended_ns=0)


def text_mode_reply(*said: str) -> str:
    session = Session(SCRAMBLED_EGGS)
    session.start()
    for line in said[:-1]:
        respond(session, line, now_ns=0)
    return respond(session, said[-1], now_ns=0).text


def test_connecting_speaks_the_recipe_start_and_logs_no_turn() -> None:  # AC 3
    talk, turns = conversation()
    events = list(talk.greeting())
    assert events[0] == Said(Session(SCRAMBLED_EGGS).start().text)
    assert all(isinstance(e, Speak) and e.pcm for e in events[1:]) and len(events) > 1
    assert turns == []


def test_next_is_heard_answered_and_spoken_as_in_text_mode() -> None:  # AC 2, AC 3
    talk, turns = conversation("Next.")
    list(talk.greeting())
    events = list(say(talk))
    assert events[0] == Heard("Next.", kind="command", interrupts=True)
    assert events[1] == Said(text_mode_reply("Next."))
    assert all(isinstance(e, Speak) for e in events[2:]) and len(events) > 2
    assert talk.session.step == 2
    assert len(turns) == 1


def test_a_voice_turn_is_logged_with_its_timings() -> None:  # AC 5
    talk, turns = conversation("how much butter?")
    list(talk.greeting())
    list(say(talk))
    (turn,) = turns
    assert (turn.source, turn.input, turn.action, turn.step_before, turn.step_after) == (
        "voice",
        "how much butter?",
        "how_much",
        1,
        1,
    )
    # The clock reads 10 ms later each time. Speech ended at 0 (the detection's wait for silence
    # included); transcribing ran from 10 to 20 ms, matching from 20 to 30 ms, and the first
    # reply audio came at 40 ms. stt_us is the transcribing alone; reply_start_us, the cook's wait.
    assert turn.stt_us == 10_000
    assert turn.match_us == 10_000
    assert turn.reply_start_us == 40_000
    assert turn.turn_us is not None and turn.turn_us >= turn.reply_start_us


class Voice(StandInSynthesizer):
    """A stand-in that keeps the words it is given to speak."""

    def __init__(self) -> None:
        self.given: list[str] = []

    def synthesize(self, text: str) -> Iterator[bytes]:
        self.given.append(text)
        return super().synthesize(text)


def test_amounts_are_spoken_in_words_while_the_page_and_the_log_keep_the_recipes_text() -> None:  # step 008, AC 11
    recipe = Recipe("1/2 loaf", (Ingredient("1/3 cup milk"),), ("Rest it for 2-3 minutes.",))
    voice, turns = Voice(), list[Turn]()
    talk = Conversation(StandInTranscriber("how much milk?"), voice, turns.append, clock_ns=Clock(), recipe=recipe)
    shown = [e.text for e in [*talk.greeting(), *say(talk)] if isinstance(e, Said)]
    assert shown == ["1/2 loaf. Step 1 of 1: Rest it for 2-3 minutes.", "The ingredient list says: 1/3 cup milk."]
    assert voice.given == [
        "half loaf. Step 1 of 1: Rest it for 2 to 3 minutes.",
        "The ingredient list says: one third of a cup milk.",
    ]
    assert talk.view()["step_text"] == "Step 1 of 1: Rest it for 2-3 minutes."
    assert [turn.recipe for turn in turns] == [recipe.title]  # step 008, AC 18
    assert [turn.reply for turn in turns] == ["The ingredient list says: 1/3 cup milk."]


def test_silence_is_no_turn() -> None:  # AC 2
    talk, turns = conversation("next")
    list(talk.greeting())
    assert list(say(talk, b"\x00\x00" * 160)) == []
    assert talk.session.step == 1 and turns == []


def test_a_blank_transcript_is_heard_but_not_a_turn() -> None:  # AC 2
    talk, turns = conversation("   ")
    list(talk.greeting())
    assert list(say(talk)) == []
    assert turns == []


def test_a_reply_cut_short_is_still_logged() -> None:  # AC 6
    talk, turns = conversation("next")
    list(talk.greeting())
    reply = say(talk)
    assert isinstance(next(reply), Heard) and isinstance(next(reply), Said)
    assert isinstance(next(reply), Speak)
    reply.close()  # the cook spoke over it
    (turn,) = turns
    assert turn.action == "next" and talk.session.step == 2
    assert turn.reply_start_us is not None and turn.turn_us is not None
    assert turn.turn_us >= turn.reply_start_us


def test_speech_after_an_interruption_is_a_new_turn() -> None:  # AC 6
    talk, turns = conversation("next")
    list(talk.greeting())
    reply = say(talk)
    next(reply)
    reply.close()
    list(say(talk))
    assert talk.session.step == 3 and len(turns) == 2


def test_speech_with_no_command_is_heard_logged_unknown_and_not_answered() -> None:  # AC 14
    talk, turns = conversation("We have several reports on the incident.")
    list(talk.greeting())
    assert list(say(talk)) == [Heard("We have several reports on the incident.", kind="other")]
    (turn,) = turns
    assert (turn.action, turn.reply, turn.step_after) == ("unknown", "", 1)
    assert turn.stt_us is not None and turn.reply_start_us is not None


@pytest.mark.parametrize(
    ("heard", "action", "reply"),
    [
        ("How long do I cook it for?", "not_understood", "I didn't understand that question."),
        ("How much flour?", "not_found", "I didn't find that ingredient."),
    ],
)
def test_a_question_is_answered_and_logged_with_its_action(  # AC 1, AC 3
    heard: str, action: str, reply: str
) -> None:
    talk, turns = conversation(heard)
    assert Said(reply) in list(say(talk))
    assert [(t.input, t.action, t.reply, t.step_after) for t in turns] == [(heard, action, reply, 1)]


def test_a_command_around_background_speech_is_answered() -> None:  # AC 14
    talk, turns = conversation("Good night. Next.")
    list(talk.greeting())
    events = list(say(talk))
    assert events[0] == Heard("Good night. Next.", kind="command", interrupts=True)
    assert events[1] == Said(text_mode_reply("next"))
    assert turns[0].input == "Good night. Next." and turns[0].action == "next"


class Recording(StandInTranscriber):
    """A stand-in that keeps the audio of each utterance it is given."""

    def __init__(self) -> None:
        super().__init__("next")
        self.utterances: list[bytes] = []

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        self.utterances.append(pcm)
        return super().transcribe(pcm)


def test_speech_after_a_stop_is_the_next_utterance_however_late_the_turn_runs() -> None:  # AC 2, AC 14
    # The pipeline asks for the turn as soon as speech stops but runs it later, on its one thread:
    # by then the cook may have started speaking again.
    first, second = b"\x01\x00" * 160, b"\x02\x00" * 160
    heard = Recording()
    talk = Conversation(heard, StandInSynthesizer(), lambda turn: None, clock_ns=Clock())
    talk.speech_started()
    talk.audio(first)
    earlier = talk.speech_stopped(ended_ns=0)
    talk.speech_started()  # the next utterance begins before the earlier turn has run
    talk.audio(second)
    list(earlier)
    assert heard.utterances[0].endswith(first) and second not in heard.utterances[0]
    later = list(talk.speech_stopped(ended_ns=0))
    assert Heard("next", kind="command", interrupts=True) in later
    assert heard.utterances[1].endswith(second)
