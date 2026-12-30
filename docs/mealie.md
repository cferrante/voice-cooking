# Cook a recipe from Mealie

[Mealie](https://mealie.io) is a free recipe manager that you run yourself. It can import a recipe from a website. The
assistant then reads that recipe through a link that you make in Mealie.

| You have | Start at |
|---|---|
| No Mealie yet | [Install Mealie](#1-install-mealie) |
| Mealie, and no recipe in it | [Import a recipe](#2-import-a-recipe) |
| A recipe in Mealie | [Share the recipe](#3-share-the-recipe) |

Installing Mealie needs Docker, a program that runs other programs in containers; a download of about 400 MB for Mealie,
besides Docker's own; and some use of a terminal. The other steps need only a browser, and one command.

Steps 2 to 4 were tried with Mealie v3.32.0. Its guide may show a newer version, which hasn't been tried here. Nobody has
followed step 1 from start to finish yet.

## 1. Install Mealie

1. Install Docker, if you don't have it: [Docker Desktop](https://docs.docker.com/desktop/) on a Mac, or
   [Docker Engine](https://docs.docker.com/engine/install/) on Linux. On Linux, also do
   [the steps that let you use it without `sudo`](https://docs.docker.com/engine/install/linux-postinstall/).
2. Check that Docker is running: `docker compose version` prints a version, and `docker ps` prints a line of headings that
   starts with `CONTAINER ID`.
3. Follow Mealie's own guide. [Installing with SQLite](https://mealie.io/documentation/getting-started/installation/sqlite/)
   has the file it needs. Steps 2 and 4 of the
   [installation checklist](https://mealie.io/documentation/getting-started/installation/installation-checklist/) say where
   to put the file, and how to start Mealie. Copy the file as it is: the settings in step 3 of the checklist, such as
   `BASE_URL` and email, aren't needed for this.
4. Open <http://localhost:9925> on the same computer, and log in with the email and password that the checklist gives. They are
   the same for every new Mealie.
5. A first-time setup opens. Under **Account Details**, enter your own email and a new password. The other pages can stay as
   they are: choose **Next** on each.

## 2. Import a recipe

1. In Mealie, choose **Create**, then **Import**.
2. Paste the address of a recipe's page into **Recipe URL**, and choose **Create**. If Mealie finds no recipe on that
   page, try another website.
3. Mealie then opens **Parse ingredients**, which splits each line into an amount, a unit and a food. Review each line it
   shows and correct it, since it often gets some wrong. To skip this, press **Esc**, then choose **Save** on
   the recipe; to do it later, edit the recipe and choose **Parse**. If you once chose **Don't show this again**, the window doesn't open.
4. Read the recipe through. The assistant says only what Mealie holds, so correct anything that is missing or wrong here,
   such as an ingredient line with an amount and no food.

### A step with several times

"Sauté the garlic for 2 to 3 minutes. Simmer for 1 hour." is one step with two times, and the assistant times only the first.
For a timer of its own for each, split the step:

1. Open the recipe in Mealie and choose **Edit**.
2. Open the menu (**⋮**) of that step, and choose **Insert Below**. An empty step appears after it.
3. Move the text that belongs to the second time into the new step.
4. Choose **Save**. If the assistant is already running with this recipe, stop it and start it again.

### If you skip parsing

Parsing isn't required: without it, the assistant looks for your word in the whole ingredient line. With it, "How much
garlic?" gets only the ingredient named garlic, not every line that mentions it.

## 3. Share the recipe

1. Open Mealie on the computer that will run the assistant. The link starts with the address in the browser's address
   bar, so the assistant has to be able to reach that address too.
2. Open the recipe, open its menu (**⋮**) and choose **Share**.
3. Choose **New**. A line with the date on which the link expires appears: 30 days from today, unless you chose another
   date first.
4. Choose the copy icon on that line.

Anyone who has the link and can reach your Mealie can read that recipe until the link expires. The bin icon on the same
line ends it sooner.

## 4. Cook it

If the assistant isn't installed yet, do the first two lines of [Run it](../README.md#run-it). Then, in the
`voice-cooking` folder, with your link between the quotes:

```sh
./cook "http://localhost:9925/g/…/shared/r/…"
```

It prints the recipe's name and an address. Open the address in Chrome or Edge, press **Start** and allow the microphone:
the assistant says the recipe's title and step 1. [What to say](../README.md#what-to-say) comes next.

The assistant reads the recipe once, when it starts, and changes nothing in Mealie. After a correction in Mealie, or to
cook something else, run `./cook stop`, then `./cook` with the link again.

## If it doesn't start

| The terminal says | What to do |
|---|---|
| "Nothing answered at…" | Start Mealie, and check that the link's address opens in a browser on this computer. A link with `localhost` works only on the computer that runs Mealie |
| "…didn't give the recipe within 8 seconds" | Check that Mealie is running, and that this computer can reach it. Then try again |
| "…answered, but not as Mealie does" | The address in the link belongs to another program. Copy the link from Mealie again |
| "…certificate…" | This computer doesn't trust the certificate of your Mealie. Make it trusted here, or open Mealie at an address that starts with `http://` and share the recipe from there |
| "That isn't a link to a shared recipe" | The recipe page's own address doesn't work. Make a link with [Share](#3-share-the-recipe) |
| "The link is incomplete" | Copy the whole link again, and keep the quotes around it |
| "Mealie doesn't know this link" | The link has expired or was deleted. Make a new one |
| "The recipe has no steps" | Add the steps in Mealie, or choose another recipe |
| "already running with…" | Run `./cook stop`, then the command again |

## What to expect from a website's recipe

Websites write recipes in many ways, and some parts don't work yet:

| In the recipe | What happens |
|---|---|
| A price in an ingredient line, such as "($2.57)" | It is read out badly: "dollar two point five seven" |
| An amount in two units, such as "100g/3½oz feta" | The first is said right, and the second badly: "100 grams slash three a half ounces" |
| A time in words, such as "about ten minutes", shortened, such as "25 min", or in two units, such as "1 hour 20 minutes" | "Start the timer" starts none for that step |
| A time such as "1-1/2 hours" or "1 plus 1/2 hours" | "Start the timer" starts none, since it can't be sure of the length |
| Thyme | "How much thyme?" gets no answer, since "thyme" is heard as "time". The page of the recipe in Mealie has the amount |
| Several times in one step | Only the first is timed, and the assistant says so. [Split the step](#a-step-with-several-times) to time each |

[The recipes checked so far](results.md#recipes-checked) show how often this happens. Every kind of amount it can say is
in [spoken amounts](spoken-amounts.md).
