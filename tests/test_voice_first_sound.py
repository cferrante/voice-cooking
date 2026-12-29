"""The first sound of each sentence is said: AC 27 of step 008. Piper makes each sentence on its own,
and could drop the first sound of one: "Spread the butter" was heard as "bread the butter"."""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from measure.speech import spoken
from voice.interfaces import Synthesizer, Transcriber


def test_each_sentence_starts_with_a_space(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 27
    from voice.tts_piper import PiperSynthesizer, PiperVoice

    loaded: Any = SimpleNamespace(
        config=SimpleNamespace(sample_rate=22_050), session=None, espeak_data_dir=Path(), download_dir=Path()
    )
    monkeypatch.setattr(PiperVoice, "load", lambda *_args, **_more: loaded)
    monkeypatch.setattr(PiperVoice, "phonemize", lambda _self, _text: [["s", "t"], [], ["b"]])
    voice = PiperSynthesizer(Path("model"), Path("config"))._voice
    assert voice.phonemize("Stir. Bake.") == [[" ", "s", "t"], [" ", "b"]]  # an empty one stays out


@pytest.fixture(scope="module")
def synthesizer() -> Synthesizer:
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed(steady=True)  # the same audio every run (decision 012)


@pytest.fixture(scope="module")
def transcriber() -> Transcriber:
    from voice.stt_whisper import WhisperTranscriber

    return WhisperTranscriber.installed()


@pytest.mark.model
@pytest.mark.parametrize(
    "said",
    [
        "Spray with avocado oil.",
        "Spread the butter on top.",
        "Sprinkle with salt and pepper.",
        "Stir in the flour and salt.",
        "Slice the onions thinly.",
        "Bake for ten minutes.",
        "Step 2 of 6: melt the butter.",
    ],
)
def test_the_first_word_is_heard(said: str, synthesizer: Synthesizer, transcriber: Transcriber) -> None:  # AC 27
    heard = transcriber.transcribe(spoken(said, synthesizer))
    assert heard.split()[0].lower() == said.split()[0].lower(), f"said {said!r}, heard {heard!r}"
