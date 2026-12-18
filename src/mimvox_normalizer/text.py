"""Text with digits -> text in words. Code reads the numbers, tables give the options, the model picks."""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

import torch

from .corpus import SIGNS

if TYPE_CHECKING:
    from .language import Key, Language
    from .model import Normalizer
    from .pack import Letters

LETTER = r"[^\W\d_]"
SPACE = "[  ]"
ROMAN = re.compile(r"(?<![\w-])(?P<digits>[XVI]+)(?![\w-])")
HOURS = re.compile(r"\d\d:[0-5]\d(?!\d)")
SCORE = re.compile(r"(?<![\d:.,])\d{1,3}:\d(?![\d:])")
ROMAN_VALUES = {"I": 1, "V": 5, "X": 10}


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


def from_roman(digits: str) -> int:
    values = [ROMAN_VALUES[d] for d in digits]
    return sum(-v if v < max(values[i:]) else v for i, v in enumerate(values))


class Finder:
    def __init__(self, language: Language) -> None:
        self.language = language
        signs = either([s for s in language.short if s in SIGNS])
        group = "[  .]" if "." in language.groups else SPACE
        dot = rf"|(?P<dot>\.)(?={SPACE}+{LETTER})" if language.mark else ""
        self.number = re.compile(
            rf"(?:(?P<sign>{signs}){SPACE}?)?(?<![\w.,])(?P<digits>\d{{1,3}}(?:{group}\d{{3}})+(?!\d)|\d+)"
            rf"(?:(?P<mark>[.,])(?P<decimals>\d+)(?![.,]?\d))?"
            rf"(?:-(?P<ending>{LETTER}{{1,3}})(?![\w-])|(?P<joined>-)(?={LETTER}{{4}}){dot})?",
        )
        self.scale = re.compile(rf"{SPACE}?(?P<scale>{either([*language.scales])})\.?(?!\w)")
        self.unit = re.compile(rf"{SPACE}?(?P<unit>{either([*language.short])})(?P<stop>\.?)(?![\w²³/])")
        self.named = {s.rstrip("."): name for name, word in language.words.items() for s in word["short"]}
        sides = {
            side: [s for s, n in self.named.items() if language.words[n]["where"] == side]
            for side in ("before", "after")
        }
        self.before = re.compile(rf"(?<![\w.])(?P<word>{either(sides['before'])})\.{SPACE}?(?={LETTER})")
        self.after = re.compile(rf"(?<={LETTER}{{2}} )(?P<word>{either(sides['after'])})(?P<stop>\.?)(?!\w)")
        self.before_names = {name.lower() for name, word in language.words.items() if word["where"] == "before"}

    def prepare(self, text: str) -> str:
        text = re.sub(r"[’ʼ‘`´]", "'", text)
        text = re.sub(r"[   ]", " ", text)
        for short, long in self.language.phrases.items():
            text = re.sub(
                (r"(?<!\w)" if short[0].isalnum() else "")
                + re.escape(short)
                + (r"\s?" if not short[-1].isalnum() and short[-1] != "." else ""),
                long + (" " if short == "№" else ""),
                text,
            )
        date = r"(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4})(?!\d|\.\d)"
        text = re.sub(date + r"\.(?=\s*$)", self._date, text)
        text = re.sub(date, self._date, text)
        # A version such as 3.5.1 is read number by number.
        return re.sub(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){2,}(?!\.?\d)", lambda m: m[0].replace(".", " "), text)

    def _date(self, found: re.Match[str]) -> str:
        day, month = int(found[1]), int(found[2])
        if not (1 <= day <= 31 and 1 <= month <= 12):
            return found[0]
        parts = {"MMMM": self.language.months[month - 1], "d": str(day), "y": found[3]}
        return re.sub("MMMM|d|y", lambda part: parts[part[0]], self.language.date)

    def _unit_at(self, text: str, at: int) -> tuple[str, int, bool]:
        found = self.unit.match(text, at)
        short = found and found["unit"].replace(" ", " ")
        if not found or short not in self.language.short:
            return "", at, False
        return self.language.short[short][0], found.end(), bool(found["stop"])

    def find(self, text: str) -> list[Found]:
        found = [*self._numbers(text), *self._romans(text)]
        for side in (self.before, self.after):
            for m in side.finditer(text):
                key = ("w", self.named[m["word"]])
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
        for m in self.number.finditer(text):
            start, end = m.span()
            if out and start < out[-1].end:
                continue
            digits, decimals = re.sub(r"\D", "", m["digits"]), m["decimals"] or ""
            ending = m["ending"] or ("." if m.groupdict().get("dot") else "")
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
                if not language.clock_ordinal and (said := language.say(table, hours.key[0])):
                    out[-2] = hours._replace(key=None, said=said)
            elif m["joined"]:
                said = self._joined(number)
                out.append(Found(start, end, None, said) if said else Found(start, end, (number, "", "", "")))
            elif (digits[0] == "0" and len(digits) > 1 and not HOURS.match(text, start)) or number >= 10**12:
                out.append(Found(start, end, None, " ".join(language.say(language.first, int(d)) or d for d in digits)))
            else:
                if not ending and (scale := self.scale.match(text, end)):
                    value = int(str(number) + decimals) * language.scales[scale["scale"]]
                    if value % 10 ** len(decimals) == 0:
                        number, decimals, end = value // 10 ** len(decimals), "", scale.end()
                unit, stop = language.short[m["sign"]][0] if m["sign"] else "", False
                if not unit:
                    unit, end, stop = self._unit_at(text, end)
                out.append(Found(start, end, (number, decimals, unit, ending), stop=stop))
        return out

    def _joined(self, number: int) -> str:
        """The first part of a word such as "10-річний"."""
        said = self.language._write(self.language.prefix, number) if self.language.prefix else None  # noqa: SLF001
        return self.language.tidy(said) if said else ""

    def _romans(self, text: str) -> list[Found]:
        out = []
        for m in ROMAN.finditer(text):
            number = from_roman(m["digits"])
            unit, end, stop = self._unit_at(text, m.end())
            dot = int(bool(self.language.mark) and re.match(rf"\.{SPACE}{LETTER}", text[m.end() :]) is not None)
            noun = re.match(rf"{SPACE}({LETTER}+)", text[m.end() + dot :])
            if unit and any(
                len(short) > 1
                for short in self.language.units[unit]["short"]
                if short.rstrip(".") in text[m.end() : end]
            ):
                out.append(Found(m.start(), end, (number, "", unit, "o"), stop=stop))
            elif (noun and noun[1].lower() in self.language.roman_before) or (
                len(m["digits"]) > 1 and re.search(LETTER + r"{3,} $", text[: m.start()])
            ):
                out.append(Found(m.start(), m.end() + dot, (number, "", "", "o")))
        return out


@dataclass
class Picked:
    options: list[str]
    vectors: torch.Tensor


class Reader:
    def __init__(self, language: Language, model: Normalizer, letters: Letters) -> None:
        self.language, self.model, self.letters = language, model, letters
        self.finder = Finder(language)
        self.device = next(model.parameters()).device
        self.known: dict[Key, Picked | None] = {}

    def _options(self, key: Key) -> Picked | None:
        if key not in self.known:
            options = self.language.choices(key)
            self.known[key] = None
            if options:
                letters = torch.zeros(len(options), max(5, *map(len, options)), dtype=torch.long)
                for i, option in enumerate(options):
                    letters[i, : len(option)] = torch.from_numpy(self.letters.encode(option).astype("int64"))
                self.known[key] = Picked(options, self.model.option(letters.to(self.device)))
        return self.known[key]

    @torch.inference_mode()
    def _pick(self, text: str, places: list[tuple[int, int, Key]]) -> list[str | None]:
        letters = torch.from_numpy(self.letters.encode(text).astype("int64"))[None]
        spans = torch.tensor([(0, start, end - 1) for start, end, _ in places])
        asked = self.model.places(letters.to(self.device), spans.to(self.device))
        out = []
        for vector, (_, _, key) in zip(asked, places, strict=True):
            offered = self._options(key)
            out.append(offered and offered.options[int((offered.vectors @ vector).argmax())])
        return out

    def read(self, text: str) -> str:
        text = self.finder.prepare(text)
        found = self.finder.find(text)
        asked = [(p.start + p.minutes, p.end, p.key) for p in found if p.key]
        picked = iter(self._pick(text, asked) if asked else [])
        out, position = [], 0
        for place in found:
            out.append(text[position : place.start])
            position = place.end
            said = (next(picked) or text[place.start : place.end]) if place.key else place.said
            if place.minutes and place.key:
                said = self._minutes(place.key[0], said)
            elif place.space:
                said += " "
            elif place.stop and re.match(r"\s*$|\s+[^\W\d_a-z]", text[place.end :]) and self._ends(text, place.end):
                said += "."
            if re.search(r"\d[–-]$", text[: place.start]):
                out[-1] = out[-1][:-1] + " "
            if not place.start or re.search(r"[.!?…]\s+$", text[: place.start]):
                said = said[:1].upper() + said[1:]
            out.append(said)
        return "".join([*out, text[position:]])

    @staticmethod
    def _ends(text: str, at: int) -> bool:
        rest = text[at:].lstrip()
        return not rest or rest[0].isupper()

    def _minutes(self, minutes: int, said: str) -> str:
        if not minutes:
            return ""
        zero = self.language.say(self.language.first, 0)
        return f" {zero} {said}" if minutes < 10 else f" {said}"
