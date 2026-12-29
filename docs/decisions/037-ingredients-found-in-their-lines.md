# 037. An ingredient is found by whole words in its line, and every match is read out

Date: 2026-12-28

## Status

Accepted

## Context

"How much olive oil?" needs the ingredient's name, but a recipe imported into Mealie may have none. Two recipes from
websites were read on 2026-12-28. One was just as it was imported: each of its 14 ingredients was only a line of text, such
as "2 tablespoons olive oil". The other had been in Mealie longer, and had a name for each of its 11 ingredients.

## Decision

The cook's words are looked for in each ingredient line, as whole words that stand together, singular or plural; an exact
match with a name that Mealie holds comes first, and otherwise every line that matches is read out.

| Point | Decision |
|---|---|
| Which text | Mealie's `display` field, which held the full line in both recipes read. `originalText` was empty for the imported one |
| Several lines match | All are read out, in the recipe's order. If a recipe lists both "2 tablespoons dried minced onion" and "2 green onions, sliced", "How much onion?" gets both |
| The reply's wording | "The ingredient list says: 2 tablespoons cornstarch.", in place of "The recipe says", for every recipe |
| Which words mark other questions as meant for the assistant ([decision 028](028-questions-answered-by-rule-and-wait.md)) | Only a name that Mealie holds, or one word of the line: the last one before the first comma that can name an ingredient. In "2 cups hot cooked rice" and "2 cups rice, cooked", "rice" counts, but "hot" and "cooked" don't |

Updated 2026-12-29: details of the lookup.

| Detail | Why |
|---|---|
| Words that only give an amount or join others, such as "cup", "to taste" and "optional", never name an ingredient | "How much cup?" would read out a line, and "How does it taste?" would get a reply |
| How an ingredient is prepared, after a comma, doesn't mark a question as meant for the assistant. At first it did | With "2 cups rice, cooked", "Is dinner cooked?" got a reply |
| A short fixed list of describing words, such as "boneless" and "large", doesn't either | In "skinless, boneless chicken thighs", the ingredient comes after the comma. A describing word that isn't in the list, before a comma, can be taken for the ingredient; "How much" questions aren't affected |
| Accents are ignored, in the question and in the line | Speech-to-text may write "jalapeno" where the recipe has "jalapeño" |

## Why

| Driver | What it means for this decision |
|---|---|
| It works on a recipe just as it was imported | After importing it, the cook doesn't have to edit the ingredients or run Mealie's ingredient parser |
| No made-up answers | The reply is always a line of the recipe. Several matches are never narrowed by a guess |
| A step may use part of the amount | One recipe read lists 2 tablespoons of cornstarch and uses 1 in step 2. Naming the ingredient list says which amount this is |
| Background speech stays unanswered | If every word of an ingredient line counted, a recipe with "2 cups hot cooked rice" would make the assistant answer "How hot is it outside?", said to someone else in the room |

### How often background speech would get a reply

Two rules were compared by script on 2026-12-28, with sentences that people in the room might say to each other. None of
them is meant for the assistant, so the best result is no reply.

| Sentences tried | Recipe | Replies if every word of a line counts | Replies with the rule chosen |
|---|---|---|---|
| 6 written to share a word with an ingredient line, such as "How hot is it outside?" | Lines only | 6 of 6 | **1 of 6** |
| The same 6 | With names | 1 of 6 | **0 of 6** |
| The 19 everyday ones of decision 028, such as "How do I look?" | Lines only | 5 of 19 | **5 of 19** |
| The same 19 | With names | 6 of 19 | **5 of 19** |

- The one reply left among the 6 is to "Do you want rice or chips?", because that recipe does list rice.
- The 5 left among the 19 hold the word "I", which decision 028 also takes as a sign that the cook is asking. They get a
  reply whatever the recipe.

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Longer replies | A question can match more than one line: in both recipes read, "chicken" is in two |
| Names the lines don't use | A cook who asks for "stock" where the line says "broth" gets "I didn't find that ingredient." |
| Some real questions without "I" get silence | "Is the chicken done?" does when the line ends in "chicken thighs" |

## Options rejected

| Option | Why it lost |
|---|---|
| Asking the cook to run Mealie's ingredient parser first | A task for every recipe, and the parser can misread a line |
| Having the assistant run that parser | Its result is a guess at the line's meaning, and the line itself is already the answer |
| Reading out only the best match | It has to guess which onion was meant |
| Every word of a line marks a question as meant for the assistant | With "2 cups hot cooked rice" in the recipe, "Is dinner cooked?", said to someone else, would get a reply |

## Revisit when

- Turn logs show cooks asking for listed ingredients by words that their lines don't hold.
- Cooks find that several lines read out are too long to follow.
