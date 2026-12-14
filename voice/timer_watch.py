"""Waits for the timer's end, then announces it (decision 025). No Pipecat: the pipeline runs it."""

import asyncio
from collections.abc import Awaitable, Callable


async def announce_at_end(
    ends_ns: int,
    clock_ns: Callable[[], int],
    announce: Callable[[], Awaitable[None]],
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> None:
    """Sleeps until `ends_ns` on `clock_ns`, then calls `announce` once. A sleep may wake a little
    early, so it waits again until the end has truly passed: the session reports an end only
    then. Cancelled first, as when the page closes, it announces nothing."""
    while (left_ns := ends_ns - clock_ns()) > 0:
        await sleep(left_ns / 1e9)
    await announce()
