"""Portuguese: "14.ago.2019" is a date, and "calibre .38" is "calibre ponto trinta e oito"."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

CALIBER = re.compile(r"(?<=[Cc]alibre )\.(\d{2,3})(?!\w|[.,]\d)")


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.months = {short: month for month in language.months for short in (month.lower(), month[:3].lower())}
        months = rules.either([*self.months])
        self.dotted_date = re.compile(rf"(?<![\w.,])(\d{{1,2}})\.((?i:{months}))\.((?:19|20)\d\d)(?![\w.]|,\d)")

    def prepare(self, text: str) -> str:
        text = self.dotted_date.sub(lambda m: f"{m[1]} de {self.months[m[2].lower()]} de {m[3]}", text)
        language = self.language
        return CALIBER.sub(lambda m: f"ponto {language.say(language.counting, int(m[1])) or m[1]}", text)
