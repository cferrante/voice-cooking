# Step 007: running on a Mac

## Status

Approved

Amended 2026-12-27: `./cook` is stated to be safe to run again (scope), and criterion 22 covers a run after the
repo is updated. Criteria 5, 6 and 11 already covered the other cases, but nothing said so in one place.

Amended 2026-12-27: the download sizes, since the repo fixes mise 2026.12.17, and the newest version was measured first.

## Outcome

A person with an Apple-chip Mac, or Linux, downloads the repo and runs one command. It says how much it
will download, installs what a session needs, and starts the assistant. Nothing has to be installed first,
apart from a browser.

## Scope

| Part | What it does |
|---|---|
| `./cook` | The first time, lists what it will download and the size of each part, asks, installs what a session needs and nothing else, starts the assistant and prints its address. After that, it only starts it |
| Safe to run again | `./cook` is idempotent: running it twice leaves the same result as running it once, with everything installed and one assistant running. Each run installs only what is missing or has changed ([decision 032](../../decisions/032-one-command-to-install-and-start.md); criteria 5, 6, 11 and 22) |
| `./cook stop` | Stops the assistant. Run again, it says "not running" and changes nothing |
| No tool to install first | The repo holds a script, written by mise, that downloads mise at a fixed version and checks it against a checksum. `./cook` always uses that version, even where another is installed |
| Start, stop and status on a Mac | They find the agent's process in a way both systems have. Today they read `/proc`, which a Mac lacks, so `stop` says "not running" and leaves the agent running |
| `make setup` on a Mac | Works for people who change the code, once a newer `make` and `bash` are installed with Homebrew: `mise.lock` gains an Apple-chip entry for every tool, and `CONTRIBUTING.md` gives the commands |
| A Mac check | On a pull request, a Mac installs with `./cook`, starts, reports and stops the assistant, then runs `make setup` and `make verify` |
| A trial of the developer checks | On a branch that isn't merged, the same checks run on a Mac with only the `bash` that macOS has, and no `make`. The result is recorded; the build doesn't change |
| README | Reorganised for someone seeing the repo for the first time: what it is, a screenshot, how to run it, what to say, and how to change it, in that order. It says how to remove what `./cook` installed, what it takes to replace a speech model ([decision 017](../../decisions/017-voice-parts-behind-own-interfaces.md)), and which faults are known |
| Details in their own pages | The full command forms, how voice behaves, what to do when the microphone isn't heard, and the turn log's fields move to pages in `docs/`, linked from the README |

## Out of scope

| Left out | Taken up in |
|---|---|
| One setup command for a person who changes the code, without `make` | After this step, if the trial shows that it works |
| "How much butter?" heard as "how much better?" | M2: a later step |
| A recorded session on video | Before the repo is public |
| Macs with an Intel chip, Linux on ARM, and Windows without a Linux system | Not planned |
| Another speech model, or a setting to choose one | Not planned here: the README says only what a change takes |
| Opening the browser from `./cook` | Not planned here: it prints the address |
| Starting the assistant when the computer starts | Not planned |

## Acceptance criteria

"Both systems" means Ubuntu on x86-64, and macOS 26 on an Apple chip.

| # | Given | When | Then |
|---|---|---|---|
| 1 | A fresh copy of the repo, with no mise, Python or uv installed, on both systems | `./cook` is run and its question answered yes | It installs, starts the assistant, prints the address and how to stop it, and exits with 0. The address answers |
| 2 | The same copy | `./cook` is run | Before any download, it lists each part with its size, largest first, then the total, why the speech models are local, and where the files go, and asks ([what it shows](#what-cook-shows-before-it-downloads)). Each size is within 10% of the one measured for that system |
| 3 | The question is showing | It is answered no, or with Enter alone | Nothing is downloaded, and it says so |
| 4 | No terminal to ask in | `./cook` is run | It downloads nothing and names the option that answers yes, `--yes`. With that option, it goes on without asking |
| 5 | Everything is installed, by `./cook` or by `make setup` | `./cook` is run with no network | It asks nothing, downloads nothing and starts the assistant |
| 6 | The assistant is running | `./cook` is run | It gives the address, starts no second agent and exits with 0 |
| 7 | An install by `./cook` | The installed tools and packages are listed | The linters, test tools and security scanners aren't among them |
| 8 | The assistant is running, on both systems | `./cook stop`, or `python -m voice stop`, is run | The process ends, the port is free, and the message says that it stopped |
| 9 | The assistant is running, then stopped, on both systems | `python -m voice status` is run each time | It says "running" with the address, then "not running" |
| 10 | The recorded process ID now belongs to another program, on both systems | `./cook stop` is run | That program is left alone, and the message says "not running" |
| 11 | A download that fails, or whose checksum doesn't match | `./cook` is run | It stops, exits with an error, says what failed, and starts nothing. Run again, it completes |
| 12 | A computer that is neither of the two systems | `./cook` is run | It downloads nothing and names the systems it supports |
| 13 | A pull request | It is opened or updated | The Mac check runs criteria 1, 6, 8 and 9, then `make setup` and `make verify`, which includes the tests that load the speech models |
| 14 | A trial branch, on a Mac with the `bash` that macOS has, and no `make` | Every check in `make verify` is run without `make` | The plan records which checks pass and which need something newer. Either result closes the criterion |
| 15 | A person who hasn't set the assistant up before, with only the README | They run it | Manual check.<br/><br/>Pass: they reach the first spoken step within 15 minutes, download time included |
| 16 | A person with a Mac, if one is available before the merge | They run `./cook`, say five commands, then run `./cook stop` | Manual check.<br/><br/>Pass: the replies are right, and the microphone's level for each command is recorded in the plan. If nobody is available, the README says that this version hasn't been used by voice on a Mac |
| 17 | Another version of mise already installed, with tools of its own | `./cook` is run | It uses the repo's version. The installed mise and its tools are unchanged |
| 18 | An install by `./cook` | The README's steps to remove it are followed | The files that `./cook` downloaded are gone, and tools installed for other projects are still there |
| 19 | The README | It is opened | What the assistant is, a screenshot, and `./cook` all come within its first 40 lines, and the whole is at most 90 lines, from 162 |
| 20 | Everything the README said before this step that is still true | The README and the pages it links are read | It is still there, in one place only |
| 21 | A reader who has seen only the README | They are asked how to run it, stop it, remove it, see what it can't do, and start changing the code | They find each answer in the README or one link away |
| 22 | Everything is installed, then the repo is updated and a pinned version has changed | `./cook` is run | It lists only the parts that changed, with their sizes, and asks. After a yes, the new version is used |

### What ./cook shows before it downloads

On a Mac; the sizes on Linux differ.

```text
To run the assistant, this computer needs:

  Speech models           211 MB   hear you (Whisper) and speak (Piper)
  Python packages         122 MB   run the speech models and the page
  mise                     60 MB   installs the other parts
  Python and uv            42 MB   run the assistant

  Total, about            435 MB   less if some of it is already installed

The speech models run on this computer: no account, no cost, and your voice stays here.
This repo is only about 1 MB.
The files go in the shared folders of mise and uv in your home folder, and in .venv here.
The README says how to remove them.

Download and install? [y/N]
```

## When it goes wrong

| Case | What the person sees | Criterion |
|---|---|---|
| The download is larger than they want | The size of each part, before anything is downloaded, and a question that Enter answers no | 2, 3 |
| The network drops partway | What failed, and that running `./cook` again goes on | 11 |
| A downloaded file isn't the expected one | That its checksum doesn't match. It isn't used | 11 |
| The disk is full | What failed. Nothing is started | 11 |
| An Intel Mac, or another system | The systems it supports | 12 |
| Port 7890 is in use by another program | "port 7890 is in use; set VOICE_PORT to a free port", as today | None: unchanged |
| An older mise is already installed | Nothing: `./cook` uses its own version | 17 |
| They want it gone after trying it | The README's steps to remove it, since deleting the folder isn't enough | 18 |
| The assistant was started and forgotten | `./cook` gives its address; `./cook stop` stops it | 6, 8 |
| The computer restarted, and another program has the old process ID | "not running". That program isn't stopped | 10 |
| The page opens in Safari | The README and `./cook` both name Chrome or Edge. Safari isn't tried | None: a known limit |
| macOS asks whether the browser may use the microphone, and the answer is no | The page's message that it couldn't start, with the browser's reason, as today | None: unchanged |

## Constraints

| Constraint | Limit |
|---|---|
| Before `./cook` | Only what each system has: on a Mac, its own `bash` 3.2 and `curl`; on Ubuntu, `bash` and either `curl` or `wget`. No Homebrew, and no `make` |
| Where files go | mise's and uv's normal folders in the home folder, which `make setup` uses too, so nothing already there is downloaded twice. The Python packages go in the repo's `.venv`. Deleting the repo therefore leaves the shared files |
| Version of mise | Fixed by the repo. An older mise may not read a lock file that a newer one wrote |
| Download on a Mac | About 435 MB: speech models 211, Python packages 122, mise 60 to 65, Python 27, uv 15 (sizes from `uv.lock`, GitHub releases and [decision 013](../../decisions/013-models-pinned-as-mise-tools.md), read 2026-12-27) |
| Download on Linux | About 500 to 520 MB: speech models 211, Python packages 178, mise 57 to 79, Python 37, uv 17 (same sources and date) |
| Python packages | Each of the 68 a session needs has an Apple-chip build or runs on any system, except `docopt`, which is built from source on both systems (`uv.lock`, read 2026-12-27) |
| Versions | `./cook` and `make setup` install from the same `mise.lock` and `uv.lock`, so the two can't differ |
| Setup rule | `AGENTS.md` says that no step adds a separate setup command. The rule changes to: `./cook` installs only a part of what `make setup` installs, from the same lock files |
| Cost of the Mac check | None for a public repository (GitHub's billing page, read 2026-12-27). A run stops after 15 minutes |
| When the Mac check runs | On every pull request |
| What the Mac check can't show | It has no person and no real microphone. Criterion 16 covers that, if a person is available |
| Effort | If the Mac check isn't green after about an hour's work on it, the step stops for a new decision |

## Decisions

| Decision | Record |
|---|---|
| One command, `./cook`, installs and starts the assistant, beside `make setup` | [032](../../decisions/032-one-command-to-install-and-start.md) |
| The repo holds mise's own install script, so nothing has to be installed first | [033](../../decisions/033-mise-installed-by-its-own-script.md) |
| A Mac check runs beside the Linux one | [034](../../decisions/034-mac-check-beside-linux.md) |
