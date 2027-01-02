# Step 007: running on a Mac, plan

Milestone: M2 · Step: 007 · Status: Done

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

How the step is built, part by part, before any row.

| Part | How |
|---|---|
| Finding the agent | `voice/control.py` asks `ps` for the command line of the recorded process ID, in place of reading `/proc`. Both systems have `ps`, so there is one way to do it and no new package |
| `bin/mise` | Written by `mise generate install-script` at a fixed version, committed as it is ([decision 033](../../decisions/033-mise-installed-by-its-own-script.md)) |
| `./cook` | A `bash` script at the top of the repo, using only what the `bash` 3.2 of macOS understands. In order: check the system, see what is missing, list and ask, install, start. When nothing is missing it goes straight to the start |
| Installing | mise installs Python, uv and the six speech model files, by name, from `mise.lock`. uv then installs the packages from `uv.lock` into `.venv`, without the developers' group |
| Starting and stopping | `./cook` and `./cook stop` run `python -m voice start` and `stop` with the Python in `.venv` ([decision 014](../../decisions/014-voice-control-in-python.md)) |
| Sizes in the list | Written in `./cook`, one set for each system. A test compares the Python packages with the sizes in `uv.lock`; the rest are measured from a fresh install |
| Tests of `./cook` | `scripts/cook_test.sh` runs it in a copy of the repo with an empty home folder. Stand-ins for mise and uv record what they are asked to do, so the quick tests download nothing. One full install runs in `make verify` |
| The Mac | The work is done on Linux. The Mac check shows the rest, so it comes after the review, when the code has settled |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| By default, mise installs every pinned tool before it runs a task | 007.5: `./cook` runs no mise task, and names each tool it installs |
| `uv sync` without the developers' group removes those packages from a `.venv` that `make setup` made | 007.5: nothing is installed when nothing is missing, and packages already there are kept |
| The agent finds its models by running the `mise` on the `PATH`, which may be missing, or an older version | 007.5: `./cook` gives the agent the version it uses itself |
| `MISE_VERSION` or `MISE_INSTALL_PATH` in a person's environment makes `bin/mise` use another version | 007.5: `./cook` clears both for the commands it runs |
| mise asks whether to trust a config file it hasn't seen | 007.5: this repo's file is trusted for that run only, and no setting is saved |
| A process that has ended but wasn't collected still shows in `ps` | 007.1: a process in that state counts as stopped |
| Three test scripts use options that only Linux tools have, such as `cp --parents` and `sha256sum` | 007.2: options that both systems have |
| Two test helpers read `/proc` to list network connections | 007.2: `lsof` on a Mac. A helper that can't look fails, so it never counts as "no connection" |
| A test on Linux can't show that something works on a Mac | 007.10: the row isn't done until the Mac check passes |
| Moving README text can lose some of it | 007.7: each part of the old README is ticked off against its new place |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 007.1 | Start, stop and status find the agent through `ps` | `tests/test_voice_control.py`, with `/proc` hidden: `status` says "running", `stop` ends the process and frees the port, and a recorded ID that now belongs to another program is left alone (AC 8, 9, 10) | Tests pass with and without `/proc`; breaks caught: the check that the process is the agent, and the wait for its end | ✅ |
| 007.2 | The repo's own tests can run on a Mac | `scripts/voice-tools_test.sh` checks the lock entry of the system it runs on, and that every tool has one for both systems: fails today, with no Mac entries. The connection helpers' reading of `lsof` output, from a sample | `mise.lock` has both entries for each tool, with the Linux ones unchanged; `make verify` passes on Linux; one break caught for each | ✅ |
| 007.3 | `bin/mise` | `scripts/cook_test.sh`: the script is there, can be run, fixes one version, and holds a checksum for each of the two systems | Tests pass; with a checksum changed in a copy, it refuses the download; run for real in an empty home folder on Linux | ✅ |
| 007.4 | `./cook` checks the system, lists the sizes and asks | `scripts/cook_test.sh`: the list matches the spec's, with parts that add up to the total; no, or Enter alone, asks for nothing to be downloaded; with no terminal it names `--yes`; another system is refused; the sizes of the Python packages match `uv.lock` (AC 2, 3, 4, 12) | Tests pass; one break caught for each | ✅ |
| 007.5 | `./cook` installs and starts; `./cook stop` stops | `scripts/cook_test.sh`: only what a session needs is installed; a second run installs nothing and needs no network, after `./cook` and after `make setup`; a running assistant is left as it is; a failed download starts nothing, and the next run completes; after a changed pin, only that part is listed and installed; `./cook stop` twice changes nothing the second time; another mise, and its tools, are untouched; `wget` is enough without `curl` (AC 1, 5, 6, 7, 11, 17, 22) | Tests pass; one break caught for each; in `make verify`, one full install in an empty home folder starts the assistant, and its sizes are within 10% of the list | ✅ |
| 007.6 | The rule in `AGENTS.md`, and the setup steps in `CONTRIBUTING.md`, for both systems; the lock command names both; the changelog | None: text only | The link and wording checks pass; each command was run as written on Linux | ✅ |
| 007.7 | The README reorganised, saying that `./cook` is safe to run again, with its details moved to `docs/using.md` and `docs/turn-log.md`, and two or three screenshots | None for the text. A check that the README has at most 90 lines, with `./cook` and a screenshot in the first 40 (AC 19) | The check passes; every part of the old README has one new place, or a reason why it is gone (AC 20); the steps to remove the install were followed, with another project's tools still there after (AC 18); nothing private shows in a screenshot | ✅ |
| 007.8 | The Mac check, `.github/workflows/mac.yml` ([decision 034](../../decisions/034-mac-check-beside-linux.md)) | A test of the workflow file: it runs on every pull request and on nothing else, skips no path, has a time limit, and runs `./cook`, `status`, `./cook stop`, `make setup` and `make verify` (AC 13) | The test passes; breaks caught; the workflow lint and audit pass | ✅ |
| 007.9 | A review of the branch by a reader who didn't write it, given this step's spec and plan and the repository guide's invariants. A second reader, given only the README, answers the questions of criterion 21 | None: a review. A fix for a finding starts with a test that fails | Every finding under Review findings with its outcome; every question answered from the README or one link away | ✅ |
| 007.10 | The pull request opened, and both checks passing | The Mac check itself: its first run is expected to find faults that Linux can't show | Both checks pass on the same commit; the Mac's sizes are within 10% of the list (AC 1, 2, 8, 9, 13) | ✅ |
| 007.11 | The developers' checks tried on a Mac without `make` or a newer `bash`, in a pull request that is closed without merging | None: a trial (AC 14) | Evidence lists each check as passing, or with what it needs | ✅ |
| 007.12 | A person new to the assistant sets it up from the README. If one is available, a person with a Mac uses it by voice | None: manual checks (AC 15, 16) | The time to the first spoken step in Evidence; the voice check's results, or the README says that this version hasn't been used by voice on a Mac | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| Before the plan | Measured: Apple-chip entries | `mise lock` with both systems found one for each of the 7 tools that differ by system, and left the Linux entries unchanged (2026-12-27, in a copy) |
| Before the plan | Measured: `ps` | On Linux it gives the command line of a running process, and fails for one that has ended |
| 007.1 | Failed first | With `/proc` hidden, `status` didn't find the running agent. With it there, `stop` ended another program whose command line held the words "voice" and "serve": a fault on Linux too |
| 007.1 | Passed first time | A process that ended but wasn't collected reads as "not running", as it did before |
| 007.1 | Break: *any command line holding both words counts as the agent* | Caught: the other program was ended |
| 007.1 | Break: *`stop` doesn't wait for the end* | Caught: the port was still in use |
| 007.2 | Failed first | `scripts/voice-tools_test.sh`: all 13 tools and models lacked an Apple-chip entry. With a stand-in `lsof` reader that finds nothing, 4 cases in `tests/test_voice_connections.py` |
| 007.2 | Measured: the lock file | 65 lines added and none removed. Each speech model file has one checksum for both systems |
| 007.2 | Break: *a Mac entry removed from the lock* | Caught, naming the tool |
| 007.2 | Break: *`lsof` that lists nothing read as "no connection"; "any address" read as loopback; the near end read in place of the far one* | Each caught |
| 007.3 | Failed first | All 7 cases in `scripts/cook_test.sh`: there was no `bin/mise` |
| 007.3 | Break: *the checksum isn't compared; another version than CI's* | Each caught |
| 007.3 | Measured: a real run on Linux in an empty home folder | 2.4 s with `curl` and 1.9 s with only `wget`, then 0.01 s. It wrote only in mise's own folders. This version reads the repo's lock file, which an earlier one wrote |
| 007.4 | Failed first | The first 19 cases in `tests/test_cook.py`, each on its own check, against an empty `./cook` |
| 007.4 | Break: *Enter alone means yes; no terminal goes on; an Intel Mac accepted; a wrong size; a total that leaves a part out; `zstd` ignored; `--yes` ignored* | Each caught. The second wasn't at first: the test now also checks that nothing follows the message |
| 007.4 | Measured: the Python packages, from `uv.lock` | 124 MB on a Mac and 182 MB on Linux, within 2% of the list's 122 and 178 |
| 007.4 | Not tested | On a Mac, or with bash 3.2: 007.10 |
| 007.5 | Failed first | Every new case in `tests/test_cook.py`: `./cook` couldn't install, start or stop |
| 007.5 | Found by the first real install | With a web proxy set, `start` said that the agent didn't start, and `status` that it wasn't running: they asked for 127.0.0.1 through the proxy. Now they never use one. The test fails without the fix |
| 007.5 | Break: *every tool installed again; developers' packages included; mise downloaded after `make setup`; a failed mise, tool or package install that goes on; the person's `MISE_VERSION` kept; their own mise installs; the old version keeps running; a running assistant is an error; stop does nothing* | Each caught. Two weren't at first: the test now also checks which step is named |
| 007.5 | Measured: a full install on Linux in an empty home folder | `scripts/cook-install-check` passes its 12 checks, in 21 to 53 s with the download. Listed and real sizes: models 211 and 211.0 MB, Python and uv 54 and 54.2, mise 57 and 56.7 |
| 007.5 | Tested with stand-ins only | A changed pin (AC 22), and another version of mise already installed (AC 17) |
| 007.6 | Passes: each new command, as written on Linux | `make setup` in a fresh copy, and `make verify` in 137 s. The two lock commands leave both lock files as they are, and the mise command gives the script in `bin/mise` again. The Homebrew line isn't tested: 007.10 |
| 007.6 | To check in 007.10 | The changelog links pull request 11, the next number: it isn't open yet |
| 007.7 | Failed first | `scripts/readme_test.sh` on the old README: 162 lines, and neither `./cook` nor a picture in the first 40 |
| 007.7 | Break: *91 lines; `./cook` moved down; a picture that doesn't exist* | Each caught |
| 007.7 | Passes: the README's steps to remove the install, run as printed beside another project that also uses uv | The folder, mise, Python and the models are gone; the other project's tools, uv included, still run |
| 007.7 | Measured: the pictures | Taken from the real page in Chrome, with recorded speech in place of a microphone and a made-up microphone name. Nothing private shows |
| 007.7 | To check in 007.10 | The README says "not tried on a Mac yet" |
| 007.8 | Failed first | All 8 cases in `scripts/mac-check_test.sh`: there was no Mac check |
| 007.8 | Break: *it runs on `main` too; a path skipped; a step that may fail; a job that can be skipped; no time limit; `make verify` left out; `./cook stop` left out; `./cook` with more than macOS has; another mise; write access* | Each caught |
| 007.8 | Passes: the check's three `./cook` steps, run on Linux in an empty home folder | They install, start, find, stop and no longer find the assistant. The check itself hasn't run: 007.10 |
| 007.9 | Passes: a reader with only the README | All five questions of AC 21 answered: four in the README, the fifth one link away. What was unclear is in findings 11 to 16 |
| 007.9 | Passes: run for real after the fixes, on Linux | After an update of mise, `./cook` lists only mise, 57 MB. `./cook stop` works with `.venv` moved away. The removal steps leave no mise, with two versions there |
| 007.9 | Not tested | The README's download without git: the address answers only once the repository is public |
| 007.10 | Passed first time: the Mac check, macOS 26 on an Apple chip, and the Linux one, both on `c5b1516` | Its log shows that the work was done: `./cook` installs and starts with macOS's own `bash`, a second run leaves the same process, `status` finds it, `stop` ends it. Then 486 quick tests, 42 with a speech model, and the full install |
| 007.10 | Measured: sizes on the Mac, listed and real | Speech models 211 and 211.0 MB, mise 60 and 64.7, Python and uv 42 and 41.7. All within 10% |
| 007.10 | Measured: time | 188 s on the Mac, of its 15 minutes, and 178 s on Linux. The first `./cook` took 11 s, on GitHub's network |
| 007.10 | 5 fewer quick tests on the Mac than on Linux | Those that read `/proc`, which macOS lacks. The same checks run there through `lsof` |
| 007.11 | Measured: each check of `make verify` by itself, on macOS 26 with its own `bash` 3.2.57, and a stand-in for `make` that always fails | 12 of 17 pass and 5 fail, as listed below. No failure comes from the older `bash`. What those 5 tests do after their call to `make` wasn't reached |
| 007.12 | Passes, with an LLM agent in place of a new person (AC 15): from opening the README to step 1 on the page | 58 s on Linux, in an empty home folder, of which 30 s was the download and install at about 15 MB/s. The project was already downloaded, and the agent used `./cook --yes`, since it had no terminal to answer in |
| 007.12 | Its points about the README | Fixed: it didn't say that the assistant speaks first, or that a step with no time gives no timer. No change needed: `./cook` itself names `--yes`; by voice, `turns.jsonl` starts at the first turn; the space on disk isn't what a person decides on |
| 007.12 | Not tested | A new person; speech heard or spoken in this run; the assistant used by voice on a Mac (AC 16): nobody was available, and the README says so |
| 007.12 | Done later, on 2027-01-02: a new person (AC 15) | 3 minutes on Linux, downloads included, to the first spoken step. They had never used a terminal, and were told to copy the README's commands and paste them in, so not with the README alone. It now says so |

What the developers' checks need on a Mac (AC 14):

| Check | Without `make` or a newer `bash` |
|---|---|
| Setup: the tools and models through mise, the Python packages through uv | Passes |
| Shell lint, secret scan, workflow lint, workflow audit | Pass |
| Python: format, lint, types and both groups of tests | Pass |
| The full `./cook` install | Passes |
| `cook_test.sh`, `mac-check_test.sh`, `readme_test.sh` | Pass |
| `makefile_test.sh` | Needs `make`: it tests the `Makefile` itself |
| `py-setup_test.sh`, `voice-tools_test.sh` | Need `make`: they run `make setup` |
| `py-check_test.sh`, `workflow-audit_test.sh` | Need `make`: they run the check through its target |

Where each part of the old README went (AC 20):

| Part of the old README | Now in |
|---|---|
| What it is, and for whom | `README.md`, the start |
| Status | `README.md`, by outcome. Which step built what: `docs/roadmap.md` |
| Text mode, and the table of commands | `docs/using.md`, "By typing" and "Commands"; the three most used in `README.md` |
| By voice: starting, behaviour, settings | `docs/using.md`; starting in `README.md`, through `./cook` |
| If you aren't heard | `docs/using.md`, with a picture |
| The turn log | `docs/turn-log.md` |
| How it behaves | `docs/using.md`, "By voice". Two rows are gone, since other lines there say the same: the fixed reply to anything else, and one machine at no cost |
| Not planned | `README.md`, "What it can't do" |
| Getting started | `CONTRIBUTING.md`, "Getting started" |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | 007.2: the `lsof` reader is tested by running `lsof` on Linux, not on a sample of its output | It can run there, so real output is checked and no sample has to be kept up to date |
| 2 | 007.3: a changed download, in place of a changed checksum in the script | It tests the same refusal, with nothing to download and the script left as it is |
| 3 | 007.4: the tests are in `tests/test_cook.py`, not `scripts/cook_test.sh` | They type answers in a terminal and work out sizes from `uv.lock`, which Python does the same way on both systems |
| 4 | 007.4: on Linux the list gives mise as 57 MB with `zstd` installed and 79 MB without | `bin/mise` picks its download that way, and one figure would be more than 10% off for some |
| 5 | 007.5: after `make setup`, `./cook` uses the mise that is already there. It downloads its own only when something has to be installed | Otherwise it would download mise with nothing to install, against AC 5 |
| 6 | 007.5: the full install is `scripts/cook-install-check`, not part of `scripts/cook_test.sh` | `make verify-fast` runs every `*_test.sh`, and this one downloads about 500 MB |
| 7 | 007.5: a fix outside `./cook`, for computers with a web proxy | Without it, `./cook` fails there |
| 8 | 007.6: "How a change is made" in `CONTRIBUTING.md` rewritten too: a short list first, then a heading for each topic. New: a small fix needs no spec or plan | It was hard to read for a new contributor, and asked for a spec and a plan even for a typo |
| 9 | 007.11: the trial ran on a temporary branch, with no pull request | A pull request would also start both normal checks at each push. The results are under Evidence |
| 10 | 007.12: an LLM agent with only the README did the setup, in place of a new person | Nobody was available. The README says that no new person has tried it |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | After an update of mise alone, `./cook` listed nearly everything as missing | Fixed in `9f1208f`: the earlier mise finds what is installed, so only mise is listed |
| 2 | Python packages could be downloaded without being listed, when uv or Python changed too | Fixed in `9f1208f`: `./cook` lists them and asks a second time |
| 3 | With the assistant on another port, `./cook` tried to start a second one and failed | Fixed in `85c77f2`: the port is recorded beside the process ID |
| 4 | The Mac check's test passed with `make verify \|\| true` | Fixed in `1e2dec3`: each command must be a line of its own, with nothing that hides a failure |
| 5 | "Nothing to install first" wasn't true of `git clone` | Fixed in `9d51546`: the README names the browser, and gives a download that needs no git |
| 6 | `./cook stop` said "not running" while the assistant ran, with `.venv` gone | Fixed in `784b737` |
| 7 | The removal steps left earlier versions of mise behind | Fixed in `9d51546`. A folder set with `MISE_DATA_DIR` or `XDG_DATA_HOME` isn't covered: a person who sets one knows where it is |
| 8 | Decision 032 named a test that compares `./cook`'s list with what a session uses, and there was none | Fixed in `9f1208f`: the tests take the list of models from `voice/models.py` |
| 9 | Pages that no longer matched: the diagram's text, and where the Homebrew steps are | Fixed in `9d51546`. The changelog's line on Macs is checked in 007.10 |
| 10 | `MISE_DATA_DIR` starting with "~" made a folder of that name in the repo | Fixed in `9f1208f` |
| 11 | README reader: what the removal steps delete was said only below them, and mise and uv weren't explained | Fixed in `9d51546` |
| 12 | README reader: "On a Mac" with no warning, where Status says that it isn't tried | Fixed in `9d51546`: a link to Status beside it. 007.10 changes both |
| 13 | README reader: Mealie wasn't explained, and the first sentence promised its recipes | Fixed in `9d51546` |
| 14 | README reader: the guide didn't say how to contribute without write access | Fixed in `9d51546`: a fork, and an issue before anything large |
| 15 | README reader: the README didn't say that the text of what is heard is saved | Fixed in `9d51546` |
| 16 | README reader: decision 019 not marked as changed by 028, and "swaps in one file" against "a few places" | Second part fixed in `9d51546`. No change needed for 019: a record changed in part stays accepted, and its dated note names 028 |
| 17 | README reader: terms such as "loopback" and "95th percentile" aren't explained | Skipped here: a later pass over all the documents links such terms to the glossary. Whisper and Piper are explained in `9d51546` |
