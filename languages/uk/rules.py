"""Ukrainian: a Roman number after a name in Latin letters may be a count, as in "Mafia III"."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found, ahead
from mimvox_normalizer.written import from_roman, roman

LATIN_NAME = re.compile(r"(?<![\w-])[A-Za-z]{2,} $")


class Rules(rules.Rules):
    def roman(self, found: re.Match[str], _noun: str, _dot: int) -> list[Found] | None:
        digits = found["digits"]
        number = from_roman(digits)
        if len(digits) < 2 or roman(number) != digits or not LATIN_NAME.search(ahead(found.string, found.start())):
            return None
        return [Found(found.start(), found.end(), (number, "", "", ""))]
