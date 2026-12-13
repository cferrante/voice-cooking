"""One cook's place in one recipe. No input or output (decision 006): callers pass words in
and get a reply back."""

from dataclasses import dataclass

from cooking.recipe import Recipe

# The reply when the recipe has no such ingredient. It doesn't echo the cook's words, so a
# number or unit they said is never repeated back as if the recipe gave it (AC 7).
NOT_IN_RECIPE_REPLY = "The recipe doesn't say how much of that."


@dataclass(frozen=True)
class Reply:
    action: str  # what the session did: start, next, back, repeat, ...
    text: str  # what the cook is told
    source: str | None = None  # the recipe line an answer quotes, shown beside it later


class Session:
    def __init__(self, recipe: Recipe) -> None:
        self.recipe = recipe
        self.step = 1  # 1-based, as the cook hears it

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
