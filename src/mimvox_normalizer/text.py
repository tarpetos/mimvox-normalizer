"""Text with digits -> text in words. Code reads the numbers, tables give the options, the model picks."""

import re
from typing import TYPE_CHECKING, NamedTuple, Protocol

import numpy as np

from .suffixes import ORDINAL, attach
from .written import SIGNS, from_roman, glued, roman

if TYPE_CHECKING:
    from .language import Key, Language
    from .pack import Letters

LETTER = r"[^\W\d_]"
SPACE = "[  ]"
ROMAN = re.compile(r"(?<![\w-])(?P<digits>[XVI]+)(?![\w-])")
HOURS = re.compile(r"\d\d:[0-5]\d(?!\d)")
LINK = re.compile(r"(?:https?://|www\.)\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
FRACTIONS = {"½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4"}
# The training sentences are not longer than this, and the time grows with the square of the length.
LONGEST = 320
SCORE = re.compile(r"(?<![\d:.,])\d{1,3}:\d(?![\d:])")


class Found(NamedTuple):
    """A place to say: `key` for the model, or `said` when there is nothing to choose."""

    start: int
    end: int
    key: Key | None
    said: str = ""
    minutes: bool = False
    # A full stop that may belong to the sentence, and a space that the short form ate.
    stop: bool = False
    space: bool = False


def ahead(text: str, at: int) -> str:
    """The last letters ahead of a place. All of them would make the time for a long text grow with its square."""
    return text[max(0, at - 80) : at]


def either(texts: list[str]) -> str:
    longest_first = sorted(set(texts), key=len, reverse=True)
    return "|".join(re.escape(text).replace(r"\ ", SPACE + "?") for text in longest_first) or "(?!)"


class Finder:
    def __init__(self, language: Language) -> None:
        self.language = language
        signs = either([*(s for s in language.short if s[-1] in SIGNS), *language.signs])
        comma = language.groups == ","
        group = "," if comma else "[  .]" if "." in language.groups else SPACE
        dot = rf"|(?P<dot>\.)(?={SPACE}+{LETTER})" if language.mark else ""
        self.number = re.compile(
            rf"(?:(?P<sign>{signs}){SPACE}?)?(?<![\w.,])(?P<digits>\d{{1,3}}(?:{group}\d{{3}})+(?!\d)"
            rf"|\d{{1,3}}(?:(?:,\d{{3}}){{2,}}|(?:\.\d{{3}}){{2,}})(?![.,]?\d)|\d+)"
            rf"(?:(?P<mark>{r'\.' if comma else '[.,]'})(?P<decimals>\d+)(?![.,]?\d))?"
            rf"(?:(?P<glued>{glued(language)})|-(?P<ending>{LETTER}{{1,3}})(?![\w-]|{SPACE}?\d)|(?P<joined>-)(?={LETTER}{{4}}){dot})?",
        )
        of = either([language.million_join.get("", "").strip()])
        after = f"{signs}|{either(language.signs_after)}"
        self.big = re.compile(
            rf"{SPACE}(?P<big>{either(language.big_words)})(?:(?:{SPACE}(?:{of}))?{SPACE}?(?P<sign>{after}))?(?!\w)"
        )
        self.scale = re.compile(rf"{SPACE}?(?P<scale>{either([*language.scales])})\.?(?!\w)")
        self.money_scale = re.compile(rf"{SPACE}?(?P<scale>{either([*language.money_scales])})\b")
        self.unit = re.compile(rf"{SPACE}?(?P<unit>{either([*language.short])})(?P<stop>\.?)(?![\w²³/])")
        self.roman = re.compile(
            rf"(?<![\w-])(?P<digits>[XVI]+)(?:(?P<suffix>{either([*language.endings])})(?!\w)|(?![\w-]))"
            if language.roman_suffix
            else ROMAN.pattern
        )
        before = either(sorted(language.clock_before))
        self.clock = re.compile(
            rf"(?<![\w.,:])(?P<hour>\d{{1,2}})(?::|{SPACE}?h{SPACE}?)(?P<minute>[0-5]\d)(?!\d|:\d)"
            rf"(?:{SPACE}?(?:h|hs|hrs|min|mn)(?!\w)|(?P<half>{SPACE}?(?:[ap]m\b|[ap]\.m\b\.?)))?"
            rf"|(?<!\w)(?:{before}){SPACE}?(?P<dotted>\d{{1,2}})\.(?P<after>[0-5]\d)(?![\d%€$]|[.,]\d)",
            re.IGNORECASE,
        )
        self.ordinals = re.compile(
            rf"(?<!\w){re.escape(language.ordinal_prefix)}(?:(?P<digits>\d{{1,3}}(?:\.\d{{3}})+|\d+)|(?P<roman>[XVI]+))(?![\w-])",
            re.IGNORECASE,
        )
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
        self.named = {s.rstrip("."): name for name, word in language.words.items() for s in word["short"]}
        sides = {
            side: [s for s, n in self.named.items() if language.words[n]["where"] == side]
            for side in ("before", "after")
        }
        # "Пр-т" needs no full stop.
        whole = either([short for short in sides["before"] if "-" in short])
        self.before = re.compile(
            rf"(?<![\w.])(?:(?P<word>{either(sides['before'])})\.|(?P<whole>{whole})(?={SPACE})){SPACE}?(?={LETTER})"
        )
        self.after = re.compile(rf"(?<={LETTER}{{2}} )(?P<word>{either(sides['after'])})(?P<whole>)(?P<stop>\.?)(?!\w)")
        self.before_names = {name.lower() for name, word in language.words.items() if word["where"] == "before"}

    def prepare(self, text: str) -> str:
        text = re.sub(r"[’ʼ‘`´]", "'", text)
        text = re.sub(r"[   ]", " ", text)
        text = re.sub(rf"(?<=\d)({SPACE}?[kcdmксдм]?[mм])([23])(?!\w)", lambda m: m[1] + "²³"[int(m[2]) - 2], text)
        if self.language.mark:
            # "1.7. Pflege" is a day and a month.
            day = r"(?<=[^\W\d_] )([1-9]|[12]\d|3[01])\.(0?[1-9]|1[0-2])\.(?=\s+([^\W\d_]))"
            text = re.sub(day, self._day_and_month, text)
        if self.language.cyrillic:
            text = re.sub(r"(?<=\d0)[хx](?= (?:рок|год))", "-х", text)
            text = re.sub(r"(?<=\d)(?=(?:ти|ми|го|му|ої|ій|та|те|ый|ой|ая|ое|их|ых|ым|им)(?!\w))", "-", text)
        for what, by in self.language.patterns:
            text = what.sub(by, text)
        if self.language.not_second:
            text = re.sub(rf"(^|[.!?…»]{SPACE})II(?={SPACE}[^\W\d_A-Z])", rf"\1{self.language.not_second}", text)
        for short, long in self.language.phrases.items():
            text = re.sub(
                (r"(?<!\w)" if short[0].isalnum() else "")
                + re.escape(short)
                + (r"\s?" if short[-1] in "º°" or (not short[-1].isalnum() and short[-1] != ".") else ""),
                long + (" " if short[-1] in "№º°" else ""),
                text,
            )
        text = re.sub(r"(?<=\d)[xх×](?=\d)", " x ", text)
        if self.language.fractions:
            text = re.sub(rf"(?<=\d){SPACE}?([½⅓⅔¼¾])", lambda m: f" {FRACTIONS[m[1]]}", text)
            text = re.sub(r"[½⅓⅔¼¾]", lambda m: FRACTIONS[m[0]], text)
            text = re.sub(rf"(?<![\w./,-])(\d+{SPACE})?([123]/[234])(?![\w/]|[.,]\d)", self._fraction, text)
        numbered = ((self.language.roman_short, r"[XVI]+(?![\w-])"), (self.language.number_short, r"\d"))
        for shorts, number in numbered:
            for short, long in shorts.items():
                text = re.sub(rf"(?<!\w){re.escape(short)}{SPACE}?(?={number})", long + " ", text)
        date = r"(?<![\d./])(\d{1,2})([./])(\d{1,2})\2(\d{4})(?!\d|[./]\d)"
        text = re.sub(date + r"\.(?=\s*$)", self._date, text)
        text = re.sub(date, self._date, text)
        text = re.sub(r"(?<![\w/-])([12]\d{3})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])(?![\w/-])", self._iso_date, text)
        # The commas keep "44 123" in a phone number and "192.168" in an address apart.
        text = re.sub(r"(?<!\w)\+\d{1,3}(?:[ -]?\(?\d{2,4}\)?){3,5}(?!\w)", self._phone, text)
        # A version such as 3.5.1 is read number by number.
        return re.sub(r"(?<![\d.])(?:\b[vV])?\d{1,3}(?:\.\d{1,3}){2,}(?!\.?\d)", self._version, text)

    def _fraction(self, found: re.Match[str]) -> str:
        fractions = self.language.fractions
        if found[2] not in fractions:
            return found[0]
        if not found[1]:
            said = fractions[found[2]]
            return said if found.start() else self.language.capital(said)
        return found[1].rstrip() + (fractions["more"] if found[2] == "1/2" else f" {fractions[found[2]]}")

    def _iso_date(self, found: re.Match[str]) -> str:
        return self._day_of(int(found[3]), int(found[2]), found[1])

    @staticmethod
    def _phone(found: re.Match[str]) -> str:
        return "+" + ", ".join(re.findall(r"\d+", found[0]))

    @staticmethod
    def _version(found: re.Match[str]) -> str:
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", found[0]):
            return found[0]
        text = re.sub(r"\.(?=\d{3})", ", ", found[0]).replace(".", " ")
        return f"{text[0]} {text[1:]}" if text[0] in "vV" else text

    def _date(self, found: re.Match[str]) -> str:
        day, month = int(found[1]), int(found[3])
        if self.language.month_days and (day <= 12 or month > 12) and found[2] == "/":
            day, month = month, day
        if not (1 <= day <= 31 and 1 <= month <= 12):
            return found[0]
        return self._day_of(day, month, found[4])

    def _day_and_month(self, found: re.Match[str]) -> str:
        # German nouns have a capital letter too, so there it does not tell that a sentence starts.
        stop = "." if found[3].isupper() and not self.language.joins_words else ""
        return self._day_of(int(found[1]), int(found[2]), "").rstrip() + stop

    def _day_of(self, day: int, month: int, year: str) -> str:
        parts = {"MMMM": self.language.months[month - 1], "d": str(day), "y": year}
        return re.sub(r"\b(?:MMMM|d|y)\b", lambda part: parts[part[0]], self.language.date)

    def _unit_at(self, text: str, at: int, number: int, *, roman: bool = False) -> tuple[str, int, bool]:
        found = self.unit.match(text, at)
        short = found and found["unit"].replace(" ", " ")
        if not found or short not in self.language.short:
            return "", at, False
        if (rule := self.language.short_if.get(short)) and not rule.match(text, found.end("unit")):
            return "", at, False
        return self.language.unit_of(short, number, roman=roman), found.end(), bool(found["stop"])

    def find(self, text: str) -> list[Found]:
        found = [*self._numbers(text), *self._romans(text)]
        for side in (self.before, self.after):
            for m in side.finditer(text):
                key = ("w", self.named[m["word"] or m["whole"]])
                before = side is self.before
                found.append(Found(m.start(), m.end(), key, stop=not before and bool(m["stop"]), space=before))
        links = [m.span() for m in LINK.finditer(text)]
        out: list[Found] = []
        for place in sorted(found):
            if any(a <= place.start < b for a, b in links):
                continue
            if not out or place.start >= out[-1].end:
                out.append(self._with_suffix(text, place) if self.language.suffixes else place)
        return out

    def _with_suffix(self, text: str, place: Found) -> Found:
        """What follows an apostrophe after the digits is the ending of the last word: "5 km'de", "3'üncü"."""
        suffix = re.compile(rf"'({LETTER}+)").match(text, place.end)
        if not suffix or place.minutes:
            return place
        said, letters = place.said, suffix[1].lower()
        if place.key:
            number = place.key[0]
            if (ordinal := ORDINAL.fullmatch(letters)) and not place.key[2] and isinstance(number, int):
                said, letters = self.language.ordinal(number, "", ""), ordinal[1]
            elif place.key[3:] == ("o",):
                said = self.language.say(self.language.first, number) or ""
            else:
                said = next(iter(self.language.choices(place.key)), "")
        if not said:
            return place
        return Found(place.start, suffix.end(), None, attach(said, letters) if letters else said)

    def _fixed(self, text: str) -> list[Found]:
        """Places that have one reading by the words around them."""
        language, out = self.language, []
        if language.clock_form:
            out += self._times(text)
        if language.ordinal_prefix:
            for m in self.ordinals.finditer(text):
                number = from_roman(m["roman"].upper()) if m["roman"] else int(m["digits"].replace(".", ""))
                out.append(Found(m.start(), m.end(), None, language.ordinal(number, "", "")))
        if language.month_days:
            out += self._month_days(text) + self._decades(text)
        kept: list[Found] = []
        for place in sorted(out):
            if not kept or place.start >= kept[-1].end:
                kept.append(place)
        return kept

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

    def _numbers(self, text: str) -> list[Found]:
        out: list[Found] = []
        language = self.language
        scores = [m.span() for m in SCORE.finditer(text)]
        times = self._fixed(text)
        for m in self.number.finditer(text):
            start, end = m.span()
            if times and times[0].end <= start:
                out.append(times.pop(0))
            if (out and start < out[-1].end) or (times and times[0].start <= start):
                continue
            digits, decimals = re.sub(r"\D", "", m["digits"]), m["decimals"] or ""
            if (language.whole_decimals or (language.cents and m["sign"])) and not decimals.strip("0"):
                decimals = ""
            ending = m["glued"] or m["ending"] or ("." if m.groupdict().get("dot") else "")
            number = int(digits)
            # "1.500" where decimals have a comma is one thousand five hundred.
            if decimals and m["mark"] != language.decimal and len(decimals) == 3 and len(digits) < 4:
                number, decimals = number * 1000 + int(decimals), ""
            if (
                start
                and text[start - 1] in "-−–"
                and (start < 2 or (not text[start - 2].isalnum() and text[start - 2] not in ')»"%°'))
            ):
                out.append(Found(start - 1, start, None, language.minus + " "))
            if any(a <= start < b for a, b in scores):
                second = text[start - 1 : start] == ":"
                said = " " * second + (language.say(language.first, number) or digits)
                out.append(Found(start - second, m.end("digits"), None, said))
                continue
            after_slash = re.search(r"(?<![\w/])\d+/$", ahead(text, start))
            if after_slash or re.match(r"/\d+(?![\w/])", text[end:]):
                said = language.say(language.first, number) or digits
                out.append(Found(start - 1, end, None, " " + said) if after_slash else Found(start, end, None, said))
                continue
            hours = out[-1] if out else None
            if hours and hours.end == start - 1 and text[start - 1] == ":" and len(digits) == 2 and hours.key:
                out.append(Found(start - 1, end, (number, "", "", ""), minutes=True))
                # Czech and German say the hour in one form only: "v devět třicet", "um sieben Uhr fünfzehn".
                table = language.clock_table if hours.key[0] else language.first
                if language.clock == "cardinal" and not hours.minutes and (said := language.say(table, hours.key[0])):
                    out[-2] = hours._replace(key=None, said=said)
            elif m["joined"]:
                said = self._joined(number)
                end -= language.keeps_hyphen
                out.append(Found(start, end, None, said) if said else Found(start, end, (number, "", "", "")))
            elif (digits[0] == "0" and len(digits) > 1 and not HOURS.match(text, start)) or number >= 10**12:
                out.append(Found(start, end, None, " ".join(language.say(language.first, int(d)) or d for d in digits)))
            else:
                big = self.big.match(text, end) if language.big_words else None
                if big and (sign := m["sign"] or big["sign"]):
                    noun = self._count_noun(text, start, big.end())
                    out.append(Found(start, big.end(), None, self._big_money(number, decimals, big["big"], sign, noun)))
                    continue
                if m["sign"] and (scale := self.money_scale.match(text, end)):
                    word, noun = language.money_scales[scale["scale"]], self._count_noun(text, start, scale.end())
                    out.append(
                        Found(start, scale.end(), None, self._big_money(number, decimals, word, m["sign"], noun))
                    )
                    continue
                if not ending and (scale := self._scale_at(text, end)):
                    value = int(str(number) + decimals) * language.scales[scale["scale"]]
                    if value % 10 ** len(decimals) == 0:
                        number, decimals, end = value // 10 ** len(decimals), "", scale.end()
                if m["ending"] in language.own_endings:
                    out.append(Found(start, end, None, f"{language.say(language.first, number)}{m['ending']}"))
                    continue
                unit, stop = language.short[m["sign"]][0] if m["sign"] else "", False
                if not unit:
                    unit, end, stop = self._unit_at(text, end, number)
                if said := "" if decimals or ending else self._year(text, start, end, unit):
                    out.append(Found(start, end, None, said, stop=stop))
                    continue
                if said := self._cents(number, decimals, unit) or (
                    "" if unit else self._before_noun(text, end, number)
                ):
                    joined = said.endswith("'")
                    out.append(Found(start, end + joined, None, said, stop=stop))
                    continue
                if said := "" if ending else self._range_part(m, number, decimals, unit, end):
                    out.append(Found(start, end, None, said, stop=stop))
                    continue
                key = (number, decimals, unit, ending)
                if language.before_nouns and m["ending"] in language.short:
                    # "A 10-km run".
                    noun = language.unit(language.short[m["ending"]][0], "other", "attributive")
                    out.append(Found(start, end, None, f"{language.say(language.first, number, decimals)}-{noun}"))
                    continue
                if language.before_nouns and unit and not ending and not re.match(rf"{SPACE}?{LETTER}", text[end:]):
                    # No noun follows, so it is "five minutes" and never "five minute".
                    noun = language.unit(unit, "one" if number == 1 and not decimals else "other", "")
                    said = f"{language.say(language.first, number, decimals)} {noun}"
                    out.append(Found(start, end, None, said, stop=stop))
                    continue
                if language.year_span and "," in m["digits"] and not unit and not ending:
                    # "1,995" is never a year.
                    out.append(Found(start, end, None, language.say(language.first, number, decimals) or digits))
                    continue
                if not ending and end == m.end() and self._stands_before(text, end):
                    # "3D" and "5G".
                    said = language.say(language.first, number, decimals) or digits
                    out.append(Found(start, end, None, said + " "))
                    continue
                # "255-ФЗ" and "10-A": letters that are no ending stay as they are, and so does the stop in "5,5. Dann".
                if ending and not language.choices(key):
                    end = m.start("ending") - 1 if m["ending"] else m.start("glued") if m["glued"] else end - 1
                    key = (number, decimals, "", "")
                out.append(Found(start, end, key, stop=stop))
        return sorted([*out, *times])

    def _range_part(self, found: re.Match[str], number: int, decimals: str, unit: str, end: int) -> str:
        """What the other end of a range tells: "1914-1918" are years, "$10-$20" are "ten dollars to twenty dollars"."""
        language, text = self.language, found.string
        if not language.year_span:
            return ""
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

    def _stands_before(self, text: str, at: int) -> bool:
        """Whether letters that follow the digits at once are a word of their own: "3D", "2x", French "21ans"."""
        letters = re.compile(rf"{LETTER}+").match(text, at)
        if not letters:
            return False
        latin = letters[0][0].isascii()
        if letters[0] in {"x", "х"} or (latin and (letters[0][0].isupper() or self.language.cyrillic)):
            return True
        return len(letters[0]) > 1 and not self.language.joins_words

    def _scale_at(self, text: str, at: int) -> re.Match[str] | None:
        scale = self.scale.match(text, at)
        rule = scale and self.language.short_if.get(scale["scale"])
        return scale if not rule or rule.match(text, scale.end("scale")) else None

    def _count_noun(self, text: str, start: int, end: int) -> str:
        """The case of the unit: "a $2 million grant" has "dollar", "$2 million" has "dollars"."""
        after = re.match(rf"{SPACE}({LETTER}+)", text[end:]) if self.language.before_nouns else None
        article = re.search(
            rf"(?<!\w)(?:an?|the|this|that|its|his|her|their|our|my|another){SPACE}$", ahead(text, start)
        )
        stays = {"in", "of", "for", "on", "to", "from", "by", "at", "and", "or", "a", "per", "was", "is", "that"}
        return "attributive" if after and article and after[1] not in stays else ""

    def _big_money(self, number: int, decimals: str, big: str, sign: str, case: str = "") -> str:
        """Money before a big word: "R$ 3 milhões" is said "três milhões de reais"."""
        language = self.language
        noun = language.unit(language.short[sign][0], "other", case) or ""
        return f"{language.say(language.counting, number, decimals)} {big} {language.after_million(noun)}"

    def _year(self, text: str, start: int, end: int, unit: str) -> str:
        """A year after a month or a season is a genitive: "5 мая 1985 г.", "летом 1986"."""
        language, digits = self.language, re.match(r"(?:1[89]|20)\d\d(?!\d)", text[start:end])
        word = re.search(rf"({LETTER}+){SPACE}$", ahead(text, start))
        if not digits or not word or word[1].lower() not in language.before_year or unit not in {"", "duration-year"}:
            return ""
        # "В мае 2000 рублей" counts them.
        if digits[0].endswith("00") and not unit and not text[end:].startswith(f" {language.date_noun}"):
            return ""
        said = language.ordinal(int(digits[0]), "masculine", "genitive")
        return f"{said} {language.date_noun}" if said and unit else said

    def _cents(self, number: int, decimals: str, unit: str) -> str:
        """Money with two decimals: "3,50 €" is "trois euros cinquante"."""
        language = self.language
        if not language.cents or not unit.startswith("x-") or len(decimals) != 2:
            return ""
        cents, names = int(decimals), language.cents.get(unit, language.cents)
        name = names.get("one" if decimals == "01" else "other", "")
        if language.before_nouns:
            small = f"{language.say(language.first, cents)}{name}"
            count = language.unit(unit, language.plural(number), "")
            return f"{language.say(language.first, number)} {count}{language.cents['join']}{small}" if number else small
        whole = language.choices((number, "", unit, ""))
        said = language.say(language.counting if name else language.first, cents)
        return f"{whole[0]}{language.cents['join']}{said}{name}"

    def _before_noun(self, text: str, end: int, number: int) -> str:
        """A round million before a noun: "1 000 000 habitants" is "un million d'habitants"."""
        language = self.language
        if "noun" not in language.million_join or not number or number % 10**6:
            return ""
        noun = re.match(rf"{SPACE}(?=(?:{language.million_join['noun']}))({LETTER}+)", text[end:])
        said = noun and f"{language.say(language.counting, number)} {language.after_million(noun[1])}"
        return said[: -len(noun[1])].rstrip() if noun and said else ""

    def _times(self, text: str) -> list[Found]:
        """Times that have one form only: "9h30" is "neuf heures trente", "alle 9.30" is "alle nove e trenta"."""
        out, language = [], self.language
        join, named, zero = (language.clock_form.get(name) for name in ("join", "hour", "zero"))
        for m in self.clock.finditer(text):
            start = m.start("hour") if m["hour"] else m.start("dotted")
            hour, minute = int(m["hour"] or m["dotted"]), int(m["minute"] or m["after"])
            if hour > 24:
                continue
            said = language.say(language.clock_table, hour) or str(hour)
            if named is True or (named and not minute):
                said += f" {language.unit('duration-hour', language.plural(hour), '')}"
            half = re.sub(r"[^apm]", "", (m["half"] or "").lower())
            if not minute and not half:
                said += language.clock_form.get("whole", "")
            if minute:
                less = f"{zero if isinstance(zero, str) else language.say(language.first, 0)} "
                less = less if zero and minute < 10 else ""
                said += f"{join}{less}{language.say(language.clock_form.get('minutes', language.first), minute)}"
            said += f" {half.upper()}" if half else ""
            out.append(Found(start, m.end(), None, said, stop=(m["half"] or "").endswith(".")))
        return out

    def _joined(self, number: int) -> str:
        """The first part of a word such as "10-річний"."""
        said = self.language._write(self.language.prefix, number) if self.language.prefix else None  # noqa: SLF001
        return self.language.tidy(said) if said else ""

    def _romans(self, text: str) -> list[Found]:
        out: list[Found] = []
        kind = ""
        for m in self.roman.finditer(text):
            number = from_roman(m["digits"])
            unit, end, stop = self._unit_at(text, m.end(), number, roman=True)
            dot = int(bool(self.language.mark) and re.match(rf"\.{SPACE}{LETTER}", text[m.end() :]) is not None)
            noun = re.match(rf"{SPACE}({LETTER}+)", text[m.end() + dot :])
            if unit and any(
                len(short) > 1
                for short in self.language.units[unit]["short"]
                if short.rstrip(".") in text[m.end() : end]
            ):
                out.append(Found(m.start(), end, (number, "", unit, "o"), stop=stop))
            elif self.language.suffixes:
                word = re.search(rf"({LETTER}{{3,}}) $", ahead(text, m.start()))
                suffix = re.compile(rf"'{LETTER}").match(text, m.end())
                if roman(number) != m["digits"]:
                    continue
                if dot and noun and (len(m["digits"]) > 1 or noun[1].lower() in self.language.roman_before):
                    out.append(Found(m.start(), m.end() + 1, None, self.language.ordinal(number, "", "")))
                elif (suffix and m["digits"] != "I") or (len(m["digits"]) > 1 and word and not word[1].isupper()):
                    out.append(Found(m.start(), m.end(), None, self.language.say(self.language.first, number) or ""))
            elif self.language.roman_ordinals_to:
                before = re.search(rf"({LETTER}+)\.?{SPACE}$", ahead(text, m.start()))
                linked = bool(out) and text[out[-1].end : m.start()].strip() in self.language.joins | {",", "-", "–"}
                kind = self._roman_kind(m, before[1] if before else "", noun[1] if noun else "", kind if linked else "")
                if kind == "o":
                    suffix = m.groupdict().get("suffix") or ""
                    key = (number, "", "", suffix)
                    out.append(
                        Found(m.start(), m.end(), key if suffix and self.language.choices(key) else (*key[:3], "o"))
                    )
                elif kind and (said := self._after_noun(number, kind)):
                    out.append(Found(m.start(), m.end(), None, said))
            elif (noun and noun[1].lower() in self.language.roman_before) or (
                (len(m["digits"]) > 1 and re.search(LETTER + r"{3,} $", ahead(text, m.start())))
                or (self.language.roman_alone and self._alone(m))
            ):
                out.append(Found(m.start(), m.end() + dot, (number, "", "", "o")))
        return out

    def ranges(self, text: str, place: Found) -> bool:
        """Whether a dash before this place means "to"."""
        hour = rf"(?:\d{{1,2}}:[0-5]\d(?:{SPACE}?[AaPp]\.?[Mm]\b\.?)?|\d{{1,2}}{SPACE}?[AaPp]\.?[Mm]\b\.?)"
        if re.search(rf"(?<![\d:.]){hour}(?:{SPACE}[A-Z]{{3,4}})?{SPACE}?[-–—]{SPACE}?$", ahead(text, place.start)):
            return re.match(hour, text[place.start :]) is not None
        one = re.search(
            rf"(?:({LETTER}+)\W{{1,2}})?(?<![\d.,:/-])(\d[\d.,]*){SPACE}?(?:%|{LETTER}{{1,3}}|°[CF]?)?{SPACE}?[-–]{SPACE}?$",
            ahead(text, place.start),
        )
        sign = either(self.language.signs)
        two = re.match(rf"(?:{sign})?\W{{0,2}}(\d[\d.,]*)(?![-–\d])(?:{SPACE}({LETTER}+))?", text[place.start :])
        if not one or not two or one[2][0] == "0" or len(one[2]) == 3 < len(two[1]) == 4:
            return False
        low, high = (float(re.sub(r"\D", "", n.rstrip(".,")) or 0) for n in (one[2], two[1]))
        score = {(one[1] or "").lower()} & self.language.scores or {(two[2] or "").lower()} & self.language.scored
        return low < high and not (score and high < 200)

    @staticmethod
    def _alone(found: re.Match[str]) -> bool:
        """A Roman number by its letters alone, in an alphabet without them: "Петр I", but not "iPhone X" or "I am"."""
        text = found.string
        beside = text[max(0, found.start() - 2) : found.start()] + text[found.end() : found.end() + 2]
        return (
            found["digits"] != "X"
            and roman(from_roman(found["digits"])) == found["digits"]
            and beside.strip() != ""
            and not re.search(r"[A-Za-z]", beside)
        )

    def _roman_kind(self, found: re.Match[str], before: str, noun: str, last: str) -> str:
        """How to say it: "o" is an ordinal before its noun ("XXI secolo"), the rest stands after one ("Luis XIV")."""
        language, digits = self.language, found["digits"]
        if roman(from_roman(digits)) != digits:
            return ""
        if suffix := found.groupdict().get("suffix"):
            return "o" if language.ends_roman(from_roman(digits), suffix) else ""
        # "Francisco I. Madero" has an initial.
        if len(digits) == 1 and re.match(rf"\.{SPACE}[^\W\d_a-z]", found.string[found.end() :]):
            return ""
        after = re.compile(rf"(?:'|{SPACE})({LETTER}+)").match(found.string, found.end())
        if digits == "I" and after and after[1].lower() in language.not_after_one:
            return ""
        if language.ruler_article and before and before[0].islower() and len(digits) == 1:
            return ""
        if known := language.roman_after.get(before.lower()) or language.rulers.get(before) or last:
            return known
        if noun.lower() in language.roman_before:
            return "o"
        if len(digits) < 2 or (language.ruler_article and digits in language.not_roman):
            return ""
        return "o" if noun and (not before or before.lower() in language.roman_articles) else "count"

    def _after_noun(self, number: int, kind: str) -> str | None:
        language = self.language
        if kind == "ruler" and number <= language.roman_ordinals_to:
            return language.ruler_article + language.ordinal(number, "", "")
        if kind != "count" and number <= language.roman_ordinals_to:
            for table, (ordinal, gender, case, _) in language.tables.items():
                if ordinal and gender == kind and not case and "plural" not in table:
                    return language.say(table, number)
        return language.say(language.first, number)


class Model(Protocol):
    """What a reader needs from the model, with PyTorch or without."""

    def read_options(self, letters: np.ndarray) -> np.ndarray: ...

    def read_places(self, letters: np.ndarray, spans: np.ndarray) -> np.ndarray: ...


class Picked(NamedTuple):
    options: list[str]
    vectors: np.ndarray


class Piece(NamedTuple):
    """A part of the text as it is said. `written` is what stood there, "" for text that stays as it was."""

    said: str
    written: str = ""
    # Every option of the model and its share, the best one first.
    options: tuple[tuple[str, float], ...] = ()


class Reader:
    def __init__(self, language: Language, model: Model | None = None, letters: Letters | None = None) -> None:
        self.language, self.model, self.letters = language, model, letters
        self.finder = Finder(language)
        self.known: dict[Key, Picked | None] = {}

    def _options(self, key: Key) -> Picked | None:
        if key not in self.known:
            options = self.language.choices(key)
            self.known[key] = None
            if options:
                letters = np.zeros((len(options), max(5, *map(len, options))), np.int64)
                for i, option in enumerate(options):
                    letters[i, : len(option)] = self.letters.encode(option)
                self.known[key] = Picked(options, self.model.read_options(letters))
        return self.known[key]

    def _pick(self, text: str, places: list[tuple[int, int, Key]]) -> list[list[tuple[str, float]]]:
        """The options for each place with their shares, the best one first."""
        if not self.model or not self.letters:
            return [[(said, 1.0) for said in self.language.choices(key)[:1]] for _, _, key in places]
        out = []
        for first, last in self._parts(text):
            inside = [(start - first, end - first, key) for start, end, key in places if first <= start < last]
            if inside:
                out += self._pick_in(text[first:last], inside)
        return out

    @staticmethod
    def _parts(text: str) -> list[tuple[int, int]]:
        """A long text in parts of whole sentences, each about as long as the training sentences."""
        if len(text) <= LONGEST:
            return [(0, len(text))]
        out = [(0, 0)]
        for stop in [*(m.end() for m in re.finditer(r"[.!?…][\"»”')]*\s+(?=[^\W\d_a-z])|\n+", text)), len(text)]:
            start, end = out[-1]
            if stop - start <= LONGEST or start == end:
                out[-1] = (start, stop)
            else:
                out.append((end, stop))
        return out

    def _pick_in(self, text: str, places: list[tuple[int, int, Key]]) -> list[list[tuple[str, float]]]:
        letters = self.letters.encode(text).astype(np.int64)[None]
        spans = np.array([(0, start, end - 1) for start, end, _ in places])
        out = []
        for vector, (_, _, key) in zip(self.model.read_places(letters, spans), places, strict=True):
            if not (offered := self._options(key)):
                out.append([])
                continue
            scores = offered.vectors @ vector / len(vector) ** 0.5
            shares = np.exp(scores - scores.max())
            order = np.argsort(-scores, kind="stable")
            out.append([(offered.options[i], float(shares[i] / shares.sum())) for i in order])
        return out

    def read(self, text: str) -> str:
        return "".join(piece.said for piece in self.pieces(text))

    def pieces(self, text: str) -> list[Piece]:
        text = self.finder.prepare(text)
        found = self.finder.find(text)
        asked = [(p.start + p.minutes, p.end, p.key) for p in found if p.key]
        picked = iter(self._pick(text, asked) if asked else [])
        out, position = [], 0
        for place in found:
            out.append(Piece(text[position : place.start]))
            position, written = place.end, text[place.start : place.end]
            options = next(picked) if place.key else []
            said = (options[0][0] if options else written) if place.key else place.said
            if place.minutes and place.key:
                said = self._minutes(place.key[0], said)
            elif place.space:
                said += " "
            elif place.stop and re.match(r"\s*$|\s+[^\W\d_a-z]", text[place.end :]) and self._ends(text, place.end):
                said += "."
            if self.language.range_word and self.finder.ranges(text, place):
                out[-1] = Piece(out[-1].said.rstrip(" \u00a0-–") + f" {self.language.range_word} ")
            elif re.search(r"\d(?:%|°[CF]?)?[–-]$", ahead(text, place.start)):
                out[-1] = Piece(out[-1].said[:-1] + " ")
            if not place.start or re.search(r"[.!?…]\s+$", ahead(text, place.start)):
                said = self.language.capital(said)
            out.append(Piece(said, written, tuple(options)))
        return [piece for piece in [*out, Piece(text[position:])] if piece.said or piece.written]

    @staticmethod
    def _ends(text: str, at: int) -> bool:
        rest = text[at:].lstrip()
        return not rest or rest[0].isupper()

    def _minutes(self, minutes: int, said: str) -> str:
        if not minutes:
            return ""
        zero = self.language.say(self.language.first, 0)
        return f" {zero} {said}" if minutes < 10 else f" {said}"
