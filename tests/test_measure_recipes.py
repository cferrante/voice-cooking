"""The recipe check: AC 26 of step 008. Each recipe here is written for it, and most have one fault."""

import io
import json
from typing import Any

import pytest

from cooking.session import End, Reply, Session
from measure.__main__ import main
from measure.recipes import Checked, check
from tests.mealie_server import OTHER_ID, SHARE_ID, mealie_server


def reply(lines: list[Any], steps: list[Any], **more: object) -> dict[str, Any]:
    """A recipe as Mealie gives it; a line or a step is its text, or Mealie's own fields for it."""
    return {
        "id": "1",
        "name": "Soup",
        "orgURL": "https://www.example.com/soup",
        "recipeIngredient": [{"display": x, "food": None} if isinstance(x, str) else x for x in lines],
        "recipeInstructions": [{"title": "", "text": x} if isinstance(x, str) else x for x in steps],
    } | more


GOOD = reply(["2 cups carrots", "1 ½ tbsp olive oil", "salt and pepper to taste"], ["Chop.", "Boil for 20 minutes."])


def test_a_recipe_with_no_fault() -> None:  # AC 26
    assert check(GOOD) == Checked(
        website="example.com", steps=2, mealie_steps=2, ingredients=3, mealie_ingredients=3, own_line=3
    )


@pytest.mark.parametrize(
    ("lines", "steps", "changed"),
    [
        # An amount that can't be said, in a line or a step.
        (["7/9 cup oil"], ["Mix."], {"unsaid": 1}),
        (["1 cup oil"], ["Add 7/9 of it, then 2 c more."], {"unsaid": 1}),
        (["1 cup oil $0.18", "1 pound leeks ($2.57)"], ["Mix."], {"unsaid": 2}),  # "dollar two point five seven"
        (["2 c flour"], ["Mix."], {"unsaid": 1}),
        (["2 T sugar"], ["Mix."], {"unsaid": 1}),
        # Amounts that can.
        (
            ["1/2 cup oil", "200g rice", "2-3 leeks", "1 (15 oz) can beans", "4 pounds (1.8 kg) beef"],
            ["Bake at 350°F in a 9x13 pan."],
            {},
        ),
        # A time that the timer can't use.
        (["1 cup oil"], ["Fry for five minutes."], {"untimed": 1}),
        (["1 cup oil"], ["Bake 1 hour 20 minutes.", "Rest 10 mins."], {"untimed": 2}),
        (["1 cup oil"], ["Fry for 5 minutes.", "Add the second layer.", "Serve."], {}),
        (["1 cup oil"], ["Blend for a few seconds."], {"untimed": 1}),
        (["1 cup oil"], ["Simmer for 1-1/2 hours."], {"untimed": 1}),
        (["1 cup oil"], ["Simmer for 2 1/2 to 3 hours."], {}),
        # A step with several times, of which only the first is timed (step 009, AC 26).
        (["1 cup oil"], ["Fry for 5 minutes, then bake for 1 hour.", "Rest for 2 to 3 minutes."], {"several": 1}),
        (["1 cup oil"], ["Fry for five minutes, then 5 minutes, then 6 minutes."], {"several": 1}),
        (["1 cup oil"], ["Bake 1 hour 20 minutes, then rest 5 minutes."], {"untimed": 1}),  # it has no timer
        # The number is said, and the unit after it isn't.
        (["1/2 T sugar", "1 1/2 T honey", "1/2 c milk", "1/3 c oil"], ["Mix."], {"unsaid": 4}),
        (["1/2in ginger", "1/3rd cup milk", "oil £2.50"], ["Mix."], {"unsaid": 3}),
        # An ingredient that can't be asked for.
        (["1 cup"], ["Mix."], {"own_line": 0}),
        (["1 cup oil", "2 cans"], ["Mix."], {"own_line": 1}),
        (["15 ounces diced tomatoes with juices", "1 onion cut into rings"], ["Mix."], {}),
        (["4 pounds (1.8 kg) cut into 3-inch pieces"], ["Mix."], {"own_line": 0}),  # it names no ingredient
        # Another ingredient has exactly that name, so only its line is read out.
        (["1 red onion", {"display": "1 tsp powder", "food": {"name": "red onion"}}], ["Mix."], {"own_line": 1}),
        # Its name in Mealie is asked for, not the words of its line.
        ([{"display": "2 cans", "food": {"name": "beans"}}], ["Mix."], {}),
    ],
)
def test_each_fault_is_counted(lines: list[Any], steps: list[Any], changed: dict[str, int]) -> None:  # AC 26
    clean = {"own_line": len(lines), "unsaid": 0, "untimed": 0, "several": 0, "made_up": 0}
    found = check(reply(lines, steps))
    assert {name: getattr(found, name) for name in clean} == clean | changed
    assert len(found.faults) == len(lines) - found.own_line + found.unsaid + found.untimed + found.several


def test_what_mealie_shows_is_counted_apart_from_what_is_loaded(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 26
    # An empty step or line holds nothing to show, so it isn't missing.
    found = check(reply(["1 cup oil", " "], ["Mix.", "", "Bake."]))
    assert (found.steps, found.mealie_steps, found.ingredients, found.mealie_ingredients) == (2, 2, 1, 1)
    monkeypatch.setattr("mealie.reply._steps", lambda _given: ("Mix.",))  # a step is lost
    found = check(GOOD)
    assert (found.steps, found.mealie_steps) == (1, 2) and not found.is_whole


@pytest.mark.parametrize(
    ("method", "broken"),
    [
        ("how_much", lambda _session, _asked: Reply("how_much", "The ingredient list says: 5 cups carrots.")),
        ("current", lambda _session: "Step 1 of 2: Boil for 40 minutes."),
        ("start_timer", lambda _session, _now: Reply("timer_start", "Timer started for step 2: 40 minutes.")),
        ("timer_done", lambda session, _now: End(session.timers.pop(), "The step 9 timer is done.")),
        ("time_left", lambda _session, _now: Reply("timer_left", "The step 2 timer has about 40 minutes left.")),
        ("which_step", lambda _session: Reply("which_step", "Step 9 of 9.")),
    ],
)
def test_a_made_up_reply_is_found(method: str, broken: Any, monkeypatch: pytest.MonkeyPatch) -> None:  # AC 26
    monkeypatch.setattr(Session, method, broken)
    assert check(GOOD).made_up > 0


@pytest.mark.parametrize("website", [None, "", "not a link", "https://[broken"])
def test_a_recipe_from_no_website(website: str | None) -> None:
    assert check(reply(["1 cup oil"], ["Mix."], orgURL=website)).website == "None given"


def run(argv: list[str], pasted: str = "") -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = main(["recipes", *argv], out, stderr=err, stdin=io.StringIO(pasted))
    return code, out.getvalue(), err.getvalue()


def test_the_command_checks_each_link_and_prints_only_counts() -> None:  # AC 18, AC 26
    with mealie_server() as mealie:
        mealie.answer = lambda h: h.reply(200, json.dumps(GOOD))
        given = run([mealie.link(), mealie.link(OTHER_ID)])
        pasted = run([], f"{mealie.link()}\n\n  {mealie.link(OTHER_ID)}\n")
    assert given[0] == 0 and given[1] == pasted[1]
    assert given[1].splitlines()[2:] == [
        "| 1 | example.com | 2 of 2 | 3 of 3 | 3 of 3 | 0 | 0 | 0 | 0 |",
        "| 2 | example.com | 2 of 2 | 3 of 3 | 3 of 3 | 0 | 0 | 0 | 0 |",
    ]
    assert "one line" in pasted[2] and given[2] == ""


def test_a_fault_is_shown_only_when_asked_for() -> None:  # the text belongs to the website
    with mealie_server() as mealie:
        mealie.answer = lambda h: h.reply(200, json.dumps(reply(["7/9 cup oil"], ["Fry for five minutes."])))
        code, counts, _ = run([mealie.link()])
        _, shown, _ = run(["--faults", mealie.link()])
    assert code == 0  # counted for a later step, not a failure
    assert "oil" not in counts and "five minutes" not in counts
    assert "1: can't say: 7/9 cup oil" in shown and "1: no timer: Fry for five minutes." in shown


def test_a_recipe_that_doesnt_load_is_reported_and_the_rest_are_checked() -> None:  # AC 18, AC 26
    with mealie_server() as mealie:  # it knows one of the two
        code, out, err = run([mealie.link(OTHER_ID), mealie.link()])
    assert code == 1
    assert "1: not loaded: Mealie doesn't know this link" in err
    assert out.splitlines()[-1].startswith("| 2 | None given | 2 of 2 | 2 of 2 |")
    assert SHARE_ID not in out + err and OTHER_ID not in out + err


def test_a_made_up_reply_fails_the_command(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 26
    monkeypatch.setattr(Session, "how_much", lambda _session, _asked: Reply("how_much", "About 5 cups."))
    with mealie_server() as mealie:
        code, out, _ = run([mealie.link()])
    assert code == 1 and not out.splitlines()[-1].endswith("| 0 |")


def test_a_lost_step_fails_the_command(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 26
    monkeypatch.setattr("mealie.reply._steps", lambda _given: ("Mix.",))
    with mealie_server() as mealie:
        code, out, _ = run([mealie.link()])
    assert code == 1 and "| 1 of 2 |" in out


def test_no_link_at_all_is_an_error() -> None:
    code, out, err = run([], "\n")
    assert code == 2 and out == "" and "link" in err
