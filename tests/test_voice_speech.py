"""AC 4: each command form the rules accept, said by Piper and heard by Whisper, reaches the right
action. Speech is made when the tests run, never recorded (decision 012); no microphone, no
network. Loads both models, so it runs in make verify only (decision 015)."""

import pytest

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session
from measure.speech import spoken
from voice.interfaces import Synthesizer, Transcriber

pytestmark = pytest.mark.model

# Every form text mode accepts (the command table in docs/using.md), with the action it must reach.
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
    # Step 008, AC 9: the other forms of decision 038.
    ("how much salt do I use?", "how_much"),
    ("how much milk do I add?", "how_much"),
    ("how much salt do I put in?", "how_much"),
    ("how many eggs?", "how_much"),
    ("how many eggs do I need?", "how_much"),
    ("how many eggs do I use?", "how_much"),
    ("how many eggs do I add?", "how_much"),
    ("how many eggs do I put in?", "how_much"),
    ("how much flour?", "not_found"),
    # Step 003, decision 024: step 2 gives no time, so a timer form understood says so.
    ("start the timer", "timer_none"),
    ("set a timer", "timer_none"),
    # Step 009, AC 16: the forms of decision 044.
    ("how long is left?", "timer_left"),
    ("how much time is left?", "timer_left"),
    ("check the timer", "timer_left"),
    ("check the timers", "timer_left"),
    ("stop the timer", "timer_not_stopped"),  # none is running
    ("cancel the timer", "timer_not_stopped"),
    ("stop the step three timer", "timer_not_stopped"),
    ("cancel the step five timer", "timer_not_stopped"),
    ("stop step five timer", "timer_not_stopped"),
    ("cancel step three timer", "timer_not_stopped"),
    ("stop the timer for step five", "timer_not_stopped"),
    ("cancel the timer for step three", "timer_not_stopped"),
    ("how long is left on the timer?", "timer_left"),
    ("what step am I on?", "which_step"),
    ("which step am I on?", "which_step"),
    ("what step is this?", "which_step"),
]


@pytest.fixture(scope="module")
def synthesizer() -> Synthesizer:
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed(steady=True)  # the same audio every run (decision 012)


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


def test_steady_speech_is_the_same_every_time() -> None:  # AC 4, decision 012's update
    # Speech a test says is made steady, so a spoken test hears the same audio on every run and
    # can't fail at random; the agent's own voice keeps Piper's variation.
    from voice.tts_piper import PiperSynthesizer

    steady, varied = PiperSynthesizer.installed(steady=True), PiperSynthesizer.installed()
    assert len({b"".join(steady.synthesize("start the timer")) for _ in range(3)}) == 1
    assert len({b"".join(varied.synthesize("start the timer")) for _ in range(3)}) > 1
