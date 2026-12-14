# Step 003: one timer and the step page, plan

Milestone: M1 · Step: 003 · Status: Done

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done.

## Approach

| Part | How |
|---|---|
| Layout | A new module `cooking/timer.py` reads a step's length ([023](../../decisions/023-timer-length-from-step-text.md)) and holds the one timer; `Session` gains the timer, `commands.py` the timer command ([024](../../decisions/024-timer-started-by-command.md)) |
| Time | Monotonic nanoseconds, passed in as `now_ns` by text mode and the voice agent; `cooking/` reads no clock ([025](../../decisions/025-timer-in-core-time-passed-in.md)). Tests pass numbers |
| Voice | The agent runs one task per connection that sleeps until the timer's end, then speaks it as a reply would be spoken, stopping one that is playing; the task is cancelled when the connection closes |
| Page | The reply message gains the step's text and the timer (its step and its end); the page counts down from the end it is sent, so no message per second |
| Test-first | Each row's tests are written first and seen failing for the right reason, then the code; then one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| A wall-clock change (NTP, a laptop waking) moving the timer | 003.2: monotonic time only; `datetime` stays for the log's `time` field |
| A timer announced twice, or once per poll | 003.2: the session clears the timer when it reports the end; a test checks a second check after the end gives nothing |
| A number in a step that isn't a length ("4 eggs", "medium-low heat") read as one | 003.1: a length needs a unit right after the number; every step of the built-in recipe is a test case |
| A timer task left running after the page closes | 003.6: cancelled in `finally`; the test closes the connection and checks the task is done and nothing is logged (AC 10) |
| A test that waits for real time | Fake clock throughout; the agent's sleep is injected so its test runs in milliseconds |
| The page's countdown drifting from the agent's | 003.7: the page shows the agent's end time, and the announcement, not the page, is the signal |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 003.1 | A step's length from its text, by fixed rules | `tests/test_timer.py`: each built-in step's length (3 → 20 s, 5 → 2 min with its range, others none), and forms: "1 minute", "45 seconds", "2-3 minutes", "1 hour", "4 large eggs" none (AC 1) | Tests pass; one break caught | ✅ |
| 003.2 | One timer in the session, time passed in | `tests/test_session_timer.py`: start with a length, start with none, start while one runs (time left), the timer survives next and back, the end reported once (AC 2-5, 11) | Tests pass; one break caught | ✅ |
| 003.3 | The timer command | `tests/test_respond_timer.py`: the four forms start the timer through `respond`, and `is_command` takes them (AC 2) | Tests pass; one break caught | ✅ |
| 003.9 | A timer past its end isn't running, and no time is spoken negative | `tests/test_session_timer.py`: a start 0 s, 2 s and 3 h after the end starts a new timer; `spoken` refuses a negative time (AC 4) | Tests pass; one break caught; the manual check that found it passes | ✅ |
| 003.4 | Timer lines in the turn log | `tests/test_turnlog_timer.py`: `source` `"timer"`, actions `timer_start` and `timer_done`, the timer's step held (AC 9) | Tests pass; one break caught | ✅ |
| 003.5 | The timer in text mode | `tests/test_text_mode_timer.py`: with a fake clock, an input after the end prints the end and logs it before its reply; one before prints nothing (AC 12) | Tests pass; one break caught; a manual check in text mode | ✅ |
| 003.6 | The agent announces the timer's end | `tests/test_voice_timer.py`: with a fake clock and stand-in speech, the end is spoken within 1 s, stops a reply playing, a command stops it, and a closed connection leaves no task and logs nothing (AC 6, 7, 10) | Tests pass; one break caught | ✅ |
| 003.10 | The timer command takes only the forms speech-to-text hears reliably | `tests/test_respond_timer.py`: "start timer" and "set the timer" aren't commands; `tests/test_voice_speech.py`: the two forms kept, said by Piper, reach the timer (AC 2) | Tests pass; one break caught; 20 runs of each form measured | ✅ |
| 003.11 | A turn cut short by the page closing is logged at once | `tests/test_voice_cleanup.py`: a reply and an announcement, cut short by closing the page, are each logged before cleanup returns (AC 13) | Tests pass; one break caught | ✅ |
| 003.12 | The speech a test says is steady, the same audio every run | `tests/test_voice_speech.py`: a steady synthesizer gives one take in 3, the agent's varied voice more (AC 4 of step 002) | Tests pass; one break caught; `make verify` green | ✅ |
| 003.7 | The step page | `tests/test_voice_page.py`: the messages carry the step's text and the timer's step and end on start, every reply, and the timer's start and end (AC 8) | Tests pass; one break caught | ✅ |
| 003.8 | The recipe cooked end to end by voice | None: a manual check, every step and the timer by voice, the page beside it; README's commands and Status | Manual check passed (AC 6, 7, 8); M1's outcome holds | ✅ |

Rows run in the order they are done; 003.9 was added mid-step, after 003.3, for a gap its manual check found, and 003.10 to 003.12 after 003.6, for gaps its spoken tests found.

## Evidence

What each row's checks showed, one check per line: results and pointers only.

| ID | Check | Result |
|---|---|---|
| 003.1 | Failed first | `ModuleNotFoundError: No module named 'cooking.timer'` |
| 003.1 | Passes | 14 tests; `make verify-fast` 185 passed |
| 003.1 | Break: a range's longer end | 3 failed |
| 003.1 | Break: no check for a second length | 1 failed: "Bake 1 hour 20 minutes" |
| 003.2 | Failed first | `ImportError: cannot import name 'Timer'`; then 15 failed: no `start_timer`, `timer_done` |
| 003.2 | Passed first time | The no-clock guard; the clock break proves it |
| 003.2 | Passes | 16 tests; `make verify-fast` 201 passed |
| 003.2 | Break: the end not cleared | 2 failed |
| 003.2 | Break: time left rounded down | 1 failed |
| 003.2 | Break: a second start resets the timer | 4 failed |
| 003.2 | Break: `next` clears the timer | 2 failed |
| 003.2 | Break: `import time` in `session.py` | The no-clock guard failed |
| 003.2 | Manual check | Passed 2026-12-14; its steps are in the pull request |
| 003.3 | Failed first | 14 failed: `respond()` takes no `now_ns`; 4 failed: the forms aren't commands |
| 003.3 | Passes | 19 tests; mypy names every caller missing the time; `make verify-fast` 220 passed |
| 003.3 | Break: no timer phrases | 13 failed |
| 003.3 | Break: `respond` starts the timer at 0 | 5 failed |
| 003.3 | Break: the handler drops the time | 1 failed |
| 003.3 | Break: the conversation passes 0 | Not caught: 003.6 tests the conversation's time |
| 003.3 | Manual check | Passed 2026-12-14; its steps are in the pull request |
| 003.9 | Found by | 003.3's manual check: a start 22 s into a 20 s timer said "-1 hours 59 minutes 58 seconds left" |
| 003.9 | Missed because | Every "already running" test started before the end; the one after it reported the end first |
| 003.9 | Failed first | 3 failed: `timer_running`, not `timer_start`; 3 failed: no `ValueError` for a negative time |
| 003.9 | Passes | 22 tests in the file; `make verify-fast` 226 passed |
| 003.9 | Break: an ended timer still runs | 3 failed |
| 003.9 | Break: negative times spoken | 3 failed |
| 003.9 | Manual check | Passed 2026-12-14: a start after the end starts a new timer |
| 003.4 | Failed first | 6 failed: no `timer_step`, no `Turn.timer_done`, a cook's turn without timings accepted |
| 003.4 | Passed first time | The start as a cook's turn; the action break proves it |
| 003.4 | Passes | 7 tests; `make verify-fast` 233 passed |
| 003.4 | Break: the cook's step logged as the timer's | 1 failed |
| 003.4 | Break: a timer line may hold timings | 1 failed |
| 003.4 | Break: a cook's turn may lack timings | 1 failed |
| 003.4 | Break: the start logged as `timer` | 1 failed |
| 003.4 | Manual check | Passed 2026-12-14; its steps are in the pull request |
| 003.5 | Failed first | 5 failed: `main()` takes no `clock_ns`; with it, 4 failed: no end printed or logged |
| 003.5 | Passed first time | An input before the end prints nothing; the 1 ns early break proves it |
| 003.5 | Passes | 6 tests; `make verify-fast` 239 passed |
| 003.5 | Break: the end found 1 ns early | 1 failed |
| 003.5 | Break: the end found 1 ns late | 2 failed |
| 003.5 | Break: the end printed, not logged | 2 failed |
| 003.5 | Break: the cook's step logged as the timer's | 1 failed |
| 003.5 | Break: `respond` on another clock | 4 failed: closes 003.3's gap for text mode |
| 003.5 | Passed first time | A failed write of the timer line stops the session; the next break proves it |
| 003.5 | Break: the failed timer-line write ignored | 1 failed: the error printed twice |
| 003.5 | Real clock | 21 s wait through `python3 -B -m cooking`: the end printed and logged before the next reply |
| 003.5 | Manual check | Passed 2026-12-14; its steps are in the pull request |
| 003.6 | Failed first | 9 failed: no `timer_ends_ns`, `timer_end`; `announce_at_end` not written. Spoken: no fourth reply, the end never said |
| 003.6 | Passes | 10 fast tests, `make verify-fast` 249 passed; 2 spoken tests, `make verify` green in 73 s |
| 003.6 | Measured | Spoken test: the end heard within 6 s − 0.5 to + 1 of the start's reply; logged 6 s after the start |
| 003.6 | Break: one sleep, no second wait | 1 failed: woken early, it never announces |
| 003.6 | Break: logged only when spoken to its end | 1 failed |
| 003.6 | Break: the cook's step logged as the timer's | 1 failed |
| 003.6 | Break: the end stops no reply | 1 failed (spoken) |
| 003.6 | Break: a closed page's timer task left running | 1 failed, once the check ran inside the event loop: `asyncio.run` cancels leftover tasks and hid it |
| 003.6 | Passed first time | A closed page's timer unspoken and unlogged (spoken); the shut conversation thread also stops it, so the cancel test above is the proof |
| 003.10 | Found by | 003.6's spoken test: Piper's "start timer" heard as "Star Timer", no reply |
| 003.10 | Missed because | The spoken test of every accepted form (step 002, AC 4) didn't list the timer forms |
| 003.10 | Measured | 20 runs per form: "start the timer" 20, "set a timer" 20, "set the timer" 19, "start timer" 0 taken; the 12 earlier forms 20 each |
| 003.10 | Failed first | 2 failed: "start timer" and "set the timer" still commands |
| 003.10 | Passes | `make verify-fast` 247 passed; spoken forms 14 passed |
| 003.10 | Break: "start timer" accepted again | 1 failed |
| 003.10 | Break: "set a timer" dropped | 3 failed |
| 003.10 | Manual check | Passed 2026-12-14; its steps are in the pull request |
| 003.11 | Found by | 003.6's spoken test: a timer line written about 20 s late, when its reply was garbage-collected |
| 003.11 | Missed because | No test closed a page mid-reply; since step 002, cleanup shut the conversation's thread before a cancelled reply could close on it |
| 003.11 | Failed first | 2 failed: no line; `RuntimeError: cannot schedule new futures after shutdown` |
| 003.11 | Passes | 2 tests; `make verify-fast` 249 passed |
| 003.11 | Break: cleanup doesn't wait for its tasks | 2 failed |
| 003.11 | Manual check | Not done: the window is about 0.5 s, too short to aim a tab close at, and a miss reads as a pass; the three cleanup tests hold the turn at each point instead |
| 003.12 | Found by | `make verify` failed once: the agent heard "Start the tiner." |
| 003.12 | Measured | 100 varied runs: "start the timer" 98, "set a timer" 99, "next" 100 taken; steady: 1 take in 5, heard right |
| 003.12 | Failed first | `installed()` takes no `steady` |
| 003.12 | Passes | `make verify` green in 76 s: 249 fast, 30 model tests |
| 003.12 | Break: steady ignored | 1 failed |
| 003.7 | Failed first | 5 failed: `Conversation` has no `view` |
| 003.7 | Passes | 5 tests; `make verify` green in 76 s |
| 003.7 | Break: the timer shown under the cook's step | 1 failed |
| 003.7 | Break: an ended timer not remembered | 1 failed |
| 003.7 | Break: the reply sent without the view | 1 failed |
| 003.7 | Page script | Parses (`node --check`); the page itself is the manual check |
| 003.7 | Manual check | Passed 2026-12-14: the step, the timer with its step after "next", "done", and the announcement over a reply; its steps are in the pull request |
| 003.8 | Manual check | Passed 2026-12-14: the recipe cooked start to finish by voice, both timers, a range, a refused second start, background speech, an announcement cut short; its steps are in the pull request |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | The Evidence table has one line per check (`ID`, `Check`, `Result`), not one cell per row as in [the plan template](../000-template/plan.md) and step 002 | A cell holding every check grew past 600 characters and wrapped; one check per line reads down the Check column. Step 002's plan stays as it is |
| 2 | 003.3 makes `now_ns` a required argument of `respond`, so text mode and the voice handler pass their monotonic clock in this row, before 003.5 and 003.6 | A default would let a caller that forgets the time start a timer at 0; required, mypy names every caller. Text mode's and the conversation's time are first tested in 003.5 and 003.6 |
| 3 | `web.Agent` takes a `recipe` argument, the built-in one by default | The spoken timer tests use a recipe with a 6-second step, so `make verify` waits seconds, not the built-in 20 |
| 4 | The spoken timer tests say "start the timer", not "start timer" | Whisper hears Piper's "start timer" as "Star Timer"; 003.10 then dropped that form ([decision 024](../../decisions/024-timer-started-by-command.md)'s update) |

## Review findings

| # | Finding | Outcome |
|---|---|---|
| 1 | A turn still being transcribed when the page closes isn't waited for: logged late or never (AC 13); the 003.11 test set the reply task itself | Fixed in `b92f8a4`: every turn is kept and waited for; the test starts the turn as the pipeline does |
| 2 | By voice, a new start replaces a timer that ended unannounced: its end is never said, logged or shown (AC 6, AC 9) | Fixed in `7a6977b`: the turn tells the end first; the woken watch stops nothing and watches the new timer |
| 3 | "1.5 hours", "2 1/2 minutes" and "1 hour, 20 minutes" give a wrong length (decision 023) | Fixed in `da6e21b`; the `ranged()` docstring corrected there too |
| 4 | The page's prompt doesn't name the timer command | Fixed in `ac30cb3` |
| 5 | A test docstring says a timer line may come after the page closes | Fixed in `ac30cb3` |
| 6 | README Status says step 003 is built while the roadmap says In progress | No change needed: the closing commit sets the step Done |
