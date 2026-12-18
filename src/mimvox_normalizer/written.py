"""How numbers are written in a text: Roman digits, signs of money, letters after the digits of an ordinal."""

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .language import Language

SIGNS = "$€₴£¥"
ROMAN_VALUES = {"I": 1, "V": 5, "X": 10}


def from_roman(digits: str) -> int:
    values = [ROMAN_VALUES[d] for d in digits]
    return sum(-v if v < max(values[i:]) else v for i, v in enumerate(values))


def roman(number: int) -> str:
    out = ""
    for value, text in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while number >= value:
            out += text
            number -= value
    return out


def chapter(digits: str) -> str:
    """The number of a chapter. "XX" mostly stands for one that is not known yet, and "IIX" is none."""
    number = from_roman(digits)
    return digits if roman(number) != digits or digits in {"XX", "XXX"} else str(number)


def glued(language: Language) -> str:
    """What may stand right after the digits of an ordinal: "3ª", "1er". "20°" alone is a temperature."""
    endings = sorted(language.endings, key=len, reverse=True)
    degrees = language.short_if["°"].pattern if "°" in language.short_if else "(?!)"
    # What is no temperature or angle is an ordinal, so that no sign stays unread.
    noun = rf"(?!{degrees})(?!\w)" if degrees != "(?!)" else r"(?=[ \u00a0][^\W\d_]{2})"
    each = (re.escape(e) + (noun if e.endswith("°") else r"(?!\w)") for e in endings)
    return "|".join(each) or "(?!)"
