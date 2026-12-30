# Spoken amounts

How the assistant says the amounts in a recipe. Only what is spoken changes: the page and
[the turn log](turn-log.md) show the recipe's own text. Why it works this way, and why an amount is never rounded, is in
[decision 040](decisions/040-amounts-spoken-in-words.md).

The rules match kinds of amount, so any number works where an example has one. Whole numbers stay as digits here: the
voice reads "2" as "two".

## Amounts

| Kind | Written | Heard |
|---|---|---|
| Fraction before a unit | 1/4 teaspoon | one quarter of a teaspoon |
| A half | ½ cup | half a cup |
| Small raised and lowered digits | ³/₄ cup | three quarters of a cup |
| Fraction with no unit | 2/3 full | two thirds full |
| Fraction after "the" or "remaining" | the remaining 1/2 cup | the remaining half cup |
| Fraction of an inch | 1/2-inch pieces | half-inch pieces |
| Whole number and fraction | 1 ½ pounds | 1 and a half pounds |
| Decimal equal to a half, a quarter, three quarters or an eighth | 0.5 teaspoon | half a teaspoon |
| Range | 2-3 minutes | 2 to 3 minutes |
| Range with a fraction | 1/2-1 cup | half to 1 cup |

Fractions can be halves, thirds, quarters, fifths, sixths, eighths, tenths or sixteenths, with a number up to nine on top.

## Short units

A short unit is said in full after a number, in capitals or not, and with or without an "s" or a point.

| Unit | Written | Heard |
|---|---|---|
| `tsp` | 2 tsp salt | 2 teaspoons salt |
| `tbsp` | 2 tbsp oil | 2 tablespoons oil |
| `tbs` | 2 tbs oil | 2 tablespoons oil |
| `lb` | 1/2 lb beef | half a pound beef |
| `fl oz` | 8 fl oz milk | 8 fluid ounces milk |
| `oz` | 8 oz cheese | 8 ounces cheese |
| `g` | 200g flour | 200 grams flour |
| `kg` | 2 kg potatoes | 2 kilograms potatoes |
| `ml` | 500 ml water | 500 milliliters water |
| `cl` | 2 cl rum | 2 centiliters rum |
| `dl` | 2 dl milk | 2 deciliters milk |
| `l` | 1 l stock | 1 liter stock |
| `pt` | 2 pt milk | 2 pints milk |
| `qt` | 2 qt stock | 2 quarts stock |
| `pkg` | 1 pkg yeast | 1 package yeast |
| `sec` | 30 sec | 30 seconds |
| `min` | 2-3 min | 2 to 3 minutes |
| `hr` | 1/2 hr | half an hour |
| `cm` | 2 cm thick | 2 centimeters thick |

Before a word such as "can" or "package", the unit is a size and stays singular: "1 (15 oz) can" is "1 (15 ounce) can".

## Left as written

The voice gets these as the recipe writes them.

| Kind | Written | Why |
|---|---|---|
| Other decimals | 0.33 cup | It isn't equal to one third, and an amount is never rounded |
| Temperatures | 350°F | The voice already says "350 degrees F" |
| Sizes | 12-inch skillet | The voice already says it right |
| Words with a second meaning | Put 1 in the pan | "in", "c" and "T" aren't always units |
| Sevenths, ninths, and more than nine on top | 11/16 inch | No rule yet: the voice says "eleven slash sixteen" |
| Ranges of temperatures with two degree signs | 350°F-375°F | No rule yet |
| No space before the next letter | 1/2in piece | A known limit: the unit isn't one the rules know, and "halfin" would be no word |
| Prices | 1 pound chicken ($2.57) | A known limit: the voice says "dollar two point five seven". Some websites put a price on every ingredient |
| Amounts in two units | 100 grams/3½ ounces feta | A known limit: the voice says "100 grams slash three a half ounces", and the same for "100g/3½oz". British websites may write amounts this way |

## Adding one

1. Add a row to a table on this page, with what is written and what a person would say.
2. Run `make py-check`. It fails, because the tests compare each row with what the program says.
3. Change `cooking/aloud.py` until it passes. A short unit is one line in `SHORT_UNITS`. A new kind of amount also needs
   its own cases in `tests/test_aloud.py`.
