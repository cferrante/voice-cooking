# Step 005: truthful replies, plan

Milestone: M2 · Step: 005 · Status: In progress

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

| Part | How |
|---|---|
| The rules | In the session core, `cooking/commands.py`, so text and voice share them. They read the ingredient names from the session's recipe |
| Choosing what to answer, by voice | `voice/handler.py` looks for a command first, then for the last question; with neither, silence |
| Waiting | The voice agent holds at most one reply until the audio already sent has finished playing. A command or the timer's end clears it |
| The page | The message for what was heard says which kind it was: a command, a question or neither |
| Measuring | The 43 sentences of [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md) become a test, each with its expected result. Every figure measured goes in Evidence below as a "Measured" line, with its date |
| Test-first | Each row's tests are seen failing for the right reason, then the code; then one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| Audio is sent faster than it plays, so "sent" isn't "finished playing" | 005.4: the wait ends when the audio's own length has passed; tested with a clock the test sets |
| A waiting reply shown on the page before it is spoken | 005.4: the reply is sent to the page when it starts to play |
| "How much do I need?" names no ingredient, and a test expects `unknown` | 005.2: it holds "I", so it becomes `not_understood`; the test changes with the rule |
| The test records only the rule's successes | 005.2: the sentences the rule gets wrong are in the test too, marked as such |
| The log can't show speech that was never recognised | 005.7: the count covers turns logged; the plan says so |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 005.1 | A "how much" the rules can't answer gets a true reply and its new label | `tests/test_respond.py`: "flour" and "flour do I put in" give "I didn't find that ingredient." and `not_found`; "butter do I put in" gives "I didn't understand that question." and `not_understood`; "How much does it cost?" isn't answered as an ingredient; a listed one still quotes its line (AC 1-3) | Tests pass; one break caught | ✅ |
| 005.2 | The rule for a question, in the core and in text mode | `tests/test_questions.py`: the 43 sentences, each answered or not as decision 028 says, with totals of 19 of 24 and 5 of 19; the questions of AC 3 in text mode; any other line as before (AC 3, 5, 9) | Tests pass; one break caught; the totals recorded in Evidence | ✅ |
| 005.3 | By voice, a command wins over a question, and a question over silence | `tests/test_voice_handler.py`: a command before or after a question is the one answered; a question alone is answered; other speech isn't. `tests/test_voice_conversation.py`: each is logged with its action (AC 3, 4, 5) | Tests pass; one break caught | ✅ |
| 005.4 | A question's reply waits for the one playing | `tests/test_voice_waiting.py`, with stand-in speech: the first reply's audio is all sent before the second's; a command, the timer's end and a newer question each drop the waiting one, logged once with an empty reply (AC 6, 7). `tests/test_voice_agent.py`: the same with real speech and real time (AC 6) | Tests pass; one break caught | ✅ |
| 005.5 | The page shows a question as a question | `tests/test_voice_page.py`: the message for what was heard says "question", and the reply follows (AC 8) | Tests pass; one break caught; a manual check in the browser | ✅ |
| 005.6 | README and changelog give the new replies | None: text only | The link, README and wording checks pass; each quoted reply matches the code | ✅ |
| 005.7 | The background conversation test, and a question asked over a reply | None: a manual check (AC 6, 10) | Ten minutes run; the counts in Evidence; at most two turns that aren't `unknown`, and at least 20 voice turns, or too little was heard to test | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| 005.1 | Failed first | `ImportError: cannot import name 'NOT_FOUND_REPLY'`; with the names added, 12 failed: every unmatched "how much" was `not_found` |
| 005.1 | Passed first time | "flour" and the like, once the reply was renamed, and an ingredient inside a longer word ("eggplant"); the last break proves the second |
| 005.1 | Passes | `make verify-fast` 279 passed; the spoken "how much" forms pass with the speech models |
| 005.1 | Break: *a listed name treated as not found* | 6 failed |
| 005.1 | Break: *every "how much" answered, however long* | 6 failed |
| 005.1 | Break: *a name matched inside a longer word* | 3 failed |
| 005.2 | Failed first | 29 failed: every question was `unknown` |
| 005.2 | Passed first time | The 19 sentences that get no reply, the 3 "How much" ones that row 005.1 answers, and the lines that aren't questions; the first break proves 18 of the 19. The other, "So how many eggs do I use?", starts with no question word |
| 005.2 | Passes | `make verify-fast` 337 passed |
| 005.2 | Measured: the 43 sentences, by the built rule | 2026-12-24: 19 of the cook's 24 and 5 of the 19 background ones get a reply, each sentence as in decision 028's trial |
| 005.2 | Break: *a question word alone is enough (028's rule B)* | 21 failed |
| 005.2 | Break: *only "how", "what", "when" and "which" (028's rule A)* | 9 failed |
| 005.2 | Break: *the whole line read as one clause* | 3 failed |
| 005.3 | Failed first | 10 failed: by voice a question got no reply, and "Next. How much flour?" answered the question, not "next" |
| 005.3 | Passed first time | The cases where row 005.1 or the order of the words already gave the right answer, such as "How much flour? Next."; the first break proves that one |
| 005.3 | Passes | `make verify-fast` 352 passed; the voice agent and spoken-command tests pass with the speech models |
| 005.3 | Break: *a question chosen before a command* | 4 failed |
| 005.3 | Break: *questions not answered by voice* | 7 failed |
| 005.3 | Break: *the first question answered, not the last* | 1 failed |
| 005.3 | Break: *a command picked out of a typed line* | 2 failed |
| 005.4 | Failed first | 7 failed: a question's reply cut the start short instead of waiting. Then 1 more, for a command that arrives while one question replaces another: the new question was missed |
| 005.4 | Passed first time | A question with nothing playing, a timer that ended while the question was said, and the real-speech test, which was added after the code; the last break proves the real-speech one |
| 005.4 | Passes | `make verify-fast` 363 passed; the voice agent's tests pass with the speech models; the waiting tests pass 8 times out of 8, run at once |
| 005.4 | Break: *no wait* | 7 failed |
| 005.4 | Break: *the end of a timer told in a turn stops nothing* | 2 failed |
| 005.4 | Break: *no wait for a reply still being made* | 1 failed |
| 005.4 | Break: *an interruption leaves the waiting reply* | 3 failed |
| 005.4 | Break: *a dropped reply logged as if told* | 5 failed |
| 005.4 | Break: *no wait for the audio to finish playing*, real speech | 1 failed |
| 005.5 | Failed first | 4 failed: the message said only whether a command was heard |
| 005.5 | Failed first, after the code | 4 failed: `encode() got multiple values for argument 'kind'`. The page got no "heard" message at all. Only the real-speech tests showed it, so the page test now reads each message as it is sent |
| 005.5 | Passes | `make verify-fast` 367 passed; the voice agent's 7 tests pass with the speech models; the page, given one message of each kind in Chrome, shows "you", "you asked" and "heard, not for the assistant" |
| 005.5 | Break: *a question sent as a command* | 2 failed |
| 005.5 | Manual check in the browser, by voice | 2026-12-24: as expected. Two questions shown as "you asked" and answered, "How much does it cost?" shown as "heard, not for the assistant" with no reply, "next" shown as "you" and done |
| 005.6 | Passes | The link, README, wording and changelog checks; the 11 example questions and commands in the README and changelog, run through the code typed and by voice, get the replies those pages give |
| 005.7 | Measured: minutes run, voice turns logged, turns that aren't `unknown` by action | 2026-12-24: 10 min 47 s from the first turn to the last, 92 voice turns, 1 not `unknown`: `not_understood`, for a statement that starts with "when" and holds "I". No command was heard by mistake, and the step never changed. Pass: the limit is two |
| 005.7 | Manual check: a question asked over the recipe's start (AC 6) | 2026-12-24: as expected. The start played to its end, then the reply was spoken, 5.3 s after the question ended; with nothing playing it takes about 2 s. A first try was misheard as other words and got no reply |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | 005.4 also fixes a gap left by step 003. If the timer ended while speech was being turned into text, and that speech held no command, the announcement queued behind the reply playing. It now stops that reply | Step 003's criterion 7 asks for this. A question needs the same line of code, or a dropped question could lose the announcement |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | "How much do I put in?" names no ingredient, but got "I didn't find that ingredient." Only "How much do I need?" was handled | Fixed in `0f867ff`: a verb, "longer" or "time" straight after "how much" means that nothing was named, so it is treated as any other question. 10 tests failed first. Decision 028 says so |
| 2 | Four ways to break the waiting passed the fast tests: every test asked its question over the recipe's start | Fixed in `10ca365`: four more tests, which pass on the code as it was, and each break now fails one or two of them |
| 3 | The README's introduction, the Python rules, decision 005 and the top ten still described the old reply | Fixed: reworded, and decision 005 has a dated note that links 028 |
| 4 | The README's meaning of `reply_start_us` didn't cover a reply that waited or was dropped | Fixed in the README. The value stays: `turn_us` and `unknown` turns already work this way |
| 5 | The changelog said that every question it can't answer gets a reply | Fixed: it says "many", with an example that gets none |
