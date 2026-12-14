"""AC 4: each command form the rules accept, said by Piper and heard by Whisper, reaches the right
action. Speech is made when the tests run, never recorded (decision 012); no microphone, no
network. Loads both models, so it runs in make verify only (decision 015)."""

import pytest

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session
from tests.speech import spoken
from voice.interfaces import Synthesizer, Transcriber

pytestmark = pytest.mark.model

# Every form text mode accepts (the README's command table), with the action it must reach.
FORMS = [
    ("next", "next"),
    ("next step", "next"),
    ("back", "back"),
    ("go back", "back"),
    ("previous", "back"),
    ("repeat", "repeat"),
    ("repeat that", "repeat"),
    ("again", "repeat"),
    ("how much butter?", "how_much"),
    ("how much milk do I need?", "how_much"),
    ("how much pepper?", "how_much"),
    ("how much flour?", "not_in_recipe"),
    # Step 003, decision 024: step 2 gives no time, so a timer form understood says so.
    ("start the timer", "timer_none"),
    ("set a timer", "timer_none"),
]


@pytest.fixture(scope="module")
def synthesizer() -> Synthesizer:
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed()


@pytest.fixture(scope="module")
def transcriber() -> Transcriber:
    from voice.stt_whisper import WhisperTranscriber

    return WhisperTranscriber.installed()


@pytest.mark.parametrize(("said", "action"), FORMS)
def test_each_spoken_form_reaches_its_action(
    said: str, action: str, synthesizer: Synthesizer, transcriber: Transcriber
) -> None:  # AC 4
    session = Session(SCRAMBLED_EGGS)
    session.start()
    session.next()  # at step 2, so "back" has somewhere to go
    heard = transcriber.transcribe(spoken(said, synthesizer))
    assert respond(session, heard, now_ns=0).action == action, f"said {said!r}, heard {heard!r}"
