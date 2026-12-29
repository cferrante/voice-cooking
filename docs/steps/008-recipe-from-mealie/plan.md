# Step 008: a recipe from Mealie, plan

Milestone: M2 · Step: 008 · Status: In progress

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done. Rows run in the order the work is done; a row added mid-step goes where it is
done, and numbers never change.

## Approach

How the step is built, part by part, before any row.

| Part | How |
|---|---|
| Order | The rules for questions and amounts come first, and are tested in text mode with recipes written for the tests. Mealie is connected after that, then the voice |
| Finding an ingredient | `cooking/recipe.py`: an ingredient keeps its line, and its name if it has one. The built-in recipe uses the same rules as one from Mealie |
| Asking | `cooking/commands.py`: the one "how much" pattern becomes the ten forms of [decision 038](../../decisions/038-quantity-questions-in-fixed-forms.md) |
| Speaking amounts | A new part of the session core turns a reply into the words to speak. The page and the turn log still get the reply as it is |
| Reading Mealie | A new `mealie/` package, with the standard library only. It works in three stages: get Mealie's address and the ID of the share from the link, ask Mealie's API for the recipe with that ID, and turn the reply into a `Recipe`. Only the second uses the network, so the other two are tested without a server |
| Starting with a recipe | `python -m voice start "<link>"` reads the recipe, then gives it to the agent on its standard input. So it isn't written to disk, and the link isn't in the agent's command line |
| Knowing what runs | `.voice/`, the git-ignored folder in the repo that already holds the agent's process ID, port and log, also holds the running recipe's title and Mealie's own ID for it, never the link. `VOICE_STATE_DIR` can set another folder |
| `./cook` | Takes a link, with or without `--yes`, and passes it on. The link is read after the install, since that needs Python |
| The hint | The `Transcriber` interface gains a hint. Each ingredient gives its name, or its line without the amount and the unit |
| Measuring | A new `measure/` folder with two commands: the scripted run, typed or in Piper's voice, and the recipe check. Both use the same session as a cook does |
| Tests | A small web server inside the tests answers as Mealie does. Its recipes are written for the tests |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| Piper reads "³/₄ cup" as "three slash cup" and drops the 4, and reads "1/4", in the built-in recipe today, as "one slash four" | 008.5: every form of fraction is turned into words first |
| "2-3 minutes" is read as "two dash three minutes" | 008.5 |
| Plurals that don't just add "s": "bay leaves" for "bay leaf", "cherries" for "cherry" | 008.3 |
| In a Mealie recipe, an ingredient's amount of 0 means that no amount was given | 008.3, 008.6: only the line is used, never the number |
| A cooking step in a Mealie recipe can hold Markdown, HTML or several lines, whose symbols would be read aloud | 008.6: only the words are kept |
| Mealie copies any Markdown or HTML in an ingredient into its `display` text | 008.6: ingredient lines and names are cleaned like steps |
| A step in Mealie also has a `summary`: a name of its own, which Mealie's page shows in place of "Step 1" | 008.8: found in Mealie's code. It isn't spoken |
| The shared link opens a web page, not the recipe's data | 008.7: the ID at the end of the link is used to ask Mealie's API, at `/api/recipes/shared/<ID>` |
| A server that answers slowly, or without end, can hold up the start | 008.7: a time limit for the whole reply, short enough for criterion 20, and a limit on its size |
| A company's proxy setting would send even a `localhost` address away | 008.7: a [loopback address](../../glossary.md#loopback-address) is asked directly |
| Mealie's reply could be a redirect, which sends the request on to another address | 008.7: a redirect to a different server isn't followed, and the start fails |
| `stop` and `status` recognise the assistant by the command that started it, so adding a link to that command would hide it from them | 008.8: the command doesn't change, and the recipe is passed separately |
| `./cook` with no link, while a recipe from Mealie runs | 008.8: it gives the address and names the recipe, and changes nothing |
| faster-whisper cuts a long hint without saying so, at 223 tokens | 008.10: names, not whole lines, and whole names are left out when the list is too long |
| A hint can make the model write an ingredient that nobody said | 008.10: measured on background speech before the row is done |
| The real recipes we measure with belong to their websites, so their text can't be copied into this repo | 008.12: only the counts and each website's domain, such as `allrecipes.com`, are recorded |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 008.1 | This step's spec, plan and decision records, and its roadmap row | None: text only | The roadmap, decisions, link and wording checks pass | ✅ |
| 008.2 | Small corrections, a commit each: plain words for the terms a newcomer meets; when to update mise (a security notice, or a fix or feature that is needed); a version can also be released between milestones | None: text only | The link and wording checks pass | ✅ |
| 008.3 | Ingredients found in their lines: a name first, then every line that matches, with the new reply wording ([decision 037](../../decisions/037-ingredients-found-in-their-lines.md)) | `tests/test_questions.py` and `tests/test_session.py`: a line with no name, an exact name, two matches, no amount, part of a word, irregular plurals, and the background sentences (AC 5, 6, 7, 8, 10, 17) | Tests pass; breaks caught: only the first match given, part of a word accepted, every word of a line marking a question | ✅ |
| 008.4 | The ten question forms | `tests/test_questions.py`: each form, for one ingredient that is weighed and one that is counted (AC 9) | Tests pass; breaks caught: one ending removed, any ending accepted | ✅ |
| 008.5 | Amounts spoken as a person says them ([decision 040](../../decisions/040-amounts-spoken-in-words.md)) | A new test of the words: each kind of fraction, decimals, ranges, and text that must stay as it is, such as "350°F" and "12-inch". In `tests/test_voice_conversation.py`: the page and the log keep the recipe's text (AC 11) | Tests pass; one break caught for each; the sounds that Piper makes for each form are checked, and a person listens to five lines | ✅ |
| 008.17 | Short units spoken in full, and a page that lists every kind of amount and unit ([decision 040](../../decisions/040-amounts-spoken-in-words.md)) | `tests/test_aloud.py`: each short unit, singular and plural, after each kind of amount, and text that must stay as it is. Each example on [spoken amounts](../../spoken-amounts.md) is what the program says (AC 11) | Tests pass; breaks caught; Piper makes the same sounds for each short unit as for the whole word | ✅ |
| 008.6 | Mealie's reply turned into a recipe | A new test: lines only, with names, no ingredients, no steps, an empty step, section headings, Markdown, HTML and a link. The built-in eggs in Mealie's form give the same steps and replies as the built-in recipe (AC 3, 12, 22) | Tests pass; one break caught for each | ✅ |
| 008.7 | A shared link read from Mealie, first in text mode with `--recipe`, and the architecture diagram updated ([decision 035](../../decisions/035-recipe-from-shared-link.md)) | A new test with the stand-in server: each case of criteria 20 and 21, with its message, and a reply that never ends. `tests/test_text_mode.py`: a session from a link, and no request without one (AC 2, 20, 21) | Tests pass; breaks caught: no time limit, another host accepted, an unknown link read as an empty recipe | ✅ |
| 008.8 | `./cook "<link>"` and `python -m voice start "<link>"`, and the text under the diagram updated ([decision 036](../../decisions/036-recipe-read-once-at-start.md)) | `tests/test_voice_recipe.py` and `tests/test_cook.py`: it starts with the recipe; every question works with the server stopped; nothing is started after a failure; another recipe is refused while one runs; the link is in no file, log or agent command line (AC 1, 2, 4, 18, 20, 21, 23) | Tests pass; one break caught for each; run for real with a private recipe in Mealie | ✅ |
| 008.18 | The first sound of each sentence is said | `tests/test_voice_first_sound.py`: each sentence's sounds start with a space, and the first word of a cooking step is heard right (AC 27) | Tests pass; breaks caught; more first words tried in the agent's own voice, with words that were already right among them; a person listens to a few | ✅ |
| 008.9 | Each line of the turn log names the recipe | `tests/test_turnlog.py`: typed, spoken and timer lines hold the title, and none holds the link (AC 18) | Tests pass; one break caught | ✅ |
| 008.10 | The recipe's ingredients as a hint ([decision 039](../../decisions/039-ingredient-names-as-speech-hint.md)) | `tests/test_voice_speech.py`: the hint reaches the model, holds names and not amounts, and leaves out whole names when it is too long | Tests pass; one break caught for each; criteria 13 to 16 measured, and written in Evidence and in the decision. The size of each download is agreed first. If criterion 13, 14 or 15 fails, the hint isn't switched on and the spec is agreed again | ✅ |
| 008.11 | The scripted run | A new test: two runs give the same counts, and a session broken on purpose gives lower ones (AC 19) | Tests pass; run typed and in Piper's voice, with a row for each in the results | ✅ |
| 008.12 | The recipe check, run on at least five real recipes | A new test, on recipes written for it with one fault each: every count is right, and a reply that isn't from the recipe is found (AC 26) | Tests pass; at least five recipes, from five websites or more, checked, with the counts in the results. A recipe that doesn't load, or a made-up reply, is fixed here, test-first | ✅ |
| 008.13 | `docs/mealie.md`; the README, the other pages and the changelog | None: text only | Every command run as written; the README is still at most 90 lines; the link, README and wording checks pass | ✅ |
| 008.14 | A review of the branch by a reader who didn't write it, given this step's spec and plan and the repository guide's invariants | None: a review. A fix for a finding starts with a test that fails | Every finding under Review findings, with its outcome | ✅ |
| 008.15 | The pull request opened, both checks passing, and its number added to the changelog's new entries | None: the checks are the test | Linux and Mac pass on the same commit | ✅ |
| 008.16 | A person follows an imported recipe by voice to its last step. Another, new to the assistant, starts from `docs/mealie.md` | None: manual checks (AC 24, 25) | The read-aloud run has its row in the results, no worse than the last of its kind; where the second person stopped is fixed, or the README says that no person has tried it | ✅ |

## Evidence

What each row's checks showed, one check per line: results and pointers only. Checks are
named Failed first, Passed first time, Passes, Break: *what was broken*, and Measured. How a
problem was found goes in the commit body, not here.

| ID | Check | Result |
|---|---|---|
| Before the plan | Measured: a shared link | Without a login, a link to a private recipe gave the same reply as a token did, in 0.13 s. The list of recipes was refused (Mealie v3.32.0, 2026-12-28) |
| Before the plan | Measured: the length of a hint | 98 tokens for 14 whole ingredient lines, 80 for 11, and 29 for 11 names. faster-whisper keeps at most 223 |
| Before the plan | Measured: the sounds that Piper makes | "³/₄ cup" is "three slash cup", "1/3 cup" is "one slash three cup", "0.5" is "zero point five" and "2-3 minutes" is "two dash three minutes" |
| Before the plan | Measured: the timer rules on two real recipes | A length was found in 5 of the 11 cooking steps. One of those gives two lengths, and only the first is used |
| 008.1 | Passes | The roadmap, decisions, link and wording checks (`30b4c1c`) |
| 008.2 | Passes | The link and wording checks, on each commit |
| 008.3 | Failed first | 47 cases, each on its own assertion, with a lookup that found nothing. The cases for what must not match passed, so the breaks below prove them |
| 008.3 | Passes | The 43 sentences of decision 028 get the same replies as before |
| 008.3 | Break: *only the first match given; part of a word accepted; every word of a line marking a question* | Each caught |
| 008.3 | Break: *no exact name first; plurals that only add "s"; an amount word finding a line; words that needn't stand together; a listed ingredient said to be missing; words in brackets marking a question; accents kept* | Each caught |
| 008.3 | Measured: two real recipes | 15 questions on each. Every reply was a line of the recipe, or that the ingredient wasn't found, and no listed ingredient was missed |
| 008.4 | Failed first | 16 of the 20 cases for the ten forms, each with two ingredients: only "how much", alone or with "do I need", gave a line |
| 008.4 | Failed first | 5 voice tests, before a sixth hung and ended the run: their example of a question with no answer, "How many eggs do I use?", now has one. The voice tests use "How long do I cook it for?" instead |
| 008.4 | Passes | The other forms said by Piper and heard by Whisper reach the same answer |
| 008.4 | Break: *one ending removed; any ending accepted; "how many" not accepted; "minutes" taken for an ingredient* | Each caught |
| 008.5 | Failed first | 43 of the 60 new cases, and the one for the page and the log, with a function that changed nothing. The other 17 are text that must stay as it is, so the breaks below prove them |
| 008.5 | Failed first | "the 2/4 cup" stopped the reply with an error, found by reading the code again |
| 008.5 | Passes | In the built-in recipe, only the salt is said differently: "one quarter of a teaspoon salt" |
| 008.5 | Break: *each way to write a fraction, decimals and ranges not read; no "and" after a whole number; a decimal rounded to a fraction; a temperature, a date, a price or "3-2-1" taken for an amount; "a ounce"; "the half a cup"; the page or the log given the spoken words* | Each caught |
| 008.5 | Measured: the sounds that Piper makes | 22 forms: none has "slash", "dash" or "point", and "350°F" and "12-inch" sound as before |
| 008.5 | Passes | A person listened to five lines in Piper's voice, 2026-12-29: 1 ½ pounds, 0.5 teaspoon, 1/3 cup, ³/₄ cup, and a step with "2-3 minutes" and "the remaining 1/2 cup" |
| 008.17 | Failed first | 37 of the 43 new cases. One passed first time ("a 2-lb roast"), and five are text that must stay as it is; the breaks below prove those |
| 008.17 | Failed first | "1,000-1,200 g" stopped the reply with an error, found by trying random texts |
| 008.17 | Passes | 915,304 random texts, with no error |
| 008.17 | Break: *short units left alone; no number needed; the start of a longer word taken for a unit; always plural; never plural; "a 2-pounds roast"; "a 14 ounces can"; the point of "tsp." kept; the point that ends a sentence dropped; units read after amounts; "1,000" not read as a number* | Each caught |
| 008.17 | Break: *a unit in the code but not on the page; a unit on the page but not in the code; an example that isn't what is said* | Each caught |
| 008.17 | Measured: the sounds that Piper makes | On 2026-12-29, each of the 19 short units listed that day sounded the same as its whole word |
| 008.6 | Failed first | All 50 cases, with a function that gave an empty recipe |
| 008.6 | Failed first | A heading that isn't text stopped it with the wrong error, found by reading the code again |
| 008.6 | Failed first | 4 of 10 long, messy steps took more than 0.5 s. One of 90,000 characters took 30 s, found by trying long texts, and now takes 0.01 s |
| 008.6 | Passes | 896,477 random texts, with no error |
| 008.6 | Passes | The field names match Mealie's code for v3.32.0, read 2026-12-29. A real recipe is read in 008.8 |
| 008.6 | Break: *each kind of mark, link, web address, list, heading and page rule kept; marks inside a word lost; no stop between list items; HTML run together; a script's text said; symbols or empty lines kept in ingredients; names lost; an empty step counted; a heading lost, or said before every step; no steps, or another reply, accepted* | Each caught |
| 008.7 | Failed first | 53 of the 56 cases for the link and text mode, with a reader that always gave the eggs. The other three describe what already worked |
| 008.7 | Failed first | An error reply that never ends had no time limit, and an address that can't exist was said to have answered. Both were found by reading the code again |
| 008.7 | Measured: an address that never answers | The message came after 10.07 s with a limit of 10 s on the reply, so the limit is now 8 s |
| 008.7 | Passes | The reply for an unknown link has the form in Mealie's code for v3.32.0, read 2026-12-29. A real link is tried in 008.8 |
| 008.7 | Break: *no limit on time or size; another host accepted; every redirect refused; an unknown link read as an empty recipe; any 404 taken for one; a proxy used for this computer, or never; a cut link asked for; a message holding the link; a wrong message for each case; the log opened before the link is read; the link ignored* | Each caught |
| 008.8 | Failed first | 18 cases, with placeholders for handing over a recipe |
| 008.8 | Failed first | `start` waited for ever for an agent that never read a long recipe, found by breaking the code on purpose. It now gives up after its usual 30 seconds |
| 008.8 | Passes | With the speech models, the agent speaks the recipe's title and step 1 after the stand-in for Mealie has stopped |
| 008.8 | Passes | Mealie v3.32.0 itself, asked for a share that doesn't exist, gives the reply that the tests use, and the right message is shown |
| 008.8 | Passes | A private recipe, shared from Mealie: `./cook "<link>"` starts with it, gives the address when run again, refuses another recipe, answers with Mealie stopped, and stops |
| 008.8 | Break: *the link in the agent's settings or in a file; recipes told apart by title; another recipe accepted; the same one refused; a session stopped by a bad link; something started before the link is read; an empty link taken for none; the wrong recipe handed over; names lost; the recipe not named; `./cook` dropping, splitting or doubling the link, or hiding a failure* | Each caught |
| 008.18 | Failed first | "Spray", "Spread" and "Sprinkle" were heard without their S, and the test of the sounds failed |
| 008.18 | Measured: the first word, in the agent's voice | 24 first words, 3 to 10 tries each: right in 63 of 99 before, and 95 of 99 after. "Scrape" went from 0 of 4 to 4 of 4 |
| 008.18 | Measured: what is still misheard | "Drain" was right in 1 of 3, before and after. "Add" was right in 3 of 3 before and 2 of 3 after, heard as "at" |
| 008.18 | Measured: the wait | The first sound of a sentence comes up to 0.2 s later |
| 008.18 | Passes | A person listened to five sentences in Piper's voice, 2026-12-29: "Spray", "Spread", "Slice", "Bake" and "Sprinkle" each keep their first sound |
| 008.18 | Break: *no space; an empty sentence kept; Piper used as it comes* | Each caught |
| 008.9 | Failed first | 4 cases, one for each kind of line, typed and spoken, with a placeholder for the title |
| 008.9 | Break: *a typed line, or its timer line, holding the link; a typed, spoken or timer line without the title* | Each caught |
| 008.10 | Failed first | 4 of the 5 new cases, with no names and no hint. The fifth, that a conversation gives its recipe's names, is proved by a break |
| 008.10 | Measured: criterion 13 | 20 recorded questions from one person, right without the hint and with one of 14 names: no noise 19 and 20, 10 dB 14 and 19, 5 dB 11 and 15, 0 dB 6 and 11 |
| 008.10 | Measured: criterion 14 | 204 lines of background speech in Piper's voice, 9.9 minutes, many of them chosen to be hard. Replies without the hint and with it: 16 and 15 with no noise, 15 and 13 at 5 dB |
| 008.10 | Measured: criterion 15 | With 30 names, 19, 19, 15 and 10 lines were right at the same noise levels. The median time went from 0.50 s to 0.51 s |
| 008.10 | Measured: a wrong ingredient | At the loudest noise, the hint turned one ingredient into another once with 14 names and once with 30, and never at the other levels |
| 008.10 | Measured: criterion 16 | `small.en` on the same 20 questions, no noise, 10, 5 and 0 dB: 18, 13, 7 and 4 right without the hint, and 20, 19, 16 and 13 with it. The median time with the hint was 1.35 s, against 0.45 s for `base.en` in the same trial |
| 008.10 | Break: *no hint given; no limit on its length, or one token too many; the names not passed on; amounts, words in brackets or empty names kept; a name given twice; Mealie's name not used* | Each caught |
| 008.11 | Failed first | The new cases, with a run that counted nothing |
| 008.11 | Failed first | Spoken, a timer's end came late, because it was counted from the start of the answer and not of the timer |
| 008.11 | Measured: the wait | 3.0 s at first, because the lines were being made while others were heard. With the lines made first, and a rest between them, 1.6 s |
| 008.11 | Passes | Typed and spoken, every line is right. Two spoken runs give the same counts |
| 008.11 | Break: *a wrong step, line or timer accepted; a line that isn't heard accepted; made-up answers not counted; an amount, a step number or a time left that isn't the recipe's accepted; the wait not measured; misses not shown* | Each caught |
| 008.12 | Failed first | All the new cases but one, with a check that counted nothing. The one, for no link given, is proved by a break |
| 008.12 | Failed first | The first real run showed three mistakes in the check itself: a decimal such as "1.8 kg" taken for an amount that can't be said, "the second layer" taken for a time, and words after "with" taken for the ingredient's name |
| 008.12 | Passes | 12 recipes from seven websites, 2026-12-29: every step and ingredient loaded, and no reply was made up. The counts are in [the results](../../results.md#recipes-checked) |
| 008.12 | Break: *a question that gets another ingredient's line accepted; amounts, times or made-up replies not looked for; a lost step not seen; an empty step counted; a price said to be right; a recipe that doesn't load, or a made-up reply, passed; the recipe's text shown without being asked for* | Each caught |
| 008.13 | Passes | Each way of starting that the pages give was run as written, against a stand-in for Mealie, and four of the messages in the guide's table were seen. The names of Mealie's buttons were read in the source of v3.32.0. The guide has not yet been followed by a person (AC 25, row 008.16) |
| 008.14 | Failed first | The new cases for the review's five code findings, before each fix |
| 008.14 | Break: *each fix taken out in turn, such as the longer end of a range timed again, or a word after the comma marking a question again* | Each caught |
| 008.14 | Passes | The recipe check, made stricter by the review, run again on the same 12 recipes, 2026-12-29: every step and ingredient loaded, and no reply was made up |
| 008.15 | Passes | [Pull request 14](https://github.com/cferrante/voice-cooking/pull/14), 2026-12-29: the Linux and Mac checks both passed on `dbf23d6`. The scripted run gave 12 of 12 steps, 7 of 7 quantities and 2 of 2 timers, with a longest wait of 1.5 s |
| 008.16 | Passes | A person read a script aloud and followed an imported recipe by voice to its last step, 2026-12-29. Nothing was made up. It is the first run of its kind, and its two causes of misses are in [the results](../../results.md) |
| 008.16 | Passes | A language model, given only the README and the goal, followed the pages in a clean copy, up to the address that serves the recipe. Installing Mealie, the browser and the voice weren't tried. It found three gaps in installing Mealie, fixed in `79ab6b5`. The README says that nobody new has followed the guide |

### Faults found in the recipes

By number, in [the results](../../results.md#recipes-checked).

| Fault | Where | What happens with it |
|---|---|---|
| A price in an ingredient line is read as "dollar two point five seven" | All 24 lines of recipes 5 and 6 | A known limit for now, on the page of [spoken amounts](../../spoken-amounts.md#left-as-written). M3 decides whether to fix it |
| Two lines gave an amount and no food in Mealie, so the cook couldn't ask for them | Recipes 1 and 9 | A known limit: the assistant can only read what Mealie gives. The food can be added in Mealie, as it was for both after this run |
| A time written in words, such as "about ten minutes", starts no timer | Two steps of recipe 5 | A known limit for now. M3 decides whether to fix it |
| An ingredient whose name in Mealie starts with "can" isn't found by its whole name. Part of the name, such as "diced tomatoes", finds it | Recipe 5 | A known limit for now. M3 decides whether to fix it |

## Deviations

| # | Deviation | Why |
|---|---|---|
| 1 | 008.3: its tests are in a new file, `tests/test_ingredients.py` | They need recipes in Mealie's two forms, which the older tests don't |
| 3 | 008.4: a voice test that could hang when it failed was fixed, in its own commit | It stopped the whole check for 8 minutes. It now fails within its 10-second limit |
| 4 | 008.5 gains [decision 040](../../decisions/040-amounts-spoken-in-words.md) | How amounts are spoken, and why a decimal is never rounded, has to be findable after the step is done |
| 5 | Row 008.17 added after row 008.5: short units, such as "tsp", are spoken in full. Criterion 11 now gives the rule, and [spoken amounts](../../spoken-amounts.md) the list | The check of Piper's sounds in 008.5 found that it spells "tsp" and "lb" as letters, and says "oz" as "Oz". A list in the criterion would grow with each recipe |
| 6 | 008.7: the spec gains a message, for a certificate that isn't trusted | "Nothing answered" would be wrong, and people who run Mealie at home may create a certificate for themselves |
| 7 | Row 008.18 and criterion 27 added after row 008.8: the first sound of each sentence | A person who tried a recipe from Mealie heard "Spray" as "pray". Any recipe can now be read aloud, and the first word of a step is usually what to do |

## Review findings

Each finding is reproduced first. Outcomes read "Fixed in `commit`: …", "Skipped: why" or
"No change needed: why".

| # | Finding | Outcome |
|---|---|---|
| 1 | "Simmer for 2 1/2 to 3 hours" started a 3-hour timer: the longer end of the range, and the reply didn't name the range | Fixed in `c9d4120`: a range whose shorter end can't be read starts no timer. "2 or 3 minutes", which had the same fault, now times 2 minutes |
| 2 | The recipe check read times with the timer's own rules, so it couldn't see finding 1 | Fixed in `f10a2b0`: it reads them with rules of its own. The 12 recipes were checked again, in `a8f8728` |
| 3 | With "2 cups rice, cooked" in the recipe, "Is dinner cooked?", said to someone else, got a reply | Fixed in `18c014c`: only the ingredient itself counts, not how it is prepared |
| 4 | Some amounts were garbled when spoken: "1/2in" was "halfin", and "£2.50" was "£2 and a half" | Fixed in `3d244da`: they stay as the recipe writes them |
| 5 | The recipe check missed some amounts that can't be said, such as "1/2 T sugar" | Fixed in `f10a2b0` |
| 6 | The changelog's new entries have no pull request number | Skipped here: there is no number until the pull request is opened. Row 008.15 now adds it |
| 7 | Row 008.8 of this plan named a test file that doesn't hold its tests | Fixed in this plan |
