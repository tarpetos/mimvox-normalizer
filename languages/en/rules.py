"""English: dates, decades, ranges of years, and units before a noun."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, SPACE, Found, ahead, either

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

# "1250 people" and "1500 new jobs" are counts, "the 1984 elections" and "1982 was" are years.
VERBS = (
    r"(?:was|is|has|does|goes|says|marks|offers|promises|continues|includes|provides|features|makes|brings|comes|shows|gets"
    r"|takes|uses|runs|starts|begins|remains|approaches|sees|ends|saw|looks|draws|proves|represents|reveals|aims|its|this"
    r"|his|as|us|across|versus|always|perhaps|towards|onwards|various|previous|famous)"
)
MANY = rf"(?!{VERBS}(?!\w))(?:[a-z]+[^\Wsui]s|series|species)(?!\w)"
# People and things that are counted one by one, so also after 1987.
THINGS = (
    r"(?:people|persons|men|women|children|souls|inhabitants|residents|citizens|soldiers|troops|voters|votes|students|pupils"
    r"|members|employees|workers|patients|participants|respondents|spectators|visitors|guests|players|families|households"
    r"|deaths|homes|houses|apartments|books|copies|pages|words|items|pieces|jobs|trees|birds|animals|vehicles|ships)(?![\w'])"
)
SMALL = (
    r"(?:and|or|in|at|by|with|for|from|to|the|an?|on|as|is|was|were|are|that|when|which|who|he|she|it|we|you|they|i|but|of"
    r"|if|so|then|than|there|after|before|until|through|during|while|where|will|would|has|had|have|via|into|under|over|per)"
)
AFTER = re.compile(rf"{SPACE}(?:{MANY}|(?!{SMALL} )[a-z-]+ (?:{MANY}|{THINGS}))")
COUNTED = re.compile(
    rf"{SPACE}?(?:(?!{SMALL} )(?:[a-z-]+ )?{THINGS}"
    r"|of (?:them|these|those|us|which|whom)(?!\w)"
    r"|(?:square|cubic|sq|sqm|sqft|cu|calories?|kcal|psi|rpm|mAh|IU|hp|bhp|cc|dpi|ppm|fps|lumens?|points)(?![\w-]))"
)
OWN = re.compile(r"(?:(?<!\w)(?:the|his|her|their|its|our|my|your|this|that|an?|each|every)|'s|s') $", re.IGNORECASE)
MORE = re.compile(
    r"(?<!\w)(?:(?:more|fewer|less|greater) than|as many as|approximately|roughly|nearly|exactly|an estimated"
    r"|total of) $",
    re.IGNORECASE,
)
# These count in "over 1250", but hardly in "over 2019".
PERHAPS_MORE = re.compile(
    r"(?<!\w)(?:than|over|almost|some|only|another|all|(?:crowd|group|number|sample|fleet|collection|set"
    r"|list|army|force|population|average|maximum|minimum|distance) of) $",
    re.IGNORECASE,
)
CODE = re.compile(
    r"(?:(?<!\w)(?:AED|INR|PKR|SAR|QAR|KES|NGN|PHP|THB|HKD|SGD|CHF|SEK|NOK|DKK|RMB|CNY|KRW|RM|Rs\.|[Ss]tep|[Nn]umbers?"
    r"|[Pp]ages?|[Ss]cored?|[Cc]osts?|[Pp]aid|[Rr]ooms?|[Ff]light|[Bb]ylaw)|\d{3}|[+*=×x/]) ?$"
)
# Plans go up to here: "by 2060".
YEARS_TO = 2060
BUILT = re.compile(
    r"(?<![\w.,:/$£€#+-])(?:1[1-9]|20)\d\d(?=-(?:built|born|era|style|made|founded|established|vintage|registered|formed|dated)(?!\w))"
)
IN = re.compile(r"(?<!\w)(?:in|since|until|till|by|during|late|early|mid|before|year) $", re.IGNORECASE)
STATES = (
    r"(?:A[LKZR]|C[AOT]|D[EC]|FL|GA|HI|I[DLNA]|K[SY]|LA|M[EDAINSOT]|N[EVHJMYCD]|O[HKR]|PA|PR|RI|S[CD]|T[NX]|UT|V[TA]"
    r"|W[AVIY]|Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho"
    r"|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi"
    r"|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio"
    r"|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia"
    r"|Washington|West Virginia|Wisconsin|Wyoming)"
)
ZIP_CODE = re.compile(
    rf"(?<![\w.]){STATES},?{SPACE}(?P<zip>\d{{5}})(?:-(?P<plus>\d{{4}}))?(?![\w,.-]?\d)(?!{SPACE}[a-z])"
)


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        forms = [form for unit in language.units.values() for form in unit["forms"].values()]
        self.unit_words = {form for form in forms if form.isalpha()}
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
        return (
            self._month_days(text)
            + self._decades(text)
            + self._seasons(text)
            + self._built(text)
            + self._zip_codes(text)
        )

    def _zip_codes(self, text: str) -> list[Found]:
        language = self.language

        def digits(number: str) -> str:
            return " ".join(language.say(language.first, int(digit)) or digit for digit in number)

        return [
            Found(m.start("zip"), m.end(), None, digits(m["zip"]) + (f" dash {digits(m['plus'])}" if m["plus"] else ""))
            for m in ZIP_CODE.finditer(text)
        ]

    def _built(self, text: str) -> list[Found]:
        """A 1982-built house."""
        return [
            Found(m.start(), m.end(), None, said)
            for m in BUILT.finditer(text)
            if (said := self.language.say(self.language.year_table, int(m[0])))
        ]

    def _seasons(self, text: str) -> list[Found]:
        """The 2014-15 season is "twenty fourteen fifteen", and 1914-18 is "nineteen fourteen to eighteen"."""
        language, out = self.language, []
        for m in re.finditer(r"(?<![\w.,:/$£€#+-])((?:1[1-9]|20)\d\d)([-–/])(\d\d)(?![\w%°]|[-–/.,:]\d)", text):
            first, last = int(m[1]), int(m[3])
            following = (first + 1) % 100 == last
            if not following and (last <= first % 100 or m[2] == "/" or first // 100 * 100 + last > YEARS_TO):
                continue
            if CODE.search(ahead(text, m.start())):
                continue
            century = first // 100 + (not last)
            said = language.say(language.year_table, century * 100 + last) or ""
            if last:
                said = said.removeprefix(f"{language.say(language.first, first // 100)} ")
                if first // 100 == 20 and last < 10:
                    said = f"oh {language.say(language.first, last)}"
            join = " " if following else " to "
            out.append(Found(m.start(), m.end(), None, f"{language.say(language.year_table, first)}{join}{said}"))
        return out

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
        if unit or ending or decimals:
            return ""
        # "1,995" is never a year.
        return (
            count if "," in found["digits"] else self._year_or_count(found.string, found.start(), end, number)
        ) or ""

    def _year_or_count(self, text: str, start: int, end: int, number: int) -> str | None:
        """Four digits are a year, except where they count: "the 1982 election", but "1250 votes"."""
        language, before, rest = self.language, ahead(text, start), text[end : end + 60]
        if not 1100 <= number <= language.year_span[1] or end - start != 4 or CODE.search(before):
            return ""
        if re.match(rf"{SPACE}?(?:[+*=×x/%°]|\d{{3}})|-", rest):
            return ""
        # "Between 1500 and 2000 calories": the noun stands after the second number.
        second = re.match(rf"{SPACE}?(?:and|or|to|[-–]){SPACE}?(\d[\d,]*)(?={SPACE})", rest)
        # Most people write such a number with a comma if it counts, so without one 1987 is nearly always a year.
        recent = 1900 < number <= YEARS_TO and number % 50
        if second and not recent:
            rest = rest[second.end() :]
        noun = re.match(rf"{SPACE}({LETTER}+)", rest)
        of_unit = noun and noun[1] in self.unit_words and not (recent and not noun[1].endswith("s"))
        # "In 1995 people lived here" and "our 2024 accounting books", but "for 1995 people".
        counts = not (recent and (IN.search(before) or OWN.search(before))) and (
            COUNTED.match(rest) or of_unit or MORE.search(before)
        )
        if not recent and not counts:
            many = AFTER.match(rest) and not OWN.search(before) and not IN.search(before)
            counts = many or PERHAPS_MORE.search(before)
        said = language.say(language.first if counts else language.year_table, number)
        # In "2016If" a space is missing.
        return f"{said} " if said and re.match(LETTER, rest) else said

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
