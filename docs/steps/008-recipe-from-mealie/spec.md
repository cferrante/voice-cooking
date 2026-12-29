# Step 008: a recipe from Mealie

## Status

Approved

## Outcome

A cook shares one of their own recipes in Mealie, starts the assistant with that link, and cooks the recipe by voice. A
question about the quantity of any of its ingredients is heard, and answered with the recipe's own line.

## Scope

| Part | What it does |
|---|---|
| Choosing the recipe | The cook makes a link with Mealie's **Share**, and `./cook "<link>"` starts the assistant with that recipe. `./cook` alone starts it with the built-in eggs, as today |
| Reading it | The start command reads the recipe once and changes nothing in Mealie. No login or token is needed. If Mealie stops later, the session goes on |
| Text mode | `python -m cooking --recipe "<link>"` uses the same recipe in the same way |
| Finding an ingredient | The cook's word is looked for in the ingredient lines, because an imported recipe can hold only lines of text. Where Mealie does hold an ingredient's name, an exact match with the name comes first |
| Several matches | "How much onion?" reads out every line that matches, and never picks one |
| More ways to ask | "How many", and the endings "do I use", "do I add" and "do I put in". |
| Saying where the amount comes from | The reply becomes "The ingredient list says: 2 tablespoons cornstarch.", because a step may use only part of it |
| Speaking amounts | "1 ½", "0.5" and "1/3" are spoken as a person says them. The page shows the recipe's own text |
| Speaking the first word | Each sentence is spoken with its first sound: "Spread the butter", not "bread the butter" |
| Hearing ingredients | The recipe's ingredient names go to the speech model as a hint, so that "butter" isn't heard as "better" |
| Turn log | Each line names the recipe |
| Scripted run | One command holds a fixed conversation with known right answers, and prints the counts for [the results](../../results.md) |
| Recipe check | One command takes shared links and prints counts for each recipe: steps, ingredients, ingredients whose question gets their own line back, amounts it can't say, and steps with a time that the timer can't use |
| Connecting Mealie | A new page, `docs/mealie.md`, linked from the README, takes a person from no Mealie to cooking one of its recipes. It links Mealie's own install guide, names the version tested, and says at the top what that install needs. Then it covers importing a recipe, sharing it, starting the assistant with the link, and what to do when that fails. A person who already has Mealie can start at the sharing |
| Documents | The README, [using the assistant](../../using.md) and [the turn log](../../turn-log.md) say how to choose a recipe, and what changed in the replies and the log |

## Out of scope

| Left out | Taken up in |
|---|---|
| Several named timers, and the ingredients on the screen | M2: the next step |
| Choosing from a list of the cook's recipes, on the page or by voice | M2: a later step. It needs a login to Mealie, which this step avoids |
| Importing from a web address inside the assistant | M2: a later step. Until then, Mealie's own page imports |
| Working out how much of an ingredient the current step uses | Not planned here: the cook can say "repeat" |
| Times the timer rules miss ("five minutes"), and a second time in one step | M3: the test set shows which matter |
| Splitting a long step | M3: the same |
| Questions in the cook's own words, beyond the forms above | M3 |
| Installing Mealie with `./cook`, or a copy of its install steps here | Not planned: the assistant needs only a link, and a copy would go out of date |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | A private recipe in Mealie, and a link to it made with **Share** | `./cook "<link>"` is run, and **Start** is pressed | The assistant speaks the recipe's title and step 1 |
| 2 | No link | `./cook` is run | It starts with the built-in eggs, and sends no request to Mealie |
| 3 | The eggs recipe, typed into Mealie line by line | The same commands and questions are given to it and to the built-in one | Every step and every reply is the same |
| 4 | A session with a recipe from Mealie | Mealie is stopped | Every command and question still works |
| 5 | A recipe with plain ingredient lines only | "How much olive oil?" | "The ingredient list says: 2 tablespoons olive oil." |
| 6 | A recipe whose ingredients have names in Mealie, "garlic" among them, and another line that mentions garlic | "How much garlic?" | Only the line named "garlic" |
| 7 | Lines with "dried minced onion" and "green onions" | "How much onion?" | Both lines, in the recipe's order |
| 8 | A line with no amount, "salt and pepper to taste" | "How much salt?" | The line as it is, never "0" or "zero" |
| 9 | A listed ingredient | It is asked for with "how much" or "how many", alone or ending in "do I need", "do I use", "do I add" or "do I put in" | The recipe's line, each time |
| 10 | An ingredient that isn't listed, or only part of a word ("butt") | "How much" of it is asked | "I didn't find that ingredient." |
| 11 | A reply that holds a kind of amount or a short unit listed in [spoken amounts](../../spoken-amounts.md) | It is spoken | The cook hears the words a person would say: for "0.5 tsp", "half a teaspoon". No amount is rounded. The page and the log keep the recipe's text |
| 12 | Steps with Markdown, a link, a section heading, or no text | They are spoken and shown | The words without the symbols. A heading is said before its first step. An empty step isn't counted |
| 13 | A recording of 20 spoken questions, with no added noise and at three noise levels | It is turned into text with and without the hint | With the hint, at least as many lines are right at every level |
| 14 | Ten minutes of background speech, and no cook | It is played with and without the hint | The hint adds no reply |
| 15 | A hint of 30 ingredients | The recording is turned into text | At least as many lines are right as with no hint, and the [median](../../glossary.md#median-and-95th-percentile) time grows by at most 0.2 s |
| 16 | The hint and a larger speech model, `small.en` | The recording is turned into text | The result and the time are recorded. Either result closes the criterion, and the model in use doesn't change |
| 17 | An imported recipe that lists "2 cups hot cooked rice", and the 19 background sentences of [decision 028](../../decisions/028-questions-answered-by-rule-and-wait.md) | They are given to the rules, then "How hot is it outside?" and "Is dinner cooked?", which share a word with that line | At most 5 of the 19 get a reply, as with the built-in recipe, and neither of the two does |
| 18 | A session from a link | The turn log, the agent's log and the files written are searched for the link | It isn't there, so a log can be passed on without giving access to the recipe |
| 19 | The scripted run | It is run twice on one version, then with a rule broken on purpose | The counts are the same twice, then lower |
| 20 | Mealie is off, the address is another server's, or the text isn't a link to a shared recipe | `./cook` is run with it | The message in the table below, within 10 seconds. Nothing is started, and the exit status isn't 0 |
| 21 | The link is incomplete, expired or unknown, or its recipe has no steps | It is run | The same |
| 22 | A recipe with no ingredients | It is run | It starts. "How much" gets "I didn't find that ingredient." |
| 23 | The assistant runs with one recipe | `./cook` is run with another, then with the same one | The message in the table below, and the first session goes on. With the same one, it gives the address, as today |
| 24 | An imported recipe and one person | They read a script aloud and follow the recipe to its last step | Manual check.<br/><br/>Pass: nothing is made up, and the run's row in the results is no worse than the last run of the same kind |
| 25 | A computer with no Mealie, and someone who has seen only the README and the pages it links | They follow `docs/mealie.md` from the top | Manual check.<br/><br/>Pass: they hear step 1 of a recipe they imported, with no help and no step missing. Anything that stopped them is fixed in the page. If nobody is free before the merge, a language model that is given only the README and this goal follows the steps instead. It can find a missing step but can't judge the voice, so the README then says that no person has tried it |
| 26 | At least five recipes, imported from five different websites or more, and a link to each | The recipe check is run on them | They all load with every step and ingredient that Mealie shows, and no reply gives an amount, a time or a step that the recipe doesn't. Every other fault is counted in the results, for M3 to take up |
| 27 | A sentence that starts with "Spray", "Spread", "Sprinkle", "Stir", "Slice", "Bake" or "Step" | It is said in the assistant's voice, and the speech model hears it | The first word is right, with its first sound |

## When it goes wrong

When a recipe can't be read, the terminal shows why, and the assistant doesn't start.

| Case | What the person sees or hears | Criterion |
|---|---|---|
| Mealie is off, or the address is wrong | "Nothing answered" at that address. For a `localhost` address, the message adds that the link works only on the computer that runs Mealie | 20 |
| The address belongs to another server | The server answered, but not as Mealie does | 20 |
| The computer doesn't trust the server's certificate, for example one made at home | The certificate isn't trusted, so the recipe wasn't read | 20 |
| The text isn't a link to a shared recipe: a name, or the recipe's own page | The text isn't such a link, and how to make one in Mealie | 20 |
| The link was cut short when it was copied | The link is incomplete, and the person should copy the whole link again | 21 |
| The link has expired, or never existed | Mealie doesn't know the link. The link may have expired, so the person should share the recipe again. Mealie gives one answer for both cases | 21 |
| The recipe has no steps | The recipe has no steps, so there is nothing to follow | 21 |
| The assistant already runs with another recipe | The name of the recipe in use, and to run `./cook stop` first | 23 |
| Mealie stops during a session | Nothing: the assistant read the recipe at the start | 4 |
| The recipe is changed in Mealie during a session | Nothing: the assistant reads the change at the next start | None: a known limit |
| An ingredient is still misheard | The page shows what was heard, and the assistant gives one of its two replies for a question it can't answer | 10 |

## Constraints

| Constraint | Limit |
|---|---|
| Mealie version | Tried on v3.32.0, 2026-12-28 |
| What an import gives | One import, read that day: all 14 ingredients were a line of text only, with amount 0 and no unit or name. A recipe that was already in Mealie had a name for all 11 |
| Which text is the recipe's line | Mealie's `display` field. `originalText` was empty for the imported recipe |
| Access | A link opens one recipe, to read, for 30 days unless the cook chooses another date. Anyone who has the link and can reach that Mealie can read the recipe |
| New packages | None for reading Mealie: Python's standard library is enough |
| The session core | Still without input or output ([decision 006](../../decisions/006-session-core-without-io.md)): it is given a recipe |
| Matching | Whole words, singular or plural, by fixed rules, and no closest match ([decision 005](../../decisions/005-commands-matched-by-rules.md)) |
| The hint, measured 2026-12-28 | One voice, 20 lines, 14 names in the hint. "Butter" was heard 7 times of 7 at every noise level, against 1 to 6 without it. The median time went from 0.38 s to 0.43 s. At the loudest noise, "garlic" became "butter" once |
| Test data | Recipes written for the tests, in the form that Mealie returns. No website's recipe, no file from Mealie and no person's recording is committed |
| The recipes checked | Only the counts and each website's domain, such as `allrecipes.com`, are recorded, since the text belongs to the websites |
| Checks without Mealie | `make verify` needs no Mealie: the tests answer in its place. The check against a real one is run by hand |
| Download | None for a cook. Criterion 16 needs 486 MB ([decision 010](../../decisions/010-local-speech-in-process.md)), for that trial only |
| Cost | None |

## Decisions

| Decision | Record |
|---|---|
| A recipe comes from a link that the cook shares in Mealie | [035](../../decisions/035-recipe-from-shared-link.md) |
| The recipe is read once, before the session starts | [036](../../decisions/036-recipe-read-once-at-start.md) |
| An ingredient is found by whole words in its line, and every match is read out | [037](../../decisions/037-ingredients-found-in-their-lines.md) |
| Quantity questions are accepted in ten fixed forms. | [038](../../decisions/038-quantity-questions-in-fixed-forms.md) |
| The recipe's ingredients are a hint to the speech model | [039](../../decisions/039-ingredient-names-as-speech-hint.md) |
| Amounts are spoken in words, and never rounded | [040](../../decisions/040-amounts-spoken-in-words.md) |
