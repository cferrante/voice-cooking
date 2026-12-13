"""One utterance of the cook's, collected from the audio between voice detection's start and stop.

Voice detection fires a little after speech begins, so the last `pre_roll_bytes` of audio before
it are kept as part of it. An utterance is capped at `max_bytes`, on a sample boundary.
"""

from voice.wire import MAX_AUDIO_BYTES, SAMPLE_BYTES

PRE_ROLL_BYTES = MAX_AUDIO_BYTES // 2  # half a second
MAX_UTTERANCE_BYTES = MAX_AUDIO_BYTES * 15  # fifteen seconds
SILENCE_S = 0.8  # how long a pause ends an utterance


class Utterance:
    def __init__(self, pre_roll_bytes: int = PRE_ROLL_BYTES, max_bytes: int = MAX_UTTERANCE_BYTES) -> None:
        self._pre_roll = pre_roll_bytes - pre_roll_bytes % SAMPLE_BYTES
        self._max = max_bytes - max_bytes % SAMPLE_BYTES
        self._before = bytearray()
        self._speech: bytearray | None = None

    def audio(self, pcm: bytes) -> None:
        if self._speech is None:
            self._before += pcm
            del self._before[: max(0, len(self._before) - self._pre_roll)]
        elif len(self._speech) < self._max:
            self._speech += pcm[: self._max - len(self._speech)]

    def speech_started(self) -> None:
        if self._speech is None:
            self._speech = bytearray(self._before[-self._max :] if self._max else b"")
            self._before.clear()

    def speech_stopped(self) -> bytes:
        utterance, self._speech = bytes(self._speech or b""), None
        return utterance
