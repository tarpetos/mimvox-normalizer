"""Russian: "Battlefront II" may be "два" as well as "второй", and "10W-40" is the grade of an oil.

Words that a number grows into ("280-мм" is "двухсотвосьмидесятимиллиметровых"), fractions ("1/300" is "одной
трёхсотой") and kopecks have their forms offered to the model the way the forms of a word such as "ул." are.
"""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found, ahead
from mimvox_normalizer.written import from_roman, roman

if TYPE_CHECKING:
    from mimvox_normalizer.language import Key

LATIN_WORD = re.compile(r"(?<![^\W\d_])[A-Za-z]{2,} $")
VISCOSITY = re.compile(r"(?<![\w.,/-])(\d{1,2})[Ww]-?(\d{2})(?!\w|[.,]\d|-\d)")
# The unit a number grows together with, and the stem of the adjective: "3-нм чипы" are "трёхнанометровые".
UNIT_STEMS = {
    "мм": "миллиметров",
    "см": "сантиметров",
    "нм": "нанометров",
    "мкм": "микрометров",
    "км": "километров",
    "кг": "килограммов",
    "%": "процентн",
}
ADJECTIVE = ("ый", "ого", "ому", "ым", "ом", "ая", "ой", "ую", "ое", "ые", "ых", "ыми")
# "280-мм стволов" before a word, and "100%-й" or "100%-ная" with the ending written.
UNIT_ADJECTIVE = re.compile(
    r"(?<![\w.,/-])(?P<number>\d{1,4})(?:-(?P<unit>мм|см|нм|мкм|км|кг)(?= [а-яё])"
    r"| ?%-(?P<ending>[а-яё]{1,3}))(?![\w-])"
)
# "00:01" is "ноль ноль ноль один": the hour "00" is said with both of its zeros.
MIDNIGHT = re.compile(r"(?<![\w.,:])00:(?P<minute>[0-5]\d)(?![\d:])")
# "3D-модели", "1С-Битрикс": the letter before a hyphen is said by its name. "1C" is mostly the Cyrillic "1С".
LETTER_HYPHEN = re.compile(r"(?<![\w.,-])(?P<number>\d{1,3})(?P<letter>[A-Za-zА-ЯЁ])(?=-[^\W\d_])")
LATIN_C = {"C": "эс"}
# "Covid-19", "Ту-154", "МС-21": the number of a name says the name and bends with nothing; "ГФ-021" keeps its zero.
NAME_NUMBER = re.compile(r"(?<![\w-])[A-ZА-ЯЁ][^\W\d_]*-(?P<number>[1-9]\d{0,3})(?![\w-]|[.,]\d)")
# "1/300 ставки" is "одной трёхсотой"; dates ("13/12"), years and numbers of laws ("№ 1/300") are not fractions.
FRACTION = re.compile(r"(?<![\w./,:-])(?P<top>[1-9])/(?P<bottom>[1-9]\d{1,3})(?![\w/]|[.,]\d)")
FRACTION_BEFORE = re.compile(r"(?:№|[Нн]омер|[Nn][º°o]\.?|[Дд]ом|д\.|кв\.|[Кк]орп\.|ст\.|п\.|ч\.) ?$")
# The endings of a noun in the plural, and the ending of an adjective before it.
PLURAL_NOUN = re.compile(
    r" [а-яё]{2,}(?:(?P<instrumental>[ая]ми)|(?P<prepositional>[ая]х)|(?P<dative>[ая]м)|(?P<genitive>[оеё]в))(?!\w)"
)
PLURAL_ENDINGS = {"instrumental": "ыми", "prepositional": "ых", "dative": "ым", "genitive": "ых"}
CASES = ("", "genitive", "dative", "accusative", "instrumental", "prepositional")
# "66,24 грн" is "шестьдесят шесть гривен двадцать четыре копейки".
MONEY = re.compile(
    r"(?<![\w.,])(?P<whole>\d{1,3}(?:[ \u00a0]\d{3})+|\d+)[,.](?P<cents>\d\d)(?![\d.,])"
    r"(?P<unit> ?(?:руб(?P<rub>\.)?|р(?P<r>\.)|₽|грн(?P<grn>\.)?))(?!\w)"
)
MONEY_UNITS = {"р": "x-ruble", "₽": "x-ruble", "г": "x-hryvnia"}
# Web pages write a date as "02 Сентябрь 2020": the month after a day is a genitive.
MONTHS = {
    "январь": "января",
    "февраль": "февраля",
    "март": "марта",
    "апрель": "апреля",
    "май": "мая",
    "июнь": "июня",
    "июль": "июля",
    "август": "августа",
    "сентябрь": "сентября",
    "октябрь": "октября",
    "ноябрь": "ноября",
    "декабрь": "декабря",
}
DAY_MONTH = re.compile(
    rf"(?<![\w.,:/-])(?P<day>0?[1-9]|[12]\d|3[01]) (?P<month>(?i:{'|'.join(MONTHS)}))(?![\w-])"
    r"(?= ?(?:[12]\d{3}|$|[,.;)]))"
)
# Carbon 14 is no temperature: "14С дат", "14C-анализ".
ISOTOPE = re.compile(r"(?<![\w.,])(?P<number>1[234])[СC](?= ?-?(?:дат|датир|анализ|метод|возраст|изотоп|радиоуглерод))")
# "(+ 1867)" and "(† 1867)" after a name: the year of the death.
DIED = re.compile(r"\((?:\+|†) ?(?P<year>1[0-9]\d\d|20\d\d)\)")
WOMAN = re.compile(r"(?:[А-ЯЁ][а-яё]+(?:ов|ев|ёв|ин|ын)а|[А-ЯЁ][а-яё]+(?:ск|цк|н)ая)\)?[ ,]*(?:\([^()]*\)[ ,]*)?$")


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        text = VISCOSITY.sub(self._viscosity, text)
        text = DAY_MONTH.sub(self._month, text)
        text = ISOTOPE.sub(lambda m: f"{self.language.unbent(int(m['number']))} це", text)
        return DIED.sub(self._died, text)

    def _viscosity(self, found: re.Match[str]) -> str:
        cold, hot = (self.language.unbent(int(grade)) for grade in found.groups())
        return f"{cold} {self.language.letter_names['W']} {hot}"

    @staticmethod
    def _month(found: re.Match[str]) -> str:
        month = found["month"]
        said = MONTHS[month.lower()]
        return f"{found['day']} {said.capitalize() if month[0].isupper() else said}"

    @staticmethod
    def _died(found: re.Match[str]) -> str:
        verb = "умерла" if WOMAN.search(ahead(found.string, found.start())) else "умер"
        return f"({verb} в {found['year']} году)"

    def roman(self, found: re.Match[str], noun: str, _dot: int) -> list[Found] | None:
        digits = found["digits"]
        if len(digits) < 2 or roman(from_roman(digits)) != digits or noun.lower() in self.language.roman_before:
            return None
        if not LATIN_WORD.search(ahead(found.string, found.start())):
            return None
        return [Found(found.start(), found.end(), (from_roman(digits), "", "", ""))]

    def fixed(self, text: str) -> list[Found]:
        out = [*self._unit_adjectives(text), *self._midnight(text), *self._letters(text)]
        out += [*self._names(text), *self._fractions(text), *self._money(text)]
        return out

    def finish(self, text: str, place: Found) -> Found:
        # "20:00Блокировать": the words of a number stand apart from a word glued to its digits.
        said, glued = place.said, text[place.end - 1 : place.end + 1]
        if place.key is None and said[-1:].isalpha() and glued[:1].isdigit() and glued[1:].isalpha():
            return place._replace(said=said + " ")
        return place

    def _offer(self, forms: list[str]) -> Key:
        """A place whose forms the model chooses from, as it chooses the case of "ул."."""
        name = "#" + "|".join(forms)
        self.language.words.setdefault(name, {"short": [], "where": "said", "forms": forms})
        return ("w", name)

    def _joined(self, number: int) -> str:
        """The first part of a word such as "280-мм": "двухсотвосьмидесяти"."""
        joined, said = self.language.joined, ""
        if number in joined or number > max(joined):
            return joined.get(number, "")
        for part, word in sorted(joined.items(), reverse=True):
            if part <= number:
                said, number = said + word, number - part
        return said if not number else ""

    def _unit_adjectives(self, text: str) -> list[Found]:
        out = []
        for m in UNIT_ADJECTIVE.finditer(text):
            first = self._joined(int(m["number"]))
            forms = [f"{first}{UNIT_STEMS[m['unit'] or '%']}{ending}" for ending in ADJECTIVE]
            # "100%-й" is "стопроцентный" or "стопроцентной", and "100%-ов" no adjective at all.
            forms = [form for form in forms if form.endswith(m["ending"] or "")]
            # A plural noun after it tells the case: "280-мм стволов" is "двухсотвосьмидесятимиллиметровых".
            noun = PLURAL_NOUN.match(text, m.end())
            if noun:
                forms = [form for form in forms if form.endswith(PLURAL_ENDINGS[noun.lastgroup])]
            if first and forms:
                out.append(Found(m.start(), m.end(), self._offer(forms)))
        return out

    def _midnight(self, text: str) -> list[Found]:
        language, out = self.language, []
        zero = language.say(language.first, 0) or ""
        for m in MIDNIGHT.finditer(text):
            minute = int(m["minute"])
            if minute:
                said = f" {zero} {language.unbent(minute)}" if minute < 10 else f" {language.unbent(minute)}"
            else:
                full = language.full_hour
                said = "" if re.compile(full["not_before"]).match(text, m.end()) else full["said"]
            out.append(Found(m.start(), m.end(), None, f"{zero} {zero}{said}"))
        return out

    def _letters(self, text: str) -> list[Found]:
        names = self.language.letter_names | LATIN_C
        return [
            Found(m.start(), m.end(), None, f"{self.language.unbent(int(m['number']))} {names[m['letter']]}")
            for m in LETTER_HYPHEN.finditer(text)
            if m["letter"] in names
        ]

    def _names(self, text: str) -> list[Found]:
        return [
            Found(*m.span("number"), None, self.language.unbent(int(m["number"])))
            for m in NAME_NUMBER.finditer(text)
            if not 1800 <= int(m["number"]) <= 2100
        ]

    def _fractions(self, text: str) -> list[Found]:
        language, out = self.language, []
        for m in FRACTION.finditer(text):
            top, bottom = int(m["top"]), int(m["bottom"])
            if bottom <= 31 or 1800 <= bottom <= 2100 or FRACTION_BEFORE.search(ahead(text, m.start())):
                continue
            forms = []
            for case in CASES:
                tail = f"-{case}" if case else ""
                # "одна трёхсотая", "две трёхсотых", "двум трёхсотым".
                if top == 1:
                    part = f"-feminine{tail}"
                else:
                    part = "-plural-genitive" if case in {"", "accusative"} else f"-plural{tail}"
                count = language.say(f"%spellout-cardinal-feminine{tail}", top)
                if count and (ordinal := language.say(f"%spellout-ordinal{part}", bottom)):
                    forms.append(f"{count} {ordinal}")
            if forms:
                out.append(Found(m.start(), m.end(), self._offer(sorted(set(forms)))))
        return out

    def _money(self, text: str) -> list[Found]:
        out = []
        for m in MONEY.finditer(text):
            whole, cents = int(re.sub(r"\D", "", m["whole"])), int(m["cents"])
            if not cents:
                continue
            unit = MONEY_UNITS[m["unit"].strip()[0]]
            forms = []
            for case in CASES:
                kopecks = self._in_case(cents, "x-kopeck", case)
                money = self._in_case(whole, unit, case) if whole else ""
                if kopecks and (money or not whole):
                    forms.append(f"{money} {kopecks}".strip())
            if forms:
                stop = bool(m["rub"] or m["r"] or m["grn"])
                out.append(Found(m.start(), m.end(), self._offer(sorted(set(forms))), stop=stop))
        return out

    def _in_case(self, number: int, unit: str, case: str) -> str:
        """A count of money in one case: "шестидесяти шести гривен"."""
        tables = self.language.tables
        options = self.language.options(number, "", unit, "")
        return next(
            (said for said, names in options.items() if any(tables[n][2] == case and not tables[n][0] for n in names)),
            "",
        )
