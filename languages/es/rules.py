"""Spanish: "22.Nov.2012" is a date."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

SEPTEMBER = 9


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.months = {short: month for month in language.months for short in (month.lower(), month[:3].lower())}
        self.months |= dict.fromkeys(["sept", "set"], language.months[SEPTEMBER - 1])
        months = rules.either([*self.months])
        self.dotted_date = re.compile(rf"(?<![\w.,])(\d{{1,2}})\.((?i:{months}))\.((?:19|20)\d\d)(?![\w.]|,\d)")

    def prepare(self, text: str) -> str:
        return self.dotted_date.sub(lambda m: f"{m[1]} de {self.months[m[2].lower()]} de {m[3]}", text)
