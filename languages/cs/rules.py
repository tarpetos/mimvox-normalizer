"""Czech rules.

"StarCraft II" may be "StarCraft dva", the letter of "§ 81a" is said by its name, and a few shapes of dates, times,
ratios and inches are written so that the common code reads them.
"""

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
# "§ 75 až 78c", "§§ 5a, 6b": the letters of the numbers after the first one.
SECTION_CHAIN = re.compile(
    rf"§§?{SPACE}?\d+[a-z]?(?:(?:{SPACE}?[,–-]{SPACE}?|{SPACE}(?:až|a|nebo){SPACE})\d+[a-z]?)+(?![\w.])"
)
NAME = re.compile(rf"({LETTER}+)\.?{SPACE}$")
DAYS = r"(?:(?i:pondělí|úterý|středa|středu|čtvrtek|pátek|sobota|sobotu|neděle|neděli)|Po|Út|St|Čt|Pá|So|Ne)"
# "Středa 06. 09.": after the name of a day, the numbers are a day and a month.
DAY_AND_MONTH = re.compile(
    rf"(?<!\w)({DAYS}\.?,?{SPACE}+)(0?[1-9]|[12]\d|3[01])\.{SPACE}?(0?[1-9]|1[0-2])\.(?!{SPACE}?\d)"
)
# "6.-17. července" is "šestého až sedmnáctého července".
DAY_RANGE = re.compile(
    r"(?<![\w.,])([1-9]|[12]\d|3[01])\.[  ]?[-–][  ]?(?=(?:[1-9]|[12]\d|3[01])\.[  ]?(?:ledna|února|března|dubna"
    r"|května|června|července|srpna|září|října|listopadu|prosince)(?!\w))"
)
# "Po – Pá: 8,30 – 18,00": opening hours may have a comma between the hour and the minutes.
COMMA_HOURS = re.compile(
    rf"(?<!\w)((?:{DAYS}|(?i:otevřeno|otevírací{SPACE}doba|provozní{SPACE}doba))[^\d\n]{{0,15}}?)"
    rf"(?<![\d.,])([01]?\d|2[0-4]),([0-5]\d){SPACE}?([-–—]){SPACE}?([01]?\d|2[0-4]),([0-5]\d)"
    rf"(?![\d.,]|{SPACE}?(?:Kč|€|\$|EUR|CZK|%))"
)
# "02/2008" in brackets or after a word is a month and a year; "č. 02/2008" and "12/2008 Sb." are numbers of a law.
MONTH_YEAR = re.compile(
    rf"(?<![\w./-])(?<!§{SPACE})(?<!§)(?<!č\.{SPACE})(?<!č\.)(0[1-9]|1[0-2])/((?:19|20)\d\d)(?![\w/]|[.,]\d|{SPACE}?Sb)"
)
LAW = re.compile(r"č|čís|čísl[oaeu]|číslem|zákon\w*|vyhlášk\w*|vyhlášce|nařízení\w*|směrnic\w*|usnesení\w*|sp|zn")
MONTHS = [
    "leden",
    "únor",
    "březen",
    "duben",
    "květen",
    "červen",
    "červenec",
    "srpen",
    "září",
    "říjen",
    "listopad",
    "prosinec",
]
MONTHS_IN = [
    "lednu",
    "únoru",
    "březnu",
    "dubnu",
    "květnu",
    "červnu",
    "červenci",
    "srpnu",
    "září",
    "říjnu",
    "listopadu",
    "prosinci",
]
# "Šance ... je 1:12" and "v poměru 3:1" are ratios, not times.
RATIO = re.compile(
    rf"(?i)(?<!\w)((?:šanc|poměr|pravděpodobnost|měřítk)\w*:?(?:{SPACE}+{LETTER}+){{0,4}}?{SPACE}+)"
    rf"(\d{{1,3}}):(\d{{1,3}}(?:{SPACE}\d{{3}})*)(?![\d:])"
)
# "op. 1" and "mod.56" name a work and a model: the number is a name and keeps its plain form.
NAMED_BY = re.compile(rf"(?<![\w.])(op|mod)\.{SPACE}?(\d{{1,4}})(?![\d.,]\d|[\w/-])")
NAMES = {"op": "opus", "mod": "model"}
# 9.5" is nine and a half inches, unless the quote closes one opened before it.
INCH = re.compile(r'(?<![\w"“„])(\d{1,3}(?:[.,]\d)?)["”](?![\w"”“])')


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        text = SECTION_CHAIN.sub(self._section_chain, text)
        text = SECTION_LETTER.sub(self._section_letter, text)
        text = DAY_AND_MONTH.sub(self._day_and_month, text)
        text = DAY_RANGE.sub(r"\1. až ", text)
        text = COMMA_HOURS.sub(r"\1\2:\3 \4 \5:\6", text)
        text = MONTH_YEAR.sub(self._month_year, text)
        text = RATIO.sub(self._ratio, text)
        text = NAMED_BY.sub(lambda found: f"{NAMES[found[1]]} {self.language.unbent(int(found[2]))}", text)
        return INCH.sub(self._inch, text)

    @staticmethod
    def _section_chain(found: re.Match[str]) -> str:
        return re.sub(r"(?<=\d)[a-z](?!\w)", lambda letter: f" {LETTER_NAMES[letter[0]]}", found[0])

    @staticmethod
    def _section_letter(found: re.Match[str]) -> str:
        letter = found["glued"] or found["apart"]
        return f"{found[1]} {LETTER_NAMES.get(letter, letter)}"

    def _day_and_month(self, found: re.Match[str]) -> str:
        after = found.string[found.end() :]
        stop = "." if not after.strip() or re.match(r"\s+[^\W\d_a-z]", after) else ""
        return f"{found[1]}{int(found[2])}. {self.language.months[int(found[3]) - 1]}{stop}"

    def _month_year(self, found: re.Match[str]) -> str:
        word = re.search(rf"({LETTER}+)\.?{SPACE}$", ahead(found.string, found.start()))
        word = word[1].lower() if word else ""
        if LAW.fullmatch(word):
            # "Vyšlo číslo 11/2010", "vyhláška 05/2012": the number of an issue or of a law.
            return found[0]
        month = int(found[1]) - 1
        cases = self.language.case_after.get(word, [])
        if word in {"v", "ve"} or {"dative", "locative"} & {*cases}:
            # "V únoru", "k únoru": the two cases have the same form here.
            name = MONTHS_IN[month]
        elif "genitive" in cases:
            name = self.language.months[month]
        else:
            name = MONTHS[month]
        return f"{name} {found[2]}"

    def _ratio(self, found: re.Match[str]) -> str:
        before = found[1].split()
        if before[-1].lower() in self.language.clock_before:
            return found[0]
        one = self.language.say("%spellout-cardinal-feminine", int(found[2]))
        other = self.language.say("%spellout-cardinal-feminine-dative", int(re.sub(r"\D", "", found[3])))
        return f"{found[1]}{one} ku {other}" if one and other else found[0]

    @staticmethod
    def _inch(found: re.Match[str]) -> str:
        line = ahead(found.string, found.start()).rsplit("\n", 1)[-1]
        # An opened quote: 'klub "28"', „Kdo 2”.
        if len(re.findall(r'(?<!\d)"', line)) % 2 or re.search(r"[„“][^”“\"]*$", line):
            return found[0]
        return f"{found[1]} palce"

    def roman(self, found: re.Match[str], noun: str, dot: int) -> list[Found] | None:
        digits = found["digits"]
        if roman(from_roman(digits)) != digits:
            return []
        name = NAME.search(ahead(found.string, found.start()))
        if len(digits) < 2 or not name or name[1].islower() or noun.lower() in self.language.roman_before:
            return None
        key = (from_roman(digits), "", "", "." if dot else "")
        return [Found(found.start(), found.end() + dot, key)]
