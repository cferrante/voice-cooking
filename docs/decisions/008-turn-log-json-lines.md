# 008. The turn log as JSON Lines in one file

Date: 2026-12-12

## Status

Accepted

## Decision

Every turn is appended to a file as one JSON object on its own line; the path is a setting:
the `--log` flag, else the `TURN_LOG` variable, else `./turns.jsonl`, which git ignores. An
empty setting names no file, so it counts as unset and the next one applies.

## Why

| Driver | What it means for this decision |
|---|---|
| The log is the test data | What was heard, the action, the reply and the timings of each turn are what later steps measure against |
| Append-only and readable | One line per turn is safe to append, easy to read with standard tools, and parsed one line at a time |
| No service | A file needs nothing running |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Disk | A few hundred bytes a turn |
| Privacy | The log holds what the cook said; it stays where the assistant runs, and git ignores it |

## Options rejected

| Option | Why it lost |
|---|---|
| SQLite | A database for records that are only appended and read in order |
| The logging module's text lines | Not parseable as records without a second format |
| Standard output | Mixed with the replies the cook reads |

## Revisit when

- Logs need querying across many sessions, or sending to another computer.
