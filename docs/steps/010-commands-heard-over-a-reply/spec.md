# Step 010: commands heard over a reply

## Status

Approved

## Outcome

A cook who says a command while the assistant is talking is nearly always heard the first time, short words such as
"back" included, and the reply stops, with earphones or through speakers. A television or people talking don't make it stop.

## Scope

| Part | What it does |
|---|---|
| Short words | Speech counts once it has stayed at or above the volume limit for 0.064 seconds, in place of 0.2. The volume limit stays at 0.6 |
| A choice for earphones | A box on the page, "I'm using earphones", unticked at first. Ticked, [echo cancellation](../../glossary.md#echo-cancellation) is off from the next Start. The browser keeps the choice, and the box can't be changed during a session |
| A warning when the choice is wrong | With the box ticked, the page says when the assistant hears itself, and what to do |
| The agent's log | It says whether echo cancellation is on in a session, and what the warning was decided on, so a later problem can be looked into |
| The too-quiet message | Unchanged: it is still about speech of at least 0.2 seconds, so a clatter doesn't bring it up |
| How long a reply takes to stop | Measured in real sessions and recorded in [the results](../../results.md). Before this step there was only an estimate, about 1.25 seconds after the cook finishes speaking |
| Documents | The README, [using the assistant](../../using.md) and [the glossary](../../glossary.md) give the new length and the choice for earphones, and say that a word can still be lost |

## Out of scope

| Left out | Why, or taken up in |
|---|---|
| Words lost with earphones and the box unticked | They never reach the assistant, so it can't say so. A known limit: tick the box, or say it again |
| Choosing between earphones and speakers by itself | Taken up if the warning proves reliable: [decision 048](../../decisions/048-a-choice-for-earphones.md) |
| Turning the reply down as soon as someone speaks | A trial gave no more commands right the first time, and a television and ordinary talk would do it too: 8 times in one minute of noise |
| Command words in the speech model's hint | A trial understood 15 of 18 pieces of speech, against 14 of the same 18 without them: [decision 048](../../decisions/048-a-choice-for-earphones.md) |
| A wait for the end of speech shorter than 0.8 seconds of silence | The reply would stop sooner. But a cook who pauses in the middle of a command, as in "start the … timer", could be taken to have finished: the two halves would be heard separately, and neither is a command. Decided after the measurement in criterion 7 |
| Accepting misheard words, such as "stop the time" | M3, where the speech model is chosen by results |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | Sound that is recognised as speech and is at or above the limit | It lasts 0.064 seconds, then 0.032 seconds | The first is accepted as speech. The second isn't |
| 2 | Sound recognised as speech but below the limit, however long | It is given to voice detection | It isn't accepted |
| 3 | "Next", "back" and "repeat", each said 20 times by Piper | Each is given to the whole assistant while a reply plays | At least 18 of 20 of each are taken as the command, and the reply stops |
| 4 | The 19 background sentences of [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md), said by Piper | They are given to the whole assistant while a reply plays | At most 5 get a reply, no more than before this step. Speech that isn't a command or a question never stops the reply |
| 5 | Ten commands, five of them short, said by a person over a long reply | Once with earphones and the box ticked, and once through a laptop's speakers and the box unticked, with the input volume at 75 | Manual check.<br/><br/>Pass: at least 16 of the 20 are carried out the first time. On recordings, 0.2 seconds gave 13 and 0.064 seconds gave 17 |
| 6 | Ten minutes of a television, with nobody speaking to the assistant | A session runs | Manual check.<br/><br/>Pass: at most two turns get a reply or are taken for a command, the limit in [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md) |
| 7 | The session of criterion 5 | Its logs are read | The results give the median and the longest time from the end of a command to the reply stopping |
| 8 | The script read aloud in step 009 | It is read again, waiting for each reply | Manual check.<br/><br/>Pass: every step, quantity and timer is right, as in step 009 |
| 9 | The scripted run | It is run typed, then spoken | No count is worse than the last run of its kind |
| 10 | The box unticked, as on a first visit, then ticked | Start is pressed | The microphone is asked for with echo cancellation on, then off. Automatic volume and noise suppression stay on both times. The page says beside the box what it is for, and shows whether echo cancellation is on |
| 11 | The box ticked | The page is loaded again, then a session runs | It is still ticked, and it can't be changed until the session ends |
| 12 | The box ticked | At least half of the first 1.5 seconds of a session's first reply is taken for speech, then less than half | The first shows the warning, and the reply goes on. The second doesn't. With the box unticked, neither does |
| 13 | A long reply, with earphones and the box ticked, then through a laptop's speakers and the box unticked. Both times a television is on at a normal listening volume, 2 to 3 metres away | "Next" is said once, 1.5 seconds after the reply begins, in five new sessions of each | Manual check.<br/><br/>Pass: at least 4 of 5 of each are carried out. A half that gives fewer is repeated with the television off: 4 of 5 then passes too, and the television is recorded as a known limit. The results say how often the television brought up the warning |
| 14 | A laptop's speakers and the box ticked | A session starts, and nobody speaks | Manual check.<br/><br/>Pass: the warning is shown during the first reply |
| 15 | A session with the box ticked, and one with it unticked | Each starts, and its first reply plays | The agent's log says for each whether echo cancellation is on. With the box ticked, it also gives how much of the first 1.5 seconds was taken for speech, and the share that brings up the warning. It holds no sound and no words from it |

## When it goes wrong

| Case | What the cook hears or sees | Criterion |
|---|---|---|
| Earphones, and the box unticked | The first words of a session can be lost: the reply goes on, and the page shows no new words. The cook says it again, or ticks the box. The page and the documents say so | 10 |
| Speakers, and the box ticked | Commands said over a reply aren't understood. The page shows: "I can hear myself. Press Stop, untick 'I'm using earphones', then press Start." | 12, 14 |
| A television brings up the warning | The same message. Following it brings back the default | 13 |
| Earphones, the box ticked, and the cook speaks as the first reply begins | The command is carried out, but the same message may be shown by mistake. A known limit: [using the assistant](../../using.md#if-you-arent-heard) says to leave the box ticked | 12 |
| The word is heard wrong | Nothing by voice. The page shows what was heard | 5 |
| A television or talk is taken for speech | The reply goes on, unless the words are a command | 4, 6 |

## Constraints

| Constraint | Limit |
|---|---|
| Measurements this step rests on | One person and one pair of wired earphones, 2026-12-30 and 2026-12-31: short words in [decision 047](../../decisions/047-speech-counts-after-two-readings.md), echo cancellation in [decision 048](../../decisions/048-a-choice-for-earphones.md) |
| Recordings of a person | Never committed. Deleted when the step is done |
| New packages and downloads | None |
| Cost | None |

## Decisions

| Decision | Record |
|---|---|
| Speech counts after 0.064 seconds, with the volume limit left at 0.6 | [047](../../decisions/047-speech-counts-after-two-readings.md) |
| The cook says when they use earphones, and is warned if that is wrong | [048](../../decisions/048-a-choice-for-earphones.md) |
