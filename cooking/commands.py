"""The cook's words to one session action, by fixed rules with no model (decision 005)."""

import re

from cooking.recipe import Recipe
from cooking.session import NOT_UNDERSTOOD_REPLY, Reply, Session

UNKNOWN_REPLY = "I can't do that yet."

_PHRASES = {
    "next": ("next", "next step"),
    "back": ("back", "go back", "previous"),
    "repeat": ("repeat", "repeat that", "again"),
    "which_step": ("what step am i on", "which step am i on", "what step is this"),
    # Only the forms speech-to-text hears reliably (decision 024, updated 2026-12-14).
    "timer": ("start the timer", "set a timer"),
    "timer_left": (
        "how long is left",
        "how long is left on the timer",
        "how much time is left",
        "check the timer",
        "check the timers",
    ),
}
# "Stop the timer", or one by its step: speech-to-text writes the number as a digit or a word (decision 044).
_STOP = re.compile(
    r"(?:stop|cancel) (?:the timer(?: for step (?P<last>\d+|[a-z]+))?|(?:the )?step (?P<first>\d+|[a-z]+) timer)"
)
_NUMBERS = {
    word: number
    for number, word in enumerate(
        "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen twenty".split(),
        1,
    )
}
_ACTIONS = {phrase: action for action, phrases in _PHRASES.items() for phrase in phrases}
# The ten forms of decision 038. Any other ending may ask what the recipe can't say: "how much butter is left".
_HOW_MUCH = re.compile(r"how (?:much|many) (?P<name>.+?)(?: do i (?:need|use|add|put in))?")
# "How much do I put in?", "How many minutes?": the word after "how much" shows no ingredient is named.
_NOTHING_NAMED = re.compile(
    r"(?:longer|times?|seconds?|minutes?|hours?|steps?|do|does|did|should|can|could|would|will|is|are|was)\b"
)
_QUESTION_WORD = re.compile(r"(?:how|what|when|which|who|where|why|can|do|should|is)\b")
_THE_COOK = re.compile(r"\bi\b")
# Speech-to-text joins background speech and the cook's words with a full stop or a comma alike.
_CLAUSE_END = re.compile(r"(?<=[.!?,;])\s+")


def normalize(said: str) -> str:
    """Lower case and trimmed, with trailing punctuation and repeated spaces removed."""
    text = re.sub(r"[.!?,;:]+$", "", said.strip().lower()).strip()
    return re.sub(r"\s+", " ", text)


def clauses(said: str) -> list[str]:
    """The sentences and clauses of `said`, in order."""
    return _CLAUSE_END.split(said.strip())


def _asked_how_much(text: str, recipe: Recipe) -> str | None:
    """What a "how much" asks about, or None when it names nothing, or doesn't seem meant for the
    assistant: it has neither "I" nor a listed name, and is longer than "how much olive oil"
    (decision 028)."""
    asked = _HOW_MUCH.fullmatch(text)
    if asked is None or _NOTHING_NAMED.match(asked["name"]):
        return None
    name = asked["name"]
    meant = _THE_COOK.search(text) or recipe.lists_part_of(name) or len(name.split()) <= 2
    return name if meant else None


def _asked_to_stop(text: str) -> tuple[bool, int | None]:
    """Whether `text` asks to stop a timer, and the step it names, if any."""
    asked = _STOP.fullmatch(text)
    if asked is None or (named := asked["first"] or asked["last"]) is None:
        return asked is not None, None
    step = int(named) if named.isdecimal() else _NUMBERS.get(named)
    return step is not None, step


def is_command(said: str, recipe: Recipe) -> bool:
    """Whether the assistant can do what `said` asks: a listed phrase, or "how much" of a listed
    ingredient. Changes no session."""
    text = normalize(said)
    asked = _asked_how_much(text, recipe)
    return text in _ACTIONS or _asked_to_stop(text)[0] or (asked is not None and bool(recipe.find(asked)))


def is_question(clause: str, recipe: Recipe) -> bool:
    """Whether one clause seems to ask the assistant something it can't answer: a "how much", or a
    question word with "I" or the name of a listed ingredient (decision 028)."""
    if is_command(clause, recipe):
        return False
    text = normalize(clause)
    if _asked_how_much(text, recipe) is not None:
        return True
    return bool(_QUESTION_WORD.match(text) and (_THE_COOK.search(text) or recipe.names_ingredient(text)))


def last_question(said: str, recipe: Recipe) -> str | None:
    """The last clause of `said` that is a question, if any."""
    return next((clause for clause in reversed(clauses(said)) if is_question(clause, recipe)), None)


def respond(session: Session, said: str, *, now_ns: int) -> Reply:
    """The only path from the cook's words to a change in the session. `now_ns` is the caller's
    monotonic clock, for the timer: the core reads none (decision 025)."""
    recipe = session.recipe
    clause = said if is_command(said, recipe) else last_question(said, recipe)
    if clause is None:
        return Reply("unknown", UNKNOWN_REPLY)
    text = normalize(clause)
    if (asked := _asked_how_much(text, recipe)) is not None:
        return session.how_much(asked)
    stops, step = _asked_to_stop(text)
    if stops:
        return session.stop_timer(step, now_ns)
    match _ACTIONS.get(text):
        case "next":
            return session.next()
        case "back":
            return session.back()
        case "repeat":
            return session.repeat()
        case "which_step":
            return session.which_step()
        case "timer":
            return session.start_timer(now_ns)
        case "timer_left":
            return session.time_left(now_ns)
        case _:  # no command, so the question found above
            return Reply("not_understood", NOT_UNDERSTOOD_REPLY)
