# Step 009: several named timers, plan

Milestone: M2 · Step: 009 · Status: Done

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

How the step is built, part by part, before any row.

| Part | How |
|---|---|
| Order | Documents, then the rules in text mode, then the agent, then the page. Measuring and manual checks come last, on the finished step |
| Reading times | `cooking/timer.py` finds every time that a step gives, fractions included. A timer uses the first, and the reply says so when there are more |
| Several timers | `cooking/session.py` holds a list of timers, each with its own name. Everything else uses that name and never works it out from the step, so allowing two timers in a step later needs no rewrite |
| Ends | The session gives the timers that have ended, in order. For 30 seconds it remembers the last one, because "stop the timer" then probably means that one, and no other should stop (criterion 10) |
| New commands | `cooking/commands.py` gets fixed phrases, with the step's number as a digit or a word. The session decides which timer is meant |
| The [agent](../../glossary.md#agent-and-assistant) | `voice/pipeline.py` waits for whichever timer ends next, and sets that wait again when a timer starts, stops or ends |
| The page | Each message holds the recipe's name, the step, the ingredients and the time left on every timer. The page counts down until the next message, but only the agent decides that a timer has ended |
| Scripted run | `python -m measure scripted` plays a fixed conversation to the assistant and counts its right answers. The conversation gets new lines: two timers at once, a stopped timer and the new questions. It is then longer, so its counts aren't compared with the old ones. The last run got every answer right, so any miss is fixed, or explained in this plan |
| Recipe check | `python -m measure recipes` plays a whole session of each recipe it is given and prints a row of counts. It gets one more count, the steps that give several times. Then it is run on the 11 sample recipes |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| Half of a fraction is read, so "1 to 1 ½ hours" times the wrong length | 009.5: a fraction is read whole or not at all |
| The agent waits for the first timer started, so a shorter one started later is announced late | 009.8: the wait is set again when the next end changes |
| Today, any speech after a timer has ended announces it at once. With two timers, talk in the room would cut off the first announcement | 009.8: only a command stops an announcement |
| A stopped timer is still announced | 009.8, 009.10: when the wait is over, a timer that is gone is ignored |
| "Stop the timer", said to quiet an announcement, stops another timer | 009.10: criterion 10 |
| The speech model writes both "step 3" and "step three" | 009.10: both are read |
| "How long is left?" is taken for a question that waits, not a command that is answered at once | 009.9: tested while a reply plays |
| A recipe's text holds HTML | 009.12: the page shows it as plain text |
| The measuring code takes "12 minutes left" for a made-up time | 009.9, 009.10: each new reply is added to its tests |
| Splitting a step in a sample recipe changes later counts | 009.16: a second copy is split |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 009.1 | The record that the assistant works in English only ([046](../../decisions/046-english-only.md)), and the README's link to it. It comes first because the texts below link to it | None: text only | The decisions, link and wording checks pass | ✅ |
| 009.2 | The sample recipes in the contributing guide, and the note in the results on how the earlier 12 recipes differ | None: text only | The same checks pass. One recipe has been imported from its file, and matches it | ✅ |
| 009.3 | Two gaps in the guides: **Save** after closing Mealie's ingredient window, and amounts in two units as a known limit | `tests/test_aloud.py` checks the new row, which passes first time, as it describes what happens today | Tests pass; break caught: the row's example changed to one that isn't left as written | ✅ |
| 009.4 | This step's spec, plan and records 042 to 045, the notes in records 023 to 025, and the roadmap | None: text only | The roadmap, decisions, link and wording checks pass | ✅ |
| 009.5 | Fractions in a step's time ([045](../../decisions/045-one-timer-per-step-fractions-read.md)) | `tests/test_timer.py`: each form of criterion 23, "1-1/2 hours", and every case that gives no timer today (AC 23, 24) | Tests pass; breaks caught: the longer end timed, a fraction's last part read alone | ✅ |
| 009.6 | The reply says when only a step's first time is timed | `tests/test_session_timer.py`: a step with two times, and one with a single range, which counts as one time (AC 25) | Tests pass; breaks caught: always said, never said | ✅ |
| 009.7 | Several timers in the session, each with its name, and in text mode ([042](../../decisions/042-timer-for-each-step.md)). The text under the architecture diagram changes too | `tests/test_session_timer.py` and `tests/test_text_mode_timer.py`: two at once, moving between steps, the same step twice, a new one after an end, two ends before one typed line (AC 1, 2, 3, 18) | Tests pass; breaks caught: a second timer replaces the first, ends told in the order they started | ✅ |
| 009.8 | The agent announces each end in its turn ([043](../../decisions/043-timer-ends-wait-their-turn.md)), and the timers' target in the results says how a waiting end is counted | `tests/test_voice_timers.py`, with a fake clock: a shorter timer started second, two ends at once, an end during an announcement, a command and then other speech over an announcement, the page closed with several running (AC 4, 5, 6, 20) | Tests pass; breaks caught: the wait not set again, the first announcement cut, an end lost. Two timers heard in the browser | ✅ |
| 009.9 | "How long is left?" and its other forms ([044](../../decisions/044-timers-checked-and-stopped-by-phrase.md)) | `tests/test_respond_timer.py`: each form, no timer, one, and several in order. `tests/test_questions.py`: the background sentences. `tests/test_voice_speech.py`: each form is heard (AC 7, 11, 16, 17) | Tests pass; breaks caught: the order reversed, a timer changed by the question | ✅ |
| 009.10 | Stopping a timer (044), and the turn log's new actions | The same files: each form, the number as a digit and a word, several running, none, a step with no timer, and 29 and 31 seconds after another's end. `tests/test_turnlog_timer.py`: a whole session's log (AC 8, 9, 10, 11, 16, 17, 19) | Tests pass; breaks caught: the only running timer stopped after another's end, a stopped timer announced | ✅ |
| 009.11 | "What step am I on?" and its other forms | The same files: each form on the first, a middle and the last step (AC 12, 16, 17) | Tests pass; break caught: the step changes | ✅ |
| 009.12 | The page: the recipe's name, every timer with its sentence, and the ingredients | `tests/test_voice_page.py`: the message on the start, a reply, and a timer's start, stop and end; a recipe that holds HTML; the page writes only text (AC 13, 15, 28) | Tests pass; breaks caught: a stopped timer still sent, HTML let through. A person looks at the page with two timers running and one done (AC 14, 15, 28) | ✅ |
| 009.19 | A timer that ends while the cook is speaking is announced once they finish (043) | `tests/test_voice_timers.py`: an end during a command, during other speech, and during speech that never stops (AC 29) | Tests pass; breaks caught: announced at once, no limit to the wait. Heard in the browser | ✅ |
| 009.20 | Time left is told to the nearest minute, and in seconds under a minute (044) | `tests/test_respond_timer.py`: over an hour, over a minute, and under one (AC 2, 7). `tests/test_measure.py`: the new wording isn't counted as made up | Tests pass; breaks caught: seconds told over a minute, a time under a minute rounded | ✅ |
| 009.13 | The scripted run with two timers at once, one stopped, and the new questions | `tests/test_measure.py`: two runs agree, and a session that loses its second timer counts lower (AC 21) | Tests pass; run typed and spoken, with a row for each in the results | ✅ |
| 009.14 | The recipe check counts steps that give several times, and is run on the 11 sample recipes | `tests/test_measure_recipes.py`: a recipe with one such step counts 1 (AC 26) | Tests pass; the 11 are in the results, in a table of their own. A lost step or a made-up reply is fixed here, test-first | ✅ |
| 009.15 | The README and its picture, [using the assistant](../../using.md), [the turn log](../../turn-log.md), the Mealie guide with how to split a step, and the changelog | None: text only | Every command run as written; the link, README and wording checks pass | ✅ |
| 009.16 | A person reads a script aloud with the microwave sweet potatoes, then splits step 4 in a second copy and starts both timers | None: manual checks (AC 22, 27) | Both pass. The read-aloud run has its row in the results, no worse than the last of its kind | ✅ |
| 009.17 | A review of the branch by a reader who didn't write it, given this step's spec and plan and the repository guide's invariants | None: a review. A fix for a finding starts with a test that fails | Every finding under Review findings, with its outcome. After a fix to code, the scripted run is run again | ✅ |
| 009.18 | The pull request opened, its checks read, and its number added to the changelog's new entries | None: the checks are the test | The Linux check passes on the commit to be merged. The Mac's result is noted if there is one | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| 009.1 | Passes | The decisions, link and wording checks |
| 009.2 | Passes | The same checks. The microwave sweet potatoes, imported into Mealie 3.32.0 on 2026-12-30: all 4 steps and 19 ingredient lines are the same as in the file. Clearing **Parse recipe ingredients after import** wasn't tried: the window was closed instead |
| 009.3 | Passed first time | `tests/test_aloud.py`, with the new row |
| 009.3 | Break: *the row's example written "100g/3½oz"* | 1 failed: it isn't left as written |
| 009.4 | Passes | The roadmap, decisions, link and wording checks |
| 009.5 | Failed first | `tests/test_timer.py`: the 14 fractions gave no timer, and "0 minutes" gave one |
| 009.5 | Passes | The same tests, and the recipe check's, whose example of a time that can't be used is now "1-1/2 hours" |
| 009.5 | Break: *the longer end of a range timed* | 12 failed |
| 009.5 | Break: *a number's last part read alone* | 1 failed: "1,5 hours" |
| 009.5 | Break: *"1-1/2 hours" read as a range* | 2 failed |
| 009.6 | Failed first | `tests/test_session_timer.py`: the three steps with several times. `tests/test_measure.py`: the same reply counted as made up |
| 009.6 | Passes | The same tests, and the recipe check's |
| 009.6 | Break: *always said* | 4 failed |
| 009.6 | Break: *never said* | 3 failed |
| 009.7 | Failed first | `tests/test_text_mode_timer.py`: the second timer was refused, "The step 5 timer is already running". The other tests found no list of timers |
| 009.7 | Passes | The session, text mode, voice and measuring tests |
| 009.7 | Break: *a second timer replaces the first* | Caught by `tests/test_session_timer.py` and `tests/test_text_mode_timer.py` |
| 009.7 | Break: *ends told in the order they started* | Caught by the same tests |
| 009.7 | Break: *two ends at the same moment told by start, not by step* | Caught by `tests/test_session_timer.py` |
| 009.8 | Failed first | `tests/test_voice_timers.py`, run on the agent as it was: 7 of its first 8 tests. The eighth, an end told by the cook's own turn, passed there, and is proved by its break |
| 009.8 | Failed first | The same file: a timer that ends while a command is being transcribed. Its announcement and the command's reply cut each other off |
| 009.8 | Passes | The same file, 8 runs in a row, and the other voice tests, with the speech models too |
| 009.8 | Break: *the wait not set again* | 2 failed |
| 009.8 | Break: *the first announcement cut* | 2 failed |
| 009.8 | Break: *an end lost when a command cuts in* | 3 failed |
| 009.8 | Break: *other speech tells the waiting end at once* | 2 failed |
| 009.8 | Break: *an end told by the cook's turn is cut* | 7 failed |
| 009.8 | Break: *an end told twice over, by the turn and by the wait* | 1 failed |
| 009.8 | Passes | Two timers in the browser, 2026-12-30: a person heard both announcements |
| 009.9 | Failed first | `tests/test_respond_timer.py`, `tests/test_voice_waiting.py` and `tests/test_measure.py`: the phrases weren't commands, and the replies counted as made up |
| 009.9 | Passes | The same tests, the background sentences, and `tests/test_voice_speech.py`: each form is heard |
| 009.9 | Break: *the order reversed* | Caught by `tests/test_respond_timer.py` |
| 009.9 | Break: *a timer changed by the question* | Caught by the same file |
| 009.9 | Break: *time left rounded down* | Caught by the same file |
| 009.10 | Failed first | 28 tests in `tests/test_respond_timer.py`, `tests/test_turnlog_timer.py`, `tests/test_voice_timers.py` and `tests/test_measure.py` |
| 009.10 | Passes | The same tests, the background sentences, and `tests/test_voice_speech.py` |
| 009.10 | Measured: the new forms, 20 tries each | Said in the agent's own voice, with the built-in recipe's ingredients as a hint. Checking: 19, 20, 20 and 20. Stopping: 20 for "stop the timer", 19 for "cancel the timer", and 18 to 20 for the four with a step's number |
| 009.10 | Break: *the only running timer stopped after another's end* | 4 failed |
| 009.10 | Break: *a stopped timer announced* | 8 failed |
| 009.10 | Break: *one of several stopped* | 3 failed |
| 009.10 | Break: *the 30 seconds never over* | 1 failed |
| 009.10 | Break: *an end not told yet ignored* | 1 failed |
| 009.10 | Break: *the step's number ignored* | 10 failed |
| 009.11 | Failed first | `tests/test_respond.py`: all 15 cases, and "Step 3 of 3." counted as made up in `tests/test_measure.py` |
| 009.11 | Passes | The same tests, the background sentences, and `tests/test_voice_speech.py` |
| 009.11 | Measured: the three forms, 20 tries each | Taken as said 19, 20 and 20 times. The miss was "What's step am I on?" |
| 009.11 | Break: *the step changes* | 10 failed |
| 009.12 | Failed first | `tests/test_voice_page.py`: the message held one timer, and neither the recipe's name nor its ingredients |
| 009.12 | Passed first time | The page writes only text: it already did, so its break is the proof |
| 009.12 | Passes | The voice tests, with the speech models too |
| 009.12 | Passes | The page itself in Chrome, 1366 by 650 pixels, with three timers of the built-in recipe put in by hand: the name, step, timers and ingredients fit without scrolling |
| 009.12 | Passes | The same, with a recipe whose name, step and ingredient hold `<script>`, `<b>` and an image with a script: shown as text, and nothing ran |
| 009.12 | Break: *a stopped timer still sent* | Caught by `tests/test_voice_page.py` |
| 009.12 | Break: *HTML let through* | Caught by the same file |
| 009.12 | Break: *an ended timer kept beside its new start* | Caught by the same file |
| 009.12 | Break: *the timers in the order they started* | Not caught at first, as the test started them in the order they end; it now starts the later one first, and catches it |
| 009.12 | Break: *the whole step beside the timer* | Caught by the same file |
| 009.12 | Passes | A person looked at the page in a browser, 2026-12-30, with the microwave sweet potatoes and three timers: it looked right. What they heard led to rows 009.19 and 009.20 |
| 009.19 | Failed first | `tests/test_voice_timers.py`: the end was announced while the cook was speaking, in all 4 cases |
| 009.19 | Passes | The same file, 6 runs in a row, and the voice tests with the speech models |
| 009.19 | Break: *announced at once* | Caught by `tests/test_voice_timers.py` |
| 009.19 | Break: *no limit to the wait* | Caught by the same file |
| 009.19 | Break: *speech never counted as over* | Caught by the same file |
| 009.19 | Passes | Heard in a browser, 2026-12-30, with the built-in recipe: a timer reached 0 during a question, and its end and then the answer were heard in full. The log shows this order twice |
| 009.20 | Failed first | `tests/test_session_timer.py`, `tests/test_respond_timer.py` and `tests/test_measure.py`: exact times were told, and "about" counted as made up |
| 009.20 | Passes | The same tests, and the whole suite |
| 009.20 | Break: *seconds told over a minute* | 11 failed |
| 009.20 | Break: *a time under a minute rounded* | 10 failed |
| 009.20 | Break: *always rounded down* | 1 failed |
| 009.13 | Failed first | `tests/test_measure.py`: the conversation had 2 timers, and losing a second one changed no count |
| 009.13 | Passes | The same tests. Typed: 15 of 15 steps, 7 of 7 quantities and 4 of 4 timers, nothing made up. Spoken: the same, in all 5 runs |
| 009.13 | Measured: the longest wait, 5 spoken runs | 1.5 to 1.7 s in four of them, and 6.3 s in one, while the computer was busy with other work. Three later runs, on a quieter computer, didn't repeat it. The cause isn't proved |
| 009.13 | Break: *an end nobody expected counted as right* | Caught by `tests/test_measure.py` |
| 009.13 | Break: *a wrong answer not shown* | Caught by the same file |
| 009.14 | Failed first | `tests/test_measure_recipes.py`: such a step wasn't counted, and the session never asked how long is left or which step it is |
| 009.14 | Passes | The same tests |
| 009.14 | Break: *such a step not counted* | 2 failed |
| 009.14 | Break: *a step with one time counted* | 5 failed |
| 009.14 | Measured | The 11 sample recipes, 2026-12-30: 61 of 61 steps and 150 of 150 ingredients loaded, 8 steps give several times, and nothing was made up. The table and the causes are in [the results](../../results.md#the-sample-recipes) |
| 009.15 | Passes | Every timer and step phrase in the guide was typed in text mode, and each did what the guide says. The link, README and wording checks pass, and the README is within its 90 lines |
| 009.15 | Not tried yet | The Mealie guide's steps for splitting a step. Their menu names were read in the source of Mealie v3.32.0; row 009.16 follows them |
| 009.16 | Passes | Read aloud, 2026-12-30 (criterion 22): 5 of 5 steps, 3 of 3 quantities, 2 of 2 timer ends, nothing made up. All three timers were named when asked how long is left, and the step 1 timer was stopped |
| 009.16 | Not counted | Two earlier tries that day. In the first, interrupting the assistant was being tested at the same time. The second skipped the first line of the script, and was started again |
| 009.16 | Passes | Step 4 split in a second copy, 2026-12-30 (criterion 27), by following [the Mealie guide](../../mealie.md#a-step-with-several-times): each new step started its own timer, and both ran at once. The guide's menu names matched |
| 009.17 | Failed first | `tests/test_timer.py`, `tests/test_respond_timer.py`, `tests/test_voice_timers.py`, `tests/test_voice_page.py` and `tests/test_measure.py`, for findings 1 to 5. For finding 6, the page in Chrome with no window: three seconds after **Stop**, the timer had counted on |
| 009.17 | Passes | The same tests. The page in Chrome, after **Stop** and after a lost connection: no timers, and it says that they have ended. With no timer it doesn't mention them |
| 009.17 | Break: *a joined whole number ignored; the same in words; the fraction slash not read* | Caught by `tests/test_timer.py` |
| 009.17 | Break: *an end told late, or not told yet, counts as newer than the start; the old timer kept on the page* | Caught by `tests/test_respond_timer.py`, `tests/test_voice_timers.py` and `tests/test_voice_page.py` |
| 009.17 | Break: *the time taken to answer left out of the wait* | Caught by `tests/test_measure.py` |
| 009.17 | Break: *the step named last ignored; the form without "the" refused* | Caught by `tests/test_respond_timer.py` |
| 009.17 | Measured | The scripted run after the fixes: 15 of 15 steps, 7 of 7 quantities and 4 of 4 timers, typed and in Piper's voice, with a longest wait of 1.7 s |
| 009.17 | Measured: the forms added after the review, 20 tries each | Said and heard as in row 009.10. "Stop the timer for step five", the same with "step three", "cancel the timer for step three", "cancel step three timer" and "how long is left on the timer?": 20 each. "Stop step three timer" and "cancel step five timer": 19. "Stop step five timer": 18. Every miss was "tiner" for "timer" |
| 009.17 | Passes | A person pressed **Stop** with a timer running, 2026-12-30: the timer left the page, which said that the timers had ended |
| 009.17 | Passes | `make verify` on `7b09d59`, with the speech models and `./cook` installed from nothing |
| 009.18 | Passes | [Pull request 17](https://github.com/cferrante/voice-cooking/pull/17), 2026-12-30: the Linux check passed on `4fbb60f`, after 2 hours 39 minutes in GitHub's queue. The Mac check was still waiting for a Mac |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | Criterion 10 made exact | It didn't say what happens when another timer is started, or an announcement is late. [Decision 044](../../decisions/044-timers-checked-and-stopped-by-phrase.md) has the rule |
| 2 | Rows 009.19 and 009.20 added after row 009.12: an end waits while the cook speaks (new criterion 29), and time left is rounded (criterion 7 changed) | A person checking the page missed an announcement, and heard longer times than the page showed. Decisions [043](../../decisions/043-timer-ends-wait-their-turn.md) and 044 have the rules |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | "1 plus 1/2 hours" and "1 & 1/2 hours" started a 30-minute timer, where `main` started none. With the fraction slash (U+2044), "1/2 hour" started a 2-hour one, on `main` too | Fixed in `4fdd7e0`: the slash is read, and a whole number joined to a fraction in another way starts no timer |
| 2 | "Stop the timer" stopped nothing for 30 seconds when the timer had been started by words said as another one ended | Fixed in `cf809f3`: an end counts as older than a start that came after it, whichever is told first |
| 3 | In the same case, a timer started again on the same step was shown twice, running and done | Fixed in `cf809f3` |
| 4 | A test with the speech models failed once on a busy computer: the scripted run lost a timer when a line took over 5 seconds to answer | Fixed in `721d7d1`: the timers' clock no longer runs while a line is answered. The test makes every line take 6 seconds |
| 5 | "Stop the timer for step 5", "stop step 5 timer", "how long is left on the timer?" and "what step are we on?" get no reply by voice, so the cook can't tell that a timer still runs | Fixed in `e533f3e` for the three about timers, each heard right at least 18 times in 20. No change needed for the fourth: it hides no timer, and [using the assistant](../../using.md) lists the forms that work |
| 6 | After **Stop** or a lost connection, the page went on counting timers that had ended with the session | Fixed in `7b09d59`: they leave the page, which says that they have ended |
| 7 | The results didn't mention the spoken run with a 6.3 s wait, which only this plan did | Fixed with this table: a note in [the results](../../results.md#runs) |
