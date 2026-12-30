"""One cook's place in one recipe. No input or output (decision 006): callers pass words in
and get a reply back."""

from dataclasses import dataclass

from cooking.recipe import Recipe
from cooking.timer import Timer, gives_several, length_in, spoken, timed_sentence

# Replies to a question with no answer. Neither echoes the cook's words, so a number or unit they
# said is never repeated back as if the recipe gave it (step 001, AC 7).
NOT_FOUND_REPLY = "I didn't find that ingredient."
NOT_UNDERSTOOD_REPLY = "I didn't understand that question."
UNANSWERED = ("not_found", "not_understood")  # the actions of those two
NO_TIME_REPLY = "The recipe gives no time for this step."
ONLY_FIRST_REPLY = "This step gives more than one time, and I can only time the first."
NO_TIMER_REPLY = "No timer is running."
_NS = 1_000_000_000
_JUST_ENDED_NS = 30 * _NS  # how long "stop the timer" may still mean the one that ended (decision 044)


def _left(timer: Timer, now_ns: int) -> str:
    """The time left as the cook is told it: to the nearest minute, since an exact time is old by the
    time it is heard, or in seconds under a minute (decision 044)."""
    seconds = -(-(timer.ends_ns - now_ns) // _NS)  # rounded up: never less than there is
    return spoken(seconds) if seconds < 60 else f"about {spoken((seconds + 30) // 60 * 60)}"


def _named(timers: list[Timer], doing: str) -> str:
    """ "The step 3 timer and the step 5 timer are running." """
    *others, last = [f"the {timer.name}" for timer in timers]
    told = f"{', '.join(others)} and {last} are" if others else f"{last} is"
    return f"{told[0].upper()}{told[1:]} {doing}."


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
        self._told_last: tuple[Timer, int] | None = None  # the last end told, and when
        self._started_ns = -1  # when the last timer was started

    @property
    def total(self) -> int:
        return len(self.recipe.steps)

    def place(self) -> str:
        return f"Step {self.step} of {self.total}"

    def current(self) -> str:
        return f"{self.place()}: {self.recipe.steps[self.step - 1]}"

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

    def which_step(self) -> Reply:
        """The step's number alone: "repeat" reads the step out."""
        return Reply("which_step", f"{self.place()}.")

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
        running = next((timer for timer in self.running(now_ns) if timer.step == self.step), None)
        if running is not None:
            return Reply("timer_running", f"The {running.name} is already running: {_left(running, now_ns)} left.")
        text = self.recipe.steps[self.step - 1]
        length = length_in(text)
        if length is None:
            return Reply("timer_none", NO_TIME_REPLY)
        ends_ns = now_ns + length.seconds * _NS
        name = f"step {self.step} timer"
        timer = Timer(name, self.step, length.seconds, length.said, ends_ns, timed_sentence(text))
        self.timers.append(timer)
        self._started_ns = now_ns  # from here on, "stop the timer" means one that runs
        told = f"Timer started for step {self.step}: {spoken(length.seconds)}.{timer.ranged()}"
        return Reply("timer_start", f"{told} {ONLY_FIRST_REPLY}" if gives_several(text) else told)

    def running(self, now_ns: int) -> list[Timer]:
        """The timers with time left, the next to end first; of two at the same moment, the lower step's."""
        running = [timer for timer in self.timers if now_ns < timer.ends_ns]
        return sorted(running, key=lambda timer: (timer.ends_ns, timer.step))

    def time_left(self, now_ns: int) -> Reply:
        """How long each timer has left (decision 044)."""
        told = [f"The {timer.name} has {_left(timer, now_ns)} left." for timer in self.running(now_ns)]
        return Reply("timer_left", " ".join(told) or NO_TIMER_REPLY)

    def stop_timer(self, step: int | None, now_ns: int) -> Reply:
        """Stop the timer of `step` or, with none named, the only one running. When it isn't clear which
        is meant, none is stopped, since the time it has counted would be lost (decision 044)."""
        running, ended = self.running(now_ns), self._just_ended(now_ns)
        if step is not None:
            if named := [timer for timer in running if timer.step == step]:
                return self._stop(named[0])
            if ended is not None and ended.step == step:
                return Reply("timer_not_stopped", f"The {ended.name} is already done.")
            return Reply("timer_not_stopped", f"The step {step} timer isn't running.")
        if ended is not None:
            still = f" {_named(running, 'still running')}" if running else ""
            return Reply("timer_not_stopped", f"The {ended.name} is already done.{still}")
        if not running:
            return Reply("timer_not_stopped", NO_TIMER_REPLY)
        if len(running) == 1:
            return self._stop(running[0])
        example = f'Say which one, such as "stop the {running[0].name}".'
        return Reply("timer_not_stopped", f"{_named(running, 'running')} {example}")

    def _stop(self, timer: Timer) -> Reply:
        self.timers.remove(timer)
        return Reply("timer_stop", f"The {timer.name} is stopped.")

    def _just_ended(self, now_ns: int) -> Timer | None:
        """The timer whose end the cook has just heard, or is about to: "stop the timer" probably means
        that one."""
        untold = [timer for timer in self.timers if self._started_ns < timer.ends_ns <= now_ns]
        if untold:
            return max(untold, key=lambda timer: (timer.ends_ns, timer.step))
        if self._told_last is None or now_ns - self._told_last[1] >= _JUST_ENDED_NS:
            return None
        # An end may be told after a start that came later: the cook was speaking (decision 043).
        return self._told_last[0] if self._told_last[0].ends_ns > self._started_ns else None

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
        self._told_last = (ended, now_ns)
        return End(ended, f"The {ended.name} is done.{ended.ranged()}")
