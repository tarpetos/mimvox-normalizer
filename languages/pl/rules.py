"""Polish: "I" is a number in "I wojna" and "Jan Paweł I", and the word "and" in "I poszedł"."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, Found, ahead
from mimvox_normalizer.written import from_roman, roman

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

# What is numbered, by its first letters, with the number before it. A sentence may start with these words after "and"
# ("I część z nich"), so the second list is only for "I" inside a sentence.
RANKED = (
    r"(?i:wojn\w+ światow\w+|miejsc[eau](?!\w)(?! (?:na|w|do|dla|z|pod|przy|gdzie)(?!\w))|stopnia|stopień|instancj\w+"
    r"|kwarta\w+|półrocz\w+|kadencj\w+|wiek(?:u|iem)?(?!\w)|tysiącleci\w+|klas[ay]?(?!\w)|kategorii|edycj\w+|zjazd\w*"
    r"|lig[aięą](?!\w)|lidze|etap\w*|piętr\w+|komuni[aięą](?!\w)|nagrod\w+|semestr\w*|rund[ayęą](?!\w)|rundzie)"
    r"|(?:LO|RP|SA|KZ|CSK|OSK)(?!\w)|Liceum|Dam[aęąy](?!\w)|Kompani\w+|Rzeczy?pospolit\w+|Mistrzostw\w+|Ogólnopolsk\w+|Międzynarodow\w+"
)
INSIDE = (
    r"(?i:wojn\w+|miejsc\w+|lig\w*|połow\w+|część|części\w*|czes[cć]i?|akt\w*|akcie|sekretarz\w*|prezes\w*|wiceprezes\w*"
    r"|zastępc\w+|tur[aęyą]|turze|grup\w+|gatun\w+|klas\w*|rok\w*|tom\w*|oddział\w*|dywizj\w+|pułk\w*|brygad\w+|armi\w+"
    r"|front\w*|kongres\w*|turniej\w*|konkurs\w*|festiwal\w*|sesj\w+|filar\w*|kategori\w+|generacj\w+|trymestr\w*|rzęd\w+"
    r"|sete?\w{0,2}|kwart\w+|drużyn\w+|zespo\w+|stopni\w*|poziom\w*|lekcj\w+|kurs\w*|randk\w+"
    r"|na świecie|kw|gat|st|kl|w|pol|poł)(?!\w)"
)
# What is numbered, with the number after it.
BEFORE = (
    r"(?i:klas[ayęąo]?|klasie|klasach|kl|akt|aktu|akcie|tom|tomu|tomie|część|części|rozdział\w*|dział\w*|moduł\w*|typu?"
    r"|etap\w*|stopień|stopnia|księga|księgi|tabela|liga|ligi|sekcj\w+|filar\w*|grup[ayęąo]|grupie|podgrup\w+|poziom\w*"
    r"|wariant\w*|faza|fazy|fazie|szybu?|tydzień|zakład\w*|dzielnica|raz|miejsc[eu])"
)
RULERS = (
    r"(?:Paweł|Pawła|Pawłowi|Pawłem|Pawle|Mieszk[oau]|Mieszkiem|Zygmun\w+|Kazimierz\w*|Bolesław\w*|Karol\w*|Francisz\w+"
    r"|Fryderyk\w*|Napoleon\w*|Mikołaj\w*|Aleksand\w+|Piotr\w*|Elżbie\w+|Maksymilian\w*|Leopold\w*|Wilhelm\w*|Henryk\w*"
    r"|Władysław\w*|Przemysł\w*|Konrad\w*|Otton\w*|Ludwik\w*|Filip\w*|Jakub\w*|Stanisław\w*|Iwan\w*)"
)
SURNAME = r"Wielk\w+|Star\w+|Odnowiciel\w*|Chrobr\w+|Pobożn\w+|Brodat\w+|Wysoki\w*|Pierwsz\w+|Habsbur\w+|Hohenzoller\w+"
ENGLISH = re.compile(
    r"(?<!\w)(?:the|and|you|that|this|it|have|had|will|would|can|am|but|of|for|with|not|love|want|think|know|when|what|if"
    r"|is|are|your|like|don|ain)(?!\w)",
    re.IGNORECASE,
)


# "Jan Paweł I", "za Mieszka I", "o Zygmuncie I": the ending of the name is the case of its number.
CASES = (
    ("em", "instrumental"),
    ("owi", "dative"),
    ("ie", "locative"),
    ("le", "locative"),
    ("u", "locative"),
    ("a", "genitive"),
)
WOMEN = {"a": "", "y": "genitive", "ie": "dative", "ę": "accusative", "ą": "instrumental"}
AND = "(?:,| i| oraz| lub| albo| czy| a)"
MONTH_DAYS = 31
PREPOSITION = re.compile(r"(?<!\w)(?:w|we|na|z|ze|do|od|po|za|przed|podczas|dla|o|przy|między|ku|u) $")
YEAR = r"(?:1[89]|20)\d\d"
DAY_RANGE = re.compile(
    rf"(?<![\w.,/-])(\d{{1,2}})( ?[-–] ?)(\d{{1,2}})\.(\d{{1,2}})\.({YEAR})(?!\d|[.,]\d)"
    r"(?P<noun> ?r(?:\.|ok(?:u|iem)?)(?!\w))?"
)
DATE_RANGE = re.compile(rf"(?<![\w.,/-])(\d{{1,2}}\.\d{{1,2}}\.{YEAR})([-–])(?=\d{{1,2}}\.\d{{1,2}}\.{YEAR}(?!\d))")
GLUED_HOUR = re.compile(r"(?<!\w)godz\.(?=\d)")
CENTURY = re.compile(r"(?<![\w-])([XVI]+)[ -](?=wieczn)")


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.ranked, self.inside = re.compile(f" (?:{RANKED})"), re.compile(f" {INSIDE}")
        self.after = re.compile(rf"(?<!\w){BEFORE}\.? $")
        self.ruler = re.compile(rf"(?<!\w)(?P<name>{RULERS}) $")
        self.ruler_goes_on = re.compile(rf"\W*$|[^\w ]| (?:{SURNAME}|[^\W\dA-ZĄĆĘŁŃÓŚŹŻ_]|[^\w ])")
        self.next, self.last = re.compile(rf"{AND} ([XVI]+)(?![\w-])"), re.compile(rf"(?<![\w-])([XVI]+){AND} $")

    def prepare(self, text: str) -> str:
        text = DAY_RANGE.sub(self._days, text)
        text = DATE_RANGE.sub(r"\1 \2 ", text)
        text = GLUED_HOUR.sub("godz. ", text)
        return CENTURY.sub(self._century, text)

    def _days(self, found: re.Match[str]) -> str:
        first, last, month = int(found[1]), int(found[3]), int(found[4])
        if not (first < last <= MONTH_DAYS and 1 <= month <= len(self.language.months)):
            return found[0]
        noun = found["noun"] or " r."
        return f"{first}{found[2]}{last} {self.language.months[month - 1]} {found[5]}{noun}"

    def _century(self, found: re.Match[str]) -> str:
        digits = found[1]
        number = from_roman(digits)
        joined = self.language.joined.get(number)
        if digits == "I" or roman(number) != digits or not joined:
            return found[0]
        return joined

    def roman(self, found: re.Match[str], _noun: str, dot: int) -> list[Found] | None:
        """A lone "I" is a number only by the words beside it. The rest goes the way of other languages."""
        text, (start, end), digits = found.string, found.span(), found["digits"]
        before, rest = ahead(text, start), text[end : end + 40]
        place = [Found(start, end + dot, (from_roman(digits), "", "", "o"))]
        # "I, II i III etap"
        beside = [m[1] for m in (self.next.match(rest), self.last.search(before)) if m]
        if roman(from_roman(digits)) == digits and max(map(len, [digits, *beside])) > 1 and beside:
            return place
        if digits != "I":
            return None
        if ENGLISH.search(f"{before[-25:]} {rest[:25]}"):
            return []
        if (ruler := self.ruler.search(before)) and self.ruler_goes_on.match(rest):
            return [Found(start, end, None, self.of_ruler(ruler["name"]))]
        if self.after.search(before) and dot:
            # "Rozdział I. Postanowienia ogólne": the stop stays.
            return [place[0]._replace(end=end)]
        return place if rest[:1] not in {"–", "/"} and self.is_number(before, text[end + dot : end + 40]) else []

    def of_ruler(self, name: str) -> str:
        if name.startswith("Elżbie"):
            return self.language.ordinal(1, "feminine", WOMEN.get(name.removeprefix("Elżbie").lstrip("ct"), ""))
        case = next((case for ending, case in CASES if name.endswith(ending)), "")
        return self.language.ordinal(1, "masculine", case)

    def is_number(self, before: str, rest: str) -> bool:
        # In "NIEDZIELE I ŚWIĘTA" the capital letter tells nothing.
        word = re.search(rf"({LETTER}{{2,}})\W*$", before)
        if word and word[1].isupper():
            return False
        if self.ranked.match(rest):
            return True
        if self.after.search(before):
            # "Tom I Jerry" are two names.
            return not re.match(r" [A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]", rest)
        # A sentence may start with "and"; inside one only a number has a capital letter.
        if re.search(r"[\w,)] $", before) and self.inside.match(rest):
            return True
        return PREPOSITION.search(before) is not None and re.match(r" [a-ząćęłńóśźż]{3}", rest) is not None
