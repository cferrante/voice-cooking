"""When to tell the cook that the microphone isn't heard (decision 029): the rules only, with no
Pipecat, no audio device and no clock.

Voice detection gives a `Reading` for each 32 ms of sound. `Microphone.read` takes them in order and
returns what follows from each: a `Notice` to show or clear on the page, or a `Stretch` of speech
that has just ended. Time is counted in readings, so it is the time of the sound received.
"""

from dataclasses import dataclass

from voice.utterance import SILENCE_S

VOLUME_LIMIT = 0.6  # the level speech must stay at or above to be heard (decision 030)
READING_S = 0.032  # how much sound a reading covers: 512 samples at 16 kHz
START_S = 2 * READING_S  # how long speech must stay there to be heard (decision 047)
NO_SOUND_S = 5.0  # how long every sample is zero before the cook is told
SOUND_BACK_S = 5.0  # how long sound is back before that notice goes, so it can be read
GAP_S = 1.0  # a silence this long means the sound wasn't back; a quiet room's is mostly zeros
SPEECH_S = 0.2  # speech shorter than this isn't judged too quiet, so a clatter shows no notice
FIRST_S = 1.5  # how much of a session's first reply is listened to for the assistant's own voice
OWN_VOICE_SHARE = 0.5  # how much of that must be taken for speech (decision 048)
FORGET_S = 10.0  # how long the too-quiet notice stays with no more quiet speech

NO_SOUND = (
    "I can't hear anything from the microphone. Say something: if the bar doesn't move, "
    "check that the right microphone is chosen and isn't muted."
)
TOO_QUIET = "I can hear speech, but it's too quiet for me. Move closer, or turn up the microphone's input volume."
OWN_VOICE = 'I can hear myself. Press Stop, untick "I\'m using earphones", then press Start.'

MESSAGE_NAMES = {NO_SOUND: "no sound", TOO_QUIET: "too quiet"}  # for the agent's log


@dataclass(frozen=True)
class Reading:
    speech: bool  # recognised as speech, whatever its level
    level: float  # 0 to 1, smoothed: what the volume limit is compared with
    silent: bool  # every sample is exactly zero; the level also reads zero for sound too faint to measure
    hearing: bool  # voice detection has accepted the speech and hasn't seen its end
    limit: float  # the level speech must stay at or above to be accepted


@dataclass(frozen=True)
class Notice:
    text: str  # what the page shows; empty clears it


@dataclass(frozen=True)
class Stretch:
    """Speech with no pause of `SILENCE_S` in it, once that pause has come."""

    peak: float  # its highest level
    heard: bool  # whether voice detection accepted any of it


@dataclass(frozen=True)
class FirstReply:
    """What the start of a session's first reply sounded like to the microphone."""

    share: float | None  # how much of it was taken for speech; none if the reply was too short to judge

    @property
    def own_voice(self) -> bool:
        return self.share is not None and self.share >= OWN_VOICE_SHARE


def _readings(seconds: float) -> int:
    return round(seconds / READING_S)


class Microphone:
    def __init__(self) -> None:
        self._showing = ""
        self._zeros = 0  # readings in a row with no sound, outside a reply
        self._gap = 0  # readings in a row with no sound, during a reply too
        self._back = 0  # readings since sound came back, with no gap of `GAP_S`
        self._since_quiet = 0  # readings since the last quiet speech, for the notice to go
        # The stretch of speech under way:
        self._speech = 0  # its readings recognised as speech; 0 when there is no stretch
        self._pause = 0  # readings since the last of them
        self._peak = 0.0
        self._heard = False
        self._over_reply = False  # a reply played during some of it

    def read(self, reading: Reading, *, playing: bool) -> list[Notice | Stretch]:
        """What follows from the next reading; `playing` says whether a reply is being played."""
        events: list[Notice | Stretch] = []
        self._zeros = self._zeros + 1 if reading.silent and not playing else 0
        self._gap = self._gap + 1 if reading.silent else 0
        if self._gap >= _readings(GAP_S):
            self._back = 0
        elif self._back or not reading.silent:
            self._back += 1

        ended = self._follow_speech(reading, playing)
        if ended is not None:
            events.append(ended)
        # A shorter sound, such as a clatter taken for speech, doesn't keep the notice up.
        quiet_speech = reading.speech and not reading.hearing and self._speech >= _readings(SPEECH_S)
        self._since_quiet = 0 if quiet_speech else self._since_quiet + 1

        # A moment of faint sound isn't a working microphone; speech is, and needs no more reading time.
        sound_back = self._speech >= _readings(SPEECH_S) or self._back >= _readings(SOUND_BACK_S)
        if self._showing == NO_SOUND and sound_back:
            events += self._show("")
        if self._showing == TOO_QUIET and (reading.hearing or self._since_quiet >= _readings(FORGET_S)):
            events += self._show("")
        if ended is not None and not ended.heard and not self._over_reply:
            events += self._show(TOO_QUIET)
        if self._zeros >= _readings(NO_SOUND_S) and self._showing != TOO_QUIET:
            events += self._show(NO_SOUND)
        return events

    def _follow_speech(self, reading: Reading, playing: bool) -> Stretch | None:
        """Adds the reading to the stretch under way, and returns the stretch if this ends it."""
        if reading.speech:
            if self._speech == 0:
                self._peak, self._heard, self._over_reply = 0.0, False, False
            self._speech += 1
            self._pause = 0
            self._peak = max(self._peak, reading.level)
            self._heard = self._heard or reading.hearing
        if self._speech == 0:
            return None
        self._over_reply = self._over_reply or playing
        if not reading.speech:
            self._pause += 1
        if self._pause < _readings(SILENCE_S):
            return None
        judged = self._heard or self._speech >= _readings(SPEECH_S)
        self._speech = self._pause = 0
        return Stretch(self._peak, self._heard) if judged else None

    def _show(self, text: str) -> list[Notice]:
        if text == self._showing:
            return []
        self._showing = text
        return [Notice(text)]


class OwnVoice:
    """Whether the assistant hears itself, judged once, from the moment its first reply is heard
    (decision 048). Its own voice counts however quiet it is, so the volume limit has no part in it."""

    def __init__(self) -> None:
        self._count = self._speech = 0
        self._judged = False

    def read(self, reading: Reading, *, playing: bool) -> FirstReply | None:
        """What follows from the next reading; `playing` says whether the reply is still being played."""
        if self._judged:
            return None
        self._judged = not playing or self._count + 1 == _readings(FIRST_S)
        if not playing:
            return FirstReply(share=None)
        self._count += 1
        self._speech += reading.speech
        return FirstReply(share=self._speech / self._count) if self._judged else None
