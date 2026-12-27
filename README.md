# voice-cooking

A hands-free voice cooking assistant that guides a cook through a Mealie recipe, answering only from the recipe.

It is for a home cook whose hands are busy. It reads a recipe one step at a time, takes short spoken commands,
and runs a timer. Everything runs on your own computer: no account, no cost, and your voice stays there.

<img src="docs/images/step-and-timer.png" width="480" alt="The page during a session: the microphone's level, step 5 of 6 in large type, a timer with two minutes left, and a list of what was said and answered">

## Run it

On a Mac with an Apple chip, or Linux on a 64-bit Intel or AMD processor:

```sh
git clone https://github.com/cferrante/voice-cooking.git
cd voice-cooking
./cook
```

1. There is nothing to install first. `./cook` lists what it will download, about 435 MB on a Mac and 500 MB on
   Linux, and asks before it starts.
2. Open the address it prints in Chrome or Edge, press **Start** and allow the microphone.
3. When you have finished, press **Stop**, then run `./cook stop`.

`./cook` is safe to run again: it installs only what is missing or has changed, and leaves a running assistant as it is.

## What to say

| Say | You get |
|---|---|
| "Next", "back" or "repeat" | That step, read aloud |
| "How much milk?" | The recipe's own line: "3 tablespoons whole milk" |
| "Start the timer" | A timer for the step you are on |

[Using the assistant](docs/using.md) has every form it accepts, how it behaves,
[what to do if you aren't heard](docs/using.md#if-you-arent-heard), and a mode for typing instead of speaking.

## What it can't do

- It knows one recipe, soft scrambled eggs. Recipes from Mealie come later.
- "How much butter?" is often heard as "how much better?", which it doesn't understand. Ask again, or ask about
  another ingredient.
- Substitutions, scaling servings, languages other than English, accounts, mobile apps and changes to Mealie itself
  aren't planned.

## Status

| Part | State |
|---|---|
| One recipe by voice in the browser, or by typing, with one timer | Built |
| Honest replies when it doesn't know, and help when the microphone isn't heard | Built |
| Running on a Mac with one command | In progress: not tried on a Mac yet |
| Recipes from Mealie, and more than one timer | Planned |

The [roadmap](docs/roadmap.md) has every step, and the [changelog](CHANGELOG.md) what changed in each version.

## Remove it

Deleting the folder isn't enough, since most of the downloads are in shared folders. From inside the folder, run:

```sh
./cook stop
cd .. && rm -rf voice-cooking
mise=$(ls -t ~/.local/share/mise/bootstrap/mise-* | head -1)
"$mise" prune --yes
"$mise" cache clear
rm -rf "$mise" ~/.cache/uv
```

`prune` removes every tool that mise installed and no project uses now; the tools of your other projects stay. The last
line empties uv's cache: uv downloads again what another project needs.

## Change it

| To | Read |
|---|---|
| Set up the code, run the checks and send a change | [CONTRIBUTING.md](CONTRIBUTING.md) |
| See how it is built, and why | [Decisions](docs/decisions.md), with a diagram |
| Try another speech model | [Changing a speech model](docs/using.md#changing-a-speech-model) |
| See what was heard and answered | [The turn log](docs/turn-log.md) |
