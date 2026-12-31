"""When the cook is told that the microphone isn't heard: step 006, AC 2 to 8 and 11. Pure: made-up
readings, no detector, no audio and no clock."""

import pytest

from voice.microphone import (
    NO_SOUND,
    READING_S,
    TOO_QUIET,
    FirstReply,
    Microphone,
    Notice,
    OwnVoice,
    Reading,
    Stretch,
)

SILENCE = Reading(speech=False, level=0.0, silent=True, hearing=False, limit=0.6)
FADED = Reading(speech=False, level=1e-9, silent=True, hearing=False, limit=0.6)  # smoothing never quite reaches zero
FAINT = Reading(speech=False, level=0.0, silent=False, hearing=False, limit=0.6)  # too faint to measure
ROOM = Reading(speech=False, level=0.45, silent=False, hearing=False, limit=0.6)
TAP = Reading(speech=False, level=0.8, silent=False, hearing=False, limit=0.6)  # loud, but not speech
QUIET = Reading(speech=True, level=0.53, silent=False, hearing=False, limit=0.6)
TOUCHES = Reading(
    speech=True, level=0.62, silent=False, hearing=False, limit=0.6
)  # at the limit, too briefly to be heard
HEARD = Reading(speech=True, level=0.8, silent=False, hearing=True, limit=0.6)

SHOW_NO_SOUND, SHOW_TOO_QUIET, CLEAR = Notice(NO_SOUND), Notice(TOO_QUIET), Notice("")


class Kitchen:
    """Feeds readings to the rules and keeps what comes back, each with the time it came."""

    def __init__(self) -> None:
        self.microphone = Microphone()
        self.seconds = 0.0
        self.notices: list[tuple[float, Notice]] = []
        self.stretches: list[Stretch] = []

    def hears(self, reading: Reading, seconds: float, *, playing: bool = False) -> None:
        for _ in range(round(seconds / READING_S)):
            self.seconds += READING_S
            for event in self.microphone.read(reading, playing=playing):
                if isinstance(event, Notice):
                    self.notices.append((self.seconds, event))
                else:
                    self.stretches.append(event)

    def shown(self) -> list[Notice]:
        return [notice for _, notice in self.notices]


@pytest.fixture
def kitchen() -> Kitchen:
    return Kitchen()


@pytest.mark.parametrize("nothing", [SILENCE, FADED])
def test_no_sound_for_five_seconds_is_told_once(kitchen: Kitchen, nothing: Reading) -> None:  # AC 2
    kitchen.hears(nothing, 4.9)
    assert kitchen.shown() == []
    kitchen.hears(nothing, 30)
    assert kitchen.shown() == [SHOW_NO_SOUND]
    assert kitchen.notices[0][0] == pytest.approx(5, abs=0.05)


def test_no_sound_is_told_in_the_middle_of_a_session_too(kitchen: Kitchen) -> None:  # AC 2
    kitchen.hears(ROOM, 60)
    kitchen.hears(HEARD, 1)
    kitchen.hears(ROOM, 60)
    kitchen.hears(SILENCE, 6)
    assert kitchen.shown() == [SHOW_NO_SOUND]


def test_a_moment_of_sound_starts_the_five_seconds_again(kitchen: Kitchen) -> None:  # AC 2
    for _ in range(3):
        kitchen.hears(SILENCE, 4)
        kitchen.hears(ROOM, READING_S)
    assert kitchen.shown() == []


def quiet_room(kitchen: Kitchen, seconds: int) -> None:
    """A working microphone with nobody speaking: mostly zeros, with a trace of sound in each second."""
    for _ in range(seconds):
        kitchen.hears(SILENCE, 0.9)
        kitchen.hears(FAINT, 0.1)


def test_a_quiet_room_shows_nothing(kitchen: Kitchen) -> None:  # AC 14
    quiet_room(kitchen, 60)
    assert kitchen.shown() == []


def test_a_quiet_room_clears_the_no_sound_notice_after_five_seconds(kitchen: Kitchen) -> None:  # AC 3
    kitchen.hears(SILENCE, 6)
    quiet_room(kitchen, 5)
    assert kitchen.shown() == [SHOW_NO_SOUND]
    quiet_room(kitchen, 1)
    assert kitchen.shown() == [SHOW_NO_SOUND, CLEAR]


def test_a_second_with_no_sound_starts_the_five_seconds_of_sound_again(kitchen: Kitchen) -> None:  # AC 3
    kitchen.hears(SILENCE, 6)
    for _ in range(3):
        quiet_room(kitchen, 4)
        kitchen.hears(SILENCE, 1.1)
    assert kitchen.shown() == [SHOW_NO_SOUND]


def test_the_no_sound_notice_waits_for_the_too_quiet_one_to_go(kitchen: Kitchen) -> None:  # AC 2
    kitchen.hears(QUIET, 0.5)
    kitchen.hears(SILENCE, 9.9)
    assert kitchen.shown() == [SHOW_TOO_QUIET]
    kitchen.hears(SILENCE, 5)
    assert kitchen.shown() == [SHOW_TOO_QUIET, CLEAR, SHOW_NO_SOUND]


@pytest.mark.parametrize("speech", [QUIET, HEARD])
def test_speech_clears_the_no_sound_notice_at_once(kitchen: Kitchen, speech: Reading) -> None:  # AC 3
    kitchen.hears(SILENCE, 6)
    kitchen.hears(speech, 0.5)
    assert kitchen.shown() == [SHOW_NO_SOUND, CLEAR]
    assert kitchen.notices[-1][0] == pytest.approx(6 + 0.2, abs=0.05)


def test_a_short_sound_leaves_the_no_sound_notice_to_be_read(kitchen: Kitchen) -> None:  # AC 3
    kitchen.hears(SILENCE, 6)
    for sound in (ROOM, TAP, QUIET):  # the last one too short to be speech
        kitchen.hears(sound, 0.1)
        kitchen.hears(SILENCE, 1.1)
        kitchen.hears(ROOM, 3)
        kitchen.hears(SILENCE, 0.1)
    assert kitchen.shown() == [SHOW_NO_SOUND]


def test_five_seconds_of_sound_clear_the_no_sound_notice(kitchen: Kitchen) -> None:  # AC 3
    kitchen.hears(ROOM, 20)  # sound from before the silence doesn't count
    kitchen.hears(SILENCE, 6)
    kitchen.hears(ROOM, 4.9)
    assert kitchen.shown() == [SHOW_NO_SOUND]
    kitchen.hears(ROOM, 0.2)
    assert kitchen.shown() == [SHOW_NO_SOUND, CLEAR]
    kitchen.hears(SILENCE, 6)  # the next silence is told again
    assert kitchen.shown() == [SHOW_NO_SOUND, CLEAR, SHOW_NO_SOUND]


@pytest.mark.parametrize("speech", [QUIET, TOUCHES])
def test_speech_that_is_not_heard_is_told_after_its_pause(kitchen: Kitchen, speech: Reading) -> None:  # AC 4
    kitchen.hears(ROOM, 1)
    kitchen.hears(speech, 0.5)
    kitchen.hears(ROOM, 0.7)
    assert kitchen.shown() == []
    kitchen.hears(ROOM, 1)
    assert kitchen.shown() == [SHOW_TOO_QUIET]
    assert kitchen.notices[0][0] == pytest.approx(1 + 0.5 + 0.8, abs=0.1)


def test_quiet_words_with_short_gaps_are_told_once(kitchen: Kitchen) -> None:  # AC 4
    for _ in range(5):
        kitchen.hears(QUIET, 0.3)
        kitchen.hears(ROOM, 0.4)
    kitchen.hears(ROOM, 1)
    kitchen.hears(QUIET, 0.3)
    kitchen.hears(ROOM, 1)
    assert kitchen.shown() == [SHOW_TOO_QUIET]


def test_a_sound_too_short_to_be_speech_is_not_judged(kitchen: Kitchen) -> None:  # AC 4: at least 0.2 s
    kitchen.hears(QUIET, 0.13)
    kitchen.hears(ROOM, 2)
    assert kitchen.shown() == [] and kitchen.stretches == []


def test_heard_speech_clears_the_too_quiet_notice_as_it_starts(kitchen: Kitchen) -> None:  # AC 5
    kitchen.hears(QUIET, 0.5)
    kitchen.hears(ROOM, 1)
    kitchen.hears(HEARD, READING_S)
    assert kitchen.shown() == [SHOW_TOO_QUIET, CLEAR]


def test_the_too_quiet_notice_goes_ten_seconds_after_the_last_quiet_speech(kitchen: Kitchen) -> None:  # AC 5
    kitchen.hears(QUIET, 0.5)
    kitchen.hears(ROOM, 6)
    kitchen.hears(QUIET, 0.5)  # more of it: the ten seconds start again
    last = kitchen.seconds
    kitchen.hears(ROOM, 9.9)
    assert kitchen.shown() == [SHOW_TOO_QUIET]
    kitchen.hears(ROOM, 1)
    assert kitchen.shown() == [SHOW_TOO_QUIET, CLEAR]
    assert kitchen.notices[-1][0] == pytest.approx(last + 10, abs=0.05)


@pytest.mark.parametrize("between", [ROOM, SILENCE])
def test_a_moment_taken_for_speech_does_not_keep_the_too_quiet_notice(  # AC 5
    kitchen: Kitchen, between: Reading
) -> None:
    kitchen.hears(QUIET, 0.5)
    for _ in range(3):
        kitchen.hears(between, 4)
        kitchen.hears(QUIET, 0.1)  # too short to be judged as speech
    assert kitchen.shown()[:2] == [SHOW_TOO_QUIET, CLEAR]
    assert kitchen.notices[1][0] == pytest.approx(0.5 + 10, abs=0.05)


def test_heard_speech_with_quieter_ends_shows_nothing(kitchen: Kitchen) -> None:  # AC 6
    kitchen.hears(ROOM, 1)
    kitchen.hears(QUIET, 0.3)
    kitchen.hears(HEARD, 1)
    kitchen.hears(QUIET, 0.3)
    kitchen.hears(ROOM, 4)
    assert kitchen.shown() == []


@pytest.mark.parametrize("noise", [ROOM, TAP])
def test_sound_that_is_not_speech_shows_nothing(kitchen: Kitchen, noise: Reading) -> None:  # AC 7
    kitchen.hears(noise, 30)
    kitchen.hears(SILENCE, 2)  # it stops: speech would be judged now
    assert kitchen.shown() == [] and kitchen.stretches == []


def test_nothing_is_told_while_a_reply_plays(kitchen: Kitchen) -> None:  # AC 8
    kitchen.hears(SILENCE, 3)
    kitchen.hears(SILENCE, 20, playing=True)
    kitchen.hears(SILENCE, 4.9)  # counted from the reply's end, not from before it
    assert kitchen.shown() == []
    kitchen.hears(SILENCE, 0.2)
    assert kitchen.shown() == [SHOW_NO_SOUND]


def test_silence_under_a_reply_leaves_the_no_sound_notice(kitchen: Kitchen) -> None:  # AC 3, 8
    kitchen.hears(SILENCE, 6)
    kitchen.hears(TAP, 0.1)
    kitchen.hears(SILENCE, 6, playing=True)  # the sound didn't come back, though nothing new is judged
    assert kitchen.shown() == [SHOW_NO_SOUND]


@pytest.mark.parametrize("still_playing", [True, False])
def test_quiet_speech_over_a_reply_is_not_told(kitchen: Kitchen, still_playing: bool) -> None:  # AC 8
    kitchen.hears(QUIET, 0.5, playing=True)
    kitchen.hears(ROOM, 2, playing=still_playing)  # also when the reply ends before the pause does
    assert kitchen.shown() == []


@pytest.mark.parametrize(
    ("parts", "stretch"),
    [
        ([QUIET], Stretch(peak=0.53, heard=False)),
        ([QUIET, TOUCHES, QUIET], Stretch(peak=0.62, heard=False)),
        ([QUIET, HEARD, QUIET], Stretch(peak=0.8, heard=True)),
    ],
)
def test_each_stretch_of_speech_is_summed_up_once(  # AC 11
    kitchen: Kitchen, parts: list[Reading], stretch: Stretch
) -> None:
    for part in parts:
        kitchen.hears(part, 0.3)
    kitchen.hears(TAP, 3)  # louder than the quiet speech, but not part of it
    assert kitchen.stretches == [stretch]


def judged(*parts: tuple[Reading, int], playing: bool = True) -> list[FirstReply]:
    """What comes of a first reply that sounds like `parts`, each a reading and how many of it."""
    own_voice = OwnVoice()
    found = (own_voice.read(reading, playing=playing) for reading, count in parts for _ in range(count))
    return [first for first in found if first is not None]


@pytest.mark.parametrize("speech", [QUIET, HEARD])  # the assistant's own voice counts however quiet it is
def test_half_of_the_first_reply_taken_for_speech_is_the_assistants_own_voice(
    speech: Reading,
) -> None:  # Step 010, AC 12
    first = judged((ROOM, 23), (speech, 24))  # 47 readings are 1.5 seconds
    assert first == [FirstReply(share=24 / 47)]
    assert first[0].own_voice


def test_less_than_half_is_not_its_own_voice() -> None:  # Step 010, AC 12
    first = judged((ROOM, 24), (HEARD, 23))
    assert first == [FirstReply(share=23 / 47)]
    assert not first[0].own_voice


def test_a_first_reply_is_judged_once_on_its_first_second_and_a_half() -> None:  # Step 010, AC 12
    assert judged((ROOM, 46)) == []
    assert judged((ROOM, 47), (HEARD, 200)) == [FirstReply(share=0)]


def test_a_first_reply_that_ends_too_soon_is_not_judged() -> None:  # Step 010, AC 12
    own_voice = OwnVoice()
    assert [own_voice.read(HEARD, playing=True) for _ in range(46)] == [None] * 46
    first = own_voice.read(HEARD, playing=False)
    assert first == FirstReply(share=None) and not first.own_voice
    assert own_voice.read(HEARD, playing=True) is None
