# Contributing

## Getting started

To run the assistant, `./cook` is enough. To change it:

1. Install what `make setup` needs:

   | System | Commands |
   |---|---|
   | Ubuntu 26.04, where the checks are run | `sudo apt install git make jq curl` |
   | A Mac with an Apple chip | `brew install make bash jq`, then `export PATH="$(brew --prefix)/opt/make/libexec/gnubin:$(brew --prefix)/bin:$PATH"` in each terminal, or once in `~/.zshrc`. The `make` and `bash` that macOS has are too old |
   | Both | [mise](https://mise.jdx.dev): `curl -fsSL https://mise.run \| sh`, then open a new terminal and check that `mise --version` works |

2. Clone the repo and run `make setup`. It installs the tools `mise.toml` pins, from the downloads
   and checksums in `mise.lock`, and the Python packages from `uv.lock` into `.venv` (about 600 MB),
   ending with "setup: done". make's targets run those versions.
3. Run `make verify`. It should end with "verify: all checks passed". It downloads about 500 MB each
   time, to test `./cook` from an empty home folder, and removes it again. `make verify-fast`, for
   each commit, doesn't.

### Changing a pinned version

| To change | Do this |
|---|---|
| A tool or a speech model | Change `mise.toml`, run `mise lock --platform linux-x64,macos-arm64`, and commit both files. If a download's size changes by more than 10%, change it in `cook` too: `make verify` checks it |
| A Python package | Change `pyproject.toml`, run `uv lock`, and commit both files |
| mise itself | Run `mise generate install-script -V <version>`, put the result below the comment at the top of `bin/mise`, and set the same version in `ci.yml` and `mac.yml`, in `.github/workflows/`. A test fails when they differ |

mise has new versions most days, so not each one is taken. Update it when a
[security notice](https://github.com/jdx/mise/security/advisories) affects the version in use, or
when this repo needs a fix or a feature that a newer one has.

## How a change is made

Work is done in steps. Each step has an outcome, a spec and a plan. For a typo or a small bug, see
[Small fixes](#small-fixes): it needs neither.

1. **Agree on the spec, then on the plan.** The spec says what will be true at the end; the plan says how to
   get there. [Specs and plans](#specs-and-plans)
2. **Work on a branch,** one for each step. Nothing is committed to `main` directly.
3. **Write the test first,** and see it fail for the right reason. [Tests](#tests)
4. **Make one logical change per commit,** each with `make verify-fast` passing. [Commits](#commits)
5. **Have it reviewed** by a person, or a language model, that didn't write it. [Review](#review)
6. **Open a pull request that shows how to try it:** numbered steps, with the output of each.
   [Pull requests](#pull-requests)
7. **Merge when every check passes,** by fast-forward. [Closing and merging](#closing-and-merging)

Without write access, do this in a fork and open the pull request from there; a maintainer merges it. For anything
larger than a small fix, open an issue first, so that the spec can be agreed there.

### Small fixes

A typo, a broken link, or a bug fix that fits in one commit and needs no decision has no spec and no plan. It needs:

- a branch and a pull request, which says what was wrong and how to check the fix;
- a test that fails without the fix, if the behaviour changes;
- a line in the [changelog](#changelog), if someone running the assistant would notice it.

Anything larger is a step.

### Specs and plans

[docs/roadmap.md](docs/roadmap.md) lists the milestones, every step, and at most two next ones. To start a step,
copy the folder `docs/steps/000-template/` and list the copy in the roadmap. It holds two files:

| File | What it holds | Agreed |
|---|---|---|
| `spec.md` | Outcome, scope, acceptance criteria, what happens when it goes wrong, constraints, decisions | Before anything else |
| `plan.md` | How each part is built, the known risks, the work row by row, the evidence, deviations and review findings | Before the first commit |

- While a spec is a Draft, each point not yet settled is marked `[NEEDS CLARIFICATION]`. An Approved spec has
  none.
- Every plan keeps the template's headings, tables and header line, whose status matches the roadmap row.
- Each row of work has an ID (`NNN.N`), which commits, deviations and findings cite. Rows run in the order the
  work is done and are never renumbered. A status of ✅ counts as Done.
- "Done when" must be something to check before the merge. What can be measured only later goes in a decision
  record's update note.
- Evidence is one line per check, named Failed first, Passed first time, Passes, Break: *what was broken*, or
  Measured.
- A gap found on the way that is part of the step's outcome becomes a new row, fixed in its own commit. If it
  needs a new acceptance criterion, that is agreed first.
- A change to what was agreed (the scope, a criterion, a decision, a row, or how something is proved) is recorded
  as a deviation. A detail of how it was built isn't: it goes in the code, its commit or a decision record.
- A step that builds nothing has a plan, with its outcome, and no spec.

### Tests

- A failing test counts only when its own assertion fails. A crash, a build error or a timeout shows that something
  broke, not that the test checks the right thing. If the code doesn't exist yet, start with a stub: a
  placeholder that returns a well-formed wrong value.
- Be suspicious of a test that passes on its first run. Break the code on purpose to prove that the test catches
  it. The broken code must still build.

### Commits

The subject follows [Conventional Commits](https://www.conventionalcommits.org), such as
"feat(retry): add the retry limit":

| Part | Rule |
|---|---|
| Form | `type(scope): description`, or `type: description` |
| Type | `feat`, `fix`, `docs`, `test`, `refactor`, `ci`, `chore`, or `dev` (developer tooling: tasks, hooks, local setup) |
| Description | Imperative, lower-case after the colon. The whole subject has at most 72 characters |
| Breaking change | `!` before the colon |
| Exceptions | Git's own merge, revert, `fixup!`, `squash!` and `amend!` subjects |

The body says why. [Commit messages and pull requests](#commit-messages-and-pull-requests) has the writing style.

A new check, lint or test of this repo's own goes in `repo.mk`: a target in `REPO_CHECKS`, or a script to lint
in `REPO_SHELL_FILES`. The `Makefile` holds only the common targets and isn't edited. To keep code that a linter
warns about, turn the warning off in the script itself and give the reason there.

### Measuring

[docs/results.md](docs/results.md) holds the targets and a row for each run measured against them. A step that
changes the assistant adds its rows before it closes; a step that changes only documents or tooling doesn't.

| Kind of run | Needed when |
|---|---|
| Scripted | The step changes the assistant in any way |
| Read aloud by a person | The step changes what the cook says or hears |
| Recipe check | The step changes how a recipe is read or spoken. Also before a cook uses a recipe that hasn't been checked |

Where a measurement goes depends on what it is for:

| Measurement | Goes in |
|---|---|
| A run that is repeated, to see how well the assistant does | The results, one row a run |
| One that decided something, such as which phrases to accept | The [decision record](docs/decisions.md), as the reason for the choice, with a line that sums it up |
| One that shows a step's work was done | The step's plan, under Evidence |

- The scripted run prints its row, and a line for each miss. `uv run --locked python -B -m measure scripted` types the
  conversation. With `--spoken`, Piper says it and the speech model hears it: close other work first, since a busy
  computer makes the wait longer.
- The recipe check, `uv run --locked python -B -m measure recipes`, takes links made with Share in Mealie and prints a row for
  each recipe. `--faults` also shows the text of each fault, which isn't committed.
- A step can close below a target, but not with a worse result than the last run of the same kind, unless its plan
  says why.
- A milestone closes only when its targets are met. A target that turns out to be wrong is changed in the open, with
  the reason, not quietly missed.

#### The sample recipes

The recipe check and the manual checks of a step use the 11 English recipes in [Mealie's own test data](https://github.com/mealie-recipes/mealie/tree/e2033b2d67f472e07234d47161ec48cb23eaee15/tests/data/json),
always at that version, so that anyone can repeat them and compare the counts. The twelfth, `pizza-knoblauch-champignon-paprika-vegan-html.json`,
is in German, which the assistant doesn't support ([decision 046](docs/decisions/046-english-only.md)). To get one into Mealie:

1. Open its file on that page, and copy all of the text.
2. In Mealie, choose **Create**, then **Import**. On the page that opens, change the menu that says **Import with URL** to
   **Import from HTML or JSON**.
3. Paste the text into **Recipe HTML or JSON**, and leave **Recipe URL** empty. Clear **Parse recipe ingredients after
   import**, and choose **Create**.
4. Correct nothing in the recipe, or the counts can't be compared.
5. [Share the recipe](docs/mealie.md#3-share-the-recipe), and use its link.

| Rule | Why |
|---|---|
| Link to the recipes, and never copy one into this repo | The text belongs to the websites it came from |
| The results for M3 record each recipe's address and the date. The check is run on the untouched import first, and again after any edit | It shows what a cook gets straight from a website, and how much cleaning up helps |
| The results for M3 and M4 use other recipes | These recipes are there to test Mealie's import, not to show what people cook, and a program checked only against them gets good only at them |
| Automatic tests use the built-in recipe, and recipes written for the tests | They run without Mealie or a network |

### Review

Each step ends with a review. A finding is reproduced, or shown not to hold, before anything is changed. Fixes are
made test-first, one commit per change. Each finding gets an outcome in the step's plan:

- fixed, with the commit;
- skipped, with why;
- no change needed, with why.

### Pull requests

The steps to try a change go in the pull request's `## Testing` section, not in committed files. Run them exactly
as written first, and copy the output from that run.

CI runs `make setup verify` on every pull request on Linux, and on a Mac too when more than documents changed. The Mac also
runs `./cook` first, as a new person does. The Linux check must pass before a merge. The Mac check doesn't have to finish, since
GitHub doesn't always have a free Mac, but don't merge when it ran and failed
([decision 041](docs/decisions/041-merges-dont-wait-for-a-mac.md)). In a clone with no remote there is no pull request, so
`make verify` passes on the branch instead.

### Closing and merging

1. Add the step's rows to the results, if it needs any ([Measuring](#measuring)).
2. Set the step's roadmap row and its spec to Done. If it was the milestone's last step, set the milestone to
   Done too, which also releases a version ([Changelog](#changelog)). The step's plan isn't edited after.
3. If `main` has moved on, merge it into the branch (`git merge --no-ff main`) and run the checks again. The branch
   isn't rebased: that gives its commits new IDs, and plans cite them.
4. Merge by fast-forward, then push, which also marks the pull request as merged:

   ```bash
   git switch main && git merge --ff-only <branch>
   git push
   ```

A fast-forward adds no commit, so what lands on `main` is exactly what was checked. GitHub's merge buttons make new
commits, so they aren't used, and no merge commit, cherry-pick or revert is made on `main` itself.

## Changelog

[CHANGELOG.md](CHANGELOG.md) is for someone running the system, so it holds only what they
would notice, in their terms: one line an entry, with the pull request. Refactors, tests and
notes stay out.

- The pull request that makes a change adds its line under Unreleased.
- Closing a milestone releases a version: in the closing commit, the Unreleased entries move
  to a new section, `## [X.Y.Z] - YYYY-MM-DD`; once merged, that commit is tagged `vX.Y.Z`.
  Every version tag has a section.
- A version can also be released between milestones, with its own section and tag, so that
  collaborators can try a useful change early.

## Files that gate a merge

CI (`.github/workflows/`) and the secret-scan config (`.gitleaks.toml`) decide what a change
must pass. A change to one comes with a test showing what it must block and what it must
still allow.

Rules that apply only to some files (a language, migrations) go in `.claude/rules/*.md`, each
with a `paths:` header, added with the first code they cover; list the folder in `AGENTS.md`
then.

## Decisions

[docs/decisions.md](docs/decisions.md) is the front page: the architecture diagram, the ten
decisions a new reader most needs, and an appendix linking every record.

- A choice between real options gets an architecture decision record (ADR) in
  `docs/decisions/` (from `000-template.md`), and a row in the appendix. Costs are measured or
  quoted from a dated source. A record that is replaced stays, marked "Superseded by NNN".
- A decision that changes gets a new record. One changed only in part stays accepted, with a
  dated note ("Updated YYYY-MM-DD: changed in part by NNN") linking the new record. Any other
  dated note only adds facts, such as a later measurement. Dated notes go oldest first, each
  below the one before.
- A milestone or next step names only the outcome it must reach, never the tool. Its records
  are written with its spec, so their costs are current, and the spec links them.
- A step that adds a tool or package looks up whether it has an Apple-chip Mac build, and says so in
  its decision record or plan. Having none doesn't stop the step; it is only known early.
- A decision that adds a part or changes how data flows updates the diagram in the same commit.
- The tables must stay complete; review checks them, and whether the top ten and the diagram
  still hold.

## Writing for a public reader

The repo, its history and its pull requests are written to be read by anyone:

- Describe the system and its users by role ("a billing analyst").
- No personal names, home paths, machine names or emails, apart from GitHub noreply
  addresses in commit metadata. State a measured platform as a spec ("Ubuntu 26.04,
  x86-64, 8 cores").
- Every decision is written with this repo's own reasons and costs.
- No working notes: unanswered questions and drafts are kept outside the repo.

Review checks each of these.

## Commit messages and pull requests

Titles, descriptions and commit messages follow the writing style in
[Mealie's contribution guide](https://github.com/mealie-recipes/mealie/blob/mealie-next/CONTRIBUTING.md)
(read 2026-12-23), so a change offered there needs no rewriting
([decision 027](docs/decisions/027-mealies-writing-style-now.md)).

A person writes naturally: short to medium sentences, active voice, direct language. Text that a
language model writes uses Mealie's subset of ASD-STE100 Simplified Technical English:

- Use plain, common words, and technical names as they are.
- Use one word for one meaning.
- Use the active voice, and the present or simple past tense.
- Do not use an "-ing" form as a noun.
- Write at most 20 words in an instruction and 25 in a description.
- Put one instruction in each sentence.
- Do not use idioms, metaphors or hedging. State what is not verified as a fact: "Not tested on a Mac."

A person reviews each commit message and pull request that a language model drafts, before it is used.
That review also checks the style, since no tool does. The other documents keep their own style.

## Code comments

A comment gives a lasting reason, or says what the code can't say itself. It doesn't say what
changed, when, or in which plan row: git holds that. Two references belong in a comment, since they
stay true:

- a decision that explains the code: "(decision 005)";
- the acceptance criterion a test checks: "AC 6", with its step when the file covers several.
