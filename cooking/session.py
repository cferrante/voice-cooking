"""One cook's place in one recipe. No input or output (decision 006): callers pass words in
and get a reply back."""

from dataclasses import dataclass

from cooking.recipe import Recipe
from cooking.timer import Timer, gives_several, length_in, spoken

# Replies to a question with no answer. Neither echoes the cook's words, so a number or unit they
# said is never repeated back as if the recipe gave it (step 001, AC 7).
NOT_FOUND_REPLY = "I didn't find that ingredient."
NOT_UNDERSTOOD_REPLY = "I didn't understand that question."
UNANSWERED = ("not_found", "not_understood")  # the actions of those two
NO_TIME_REPLY = "The recipe gives no time for this step."
ONLY_FIRST_REPLY = "This step gives more than one time, and I can only time the first."
NO_TIMER_REPLY = "No timer is running."
_NS = 1_000_000_000


def _left(timer: Timer, now_ns: int) -> str:
    return spoken(-(-(timer.ends_ns - now_ns) // _NS))  # rounded up: never less than there is


@dataclass(frozen=True)
class Reply:
    action: str  # what the session did: start, next, back, repeat, ...
    text: str  # what the cook is told
    source: str | None = None  # the recipe's lines an answer quotes, shown beside it later


@dataclass(frozen=True)
class End:
    """A timer whose time is up, and what the cook is told."""

    timer: Timer
    text: str


class Session:
    def __init__(self, recipe: Recipe) -> None:
        self.recipe = recipe
        self.step = 1  # 1-based, as the cook hears it
        # In the order they were started, with any whose end hasn't been told yet (decision 042).
        self.timers: list[Timer] = []

    @property
    def total(self) -> int:
        return len(self.recipe.steps)

    def current(self) -> str:
        return f"Step {self.step} of {self.total}: {self.recipe.steps[self.step - 1]}"

    def start(self) -> Reply:
        self.step = 1
        return Reply("start", f"{self.recipe.title}. {self.current()}")

    def next(self) -> Reply:
        if self.step == self.total:
            return Reply("next", f"That's the last step. {self.current()}")
        self.step += 1
        return Reply("next", self.current())

    def back(self) -> Reply:
        if self.step == 1:
            return Reply("back", f"This is the first step. {self.current()}")
        self.step -= 1
        return Reply("back", self.current())

    def repeat(self) -> Reply:
        return Reply("repeat", self.current())

    def how_much(self, asked: str) -> Reply:
        """The quantity, only as the recipe's own ingredient lines give it, every one that matches: a
        guess at which was meant could be wrong (decision 037). A question that holds a listed name in
        another form isn't told "not found": the recipe has it (decision 028)."""
        if found := self.recipe.find(asked):
            lines = "; and ".join(ingredient.line for ingredient in found)
            return Reply("how_much", f"The ingredient list says: {lines}.", source=lines)
        if self.recipe.lists_part_of(asked):
            return Reply("not_understood", NOT_UNDERSTOOD_REPLY)
        return Reply("not_found", NOT_FOUND_REPLY)

    def start_timer(self, now_ns: int) -> Reply:
        """Start the current step's timer, its length as the step's text gives it. `now_ns` is the
        caller's monotonic clock: the core reads none (decision 025)."""
        # One past its end runs no more, even with its end still to be told.
        running = next((timer for timer in self._running(now_ns) if timer.step == self.step), None)
        if running is not None:
            return Reply("timer_running", f"The {running.name} is already running: {_left(running, now_ns)} left.")
        text = self.recipe.steps[self.step - 1]
        length = length_in(text)
        if length is None:
            return Reply("timer_none", NO_TIME_REPLY)
        ends_ns = now_ns + length.seconds * _NS
        timer = Timer(f"step {self.step} timer", self.step, length.seconds, length.said, ends_ns)
        self.timers.append(timer)
        told = f"Timer started for step {self.step}: {spoken(length.seconds)}.{timer.ranged()}"
        return Reply("timer_start", f"{told} {ONLY_FIRST_REPLY}" if gives_several(text) else told)

    def _running(self, now_ns: int) -> list[Timer]:
        """The timers with time left, the next to end first; of two at the same moment, the lower step's."""
        running = [timer for timer in self.timers if now_ns < timer.ends_ns]
        return sorted(running, key=lambda timer: (timer.ends_ns, timer.step))

    def time_left(self, now_ns: int) -> Reply:
        """How long each timer has left (decision 044)."""
        told = [f"The {timer.name} has {_left(timer, now_ns)} left." for timer in self._running(now_ns)]
        return Reply("timer_left", " ".join(told) or NO_TIMER_REPLY)

    def next_end_ns(self, after_ns: int = -1) -> int | None:
        """When the next timer ends, which may have passed, among those that end after `after_ns`;
        None with no such timer."""
        return min((timer.ends_ns for timer in self.timers if timer.ends_ns > after_ns), default=None)

    def timer_done(self, now_ns: int) -> End | None:
        """The earliest end that `now_ns` has reached, each told once: call it until it gives None.
        Of two at the same moment, the lower step's is first (decision 043)."""
        ended = min(self.timers, key=lambda timer: (timer.ends_ns, timer.step), default=None)
        if ended is None or now_ns < ended.ends_ns:
            return None
        self.timers.remove(ended)
        return End(ended, f"The {ended.name} is done.{ended.ranged()}")
