"""English: dates, decades, ranges of years, and units before a noun."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, SPACE, Found, ahead, either

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        month = f"(?P<month>{either(language.months)})"
        day = r"(?:0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?(?![\w,]*\d|[.:/%]\d|%)"
        to = rf"(?:{SPACE}?[-–]{SPACE}?|{SPACE}(?:and|or|to|through|until){SPACE})"
        year = rf"(?:(?P<comma>,)?{SPACE}(?P<year>[12]\d{{3}})(?![\w-]|,\d|\.\d))"
        self.month_first = re.compile(
            rf"(?<!\w){month}(?:{SPACE}(?P<day>{day})(?:(?P<to>{to})(?P<last>{day}))?)?{year}?"
        )
        self.day_first = re.compile(
            rf"(?<![\w.,:/-])(?P<the>[Tt]he{SPACE})?(?P<day>{day})(?:(?P<to>{to})(?P<last>{day}))?"
            rf"{SPACE}(?P<of>of{SPACE})?{month}(?!\w){year}?"
        )

    def fixed(self, text: str) -> list[Found]:
        return self._month_days(text) + self._decades(text)

    def _month_days(self, text: str) -> list[Found]:
        """English dates: "May 5-7, 2014" is "May fifth to seventh, twenty fourteen"."""
        language, out = self.language, []

        def ordinal(digits: str) -> str:
            return language.ordinal(int(re.sub(r"\D", "", digits)), "", "")

        for pattern in (self.month_first, self.day_first):
            for m in pattern.finditer(text):
                if not m["day"] and not m["year"]:
                    continue
                said = ""
                if m["day"]:
                    to = m["to"] and (" to " if m["to"].strip() in "-–" else m["to"])
                    said = ordinal(m["day"])
                    if pattern is self.day_first:
                        named = m["of"] and not m["day"].isdigit() and self._described(text, m.start())
                        said = (
                            (m["the"] or "the " * (not named))
                            + said
                            + (f"{to}the {ordinal(m['last'])}" if m["to"] else "")
                        )
                        out.append(Found(m.start(), m.start("month"), None, said + " of "))
                    else:
                        end = m.end("last") if m["to"] else m.end("day")
                        out.append(Found(m.start("day"), end, None, said + (to + ordinal(m["last"]) if to else "")))
                if m["year"] and (year := language.say(language.year_table, int(m["year"]))):
                    out.append(Found(m.start("year"), m.end("year"), None, year))
        return out

    @staticmethod
    def _described(text: str, at: int) -> bool:
        """Whether a word before "4th of July" makes "the" wrong: "our 4th of July party", but "on 4th of July"."""
        word = re.search(rf"({LETTER}+) $", ahead(text, at))
        words = {"on", "by", "from", "until", "till", "to", "since", "before", "after", "and", "or", "of", "for", "is"}
        return bool(word) and word[1].lower() not in words

    def _decades(self, text: str) -> list[Found]:
        """The 1990s are "the nineteen nineties", and 747s are "seven hundred forty-sevens"."""
        language, out = self.language, []
        for m in re.finditer(r"(?<![\w.,:/$£€-])(?:(?<!\w)')?(?P<digits>\d{2,4})(?P<mark>'?)s(?![\w'])", text):
            number = int(m["digits"])
            if m["mark"] and number % 10:
                continue
            table = language.year_table if 1000 < number < 2100 else language.first
            if said := language.say(table, number):
                many = said[:-1] + "ies" if said.endswith("y") else said + ("es" if said.endswith("x") else "s")
                out.append(Found(m.start(), m.end(), None, many))
        return out

    def said(self, found: re.Match[str], number: int, decimals: str, unit: str, ending: str, end: int) -> str:
        language = self.language
        if not ending and (said := self._range_part(found, number, decimals, unit, end)):
            return said
        count = language.say(language.first, number, decimals)
        if found["ending"] in language.short:
            # "A 10-km run".
            return f"{count}-{language.unit(language.short[found['ending']][0], 'other', 'attributive')}"
        if unit and not ending and not re.match(rf"{SPACE}?{LETTER}", found.string[end:]):
            # No noun follows, so it is "five minutes" and never "five minute".
            return f"{count} {language.unit(unit, 'one' if number == 1 and not decimals else 'other', '')}"
        # "1,995" is never a year.
        return count or "" if "," in found["digits"] and not unit and not ending else ""

    def _range_part(self, found: re.Match[str], number: int, decimals: str, unit: str, end: int) -> str:
        """What the other end of a range tells: "1914-1918" are years, "$10-$20" are "ten dollars to twenty dollars"."""
        language, text = self.language, found.string
        if unit and found["sign"]:
            two = re.match(rf"{SPACE}?[-–]{SPACE}?{re.escape(found['sign'])}\d", text[end:])
            return f"{language.say(language.first, number, decimals)} {language.unit(unit, 'other', '')}" if two else ""
        first, last = language.year_span
        between = re.search(rf"\b[Bb]etween{SPACE}(?:\d{{4}}{SPACE}and{SPACE})?$", ahead(text, found.start()))
        to = rf"(?:{SPACE}?[-–]{SPACE}?|{SPACE}(?:to|until|through{'|and' if between else ''}){SPACE})"
        years = re.match(rf"(\d{{4}}){to}(\d{{4}})(?![\w,.]*\d)", text[found.start() :])
        start = found.start() if years else None
        years = years or re.search(rf"(?<![\d.,])(\d{{4}}){to}(\d{{4}})$", ahead(text, end))
        if unit or decimals or not years or not first <= int(years[1]) < int(years[2]) <= last:
            return ""
        after = re.match(rf"{SPACE}?({LETTER}+)", text[end if start is None else start + years.end() :])
        counted = after and (re.search(r"[^s]s$", after[1]) or after[1] in {"people", "men", "women", "kcal", "feet"})
        return "" if counted else language.say(language.year_table, number) or ""

    def money_case(self, text: str, start: int, end: int) -> str:
        """The case of the unit: "a $2 million grant" has "dollar", "$2 million" has "dollars"."""
        after = re.match(rf"{SPACE}({LETTER}+)", text[end:])
        article = re.search(
            rf"(?<!\w)(?:an?|the|this|that|its|his|her|their|our|my|another){SPACE}$", ahead(text, start)
        )
        stays = {"in", "of", "for", "on", "to", "from", "by", "at", "and", "or", "a", "per", "was", "is", "that"}
        return "attributive" if after and article and after[1] not in stays else ""
