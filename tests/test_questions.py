"""Which questions get a reply: step 005, by the rule of decision 028."""

import pytest

from cooking.commands import UNKNOWN_REPLY, respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import NOT_UNDERSTOOD_REPLY, Session

# The 43 sentences of decision 028's trial, each with whether the rule answers it, the ones it gets
# wrong included. They check that the code follows the rule, not that the rule is good enough.
COOK = {
    # Answered.
    "How much butter do I put in?": True,
    "How much milk do I put in?": True,
    "How much eggs do I put in?": True,
    "How many eggs do I use?": True,
    "How long do I cook it for?": True,
    "What step am I on?": True,
    "What do I do next?": True,
    "When do I add the milk?": True,
    "How many eggs?": True,
    "Do I stir it?": True,
    "Can I use olive oil?": True,
    "Okay, how long do I cook it for?": True,
    "Which pan should I use?": True,
    "Can I use oil instead?": True,
    "Do I need to stir it now?": True,
    "Should the butter be brown?": True,
    "When should I take it off the heat?": True,
    "How do I know when the eggs are done?": True,
    "Where do I put the chives?": True,
    # Not answered.
    "How hot should the pan be?": False,
    "What's next?": False,
    "So how many eggs do I use?": False,
    "Is it ready yet?": False,
    "What does whisk mean?": False,
}
BACKGROUND = {
    # Answered.
    "What am I going to do?": True,
    "How do I look?": True,
    "What did I tell you?": True,
    "How can I help you?": True,
    "What do I have to do to make you listen?": True,
    # Not answered.
    "How long have you been here?": False,
    "What do you want?": False,
    "How are you?": False,
    "What happened?": False,
    "When will you be back?": False,
    "Which one is it?": False,
    "What are you doing tonight?": False,
    "How was your day at work?": False,
    "When does the match start?": False,
    "Do you want to watch something else?": False,
    "Can you believe he said that?": False,
    "Which one of you did this?": False,
    "Is anybody home?": False,
    "Should we call the police?": False,
}


def answered(said: str) -> bool:
    return respond(Session(SCRAMBLED_EGGS), said, now_ns=0).action in ("not_understood", "not_found")


@pytest.mark.parametrize(("said", "expected"), [*COOK.items(), *BACKGROUND.items()])
def test_each_sentence_is_answered_or_not_as_in_the_trial(said: str, expected: bool) -> None:  # AC 5
    assert answered(said) == expected


def test_the_totals_are_the_ones_in_decision_028() -> None:  # AC 5
    assert (sum(map(answered, COOK)), len(COOK)) == (19, 24)
    assert (sum(map(answered, BACKGROUND)), len(BACKGROUND)) == (5, 19)


@pytest.mark.parametrize(
    "said",
    [
        *("How many eggs do I use?", "How long do I cook it for?", "How much butter do I put in?"),
        *("how much do I need?", "WHERE DO I PUT THE CHIVES", "Okay, how long do I cook it for?"),
        *("What if I'm out of milk?", "Is the black pepper ground?"),
    ],
)
def test_a_question_is_told_it_was_not_understood(said: str) -> None:  # AC 3
    session = Session(SCRAMBLED_EGGS)
    session.step = 5
    session.start_timer(0)
    timer = session.timer
    reply = respond(session, said, now_ns=0)
    assert (reply.action, reply.text) == ("not_understood", NOT_UNDERSTOOD_REPLY)
    assert session.step == 5 and session.timer is timer


@pytest.mark.parametrize(
    "said",
    [
        *("Sing a song", "I like eggs.", "Add the butter.", "However I try, eggs stick.", "Island life"),
        *("What is the eggplant for?", "How is it going?", "Good night. Next."),
    ],
)
def test_a_typed_line_that_is_no_question_gets_the_fixed_reply(said: str) -> None:  # AC 9
    reply = respond(Session(SCRAMBLED_EGGS), said, now_ns=0)
    assert (reply.action, reply.text) == ("unknown", UNKNOWN_REPLY)


@pytest.mark.parametrize("said", ["Okay, how much flour?", "Next. How much flour?"])
def test_a_typed_question_after_other_words_gets_its_own_reply(said: str) -> None:  # AC 1
    # A typed line is a command only when the whole line is one, so this "next" moves nothing.
    session = Session(SCRAMBLED_EGGS)
    assert respond(session, said, now_ns=0).action == "not_found"
    assert session.step == 1
