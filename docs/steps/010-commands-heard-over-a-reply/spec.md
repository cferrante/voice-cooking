# Step 010: commands heard over a reply

## Status

Approved

## Outcome

A cook who says a command while the assistant is talking is nearly always heard the first time, short words such as
"back" included, and the reply stops. A television or people talking don't make it stop.

## Scope

| Part | What it does |
|---|---|
| Short words | Speech counts once it has stayed at or above the volume limit for 0.064 seconds, in place of 0.2. The volume limit stays at 0.6 |
| The too-quiet message | Unchanged: it is still about speech of at least 0.2 seconds, so a clatter doesn't bring it up |
| How long a reply takes to stop | Measured in real sessions and recorded in [the results](../../results.md). Today there is only an estimate, about 1.25 seconds after the cook finishes speaking |
| Documents | The README, [using the assistant](../../using.md) and [the glossary](../../glossary.md) give the new length, and say that a word can still be lost |

## Out of scope

| Left out | Why, or taken up in |
|---|---|
| A word that the browser's [echo cancellation](../../glossary.md#echo-cancellation) removes almost completely | It never reaches the assistant. Turning echo cancellation off would let the assistant hear itself through speakers. A known limit: say it again |
| Turning the reply down as soon as someone speaks | A television and ordinary talk would do it too: 8 times in one minute of noise |
| A shorter pause at the end of speech, now 0.8 seconds | It would stop a reply sooner, but could cut a slow speaker in two. Decided after the measurement in criterion 7 |
| Accepting misheard words, such as "stop the time" | M3, where the speech model is chosen by results |
| A wake word | Not planned here |
| Saying an answer again after a timer's end has cut it off | A known limit: "repeat" reads the step again, and a question can be asked again. Taken up if turn logs show it happening often |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | Sound that is recognised as speech and is at or above the limit | It lasts 0.064 seconds, then 0.032 seconds | The first is accepted as speech. The second isn't |
| 2 | Sound recognised as speech but below the limit, however long | It is given to voice detection | It isn't accepted, as today |
| 3 | "Next", "back" and "repeat", each said 20 times by Piper | Each is given to the whole assistant while a reply plays | At least 18 of 20 of each are taken as the command, and the reply stops |
| 4 | The 19 background sentences of [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md), said by Piper | They are given to the whole assistant while a reply plays | At most 5 get a reply, as today. Speech that isn't a command or a question never stops the reply |
| 5 | Ten commands, five of them short, said by a person over a long reply | Once with earphones and once through a laptop's speakers, with the input volume at 75 | Manual check.<br/><br/>Pass: at least 16 of the 20 are carried out the first time. Today's setting gave 13 on recordings, and the new one 17 |
| 6 | Ten minutes of a television, with nobody speaking to the assistant | A session runs | Manual check.<br/><br/>Pass: at most two turns get a reply or are taken for a command, the limit in [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md) |
| 7 | The session of criterion 5 | Its logs are read | The results give the median and the longest time from the end of a command to the reply stopping |
| 8 | The script read aloud in step 009 | It is read again, waiting for each reply | Manual check.<br/><br/>Pass: every step, quantity and timer is right, as in step 009 |
| 9 | The scripted run | It is run typed, then spoken | No count is worse than the last run of its kind |

## When it goes wrong

| Case | What the cook hears or sees | Criterion |
|---|---|---|
| The browser removes the word | Nothing: the reply goes on, and the page shows no new words. The cook says it again. The documents say so | 5 |
| The word is heard wrong | Nothing by voice, as today. The page shows what was heard | 5 |
| A television or talk is taken for speech | The reply goes on, unless the words are a command | 4, 6 |
| A short noise is taken for speech just as a timer ends | The announcement can wait up to 5 seconds, as in step 009 | 6 |
| The cook is too quiet | The page's message, as today | 2 |
| A timer's end cuts off an answer | The announcement, and the answer isn't given again, as today: a known limit | None: [decision 043](../../decisions/043-timer-ends-wait-their-turn.md) |

## Constraints

| Constraint | Limit |
|---|---|
| Why commands are missed, measured 2026-12-30 | One person and one pair of wired earphones, 50 commands in five runs. 11 were missed, 8 of them "back", in silence too: it stays over the limit for only 0.10 to 0.16 seconds. Two more left almost no sound, both with echo cancellation on |
| The new length, measured on the same recordings | 46 of 50 right, in place of 39. "Back" 9 of 10, in place of 2 |
| Background sound, measured 2026-12-30 | One minute of television, talk, a pan and cutlery: 8 false starts at both lengths, none a command |
| Recordings of a person | Never committed. Deleted when the step is done |
| New packages and downloads | None |
| Cost | None |

## Decisions

| Decision | Record |
|---|---|
| Speech counts after 0.064 seconds, with the volume limit left at 0.6 | [047](../../decisions/047-speech-counts-after-two-readings.md) |
