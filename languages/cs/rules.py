"""Czech: "StarCraft II" may be "StarCraft dva", and the letter of "§ 81a" is said by its name."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, SPACE, Found, ahead
from mimvox_normalizer.written import from_roman, roman

LETTER_NAMES = {
    "a": "á",
    "b": "bé",
    "c": "cé",
    "d": "dé",
    "e": "é",
    "f": "ef",
    "g": "gé",
    "h": "há",
    "i": "í",
    "j": "jé",
    "k": "ká",
    "l": "el",
    "m": "em",
    "n": "en",
    "o": "ó",
    "p": "pé",
    "q": "kvé",
    "r": "er",
    "s": "es",
    "t": "té",
    "u": "ú",
    "v": "vé",
    "w": "dvojité vé",
    "x": "iks",
    "y": "ypsilon",
    "z": "zet",
}
ONE_LETTER_WORDS = "aikosuvz"
SECTION_LETTER = re.compile(
    rf"(§{SPACE}?\d+)(?:(?P<glued>[a-z])|{SPACE}(?P<apart>[^\W\d_{ONE_LETTER_WORDS}A-Z]))(?![\w.])"
)
NAME = re.compile(rf"({LETTER}+)\.?{SPACE}$")


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        return SECTION_LETTER.sub(self._section_letter, text)

    @staticmethod
    def _section_letter(found: re.Match[str]) -> str:
        letter = found["glued"] or found["apart"]
        return f"{found[1]} {LETTER_NAMES.get(letter, letter)}"

    def roman(self, found: re.Match[str], noun: str, dot: int) -> list[Found] | None:
        digits = found["digits"]
        if roman(from_roman(digits)) != digits:
            return []
        name = NAME.search(ahead(found.string, found.start()))
        if len(digits) < 2 or not name or name[1].islower() or noun.lower() in self.language.roman_before:
            return None
        key = (from_roman(digits), "", "", "." if dot else "")
        return [Found(found.start(), found.end() + dot, key)]
