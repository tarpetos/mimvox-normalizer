"""Czech: "ze 100% bavlny" is "ze stoprocentní bavlny", an adjective. Only 100 after a word of the genitive is sure:
"100% veganské" and "90% polyester" count, "15% měsíčně" is a count too.
"""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, ahead

# Words that can stand after "20%" with a count: "5% z ceny", "o 20% více".
COUNTED = (
    r"(?:a|i|z|ze|do|od|na|v|ve|s|se|k|ke|po|za|před|při|o|u|pro|než|nebo|ale|je|jsou|byl\w*|bude|může|více|víc"
    r"|méně|míň|vyšší|nižší|proti|oproti|mezi|nad|pod|bez|podle|kromě|jako|až|tj|např|vs|min|max|ks|kč|hod)"
)
# Before these the noun is a genitive: "ze 100% bavlny", "do horkého rozpuštěného 100% tuku".
GENITIVE = re.compile(rf"(?i)(?:(?<!\w)(?:z|ze|od|do|bez|u|podle|kromě|během)|\w+ého|\w+ího)(?!{LETTER})\s?$")


class Rules(rules.Rules):
    def said(self, found: re.Match[str], number: int, decimals: str, unit: str, ending: str, end: int) -> str:
        text = found.string
        if decimals or ending or not unit.endswith("percent") or text[found.end() : found.end() + 1] != "%":
            return ""
        noun = re.match(rf"\s({LETTER}+)", text[end : end + 40])
        genitive = GENITIVE.search(ahead(text, found.start()))
        if not noun or not noun[1].islower() or re.fullmatch(COUNTED, noun[1]) or number != 100 or not genitive:
            return ""
        return f"{self.language.joined[100]}procentního"
