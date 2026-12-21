"""Russian: "Battlefront II" may be "два" as well as "второй", and "10W-40" is the grade of an oil."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found, ahead
from mimvox_normalizer.written import from_roman, roman

LATIN_WORD = re.compile(r"(?<![^\W\d_])[A-Za-z]{2,} $")
VISCOSITY = re.compile(r"(?<![\w.,/-])(\d{1,2})[Ww]-?(\d{2})(?!\w|[.,]\d|-\d)")


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        return VISCOSITY.sub(self._viscosity, text)

    def _viscosity(self, found: re.Match[str]) -> str:
        cold, hot = (self.language.unbent(int(grade)) for grade in found.groups())
        return f"{cold} {self.language.letter_names['W']} {hot}"

    def roman(self, found: re.Match[str], noun: str, _dot: int) -> list[Found] | None:
        digits = found["digits"]
        if len(digits) < 2 or roman(from_roman(digits)) != digits or noun.lower() in self.language.roman_before:
            return None
        if not LATIN_WORD.search(ahead(found.string, found.start())):
            return None
        return [Found(found.start(), found.end(), (from_roman(digits), "", "", ""))]
