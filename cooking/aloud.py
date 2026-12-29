"""A reply as a person says it: "1 ½ cups" is "1 and a half cups", and "2-3 minutes" is "2 to 3
minutes" (step 008). Only what is spoken changes: the page and the turn log keep the recipe's text.

Whole numbers stay as digits, which a voice reads as words. An amount the rules don't know, such as
"0.33", stays as the recipe writes it, and is never rounded to a fraction."""

import re
import unicodedata
from fractions import Fraction

_PARTS = {2: "half", 3: "third", 4: "quarter", 5: "fifth", 6: "sixth", 8: "eighth", 10: "tenth", 16: "sixteenth"}
_COUNTS = "zero one two three four five six seven eight nine".split()

_RAISED, _LOWERED = "⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉"
# A fraction that can stand right after a whole number, as in "1½" and "1³/₄": one character, or small digits.
_SMALL = rf"[¼-¾⅐-⅞]|[{_RAISED}]+[/⁄][{_LOWERED}]+"
_PLAIN = r"[0-9]+[/⁄][0-9]+"  # "1/2", which needs a space, a hyphen or "and" before it: "11/2" isn't 1 ½
_FRACTION = rf"(?:(?P<whole>[0-9]+)(?:\s*-?(?={_SMALL})|\s+and\s+|\s+|-))?(?P<fraction>{_SMALL}|{_PLAIN})(?![0-9/⁄])"
# A decimal that is exactly a half, a quarter, three quarters or an eighth; not a temperature or a percentage.
_DECIMAL = r"(?P<units>[0-9]*)\.(?P<tenths>5|25|75|125)0*(?![0-9]|\.[0-9]|\s*(?:[°%]|degrees))"
_ALONE = r"(?<![\w.,/⁄$])"  # not the end of a longer number, a date or a price

_THE = r"a|an|the|this|that|another|other|remaining|reserved|extra|additional|first|last"
_UNIT = (
    r"cup|tablespoon|tbsp|teaspoon|tsp|pound|lb|ounce|oz|kilogram|kg|gram|g|milliliter|millilitre|ml|liter|litre|l"
    r"|pint|quart|gallon|stick|pinch|minute|hour"
)
_AMOUNT = re.compile(
    rf"(?P<the>\b(?:{_THE})\s+)?{_ALONE}(?:{_FRACTION}|{_DECIMAL})(?P<rest>)"
    rf"(?:(?P<joined>(?=-[a-z]|\s+(?:inch|cm)))|\s+(?P<unit>{_UNIT})s?\b)?",
    re.IGNORECASE,
)

_NUMBER = rf"(?:[0-9]+(?:\s*-?(?:{_SMALL})|(?:\s+|-){_PLAIN})|{_SMALL}|{_PLAIN}|[0-9]*\.[0-9]+|[0-9]+)"
_RANGE = re.compile(rf"(?<![\w.,/⁄$-])({_NUMBER})\s*[-–—]\s*({_NUMBER})(?![0-9/⁄]|[.,–—-][0-9])")


def aloud(text: str) -> str:
    """`text` with its fractions, decimals and ranges in the words a person says."""
    return _AMOUNT.sub(_amount, _RANGE.sub(_range, text))


def _value(number: str) -> Fraction:
    """What a number as written is worth: "1 ½", "1-1/2" and "1.5" are the same."""
    plain = unicodedata.normalize("NFKC", re.sub(rf"(?<=[0-9])(?={_SMALL})", " ", number)).replace("⁄", "/")
    return sum((_fraction(part) for part in re.split(r"[\s-]+", plain)), Fraction(0))


def _fraction(part: str) -> Fraction:
    over, _, under = part.partition("/")
    return Fraction(over) / (int(under) or 1) if under else Fraction(over)


def _range(found: re.Match[str]) -> str:
    """A range goes up. "1-1/2" doesn't, so it is left to be read as 1 ½; nor does "3-2"."""
    low, high = found[1], found[2]
    return f"{low} to {high}" if _value(low) < _value(high) else found[0]


def _amount(found: re.Match[str]) -> str:
    if found["fraction"]:
        over, _, under = unicodedata.normalize("NFKC", found["fraction"]).replace("⁄", "/").partition("/")
        count, parts = int(over), int(under)
        whole = found["whole"]
    else:
        exact = Fraction(f"0.{found['tenths']}")
        count, parts = exact.numerator, exact.denominator
        whole = found["units"]
    if parts not in _PARTS or not 0 < count < min(parts, len(_COUNTS)):
        return found[0]  # "24/7" is no amount
    before, unit = found["the"] or "", found["unit"]
    name = _PARTS[parts]
    words = name if parts == 2 else f"{_COUNTS[count]} {name}" + ("s" if count > 1 else "")

    if whole and int(whole):
        part = f"a {name}" if count == 1 and parts in (2, 4) else words
        return f"{before}{whole} and {part}" + found.string[found.end("rest") : found.end()]
    if before or found["joined"] is not None:  # "the remaining half cup", "three quarter inch"
        short = {"one quarter": "quarter", "three quarters": "three quarter"}.get(words, words)
        return f"{before}{short}" + (f" {unit}" if unit else "")
    if unit:
        article = "an" if unit.lower() in ("ounce", "oz", "hour") else "a"
        return f"{words} {article} {unit}" if parts == 2 else f"{words} of {article} {unit}"
    return words
