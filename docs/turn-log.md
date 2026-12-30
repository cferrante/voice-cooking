# The turn log

The log is there to improve the assistant: it shows what cooks say, which words the rules miss, and
which background speech gets a reply by mistake. A person reads it to decide which rule to change
and what to test. The assistant doesn't learn from it or send it anywhere.

Every turn, typed or spoken, is appended to the turn log as one line of JSON, at `--log PATH`,
else the `TURN_LOG` variable, else `./turns.jsonl`, which git ignores; an empty setting counts
as unset. Times ending `_us` are in microseconds.

| Field | On | Holds |
|---|---|---|
| `time` | Every line | When the turn ended: the date, the time and its difference from UTC (RFC 3339) |
| `recipe` | Every line | The recipe's title. The link to a recipe shared in Mealie is never here, because anyone who has it can read the recipe |
| `input` | Every line | What the cook typed, or what speech-to-text heard; empty on a timer line |
| `action` | Every line | What the session did, such as `next`. The timers' are below. `not_found` is a "how much" of something not listed, `not_understood` any other question it can't answer, and `unknown` anything else |
| `reply` | Every line | What the cook was told; empty when nothing was said, as for a waiting reply that was dropped |
| `step_before`, `step_after` | Every line | The step before and after the turn |
| `match_us` | Cook's turns | Time to choose the action |
| `turn_us` | Cook's turns | The whole turn: typed, from reading the line to writing the reply; spoken, from the end of speech to the last of the reply's audio |
| `source` | Every line | `text` (typed), `voice` (spoken), or `timer` (a timer's end, which is no cook's turn) |
| `stt_us` | Voice lines | Speech-to-text (STT) time: Whisper turning what the cook said into text |
| `reply_start_us` | Voice lines | The cook's wait: from the end of speech to the first reply audio, text-to-speech (TTS) included. A question's reply that waited for another to end counts that wait. With no reply audio, it is the time until the turn ended |
| `timer_step` | Timer lines | The step the timer came from; `step_before` and `step_after` are where the cook was |

The actions for steps and timers:

| `action` | What happened |
|---|---|
| `which_step` | The cook asked which step they are on |
| `timer_start` | A timer started |
| `timer_none` | None started: the rules find no time in the step |
| `timer_running` | None started: that step's timer is already running |
| `timer_left` | The cook asked how long is left |
| `timer_stop` | A timer was stopped. It has no `timer_done` line |
| `timer_not_stopped` | None was stopped: none was running, it had just ended, or it wasn't clear which was meant |
| `timer_done` | A timer ended. Each end has a line of its own, with `source` set to `timer` |
