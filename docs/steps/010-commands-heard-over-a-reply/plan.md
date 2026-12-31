# Step 010: commands heard over a reply, plan

Milestone: M2 · Step: 010 · Status: In progress

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

How the step is built, part by part, before any row.

| Part | How |
|---|---|
| Order | The record and spec, then the fix, then the measuring, then the documents. The manual checks come last, on the finished step |
| The fix | `voice/pipeline.py`'s detector is given a start of 0.064 seconds, a named value beside the volume limit. The framework already has the setting, so no new code decides what speech is |
| The too-quiet message | `voice/microphone.py` keeps its own 0.2 seconds. Only its comment changes, which says that voice detection wouldn't take anything shorter |
| How long a reply takes to stop | The agent's log already says when a reply stopped. It gets the time since the cook finished speaking, so the figure can be read from any session |
| Speech for the tests | Piper's, at half its loudness. At full loudness today's setting hears nearly every word, so the test wouldn't fail first |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| The framework rounds the length to whole readings of 0.032 seconds, so 0.064 means two | 010.2: the test counts readings, not seconds |
| A single click is taken for speech | 010.2: one reading isn't enough |
| More false starts hold back a timer's announcement | 010.6: the television check counts them. The 5-second limit of step 009 still holds |
| Piper's speech differs each time, so a test near its limit can fail by chance | 010.3: the pass mark is 18 of 20, and the new setting gave 20 of 20 for every word measured |
| The browser raises the input volume during a check | 010.5, 010.6: the volume is noted before and after |
| A person says a command twice, and it is counted twice | 010.5: only the first try counts |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 010.1 | The approved spec, this plan, record [047](../../decisions/047-speech-counts-after-two-readings.md) and the roadmap row | None: text only | The roadmap, decisions, link and wording checks pass | ✅ |
| 010.2 | Speech counts after 0.064 seconds | `tests/test_voice_detector.py`: two readings of speech at the limit are accepted, one isn't, and speech below the limit never is (criteria 1, 2) | Tests pass. Break: *0.2 again; one reading enough; the volume limit ignored* | ✅ |
| 010.3 | Short words over a reply, through the whole assistant | `model` tests, run against the old length first: "next", "back" and "repeat", 20 times each at half loudness, while a reply plays. Then the 19 background sentences (criteria 3, 4) | At least 18 of 20 of each word stop the reply. At most 5 background sentences get a reply | ✅ |
| 010.4 | The log gives the time from the end of a command to the reply stopping | `tests/test_voice_waiting.py`: with a fake clock, the log line holds the right time. A stop for a timer's end has none (criterion 7) | Tests pass | ✅ |
| 010.11 | A timer's end that is due is told before a question's waiting reply. Not part of this step's outcome: a gap in step 009, found when one of its tests failed by chance | `tests/test_voice_timers.py`: when both wait for the same reply to finish, only the timer's end is spoken | Tests pass | ✅ |
| 010.5 | Ten commands over a long reply, with earphones, then speakers | Manual check (criterion 5) | At least 16 of 20 the first time. The median and longest stopping times are in the results (criterion 7) | Not started |
| 010.6 | Ten minutes of television | Manual check (criterion 6) | At most two turns get a reply or are taken for a command. The false starts are counted | Not started |
| 010.7 | The scripted run, typed and spoken, and the script read aloud | The runs are the test (criteria 8, 9) | No count is worse than step 009's, and the rows are in the results | Not started |
| 010.8 | The README, using the assistant, the glossary and the changelog | `tests/test_voice_detector.py`: the glossary's length is the program's | The checks pass, and the known limit is stated | Not started |
| 010.9 | The full check, then a review in a fresh context | None: the checks are the test | `make verify` passes, and every finding has an outcome | Not started |
| 010.10 | The pull request opened, and the step closed | None: the checks are the test | The Linux check passes on the commit that is merged | Not started |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| 010.2 | Failed first | Two readings at the limit weren't accepted. The other two cases describe what must not change, so they passed first time |
| 010.2 | Passes | All three cases |
| 010.2 | Break: *0.2 seconds again* | The two readings aren't accepted: 1 failed |
| 010.2 | Break: *one reading enough* | The click is accepted: 1 failed |
| 010.2 | Break: *the volume limit ignored* | The quiet speech is accepted: 1 failed |
| 010.3 | Failed first | With 0.2 seconds, "back" stopped the reply 15 times in 20, and 18 are needed |
| 010.3 | Passed first time | With 0.2 seconds, "next", "repeat" and the background sentences: they show that nothing got worse |
| 010.3 | Passes | With 0.064 seconds, each of the three words at least 18 times in 20. No background sentence stopped a reply, and at most 5 of the 19 got one |
| 010.4 | Failed first | The log line held no time |
| 010.4 | Passes | 0.8 seconds of pause and 0.45 of transcribing are logged as 1.25 s, and a timer's end has no time |
| 010.4 | Break: *the end of the command not passed on; the pause left out; a timer's end logged as a command* | 1 failed each time |
| 010.11 | Failed first | "I didn't understand that question." was spoken before the timer's end |
| 010.11 | Passes | Only the timer's end is spoken, and the other 16 timer tests pass |

## Deviations

| # | Deviation | Why |
|---|---|---|

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
