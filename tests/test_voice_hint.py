"""The recipe's ingredients as a hint to the speech model: step 008, AC 13 and 15 (decision 039).
Stand-ins for the model; what the hint does to real speech is measured, and in the step's plan."""

from types import SimpleNamespace
from typing import Any

import pytest

from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
from tests.recipes import LINES_ONLY, WITH_NAMES
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.conversation import Conversation
from voice.stt_whisper import WhisperTranscriber


class Model:
    """Stands in for Whisper: it keeps the hint it is given, and counts a token for each word or comma."""

    max_length = 448  # Whisper's own: half of it, less one, is what a hint may take

    def __init__(self) -> None:
        self.hints: list[str | None] = []
        self.hf_tokenizer = SimpleNamespace(
            encode=lambda text, add_special_tokens: SimpleNamespace(ids=text.replace(",", " ,").split())
        )

    def transcribe(self, _audio: object, *, hotwords: str | None, **_more: object) -> tuple[list[Any], None]:
        self.hints.append(hotwords)
        return [], None


@pytest.fixture
def model() -> Model:
    return Model()


@pytest.fixture
def whisper(model: Model) -> WhisperTranscriber:
    made = WhisperTranscriber.__new__(WhisperTranscriber)  # without loading the real one
    made._model = model
    return made


def test_the_names_hold_no_amounts() -> None:  # AC 13
    assert SCRAMBLED_EGGS.names() == ("large eggs", "whole milk", "butter", "salt", "black pepper", "chopped chives")
    assert WITH_NAMES.names() == ("garlic powder", "garlic", "salt", "mushroom", "chicken stock")
    assert LINES_ONLY.names()[0] == "skinless boneless chicken thighs"
    assert LINES_ONLY.names()[-4:] == ("jalapeno", "walnuts", "green onions sliced", "salt pepper")


def test_a_name_is_given_once_and_a_line_with_none_is_left_out() -> None:  # AC 13
    lines = ("1 cup flour", "2 tbsp flour", "1/2 cup", "28 oz", "2 cups (about 9 small bags) flour")
    assert Recipe("Bread", tuple(map(Ingredient, lines)), ("Mix.",)).names() == ("flour",)
    assert Recipe("Bread", (Ingredient("1 can", name="28 oz can tomatoes"),), ("Mix.",)).names() == ("tomatoes",)


def test_the_names_reach_the_model(whisper: WhisperTranscriber, model: Model) -> None:  # AC 13
    whisper.transcribe(b"\x01\x00", ("butter", "whole milk"))
    whisper.transcribe(b"\x01\x00")
    assert model.hints == ["butter, whole milk", None]


def test_a_long_hint_leaves_out_whole_names(whisper: WhisperTranscriber, model: Model) -> None:  # AC 15
    whisper.transcribe(b"\x01\x00", tuple(f"red onion{n}" for n in range(200)))
    (hint,) = model.hints
    assert hint is not None
    kept = hint.split(", ")
    assert kept == [f"red onion{n}" for n in range(len(kept))]
    assert len(kept) == 74  # three tokens for each but the last, which has two: 221, and 224 is too many


def test_the_conversation_gives_its_recipes_names() -> None:  # AC 13
    hearing = StandInTranscriber("next")
    talk = Conversation(hearing, StandInSynthesizer(), lambda _turn: None, recipe=WITH_NAMES)
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    list(talk.speech_stopped(ended_ns=0))
    assert hearing.names == WITH_NAMES.names()
