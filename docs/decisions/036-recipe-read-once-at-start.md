# 036. The recipe is read once, before the session starts

Date: 2026-12-28

## Status

Accepted

## Context

A meal can take hours. Mealie, or the network between it and the assistant, can stop during that time.

## Decision

The start command reads the whole recipe from Mealie and gives it to the voice agent, which never connects to Mealie; with
no link, the built-in recipe starts.

## Why

| Driver | What it means for this decision |
|---|---|
| A meal isn't interrupted | Once the session starts, a fault in Mealie or the network can't stop it |
| Problems show before cooking | An expired link, or a Mealie that is off, is reported in the terminal, and nothing is started |
| The agent stays closed | It still makes no outside connection during a session, and it never holds the link |
| It works without Mealie | A new person can try the assistant with the built-in recipe ([decision 007](007-one-recipe-built-in.md)) |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Changing recipe | The assistant is stopped and started again |
| Later edits | A change made in Mealie during a session is read only at the next start |

## Options rejected

| Option | Why it lost |
|---|---|
| Reading each step from Mealie when it is needed | A fault would stop a meal halfway |
| The agent reads the recipe when the cook presses **Start** | A bad link would show only on the page, after the assistant had started |
| Keeping a copy for the next start | A second place where recipes live, which can go out of date |

## Revisit when

- A cook can choose or change the recipe on the page.
