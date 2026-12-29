"""The words of a text that may hold Markdown or HTML, as Mealie's steps and lines can: its symbols
would be read aloud. A small reader for what recipes use, not a whole Markdown parser."""

import re
from collections.abc import Iterable
from html.parser import HTMLParser

_NOT_WORDS = ("script", "style")
_BLOCKS = frozenset(
    "address article blockquote br div dd dl dt h1 h2 h3 h4 h5 h6 hr li ol p section table td th tr ul".split()
)

_RULE = re.compile(r"(?:[-*_]\s*){3,}$")  # a line across the page: "---"
_HEADING = re.compile(r"#{1,6}\s+(.*?)\s*#*$")
_ITEM = re.compile(r"(?:>\s?|[-*+]\s+|[0-9]{1,2}[.)]\s+)+")  # a quote, or an item of a list

_LINK = re.compile(r"(?P<image>!)?\[(?P<text>[^\[\]]*)\]\([^()\s]*(?:\s+\"[^\"]*\")?\)")
_ADDRESS = re.compile(r"\(?\bhttps?://[^\s)]+\)?")
_ESCAPED = re.compile(r"\\([\\`*_{}\[\]()#+\-.!>~])")
# A mark that touches a word on one side only: "*gently*" and "salt*", but not "2 * 8", "9*13" or "a_b".
_MARK = re.compile(r"\*\*+|~~|(?<!\w)[*_`]+(?=\S)|(?<=\S)[*_`]+(?!\w)")


class _Text(HTMLParser):
    """HTML's text, with a blank line where a block starts or ends."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skipping = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._skipping += tag in _NOT_WORDS
        self.parts.append("\n\n" if tag in _BLOCKS else "")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.parts.append("\n\n" if tag in _BLOCKS else "")

    def handle_endtag(self, tag: str) -> None:
        self._skipping -= tag in _NOT_WORDS and self._skipping > 0
        self.parts.append("\n\n" if tag in _BLOCKS else "")

    def handle_data(self, data: str) -> None:
        if not self._skipping:
            self.parts.append(data)


def words(text: str) -> str:
    """`text` on one line with no Markdown or HTML. Lines, list items and headings that end with no
    stop get one, so the voice pauses between them."""
    page = _Text()
    page.feed(text)
    page.close()
    blocks = [""]
    for line in map(str.strip, "".join(page.parts).splitlines()):
        if not line or _RULE.match(line):
            blocks.append("")
        elif heading := _HEADING.match(line):
            blocks += [heading[1], ""]
        elif item := _ITEM.match(line):
            blocks.append(line[item.end() :])
        else:  # a line that goes on with the sentence before it
            blocks[-1] += f" {line}"
    return joined(map(_plain, blocks))


def joined(parts: Iterable[str]) -> str:
    """The parts that hold words, one after the other, with a stop between them."""
    whole = ""
    for part in filter(None, parts):
        stop = "" if not whole or whole.rstrip("\"'”’)")[-1:] in tuple(".!?:;,…") else "."
        whole = f"{whole}{stop} {part}" if whole else part
    return whole


def _plain(block: str) -> str:
    block = _LINK.sub(lambda link: "" if link["image"] else link["text"], block)
    block = _ADDRESS.sub("", block)
    plain = " ".join(_MARK.sub("", _ESCAPED.sub(r"\1", block)).split())
    return "".join(filter(str.isprintable, plain))  # no control characters, which could drive a terminal
