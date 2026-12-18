"""Text with digits -> text in words. Code reads the numbers, tables give the options, the model picks."""

import re
from typing import TYPE_CHECKING, NamedTuple, Protocol

import numpy as np

from .written import SIGNS, from_roman, glued, roman

if TYPE_CHECKING:
    from .language import Key, Language
    from .pack import Letters

LETTER = r"[^\W\d_]"
SPACE = "[  ]"
ROMAN = re.compile(r"(?<![\w-])(?P<digits>[XVI]+)(?![\w-])")
HOURS = re.compile(r"\d\d:[0-5]\d(?!\d)")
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


def either(texts: list[str]) -> str:
    longest_first = sorted(set(texts), key=len, reverse=True)
    return "|".join(re.escape(text).replace(r"\ ", SPACE + "?") for text in longest_first) or "(?!)"


class Finder:
    def __init__(self, language: Language) -> None:
        self.language = language
        signs = either([s for s in language.short if s[-1] in SIGNS])
        group = "[  .]" if "." in language.groups else SPACE
        dot = rf"|(?P<dot>\.)(?={SPACE}+{LETTER})" if language.mark else ""
        self.number = re.compile(
            rf"(?:(?P<sign>{signs}){SPACE}?)?(?<![\w.,])(?P<digits>\d{{1,3}}(?:{group}\d{{3}})+(?!\d)|\d+)"
            rf"(?:(?P<mark>[.,])(?P<decimals>\d+)(?![.,]?\d))?"
            rf"(?:(?P<glued>{glued(language)})|-(?P<ending>{LETTER}{{1,3}})(?![\w-])|(?P<joined>-)(?={LETTER}{{4}}){dot})?",
        )
        of = either([language.million_join.get("", "").strip()])
        self.big = re.compile(
            rf"{SPACE}(?P<big>{either(language.big_words)})(?:(?:{SPACE}(?:{of}))?{SPACE}?(?P<sign>{signs}))?(?!\w)"
        )
        self.scale = re.compile(rf"{SPACE}?(?P<scale>{either([*language.scales])})\.?(?!\w)")
        self.unit = re.compile(rf"{SPACE}?(?P<unit>{either([*language.short])})(?P<stop>\.?)(?![\w²³/])")
        self.roman = re.compile(
            rf"(?<![\w-])(?P<digits>[XVI]+)(?:(?P<suffix>{either([*language.endings])})(?!\w)|(?![\w-]))"
            if language.roman_suffix
            else ROMAN.pattern
        )
        before = either(sorted(language.clock_before))
        self.clock = re.compile(
            rf"(?<![\w.,:])(?P<hour>\d{{1,2}})(?::|{SPACE}?h{SPACE}?)(?P<minute>[0-5]\d)(?!\d|:\d)"
            rf"(?:{SPACE}?(?:h|hs|hrs|min|mn)(?!\w))?"
            rf"|(?<!\w)(?:{before}){SPACE}?(?P<dotted>\d{{1,2}})\.(?P<after>[0-5]\d)(?![\d%€$]|[.,]\d)",
            re.IGNORECASE,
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
        numbered = ((self.language.roman_short, r"[XVI]+(?![\w-])"), (self.language.number_short, r"\d"))
        for shorts, number in numbered:
            for short, long in shorts.items():
                text = re.sub(rf"(?<!\w){re.escape(short)}{SPACE}?(?={number})", long + " ", text)
        date = r"(?<![\d./])(\d{1,2})([./])(\d{1,2})\2(\d{4})(?!\d|[./]\d)"
        text = re.sub(date + r"\.(?=\s*$)", self._date, text)
        text = re.sub(date, self._date, text)
        # A version such as 3.5.1 is read number by number.
        return re.sub(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){2,}(?!\.?\d)", lambda m: m[0].replace(".", " "), text)

    def _date(self, found: re.Match[str]) -> str:
        day, month = int(found[1]), int(found[3])
        if not (1 <= day <= 31 and 1 <= month <= 12):
            return found[0]
        parts = {"MMMM": self.language.months[month - 1], "d": str(day), "y": found[4]}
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
        out: list[Found] = []
        for place in sorted(found):
            if not out or place.start >= out[-1].end:
                out.append(place)
        return out

    def _numbers(self, text: str) -> list[Found]:
        out: list[Found] = []
        language = self.language
        scores = [m.span() for m in SCORE.finditer(text)]
        times = self._times(text) if language.clock_form else []
        for m in self.number.finditer(text):
            start, end = m.span()
            if times and times[0].end <= start:
                out.append(times.pop(0))
            if (out and start < out[-1].end) or (times and times[0].start <= start):
                continue
            digits, decimals = re.sub(r"\D", "", m["digits"]), m["decimals"] or ""
            if language.whole_decimals and not decimals.strip("0"):
                decimals = ""
            ending = m["glued"] or m["ending"] or ("." if m.groupdict().get("dot") else "")
            number = int(digits)
            # "1.500" where decimals have a comma is one thousand five hundred.
            if decimals and m["mark"] != language.decimal and len(decimals) == 3 and len(digits) < 4:
                number, decimals = number * 1000 + int(decimals), ""
            if (
                start
                and text[start - 1] in "-−–"
                and (start < 2 or (not text[start - 2].isalnum() and text[start - 2] not in ')»"'))
            ):
                out.append(Found(start - 1, start, None, language.minus + " "))
            if any(a <= start < b for a, b in scores):
                second = text[start - 1 : start] == ":"
                said = " " * second + (language.say(language.first, number) or digits)
                out.append(Found(start - second, m.end("digits"), None, said))
                continue
            hours = out[-1] if out else None
            if hours and hours.end == start - 1 and text[start - 1] == ":" and len(digits) == 2 and hours.key:
                out.append(Found(start - 1, end, (number, "", "", ""), minutes=True))
                # Czech and German say the hour in one form only: "v devět třicet", "um sieben Uhr fünfzehn".
                table = language.clock_table if hours.key[0] else language.first
                if language.clock == "cardinal" and (said := language.say(table, hours.key[0])):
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
                    out.append(Found(start, big.end(), None, self._big_money(number, decimals, big["big"], sign)))
                    continue
                if not ending and (scale := self._scale_at(text, end)):
                    value = int(str(number) + decimals) * language.scales[scale["scale"]]
                    if value % 10 ** len(decimals) == 0:
                        number, decimals, end = value // 10 ** len(decimals), "", scale.end()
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
                key = (number, decimals, unit, ending)
                # "255-ФЗ" and "10-A": letters that are no ending stay as they are.
                if m["ending"] and not language.choices(key):
                    key, end = (number, decimals, "", ""), m.start("ending") - 1
                out.append(Found(start, end, key, stop=stop))
        return sorted([*out, *times])

    def _scale_at(self, text: str, at: int) -> re.Match[str] | None:
        scale = self.scale.match(text, at)
        rule = scale and self.language.short_if.get(scale["scale"])
        return scale if not rule or rule.match(text, scale.end("scale")) else None

    def _big_money(self, number: int, decimals: str, big: str, sign: str) -> str:
        """Money before a big word: "R$ 3 milhões" is said "três milhões de reais"."""
        language = self.language
        noun = language.unit(language.short[sign][0], "other", "") or ""
        return f"{language.say(language.counting, number, decimals)} {big} {language.after_million(noun)}"

    def _year(self, text: str, start: int, end: int, unit: str) -> str:
        """A year after a month or a season is a genitive: "5 мая 1985 г.", "летом 1986"."""
        language, digits = self.language, re.match(r"(?:1[89]|20)\d\d(?!\d)", text[start:end])
        word = re.search(rf"({LETTER}+){SPACE}$", text[:start])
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
        cents, name = int(decimals), language.cents.get("one" if decimals == "01" else "other", "")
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
            if minute:
                less = f"{language.say(language.first, 0)} " if zero and minute < 10 else ""
                said += f"{join}{less}{language.say(language.clock_form.get('minutes', language.first), minute)}"
            out.append(Found(start, m.end(), None, said))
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
            elif self.language.roman_ordinals_to:
                before = re.search(rf"({LETTER}+)\.?{SPACE}$", text[: m.start()])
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
                (len(m["digits"]) > 1 and re.search(LETTER + r"{3,} $", text[: m.start()]))
                or (self.language.roman_alone and self._alone(m))
            ):
                out.append(Found(m.start(), m.end() + dot, (number, "", "", "o")))
        return out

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
        if known := language.roman_after.get(before.lower()) or language.rulers.get(before) or last:
            return known
        if noun.lower() in language.roman_before:
            return "o"
        if len(digits) < 2:
            return ""
        return "o" if noun and (not before or before.lower() in language.roman_articles) else "count"

    def _after_noun(self, number: int, kind: str) -> str | None:
        language = self.language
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
    def __init__(self, language: Language, model: Model, letters: Letters) -> None:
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
            if re.search(r"\d[–-]$", text[: place.start]):
                out[-1] = Piece(out[-1].said[:-1] + " ")
            if not place.start or re.search(r"[.!?…]\s+$", text[: place.start]):
                said = said[:1].upper() + said[1:]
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
