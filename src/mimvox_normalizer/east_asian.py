"""Chinese, Japanese and Korean: no spaces around numbers, and the word after a number decides how it is said.

A language has a subclass in its rules.py, which says a number and names the units that CLDR lacks.
"""

import re
from typing import TYPE_CHECKING, ClassVar

from . import rules
from .rules import Found

if TYPE_CHECKING:
    from collections.abc import Callable

    from .language import Language

    Say = Callable[[re.Match[str]], str]

WIDE = {code: code - 0xFEE0 for code in [*range(0xFF10, 0xFF1A), *range(0xFF21, 0xFF3B), *range(0xFF41, 0xFF5B)]}
SQUARE = {
    "㎞": "km",
    "㎝": "cm",
    "㎜": "mm",
    "㎏": "kg",
    "㎎": "mg",
    "㎡": "m²",
    "㎢": "km²",
    "㎥": "m³",
    "㏄": "cc",
    "℃": "°C",
    "℉": "°F",
}
ROMAN = {chr(0x2160 + i): i + 1 for i in range(12)}
# How people write the units of CLDR with Latin letters and signs.
SYMBOLS = {
    "length-kilometer": ("km", "KM", "Km"),
    "length-meter": ("m",),
    "length-centimeter": ("cm", "CM"),
    "length-millimeter": ("mm", "MM"),
    "length-micrometer": ("μm", "µm", "um"),
    "length-nanometer": ("nm",),
    "mass-kilogram": ("kg", "KG", "Kg"),
    "mass-gram": ("g",),
    "mass-milligram": ("mg",),
    "mass-microgram": ("μg", "µg"),
    "mass-tonne": ("t",),
    "volume-liter": ("L", "l", "ℓ"),
    "volume-milliliter": ("ml", "mL", "ML", "cc"),
    "volume-cubic-meter": ("m³", "m3"),
    "volume-cubic-centimeter": ("cm³", "cm3"),
    "area-square-kilometer": ("km²", "km2"),
    "area-square-meter": ("m²", "m2"),
    "area-square-centimeter": ("cm²", "cm2"),
    "area-hectare": ("ha",),
    "temperature-celsius": ("°C",),
    "temperature-fahrenheit": ("°F",),
    "angle-degree": ("°",),
    "concentr-percent": ("%",),
    "concentr-permille": ("‰",),
    "duration-hour": ("h",),
    "duration-minute": ("min",),
    "duration-second": ("s", "sec"),
    "duration-millisecond": ("ms",),
    "speed-kilometer-per-hour": ("km/h", "Km/h", "KM/H", "kph"),
    "speed-meter-per-second": ("m/s",),
    "frequency-hertz": ("Hz", "HZ", "hz"),
    "frequency-kilohertz": ("kHz", "KHz"),
    "frequency-megahertz": ("MHz", "MHZ", "Mhz"),
    "frequency-gigahertz": ("GHz", "GHZ", "Ghz"),
    "digital-kilobyte": ("KB", "kB"),
    "digital-megabyte": ("MB",),
    "digital-gigabyte": ("GB",),
    "digital-terabyte": ("TB",),
    "power-watt": ("W",),
    "power-kilowatt": ("kW", "KW"),
    "power-megawatt": ("MW",),
    "energy-kilowatt-hour": ("kWh", "KWh"),
    "energy-kilocalorie": ("kcal", "Kcal"),
    "energy-calorie": ("cal",),
    "electric-volt": ("V",),
    "electric-milliampere": ("mA",),
    "pressure-hectopascal": ("hPa",),
    "pressure-megapascal": ("MPa", "Mpa"),
}
NUMBER = r"(?:\d{1,3}(?:,\d{3})+(?![\d])|\d+)(?:\.\d+)?"
DATE = (
    r"(?<![\w.])(?P<y>[12]\d{3})(?P<s>[-/.]) ?(?P<m>0?[1-9]|1[0-2])(?P=s) ?(?P<d>0?[1-9]|[12]\d|3[01])"
    r"(?![\d]|[-/]\d|\.\d)"
)
PHONE = (
    r"(?<![\w.-])(?:\+\d{1,3}[ -]?(?:\(?\d{1,4}\)?[ -]?){1,4}\d{2,4}"
    r"|\(?0\d{1,3}\)?[ -]?\d{3,4}[ -]\d{3,4}|\d{3,4}-\d{3,4}-\d{4}|1[3-9]\d{9})(?![\d-]|,\d|\.\d)"
)
TILDE, DASH = "~～〜", "–—−－-"
# A letter of these scripts, but no punctuation.
OTHER = r"[々-〇぀-ヿ㐀-鿿가-힣]"
STOP = r"[，。、；！？,;!?\n]|\. "


def longest(words: object) -> str:
    return "|".join(map(re.escape, sorted(words, key=len, reverse=True))) or "(?!)"


class Rules(rules.Rules):
    alone = True
    # The words between two numbers of a range, of a score and of a product, before a number below zero, and between
    # digits and decimals.
    to = score = times = minus = point = ""
    # 0 in a number said digit by digit, and what stands between the groups of a telephone number.
    zero, pause = "", ""
    # What stands between the numbers of an address: "1-24-7".
    hyphen = ""
    # Big numbers in letters after digits: "3万".
    scales = ""
    # What stands between a number and the name of a unit.
    gap = ""
    units: ClassVar[dict[str, str]] = {}  # CLDR's name -> what CLDR lacks or says in another way
    money: ClassVar[dict[str, str]] = {}  # sign -> name
    # Words before or after two numbers that make "3-1" a score.
    scored = "(?!)"
    # What may follow 1 to 12 with a zero in front: "05月".
    padded = "(?!)"
    # What stands before the number of a house: "길 75-6".
    street = "(?!)"
    # Words for a part of the day, which may stand between "~" and a number.
    parts_of_day = "(?!)"
    # Whether "4/1" is a day of April.
    slash_dates = False

    def __init__(self, language: Language) -> None:
        super().__init__(language)
        names = {name: unit["forms"].get("other|", "") for name, unit in language.units.items()} | self.units
        self.short = {s: names[name] for name, shorts in SYMBOLS.items() if names.get(name) for s in shorts}
        self.short |= self.money
        signs = longest(self.money)

        def one(name: str) -> str:
            return rf"(?P<{name}>{NUMBER})(?P<big_{name}>[{self.scales}]*)"

        def unit(name: str) -> str:
            return rf"(?: ?(?P<unit_{name}>{longest(self.short)})(?![A-Za-z0-9²³/]))?"

        self.places: list[tuple[re.Pattern[str], Say]] = [
            (re.compile(what, re.ASCII), say)
            for what, say in (
                (
                    DATE,
                    self._date,
                ),
                (r"(?<![\w.:])(?P<h>[01]?\d|2[0-4]):(?P<m>[0-5]\d)(?::(?P<s>[0-5]\d))?(?![\d:]|\.\d)", self._time),
                (rf"(?<![\w.:])(?P<a>{NUMBER}):(?P<b>{NUMBER})(?![\d:])", self._score),
                (
                    PHONE,
                    self._phone,
                ),
                (r"(?<![\w.-])\d+(?:-\d+)+(?![\d-]|[.,]\d)", self._chain),
                (r"(?<![\w.])\d+(?:\.\d+){2,}(?![\w])", self._version),
                (r"(?<![\w./])(?P<a>\d{1,3})/(?P<b>\d{1,4})(?![\w./])", self._fraction),
                (rf"(?P<roman>[{''.join(ROMAN)}])", self._roman),
                (
                    rf"(?:(?P<sign>{signs}) ?)?(?:(?<![A-Za-z0-9)\]])(?P<minus>[{DASH}]))?(?<![A-Za-z0-9_])(?<!\d\.)"
                    + one("a")
                    + unit("a")
                    + rf"(?: ?(?P<to>[{TILDE}{DASH}]) ?(?P<sign_b>{signs})?"
                    + one("b")
                    + rf"(?![\d]|[{DASH}]\d)"
                    + unit("b")
                    + ")?",
                    self._number,
                ),
            )
        ]

    def count(self, number: int, _digits: str, _before: str, _after: str) -> str:
        """The words for a whole number between these texts."""
        return self.language.say(self.language.first, number) or ""

    def links(self, _word: str, _after: str) -> str:
        """What goes between a number and the text after it."""
        return ""

    def prepare(self, text: str) -> str:
        text = text.translate(WIDE)
        for square, letters in SQUARE.items():
            text = text.replace(square, letters)
        text = re.sub(r"(?<=\d)[％]", "%", text)
        text = re.sub(r"(?<=\d)：(?=\d)", ":", text)
        text = re.sub(r"(?<=\d)．(?=\d)", ".", text)
        text = re.sub(r"(?<=\d)，(?=\d{3}(?!\d))", ",", text)
        text = re.sub(
            r"(?<![\w/=.-])(?!0[xX])\d[\d.]*(?: ?[xX×✕✖] ?\d[\d.]*)+",
            lambda m: re.sub(r" ?[xX×✕✖] ?", self.times, m[0]),
            text,
            flags=re.ASCII,
        )
        text = re.sub(r"(?<!\d)((?:19|20)\d\d)/(\d\d)(?= ?(?:赛季|賽季|シーズン|시즌))", r"\1-\2", text)
        return re.sub(r"￥(?=\d)", "¥", text)

    def digits(self, digits: str) -> str:
        """Digit by digit, as telephone numbers and some years are said."""
        return self.gap.join(self.zero if d == "0" else self.count(int(d), d, "", "") for d in digits)

    def amount(self, written: str, big: str, before: str, after: str) -> str:
        """The words for a number as it is written, with a word such as "万" after it."""
        whole, _, decimals = written.replace(",", "").partition(".")
        small = len(whole) == 2 and whole[0] == "0" and re.match(self.padded, after)
        if (
            (whole[0] == "0" and len(whole) > 1 and not small)
            or len(whole) > 15
            or ("," not in written and len(whole) > 9 and not whole.endswith("000"))
        ):
            said = self.digits(whole)
        else:
            said = self.count(int(whole), written, before, big or ("." if decimals else after))
        if decimals:
            said += self.gap + self.point + self.gap + self.digits(decimals)
        return said + big

    def with_unit(self, said: str, unit: str) -> str:
        if not unit:
            return said
        name = self.short[unit]
        return name.replace("{}", said) if "{}" in name else f"{said}{self.gap}{name}"

    def fixed(self, text: str) -> list[Found]:
        out: list[Found] = []
        taken = bytearray(len(text) + 1)
        for pattern, say in self.places:
            for m in pattern.finditer(text):
                start, end = m.span()
                if any(taken[start:end]) or not (said := say(m)):
                    continue
                if said[0] in DASH:
                    # A hyphen, no minus: "1月1日-3日".
                    start, said = start + 1, said[1:]
                if not self.gap and re.match(rf" {OTHER}", text[end:]):
                    # "共 5 个": spaces around digits are for the eye only.
                    start -= re.search(rf"{OTHER} $", text[max(0, start - 2) : start]) is not None
                    end += 1
                taken[start:end] = b"\1" * (end - start)
                out.append(Found(start, end, None, said))
        return sorted([*out, *self._tildes(text, out)])

    def _tildes(self, text: str, places: list[Found]) -> list[Found]:
        """A range whose first number has a word of its own: "2010年〜2014年"."""
        starts = {place.start for place in places}
        marks = re.finditer(rf"(?<={OTHER}|[)）\d]) ?[{TILDE}{DASH}] ?(?=((?:{self.parts_of_day}) ?)?[\d$€£¥₩])", text)
        out = []
        for m in marks:
            near = re.search(
                rf"\d:\d\d$|\d ?{OTHER}{{1,3}}(?: ?[(（]{OTHER}{{1,3}}[)）])?$",
                text[max(0, m.start() - 12) : m.start()],
            )
            if near and m.end() + len(m[1] or "") in starts:
                out.append(Found(*m.span(), None, self.to))
        return out

    def _date(self, m: re.Match[str]) -> str:
        return self.day(m["y"], int(m["m"]), int(m["d"]))

    def day(self, year: str, month: int, day: int) -> str:
        parts = ((year, int(year), "年"), (str(month), month, "月"), (str(day), day, "日"))
        return "".join(self.count(number, digits, "", sign) + sign for digits, number, sign in parts)

    def _time(self, m: re.Match[str]) -> str:
        if m["h"] != "0" and len(m["h"]) == 1 and m["m"][0] == "0" and re.search(self.scored, self._near(m)):
            return ""
        return self.time(int(m["h"]), int(m["m"]), m["s"])

    def time(self, hour: int, minute: int, second: str | None) -> str:
        raise NotImplementedError

    @staticmethod
    def _near(m: re.Match[str]) -> str:
        """What stands around a place in the same part of the sentence."""
        before, after = m.string[max(0, m.start() - 12) : m.start()], m.string[m.end() : m.end() + 8]
        return re.split(STOP, before)[-1] + "\n" + re.split(STOP, after)[0]

    def _score(self, m: re.Match[str]) -> str:
        return self.amount(m["a"], "", "", "") + self.score + self.amount(m["b"], "", "", "")

    def _phone(self, m: re.Match[str]) -> str:
        return self.pause.join(self.digits(part) for part in re.findall(r"\d+", m[0]))

    def _chain(self, m: re.Match[str]) -> str:
        """Numbers with hyphens between them: of an account, of a telephone or of a house."""
        parts = m[0].split("-")
        if any(len(part) > 6 or (part[0] == "0" and len(part) > 2) for part in parts):
            return self._phone(m)
        if len(parts) == 2:
            return ""
        if any(len(part) > 3 or (part[0] == "0" and len(part) > 1) for part in parts):
            return self._phone(m)
        return self.hyphen.join(self.count(int(part), part, "", "") for part in parts)

    def _version(self, m: re.Match[str]) -> str:
        return f"{self.gap}{self.point}{self.gap}".join(
            self.count(int(part), part, "", "") if len(part) < 3 else self.digits(part) for part in m[0].split(".")
        )

    def _fraction(self, m: re.Match[str]) -> str:
        a, b = int(m["a"]), int(m["b"])
        month = re.match(r" ?[(（][月火水木金土日월화수목금토일]", m.string[m.end() :])
        if (month or (self.slash_dates and a >= b)) and 1 <= a <= 12 and 1 <= b <= 31:
            return self.month_day(a, b)
        return self.fraction(a, b) if 0 < a < b else ""

    def month_day(self, month: int, day: int) -> str:
        return f"{self.count(month, '', '', '月')}月{self.count(day, '', '', '日')}日"

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}分の{self.count(a, '', '', '')}"

    def _roman(self, m: re.Match[str]) -> str:
        return self.count(ROMAN[m["roman"]], "", "第", "")

    def below_zero(self, said: str, _unit: str) -> str:
        return self.minus + said

    def _number(self, m: re.Match[str]) -> str:
        text, before = m.string, m.string[max(0, m.start() - 12) : m.start()]
        after = text[m.end() : m.end() + 12]
        unit_a, unit_b = m["sign"] or m["unit_a"] or "", m["sign_b"] or m["unit_b"] or ""
        # "北京-3月" has a hyphen, "气温-5°C" a minus.
        minus = m["minus"] and (
            not before.strip() or before[-1] in " \n(（:：,，、" or unit_a in {"°C", "°", "%", "°F"}
        )
        if not m["b"]:
            said = self.amount(m["a"], m["big_a"], before, "" if unit_a else after)
            said = self.with_unit(said, unit_a)
            said = self.below_zero(said, unit_a) if minus else said
            return (m["minus"] if m["minus"] and not minus else "") + said + ("" if unit_a else self.links(said, after))
        unit = m["sign"] and m["sign_b"] == m["sign"] and not m["unit_b"] and m["sign"]
        last = unit or unit_b or (m["sign"] or "")
        first = "" if unit_a in {"", last} and not m["sign_b"] else unit_a
        says = self._range(m, before, after, first, last)
        if minus:
            says = self.below_zero(says, unit_a or last)
        return (m["minus"] if m["minus"] and not minus else "") + says

    def _range(self, m: re.Match[str], before: str, after: str, first: str, last: str) -> str:
        low, high = (float(re.sub(r",", "", m[name])) for name in ("a", "b"))
        word = self.to
        # "2021-22" is a season.
        season = 1900 <= low < 2100 and len(m["b"]) == 2 and (low + 1) % 100 == high
        if m["to"] in DASH and not last and not season:
            if re.search(rf"(?:{self.street}) ?$", before):
                word = self.hyphen
            elif low < 200 > high and (low >= high or re.search(self.scored, self._near(m))):
                word = self.score
            elif low >= high:
                word = " "
        follows = "" if last else after
        a = self.amount(m["a"], m["big_a"], before, (first and " ") or (follows if word == self.to else ""))
        b = self.digits(m["b"]) if season else self.amount(m["b"], m["big_b"], "", follows if word != " " else after)
        if not first and "{}" in self.short.get(last, ""):
            return self.with_unit(self.joined(a, word, b, ""), last)
        return self.joined(self.with_unit(a, first), word, self.with_unit(b, last), follows)

    def joined(self, a: str, word: str, b: str, after: str) -> str:
        """Two numbers of a range or a score."""
        return f"{a}{word}{b}{self.links(b, after)}"
