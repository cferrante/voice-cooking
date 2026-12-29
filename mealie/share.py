"""A recipe read, once, from the link that Mealie's Share gives (decisions 035 and 036). The link says
where Mealie is and which share it is; Mealie's API gives the recipe, with no login."""

import http.client
import ipaddress
import json
import queue
import re
import ssl
import threading
import urllib.error
import urllib.request
from collections.abc import Callable
from http.client import HTTPMessage
from typing import IO
from urllib.parse import urlsplit

from cooking.recipe import Recipe
from mealie.reply import NoSteps, NotARecipe, recipe_from

# For the whole reply, however slowly it comes. Criterion 20 of step 008 allows 10 seconds in all, and
# starting the program takes some of them.
LIMIT_S = 8.0
LIMIT_BYTES = 5_000_000

_HOST = re.compile(r"[\w.:-]+")
_PAGE = re.compile(r"/g/[^/]+/(?P<rest>.+)")
_SHARED = "shared/r/"
_ID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.IGNORECASE)
_PORTS = {"http": 80, "https": 443}


class _Unknown(Exception):
    """Mealie has no such share: the link has expired, or never existed."""


class CannotRead(Exception):
    """Why the recipe couldn't be read, in words for the cook. It never holds the link."""


def read(link: str, limit_s: float = LIMIT_S, limit_bytes: int = LIMIT_BYTES) -> Recipe:
    return read_as(recipe_from, link, limit_s, limit_bytes)


def read_as[T](
    turn_into: Callable[[object], T], link: str, limit_s: float = LIMIT_S, limit_bytes: int = LIMIT_BYTES
) -> T:
    """What `turn_into` makes of Mealie's reply for the link."""
    address, host, share_id = _parts(link)
    not_mealie = CannotRead(f"{address} answered, but not as Mealie does. Check the address in the link.")
    try:
        reply = _within(limit_s, f"{address}/api/recipes/shared/{share_id}", _is_this_computer(host), limit_bytes)
        return turn_into(json.loads(reply))
    except NoSteps:
        raise CannotRead("The recipe has no steps, so there is nothing to follow.") from None
    except _Unknown:
        raise CannotRead(
            "Mealie doesn't know this link. It may have expired: share the recipe again, and use the new link."
        ) from None
    except NotARecipe, ValueError, RecursionError, http.client.HTTPException:
        raise not_mealie from None
    except OSError as fault:
        raise CannotRead(_no_answer(fault, address, host, limit_s)) from None


def _parts(link: str) -> tuple[str, str, str]:
    """Mealie's address, its host, and the ID of the share."""
    not_a_link = CannotRead(
        "That isn't a link to a shared recipe. Open the recipe in Mealie, choose Share, and copy the link it makes."
    )
    try:
        parts = urlsplit(link.strip())
        host, port = parts.hostname or "", parts.port
    except ValueError:
        raise not_a_link from None
    page = _PAGE.fullmatch(parts.path)
    if parts.scheme not in _PORTS or parts.username is not None or not _HOST.fullmatch(host) or not page:
        raise not_a_link
    share_id = page["rest"].removeprefix(_SHARED).rstrip("/")
    if page["rest"].startswith(_SHARED) and _ID.fullmatch(share_id):
        name = f"[{host}]" if ":" in host else host
        return f"{parts.scheme}://{name}" + (f":{port}" if port is not None else ""), host, share_id
    if page["rest"].startswith(_SHARED) or _SHARED.startswith(page["rest"]):
        raise CannotRead("The link is incomplete. Copy the whole link from Mealie again.")
    raise not_a_link


def _within(limit_s: float, url: str, direct: bool, limit_bytes: int) -> bytes:
    """`_ask`, given up after `limit_s`. A socket's own time limit starts again with each byte, so a
    slow reply could outlast it; a thread that is left behind can't hold up the start."""
    done: queue.SimpleQueue[bytes | Exception] = queue.SimpleQueue()

    def work() -> None:
        try:
            done.put(_ask(url, direct, limit_bytes, limit_s))
        except Exception as fault:
            done.put(fault)

    threading.Thread(target=work, daemon=True).start()
    try:
        result = done.get(timeout=limit_s)
    except queue.Empty:
        raise TimeoutError from None
    if isinstance(result, Exception):
        raise result
    return result


def _ask(url: str, direct: bool, limit_bytes: int, limit_s: float) -> bytes:
    """One request that only reads. `direct` leaves out a proxy that the system is set to use."""
    proxy = urllib.request.ProxyHandler({} if direct else None)
    opener = urllib.request.build_opener(proxy, _SameServerOnly)
    try:
        with opener.open(url, timeout=limit_s) as reply:
            body: bytes = reply.read(limit_bytes + 1)
    except urllib.error.HTTPError as fault:
        with fault:
            if fault.code == 404 and _says_unknown(fault.read(limit_bytes)):
                raise _Unknown from None
        raise NotARecipe(f"status {fault.code}") from None
    except UnicodeError:
        raise OSError("not a name that an address can have") from None
    if len(body) > limit_bytes:
        raise NotARecipe("the reply is too large")
    return body


class _SameServerOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self, req: urllib.request.Request, fp: IO[bytes], code: int, msg: str, headers: HTTPMessage, newurl: str
    ) -> urllib.request.Request | None:
        if not _same_server(req.full_url, newurl):
            return None  # the redirect itself is then the fault
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _same_server(asked: str, sent_to: str) -> bool:
    """Whether a redirect stays on the server asked, or only moves it from http to https."""
    before, after = (
        (p.scheme, p.hostname, p.port or _PORTS.get(p.scheme)) for p in (urlsplit(asked), urlsplit(sent_to))
    )
    return after == before or (before[0] == "http" and before[2] == 80 and after == ("https", before[1], 443))


def _says_unknown(body: bytes) -> bool:
    """Whether a 404 is Mealie's own for a share it doesn't have, not another server's."""
    try:
        return bool(json.loads(body)["detail"]["message"] == "Token Not Found")
    except ValueError, TypeError, LookupError, RecursionError:
        return False


def _no_answer(fault: OSError, address: str, host: str, limit_s: float) -> str:
    cause = fault.reason if isinstance(fault, urllib.error.URLError) else fault
    if isinstance(cause, ssl.SSLCertVerificationError):
        return f"The certificate of {address} isn't trusted by this computer, so the recipe wasn't read."
    if isinstance(cause, TimeoutError):
        return f"{address} didn't give the recipe within {limit_s:g} seconds. Check that Mealie is running."
    here = " A link with this address works only on the computer that runs Mealie." if _is_this_computer(host) else ""
    return f"Nothing answered at {address}. Check that Mealie is running.{here}"


def _is_this_computer(host: str) -> bool:
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False
