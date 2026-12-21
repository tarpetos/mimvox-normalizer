"""Turkish writes the ending of a number after an apostrophe: "2014'te" is "iki bin on dörtte"."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, Found, ahead
from mimvox_normalizer.written import from_roman, roman

BACK, FRONT = "aıou", "eiöü"
HARD = "çfhkpsşt"
HIGH = {**dict.fromkeys("aı", "ı"), **dict.fromkeys("ei", "i"), **dict.fromkeys("ou", "u"), **dict.fromkeys("öü", "ü")}
ORDINAL = re.compile(r"[ıiuü]?nc[ıiuü](.*)")
# Borrowed words that take front vowels after a back one.
SOFT = ("saat", "gol")
DATE_RANGE = re.compile(r"(?<![\d.])(\d{1,2}\.\d{1,2}\.\d{4})[-–](?=\d{1,2}\.\d{1,2}\.\d{4}(?!\d))")


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        """Two dates with a dash between them, "01.01.2012-30.09.2012", are read as when the dash has spaces."""
        return DATE_RANGE.sub(r"\1 - ", text)

    def finish(self, text: str, place: Found) -> Found:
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
        if re.search(rf"{LETTER} \d+\.\d$", ahead(text, place.end)) and not (place.key and place.key[2]):
            # "Endüstri 4.0'a": a version, not the number 4,0.
            said = said.replace(" virgül ", f" {self.language.point} ")
        return Found(place.start, suffix.end(), None, self.attach(said, letters) if letters else said)

    def roman(self, found: re.Match[str], noun: str, dot: int) -> list[Found]:
        text, (start, end), digits = found.string, found.span(), found["digits"]
        number = from_roman(digits)
        if roman(number) != digits:
            return []
        if dot and noun and (len(digits) > 1 or noun.lower() in self.language.roman_before):
            return [Found(start, end + 1, None, self.language.ordinal(number, "", ""))]
        word = re.search(rf"({LETTER}{{3,}}) $", ahead(text, start))
        suffix = re.compile(rf"'{LETTER}").match(text, end)
        if (suffix and digits != "I") or (len(digits) > 1 and word and not word[1].isupper()):
            return [Found(start, end, None, self.language.say(self.language.first, number) or "")]
        return []

    @staticmethod
    def attach(word: str, suffix: str) -> str:
        """The word with a suffix that people wrote after digits or a short form, in the sounds that fit this word."""
        suffix = suffix.replace("İ", "i").replace("I", "ı").lower()
        last = "e" if word.endswith(SOFT) else next((c for c in reversed(word.lower()) if c in BACK + FRONT), "e")
        if word[-1] in BACK + FRONT:
            if suffix[0] in "ae":
                suffix = "y" + suffix
            elif suffix[0] in "ıiuü":
                suffix = ("n" if suffix[1:2] == "n" else "y") + suffix
        elif re.match(r"[yn][aeıiuü]|s[ıiuü](?!z)|ş[ae]|y[dlmsk]", suffix):
            suffix = suffix[1:]
        if suffix[0] in "dt" and suffix[1:2]:
            suffix = ("t" if word[-1] in HARD else "d") + suffix[1:]
        out = ""
        for i, written in enumerate(suffix):
            # "-ki" and "-ken" keep their vowel: "1990'daki", "5'ken".
            fixed = suffix[i - 1 : i + 2] == "ken" or (suffix[max(0, i - 1) : i + 1] == "ki" and i > 2)
            letter = written
            if written in "ae" and not fixed:
                letter = "a" if last in BACK else "e"
            elif written in "ıiuü" and not fixed:
                letter = HIGH[last]
            last = letter if letter in BACK + FRONT else last
            out += letter
        if word.endswith("dört") and out[0] in BACK + FRONT:
            word = word[:-1] + "d"
        return word + out
