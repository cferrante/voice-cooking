# Using the assistant

What it accepts, how it behaves, and what to do when something goes wrong. To install and start it, see the
[README](../README.md#run-it).

The assistant hears with Whisper, which turns speech into text, and speaks with Piper, which turns text into speech.

## Commands

| Command | Forms accepted | Reply |
|---|---|---|
| Next | `next`, `next step` | The next step; on the last step, says so |
| Back | `back`, `go back`, `previous` | The step before; on the first step, says so |
| Repeat | `repeat`, `repeat that`, `again` | The current step again |
| Quantity | `how much <ingredient>?` or `how many <ingredient>?`, alone or ending in `do I need`, `do I use`, `do I add` or `do I put in` | The recipe's own line for a listed ingredient, or each line that matches |
| Which step | `what step am I on?`, `which step am I on?`, `what step is this?` | The step's number: "Step 3 of 6." |
| Start a timer | `start the timer`, `set a timer` | Starts the current step's timer, as long as the step says; a range times its shorter end. When the step gives several times, it times the first and says so. With no time, or while that step's timer runs, says so |
| Time left | `how long is left?`, `how long is left on the timer?`, `how much time is left?`, `check the timer`, `check the timers` | About how long every timer has left, the next to end first; in seconds under a minute |
| Stop a timer | `stop the timer`, `cancel the timer` | Stops the only one running. With several, stops none and names them |
| | `stop the step 3 timer`, `stop step 3 timer`, `stop the timer for step 3`, or each with `cancel` or `three` | Stops that one |
| A question it can't answer | `how much flour?`, when the recipe lists no flour | "I didn't find that ingredient." |
| | `how long do I cook it for?`, `how much butter goes in?` | "I didn't understand that question." |
| Anything else | | "I can't do that yet." By voice, silence |

A question is a sentence, or part of one, that starts with a word such as "how", "what", "can" or "is", and
holds "I" or the name of a listed ingredient. A short "how much flour?" counts too. Fixed rules decide this,
so some real questions are missed: "How hot should the pan be?" is one
([decision 028](decisions/028-questions-answered-by-rule-and-wait.md)).

Type one command on each line: a line counts as a command only when it holds nothing else. "Next. How much
flour?", typed as one line, answers the question and stays on the same step; [by voice](#by-voice), the
command wins.

Case, surrounding spaces and trailing punctuation are ignored.

The timer commands take only the forms that speech-to-text hears reliably: "start timer" is often heard
as "Star Timer" (decisions [024](decisions/024-timer-started-by-command.md) and
[044](decisions/044-timers-checked-and-stopped-by-phrase.md)).

### Timers

| Behavior | Detail |
|---|---|
| Each step can have a timer of its own | Its name is its step: "the step 3 timer". Any number can run at once, and moving between steps doesn't affect them |
| The recipe gives the length | "Set a timer for 10 minutes" isn't understood |
| "Stop the timer" just after one has ended stops nothing | For 30 seconds it is taken to mean the one that has ended, unless you have started another since. To stop one that still runs, name its step |
| Timers last as long as the session | Pressing **Stop**, closing or reloading the page, or losing the connection ends them all, and the recipe starts again at step 1 |

## By voice

`./cook` starts a voice agent with the built-in recipe, and `./cook "<link>"` with a [recipe from Mealie](mealie.md). It
reads the recipe once, before the session. The agent runs in the background and serves a page to the browser on the same
machine. The first connection loads the speech models, a few seconds; then the recipe's start is spoken. The page shows
the recipe's name, the current step, the ingredients, and each running timer with its time left and the recipe's sentence that it
came from. A timer that has ended says "done" until its step's timer is started again; one that you stop disappears. Below, the page lists what was heard
and the replies.

| Behaviour | Detail |
|---|---|
| Commands and questions get a reply | Other speech in the room is ignored, and logged as `unknown`; a command within it is still answered. A few background questions, such as "How do I look?", get a short reply by mistake |
| A command wins over a question | "Next. How much flour?" moves to the next step, and the question goes unanswered |
| A command said over a reply stops it | Other speech doesn't. The reply stops [about 1.2 seconds](results.md#commands-over-a-reply) after you finish speaking. A word can still be lost or misheard, most often through speakers with a television on: say it again |
| A question said over a reply waits | It is answered when that reply ends. Only the newest question waits, and a command or a timer's end drops it |
| A timer's end is spoken when it comes | Even over a reply, which stops. While you are speaking it waits until you finish, for 5 seconds at most |
| Timers that end together are told one after the other | Only a command cuts an announcement short. Any end still waiting is then told before the command's reply |
| Your voice stays on the machine | Whisper and Piper run on the CPU in the agent's process; it listens on the [loopback address](glossary.md#loopback-address) only and accepts only its own page. No outside connection was seen during a session. One library would send usage data to its maker, so the agent turns that off ([decision 021](decisions/021-onnxruntime-telemetry-off.md)) |
| A reply starts about 2 s after the cook stops | [Median 2.01 s, 95th percentile 2.45 s](glossary.md#median-and-95th-percentile), over 23 spoken commands on Ubuntu 26.04, x86-64, 8 cores. 0.8 s of it is the silence that shows the cook has finished |

Its replies keep to these rules:

| Rule | Example |
|---|---|
| Answers come only from the recipe, quoting the line used | "How much butter?" gets "The ingredient list says: 2 tablespoons butter." |
| It says only what it knows, and doesn't guess | "How much butter goes in?" gets "I didn't understand that question.", since butter is in the recipe |
| Amounts are spoken as a person says them, and never rounded | "1/2 tsp" is "half a teaspoon", while the page shows the recipe's own text ([every kind](spoken-amounts.md)) |
| Code changes the session, never a model | One "next" moves exactly one step |

## With earphones

Tick **I'm using earphones** on the page before you press **Start**. The browser remembers it for next time, and it can't be
changed during a session.

| You use | The box | With the wrong choice |
|---|---|---|
| Earphones | Ticked | The first words you say in a session can be lost, and the page shows nothing new. Say them again, or press **Stop** and tick the box |
| Speakers | Unticked | The assistant hears itself, and doesn't understand a command said over a reply. The page says "I can hear myself…" |

The box turns off the browser's [echo cancellation](glossary.md#echo-cancellation), which only speakers need
([decision 048](decisions/048-a-choice-for-earphones.md)).

## If you aren't heard

Every problem with the microphone is shown in an amber box, as in this picture:

<img src="images/microphone-not-heard.png" width="640" alt="The page saying that it can't hear anything from the microphone, with an empty level bar">

The page names the microphone in use and shows its level as a bar. Your voice must stay past the mark for a
moment to be heard.

| What the page shows | What to do |
|---|---|
| Another microphone is named | Choose the right one in the browser's microphone settings, then reload the page. Plugging in earphones doesn't always switch to them |
| "I can't hear anything from the microphone…" | Check that the microphone named on the page isn't muted |
| "I can hear speech, but it's too quiet for me…", or the bar stops short of the mark | Move closer, or turn up that microphone's input volume |
| "I can hear myself…" | Press **Stop**, untick **I'm using earphones**, then press **Start**. If you do wear earphones, you or someone nearby spoke as the first reply began, and the assistant took that for its own voice: leave the box ticked |
| Nothing, when you speak over a reply with earphones | Check that **I'm using earphones** is ticked: see [With earphones](#with-earphones) |
| "Couldn't start: …" | Allow the microphone in the browser's settings for the page, or connect one, then press **Start** |
| "The microphone was disconnected." | Plug it back in, or choose another, and press **Start**. The recipe starts again at step 1 |

The browser may change the system's input volume during a session, and it can stay changed after **Stop**.

## By typing

Text mode needs only Python 3.14. If you have it, `python3 -B -m cooking` works with nothing installed. After `./cook`:

```sh
.venv/bin/python -B -m cooking
```

Type one command on each line; Ctrl-D ends the session. It can also read the commands from a file, and `--log` says
where the turn log goes:

```sh
.venv/bin/python -B -m cooking --log /tmp/t.jsonl < script.txt
```

`--recipe` takes a link to a [recipe from Mealie](mealie.md):

```sh
.venv/bin/python -B -m cooking --recipe "<link>"
```

`-B` keeps Python from writing compiled files into the source folders. Text mode waits for you to type, so any timer
that has ended is told before the reply to the next line typed.

## Settings and the agent's own commands

| Setting | Default | What it sets |
|---|---|---|
| `VOICE_PORT` | 7890 | The port of the page: `VOICE_PORT=7900 ./cook` |
| `VOICE_STATE_DIR` | `.voice/` | The folder for the agent's process ID and its log, `agent.log`. The log says for each session whether echo cancellation is on |
| `TURN_LOG` | `./turns.jsonl` | The [turn log](turn-log.md) |

`./cook` runs the agent's own commands:

| Command | Prints |
|---|---|
| `.venv/bin/python -B -m voice start`, or with `"<link>"` after it | `voice: serving http://localhost:7890 (pid N), with the recipe "…"`. It needs mise on the `PATH`, as after `make setup`, and refuses, naming what's missing, until the speech models are installed |
| `.venv/bin/python -B -m voice status` | `voice: running at http://localhost:7890 (pid N), with the recipe "…"`, or `voice: not running` |
| `.venv/bin/python -B -m voice stop` | `voice: stopped (pid N)`, or `voice: not running` |

## Changing a speech model

Each speech library is behind a small interface, so a change stays in a few places
([decision 017](decisions/017-voice-parts-behind-own-interfaces.md)):

| Change | What it takes |
|---|---|
| Another size of Whisper, in the same format | The addresses in `mise.toml`, the lock file, and the names and sizes in `voice/models.py` and `cook` |
| Another speech engine | The same, and a new module like `voice/stt_whisper.py` or `voice/tts_piper.py`, with its package in `pyproject.toml` |

Then `make verify` runs the speech tests on it. A larger model may hear more and reply later: Whisper `small.en` is
486 MB, where the `base.en` in use is 148 MB ([decision 010](decisions/010-local-speech-in-process.md)). The
two were compared on the same 20 questions: `small.en` heard a few more in loud noise, and took three times as long
([decision 039](decisions/039-ingredient-names-as-speech-hint.md)).
