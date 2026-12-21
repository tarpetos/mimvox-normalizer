"""Ukrainian: a Roman number after a name in Latin letters may be a count, as in "Mafia III".

Web text glues a word to the digits ("7каналу", "2022Читати") and writes sums in parts ("4 млн 099 тис. 560 грн").
"""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found, ahead
from mimvox_normalizer.written import from_roman, roman

LATIN_NAME = re.compile(r"(?<![\w-])[A-Za-z]{2,} $")
# Cyrillic letters right after the digits, and what stands after them.
GLUED = re.compile(r"(?<![\w.,])(\d+)([а-яґєіїА-ЯҐЄІЇ][а-яґєіїА-ЯҐЄІЇ'’]{2,})(?![\w'’])")
# The endings of an adjective: "5кімнатного" is one word with the number, "п'ятикімнатного", and so is "100річчя".
ADJECTIVE = re.compile(
    r"[а-яґєії'’]{3,}(?:ий|ій|ого|ього|ому|ьому|ою|ьою|ої|ьої|их|іх|ими|іми)|[а-яґєії'’]{2,}(?:ччя|ття)"
)
# The ending of an ordinal: "1ого", "5ому".
ENDING = re.compile(r"[а-яґєії](?:го|му|ий|ій|ої|ою|их|им)")
# "4 млн 099 тис. 560 грн": the parts of one sum, from the largest one down.
SCALES = {"млрд": 10**9, "млн": 10**6, "тис": 10**3}
PARTS = re.compile(
    r"(?<![\w.,])\d{1,3} (?:млрд|млн|тис)\.?(?:(?: \d{1,3} (?:млрд|млн|тис)\.?)+(?: \d{3})?| \d{3})(?![\w.,-]?\d|[\w-])"
)
# "Стаття 172-2" is an article of its own, added after 172: "сто сімдесят два дефіс два". "Статті 172-175" are a range.
ADDED = re.compile(
    r"((?<![\w.])(?:[Сс]тат(?:т(?:я|і|ю|ею|ям|ями|ях)|ей)|[Сс]т\.) ?)(\d{1,4})-(\d{1,2})(?![\w-]|[.,]\d)"
)
# "2021/2022" and "2021/22": one season or year of business, from one year to the next.
SEASON = re.compile(r"(?<![\w./-])((?:19|20)\d\d)/((?:19|20)?\d\d)(?![\w/]|[.,]\d)")
# "ч. 6 ст. 121": the article of a part and the part of a point are genitives, "частини шостої статті ... першої".
OF_PART = re.compile(r"(?<![\w.])(?:ч|п|пп)\. ?\d+ $")
OF_PART_NUMBER = re.compile(r"(?<![\w.])(?:ч|п|пп)\. ?\d+ (?:ст|ч)\. ?$")


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        text = GLUED.sub(self._glued, text)
        text = ADDED.sub(lambda m: f"{m[1]}{m[2]} дефіс {m[3]}" if int(m[3]) < int(m[2]) else m[0], text)
        text = SEASON.sub(self._season, text)
        return PARTS.sub(self._parts, text)

    @staticmethod
    def _season(found: re.Match[str]) -> str:
        first, second = found[1], found[2]
        if len(second) == 2:
            second = first[:2] + second
        return f"{first}–{second}" if int(second) == int(first) + 1 else found[0]

    def finish(self, text: str, place: Found) -> Found:
        language, before = self.language, ahead(text, place.start)
        if place.key and place.key[0] == "w" and place.key[1] in {"стаття", "частина"} and OF_PART.search(before):
            form = language.words[place.key[1]]["forms"][1]
            return place._replace(key=None, said=form)
        if place.key and place.key[1:] == ("", "", "") and OF_PART_NUMBER.search(before):
            said = language.ordinal(place.key[0], "feminine", "genitive")
            return place._replace(key=None, said=said) if said else place
        if place.minutes and place.key and place.key[1:] == ("", "", "") and place.key[0] % 10 in {1, 2}:
            # Minutes are "хвилини": "15:52" is "п'ятнадцята п'ятдесят дві", "9:01" is "дев'ята нуль одна".
            minutes = place.key[0]
            feminine = next(n for n, about in language.tables.items() if about[:3] == (False, "feminine", ""))
            said = language.say(feminine, minutes)
            zero = f"{language.say(language.first, 0)} " if minutes < 10 else ""
            return place._replace(key=None, said=f" {zero}{said}") if said else place
        return place

    def _glued(self, found: re.Match[str]) -> str:
        """A word glued to the digits stands apart: "7каналу" is "сьомого каналу"; an adjective grows together."""
        digits, word = found.groups()
        if word in self.language.short or word in self.language.scales:
            return found[0]
        if ADJECTIVE.fullmatch(word):
            return f"{digits}-{word}"
        if ENDING.fullmatch(word):
            # "1ого" is "1-ого", "першого".
            return f"{digits}-{word}"
        return f"{digits} {word}"

    @staticmethod
    def _parts(found: re.Match[str]) -> str:
        """One number for the whole sum, when each part is smaller than the one before."""
        parts = re.findall(r"(\d+)(?: (млрд|млн|тис)\.?)?", found[0])
        total, last = 0, 10**12
        for digits, scale in parts:
            size = SCALES[scale] if scale else 1
            if size >= last or (scale and int(digits) >= 1000) or (size == 1 and last != 1000):
                return found[0]
            total, last = total + int(digits) * size, size
        # "тис." at the end of a sentence keeps its full stop.
        stop = found[0].endswith(".") and re.match(r"\s*(?:$|[^\W\d_a-zа-яґєії])", found.string[found.end() :])
        return str(total) + ("." if stop else "")

    def roman(self, found: re.Match[str], _noun: str, _dot: int) -> list[Found] | None:
        digits = found["digits"]
        number = from_roman(digits)
        if len(digits) < 2 or roman(number) != digits or not LATIN_NAME.search(ahead(found.string, found.start())):
            return None
        return [Found(found.start(), found.end(), (number, "", "", ""))]
