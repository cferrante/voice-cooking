# Step 005: truthful replies

## Status

Approved

## Outcome

A home cook is never told that the recipe is silent when it isn't, and a cook who asks a question
the assistant can't answer hears so, where before there was silence. Background speech still gets
almost no replies.

**Background speech** here means talk in the room that isn't meant for the assistant, such as a
conversation between other people. For testing only, a television simulates that conversation: it gives
steady, varied speech, and anyone can repeat the test without a second person.

## Scope

| Part | What it does |
|---|---|
| "How much" with no match | The reply says what the assistant knows: "I didn't find that ingredient." It is true when the recipe has no such ingredient, and when its name was misheard. A question that does name a listed ingredient, in a form the rules can't read, gets the reply in the next row instead |
| A question that isn't understood | By voice and in text mode, the reply is "I didn't understand that question." Fixed rules decide what counts as a question to the assistant ([decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md)) |
| Playing replies | Only a command the assistant can carry out, or the timer's end, cuts a reply short. The reply to any other question waits until the one playing ends |
| Turn log | The log is studied to tune the rules: which questions they miss, and which background speech they answer. So each case gets its own label (its "action"):<br>• `not_found`: "how much" named no listed ingredient. It replaces `not_in_recipe`, which was wrong for "How much butter do I put in?": butter is in the recipe<br>• `not_understood`: new, for a question that isn't understood |
| README | The table of what the assistant says, and its example, give the new replies |

## Out of scope

| Left out | Taken up in |
|---|---|
| Answering a question in the cook's own words ("How much butter do I put in?") | M2: a later step, with a set of test questions that starts from the five that failed |
| New forms of a command, "how many eggs?" included | M2, with the step above |
| A wake word | A later milestone, as [decision 019](../../decisions/019-voice-answers-commands-only.md) leaves it |
| Showing that the microphone is silent or too quiet | M2: the next step |
| Recognising the cook's voice | Not planned: it needs another model, and it stores something personal about the cook |
| Saving audio to check later | Not planned: it would record everyone in the room, while the turn log keeps only text |
| Labelling a turn "probably background" in the log | Not planned: the label would come from the same rules it is meant to test. A person can mark a copy of the log |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | The built-in recipe | The cook asks "how much" of something that isn't a listed ingredient: "flour", or "flour do I put in" | The reply is "I didn't find that ingredient.", with no quantity and none of the cook's words; the step doesn't change; the action is `not_found` |
| 2 | The built-in recipe | The cook asks "how much" of a listed ingredient, in a form the rules accept | The reply is the recipe's line, as before |
| 3 | Voice or text mode | The cook asks "How many eggs do I use?", "How long do I cook it for?" or "How much butter do I put in?" | The reply is "I didn't understand that question."; the step and the timer don't change; the action is `not_understood` |
| 4 | An utterance that holds a command and a question the assistant can't answer | It is heard | Only the command is answered, whichever comes first |
| 5 | Speech that is neither a command nor a question to the assistant | It is heard by voice | It gets no spoken reply and is logged as `unknown`, as before. "How much does it cost?" is one such.<br/><br/>Pass: each of decision 028's 43 sentences is answered, or not, as in its trial: 19 of the cook's 24 and 5 of the 19 background ones get a reply. This shows that the code follows the rule chosen, not that the rule is good enough: criterion 10 tests that |
| 6 | A reply playing | A question the assistant can't answer is heard, `not_understood` or `not_found` | The reply plays to its end, then the new reply is spoken; their audio never mixes. Tested with stand-in speech, plus a manual check |
| 7 | The reply of criterion 6 waiting | The cook says a command, or the timer ends | The waiting reply is dropped, and the command's reply or the announcement plays. The dropped turn is logged once, with its action and an empty reply, since the cook was told nothing. A newer question's reply replaces a waiting one in the same way |
| 8 | The page connected | A question that isn't understood is heard | The page shows what was heard, as a question, and the reply |
| 9 | Text mode | A typed line is neither a command nor a question | The reply is "I can't do that yet.", as before |
| 10 | Background conversation, simulated for the test by a television near the microphone for ten minutes | The agent runs, nobody speaks to it, and `TURN_LOG` gives the test its own turn log | Manual check, run by a person.<br/><br/>Pass: at most two voice turns have an action other than `unknown`. Each is a mistake: an unwanted reply, or a command heard by mistake.<br/><br/>Fail: the step stays open while a stricter rule is tried, where a question must start with a name for the assistant: "Chef, how many eggs do I use?"<br/><br/>The plan records the counts. The test's turn log isn't committed: it can hold other people's words. |

## When it goes wrong

| Case | What the person sees | Criterion |
|---|---|---|
| A question about something that isn't in the recipe | "I didn't find that ingredient." | 1 |
| A "how much" that names a listed ingredient in a form the rules can't read: "How much butter do I put in?" | "I didn't understand that question.", so the cook isn't told that butter is missing | 3 |
| An ingredient's name misheard: "How much better?" for "butter" | "I didn't find that ingredient.", which stays true; the page shows the words heard | 1 |
| A question the rules don't recognise as one: "How hot should the pan be?" | By voice, silence, as before; the page shows the words heard | 5 |
| Someone else in the room asks a question the rules accept | One short reply that the cook didn't ask for; no reply is cut short and the step doesn't change | 6, 10 |
| The cook isn't heard at all | Silence. Showing it on the page is the next step | None |

## Constraints

| Constraint | Limit |
|---|---|
| Downloads | None: no new package, model or tool |
| Session core | `cooking/` keeps no input or output and the standard library only ([decision 006](../../decisions/006-session-core-without-io.md)) |
| Rules | Fixed, with no model and no closest match ([decision 005](../../decisions/005-commands-matched-by-rules.md)) |
| Tests | Every criterion not marked manual is a test in `make verify-fast` |
| Cost | None in money |

## Decisions

| Decision | Record |
|---|---|
| Which questions get a reply, and why that reply waits. It changes [decision 019](../../decisions/019-voice-answers-commands-only.md) in part | [028](../../decisions/028-questions-answered-by-rule-and-wait.md) |
