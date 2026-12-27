# Step 006: a microphone that isn't heard, plan

Milestone: M2 · Step: 006 · Status: Done

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

How the step is built, part by part, before any row.

| Part | How |
|---|---|
| Reading the detector | A small subclass of Pipecat's Silero detector ([decision 016](../../decisions/016-pipecat-over-websocket.md), [voice detection](../../glossary.md#voice-detection)), in `voice/pipeline.py`, notes for each 32 ms of sound its score for speech, its level and whether it is hearing speech. The detector's own behaviour doesn't change |
| The rules | A new module, `voice/microphone.py`, with no Pipecat, no audio device and no clock. It takes those readings and says when to show or clear a message, and when a stretch of speech has ended. Time is counted from the sound received |
| Sending to the page | Pushed over the open WebSocket ([decision 016](../../decisions/016-pipecat-over-websocket.md)) as sound arrives, with no polling and no timer. Every third reading, about 10 a second, goes into a queue in memory, as does a message when it changes. A task of its own waits on the queue and sends each one |
| The page | A bar with a mark, and a line of text under it. It shows what it is sent and decides nothing, apart from noticing that the browser has lost the microphone |
| The volume limit | One constant, passed to the detector; the mark and the rules read it back from the detector's settings |
| Test-first | Each row's tests are seen failing for the right reason, then the code; then at least one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| Quiet speech can touch the mark without staying there for the 0.2 s detection needs, so it isn't [heard](../../glossary.md#heard) though its highest level reads 0.6 | 006.1: the rule asks whether speech was heard, not how high its level went ([too quiet](../../glossary.md#too-quiet)) |
| Detection smooths the level ([smoothing](../../glossary.md#smoothing)), so after a sound the level fades towards zero and never quite reaches it | 006.1: the no-sound rule reads the level before smoothing; the bar shows the smoothed one, which is what the limit is compared with. 006.10 replaces that level with the samples themselves |
| The level reads zero for a quiet room as well as for a muted microphone | 006.10: the no-sound rule asks whether every sample is exactly zero |
| A quiet room's sound is mostly zeros, so unbroken sound may never come and the message would stay | 006.10: some sound in every second is enough to clear it |
| The processor waits while speech is turned into text, so a level sent in line with the audio would freeze, then arrive in a burst | 006.3: a task of its own sends it; tested with a transcriber that takes a second |
| The assistant's own voice, or [echo cancellation](../../glossary.md#echo-cancellation), changes what the microphone gives during a reply | 006.1: nothing is judged while a reply plays, and the 5 s count starts again when it ends |
| Reading the detector's score and level uses parts of Pipecat that aren't public | 006.2: kept in one class, with a test on the real detector that fails if they change |
| A level sent 10 times a second could fill the page's list of events | 006.4: the level moves only the bar |
| Muting or turning down one microphone while the browser uses another | 006.4: the page names the one in use |
| A message that goes before it can be read | 006.8: only recognised speech clears the no-sound message at once |
| The browser may move the system's input volume during a session | 006.6 and 006.7: it is set just before Start, and written down before and after |
| The input volume is left at 50, or where the browser moved it, after the reading | 006.7: today's value is written down first and put back at the end |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 006.1 | The rules for the messages, and for a stretch of speech | `tests/test_microphone.py`, with made-up readings: no sound for 5 s, told once and cleared by any sound, at the start and later in a session; quiet speech told after the pause, cleared by speech that is heard or after 10 s; speech that touches the mark but isn't heard counts as quiet; nothing shown for heard speech, noise or while a reply plays; one summary for each stretch (AC 2-8, 11) | Tests pass; one break caught for each message | ✅ |
| 006.2 | Readings from the real detector | `tests/test_voice_detector.py`: 30 s of steady noise at two levels gives no message (AC 7). Marked `model`, with commands spoken by Piper: full volume is heard with no message, and 40 dB quieter gives the too-quiet message and no turn (AC 4, 6) | Tests pass; one break caught; the detector's results on the same speech are the same with and without the subclass | ✅ |
| 006.3 | The level, the messages and the log line leave the agent | `tests/test_voice_level.py`: the level and the limit arrive at least 5 times a second, also while speech is being turned into text; a message is sent when it changes, and not during a reply; the log line holds the highest level and whether it was heard, and none of the words (AC 1, 2, 8, 11) | Tests pass; one break caught | ✅ |
| 006.8 | The no-sound message stays long enough to read, and the log says when each message shows and clears | `tests/test_microphone.py`: a short sound leaves the message showing, and so do several with silence between; recognised speech clears it at once; 5 s of unbroken sound clears it (AC 3). `tests/test_voice_level.py`: a log line for each message shown and cleared, with the level (AC 11) | Tests pass; one break caught for each way of clearing | ✅ |
| 006.4 | The page names the microphone, shows the bar, its mark and the message, and says when the microphone is lost (AC 13) | None for the page's own code: a manual check, as for the page before | The bar moves with a voice; the message shows and clears; Stop clears both | ✅ |
| 006.10 | The no-sound message shows only for complete silence, and never replaces the too-quiet message | `tests/test_microphone.py`: a minute with the level at zero and a trace of sound in each second shows nothing (AC 14); 5 s of exact zeros shows the message (AC 2); it clears after 5 s with a trace in every second, and stays if one second has none (AC 3); it waits while the too-quiet message shows (AC 2). `tests/test_voice_detector.py`: the real detector tells exact zeros from samples of 1 (AC 2, 14) | Tests pass; one break caught for each rule; with a real microphone, a quiet minute shows no message, and muting shows it after 5 s | ✅ |
| 006.5 | README and changelog explain the bar and the messages, with a short table, "If you aren't heard": the bar doesn't move, another microphone is named, the bar stops short of the mark. It also says that the browser may change the input volume, and that it can stay changed after Stop | None: text only | The link, README and wording checks pass; each quoted message matches the code | ✅ |
| 006.9 | A review of the branch by a reader who didn't write it, given this step's spec and plan and the repository guide's invariants | None: a review. A fix for a finding starts with a test that fails | Every finding under Review findings with its outcome. If row 006.7 moves the limit, that change is reviewed too | ✅ |
| 006.6 | The microphone muted, turned down, left quiet for a minute, and unplugged; muted and left quiet again with background conversation and noise, simulated with a television | None: a manual check (AC 9, 10) | Each result in Evidence. If the quiet minute shows the no-sound message again, the rule changes in a new row | ✅ |
| 006.7 | The reading at an input volume of 50, set just before Start, with no background sound, and the limit it sets | None: a manual check (AC 12). If the limit moves, a test that 35 dB quieter speech is heard fails first | The ten levels, and the input volume before and after, in Evidence, the limit set by [decision 030](../../decisions/030-volume-limit-from-real-microphone.md)'s rule, and its dated note added | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| 006.1 | Measured: the planned rule on the real detector, before any code | 2026-12-26, 13 commands and one longer sentence spoken by Piper over faint noise: at full volume and 10 and 20 dB quieter, all 14 heard; at 35 dB, 7 touched the mark but weren't heard; at 40 dB, none heard and 13 found too quiet. "back" at 40 dB was too short to count. 30 s of steady noise at four levels gave no speech |
| 006.1 | Failed first | 13 failed: the module had its names but no rules |
| 006.1 | Passed first time | The 7 cases where nothing should show, which an empty module meets; the breaks below prove each |
| 006.1 | Passes | `make verify-fast` 402 passed |
| 006.1 | Break: *the no-sound rule reads the smoothed level* | 1 failed |
| 006.1 | Break: *"too quiet" judged by the highest level, not by whether speech was heard* | 1 failed: speech that touches the mark |
| 006.1 | Break: *a message for speech that was heard* | 2 failed |
| 006.1 | Break: *any sound taken for speech* | 11 failed. The noise tests missed it at first, since their noise never paused; they now end with a silence |
| 006.1 | Break: *quiet speech judged over a reply* | 2 failed |
| 006.1 | Break: *silence counted during a reply* | 1 failed |
| 006.1 | Break: *silence counted across sounds* | 2 failed |
| 006.1 | Break: *a sound shorter than 0.2 s judged* | 1 failed |
| 006.1 | Break: *no pause needed; a message that never goes, or that sound or heard speech doesn't clear* | Four breaks, each caught |
| 006.2 | Failed first | 11 failed: the detector told nothing |
| 006.2 | Passed first time | The 2 noise tests, where nothing should show, and the 3 comparisons with the plain detector; the last two breaks prove the noise tests and two of the comparisons |
| 006.2 | Passes | `make verify` passed: 407 tests, and 42 with the speech models |
| 006.2 | Break: *the level before smoothing replaced by the smoothed one* | 2 failed |
| 006.2 | Break: *all sound, silence included, taken for speech* | 8 failed |
| 006.2 | Break: *speech that was accepted not reported as heard* | 4 failed |
| 006.2 | Break: *each reading told again* | 10 failed |
| 006.2 | Break: *any sound above zero taken for speech* | 3 failed, both noise tests among them |
| 006.2 | Break: *the subclass changes the level the detector uses* | 10 failed, among them the comparisons at full volume and 30 dB quieter |
| 006.3 | Failed first | 6 failed: nothing was sent or logged |
| 006.3 | Passed first time | The two tests through the running agent of when a message is sent, added after the code; the three breaks of the agent's own wiring prove them |
| 006.3 | Passes | `make verify` passed: 415 tests, and 42 with the speech models; the new tests pass 8 times out of 8, run at once |
| 006.3 | Break: *the level sent in line with the audio* | 1 failed: it stopped while speech was turned into text |
| 006.3 | Break: *one level a second* | 5 failed |
| 006.3 | Break: *a reply never counts as playing* | 2 failed |
| 006.3 | Break: *a reply counted as over once its audio is sent; one being made not counted* | 2 failed; 1 failed |
| 006.3 | Break: *the agent's wiring: a reply never playing, always playing, the detector not connected* | 1, 1 and 3 failed |
| 006.3 | Break: *no log line* | 2 failed |
| 006.8 | Failed first | 5 failed: any sound cleared the message, and no message was logged |
| 006.8 | Passes | `make verify` passed: 419 tests, and 42 with the speech models. In Chrome 159 with no window, the message stayed through two short faint sounds and went when "next" was said, 6.3 s after it showed |
| 006.8 | Break: *any sound clears it, as before* | 4 failed |
| 006.8 | Break: *a moment taken for speech clears it* | 3 failed |
| 006.8 | Break: *speech doesn't clear it at once; sound never clears it* | 3 failed; 2 failed |
| 006.8 | Break: *sound counted across silences* | 3 failed |
| 006.8 | Break: *a message not logged; the wrong one named when it clears* | 1 failed; 3 failed |
| 006.4 | Passes | 2026-12-26, Chrome 159 with no window, a generated recording as its microphone: the bar moves and turns green past the mark; each message shows and clears; Stop, and a lost microphone (its event sent by script), clear both, and Start works again |
| 006.4 | Measured: the browser adjusts the volume | A "next" made 45 dB quieter was still heard, at 0.64. "how much butter?" made 58 dB quieter wasn't, at 0.49. Room noise at -82 dBFS read as zero, so the no-sound message showed with a working microphone: criterion 9's quiet minute decides whether real rooms do that |
| 006.4 | Measured: first manual check, a real microphone | 2026-12-26: at an input volume of 0 the no-sound message showed, but cleared too soon to read (row 006.8). Quiet speech from across the room was heard, at levels of 0.65 to 0.71, so the too-quiet message rightly didn't show; the check is repeated at a very low input volume |
| 006.4 | Measured: second manual check, a real microphone | 2026-12-26: with earphones plugged in, their volume at 0 and then muted, speech was still heard at 0.76 or more: the browser was using the built-in microphone. The page now names the one in use, and the check is repeated |
| 006.4 | Passes | Chrome 159 with no window: the microphone's name shows from Start to Stop, and the mark appears with the first level |
| 006.4 | Passes | 2026-12-26, third manual check, a real microphone: every step. The page named the chosen microphone; muted, the no-sound message showed and stayed until speech, 25 s later; a whisper at an input volume of 0 showed the too-quiet message |
| 006.4 | Measured: levels in that check | "next" at the usual input volume: 0.68 to 0.78, against a limit of 0.60. The whisper touched the mark, at 0.60, and wasn't heard |
| 006.4 | Measured: not muted, at a low input volume | With nobody speaking, the level read zero and the no-sound message showed. Once, it replaced the too-quiet message after 4.6 s |
| 006.10 | Measured: before any code, two real microphones | 2026-12-26: only muting gave exact zeros, with a television on or off; the figures are in the spec's constraints |
| 006.10 | Failed first | 4 failed: a quiet room showed the message through the real detector, its trace of sound was taken for silence and didn't clear the message, and the no-sound message replaced the too-quiet one |
| 006.10 | Passed first time | The rules' own quiet minute, and the count starting again after a second with no sound; the breaks below prove both |
| 006.10 | Passes | `make verify` passed: 425 tests, and 42 with the speech models. In Chrome 159 with no window, faint room noise showed nothing, and the message came 5 s into complete silence |
| 006.10 | Passes | 2026-12-26, manual check with a real microphone, in two sessions: the no-sound message showed only while muted, twice in each, with a television on or off, and went after unmuting. "next" was then answered, at 0.70 and 0.92 |
| 006.10 | Measured: the input volume in that check | It went up again during a session, with the television on. Once, something other than a command was then heard as speech, at 0.78, and got no reply |
| 006.10 | Break: *a level of zero taken for silence, as before* | 2 failed |
| 006.10 | Break: *zeros counted across faint sound* | 10 failed, the quiet minute among them |
| 006.10 | Break: *only unbroken sound clears it, as before; sound never clears it* | 1 failed; 3 failed |
| 006.10 | Break: *a second with no sound doesn't start the count again* | 6 failed |
| 006.10 | Break: *the no-sound message replaces the too-quiet one* | 1 failed |
| 006.10 | Break: *silence never told; silence judged during a reply* | 4 failed; 3 failed |
| 006.5 | Passes | The link, README and wording checks pass, and the three quoted messages match the code. The changelog lines get their pull request link when it is opened |
| 006.9 | Failed first | For finding 1, 2 failed; for finding 4, 2 failed. Finding 8 was seen in Chrome 159 with no window |
| 006.9 | Passed first time | The tests for findings 3 and 5, whose code was right; the breaks below prove them |
| 006.9 | Passes | `make verify` passed: 432 tests, and 42 with the speech models |
| 006.9 | Break: *any moment of speech restarts the 10 s; quiet speech never does* | 2 failed; 3 failed |
| 006.9 | Break: *an error ends the task; isn't logged; is logged every time* | 2, 2 and 1 failed |
| 006.9 | Break: *the limit written in; silence during a reply not counted; the level task left running* | 1 failed for each |
| 006.6 | Measured: first unplugging, a real microphone | 2026-12-26: Chrome reported it at once and the session stopped, but the message was missed, on the small line under the title. It now shows in large type with the other microphone messages, and the check is repeated |
| 006.6 | Passes | 2026-12-27, manual check with a real microphone: a quiet minute showed nothing, with a television on or off; muted, the no-sound message showed and went after unmuting, both times; a whisper at an input volume of 0 showed the too-quiet message, and "next" was answered once the volume was restored |
| 006.6 | Passes | 2026-12-27, unplugged again: the message was seen, and Start began a new session with the built-in microphone, from step 1 |
| 006.7 | Measured: ten commands at an input volume of 50, still 50 afterwards, so the reading counts | 2026-12-27, the microphone of a pair of wired earphones: 0.66, 0.72, 0.77, 0.77, 0.73, 0.80, 0.82, 0.82, 0.86 and 0.83. All ten were heard, so the limit stays at 0.6 and neither check at 0.4 is needed |
| 006.7 | Measured: the replies | Nine of the ten got the right reply the first time. One "how much butter?" was heard, at 0.77, but misread and answered "I didn't find that ingredient."; said again, it was right, at 0.80 |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | Row 006.8 added after row 006.3, and done before row 006.4 is finished | The first manual check found the no-sound message cleared too soon to read. The tests missed it because they checked what the spec asked, that any sound clears it, and the spec didn't ask for time to read it |
| 2 | Row 006.9 added: the review has a row of its own, before the last manual checks | The plan had a section for the findings, but nothing said when the review happens. Done before rows 006.6 and 006.7, those checks run on reviewed code |
| 3 | Criterion 13 added, and built in row 006.4: the page names the microphone in use | The second manual check muted one microphone while the browser used another, and nothing on the page showed it. The no-sound message says to check the right one is chosen, which needs its name |
| 4 | Row 006.10 added, with criterion 14, before the README and the review | The no-sound message showed in a quiet room with a working microphone. The spec had listed this as a risk for criterion 9's quiet minute to settle, and an early quiet minute did. The tests missed it because their silence was a level of zero, as the spec asked |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | A moment of sound taken for speech restarted the too-quiet message's 10 s, so it could stay up for good and hold back the no-sound message | Fixed in `0f71773`: only quiet speech of 0.2 s or more restarts them |
| 2 | Decision 030 didn't say what a reading is worth if the input volume moves during it | Fixed with this table: decision 030 now says when the reading counts, when it is repeated and when it is inconclusive |
| 3 | No test showed that the limit sent to the page is the detector's own | Fixed in `2bd2e14`: a test with the detector's limit changed to 0.4 |
| 4 | An error while sending a level ended the task that sends them, with nothing in the log | Fixed in `6eb05b5`: the first error is logged, and the levels after it still go |
| 5 | No test for silence during a reply, or for ending the level task with the session | Fixed in `2bd2e14`: a test for each |
| 6 | Keeping the browser's automatic volume on had no decision record, and its benefit wasn't measured | Fixed with this table: measured, and recorded as [decision 031](../../decisions/031-browser-automatic-volume-stays-on.md) |
| 7 | The README's Status says this step's work comes next | No change needed yet: the step's closing commit updates it, as the repository guide asks |
| 8 | A microphone lost while the page was starting showed "Couldn't start" with an internal error, and pressing Start again at once failed too | Fixed in `a1140c0`: reproduced in Chrome before the fix, and gone after it |
