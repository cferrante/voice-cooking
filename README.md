# voice-cooking

A hands-free voice cooking assistant that guides a cook through a recipe, answering only from the recipe.

It is for a home cook whose hands are busy. It reads a recipe one step at a time, takes short spoken commands,
and runs several timers. Everything runs on your own computer: no account, no cost, and your voice stays there. It has
one recipe built in, and can take any other from [Mealie](https://mealie.io), a recipe manager you run yourself.

<img src="docs/images/step-and-timer.png" width="640" alt="The page during a session: the recipe's name, step 5 of 6 in large type, two timers counting down, each with the recipe's sentence that it came from, and the ingredients beside them">

## Run it

On a Mac with an Apple chip, or Linux on a 64-bit Intel or AMD processor, with Chrome or Edge.
Open a terminal, copy these commands, paste them in and press Enter:

```sh
git clone https://github.com/cferrante/voice-cooking.git
cd voice-cooking
./cook
```

1. `./cook` installs everything else it needs. First it lists what it will download and asks: about 435 MB on a Mac, or 500 MB on Linux.
2. Open the address it prints in Chrome or Edge. With earphones, tick **I'm using earphones**. Press **Start** and allow the microphone.
   The assistant speaks first: it reads you step 1.
3. When you have finished, press **Stop**, then run `./cook stop`: the assistant runs in the background until then.

No git? This replaces the first line:
`mkdir voice-cooking && curl -fsSL https://github.com/cferrante/voice-cooking/archive/main.tar.gz | tar xz -C voice-cooking --strip-components 1`

`./cook` is safe to run again: it installs only what is missing or has changed, and leaves a running assistant as it is.
For a recipe of your own, follow [Cook a recipe from Mealie](docs/mealie.md), with or without Mealie installed.

## What to say

| Say | You get |
|---|---|
| "Next", "back" or "repeat" | That step, read aloud |
| "How much milk?" | The recipe's own line: "The ingredient list says: 3 tablespoons whole milk." |
| "Start the timer" | A timer for the step you are on, if the recipe gives that step a time. Several steps can have one running at once |
| "How long is left?" or "stop the step 3 timer" | About how long every timer has left, or that timer stopped |

[Using the assistant](docs/using.md) has every form it accepts, how it behaves,
[what to do if you aren't heard](docs/using.md#if-you-arent-heard), and a mode for typing instead of speaking.
The text of what it hears is saved only on your computer, in `turns.jsonl` in this folder, which Git ignores.
[The turn log](docs/turn-log.md) says what it holds and what it is for.

## What it can't do

- It follows one recipe at a time, and in a step with [several times](docs/mealie.md#a-step-with-several-times) it times only the first.
- [Some parts of a website's recipe](docs/mealie.md#what-to-expect-from-a-websites-recipe) don't work yet, such as prices.
- In a noisy kitchen it can still mishear you, most often over a reply through speakers. Say it again, or [use earphones](docs/using.md#with-earphones).
- Substitutions, scaling servings, [languages other than English](docs/decisions/046-english-only.md), accounts, mobile apps and changes to Mealie itself aren't planned.

## Status

| Part | State |
|---|---|
| One recipe by voice in the browser, or by typing, with a timer for each step | Built |
| Honest replies when it doesn't know, and help when the microphone isn't heard | Built |
| Running on a Mac or Linux with one command | Built, and checked on both at every code change. On Linux, [one person new to terminals](docs/roadmap.md#m2-recipes-from-mealie) was cooking after 3 minutes. Nobody has used this version by voice on a Mac yet |
| Recipes from Mealie, through a shared link | Built, and [checked on 23 recipes](docs/results.md#recipes-checked) from 18 websites; one person followed one by voice to its last step. Nobody new has followed the Mealie guide yet |
| A command said over a long reply is heard the first time | Built, and [checked by one person](docs/results.md#commands-over-a-reply) on one computer: 20 of 20 commands, with earphones and through speakers. With a television on and speakers, it can take more than one try |
| A recipe opened from Mealie with one press, and a page to read from across a kitchen | Planned |

The [roadmap](docs/roadmap.md) has every step, the [results](docs/results.md) how well it does against its targets, and
the [changelog](CHANGELOG.md) what changed in each version.

## Remove it

Most of the downloads are in the shared folders of mise and uv, the two tools that `./cook` installs with. These steps
delete this folder with its turn log, every tool that mise installed and no project uses now, and uv's cache. The tools
your other projects use stay, unless mise can't read a project's settings file; `mise install` in that project brings
them back. uv downloads again what they need from its cache. From inside the folder, run:

```sh
./cook stop
cd .. && rm -rf voice-cooking
mise=$(ls -t ~/.local/share/mise/bootstrap/mise-* | head -1)
"$mise" prune --yes
"$mise" cache clear
rm -rf ~/.local/share/mise/bootstrap ~/.cache/uv
```

## Change it

| To | Read |
|---|---|
| Set up the code, run the checks and send a change | [CONTRIBUTING.md](CONTRIBUTING.md) |
| See how it is built, and why | [Decisions](docs/decisions.md), with a diagram |
| Try another speech model | [Changing a speech model](docs/using.md#changing-a-speech-model) |
