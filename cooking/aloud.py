"""A reply as a person says it: "1 ½ cups" is "1 and a half cups", "2-3 minutes" is "2 to 3 minutes",
and "2 tsp" is "2 teaspoons" (decision 040). Only what is spoken changes: the page and the turn log
keep the recipe's text.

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
_ENDS = r"(?![0-9]|[^\W\d_])"  # no letter straight after it: "1/2in" would be "halfin"
_FRACTION = (
    rf"(?:(?P<whole>[0-9]+)(?:\s*-?(?={_SMALL})|\s+and\s+|\s+|-))?(?P<fraction>{_SMALL}|{_PLAIN}){_ENDS}(?![/⁄])"
)
# A decimal that is exactly a half, a quarter, three quarters or an eighth; not a temperature or a percentage.
_DECIMAL = r"(?P<units>[0-9]*)\.(?P<tenths>5|25|75|125)0*(?![0-9]|\.[0-9]|[^\W\d_]|\s*(?:[°%]|degrees|[cf]\b))"
_ALONE = r"(?<![\w.,/⁄$£€])"  # not the end of a longer number, a date or a price

_THE = r"a|an|the|this|that|another|other|remaining|reserved|extra|additional|first|last"
_UNIT = (
    r"cup|tablespoon|teaspoon|pound|fluid ounce|ounce|kilogram|gram|milliliter|millilitre|centiliter|centilitre"
    r"|deciliter|decilitre|liter|litre|pint|quart|gallon|package|stick|pinch|minute|hour"
)
_AMOUNT = re.compile(
    rf"(?P<the>\b(?:{_THE})\s+)?{_ALONE}(?:{_FRACTION}|{_DECIMAL})(?P<rest>)"
    rf"(?:(?P<joined>(?=-[a-z]|\s+(?:inch|centimet)))|\s+(?P<unit>{_UNIT})s?\b)?",
    re.IGNORECASE,
)

_THOUSANDS = r"[0-9]{1,3}(?:,[0-9]{3})+"
_NUMBER = rf"(?:{_THOUSANDS}|[0-9]+(?:\s*-?(?:{_SMALL})|(?:\s+|-){_PLAIN})|{_SMALL}|{_PLAIN}|[0-9]*\.[0-9]+|[0-9]+)"
_RANGE = re.compile(rf"(?<![\w.,/⁄$-])({_NUMBER})\s*[-–—]\s*({_NUMBER})(?![0-9/⁄]|[.,–—-][0-9])")

# docs/spoken-amounts.md lists these and every kind of amount; a test compares the two.
SHORT_UNITS = {
    "tsp": "teaspoon",
    "tbsp": "tablespoon",
    "tbs": "tablespoon",
    "lb": "pound",
    "fl oz": "fluid ounce",
    "oz": "ounce",
    "g": "gram",
    "kg": "kilogram",
    "ml": "milliliter",
    "cl": "centiliter",
    "dl": "deciliter",
    "l": "liter",
    "pt": "pint",
    "qt": "quart",
    "pkg": "package",
    "sec": "second",
    "min": "minute",
    "hr": "hour",
    "cm": "centimeter",
}
_SHORT_UNIT = re.compile(
    rf"(?<![\w.,⁄$])(?<![0-9]/)(?P<number>{_NUMBER})(?P<gap>\s*|-)(?P<short>(?i:{'|'.join(SHORT_UNITS)}))(?i:s?)\b"
    r"(?:\.(?=,|\)|\s+[a-z0-9(]))?"  # the point of "2 tsp. salt", but not one that ends a sentence
    # The unit is a size, said in the singular, before what it measures: "a 14 ounce can".
    r"(?P<size>(?=\)?\s+(?:can|tin|jar|bag|box|bottle|package|packet|carton|container|block|tub)(?:s|es)?\b))?"
)


def aloud(text: str) -> str:
    """`text` with its fractions, decimals, ranges and short units in the words a person says."""
    return _AMOUNT.sub(_amount, _SHORT_UNIT.sub(_in_full, _RANGE.sub(_range, text)))


def _in_full(found: re.Match[str]) -> str:
    number, gap, unit = found["number"], found["gap"] or " ", SHORT_UNITS[found["short"].lower()]
    many = _value(number) > 1 and gap != "-" and found["size"] is None
    return f"{number}{gap}{unit}" + ("s" if many else "")


def _value(number: str) -> Fraction:
    """What a number as written is worth: "1 ½", "1-1/2" and "1.5" are the same."""
    plain = (
        unicodedata.normalize("NFKC", re.sub(rf"(?<=[0-9])(?={_SMALL})", " ", number))
        .replace("⁄", "/")
        .replace(",", "")
    )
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
        article = "an" if unit.lower() in ("ounce", "hour") else "a"
        return f"{words} {article} {unit}" if parts == 2 else f"{words} of {article} {unit}"
    return words
