"""Makes training pairs from real text: numbers and units written as words become digits and short forms.

The words of the writer are the right answer, so nobody has to label anything. Digits appear in the pairs about as often
as people really write them in the same place.
"""

import json
import pickle
import random
import re
from collections import Counter, defaultdict
from functools import partial
from itertools import pairwise
from multiprocessing import Pool
from typing import TYPE_CHECKING, NamedTuple

import pyarrow.parquet as pq

from .digits import Digits
from .language import Key, Language
from .written import SIGNS, from_roman, glued, roman

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

SENTENCE = re.compile(r"(?<=[.!?…])\s+(?=[«\"“„(—–-]?\s?[^\W\d_a-z])|\n+")
# Where "3. Oktober" is an ordinal, a full stop after digits does not end a sentence.
SENTENCE_AFTER_ORDINALS = re.compile(r"(?<=[.!?…])(?<!\d\.)\s+(?=[«\"“„(—–-]?\s?[^\W\d_a-z])|\n+")
MARKED = re.compile(r"\. ([^\W\d_]+)")
WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
# "L'otto marzo", "d'une": an apostrophe ends a word.
WORD_BEFORE_APOSTROPHE = re.compile(r"[^\W\d_]+")
DIGITS = re.compile(
    r"(?<![\w.,:/–-])(\d{1,3}(?:[ \u00a0]\d{3})+|\d{1,7})(?:-([^\W\d_]{1,3}))?(?![\w:/–-]|[.,]\d)",
)
RANGE = re.compile(
    r"(?<![\w.,:/–-])(\d{1,4})(?:( ?[–-] ?)| ([^\W\d_]+) )(\d{1,4}) ([^\W\d_]+)",
)
ROMAN = re.compile(r"(?<![\w-])(?P<digits>[XVI]+)(?= [^\W\d_])")
TIME = re.compile(r"(?<!\d)\d{1,2}:\d\d(?!\d)")
TWO = re.compile(r"(?<![\d.,:])\d{1,2} [^\W\d_]+ \d{1,2} ([^\W\d_]+)")
DASHES = {"-", "–", " - ", " – "}
HOUR, YEAR, CENTURY = "duration-hour", "duration-year", "duration-century"
MOST_WORDS = 9
LONGEST = 320

Word = tuple[int, int, str]


class Place(NamedTuple):
    start: int
    end: int
    key: Key
    right: list[str]


class Edit(NamedTuple):
    start: int
    end: int
    text: str
    places: list[Place]


class Counts(NamedTuple):
    """How numbers are written in real text. Sizes are those of `size`; a word is the one after the number."""

    digits: Counter  # (size, beside)
    spoken: Counter  # (size, ordinal, beside)
    endings: Counter  # word, and "-ending" for the endings themselves
    roman: Counter  # word
    units: Counter  # short form
    cases: Counter  # (ordinal, word, case)
    seen: dict[str, list[int]]  # word -> some numbers written before it
    genders: Counter = Counter()  # noqa: RUF012  (gender, noun after an article)


def size(number: int) -> int:
    if number < 3:
        return number
    return next((i for i, top in enumerate((5, 21, 100, 1000, 2101), 3) if number < top), 8)


def word_after(text: str, words: list[Word], index: int) -> str:
    return words[index][2] if 0 < index < len(words) and text[words[index - 1][1] : words[index][0]] == " " else ""


def beside(text: str, start: int, after: str) -> str:
    """The word after a number, or "<" and the word before it when none follows."""
    before = re.search(r"([^\W\d_][\w']*)[ \u00a0]$", text[max(0, start - 30) : start])
    return after or "<" + (before[1].lower() if before else "")


class Miner:
    def __init__(self, language: Language, counts: Counts | None = None) -> None:
        self.language = language
        self.word = WORD_BEFORE_APOSTROPHE if language.elision else WORD
        # "Quatre-vingt-dix": marks that may stand where the tables have a space.
        self.gaps = {" ", *(one for one, other in language.folds.items() if other == " ")}
        self.glued = re.compile(rf"(?<![\w.,:/–-])(\d{{1,4}})({glued(language)})")
        suffixes = "|".join(sorted(map(re.escape, language.endings), key=len, reverse=True))
        self.roman = (
            re.compile(ROMAN.pattern.replace("(?= ", f"(?P<suffix>{suffixes})?(?= "))
            if language.roman_suffix
            else ROMAN
        )
        self.spoken: dict[str, tuple[int, frozenset[str]]] = {}
        numbers = [*range(1, 10_000), *(k * 1000 for k in range(10, 1000))]
        numbers += [*(k * 10**6 for k in range(1, 1000)), *(k * 10**9 for k in range(1, 100))]
        for number in numbers:
            for said, tables in language.options(number).items():
                if said not in language.not_numbers:
                    self.spoken.setdefault(language.fold(said), (number, tables))
            for said in filter(None, (language.say(table, number) for table in language.heard_tables)):
                self.spoken.setdefault(language.fold(said), (number, frozenset({language.first})))
        for cache in (language.options, language.say):
            cache.cache_clear()
        self.starts = {said.split()[0] for said in self.spoken}
        self.parts = {word for said in self.spoken for word in said.split()}
        self.long: dict[str, list[str]] = defaultdict(list)
        for name, unit in language.units.items():
            for form in set(unit["forms"].values()):
                self.long[language.fold(form)].append(name)
        self.longest_unit = max(len(form.split()) for form in self.long)
        self.words = {language.fold(form): name for name, word in language.words.items() for form in word["forms"]}
        self.years = {
            form for key, form in language.units[YEAR]["forms"].items() if not key.startswith(("one", "other"))
        }
        self.months = {language.fold(month) for month in language.months}
        short = "|".join(re.escape(s) for s in language.units["duration-year"]["short"] if len(s) < 3)
        year = rf"(?P<year>(?:1[89]|20)\d\d)(?![\d-])(?P<short> ?(?:{short})(?!\w)\.?)?"
        self.dates = re.compile(
            rf"(?:(?P<before>[^\W\d_]+) )?(?:(?P<first>\d{{1,2}})(?: (?:{'|'.join(language.joins)}) |[-–]| [-–] ))?"
            r"(?<![\d.,:/])(?P<day>\d{1,2}) "
            rf"(?:{'|'.join(language.months)})\b(?: {year})?"
        )
        self.seasons = re.compile(rf"\b(?i:{'|'.join(language.year_after) or '(?!)'}) {year}")
        if counts:
            self._learn(counts)

    def words_of(self, text: str) -> list[Word]:
        return [(m.start(), m.end(), self.language.fold(m.group())) for m in self.word.finditer(text)]

    def next_word(self, text: str, end: int) -> str:
        found = self.word.match(text, end + 1) if text[end : end + 1] in {" ", "\u00a0"} else None
        return self.language.fold(found.group()) if found else ""

    def ordinal(self, tables: frozenset[str]) -> bool:
        return any(self.language.tables[t][0] for t in tables)

    def _cases(self, tables: frozenset[str]) -> set[str]:
        return {case for _, _, case, living in map(self.language.tables.get, tables) if not living}

    def find(self, text: str, words: list[Word]) -> Iterator[tuple[int, int, int, frozenset[str]]]:
        """Numbers written as words: first word, the word after the last, number, tables."""
        i = 0
        while i < len(words):
            if words[i][2] not in self.starts:
                i += 1
                continue
            j = i + 1
            while (
                j < len(words)
                and j - i < MOST_WORDS
                and words[j][2] in self.parts
                and text[words[j - 1][1] : words[j][0]] in self.gaps
            ):
                j += 1
            for k in range(j, i, -1):
                if found := self.spoken.get(" ".join(w[2] for w in words[i:k])):
                    yield i, k, *found
                    i = k
                    break
            else:
                i += 1

    def sentences(self, path: Path, group: int) -> Iterator[str]:
        for document in pq.ParquetFile(path).read_row_group(group, columns=["text"])["text"].to_pylist():
            text = re.sub(r"[’ʼ‘`´]", "'", document).replace("\u0301", "")
            before = ""
            for part in (SENTENCE_AFTER_ORDINALS if self.language.mark else SENTENCE).split(text):
                sentence, before = f"{before}{part.strip()}", ""
                last = self.language.mark and re.search(r" ([^\W\d_]+)\.$", sentence)
                if last and self.language.fold(last[1]) in self.parts and len(sentence) < 150:
                    # A number at the end is worth reading only with the next sentence: "15. Sonra" is no ordinal.
                    before = f"{sentence} "
                    continue
                foreign = self.language.letters
                if 15 <= len(sentence) <= 300 and not (foreign and foreign.search(sentence)):
                    yield sentence

    def count(self, path: Path, group: int) -> Counts:
        counts, rng = Counts(*(Counter() for _ in range(6)), defaultdict(list)), random.Random(0)
        genders: Counter = Counter()
        for text in self.sentences(path, group):
            words = self.words_of(text)
            for first, end, number, tables in self.find(text, words):
                ordinal, word = self.ordinal(tables), word_after(text, words, end)
                counts.spoken[size(number), ordinal, beside(text, words[first][0], word)] += 1
                counts.cases.update((ordinal, word, case) for case in self._cases(tables))
            for found in self.glued.finditer(text) if self.language.endings else ():
                counts.endings.update([self.next_word(text, found.end()), "-" + found[2]])
            for found in DIGITS.finditer(text):
                if self.language.endings and self.glued.match(text, found.start()):
                    continue
                number, word = int(re.sub(r"\D", "", found[1])), self.next_word(text, found.end())
                if found[2]:
                    counts.endings.update([word, "-" + found[2]])
                    continue
                if self.language.mark and (marked := MARKED.match(text, found.end())):
                    counts.endings.update([marked[1].lower(), "-."])
                    continue
                counts.digits[size(number), beside(text, found.start(), word)] += 1
                if word and (len(counts.seen[word]) < 20 or rng.random() < 0.05):
                    counts.seen[word].append(number)
                unit = re.match(r"[ \u00a0]?([^\s\d,;()]{1,8})", text[found.end() :])
                if unit and (short := unit[1].rstrip(".")) in self.language.short:
                    rule = self.language.short_if.get(short)
                    if not rule or rule.match(text, found.end() + unit.start(1) + len(short)):
                        counts.units[short] += 1
                sign = re.search(r"([^\s\d]{1,3})[ \u00a0]?$", text[max(0, found.start() - 4) : found.start()])
                if sign and sign[1] in self.language.short and sign[1][-1] in SIGNS:
                    counts.units[sign[1]] += 1
            for found in self.roman.finditer(text):
                suffix = found.groupdict().get("suffix")
                if suffix and not self.language.ends_roman(from_roman(found["digits"]), suffix):
                    continue
                if found["digits"] not in self.language.not_roman:
                    counts.roman[self.next_word(text, found.end())] += 1
            for (_, end, article), (start, _, noun) in pairwise(words if self.language.articles else ()):
                if start == end + 1 and (gender := self.language.articles.get(article)):
                    genders[gender, noun] += 1
        return counts._replace(seen=dict(counts.seen), genders=genders)

    def _learn(self, counts: Counts) -> None:
        self.counts = counts
        self.by_word: Counter = Counter()
        self.by_size: Counter = Counter()
        for (group, ordinal, word), times in counts.spoken.items():
            self.by_word[ordinal, word] += times
            self.by_size[group, ordinal] += times
        written: Counter = Counter()
        for (group, word), times in counts.digits.items():
            # Only beside words: numbers that stand alone are mostly those of lists and tables.
            if not word.startswith("<"):
                share = self.ordinal_share(group, word)
                written[group, True] += times * share * (counts.spoken[group, True, word] > 0)
                written[group, False] += times * (1 - share) * (counts.spoken[group, False, word] > 0)
        self.usual = {key: min(1.0, written[key] / (times + 1)) for key, times in self.by_size.items()}
        endings = {k[1:]: n for k, n in counts.endings.items() if k.startswith("-")}
        rare = sum(endings.values()) / 300
        self.endings = {ending: n for ending, n in endings.items() if n > rare}
        use: Counter = Counter()
        self.shorts: dict[str, dict[str, int]] = defaultdict(dict)
        for short, names in self.language.short.items():
            if counts.units[short] >= 5:
                for name in names if names[0] == YEAR else names[:1]:
                    use[name] += counts.units[short]
                    # Czech CLDR gives whole words ("let", "dny") as short forms; writing one would change the noun.
                    if short.lower() not in self.long:
                        self.shorts[name][short] = counts.units[short]
        self.unit_of = {
            form: max(names, key=lambda n: use[n]) for form, names in self.long.items() if max(use[n] for n in names)
        }

    def ordinal_share(self, group: int, word: str) -> float:
        """Share of ordinals among spoken numbers of this size before this word."""
        all_sizes = (self.by_size[group, True] + 1) / (self.by_size[group, True] + self.by_size[group, False] + 2)
        ordinal, other = self.by_word[True, word], self.by_word[False, word]
        share = (ordinal + 2 * all_sizes) / (ordinal + other + 2)
        ordinal, other = self.counts.spoken[group, True, word], self.counts.spoken[group, False, word]
        return (ordinal + 2 * share) / (ordinal + other + 2)

    def numbered(self, word: str) -> bool:
        """Whether 1 before this word is "first": people write "5 клас" too, but after "1 донька" never "5 донька"."""
        # Not with 3 and 4: the plural of "3 паспорти" is also that of "перші паспорти".
        return self.counts.digits[size(5), word] > self.counts.digits[1, word]

    def digit_rate(self, number: int, ordinal: bool, word: str) -> float:
        """How many times people write this with digits for each time they write it with words."""
        group, share = size(number), self.ordinal_share(size(number), word)
        rate = self.counts.digits[group, word] * (share if ordinal else 1 - share) + self.usual.get((group, ordinal), 0)
        # The rest is the pronoun "один до одного", or "перша донька", which people write "1-ша".
        if number == 1 and ordinal != self.numbered(word):
            rate /= 10
        elif number == 1 and not ordinal and self.language.bare_ordinals == "one":
            # "Un" is mostly an article here, and each one teaches the gender of its noun.
            return max(0.03, rate / (self.counts.spoken[group, ordinal, word] + 1))
        return rate / (self.counts.spoken[group, ordinal, word] + 1)

    def another(
        self, number: int, tables: frozenset[str], unit: str, word: str, rng: random.Random, *, decimals: bool = False
    ) -> tuple[int, str, list[str]] | None:
        """Another number for the same place, if the grammar gives exactly one way to say it."""
        seen, ordinal, plural = self.counts.seen.get(word), self.ordinal(tables), self.language.plural
        for _ in range(8):
            if seen and rng.random() < 0.7:
                other = rng.choice(seen)
            elif ordinal and rng.random() < 0.2:
                other = rng.randint(100, 2100)
            else:
                other = int(10 ** rng.uniform(0, 2 if ordinal else 3.6))
            if not 0 < other < 10**7 or (word in self.months and other > 31):
                continue
            if unit in self.language.clock_units and other > 24:
                continue
            # "2019. Sonntag": people write a full stop after the digits of a small ordinal only.
            if ordinal and other >= (
                1000 if self.language.mark and not unit else 100 if self.language.endings else 10**7
            ):
                continue
            after = ""
            if decimals:
                after = str(rng.randint(1, 9)) if rng.random() < 0.8 else f"{rng.randint(1, 99):02}"
            elif not ordinal and (plural(other) != plural(number) or ((other == 1) != (number == 1) and word)):
                continue
            right = [said for said, by in self.language.options(other, after, unit).items() if by & tables]
            if len(right) == 1:
                return other, after, right
        return None

    def ending(self, number: int, tables: frozenset[str], rng: random.Random) -> str:
        """An ending that people write after the digits of this ordinal, for example "го" in "5-го"."""
        said = {s: by & tables for s, by in self.language.options(number).items() if by & tables}
        if len(said) != 1:
            return ""
        ((one, by),) = said.items()
        fits = {e: n for e, n in self.endings.items() if e == "." or any(self.language.fits(e, one, t) for t in by)}
        return rng.choices([*fits], [*fits.values()])[0] if fits else ""

    def marked(self, number: int, ending: str) -> str:
        return f"{number}{ending}" if ending in {".", *self.language.endings} else f"{number}-{ending}"

    def pair(self, text: str, rng: random.Random, *, change: bool) -> tuple[str, list[Place]] | None:
        """The text with digits, and the right words for each place. `change` puts other numbers in some."""
        words = self.words_of(text)
        edits = self._numbers(text, words, rng, change=change)
        taken = [(e.start, e.end) for e in edits]
        ranges = self._ranges(text, taken, rng)
        taken += [(e.start, e.end) for e in ranges]
        edits += ranges + self._unit_words(text, taken, rng) + self._other_words(text, words, rng)
        if self.language.articles:
            edits += self._nouns(text, [*taken, *((e.start, e.end) for e in edits)], rng, change=change)
        if self.language.year_before:
            edits += self._years_after(text, [*taken, *((e.start, e.end) for e in edits)], rng, change=change)
        elif self.language.year_table:
            edits += self._years(text, [*taken, *((e.start, e.end) for e in edits)], rng)
        if self.language.date_cases:
            edits += self._dates(text, [*taken, *((e.start, e.end) for e in edits)], rng, change=change)
        if self.language.mark:
            edits = [e for edit in edits if (e := self._before_stop(text, edit))]
        if self.language.bare_ordinals is not True:
            edits = [edit for edit in edits if not any(self._bare_ordinal(place) for place in edit.places)]
        if not edits:
            return None
        edits.sort(key=lambda e: e[:2])
        out, position, length, places = [], 0, 0, []
        for edit in edits:
            if edit.start < position:
                continue
            out += [text[position : edit.start], edit.text]
            length += edit.start - position
            places += [p._replace(start=p.start + length, end=p.end + length) for p in edit.places]
            length, position = length + len(edit.text), edit.end
        out.append(text[position:])
        return "".join(out), places

    def gender(self, noun: str) -> str:
        """The gender of a noun, if its articles agree: "las personas" is feminine."""
        if not (genders := set(self.language.articles.values())):
            return ""
        # French articles show the gender in the singular only: "la page", "21 pages".
        for form in (noun, noun.removesuffix("s")):
            times = {gender: self.counts.genders[gender, form] for gender in genders}
            best = max(times, key=lambda gender: times[gender])
            if times[best] >= 20 and times[best] > 0.95 * sum(times.values()):
                return best
        return ""

    def _nouns(self, text: str, taken: list[tuple[int, int]], rng: random.Random, *, change: bool) -> list[Edit]:
        """Digits of the writer before a noun of a known gender: "200 personas" is "doscientas personas"."""
        edits = []
        for found in DIGITS.finditer(text):
            start, end = found.span()
            number, noun = int(re.sub(r"\D", "", found[1])), self.next_word(text, end)
            if (
                found[2]
                or number < 2
                or not noun
                or noun in self.unit_of
                or any(a < end and start < b for a, b in taken)
            ):
                continue
            if 1900 <= number <= 2100 or not (gender := self.gender(noun)):
                continue
            written = found[1]
            if change and rng.random() < 0.5:
                tens, hundreds = rng.randint(1, 9) * 10, rng.randint(200, 999)
                others = [2, tens + 1, tens + 2, hundreds, hundreds * 10, rng.randint(1, 9) * 100 + 1]
                others = [n for n in others if len(self.language.choices((n, "", "", ""))) > 1]
                number = rng.choice(others)
                written = self._digits(number, rng)
            options = self.language.options(number)
            right = [
                said
                for said, tables in options.items()
                if any(self.language.tables[t][:3] == (False, gender, "") for t in tables)
            ]
            if right and len(self.language.choices((number, "", "", ""))) > 1:
                edits.append(Edit(start, end, written, [Place(0, len(written), (number, "", "", ""), right)]))
        return edits

    def _cased(self, text: str, start: int, options: dict[str, frozenset[str]]) -> dict[str, frozenset[str]]:
        """Without the cases that cannot follow the word before the number."""
        before = re.search(r"([^\W\d_]+)[ \u00a0]$", text[max(0, start - 30) : start])
        allowed = self.language.case_after.get(before[1].lower()) if before and len(options) > 1 else None
        if not allowed:
            return options
        return {s: t for s, t in options.items() if self._cases(t) & set(allowed)} or options

    def _years(self, text: str, taken: list[tuple[int, int]], rng: random.Random) -> list[Edit]:
        """Digits of a year that no noun follows are said as a year: "1995" is "neunzehnhundertfünfundneunzig"."""
        edits = []
        for found in re.finditer(r"(?<![\w.,:/€$-])1[1-9]\d\d(?![\w.,:/%°-])", text):
            start, end = found.span()
            if any(a < end and start < b for a, b in taken) or rng.random() > 0.5:
                continue
            if re.match(r"\s*[€$%°]|\s+[^\W\d_]*[A-ZÄÖÜ]", text[end:]):
                continue
            said = self.language.say(self.language.year_table, int(found[0]))
            if said:
                edits.append(Edit(start, end, found[0], [Place(0, end - start, (int(found[0]), "", "", ""), [said])]))
        return edits

    def _years_after(self, text: str, taken: list[tuple[int, int]], rng: random.Random, *, change: bool) -> list[Edit]:
        """Digits of a year after a word such as "en": "en 2019" becomes "en 2001", which is "dos mil uno"."""
        edits = []
        for found in re.finditer(
            r"(?<![\w.,:/€$-])([^\W\d_]+) ((?:1[89]|20[0-3])\d{1,2})(?![\w.,:/%°-]*\d|[%°-]| ?[€$%°])", text
        ):
            start, end = found.span(2)
            if found[1].lower() not in self.language.year_before or len(found[2]) != 4:
                continue
            if any(a < end and start < b for a, b in taken):
                continue
            # "De 2001 personas" counts them.
            noun = self.next_word(text, end)
            if noun in self.unit_of or self.gender(noun or "") or re.match(r" [^\W\d_]+s\b", text[end:]):
                continue
            number = int(found[2])
            if change and self.language.year_span:
                number = rng.choice([number, number, rng.randint(1100, 2060), rng.randint(1800, 2030)])
            elif change:
                number = rng.choice([2001, 2001, 2021, 2011, 2031, rng.randint(180, 199) * 10 + 1])
            said = self.language.say(self.language.year_table, number)
            if said and said in self.language.choices((number, "", "", "")):
                edits.append(Edit(start, end, str(number), [Place(0, 4, (number, "", "", ""), [said])]))
        return edits

    def _year_of(self, text: str, found: re.Match[str]) -> list[Edit]:
        """The year of a date is a genitive: "14 октября 2014 г.", "летом 1986"."""
        number, (start, end) = int(found["year"]), found.span("year")
        if not (said := self.language.ordinal(number, "masculine", "genitive")):
            return []
        if found["short"]:
            end, said = found.end("short"), f"{said} {self.language.date_noun}"
        key = (number, "", "duration-year" if found["short"] else "", "")
        return [Edit(start, end, text[start:end], [Place(0, end - start, key, [said])])]

    def _dates(self, text: str, taken: list[tuple[int, int]], rng: random.Random, *, change: bool) -> list[Edit]:
        """Dates of the writer: the word before them gives the case of the day, the year after a month is a genitive."""
        edits, cases = [], self.language.date_cases
        for found in self.dates.finditer(text):
            if any(a < found.end() and found.start() < b for a, b in taken) or not 1 <= int(found["day"]) <= 31:
                continue
            before, rest = (found["before"] or "").lower(), text[found.end() :]
            case = cases.get(before, cases[""])
            if before in self.language.date_names:
                case = "" if re.match(r"\s*(?:[.,!]|$)", rest) else None
            # "14 октября — день города" and headings may have any case.
            if case is None or re.match(r"\s*[-–—|:]", rest) or (not before and len(text) < 40):
                continue
            for name in ("first", "day"):
                if not found[name]:
                    continue
                number = rng.randint(1, 31) if change and rng.random() < 0.5 else int(found[name])
                if said := self.language.ordinal(number, self.language.date_gender, case):
                    place = Place(0, len(str(number)), (number, "", "", ""), [said])
                    edits.append(Edit(*found.span(name), str(number), [place]))
            if found["year"]:
                edits += self._year_of(text, found)
        for found in self.seasons.finditer(text):
            if not any(a < found.end() and found.start() < b for a, b in taken):
                edits += self._year_of(text, found)
        return edits

    def _counted_hour(self, unit: str) -> bool:
        return unit in self._clock_units() and not self.language.clock_ordinal and not self.language.clock_form

    def _clock_units(self) -> set[str]:
        # German says the time with "Uhr"; "zwölf Stunden" is always a length of time.
        return self.language.clock_units or {HOUR}

    def _bare_ordinal(self, place: Place) -> bool:
        if len(place.key) != 4 or place.key[3] or (self.language.bare_ordinals == "one" and place.key[0] == 1):
            return False
        options = self._folded(*place.key)
        return all(self.ordinal(options.get(self.language.fold(right), frozenset())) for right in place.right)

    def _folded(self, number: int, decimals: str = "", unit: str = "", ending: str = "") -> dict[str, frozenset[str]]:
        fold = self.language.fold
        return {fold(s): t for s, t in self.language.options(number, decimals, unit, ending).items()}

    def _before_stop(self, text: str, edit: Edit) -> Edit | None:
        """Digits before a full stop are read with it, as the reader does: "3. Dann" ends a sentence or is "dritte"."""
        last = edit.places[-1] if edit.places else None
        if not last or last.end != len(edit.text):
            return edit
        # The reader takes "2." as an ordinal only before a word, so "Zdjęcie 2.:" would teach the wrong thing.
        if last.key[3:] == (".",) and not re.match(r"[ \u00a0]+[^\W\d_]", text[edit.end :]):
            return None
        if not MARKED.match(text, edit.end):
            return edit
        number, decimals, unit, ending = last.key
        if ending:
            return None if ending == "." else edit
        if decimals or unit:
            return edit
        place = last._replace(end=last.end + 1, key=(number, "", "", "."), right=[right + "." for right in last.right])
        return edit._replace(end=edit.end + 1, text=edit.text + ".", places=[*edit.places[:-1], place])

    def _numbers(self, text: str, words: list[Word], rng: random.Random, *, change: bool) -> list[Edit]:
        found = [f for f in self.find(text, words) if not re.search(r"\d[\s\d.,]*$", text[: words[f[0]][0]])]
        edits, i = [], 0
        while i < len(found):
            i += 1
            two = i < len(found) and (
                self._time(text, words, found[i - 1], found[i])
                or self._said_range(text, words, found[i - 1], found[i], rng)
            )
            if two:
                edits.append(two)
                i += 1
                continue
            edit = i < len(found) and self._first_of_two(text, words, found[i - 1], found[i], rng, change=change)
            edit = edit or self._with_unit(text, words, found[i - 1], rng, change=change)
            if edit := edit or self._alone(text, words, found[i - 1], rng, change=change):
                edits.append(edit)
        return edits

    def two_days(self, text: str) -> bool:
        return any(found[1].lower() in self.months for found in TWO.finditer(text))

    def choice(self, places: list[Place]) -> bool:
        """Whether there is anything to choose: "5 personas" teaches nothing, "200 personas" does."""
        return any(len(self.language.choices(place.key)) > 1 for place in places)

    def rare(self, text: str) -> bool:
        return bool(not self.language.clock_form and TIME.search(text)) or self.two_days(text)

    def clock(self, number: int, tables: frozenset[str]) -> bool:
        """Whether this can be an hour of the day: "о сьомій" in Ukrainian, "v devět" in Czech."""
        gender, ordinal = self.language.units[HOUR]["gender"], self.language.clock_ordinal
        kinds = [self.language.tables[t][:2] for t in tables]
        return (
            not self.language.clock_form
            and 0 < number <= 24
            and any(kind == (True, gender) if ordinal else not kind[0] for kind in kinds)
        )

    def _first_of_two(
        self, text: str, words: list[Word], one: tuple, two: tuple, rng: random.Random, *, change: bool
    ) -> Edit | None:
        """The first of two that share a noun: "з дев'ятої до шостої години", "з першого до третього липня"."""
        first, last, number, tables = one
        start, end, other, others = two
        if start - last != 1 or not self.ordinal(tables) or not self.ordinal(others) or rng.random() > 0.6:
            return None
        a, b, noun = words[first][0], words[last - 1][1], word_after(text, words, end)
        right = [text[a:b].lower()]
        if self.unit_of.get(noun) == HOUR and self.clock(number, tables) and self.clock(other, others):
            return self._bare(text, (a, b), number, HOUR, right, rng)
        if noun not in self.months or number > 31:
            return None
        if change and (day := self.another(number, tables, "", noun, rng)):
            number, _, right = day
        return Edit(a, b, str(number), [Place(0, len(str(number)), (number, "", "", ""), right)])

    def _said_range(self, text: str, words: list[Word], one: tuple, two: tuple, rng: random.Random) -> Edit | None:
        """Both numbers or none: "дві-три години" becomes "2-3 години", never "2-три"."""
        first, last, low, tables = one
        start, end, high, others = two
        dash = text[words[last - 1][1] : words[start][0]]
        if start != last or dash not in DASHES or low >= high or not tables & others:
            return None
        if rng.random() > self.digit_rate(high, self.ordinal(others), word_after(text, words, end)):
            return None
        a, b = words[first][0], words[end - 1][1]
        middle = len(str(low)) + 1
        places = [Place(0, middle - 1, (low, "", "", ""), [text[a : words[last - 1][1]].lower()])]
        places.append(Place(middle, middle + len(str(high)), (high, "", "", ""), [text[words[start][0] : b].lower()]))
        return Edit(a, b, f"{low}{rng.choice('-–')}{high}", places)

    def _time(self, text: str, words: list[Word], hours: tuple, minutes: tuple) -> Edit | None:
        """Two numbers side by side, such as "чотирнадцятій тридцять", are a time: 14:30."""
        first, last, hour, tables = hours
        start, end, minute, minute_tables = minutes
        if not (self.clock(hour, tables) and 10 <= minute <= 59 and self.language.first in minute_tables):
            return None
        if start != last or text[words[last - 1][1] : words[start][0]] != " ":
            return None
        if word_after(text, words, end) in self.counts.seen:
            return None
        a, b, c, d = words[first][0], words[last - 1][1], words[start][0], words[end - 1][1]
        left = len(str(hour))
        places = [Place(0, left, (hour, "", "", ""), [text[a:b].lower()])]
        places.append(Place(left + 1, left + 3, (minute, "", "", ""), [text[c:d].lower()]))
        return Edit(a, d, f"{hour}:{minute}", places)

    def _with_unit(
        self, text: str, words: list[Word], found: tuple, rng: random.Random, *, change: bool
    ) -> Edit | None:
        first, last, number, tables = found
        gaps = {" ", "-"} if self.language.before_nouns else {" "}
        if last >= len(words) or text[words[last - 1][1] : words[last][0]] not in gaps or rng.random() > 0.6:
            return None
        for stop in range(min(len(words), last + self.longest_unit), last, -1):
            noun = self.language.fold(text[words[last][0] : words[stop - 1][1]])
            if noun in self.unit_of:
                break
        else:
            return None
        unit, start, end = self.unit_of[noun], words[first][0], words[stop - 1][1]
        said = self.language.spelled(self.language.fold(text[start : words[last - 1][1]])) + " " + noun
        tables = self._folded(number, "", unit).get(said, frozenset())
        if not tables:
            return None
        ordinal, right, decimals = self.ordinal(tables), [said], ""
        if ordinal and self.language.endings:
            return None
        word, group = noun.split()[0], size(number)
        bare = not ordinal if self._counted_hour(unit) else ordinal
        if bare and rng.random() < (0.8 if unit == HOUR else 0.4):
            bare, hour = [said[: -len(noun) - 1]], number
            if change and unit == HOUR and (other := self.another(number, tables, unit, word, rng)) and other[0] <= 24:
                hour, bare = other[0], [other[2][0][: -len(noun) - 1]]
            if edit := self._bare(text, (start, end), hour, unit, bare, rng):
                return edit
        if change and rng.random() < 0.5:
            other = self.another(number, tables, unit, word, rng, decimals=not ordinal and rng.random() < 0.2)
            if other:
                number, decimals, right = other
        mark = rng.choice(",,,." if "." not in self.language.groups else ",")
        ending, digits = "", self._digits(number, rng) + (mark + decimals if decimals else "")
        if ordinal:
            times = self.counts.roman[word]
            if number < 40 and rng.random() < times / (times + self.counts.digits[group, word] + 1):
                ending, digits = "o", roman(number)
            elif rng.random() < 0.15 and (ending := self.ending(number, tables, rng)):
                digits = self.marked(number, ending)
            # Nobody writes "2 тиж." for "другий тиждень".
            if not ending and number < 1000 and unit not in {HOUR, CENTURY}:
                return None
        written = self._short(digits, unit, text[words[last][0] : end], rng, after=text[end : end + 12])
        return Edit(start, end, written, [Place(0, len(written), (number, decimals, unit, ending), right)])

    def _bare(
        self, text: str, span: tuple[int, int], number: int, unit: str, right: list[str], rng: random.Random
    ) -> Edit | None:
        """The noun gives the form and goes: "у 2014 році" becomes "у 2014", "о сьомій годині" becomes "о 7:00"."""
        start, end = span
        rest = self.word.match(text, end + 1)
        if text[end + 1 : end + 2].isdigit() or (rest and self.language.fold(rest.group()) in self.starts):
            return None
        if unit == YEAR and number >= 1000:
            return Edit(start, end, str(number), [Place(0, len(str(number)), (number, "", "", ""), right)])
        before = re.search(r"([^\W\d_]+) $", text[:start])
        counted = not self.language.clock_ordinal and (
            not before or before[1].lower() not in self.language.clock_before
        )
        hour = unit in self._clock_units() if not self.language.clock_ordinal else unit == HOUR
        if not hour or not 0 < number <= 24 or counted:
            return None
        direct = right
        if not self.language.clock_ordinal:
            # "v deset hodin" is "v 10:00", "v deseti hodinách" is not said with the time.
            options = self._folded(number)
            direct = [
                r
                for r in right
                if any(self.language.tables[t][2] in {"", "accusative"} for t in options.get(self.language.fold(r), ()))
            ]
            if self.language.clock == "cardinal":
                right = direct
            if not right:
                return None
        place = Place(0, len(str(number)), (number, "", "", ""), right)
        way = rng.random()
        if way < 0.2:
            return Edit(start, end, str(number), [place])
        # "До девяти часов" is "до 9:00", and the minutes of "до 9:30" would also change their form.
        if way < 0.7 or not direct:
            return Edit(start, end, f"{number}:00", [place])
        minute, left = rng.randint(10, 59), place.end + 1
        said = self.language.say(self.language.first, minute)
        places = [place, Place(left, left + 2, (minute, "", "", ""), [said])] if said else [place]
        return Edit(start, end, f"{number}:{minute}", places)

    def _short(self, digits: str, unit: str, noun: str, rng: random.Random, after: str = "") -> str:
        number = int(re.sub(r"\D", "", digits) or 0)
        unit_of = partial(self.language.unit_of, number=number, roman=not number)
        shorts = {s: n for s, n in self.shorts[unit].items() if unit_of(s) == unit}
        if not shorts:
            return f"{digits} {noun}"
        short = rng.choices([*shorts], [*shorts.values()])[0]
        sign = not short[0].isalpha()
        if short[-1] in SIGNS and rng.random() < (0.5 if len(short) == 1 else 0.95):
            return short + " " * (len(short) > 1) + digits
        gap = "" if digits[-1].isdigit() and rng.random() < (0.5 if sign else 0.1) else " "
        # CLDR's short forms keep the full stop of an abbreviation.
        dotted = any(s.rstrip(".") == short and s.endswith(".") for s in self.language.units[unit]["short"])
        rule = self.language.short_if.get(short)
        if rule and not dotted and not rule.match(after):
            return f"{digits} {noun}"
        return digits + gap + short + ("." if dotted and after[:1] != "." and (rule or rng.random() < 0.7) else "")

    def _digits(self, number: int, rng: random.Random) -> str:
        return (
            f"{number:,}".replace(",", rng.choice(self.language.groups))
            if number >= 10_000 and rng.random() < 0.6
            else str(number)
        )

    def _alone(self, text: str, words: list[Word], found: tuple, rng: random.Random, *, change: bool) -> Edit | None:
        first, last, number, tables = found
        start, end, word = words[first][0], words[last - 1][1], word_after(text, words, last)
        ordinal, group = self.ordinal(tables), size(number)
        right = [self.language.spelled(text[start:end].lower())]
        # "Людовик Чотирнадцятий": a capital letter in the number means a ruler, and those are written "XIV".
        ruler = ordinal and number < 40 and text[start].isupper() and re.search(r"[^\W\d_] $", text[:start])
        ruler = ruler and self.language.capital_rulers
        if ruler and rng.random() < 0.8:
            return Edit(start, end, roman(number), [Place(0, len(roman(number)), (number, "", "", "o"), right)])
        if self.language.endings and ordinal:
            return self._glued(text, (start, end), number, tables, right, rng, change=change)
        if text[start - 1 : start] == "-" or rng.random() > self.digit_rate(number, ordinal, beside(text, start, word)):
            return None
        ways = {"digits": self.counts.digits[group, word] * self.ordinal_share(group, word) + 0.3}
        if ordinal:
            ways["ending"] = self.counts.endings[word] + 0.1
            if number < 40 and self.counts.roman[word] > 5:
                ways["roman"] = self.counts.roman[word]
        way = rng.choices([*ways], [*ways.values()])[0]
        other = self.another(number, tables, "", word, rng) if change and rng.random() < 0.55 else None
        if other and (way != "roman" or other[0] < 40):
            number, _, right = other
        written, ending = self._digits(number, rng), ""
        if way == "roman":
            written, ending = roman(number), "o"
        elif way == "ending" or (ordinal and number == 1 and not self.numbered(beside(text, start, word))):
            ending = self.ending(number, tables, rng)
            if ending:
                written = self.marked(number, ending)
            elif number == 1:
                return None
        elif not ordinal and self.language.count_endings and number < 100 and rng.random() < 0.06:
            ending = self.ending(number, tables, rng)
            written = self.marked(number, ending) if ending else written
        return Edit(start, end, written, [Place(0, len(written), (number, "", "", ending), right)])

    def _glued(
        self,
        text: str,
        span: tuple[int, int],
        number: int,
        tables: frozenset[str],
        right: list[str],
        rng: random.Random,
        *,
        change: bool,
    ) -> Edit | None:
        """An ordinal of a language that writes "3ª", "2e" or "XXI secolo"; its ending tells that it is one."""
        start, end = span
        word = self.next_word(text, end)
        month = re.match(r" (?:de )?([^\W\d_]+)", text[end:])
        if number == 1 and month and self.language.fold(month[1]) in self.months:
            if rng.random() < 0.6:
                return Edit(start, end, "1", [Place(0, 1, (1, "", "", ""), right)])
        elif rng.random() > 0.4:
            return None
        elif change and rng.random() < 0.5 and (other := self.another(number, tables, "", word, rng)):
            number, _, right = other
        ending = self.ending(number, tables, rng)
        written = self.marked(number, ending)
        times = self.counts.roman[word] if word in self.language.roman_before else 0
        if number < 40 and times and rng.random() < times / (times + self.counts.endings[word] + 1):
            suffix = self.language.roman_suffix
            written, ending = roman(number) + suffix.get(str(number), suffix.get("", "")), "o"
        return Edit(start, end, written, [Place(0, len(written), (number, "", "", ending), right)]) if ending else None

    def _of_unit(self, number: int, unit: str, word: str, sure: float = 0.9) -> dict[str, frozenset[str]]:
        """Ways to say a number that the writer put before this form of a unit, if it is clear which kind it is."""
        options = {s: t for s, t in self._folded(number, "", unit).items() if s.endswith(" " + word)}
        share, kinds = self.ordinal_share(size(number), word), {self.ordinal(t) for t in options.values()}
        if number == 1 and len(kinds) == 2:
            kind = self.numbered(word)
        elif share > (0.3 if kinds == {True} else sure):
            kind = True
        elif share < (0.7 if kinds == {False} else 1 - sure):
            kind = False
        else:
            return {}
        if kind and self.language.endings:
            return {}
        options = {s[: -len(word) - 1]: t for s, t in options.items() if self.ordinal(t) == kind}
        if kind:  # "До 10 години" is one hour, not "десяті години".
            gender = self.language.units[unit]["gender"]
            one = {s: t for s, t in options.items() if any(self.language.tables[name][1] == gender for name in t)}
            options = one or options
        # "Року" is also a dative, but with a number people use it only as the genitive.
        times = {s: max(self.counts.cases[kind, word, case] for case in self._cases(t)) for s, t in options.items()}
        return {s: t for s, t in options.items() if times[s] * 20 >= max(times.values())}

    def _unit_words(self, text: str, taken: list[tuple[int, int]], rng: random.Random) -> list[Edit]:
        """Digits of the writer before a unit in words: the unit's form tells the number's form ("у 2014 році")."""
        edits = []
        for found in DIGITS.finditer(text):
            start, end = found.span()
            number, word = int(re.sub(r"\D", "", found[1])), self.next_word(text, end)
            unit = self.unit_of.get(word)
            if not unit or found[2] or not 0 < number < 10**7 or any(a < end and start < b for a, b in taken):
                continue
            # "1 години" is mostly the length "однієї години".
            if rng.random() > (0.9 * (number > 1) if unit == HOUR else 0.35):
                continue
            options = self._cased(text, start, self._of_unit(number, unit, word))
            if not options:
                continue
            right, stop = [*options], end + 1 + len(word)
            ordinal = self.ordinal(next(iter(options.values())))
            if ordinal and unit == YEAR and number >= 1000 and word in self.years:
                continue
            bare = (not ordinal if self._counted_hour(unit) else ordinal) and rng.random() < (
                0.8 if unit == HOUR else 0.4
            )
            if bare and (edit := self._bare(text, (start, stop), number, unit, right, rng)):
                edits.append(edit)
            elif rng.random() < 0.5 and (not ordinal or number >= 1000 or unit in {HOUR, CENTURY}):
                written = self._short(found[1], unit, text[end + 1 : stop], rng, after=text[stop : stop + 12])
                right = [f"{said} {word}" for said in right]
                edits.append(Edit(start, stop, written, [Place(0, len(written), (number, "", unit, ""), right)]))
            else:
                edits.append(Edit(start, end, found[1], [Place(0, len(found[1]), (number, "", "", ""), right)]))
        return edits

    def _ranges(self, text: str, taken: list[tuple[int, int]], rng: random.Random) -> list[Edit]:
        """Two numbers of the writer that share a unit share its form: "2-3 години", "між 1939 і 1945 роками"."""
        edits = []
        for found in RANGE.finditer(text):
            start, end, word = found.start(), found.end(4), found[5].lower()
            low, high, unit = int(found[1]), int(found[4]), self.unit_of.get(word)
            if not unit or (found[3] and found[3].lower() not in self.language.joins) or not 0 < low < high:
                continue
            if any(a < end and start < b for a, b in taken) or rng.random() > 0.7:
                continue
            if unit == YEAR and low > 1000 and high < 2101:
                tables = self._plural_of_years(word)
            else:
                tables = frozenset().union(*self._of_unit(high, unit, word, 0.5).values())
            rights = [[s for s, by in self.language.options(n).items() if by & tables] for n in (low, high)]
            if all(rights):
                places = [
                    Place(found.start(i) - start, found.end(i) - start, (n, "", "", ""), right)
                    for i, n, right in zip((1, 4), (low, high), rights, strict=True)
                ]
                edits.append(Edit(start, end, text[start:end], places))
        return edits

    def _plural_of_years(self, word: str) -> frozenset[str]:
        """For "1939 і 1945 роками": two years, each a singular ordinal in the case of the noun."""
        unit = self.language.units[YEAR]
        cases = {key[4:] for key, form in unit["forms"].items() if key.startswith("few|") and form == word}
        if "genitive" in cases:  # "1500 років" may be a number of years
            return frozenset()
        return frozenset(
            name
            for name, (ordinal, gender, case, living) in self.language.tables.items()
            if ordinal and gender == unit["gender"] and case in cases and not living
        )

    def _other_words(self, text: str, words: list[Word], rng: random.Random) -> list[Edit]:
        """Words that people shorten without a number: "вул." before a name, "обл." after one."""
        edits = []
        for start, end, word in words:
            if word not in self.words or rng.random() > 0.4:
                continue
            name = self.words[word]
            entry = self.language.words[name]
            if entry["where"] == "before":
                near = text[end : end + 1] == " " and text[end + 1 : end + 2].isupper()
            elif entry["where"] == "number":
                near = re.match(r" \d", text[end:]) is not None
            else:
                before = re.search(r"([^\W\d_][\w'-]+) $", text[:start])
                near = bool(before) and before[1][0].isupper()
            if near:
                short = rng.choice(entry["short"])
                edits.append(Edit(start, end, short, [Place(0, len(short), ("w", name), [word])]))
        return edits


_miner: Miner | None = None
_digits: Digits | None = None


def _start(code: str, counts: Counts | None) -> None:
    global _miner, _digits  # noqa: PLW0603
    language = Language(code)
    _miner = Miner(language, counts)
    if counts and (language.numbered or language.year_span):
        _digits = Digits(language, counts.digits)


def _count(path: Path, group: int) -> Counts:
    assert _miner
    return _miner.count(path, group)


def _pairs(path: Path, group: int, *, change: bool) -> list[str]:
    assert _miner
    rng, out = random.Random(group), []
    for text in _miner.sentences(path, group):
        # Times and pairs of days are rare in this form, so one such sentence gives several with other numbers.
        for again in range(20 if change else 1):
            pair = _miner.pair(text, rng, change=change)
            if pair and change and not _miner.choice(pair[1]):
                break
            if not pair or (again and not _miner.rare(pair[0])) or (again > 4 and not _miner.two_days(pair[0])):
                break
            if len(pair[0]) <= LONGEST:
                out.append(json.dumps([*pair, None if change else text], ensure_ascii=False))
            if _miner.rare(text) or not _miner.rare(pair[0]):
                break
    return out + _from_digits(path, group, change=change)


def _from_digits(path: Path, group: int, *, change: bool) -> list[str]:
    if not _digits:
        return []
    rng = random.Random(group)
    documents = pq.ParquetFile(path).read_row_group(group, columns=["text"])["text"].to_pylist()
    pairs = (pair for document in documents for pair in _digits.pairs(document, rng, change=change))
    return [json.dumps([*pair, None], ensure_ascii=False) for pair in pairs if len(pair[0]) <= LONGEST]


def groups(path: Path) -> list[int]:
    order = list(range(pq.ParquetFile(path).num_row_groups))
    random.Random(1).shuffle(order)
    return order


def count(code: str, path: Path, target: Path, most: int = 400, processes: int = 8) -> None:
    """Count how numbers are written, over `most` row groups of the text."""
    total, seen, genders = [Counter() for _ in range(6)], defaultdict(list), Counter()
    with Pool(processes, _start, (code, None)) as pool:
        for counts in pool.imap_unordered(partial(_count, path), groups(path)[:most]):
            for into, part in zip(total, counts[:6], strict=True):
                into.update(part)
            genders.update(counts.genders)
            for word, numbers in counts.seen.items():
                seen[word] += numbers[: max(0, 300 - len(seen[word]))]
    total = [Counter({k: n for k, n in counter.items() if n > 1}) for counter in total]
    target.parent.mkdir(parents=True, exist_ok=True)
    genders = Counter({k: n for k, n in genders.items() if n > 1})
    target.write_bytes(pickle.dumps(Counts(*total, {w: n for w, n in seen.items() if len(n) >= 5}, genders)))


def build(code: str, path: Path, counts: Path, target: Path, most: int, *, change: bool, processes: int = 8) -> int:
    """Write up to `most` pairs, one JSON per line: text with digits, places, the original when nothing was changed."""
    written, known = 0, pickle.loads(counts.read_bytes())
    with Pool(processes, _start, (code, known)) as pool, target.open("w", encoding="utf-8") as out:
        for lines in pool.imap_unordered(partial(_pairs, path, change=change), groups(path)):
            out.writelines(line + "\n" for line in lines)
            written += len(lines)
            if written >= most:
                pool.terminate()
                break
    return written
