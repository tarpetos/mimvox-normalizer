"""German: a Roman number after a name is a count ("Kapitel III"), a letter after the number of a law a letter."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, SPACE, Found, ahead
from mimvox_normalizer.written import from_roman, roman

RULERS = (
    r"Friedrich|Wilhelm|Karl|Ludwig|Heinrich|Otto|Konrad|Lothar|Rudolf|Albrecht|Maximilian|Ferdinand|Leopold|Joseph"
    r"|Josef|Franz|Philipp|Georg|Johann|Johannes|Paul|Pius|Benedikt|Leo|Gregor|Innozenz|Clemens|Urban|Bonifatius"
    r"|Sixtus|Julius|Alexander|Nikolaus|Peter|Iwan|Katharina|Elisabeth|Elizabeth|Maria|Viktoria|Victoria|Christian"
    r"|Gustav|Eduard|Edward|Richard|Jakob|James|Charles|Henry|George|William|Louis|Napoleon|Ramses|Amenophis"
    r"|Thutmosis|Kleopatra|Ptolemaios|Sigismund|Wenzel|Ottokar|August|Kasimir|Stanislaus|Harald|Olav|Haakon|Carl"
    r"|Felipe|Carlos|Mehmed|Selim|Süleyman|Adolf|Ernst|Ulrich|Eberhard|Berthold|Hermann|Bernhard|Johanna|Anna"
    r"|Antiochos|Seleukos|Ptolemäus|Darius|Xerxes|Artaxerxes|Ramses|Sethos|Tutanchamun|Mithridates|Tigranes"
)
NUMBERED = (
    r"kapitel|teil|band|buch|artikel|absatz|abschnitt|akt|szene|typ|stufe|klasse|kategorie|phase|folge|staffel"
    r"|anhang|anlage|titel|liga|gruppe|welle|serie|serien|version|episode|stadium|abteilung|division|level"
)
NOT_NAMES = (
    r"der|die|das|dem|den|des|ein|eine|einer|einem|einen|eines|im|am|zum|zur|beim|vom|ins|in|an|auf|bis|seit|nach"
    r"|vor|von|mit|für|um|ab|ca|und|oder|sowie|bzw|als|wie"
)


class Rules(rules.Rules):
    def __init__(self, language: rules.Language) -> None:
        super().__init__(language)
        self.name = re.compile(rf"(?:^|[^\w-])(?P<word>{LETTER}[\w-]*){SPACE}$")
        self.ruler = re.compile(rf"(?:{RULERS})s?")
        self.numbered = re.compile(rf"(?i:[\w-]*(?:{NUMBERED}))")
        self.not_name = re.compile(rf"(?i:{NOT_NAMES})")
        self.linked = re.compile(rf"(?<![\w-])(?P<digits>[XVI]+)(?:,|{SPACE}(?:und|oder|bis|sowie|[-–]))?{SPACE}$")
        self.law = re.compile(rf"(?<!\w)(?:Paragraf|Paragrafen|Artikel|Absatz|Nummer|Ziffer|Satz){SPACE}$")
        self.letter = re.compile(rf"{SPACE}?[a-z]")

    def roman(self, found: re.Match[str], noun: str, dot: int) -> list[Found] | None:
        """A count after a name or what is numbered. Rulers and an ordinal before its noun go the way of the others."""
        text, (start, end), digits = found.string, found.span(), found["digits"]
        if noun.lower() in self.language.roman_before or not self.counted(ahead(text, start), digits):
            return None
        if dot and text[end + 2 : end + 3].islower():
            return None
        return [Found(start, end, None, self.language.say(self.language.first, from_roman(digits)) or digits)]

    def counted(self, before: str, digits: str) -> bool:
        if roman(from_roman(digits)) != digits:
            return False
        if (linked := self.linked.search(before)) and linked.group(0).strip() != linked["digits"]:
            return self.counted(before[: linked.start()], linked["digits"])
        name = self.name.search(before)
        if not name or not name["word"][0].isupper() or self.not_name.fullmatch(name["word"]):
            return False
        word = name["word"]
        if self.ruler.fullmatch(word):
            return False
        return len(digits) > 1 or (not word.isupper() and self.numbered.fullmatch(word) is not None)

    def said(self, found: re.Match[str], number: int, decimals: str, unit: str, ending: str, end: int) -> str:
        """The letter of "§ 42 d" and "Absatz 1d" is no unit."""
        text = found.string
        letter = text[found.end() : end]
        if not unit or decimals or ending or not self.letter.fullmatch(letter):
            return ""
        if not self.law.search(ahead(text, found.start())):
            return ""
        return f"{self.language.say(self.language.first, number)} {letter.strip()}"
