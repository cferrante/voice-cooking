# Step 006: a microphone that isn't heard

## Status

Done

Amended 2026-12-26: the no-sound message stays long enough to read (criterion 3), and the agent's log says
when each message shows and clears (criterion 11). In a manual check, the message went before it could be read.

Amended 2026-12-26: the page names the microphone in use (criterion 13). In a manual check with earphones
plugged in, the browser was using the computer's built-in microphone, and nothing on the page said so.

Amended 2026-12-26: the no-sound message shows only for complete silence (criteria 2, 3 and 14). In a manual
check it showed in a quiet room with a working microphone, whose sound was too faint for the level to measure.

## Outcome

A cook whose microphone is silent, or too quiet, sees that on the page within seconds, with what to
check, before wondering why a command got no answer.

## Scope

| Part | What it does |
|---|---|
| Level meter | A bar on the page follows the sound the agent receives, with a mark at the level speech must stay above, for 0.2 s, to be [heard](../../glossary.md#heard). The agent measures it, with the same measure voice detection uses, so the bar and the detection can't disagree |
| Microphone's name | Beside the bar, the page names the microphone the browser gave it |
| No sound | After 5 s of complete silence, in which every sample of the sound is exactly zero, the page says: "I can't hear anything from the microphone. Say something: if the bar doesn't move, check that the right microphone is chosen and isn't muted." |
| Speech that is too quiet | When speech is [too quiet](../../glossary.md#too-quiet), recognised but not heard, the page says: "I can hear speech, but it's too quiet for me. Move closer, or turn up the microphone's input volume." |
| Microphone lost | When the browser reports that the microphone has gone, such as one unplugged, the session stops and the page says so |
| The agent's log | One line for each stretch of speech: its highest level, and whether it was heard. It holds no words. One line each time a message shows or clears, with the level at that moment |
| Voice detection's volume limit | Stays at 0.6: a reading from a real microphone, taken once the bar worked, gave no reason to lower it to 0.4 ([decision 030](../../decisions/030-volume-limit-from-real-microphone.md)) |
| README | "By voice" explains the bar and the messages |

## Out of scope

| Left out | Taken up in |
|---|---|
| The same reading on a Mac, where the slider and microphone differ | M2: the next step, running on a Mac |
| Saying the message aloud | Not planned: a spoken hint would also answer background speech. The page is where a session starts |
| Choosing a microphone on the page | Not planned: the browser and the system already offer it |
| Speech that was too quiet, in the turn log | Not planned here: the turn log holds turns, and this speech is never transcribed. The agent's log has its level |
| Clearer words when microphone permission is refused | Not planned here: the page already says it couldn't start, with the browser's reason |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | The page connected and the speech models loaded | Audio arrives | The agent sends the page the level, from 0 to 1, with the level speech must reach, at least 5 times a second |
| 2 | At any time in a session, not only at its start, with no reply playing | Every sample is exactly zero for 5 s without a break | The page is told that there is no sound: once for each such silence, however long it lasts. If the too-quiet message is showing, it is told once that message has gone |
| 3 | The no-sound message showing | Speech of at least 0.2 s is recognised, or 5 s pass with some sound, however faint, in every second | The page is told to clear it: at once for speech, after the 5 s for other sound. A shorter sound leaves it showing |
| 4 | Speech of at least 0.2 s that is [too quiet](../../glossary.md#too-quiet), whether it never reaches the mark or touches it too briefly | It is followed by a 0.8 s pause | The page is told once that speech is too quiet. No turn is logged and nothing is spoken |
| 5 | The too-quiet message showing | Speech loud enough to be heard starts, or 10 s pass with no more quiet speech | The page is told to clear it |
| 6 | Speech that stays above the mark long enough to be [heard](../../glossary.md#heard), its first and last sounds quieter | It is heard | No message is shown, and the turn is answered as before |
| 7 | Sound that isn't speech, below the mark or above it: steady noise | It lasts 30 s | Neither message is shown |
| 8 | A reply playing | The microphone gives no sound, or quiet speech is heard | No message is shown, since [echo cancellation](../../glossary.md#echo-cancellation) can silence the microphone then; the 5 s count starts when the reply ends |
| 9 | A session on the page, with a real microphone | It is muted in the system's settings, then unmuted and its input volume turned low, then restored | Manual check.<br/><br/>Pass: the no-sound message, then the too-quiet message, each show within the times above, and "next" is answered once the volume is restored. Then, with the microphone working and nobody speaking for a minute, the no-sound message doesn't show. The muting and the quiet minute are done again with background conversation and noise, simulated with a television: the no-sound message shows only while muted |
| 10 | A session on the page | The microphone is unplugged, or its permission is withdrawn | Manual check.<br/><br/>Pass: the page says "The microphone was disconnected.", in the same place as its other messages about the microphone, and Start works again |
| 11 | The page connected | A stretch of speech ends, heard or not; or a message shows or clears | The agent's log gets one line: for speech, its highest level and whether it was heard, and none of its words; for a message, which one, whether it showed or cleared, and the level |
| 12 | The bar and the log line working, no background sound, and the input volume of the microphone the page names set to 50 of 100 just before Start | A person says ten commands at their usual distance and voice | Manual check.<br/><br/>Pass: the ten levels, and the input volume before and after, are recorded in the plan, and the limit is set by decision 030's rule, which also says what happens if the input volume moved. If it becomes 0.4, both of that decision's checks pass, or it goes back to 0.6. Either outcome closes the step |
| 13 | More than one microphone, one of them chosen in the browser's settings | Start is pressed | Manual check.<br/><br/>Pass: the page names the chosen microphone beside the bar, from Start until Stop |
| 14 | A working microphone in a quiet room: the level reads zero, and a few samples in each second aren't zero | A minute passes | The no-sound message isn't shown |

## When it goes wrong

| Case | What the person sees | Criterion |
|---|---|---|
| The browser uses another microphone than the cook thinks, such as the built-in one with earphones plugged in | Its name beside the bar | 13 |
| The microphone in use is muted | A still bar and, after 5 s, the no-sound message | 2, 9 |
| The input volume is at 0, but a faint sound still gets through now and then | The no-sound message, which a short sound doesn't clear | 3, 9 |
| The input volume is too low | The bar moves but stops short of the mark, or only touches it; the too-quiet message follows the first words | 4, 9, 12 |
| The room is quiet, and its sound is too faint for the level to measure | A still bar, and no message | 9, 14 |
| The browser's noise suppression removes every trace of sound from a working microphone | The no-sound message, which asks for speech, and speech clears it | 2, 3 |
| Background conversation, or a television, is loud enough to be heard as speech | Nothing: it is logged as a turn that isn't a command and gets no reply, as before | None: unchanged |
| A muted microphone still sends a faint hiss | A still bar, and no message: it can't be told from a quiet room | None: a known limit |
| Other people talk far from the microphone | The too-quiet message, which is true but not useful; it clears after 10 s without such speech | 5 |
| Speech so faint that voice detection doesn't recognise it | A bar that stays well short of the mark, and no message | 1 |
| The microphone is unplugged in mid-session | The session stops, and the page says why | 10 |
| The agent stops, or the connection drops | "Disconnected.", as before | None: unchanged |

## Constraints

| Constraint | Limit |
|---|---|
| The level speech must reach | Voice detection's own [volume limit](../../glossary.md#volume-limit), a [level](../../glossary.md#level) of 0.6 today, about -50 [LUFS](../../glossary.md#lufs). The bar's mark and the messages read it from the detector's settings, so they follow it if it moves |
| What a zero level means | Quieter than about -70 [LUFS](../../glossary.md#lufs), where the measure stops, so not always complete silence. That is 0.4 on the detector's scale: the level goes from 0.4 straight to zero |
| What a muted microphone sends | Measured 2026-12-26 on one microphone, through Chrome on Windows: muted for 21 s, every sample was exactly zero; not muted, in a quiet room for 25 s, 1% to 29% of the samples in each second weren't. The level read zero for both. With a television on, on that microphone and a built-in one: muted for 24 s and 27 s, every sample was zero; not muted, for nearly 3 minutes on each, every second had some that weren't |
| Background sound in the manual checks | A television stands in for the conversation, music and noise of a busy kitchen. It is easy to repeat, but its volume and content aren't fixed, so its results are observations, not exact measurements |
| The browser may move the input volume | Measured 2026-12-26, Chrome on Windows: set to 50, the system's input volume was found at 97 during a session, with a television playing loud music. The browser's automatic volume, which the page asks for, is the likely cause. It stays on ([decision 031](../../decisions/031-browser-automatic-volume-stays-on.md)) |
| What that limit costs today | Of 13 commands spoken by Piper ([decision 012](../../decisions/012-test-speech-made-by-piper.md)), 8 were detected at 30 [dB](../../glossary.md#decibel-db) quieter, 1 at 35 dB and none at 40 dB, while Whisper ([decision 010](../../decisions/010-local-speech-in-process.md)) read all 13 correctly (measured 2026-12-26, [decision 030](../../decisions/030-volume-limit-from-real-microphone.md)) |
| A real voice through a browser | Measured 2026-12-27 for criterion 12: ten commands at an input volume of 50 reached 0.66 to 0.86, and all ten were heard. One person, one microphone |
| Downloads | None: no new package, model or tool |
| Network | The level goes only to the page, over the WebSocket it already has ([decision 016](../../decisions/016-pipecat-over-websocket.md)), on the loopback address |
| Tests | Every criterion not marked manual is a test in `make verify-fast`, or in `make verify` if it needs a speech model |
| Cost | None in money |

## Decisions

| Decision | Record |
|---|---|
| The agent measures the level, so the bar shows what voice detection judges | [029](../../decisions/029-agent-measures-microphone-level.md) |
| A reading from a real microphone decides whether voice detection's limit moves | [030](../../decisions/030-volume-limit-from-real-microphone.md) |
| The browser goes on adjusting the microphone's volume, since quiet voices are heard better | [031](../../decisions/031-browser-automatic-volume-stays-on.md) |
