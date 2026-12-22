"""What people type every day: sums, telephone numbers, days of the week and codes, brought to words early."""

import re
from functools import partial
from typing import TYPE_CHECKING

from .rules import SPACE, ahead
from .written import from_roman

if TYPE_CHECKING:
    from .language import Language

# Words in all languages after which groups of digits are a telephone number: "Tel. 512 304 778".
CALLS = re.compile(
    r"(?i)(?<!\w)(?:tel|tél|тел|phone|call|dial|fax|факс|mobil|моб|cell|номер|nummer|numer|número|numero|numéro|nomor|numara"
    r"|číslo|infolin|hotline|zadzw|dzwo|volejte|volat|zavol|ruf|appel|llam|llám|chiam|lig(?:a|ar|ue|uem)(?!\w)|whatsapp"
    r"|viber|telegram|sms|hubungi|telp|hp(?!\w)|wa(?!\w)|звон|дзвон|телеф|telef)\w*[^\d\n]{0,25}$"
)
# And words after which a number is a code: "Ihr Code ist 482 917".
CODES = re.compile(
    r"(?i)(?<!\w)(?:\w{0,14}code|код(?!екс|иф)|kod(?!im|ek|yf)|kód|código|codice|pin(?!\w)|otp|пароль|hasło|heslo"
    r"|passwor[dt]|kennwort|contraseña|clave|senha|sandi|şifre)\w{0,4}(?!\w)[^\d\n.!?|]{0,25}$"
)
# After "No." only a long number is no count: "Il pacco n. 4471902".
NAMES = re.compile(
    r"(?i)(?<!\w)(?:n\.|n[r°º]\.?|no\.?|№|#|число|numero|número|numéro|nummer|numer|číslo|номер|number) ?$"
)
GROUPS = re.compile(
    r"(?<![\w.,+/:-])(?<!\d )(?:0\d{1,4} ?/ ?)?(?:\(\d{1,5}\)|(?<!\()\d{1,5})(?:[ -](?:\(\d{2,8}\)|\d{2,8})){1,5}"
    r"(?!\w|[.,:/]\d|[ -]\d| ?[%€$£₴₽°])"
)
CARD = re.compile(r"(?<![\w.,/-])\d{4}(?:[ -]\d{4}){3}(?![\w.,/-]?\d)")
LONG_CODE = re.compile(r"(?<![\w.,/-])\d{5,8}(?![\w/-]|[.,]\d| \d)")
# The end of the number of a card or an account: "XX4521", "**** 4521".
HIDDEN = re.compile(r"(?:(?<=XX)|(?<=xx)|(?<=\*\*)|(?<=\*\* )|(?<=••)|(?<=•• ))\d{4}(?![\w])")
# Four digits after a word: "PIN 7304", "Ваш код: 7304".
SHORT_CODE = re.compile(r"(?<![\w.,/-])\d{4}(?![\w/-]|[.,]\d| \d)")
# Sums: "2 + 3 × 4 = 14", "12 x 8?" and "7 × 8 − 6?"
TERM = r"(?:\d{1,3}(?:[ \u00a0]\d{3})+(?!\d)|\d+(?:[.,]\d+)?)"
SUM = re.compile(
    rf"(?<![\w.,/:-])(?<!\d[ \u00a0]){TERM}(?:{SPACE}?[-+−–×xх*:÷/]{SPACE}?{TERM})+"
    rf"(?P<equal>{SPACE}?={SPACE}?"
    rf"(?P<result>\d{{1,6}}(?![\w%°€$£₴₽²³]|[.,:/]\d|{SPACE}?[-−+–×*÷=%°€$£₴₽]|{SPACE}[^\W_]))?)?"
    r"(?![A-Za-z_:/]|[.,]\d)"
)
# A term without decimals and thousands.
PLAIN = re.compile(r"(?<![\d.,])(?<!\d[ \u00a0])\d{1,6}(?!\d|[.,]\d|[ \u00a0]\d)")
SIZE = re.compile(rf"{SPACE}?(?:[mcdk]?m|[мсдк]?м|kg|кг|px)(?!\w)")
SIGN = re.compile(rf"{SPACE}?([-+−–×xх*:÷/]){SPACE}?")
SAME = {"−": "-", "–": "-", "×": "x", "х": "x", "*": "x", "÷": ":", "/": ":"}
LETTERS = r"[A-ZА-ЯІЇЄҐ]"
# "A4", "B17", "G20" and "IB3164", but not "H2O", "WAW134M" or "10 A4", where "A" would be amperes.
CODE = re.compile(
    rf"(?<![\w./@#:&_=-])(?<!\d )({LETTERS}{{1,2}})(\d{{1,4}})(?![\w²³°'’%]|[./:@_-]\w|,\d)(?!{SPACE}?[-–]{SPACE}?\d)"
)
# "48B16" and "7Q42", but not the time "19H30" or the size "20X30".
MIXED = re.compile(
    rf"(?<![\w./@#:&_=-])(\d{{1,3}})(?![HhXxНХ])({LETTERS}{{1,2}})(\d{{1,3}})(?![\w²³°'’%]|[./:@_-]\w|,\d)"
)
# "casa2023", "FY2026", "Pb95", "ВЕСНА25"
WORD_CODE = re.compile(r"(?<![\w./@#:&_=-])([^\W\d_]{3,}|FY|Pb)(\d{1,4})(?![\w²³°'’%]|[./:@_-]\w|,\d)")
LINK = re.compile(r"\S*(?:://|www\.|@)\S*")


def _from_table(found: re.Match[str], words: list[str]) -> str:
    """Put the word for the number, the second group, in place of the first group."""
    number = int(found[2])
    if not 0 < number <= len(words):
        return found[0]
    start = found.start()
    return f"{found[0][: found.start(1) - start]}{words[number - 1]}{found[0][found.end(1) - start :]}"


class Everyday:
    def __init__(self, language: Language) -> None:
        self.language = language
        data = language.everyday
        # [what, with what], as "patterns", but before dates, times and scores are looked for.
        self.early = [(re.compile(what), by) for what, by in data.get("early", [])]
        # What the signs of a sum are called where another word joins sizes: "×" is "times" in "12 x 8 = 96".
        self.sums: dict[str, str] = data.get("sums", {})
        # Numbers with words of their own: hours after "o godzinie", months after "do 15.".
        self.tables = [
            (re.compile(what), table["words"]) for table in data.get("tables", []) for what in table["where"]
        ]
        self.counted = [re.compile(what) for what in data.get("counted", [])]
        self.spelled = [HIDDEN, *(re.compile(what) for what in data.get("spelled", []))]
        self.week = data.get("week", {})
        if self.week:
            self.names = {
                short: name
                for shorts, name in zip(self.week["short"], self.week["names"], strict=True)
                for short in shorts.split("|")
            }
            self.names |= {f"{s[0].upper()}{s[1:]}": f"{n[0].upper()}{n[1:]}" for s, n in self.names.items()}
            self.targets = dict(zip(self.week["names"], self.week.get("in_names", self.week["names"]), strict=True))
            self.targets |= {f"{s[0].upper()}{s[1:]}": f"{n[0].upper()}{n[1:]}" for s, n in self.targets.items()}
            token = "|".join(sorted(map(re.escape, self.names), key=len, reverse=True))
            self.span = re.compile(
                rf"(?<![\w.])({token})\.?{SPACE}?(?:[-–—]|{self.week.get('to', '(?!)')}){SPACE}?({token})(?!\w)\.?"
            )
            self.day = re.compile(
                rf"(?<![\w.])(?:(?P<in>{self.week.get('in', '(?!)')}) )?(?P<day>{token})(?!\w)(?P<stop>\.?)"
                r"(?P<comma>,?)"
                rf"(?={SPACE}?(?P<next>\d|[-–—] )|(?P<other>\W|$))"
            )

    def shorts(self, text: str) -> str:
        """What the data of the language says: short forms, numbers that are only counted or said digit by digit."""
        for what, by in self.early:
            text = what.sub(by, text)
        for what in self.counted:
            text = what.sub(self._counted, text)
        for what, words in self.tables:
            text = what.sub(partial(_from_table, words=words), text)
        for what in self.spelled:
            text = what.sub(lambda m: self._digits(m[0]), text)
        return text

    def _counted(self, found: re.Match[str]) -> str:
        number = int(found[0]) if found[0].isdigit() else from_roman(found[0])
        return self.language.say(self.language.first, number) or found[0]

    def prepare(self, text: str) -> str:
        if self.week:
            text, spans = self.span.subn(self._span, text)
            text = self.day.sub(lambda m: self._day(m, spans > 0), text)
        if not re.search(r"\d", text):
            return text
        if self.sums:
            text = SUM.sub(self._sum, text)
        text = re.sub(r"(?<=\w) − (?=\d)", f" {self.language.minus} ", text)
        if plus := self.language.between.get("+"):
            # "13 000 Kč + energie"
            text = re.sub(r"(?<=[\w.€$%)]) \+ (?=[^\W\d_]{2})", f" {plus} ", text)
        text = CARD.sub(lambda m: ", ".join(self._digits(part) for part in re.findall(r"\d+", m[0])), text)
        text = GROUPS.sub(self._called, text)
        return SHORT_CODE.sub(self._short_code, LONG_CODE.sub(self._code, text))

    def codes(self, text: str) -> str:
        """The number in a code such as "B17", "48B16" or "casa2023" is a count of its own."""
        links = LINK.findall(text)
        parts = [self._codes(part) for part in LINK.split(text)]
        return "".join(part + link for part, link in zip(parts, [*links, ""], strict=True))

    def _codes(self, text: str) -> str:
        text = MIXED.sub(lambda m: " ".join(self._part(part) for part in m.groups()), text)
        text = WORD_CODE.sub(lambda m: f"{m[1]} {self._part(m[2])}", text)
        return CODE.sub(lambda m: f"{m[1]} {self.group(m[2], count=True)}", text)

    def _part(self, part: str) -> str:
        return self.group(part, count=True) if part.isdigit() else part

    def group(self, digits: str, *, count: bool = False) -> str:
        """A group of a telephone number: "067" and long ones digit by digit, others as a number."""
        spelled = self.language.phone_digits or len(digits) > 3
        if len(digits) > 1 and (digits[0] == "0" or (spelled and not count)):
            return self._digits(digits)
        return self.language.say(self.language.first, int(digits)) or digits

    def _digits(self, digits: str) -> str:
        return " ".join(self.language.say(self.language.first, int(digit)) or digit for digit in digits)

    def _span(self, found: re.Match[str]) -> str:
        first, last = self.names[found[1]], self.names[found[2]]
        # The full stop may end the sentence too.
        ends = found[0].endswith(".") and not found.string[found.end() :].strip()
        return f"{first}{self.week.get('join', ' – ')}{last}" + ("." if ends else "")

    @staticmethod
    def _dated(found: re.Match[str]) -> bool:
        """Spanish "mar. 2024" is a month, and "Fr. 50" are Swiss francs."""
        after = found.string[found.end() :].lstrip()
        if found["day"].lower() in {"mar", "fr"}:
            return re.match(r"\d{1,2}(?:[.:]\d\d(?!\d)| ?[-–]|\. ?[A-Z\d]| Uhr)", after) is not None
        return re.match(r"\d{3}|\d+[.,]\d{3}", after) is None

    def _day(self, found: re.Match[str], spans: bool) -> str:
        """A day alone: "Fr. 19.30 Uhr", "сб до 14:00" beside a range of days, "в сб"."""
        short = found["day"]
        sure = (
            spans
            or (found["stop"] and (found["in"] or (found["next"] and self._dated(found))))
            or (found["in"] and short in self.week.get("clear", []))
        )
        if not sure and not (found["next"] and short in self.week.get("clear", [])):
            return found[0]
        name = self.names[short]
        before = f"{found['in']} " if found["in"] else ""
        ends = found["stop"] and not found["comma"] and not found.string[found.end() :].strip()
        return before + (self.targets[name] if found["in"] else name) + (found["comma"] or ("." if ends else ""))

    def _sum(self, found: re.Match[str]) -> str:
        terms = found[0][: found.start("equal") - found.start()] if found["equal"] else found[0]
        after = found["result"] or found.string[found.end() :]
        asked = re.match(rf"{SPACE}?\?", after)
        kinds = {SAME.get(sign, sign) for sign in SIGN.findall(terms)}
        if not found["equal"]:
            # "2 x 3 + 4 cm" is a size, "1 - 4" a range or a score.
            real = asked and (kinds & {"+", "x"} or re.search(r"[−÷*]| : ", terms))
            mixed = len(kinds) > 1 and "x" in kinds and not SIZE.match(after)
            if not real and not (mixed and not re.search(r"[/–:-]", terms)):
                return found[0]
        elif (
            re.fullmatch(r"[1-3]/[2-4]", terms.strip())
            or (kinds == {"-"} and not self._true(terms, after))
            or (kinds == {"-"} and not re.match(rf"{SPACE}?[-−]?\d", after))
        ):
            return found[0]
        between, language = self.language.between, self.language
        names = {"+": between.get("+", ""), "-": language.minus, "x": between.get("x", "")} | self.sums
        said = SIGN.sub(lambda m: f" {names.get(SAME.get(m[1], m[1])) or m[1]} ", terms)
        # Terms are plain counts, so that no case or gender is looked for.
        said = PLAIN.sub(lambda m: self.group(m[0], count=True), said)
        if re.search(r"(?:^|[.!?\n]\s*)$", ahead(found.string, found.start())):
            said = said[0].upper() + said[1:]
        if not found["equal"]:
            return said
        equals = self.sums.get("=") or between.get("=", "=")
        return f"{said} {equals} " + (self.group(found["result"], count=True) if found["result"] else "")

    @staticmethod
    def _true(terms: str, after: str) -> bool:
        """Whether "10-3" is 7. Times of a race and scores look the same: "34-11-35 = 1:20"."""
        numbers = [float(number.replace(",", ".")) for number in re.findall(r"\d+(?:[.,]\d+)?", terms)]
        result = re.match(r"\s?([-−]?)(\d+(?:[.,]\d+)?)(?![:\d])", after)
        if not result:
            return re.match(r"\s?[?_…]", after) is not None
        value = float(result[2].replace(",", ".")) * (-1 if result[1] else 1)
        return abs(numbers[0] - sum(numbers[1:]) - value) < 0.01

    def _called(self, found: re.Match[str]) -> str:
        """Groups of digits that no count has: "0151 23456078", or any groups after a word such as "Tel."."""
        written = found[0]
        groups = re.findall(r"\d+", written)
        # Turkish "0850 000 12 34'ü": the last group takes the ending.
        ending = found.string[found.end() :][:1] == "'"
        total = sum(map(len, groups))
        before = ahead(found.string, found.start())
        zero, dashed, brackets = groups[0][0] == "0", re.search(r"\d-\d", written) is not None, ")" in written
        thousands = "-" not in written and len(groups[0]) <= 3 and all(len(g) == 3 for g in groups[1:])
        thousands = thousands and not zero and not brackets
        named = CALLS.search(before)
        said = ", ".join([*map(self.group, groups[:-1]), groups[-1] if ending else self.group(groups[-1])])
        if CODES.search(before) and 6 <= total <= 9 and not groups[-1].endswith("000"):
            return said
        if not 7 <= total <= 13 or groups[-1].endswith("000"):
            return written
        if re.search(r"(?:^|\D)(?:19|20)\d\d$", written) and not named and len(groups) < 4:
            # "12 03 2024" and "2010-2012".
            return written
        if named:
            short = total < 9 and (thousands or len(groups) < 3) and not zero and not brackets
            return written if short or (dashed and len(groups) == 2) else said
        # Without a word before it, a telephone number has a zero or brackets in front, or many short groups.
        if thousands or total < 9 or zero or brackets:
            return written if thousands or total < 9 else said
        few = len(groups) < 3 or (len(groups) == 3 and len(groups[0]) != 3)
        return written if dashed or few or max(map(len, groups[1:])) > 4 else said

    def _short_code(self, found: re.Match[str]) -> str:
        """Four digits right after a word such as "PIN"; a year may follow "Código Penal de"."""
        named = CODES.search(ahead(found.string, found.start()))
        gap = named and re.search(r"\w+(\W+(?:\w{1,4}\W{1,3})?)$", named[0])
        # "Promo Code 2024" has a year, "PIN: 2024" none.
        year = found[0][:2] in {"19", "20"} and not (gap and re.search(r"[:=]", gap[1]))
        near = gap and gap.start() == 0 and not year
        return self._digits(found[0]) if near else found[0]

    def _code(self, found: re.Match[str]) -> str:
        before = ahead(found.string, found.start())
        if CODES.search(before) or (len(found[0]) > 6 and NAMES.search(before)):
            return self._digits(found[0])
        return found[0]
