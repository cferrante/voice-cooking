# Step 010: commands heard over a reply, plan

Milestone: M2 · Step: 010 · Status: Done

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
| Speech for the tests | Piper's, at half its loudness. At full loudness the old setting, 0.2 seconds, hears nearly every word, so the test wouldn't fail first |
| The choice for earphones | The page reads the box when Start is pressed, and asks for the microphone with echo cancellation on or off. It then tells the agent, in one new message, whether the box is ticked and whether the browser really has echo cancellation on |
| The warning | A rule in `voice/microphone.py`, beside the ones for the messages about the microphone: it counts the detector's readings, so it needs no clock and no sound. The page shows the warning on a line of its own. It stays after Stop, since it says what to do then, until the box is changed or Start is pressed |
| The log | The agent writes both lines from what the page told it and what the rule counted |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| The framework rounds the length to whole readings of 0.032 seconds, so 0.064 means two | 010.2: the test counts readings, not seconds |
| A single click is taken for speech | 010.2: one reading isn't enough |
| More false starts hold back a timer's announcement | 010.6: the television check counts them. The 5-second limit of step 009 still holds |
| Piper's speech differs each time, so a test near its limit can fail by chance | 010.3: the pass mark is 18 of 20, and the new setting gave 20 of 20 for every word measured |
| The browser raises the input volume during a check | 010.5, 010.6: the volume is noted before and after |
| A person says a command twice, and it is counted twice | 010.5, 010.15: only the first try counts |
| The first 1.5 seconds are counted while the reply is still being made, when there is nothing to hear | 010.14: counting starts when the page says that it has begun to play the reply. What the agent sends is heard a little later, and 0.1 seconds of silence counted first would have missed at least one of the 15 sessions measured |
| The first reply is cut short before 1.5 seconds | 010.14: no warning, and the log says that it wasn't judged |
| The browser doesn't do what it was asked | 010.13, 010.14: the page shows, and the log gives, what the browser says it did, not what was asked |
| No automated test here runs a browser, so a test can only read the page's code | 010.13: each part is also tried by hand in a browser, and 010.15 tests the whole |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 010.1 | The approved spec, this plan, record [047](../../decisions/047-speech-counts-after-two-readings.md) and the roadmap row | None: text only | The roadmap, decisions, link and wording checks pass | ✅ |
| 010.2 | Speech counts after 0.064 seconds | `tests/test_voice_detector.py`: two readings of speech at the limit are accepted, one isn't, and speech below the limit never is (criteria 1, 2) | Tests pass. Break: *0.2 again; one reading enough; the volume limit ignored* | ✅ |
| 010.3 | Short words over a reply, through the whole assistant | `model` tests, run against the old length first: "next", "back" and "repeat", 20 times each at half loudness, while a reply plays. Then the 19 background sentences (criteria 3, 4) | At least 18 of 20 of each word stop the reply. At most 5 background sentences get a reply | ✅ |
| 010.4 | The log gives the time from the end of a command to the reply stopping | `tests/test_voice_waiting.py`: with a fake clock, the log line holds the right time. A stop for a timer's end has none (criterion 7) | Tests pass | ✅ |
| 010.11 | A timer's end that is due is told before a question's waiting reply. Not part of this step's outcome: a gap in step 009, found when one of its tests failed by chance | `tests/test_voice_timers.py`: when both wait for the same reply to finish, only the timer's end is spoken | Tests pass | ✅ |
| 010.12 | The spec and this plan changed, record [048](../../decisions/048-a-choice-for-earphones.md), and the README's status | None: text only | The roadmap, decisions, link, README and wording checks pass | ✅ |
| 010.13 | The box for earphones | `tests/test_voice_page.py`: the page asks for echo cancellation by the box, and keeps automatic volume and noise suppression on; it stores the choice, and turns the box off during a session (criteria 10, 11) | Tests pass, and each part is seen in a browser. Break: *always on; the choice not stored; the box left on during a session* | ✅ |
| 010.14 | The warning, and the two log lines | `tests/test_microphone.py`: half of the first 1.5 seconds taken for speech gives the warning, and one reading less doesn't; one that ends sooner isn't judged (criterion 12). `tests/test_voice_level.py`: the page is told once, never with the box unticked, and nothing is counted before the reply is heard; both log lines (criteria 12, 15). `tests/test_voice_page.py`: the page says when the first reply starts, and keeps the warning after Stop | Tests pass. Break: *counting from the start of the session; the box ignored; the share left out of the log* | ✅ |
| 010.15 | "Next" at the start of ten sessions with a television on, then the box ticked by mistake | Manual check (criteria 13, 14) | At least 4 of 5 with earphones, and 4 of 5 through speakers. The warning is shown when the box is wrong. The counts are in the results | ✅ |
| 010.5 | Ten commands over a long reply, with earphones and the box ticked, then speakers and the box unticked | Manual check (criterion 5) | At least 16 of 20 the first time. The median and longest stopping times are in the results (criterion 7) | ✅ |
| 010.6 | Ten minutes of television | Manual check (criterion 6) | At most two turns get a reply or are taken for a command. The false starts are counted | ✅ |
| 010.7 | The scripted run, typed and spoken, and the script read aloud | The runs are the test (criteria 8, 9) | No count is worse than step 009's, and the rows are in the results | ✅ |
| 010.8 | The README, using the assistant, the glossary and the changelog | `tests/test_voice_detector.py`: the glossary's length is the program's | The checks pass, and the choice for earphones and the known limit are stated | ✅ |
| 010.9 | The full check, then a review in a fresh context | None: the checks are the test | `make verify` passes, and every finding has an outcome | ✅ |
| 010.10 | The pull request opened, and the step closed | None: the checks are the test | The Linux check passes on the commit that is merged | ✅ |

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
| 010.13 | Failed first | The page asked for echo cancellation every time, and had no box: 4 failed |
| 010.13 | Passes | The 4 new tests. In Chrome, with a made-up microphone, the browser gave echo cancellation on with the box unticked and off with it ticked, and automatic volume and noise suppression on both times. The box was still ticked after a reload, and couldn't be changed during a session |
| 010.13 | Break: *always on; the wrong way round; noise suppression by the box; the choice not stored; not read back; the box left on during a session; never turned back on; ticked at first* | 1 failed each time |
| 010.14 | Failed first | No warning and no log lines: 13 failed |
| 010.14 | Passed first time | Nothing judged before the reply is heard, and a message with the wrong fields refused: the breaks below prove both |
| 010.14 | Passes | All the new tests. In Chrome, with speech as the microphone's sound, the warning came with the box ticked (74% taken for speech), not with it unticked, and stayed after Stop until the box was changed. With silence, 0% and no warning |
| 010.14 | Break: *more than half needed; less than half enough; one second only; judged more than once; counting from the start of the session; the box ignored; the share left out of the log; the warning not sent; echo cancellation logged the wrong way round; any message accepted; the page telling it for every sound; a second session never judged; an old warning kept at Start* | At least 1 failed each time |
| 010.15 | Measured | Criterion 13, 2026-12-31: with a television on, 5 of 5 with earphones and 3 of 5 through speakers. That half was repeated with the television off: 5 of 5, so it passes and the television is a known limit. [The counts](../../results.md#commands-over-a-reply) |
| 010.15 | Measured | Criterion 14, 2026-12-31: with the box ticked, the warning was shown through a laptop's speakers, with 74% taken for speech. In two sessions with earphones, it wasn't, with 0%, though other speech in the room was heard later in both |
| 010.5 | Measured | First try, 2026-12-30, with echo cancellation on: 3 of 10 with earphones, or 5 counting two that are in doubt, and 10 of 10 through speakers. 16 of 20 are needed, so rows 010.12 to 010.15 were added |
| 010.5 | Measured | Again, 2026-12-31, on the finished page: 10 of 10 with earphones and the box ticked, and 10 of 10 through speakers. The reply stopped after 1.21 seconds (median) and 1.25 at the longest (criteria 5, 7). [The counts](../../results.md#commands-over-a-reply) |
| 010.6 | Measured | 2026-12-31, 11 minutes of television through the laptop's microphone: speech heard 109 times, 92 of them turned into words, none taken for a command, and 2 given a reply, the most allowed (criterion 6). [The counts](../../results.md#commands-over-a-reply) |
| 010.7 | Measured | 2026-12-31: the scripted run gave the same counts as in step 009, typed and spoken (criterion 9). The script read aloud, with earphones and the box ticked: every step, quantity and timer right (criterion 8), with one of the 14 lines said twice. [The rows](../../results.md#runs) |
| 010.8 | Failed first | The glossary gave 0.2 seconds for all three terms: 3 failed |
| 010.8 | Passes | The same tests, and the README, link and wording checks. The two pictures of the page were taken again, with the box in them. They showed that the empty line for the warning left a gap above the recipe, which is gone. The older messages about the microphone got the warning's box, so that they all look alike: seen in Chrome for each |
| 010.8 | Break: *speech counted after three readings* | The glossary no longer agrees: 3 failed |
| 010.9 | Failed first | `tests/test_voice_waiting.py` and `tests/test_voice_page.py`, for findings 2 and 3 |
| 010.9 | Break: *a stop logged in silence; never logged; asked after the reply is cancelled; the failed start's message emptied* | At least 1 failed each time |
| 010.9 | Passes | `make verify` on the content of `5487b8e`, but for the wording of three documents, with the speech models and `./cook` installed from nothing. The first try failed: two were running at once, and "back" was answered late (finding 5) |
| 010.9 | Measured | The scripted run after the fixes: the same counts as in row 010.7, typed and in Piper's voice |
| 010.10 | Passes | [Pull request 18](https://github.com/cferrante/voice-cooking/pull/18), 2026-12-31: the Linux check passed on `5487b8e` |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | A choice for earphones added: rows 010.12 to 010.15 and criteria 10 to 15. Criterion 5 now says how the box is set | The first live check failed with earphones. The spec had ruled out turning echo cancellation off, which is right for speakers only. [Decision 048](../../decisions/048-a-choice-for-earphones.md) has the measurements |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | With earphones and the box ticked, a cook who speaks as the first reply begins can get the warning by mistake. Following it brings back the lost words | Skipped: it needs speech in about the first half second, and the command is still carried out. Listening for 4 seconds would prevent most of it, but never check a short first reply. A known limit, stated in [using the assistant](../../using.md#if-you-arent-heard), the spec and [decision 048](../../decisions/048-a-choice-for-earphones.md), which has the measurements and says when to look again |
| 2 | "Every problem with the microphone is shown in an amber box" wasn't true: a start that fails was told in plain text | Fixed in `773c62f`: it is in the box too |
| 3 | The log gave the time for a reply to stop when nothing was playing | Fixed in `dfcf61d`: the line is written only when a reply was playing |
| 4 | Decision 029 gave the old length, 0.2 seconds, with no note | Fixed in `0f071c7`: a note points to decision 047 |
| 5 | The test for short words didn't show that a reply was playing | Fixed in `c9c0a92`: the reply's sound must still be coming when it stops. The test also waits longer: on a busy computer "back" was heard right but answered late, so it failed with 17 of 20 |
| 6 | The results didn't say how the box was set for the television | Fixed in `0f071c7`: it was unticked |
