# 043. Timers that end together are announced one after the other

Date: 2026-12-29

## Status

Accepted

## Context

A timer's end stops any reply that is playing, so that the cook hears it on time. With several timers, the reply it
stops could be the announcement of another one, and that end would be lost.

## Decision

A timer's end stops any reply except another timer's announcement: it waits for that one to finish, and is announced
next.

| Point | Decision |
|---|---|
| Order | The order in which they ended. For the same moment, the lower step first |
| A command said over an announcement | It stops the announcement, as today. Any end still waiting is told before the command's reply |
| A timer that ends while someone is speaking | Its announcement waits until they finish, for 5 seconds at most. After a command, it is told before the command's reply |
| A question's reply that is waiting | Any timer's end drops it, as today ([decision 028](028-questions-answered-by-rule-and-wait.md)) |

## Why

| Driver | What it means for this decision |
|---|---|
| No end is lost | A missed end can burn the food, while a late one costs seconds |
| The cook's own words don't cut it off | A timer that ended in the middle of a command was announced for 1 second, then stopped by that command, and its name wasn't heard. Seen when a person tried it, 2026-12-30 |
| Each name is heard whole | An announcement cut in its first second may not have said its name yet |
| Announcements are short | A name takes 1.7 s in Piper's voice, measured 2026-12-29, so waiting costs about 2 s for each timer ahead |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Delay | A timer that ends during another's announcement is told late. The timers' target in [the results](../results.md#targets), within a second, counts from the end of the announcement before it |
| Delay while someone speaks | Up to 5 seconds. The limit is there because a television can sound like speech that never ends |
| Code | The agent has to know whether what is playing is an announcement |

## Options rejected

| Option | Why it lost |
|---|---|
| The newer end stops the older announcement | The first name can be lost |
| One sentence for all: "The step 3 and step 5 timers are done." | Shorter when they end at the same moment, but it doesn't help when one ends while another is being announced, so the wait is needed anyway |
| Say again an announcement that a command has cut short | A cook who cut it short on purpose, to quiet it, would hear it twice |
| A sound in place of words | It doesn't say which timer ended |

## Revisit when

- Announcements become longer, for example by reading out the recipe's sentence.
- A turn log shows three or more timers ending together.
