"""One cook's place in one recipe. No input or output (decision 006): callers pass words in
and get a reply back."""

from dataclasses import dataclass

from cooking.recipe import Recipe
from cooking.timer import Timer, length_in, spoken

# The reply when the recipe has no such ingredient. It doesn't echo the cook's words, so a
# number or unit they said is never repeated back as if the recipe gave it (AC 7).
NOT_IN_RECIPE_REPLY = "The recipe doesn't say how much of that."
NO_TIME_REPLY = "The recipe gives no time for this step."
_NS = 1_000_000_000


@dataclass(frozen=True)
class Reply:
    action: str  # what the session did: start, next, back, repeat, ...
    text: str  # what the cook is told
    source: str | None = None  # the recipe line an answer quotes, shown beside it later


class Session:
    def __init__(self, recipe: Recipe) -> None:
        self.recipe = recipe
        self.step = 1  # 1-based, as the cook hears it
        self.timer: Timer | None = None  # one at a time (decision 024)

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
        """The quantity, only as the recipe's own ingredient line gives it."""
        for ingredient in self.recipe.ingredients:
            if ingredient.called(asked):
                return Reply("how_much", f"The recipe says: {ingredient.line}.", source=ingredient.line)
        return Reply("not_in_recipe", NOT_IN_RECIPE_REPLY)

    def start_timer(self, now_ns: int) -> Reply:
        """Start the one timer for the current step, its length as the step's text gives it.
        `now_ns` is the caller's monotonic clock: the core reads none (decision 025)."""
        if self.timer is not None and now_ns < self.timer.ends_ns:  # one past its end runs no more
            left = -(-(self.timer.ends_ns - now_ns) // _NS)  # rounded up: never less than there is
            return Reply("timer_running", f"The step {self.timer.step} timer is already running: {spoken(left)} left.")
        length = length_in(self.recipe.steps[self.step - 1])
        if length is None:
            return Reply("timer_none", NO_TIME_REPLY)
        self.timer = Timer(self.step, length.seconds, length.said, now_ns + length.seconds * _NS)
        return Reply(
            "timer_start", f"Timer started for step {self.step}: {spoken(length.seconds)}.{self.timer.ranged()}"
        )

    def timer_done(self, now_ns: int) -> Reply | None:
        """The timer's end, once, when `now_ns` has reached it; None before, and after."""
        if self.timer is None or now_ns < self.timer.ends_ns:
            return None
        ended, self.timer = self.timer, None
        return Reply("timer_done", f"The step {ended.step} timer is done.{ended.ranged()}")
