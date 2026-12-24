"""The cook's words to one session action, by fixed rules with no model (decision 005)."""

import re

from cooking.recipe import Recipe
from cooking.session import Reply, Session

UNKNOWN_REPLY = "I can't do that yet."

_PHRASES = {
    "next": ("next", "next step"),
    "back": ("back", "go back", "previous"),
    "repeat": ("repeat", "repeat that", "again"),
    # Only the forms speech-to-text hears reliably (decision 024, updated 2026-12-14).
    "timer": ("start the timer", "set a timer"),
}
_ACTIONS = {phrase: action for action, phrases in _PHRASES.items() for phrase in phrases}
_HOW_MUCH = re.compile(r"how much (?P<name>.+?)(?: do i need)?")


def normalize(said: str) -> str:
    """Lower case and trimmed, with trailing punctuation and repeated spaces removed."""
    text = re.sub(r"[.!?,;:]+$", "", said.strip().lower()).strip()
    return re.sub(r"\s+", " ", text)


def _asked_how_much(text: str, recipe: Recipe) -> str | None:
    """What a "how much" asks about, or None when it doesn't seem meant for the assistant: it has
    neither "I" nor a listed name, and is longer than "how much olive oil" (decision 028)."""
    asked = _HOW_MUCH.fullmatch(text)
    if asked is None or asked["name"] == "do i need":
        return None
    name = asked["name"]
    meant = re.search(r"\bi\b", text) or recipe.names_ingredient(name) or len(name.split()) <= 2
    return name if meant else None


def is_command(said: str, recipe: Recipe) -> bool:
    """Whether `respond` would take `said` as a command, without changing any session."""
    text = normalize(said)
    return text in _ACTIONS or _asked_how_much(text, recipe) is not None


def respond(session: Session, said: str, *, now_ns: int) -> Reply:
    """The only path from the cook's words to a change in the session. `now_ns` is the caller's
    monotonic clock, for the timer: the core reads none (decision 025)."""
    text = normalize(said)
    if (asked := _asked_how_much(text, session.recipe)) is not None:
        return session.how_much(asked)
    match _ACTIONS.get(text):
        case "next":
            return session.next()
        case "back":
            return session.back()
        case "repeat":
            return session.repeat()
        case "timer":
            return session.start_timer(now_ns)
        case _:
            return Reply("unknown", UNKNOWN_REPLY)
