"""What Ukrainian, Russian, Polish and Czech write alike, brought to words that the common code reads.

Days such as "27.12" where decimals have a comma, lists of weekdays ("Пн - басейн, ср - англійська"), "x4", "50% rabat",
"до 15." and the long numbers of contracts. The words of each language are in its rules.py.
"""

import re
from typing import TYPE_CHECKING

from .rules import LETTER, SPACE, ahead, either

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from .language import Language

# A letter that is not a capital one in any of the four languages.
SMALL = r"[^\W\d_A-ZА-ЯЁІЇЄҐÁČĎÉĚÍŇÓŘŠŤÚŮÝŽŁŚŹŻ]"
DAY, MONTH = r"(0?[1-9]|[12]\d|3[01])", r"(0[1-9]|1[0-2])"
METERS = r"stan\w*|licznik\w*|odczyt\w*|stav\w*|elektroměr\w*|стан\w*|лічильник\w*|показ\w*|сч[её]тчик\w*"
CLOCK = r"\d{1,2}[:.][0-5]\d(?!\d)"
# From this day on "27.12 або 28.12" are no versions: "Python 3.10 або 3.12".
NO_VERSION = 13
LAST_DAY = 31
TIMES_BEFORE = re.compile(
    rf"(\w+|[%.)])( [xх×]|(?<=%) [xх×] |(?<=ks|Kč|шт|zł) [xх×] )(1\d|2[0-4]|[1-9])(?!\d)"
    rf"(?=\s*$|[;)!?]|,(?!\d)|\.(?:\s|$)|{SPACE}{SMALL}{{4}})"
)
# "bmw x5": a car or a telephone, not five of them.
NAMED_X = {"bmw", "бмв", "mi", "xiaomi", "redmi", "poco", "honor", "galaxy", "nokia", "iphone", "vivo", "jaguar"}
TIMES_AFTER = re.compile(r"(?<![\w.,/-])(\d{1,3},\d{1,2}) ?[xXхХ×](?![\w,.]*\w| ?\d)")
GLUED_SIZE = re.compile(rf"(?<={LETTER}{{3}})[-–](?=\d{{1,4}} ?[xхXХ×] ?\d)")
# The number of a verse and of a chapter at the start of a line: "1 5 Nikt się nie ostoi".
VERSE = re.compile(rf"(?m)^([1-9]\d?) ([1-9]\d?) (?=[^\W\d_a-z]{LETTER}+ {LETTER}+)")
# "61 1090 1014 0000 0712 1981 2874"
ACCOUNT = re.compile(r"(?<![\w.,/-])\d{2}(?: \d{4}){6}(?![\w/-]| ?\d)")


BARE_HOUR = re.compile(
    rf"(?<={LETTER}{{5}} )(?<!перед )(?<!після )(?<!близько )(?<!około )(?<!przed )(1?[1-9]|10|2[0-3]):(00|"
    rf"[1-5]\d)(?=\s*$|[,;])"
)
TILL_MIDNIGHT = re.compile(r"(?<![\w:.])(\d{1,2}:[0-5]\d) ?[-–—] ?00:00(?![\d:])")


class Days:
    """Days and months written with a full stop between them, after words that ask for a day."""

    def __init__(self, language: Language, before: str, names: str, follow: str, joins: str, amounts: str) -> None:
        """`before` are prepositions, `names` other words before a day, `follow` the words that go on after it.

        `joins` stand between two days, and after `amounts` a number is no day: "виріс на 5.12".
        """
        self.language, self.amounts = language, re.compile(rf"(?i)(?<!\w)(?:{amounts})[^.!?\n]{{0,40}}$")
        # In Czech the full stop after a month belongs to the day.
        stop = r"\.$" if language.date.startswith("d.") else r"\.(?:\s|$)"
        ends = (
            rf"(?:\.(?={SPACE}{SMALL})|(?=\s*$|[;:!?)]|,(?!\d)|{stop}"
            rf"|{SPACE}?[-–—]{SPACE}(?!\d)|{SPACE}(?:{follow})(?!\w)))"
        )
        self.after = re.compile(rf"(?<!\w)(?<!\d\.\d\d )((?i:(?:{before})|(?:{names}),?) ){DAY}\.{MONTH}{ends}")
        self.names = re.compile(rf"(?i:{names}|{METERS}),? $")
        # The reading of a meter: "Стан лічильника 30.11"
        self.label = re.compile(rf"(?<![\w.])((?i:{METERS}) ){DAY}\.{MONTH}(?=:(?:\s|$))")
        self.pair = re.compile(
            rf"(?<![\w.,/:-]){DAY}\.{MONTH}((?: (?:{joins})|,) ){DAY}\.{MONTH}(?![\w%°]|[.,:]\d|{SPACE}?[%°$€₴₽])"
        )

    def read(self, text: str) -> str:
        if "." not in text:
            return text
        text = self.pair.sub(self._pair, text)
        text = self.after.sub(self._day, text)
        return self.label.sub(self._day, text)

    def _day(self, found: re.Match[str]) -> str:
        if self.amounts.search(ahead(found.string, found.start(2))):
            return found[0]
        if self.names.match(found[1]):
            # "Концерт 16.09" is on that day, whatever its case: "шістнадцятого вересня".
            day = self.language.ordinal(int(found[2]), "masculine", "genitive")
            return f"{found[1]}{day} {self.language.months[int(found[3]) - 1]}"
        return f"{found[1]}{self._said(found[2], found[3])}"

    def _pair(self, found: re.Match[str]) -> str:
        if max(int(found[1]), int(found[4])) < NO_VERSION or self.amounts.search(ahead(found.string, found.start())):
            return found[0]
        return f"{self._said(found[1], found[2])}{found[3]}{self._said(found[4], found[5])}"

    def _said(self, day: str, month: str) -> str:
        stop = "." if self.language.date.startswith("d.") else ""
        return f"{int(day)}{stop} {self.language.months[int(month) - 1]}"


class Weekdays:
    """Short names of days that begin the parts of a list; one alone may be another word: "ср." and Czech "ne"."""

    def __init__(
        self, language: Language, weak: Iterable[str] = (), goes_on: str = "", *, by_hour: bool = False
    ) -> None:
        """`weak` are the shorts that are words too, `goes_on` what follows one of them only as a day.

        `by_hour`: the clock is said with ordinals, which stand in the nominative in such a list.
        """
        week = language.everyday["week"]
        self.language, self.goes_on, self.by_hour = language, re.compile(goes_on), by_hour
        self.weak = frozenset(weak)
        self.asks_more = {*self.weak, "ср"}
        self.names = {
            short: name
            for shorts, name in zip(week["short"], week["names"], strict=True)
            for short in shorts.split("|")
        }
        token = rf"(?i:{either([*self.names])})"
        joined = rf"(?:[-–—]|{week.get('to', '(?!)')})"
        self.day = re.compile(
            rf"(?:(?m:^)|(?<=[,;/|•(])|(?<=[,;|•.!?]{SPACE})|(?<=[-–•*]{SPACE}))(?P<day>{token})(?![\w'’])(?P<stop>\.?)"
            rf"(?={SPACE}?(?P<next>{CLOCK}|[-–—:]{SPACE})|[\s,;/|:)]|$)(?!{SPACE}?{joined}{SPACE}?{token}(?!\w))"
        )
        self.span = re.compile(rf"(?<!\w){token}\.?{SPACE}?{joined}{SPACE}?{token}(?!\w)")
        self.asked = [
            (
                re.compile(
                    rf"(?<!\w)((?:{week[words]}) )"
                    rf"(?P<day>{token})(?![\w'’-]|\?\w)(?:\.(?=[,;)]|{SPACE}(?:\d|{SMALL})))?"
                    rf"(?: (?P<and>{week['and']}) (?P<other>{token})(?![\w'’-]))?"
                ),
                week[names],
            )
            for words, names in (("in", "in_names"), ("of", "of_names"))
        ]
        # Two days of one job: "вт. і чт." has no hour of its own.
        self.pair = re.compile(
            rf"(?<!\w)(?P<day>{token})\.? (?P<and>{week['and']}) (?P<other>{token})(?![\w'’-])"
            rf"(?:\.(?=[,;)]|{SPACE}(?:\d|{SMALL})))?"
        )
        self.order = {short: n for n, shorts in enumerate(week["short"]) for short in shorts.split("|")}
        self.from_to = re.compile(rf"(?<!\w)((?i:з|із|с|со|od) )({token}) ((?:по|до|do) )({token})(?![\w'’-])")
        self.hour = re.compile(rf"(?m)^(?P<day>{token})(?={SPACE}{CLOCK})")
        self.first = re.compile(rf"(?m)^(?P<day>{token})\.(?!{SPACE}?{joined})(?={SPACE}[^\n]*?(?<!\d){CLOCK})")

    def read(self, text: str) -> str:
        text = self.from_to.sub(self._from_to, text)
        for asked, names in self.asked:
            text = asked.sub(lambda m, names=names: self._asked(m, names), text)
        text = self.pair.sub(self._two, text)
        return "\n".join(map(self._line, text.split("\n")))

    def _from_to(self, found: re.Match[str]) -> str:
        week = self.language.everyday["week"]
        first, last = (self.order[found[n].lower()] for n in (2, 4))
        names = week["in_names" if found[3] == "по " else "of_names"]
        return f"{found[1]}{week['of_names'][first]} {found[3]}{names[last]}"

    def _two(self, found: re.Match[str]) -> str:
        day, other = found["day"], found["other"]
        if self.weak & {day.lower(), other.lower()} or self.order[day.lower()] >= self.order[other.lower()]:
            return found[0]
        return f"{self._name(day)} {found['and']} {self._name(other)}"

    def _asked(self, found: re.Match[str], names: list[str]) -> str:
        """The day in "v so v 9": a weak one only with an hour, a part of the day or a stop after it."""
        day, rest = found["day"].lower(), found.string[found.end("day") :]
        # "z SB w Sosnowcu" is a name, and "мощность в Вт" are watts.
        if (
            found["day"].isupper()
            or (found["day"] == "Вт" and not re.match(r" \w+ \d", rest))
            or (day in self.asks_more and not self.goes_on.match(rest))
        ):
            return found[0]
        said = f"{found[1]}{names[self.order[day]]}"
        return f"{said} {found['and']} {names[self.order[found['other'].lower()]]}" if found["other"] else said

    def _sure(self, found: re.Match[str]) -> bool:
        return found["day"].lower() not in self.weak or bool(found["next"])

    def _line(self, line: str) -> str:
        spans = [m.span() for m in self.span.finditer(line)]
        days = [m for m in self.day.finditer(line) if not any(a <= m.start() < b for a, b in spans)]
        sure = {m["day"].lower() for m in days if self._sure(m)}
        if len(sure) + bool(spans) > 1 or len({m["day"].lower() for m in days}) > 2:
            # "Ne" without a time or a dash is a day only where it has a capital: "So a Ne", not "ne".
            days = [m for m in days if self._sure(m) or m["day"][0].isupper()]
            for m in reversed(days):
                line = line[: m.start()] + self._name(m["day"]) + line[m.end() :]
            return self._hours(line)
        line = self.hour.sub(lambda m: m[0] if m["day"].lower() in self.weak else self._name(m["day"]), line)
        named = self.first.sub(lambda m: self._name(m["day"]), line)
        return self._hours(named) if named != line else line

    def _hours(self, line: str) -> str:
        """The bare hour in "Вт. басейн 18:00"."""
        return BARE_HOUR.sub(self._hour, line) if self.by_hour else line

    def _hour(self, found: re.Match[str]) -> str:
        minutes = f" {self.language.unbent(int(found[2]))}" if int(found[2]) else ""
        return self.language.ordinal(int(found[1]), "feminine", "") + minutes

    def _name(self, short: str) -> str:
        name = self.names[short.lower()]
        return f"{name[0].upper()}{name[1:]}" if short[0].isupper() else name


def times(language: Language, text: str, before: str, after: str) -> str:
    """Say "x4" as `before` and four, and "5,75x" as the number and `after`."""
    text = GLUED_SIZE.sub(" - ", text)
    text = TIMES_BEFORE.sub(
        lambda m: (
            m[0] if m[1].lower() in NAMED_X or m[1][:1].isdigit() else f"{m[1]} {before} {language.unbent(int(m[3]))}"
        ),
        text,
    )
    return TIMES_AFTER.sub(rf"\1 {after}", text)


def digits(language: Language, number: str) -> str:
    return " ".join(language.unbent(int(digit)) for digit in re.findall(r"\d", number))


def numbers(language: Language, text: str, named: str) -> str:
    """The long number of a contract or an account digit by digit, and a chapter with its verse as two counts."""
    text = ACCOUNT.sub(lambda m: ", ".join(digits(language, group) for group in m[0].split()), text)
    # "UA213223130000026007233566001"
    text = re.sub(r"(?<!\w)([A-Z]{2})(\d{2}(?: ?\d){10,28})(?!\w)", lambda m: f"{m[1]} {digits(language, m[2])}", text)
    named = rf"(?<!\w)((?:{named})(?::|\.)? ?)(\d{{7,}})(?=\s*$|[,;)]|[.:](?:\s|$)|{SPACE}{LETTER}{{1,3}}{SPACE})"
    text = re.sub(named, lambda m: f"{m[1].rstrip()} {digits(language, m[2])}", text)
    return VERSE.sub(
        lambda m: f"{language.capital(language.unbent(int(m[1])))} {language.unbent(int(m[2]))} ",
        text,
    )


def deadlines(text: str, asks: str, ordinal: Callable[[int], str]) -> str:
    """The day in "Сплатити до 15.", which nothing but the verb before it tells from a count."""
    day = (
        rf"(?i)(?<!\w)((?:{asks})[^\d.!?\n]{{0,40}}(?<!\w)(?:до|do) )([1-9]|[12]\d|3[01])"
        rf"(?:\.(?=[,;)])|"
        rf"(?=\.?(?:[,;!?)]|\s*$)|\.{SPACE}[^\W\d_a-z]))"
    )
    return re.sub(day, lambda m: m[1] + ordinal(int(m[2])), text)


def midnight(text: str, start: str, till: str) -> str:
    """Say "12:00-00:00" as from noon `till` midnight."""
    return TILL_MIDNIGHT.sub(rf"{start} \1 {till}", text)


def between(text: str, word: str, calls: str, say: Callable[[int], str]) -> str:
    """The two hours in "подзвони між 7 та 8", which only the verb tells from two counts."""
    hours = (
        rf"((?i:{calls})[^\d.!?\n]{{0,40}}(?<!\w){word} )([1-9]|1\d|2[0-4])"
        r" (та|і|и|a) ([1-9]|1\d|"
        rf"2[0-4])(?=\s*$|[.,!?;)](?!\d))"
    )
    return re.sub(hours, lambda m: f"{m[1]}{say(int(m[2]))} {m[3]} {say(int(m[4]))}", text)


def per_cents(text: str, nouns: Iterable[tuple[str, str]], stem: Callable[[int], str]) -> str:
    """Say "z 50% rabatem" as one adjective; "50% rabatu" is a part of it and stays."""
    for noun, ending in nouns:
        found = re.compile(rf"(?<![\w.,/–-])(?<!\d )(\d{{1,3}}) ?%\*? (?=(?:{noun})(?!\w))")
        text = found.sub(lambda m, ending=ending: f"{said}{ending} " if (said := stem(int(m[1]))) else m[0], text)
    return text


def taken(
    text: str, start: int, end: int, options: list[tuple[str, float]], verbs: re.Pattern[str], people: re.Pattern[str]
) -> list[tuple[str, float]]:
    """Say "Скинь 1500 грн" with "одну тисячу": one of the feminine words after a verb that takes it."""
    if not options or not options[0][0].startswith("одна "):
        return options
    if not verbs.search(ahead(text, start)) or people.match(text, end):
        return options
    said = re.sub(r"^одна (\w+?)(?:ая|а)(?!\w)", lambda m: f"одну {m[1]}{'ую' if 'ая' in m[0] else 'у'}", options[0][0])
    best = next((option for option in options if option[0] == said), None)
    return [best, *(option for option in options if option is not best)] if best else options


def short_months(language: Language, text: str, shorts: dict[str, int]) -> str:
    """Say "12 січ. о 15:00" with the whole month: its full stop ends no sentence."""
    stop = "." if language.date.startswith("d.") else ""
    # Without a full stop "5 лип" may be lime trees; "19 січ 2022" has its own way, which adds the word for the year.
    ends = rf"(?:\.(?=[,;)]| (?:\d|{SMALL}))|(?= (?:19|20)\d\d ?[рrг]\.))"
    day = rf"(?<![\w.,/:-]){DAY}{re.escape(stop)} ({either(shorts)})(?!\w){ends}"
    return re.sub(day, lambda m: f"{m[1]}{stop} {language.months[shorts[m[2]] - 1]}", text)


def below_zero(language: Language, text: str, start: str) -> str:
    """The genitive in "від -4 до -6 градусів": one minus alone does not tell the common code the case."""
    genitive = next((n for n, about in language.tables.items() if not about[0] and about[2] == "genitive"), "")
    minus = language.minus
    part = r"[-–−](\d{1,3})(?=%s)"

    def said(number: str) -> str:
        return f"{minus} {language.say(genitive, int(number))}"

    first = re.compile(rf"(?<!\w)((?i:{start}) ){part % ' (?:до|do) [-–−]?[0-9]'}")
    last = re.compile(
        rf"(?<!\w)((?i:{start}) {minus} [^\W\d_]+(?: [^\W\d_]+)? (?:до|do) ){part % '[,;.!?](?![0-9])|$| [^0-9°%]'}"
    )
    if not genitive or not first.search(text):
        return text
    text = first.sub(lambda m: m[1] + said(m[2]), text)
    return last.sub(lambda m: m[1] + said(m[2]), text)


def prices(language: Language, text: str, money: str, many: str) -> str:
    """Say "2 тис. грн/міс." as money for a month, and drop the full stop of the unit inside a sentence."""
    per = language.per_money
    units = either(per)
    text = re.sub(rf"((?:{money})/(?:{units}))\.(?=[,;)]| {SMALL})", r"\1", text)
    return re.sub(
        rf"((?:тис|тыс|млн|tys|mln|tis|mil)\.?) (?:{money})/({units})(?!\w)",
        lambda m: f"{m[1]} {many} {per[m[2]]}",
        text,
    )


def priced(
    text: str, start: int, options: list[tuple[str, float]], nouns: re.Pattern[str], plain: str
) -> list[tuple[str, float]]:
    """The price right after what it is for: "доставка 1800 ₽" has the number as it is counted, `plain`."""
    if not nouns.search(ahead(text, start)):
        return options
    best = next((option for option in options if option[0].startswith(plain)), None)
    return [best, *(option for option in options if option is not best)] if best else options
