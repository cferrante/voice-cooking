# Step 009: several named timers

## Status

Approved

## Outcome

A cook runs a timer for each step that needs one, all at once, and hears which one has ended. They can ask how long is
left, stop a timer, and ask which step they are on. The page shows the recipe's name, the current step, every timer and
the ingredients, in time with the voice.

## Scope

| Part | What it does |
|---|---|
| Several timers | "Start the timer" starts one for the current step, whatever else is running. Each step has at most one timer. Moving to another step never stops, pauses or changes a timer |
| A timer's name | The step it came from: "the step 4 timer" |
| Fractions | "1 to 1 ½ hours" and "1½ hours" are read. Today they get no timer |
| A step with several times | The first is timed, as today, and the reply now says that it is only the first |
| The end of a timer | The assistant says the name when the time is up, even over a reply, as today. Two that end together are both announced, one after the other |
| How long is left | "How long is left?", "how long is left on the timer?", "how much time is left?", "check the timer" or "check the timers" gives the name of every timer and about how long it has left, the next to end first |
| Stopping a timer | "Stop the timer" or "cancel the timer" when only one runs, or "stop the step 4 timer", "stop step 4 timer" or "stop the timer for step 4" when several do. If it isn't clear which is meant, nothing is stopped and the reply names them |
| Which step | "What step am I on?", "which step am I on?" or "what step is this?" gets "Step 3 of 6." "Repeat" still reads the step out |
| The page | The recipe's name, the current step, every timer with its name, its sentence from the recipe and its time left, and the ingredient list |
| Text mode | The same commands and replies. An ended timer is still told before the reply to the next line typed |
| Turn log | The new commands have actions of their own, and each timer's end has its own line, as today |
| Measuring | The scripted run has two timers at once, a stopped timer and the new questions. The recipe check counts the steps that give more than one time |
| Documents | The README, [using the assistant](../../using.md) and [the turn log](../../turn-log.md) describe all of this. [The Mealie guide](../../mealie.md) says how to split a step that gives several times |

## Out of scope

| Left out | Taken up in |
|---|---|
| A timer of any length, "set a timer for 10 minutes" | A later step, after M2. It needs a name of its own, and a misheard number would start a wrong timer |
| A second timer in one step | When a cook asks, or M3's test set shows the need. Until then, the step can be split in Mealie |
| Times in words ("ten minutes"), shortened ("25 min") or in two units ("1 hour 20 minutes") | M3: the test set shows which matter |
| Pausing, resuming and restarting | Not planned until a turn log shows a cook asking. To restart, stop the timer and start it again |
| A command that isn't heard while a reply plays | M2: the next step |
| Choosing a recipe on the page | Later: a shared link chooses it now |
| Marking the ingredients that the current step uses, or ticking them off | Not planned |
| Timers that survive closing or reloading the page | Not planned here: the whole session starts again, as today |

## Acceptance criteria

"Timed step" means a step whose time the rules can read
([decision 023](../../decisions/023-timer-length-from-step-text.md)).

| # | Given | When | Then |
|---|---|---|---|
| 1 | A timer running for step 3 | The cook says "next" twice, then "start the timer" on step 5, a timed step, then "back" | Both timers keep running throughout, and the first one's end doesn't change |
| 2 | A timer running for step 3 | "Start the timer" is said on step 3 again | The reply says that the step 3 timer is already running, and how long is left. Nothing else changes |
| 3 | The step 3 timer has ended or was stopped | "Start the timer" is said on step 3 | A new timer starts |
| 4 | Timers running for steps 3 and 5 | Each one's time passes | Each is announced once, by its own name, within 1 second of its end, with a stand-in voice and a fake clock |
| 5 | Two timers that end at the same moment, or one that ends while another's end is being announced | Their time passes | Both are announced in full, in the order they ended. The second starts within 1 second of the end of the first announcement |
| 6 | A timer's end waiting for another's announcement | A command is said over that announcement | The announcement stops. The waiting end is told before the command's reply, and is not lost |
| 7 | Timers with 12 minutes 20 seconds and 50 seconds left | Each form of "how long is left" is said | Both names, the next to end first, with "50 seconds" and "about 12 minutes". No timer changes |
| 8 | Any number of timers, none ended in the last 30 seconds, or another started since that end | "Stop the timer" or "cancel the timer" is said | With one, it stops, and the reply names it. With several, none stops, and the reply names each and gives the words to say |
| 9 | Timers running for steps 3 and 5 | "Stop the step 3 timer", "stop step 3 timer" or "stop the timer for step 3" is said, or the same with "cancel" or "three" | Only that one stops. It is never announced, and it leaves the page |
| 10 | The cook was told less than 30 seconds ago that the step 3 timer is done, has started none since, and only the step 5 timer runs | "Stop the timer" is said | The step 5 timer keeps running. The reply says that the step 3 timer is already done, and that the step 5 timer is still running |
| 11 | No timer for the step that is named, or none at all | Stopping a timer, or asking how long is left | The reply says so, and nothing changes |
| 12 | Any step | Each form of "what step am I on" is said | "Step 3 of 6.", with the right numbers. The step doesn't change |
| 13 | A session on the page | It starts, a reply is sent, or a timer starts, stops or ends | The message to the page holds the recipe's name, the current step, every timer with its step and its sentence, and every ingredient line |
| 14 | The page, with two timers running and one done | A person looks at it | Manual check.<br/><br/>Pass: the recipe's name, the step, the timers and the ingredients are all there. The running timers count down, the next to end first, and the ended one says "done". It fits a laptop's window without scrolling for the built-in recipe |
| 15 | A recipe whose title, step or ingredient holds HTML, such as `<b>` or `<script>` | The page shows it | The text appears as it is written, and nothing in it runs |
| 16 | Every new form, said 20 times by Piper | Whisper hears it, with the recipe's ingredients as a hint | It is taken as the command at least 18 times in 20 |
| 17 | The 19 background sentences of [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md) | They are given to the rules | At most 5 get a reply, as today |
| 18 | Text mode, with two timers that have both ended | The next line is typed | Both ends are printed and logged, in the order they ended, before that line's reply |
| 19 | A session with timers started, checked, stopped and ended | Its turn log is read | Each command has its own action. Each end is one line that names its step, and a stopped timer has none |
| 20 | Several timers running | The page is closed, or the agent is stopped | Nothing more is spoken or logged for them, and no task is left running |
| 21 | The scripted run | It is run typed, then spoken | Both timers are announced on time, and no other count is worse than the last run of its kind |
| 22 | A person and the [microwave sweet potatoes](https://github.com/mealie-recipes/mealie/blob/e2033b2d67f472e07234d47161ec48cb23eaee15/tests/data/json/microwave-sweet-potatoes-04783.json) from the [sample recipes](../../../CONTRIBUTING.md#the-sample-recipes) | They read a script aloud that starts the timers of steps 1, 3 and 4 (5 minutes, 2 minutes, and 1 minute 30 seconds), checks them and stops the first | Manual check.<br/><br/>Pass: all three run at once, nothing is made up, the two ends are heard with the right names, and the run's row in [the results](../../results.md) is no worse than the last one of its kind |
| 23 | Steps that say "1 to 1 ½ hours", "1½ hours", "1 ½ hours", "1 1/2 hours", "1.5 hours", "1½ to 2 hours", "½ hour" and "1/2 hour" | "Start the timer" is said on each | The timers are 1 hour, then 1 hour 30 minutes five times, then 30 minutes twice |
| 24 | Steps that say "1-1/2 hours", "1 plus 1/2 hours" and "1 & 1/2 hours" | "Start the timer" is said | No timer starts |
| 25 | A step with "2 to 3 minutes" and, later, "1 to 1 ½ hours" | "Start the timer" is said | "Timer started for step 1: 2 minutes. The recipe says 2 to 3 minutes. This step gives more than one time, and I can only time the first." With one time in the step, the last sentence isn't said |
| 26 | A recipe with one step that gives several times, then the 11 sample recipes | The recipe check is run | It counts that step. The 11 all load with every step and ingredient that Mealie shows, no reply is made up, and their rows are in the results |
| 27 | A second copy of the microwave sweet potatoes, so that the first stays unedited. Its step 4 gives "1½–2 minutes", then "4–5 minutes" | The step is split between the two as the guide says, and the assistant is started again with the recipe | Manual check.<br/><br/>Pass: each new step starts its own timer, and both run at once |
| 28 | The built-in recipe, then one from Mealie | A session starts on the page | The recipe's name is shown above the step, as the recipe gives it, and stays there through every step |
| 29 | A timer running | Its time is up while the cook is speaking | The announcement waits. After a command, it is told before the reply; after other speech, within 1 second. If the speech goes on, it is told 5 seconds after the timer's end |

## When it goes wrong

| Case | What the cook hears or sees | Criterion |
|---|---|---|
| "Stop the timer" with several running | None is stopped. The reply names them, and says "stop the step 3 timer" as an example | 8 |
| "Stop the timer" said to quiet an announcement | The announcement stops, and no other timer does | 10 |
| The step number is misheard | The reply names the timer that was stopped, or says that the step has none. A wrong one can be started again, but its time so far is lost | 9, 11 |
| "What step am I on?" is misheard as "What's step am I on?" | "I didn't understand that question.", so the cook knows to ask again | 16 |
| The step gives no time that the rules can read | "The recipe gives no time for this step.", as today. If the time is there in words, that reply is wrong: a known limit | None: M3 |
| The step gives several times | Only the first is timed, and the reply says so. If it is the wrong one, the cook can stop it | 9, 25 |
| The step's other times are in words or shortened, such as "25 min" | The reply doesn't mention them: a known limit | None: M3 |
| A timer ends while the cook is giving a command | It is announced as soon as the command is understood, before its reply | 29 |
| A television or other people talk without a pause as a timer ends | The announcement comes, up to 5 seconds late | 29 |
| Two timers end together | Both are heard. The second is late by the length of the first announcement, about 2 seconds | 5 |
| The page is closed or reloaded | Every timer is gone, and the recipe starts again at step 1. The documents say so | 20 |
| **Stop** is pressed, or the connection to the agent is lost | The timers leave the page, and it says that they have ended | 20 |
| The cook uses other words, such as "stop timer 5" | Nothing by voice, as for any words that aren't a command. The timer stays on the page | None: [decision 044](../../decisions/044-timers-checked-and-stopped-by-phrase.md) |

## Constraints

| Constraint | Limit |
|---|---|
| Hearing, measured 2026-12-29 | Each form said 20 times by Piper and heard by Whisper `base.en`, with no added noise. The new forms were heard right 18 to 20 times. Twenty tries can't show a miss rate below about 15% |
| Timed steps in one fixed set of 12 recipes, the built-in one and the 11 sample recipes, measured 2026-12-29 | 21 of 64 steps, and no recipe had more than 5. [Decision 042](../../decisions/042-timer-for-each-step.md#why) says which recipes, and how they were counted. Other recipes give other counts |
| Steps with more than one time, measured 2026-12-29 | 8 of those 21 |
| Length of an announcement, measured 2026-12-29 | 1.7 s in Piper's voice for the name alone |
| The session core | Still without input, output or a clock ([decision 006](../../decisions/006-session-core-without-io.md), [025](../../decisions/025-timer-in-core-time-passed-in.md)) |
| Tests | No test waits for real time |
| Test data | The automatic tests use recipes written for them. The manual checks and the recipe check use the sample recipes, by link: no website's recipe is committed |
| New packages and downloads | None |
| Cost | None |

## Decisions

| Decision | Record |
|---|---|
| Each step has its own timer, and the step is its name. The page shows the recipe's sentence, and the announcement doesn't read it | [042](../../decisions/042-timer-for-each-step.md) |
| Timers that end together are announced one after the other | [043](../../decisions/043-timer-ends-wait-their-turn.md) |
| Fixed phrases check and stop timers, and an unclear "stop" changes nothing | [044](../../decisions/044-timers-checked-and-stopped-by-phrase.md) |
| Only a step's first time is timed, the reply says so, and fractions are read | [045](../../decisions/045-one-timer-per-step-fractions-read.md) |
| The assistant works in English only, so the checks use English recipes. This was so already, and is now recorded | [046](../../decisions/046-english-only.md) |
