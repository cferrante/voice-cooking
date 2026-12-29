"""A recipe read from the link that Mealie's Share gives: AC 1, 18, 20 and 21 of step 008 (decision 035)."""

import json
import ssl
import time
import urllib.error
from collections.abc import Callable, Iterator

import pytest

from cooking.recipe import Ingredient
from mealie import share
from mealie.share import CannotRead, read
from tests.mealie_server import OTHER_ID, PORRIDGE, SHARE_ID, UNKNOWN, Handler, Server, mealie_server


@pytest.fixture
def mealie() -> Iterator[Server]:
    with mealie_server() as server:
        yield server


def refused(link: str, limit_s: float = 5, limit_bytes: int = share.LIMIT_BYTES) -> str:
    with pytest.raises(CannotRead) as fault:
        read(link, limit_s, limit_bytes)
    assert SHARE_ID not in str(fault.value)  # AC 18: a message can be passed on without the link
    return str(fault.value)


def raises(fault: Exception) -> Callable[..., bytes]:
    def ask(*_: object) -> bytes:
        raise fault

    return ask


def no_request(*_: object) -> bytes:
    raise AssertionError("a request was sent")


def test_a_shared_link_gives_the_recipe(mealie: Server) -> None:  # AC 1
    recipe = read(mealie.link())
    assert recipe.title == "Porridge"
    assert recipe.ingredients == (Ingredient("¹/₂ cup oats", name="oats"), Ingredient("1 cup milk"))
    assert recipe.steps == ("Mix the oats and the milk.", "Simmer for 5 minutes.")
    assert mealie.asked == [f"/api/recipes/shared/{SHARE_ID}"]  # one request, that only reads


@pytest.mark.parametrize("change", ["{}/", "  {}\n", "{}?x=1", "{}#top"])
def test_a_link_with_a_little_extra_still_works(mealie: Server, change: str) -> None:  # AC 1
    assert read(change.format(mealie.link())).title == "Porridge"


@pytest.mark.parametrize(
    "text",
    [
        "",
        "porridge",
        "localhost:9925/g/home/shared/r/" + SHARE_ID,
        "ftp://localhost/g/home/shared/r/" + SHARE_ID,
        "file:///g/home/shared/r/" + SHARE_ID,
        "http:///g/home/shared/r/" + SHARE_ID,
        "http://localhost:99999/g/home/shared/r/" + SHARE_ID,
        "http://[::1/g/home/shared/r/" + SHARE_ID,
        "http://someone@localhost/g/home/shared/r/" + SHARE_ID,
        "http://a b/g/home/shared/r/" + SHARE_ID,
        "http://localhost:9925/",
        "http://localhost:9925/g/home/r/porridge",
        "http://localhost:9925/other/shared/r/" + SHARE_ID,
    ],
)
def test_text_that_isnt_a_shared_link_says_how_to_make_one(  # AC 20
    text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(share, "_ask", no_request)
    message = refused(text)
    assert "isn't a link to a shared recipe" in message and "Share" in message


@pytest.mark.parametrize("kept", ["/g/home/sha", "/g/home/shared", "/g/home/shared/r", "/g/home/shared/r/"])
def test_a_link_cut_short_is_incomplete(kept: str, monkeypatch: pytest.MonkeyPatch) -> None:  # AC 21
    monkeypatch.setattr(share, "_ask", no_request)
    assert "incomplete" in refused("http://localhost:9925" + kept)
    for size in (1, 8, 35):
        assert "incomplete" in refused(f"http://localhost:9925/g/home/shared/r/{SHARE_ID[:size]}")


def test_an_unknown_or_expired_link_says_to_share_again(mealie: Server) -> None:  # AC 21
    message = refused(mealie.link(OTHER_ID))
    assert "may have expired" in message and "again" in message


def test_a_recipe_with_no_steps_is_refused(mealie: Server) -> None:  # AC 21
    mealie.answer = lambda h: h.reply(200, json.dumps(PORRIDGE | {"recipeInstructions": []}))
    assert "no steps" in refused(mealie.link())


@pytest.mark.parametrize(
    "answer",
    [
        lambda h: h.reply(200, "<html>Hello</html>"),
        lambda h: h.reply(200, "{}"),
        lambda h: h.reply(200, "[" * 100_000),
        lambda h: h.reply(404, "<html>Not found</html>"),
        lambda h: h.reply(404, '{"detail": "Not Found"}'),
        lambda h: h.reply(404, "[]"),
        lambda h: h.reply(401, json.dumps(UNKNOWN)),
        lambda h: h.reply(500, "Oops"),
        lambda h: h.wfile.write(b"SSH-2.0-OpenSSH\r\n"),
    ],
)
def test_another_server_is_named(mealie: Server, answer: Callable[[Handler], None]) -> None:  # AC 20
    mealie.answer = answer
    message = refused(mealie.link())
    assert mealie.address in message and "not as Mealie does" in message


def test_nothing_at_the_address_is_named() -> None:  # AC 20
    with mealie_server() as gone:
        link, address = gone.link(), gone.address
    message = refused(link)
    assert f"Nothing answered at {address}" in message
    assert "works only on the computer that runs Mealie" in message


def test_an_address_that_cant_exist_didnt_answer() -> None:  # AC 20
    assert "Nothing answered at http://a..b." in refused(f"http://a..b/g/home/shared/r/{SHARE_ID}")


def test_an_address_elsewhere_isnt_told_that_it_works_only_here(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 20
    monkeypatch.setattr(share, "_ask", raises(OSError("no such host")))
    message = refused(f"https://mealie.example/g/home/shared/r/{SHARE_ID}")
    assert "Nothing answered at https://mealie.example." in message and "works only on" not in message


def test_a_certificate_that_isnt_trusted_is_named(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 20
    monkeypatch.setattr(share, "_ask", raises(urllib.error.URLError(ssl.SSLCertVerificationError("self-signed"))))
    assert "certificate" in refused(f"https://mealie.example/g/home/shared/r/{SHARE_ID}")


def never_answers(h: Handler) -> None:
    h.server.stopping.wait()


def never_ends(h: Handler) -> None:
    h.send_response(200)
    h.end_headers()
    while not h.server.stopping.wait(0.02):
        h.wfile.write(b" ")


def headers_never_end(h: Handler) -> None:
    h.wfile.write(b"HTTP/1.0 200 OK\r\nX-Slow: ")
    while not h.server.stopping.wait(0.02):
        h.wfile.write(b"a")


def error_never_ends(h: Handler) -> None:
    h.send_response(404)
    h.end_headers()
    while not h.server.stopping.wait(0.02):
        h.wfile.write(b" ")


@pytest.mark.parametrize("answer", [never_answers, never_ends, headers_never_end, error_never_ends])
def test_the_whole_reply_has_a_time_limit(mealie: Server, answer: Callable[[Handler], None]) -> None:  # AC 20
    mealie.answer = answer
    started = time.monotonic()
    assert "0.3 seconds" in refused(mealie.link(), limit_s=0.3)
    assert time.monotonic() - started < 2


def test_the_limit_leaves_time_to_start_and_say_so_within_ten_seconds() -> None:  # AC 20
    assert share.LIMIT_S == 8


def test_a_reply_that_is_too_large_is_refused(mealie: Server) -> None:  # AC 20
    size = len(json.dumps(PORRIDGE).encode())
    assert read(mealie.link(), limit_bytes=size).title == "Porridge"
    assert "not as Mealie does" in refused(mealie.link(), limit_bytes=size - 1)


def test_a_redirect_to_another_server_isnt_followed(mealie: Server) -> None:  # AC 20
    with mealie_server() as other:
        mealie.answer = lambda h: h.reply(302, "", Location=other.address + h.path)
        assert mealie.address in refused(mealie.link())
        assert other.asked == []


def test_a_redirect_on_the_same_server_is_followed(mealie: Server) -> None:  # AC 20
    def answer(h: Handler) -> None:
        if h.path.startswith("/moved"):
            h.reply(200, json.dumps(PORRIDGE))
        else:
            h.reply(301, "", Location="/moved" + h.path)

    mealie.answer = answer
    assert read(mealie.link()).title == "Porridge"


@pytest.mark.parametrize(
    ("asked", "sent_to", "same"),
    [
        ("http://mealie.example/x", "https://mealie.example/x", True),  # a move to a safe connection
        ("https://mealie.example/x", "http://mealie.example/x", False),
        ("http://mealie.example/x", "https://other.example/x", False),
        ("http://mealie.example:9925/x", "https://mealie.example/x", False),
        ("http://mealie.example/x", "http://MEALIE.example:80/y", True),
        ("http://mealie.example/x", "file:///etc/hosts", False),
    ],
)
def test_which_redirects_stay_on_the_server(asked: str, sent_to: str, same: bool) -> None:  # AC 20
    assert share._same_server(asked, sent_to) is same


@pytest.fixture
def proxy(monkeypatch: pytest.MonkeyPatch) -> Iterator[Server]:
    with mealie_server() as server:
        server.answer = lambda h: h.reply(200, json.dumps(PORRIDGE | {"name": "By proxy"}))
        monkeypatch.setenv("http_proxy", server.address)
        for name in ("no_proxy", "NO_PROXY"):
            monkeypatch.delenv(name, raising=False)
        yield server


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1"])
def test_a_proxy_setting_isnt_used_for_this_computer(mealie: Server, proxy: Server, host: str) -> None:  # AC 1
    assert read(mealie.link().replace("localhost", host)).title == "Porridge"
    assert proxy.asked == []


def test_a_proxy_setting_is_used_for_another_computer(proxy: Server) -> None:  # AC 1
    assert read(f"http://mealie.example/g/home/shared/r/{SHARE_ID}").title == "By proxy"
    assert proxy.asked == [f"http://mealie.example/api/recipes/shared/{SHARE_ID}"]
