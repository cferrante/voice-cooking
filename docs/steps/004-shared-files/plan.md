# Step 004: shared build and contribution files, plan

Milestone: M2 · Step: 004 · Status: Done

Outcome: the build stops with a clear message where it used to skip a check and pass, and the
contribution guide, templates and changelog say how work is done now. Nothing changes for the cook.

This step builds nothing for the cook, so it has no spec. The next two steps need it: truthful
replies use the new spec and plan templates and add the first changelog entry, and running on a Mac needs
a build that refuses the old `make` and `bash` a Mac comes with. Each Work row is one logical change,
cited by its ID in commits, deviations and review findings. A status of ✅ counts as Done. Rows run in
the order the work is done; a row added mid-step goes where it is done, and numbers never change.

## Approach

| Part | How |
|---|---|
| Build | The `Makefile` keeps its targets. It refuses a `make` or `bash` too old to stop at a failing command, uses only flags that Linux and Mac tools share, and stops when `lint` or `test-shell` can't read a file or folder. This repo's own checks stay in `repo.mk` |
| Tests | A new `scripts/makefile_test.sh` runs the `Makefile` in a scratch folder, with stand-ins for the old tools; it needs no Mac |
| Documents | One commit per document or template, so each can be read and undone alone |
| Writing style | Commit messages and pull request text that a language model writes follow Mealie's subset of Simplified Technical English, from this step's first commit. It is a subset, checked by reading, so no text claims to meet the full standard |
| Records of finished work | Plans and specs of steps 001 to 003 keep the shape they were written in |

### Left out

| Left out | Why |
|---|---|
| Mac entries in `mise.lock`, a Mac check in CI, the README's Mac setup | They belong to the step that makes setup work on a Mac. Until then the lock command in `CONTRIBUTING.md` names Linux only |
| A GitHub rule that blocks a merge until `verify` and the Mac check pass | It needs a public repository and that check, so it comes with them, with its own record |
| A guide to documenting a data model | There is no database; it comes with the first one |
| The new writing style in existing documents and commits | Rewriting 25 decision records and three finished steps is a large change for little gain |
| A "Context" section in the 25 existing decision records | The template gains it for new records. Writing it for old ones would be hindsight |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| A refusal that also stops a current `make` or `bash` | 004.1: the test runs both ways, old refused and current allowed |
| Renaming one tool in `mise.toml` moves another tool's version or checksum in `mise.lock` | 004.2: the lock's diff may touch only the actionlint entry |
| A guide that links to a file not yet there | 004.4 adds the changelog before 004.5 and 004.8 mention it |
| A rename across 25 records changes a decision's meaning | 004.7: the diff may hold only the table's heading line in each record |
| A version tag that points at later work | 004.4: `v0.1.0` names `98a2982`, the commit that closed the first milestone |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 004.1 | The `Makefile` refuses an old `make` or `bash`, uses flags both systems have, and stops on a file or folder it can't read | `scripts/makefile_test.sh`: an old `make` and an old `bash` are refused with the command that installs a newer one; an unreadable script stops `lint`; an unreadable folder stops `test-shell`; current tools pass | Tests pass; one break caught; `make verify` passes | ✅ |
| 004.2 | actionlint named by its source, `aqua:rhysd/actionlint`, so setup prints no deprecation warning, with [decision 026](../../decisions/026-actionlint-named-by-source.md); the README's note on it goes | `scripts/py-setup_test.sh`: the output of `make setup` holds no "deprecated" | Test passes; the lock's other entries are unchanged; fixes issue 3 | ✅ |
| 004.3 | The CI check is called `verify`, a short name a merge rule can require | `scripts/workflow-audit_test.sh`: the `verify` job sets no other name | Test passes; the pull request lists the check as `verify` | ✅ |
| 004.4 | `CHANGELOG.md`, with the first milestone as version 0.1.0, dated 2026-12-14; the README links it. The tag `v0.1.0` is set on `98a2982` after the merge | None: a document | Each 0.1.0 entry matches its merged pull request; the layout is Keep a Changelog's | ✅ |
| 004.5 | `CONTRIBUTING.md`: a branch that falls behind merges `main` in, so the commit IDs that plans cite stay valid; a writing section for commit messages and pull requests, with Mealie's rules for text a language model writes; what counts as a failing test; when a changelog line is due; a Mac build looked up for each new tool | None: a document | The guide gives one way to update a branch, with its reason; the writing rules follow Mealie's `CONTRIBUTING.md` on the date read, apart from the differences decision 027 names; every link works | ✅ |
| 004.6 | The spec and plan templates: approach, pitfalls, what happens when it goes wrong, one evidence line per check | None: a document | This plan has the new shape | ✅ |
| 004.7 | The decision template gains "Context" and tables; "Force" becomes "Driver" in the 25 records | None: wording only | No "Force" heading is left; each record's diff is its heading line | ✅ |
| 004.8 | A shorter pull request template with the same five sections, asking for the changelog line and each finding's outcome. Decision 002 gains a dated note with two parts: Mealie's subset of Simplified Technical English is adopted now, and why its trigger changed; a pull request to Mealie uses Mealie's own template, title types and scopes | None: a document | The five sections are there in order; the note cites Mealie's files with the date read, and the check on pull request titles keeps its trigger | ✅ |
| 004.9 | Close the step: README status, roadmap, repository guide, and this pull request's number on the changelog's Unreleased entries | None: a document | All three agree; `make verify` passes; every review finding has an outcome | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured.

| ID | Check | Result |
|---|---|---|
| 004.1 | Failed first | 9 of 10 cases in `scripts/makefile_test.sh`: the old `make`, the old `bash`, the script and the folder that can't be read all passed with exit 0; the five cases with a Mac's tools broke or gave Linux advice |
| 004.1 | Passed first time | "a current make and bash are accepted", which guards against refusing too much |
| 004.1 | Passes | All 10 cases; `make verify`, with 261 fast tests and 30 that load a speech model |
| 004.1 | Break: *the `make` refusal removed* | Caught by the old `make` case |
| 004.1 | Break: *the `bash` limit lowered to 2* | Caught by the old `bash` case |
| 004.1 | Break: *`bash` 5 refused too* | Caught by the case for current tools, and seven more |
| 004.1 | Break: *an unreadable script skipped* | Caught by the `lint` case that names it |
| 004.1 | Break: *search errors hidden in `test-shell`* | Caught by the case of a folder it can't search |
| 004.1 | Break: *search errors hidden in `lint`* | Missed by the first 10 cases; caught by an eleventh, added after the review |
| 004.2 | Failed first | `scripts/py-setup_test.sh`: "make setup warns of no deprecated tool" failed on the notice quoted in issue 3 |
| 004.2 | Passes | The setup test; every check `make verify` runs |
| 004.2 | Measured | `mise.lock`: the actionlint entry changes only its name, and the other 12 tools' entries are identical |
| 004.2 | Measured | actionlint still reads the CI workflow without a finding, and fails a flawed one |
| 004.3 | Failed first | `scripts/workflow-audit_test.sh`: "the CI check is called verify" failed while the job was named `make verify` |
| 004.3 | Passes | The workflow test; every check `make verify` runs. Pull request 8 lists the check as `verify` |
| 004.3 | Break: *the job's key renamed to `build`* | Caught by the same case |
| 004.4 | Passes | The six 0.1.0 entries against pull requests 1, 4 and 7; 2, 5 and 6 changed nothing a cook would notice, so they have none |
| 004.5 | Passes | One way to update a branch, with its reason; the writing rules compared with Mealie's guide, read 2026-12-23; the links resolve |
| 004.6 | Passes | This plan's sections are the new template's, in the same order |
| 004.7 | Measured | 25 records differ by one line each, the table's heading; no "Force" heading is left |
| 004.8 | Passes | The template's five sections are in the order Mealie's has them; decisions 002 and 027 cite Mealie's files, read 2026-12-23 |
| 004.9 | Passes | README status, roadmap and repository guide agree; `make verify` in CI on pull request 8 |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | 004.1 sets the oldest `make` and `bash` the build accepts, with no decision record; the step for running on a Mac writes it | The choice is wider than the build: that step lets a person run the assistant with neither, so they are needed only to change the code. Its record covers both |
| 2 | 004.2 gains decision 026 | Issue 3 is done only when the choice is recorded; the plan had missed it |
| 3 | 004.8 writes decision 027 for the writing style, where the plan had a dated note in decision 002 | `CONTRIBUTING.md` (004.5) now asks for a new record when a decision changes in part; a note alone may only add facts |
| 4 | Decision 027 and `CONTRIBUTING.md` cover code comments too, where the plan covered commits and pull requests | Mealie's guide has rules for both, and the code nearly follows them already |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | No case covers a folder that `lint` can't read: hiding that error passed every case | Fixed in `94f1703`: a new case, seen failing on that break |
| 2 | The guide asks for the standard's approved words; decision 027 says the word list isn't used. Neither says why Mealie's rules for comments are left out | Fixed in `d752a10`: the guide asks for common words, 027 names each difference, and both cover comments. `fa41f84` takes plan row numbers out of the comments |
| 3 | 004.3 is ticked before a pull request shows the check's name | Fixed in the commit that adds this table: back to In progress until it does |
| 4 | The changelog promises an install command that only a Mac gets, and the README gives no oldest `make` or `bash` | Fixed in `1a79c6a` |
| 5 | With `scripts` a link to another folder, `lint` and `test-shell` pass and check nothing | Skipped: this repo holds no link, and the earlier `Makefile` did the same. Reproduced, and kept as a known limit |
| 6 | The README's status, the changelog's pull request number and `AGENTS.md` are behind the roadmap | Fixed in 004.9's commit, which the plan already held; a rule in `AGENTS.md` that the first milestone has met goes too |
