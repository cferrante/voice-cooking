"""The cook's words to one session action, by fixed rules with no model (decision 005)."""

import re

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


def is_command(said: str) -> bool:
    """Whether `respond` would take `said` as a command, without changing any session."""
    text = normalize(said)
    asked = _HOW_MUCH.fullmatch(text)
    return text in _ACTIONS or (asked is not None and asked["name"] != "do i need")


def respond(session: Session, said: str, *, now_ns: int) -> Reply:
    """The only path from the cook's words to a change in the session. `now_ns` is the caller's
    monotonic clock, for the timer: the core reads none (decision 025)."""
    text = normalize(said)
    if (asked := _HOW_MUCH.fullmatch(text)) and asked["name"] != "do i need":
        return session.how_much(asked["name"])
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
