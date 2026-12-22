"""Units that CLDR has no words for, signs beside units, and adjectives that begin with a number."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader

READERS: dict[str, Reader] = {}


def read(code: str, text: str) -> str:
    if code not in READERS:
        READERS[code] = Reader(Language(code))
    return READERS[code].read(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "5 kV", "kilowolt"),
        ("pl", "3 TWh", "terawatogodzin"),
        ("pl", "47µF", "mikrofarad"),
        ("pl", "20 ng/ml", "nanogramów na mililitr"),
        ("pl", "180oC", "stopni Celsjusza"),
        ("uk", "5 кВ", "кіловольт"),
        ("uk", "250 л/с", "на секунду"),
        ("uk", "5 kg", "кілограм"),
        ("ru", "10 ммоль/ч", "миллимолей в час"),
        ("cs", "2 MWh", "megawatthodin"),
        ("de", "3 TWh", "Terawattstunden"),
        ("es", "3 TWh", "teravatios hora"),
        ("pt", "5 kV", "quilovolts"),
        ("it", "5 MJ", "megajoule"),
        ("it", "5 kV", "chilovolt"),
        ("en", "10 mg/l", "milligrams per liter"),
        ("fr", "20 ng/ml", "nanogrammes par millilitre"),
        ("tr", "5 kV", "kilovolt"),
    ],
)
def test_units_built_from_others(code: str, text: str, said: str) -> None:
    assert said in read(code, text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("en", "100±5 g", "one hundred plus or minus five grams"),
        ("pl", "+/- 2 mm", "plus minus "),
        ("uk", "± 3 %", "плюс-мінус тр"),
        ("pl", "5 kcal/100 g", "kilokalor"),
        ("de", "5 l/100 km", "Liter pro einhundert Kilometer"),
        ("de", "17 kWh/100 km", "Kilowattstunden pro hundert Kilometer"),
        ("pl", "8 kWh/100 km", "kilowatogodzin na s"),
        ("uk", "30/40 грн", "тридцять сорок гривень"),
        ("es", "75/35 cm", "setenta y cinco treinta y cinco centímetros"),
        ("de", "Euro 2.400", "zweitausendvierhundert Euro"),
        ("de", "Euro 2024", "Euro zweitausendvierundzwanzig"),
        ("pl", "Ocena okładki: 4/6", "cztery na sześć"),
        ("uk", "3 х на день", "три рази на день"),
        ("ru", "3 х в день", "три раза в день"),
        ("pl", "2x Hit", "dwa razy Hit"),
        ("uk", "10 хв", "хвилин"),
        ("pl", "30 x 40 x 2 cm", "na czterdzieści na "),
        ("cs", "22:26:39", "dvacet dva hodin dvacet šest minut"),
    ],
)
def test_signs_beside_numbers(code: str, text: str, said: str) -> None:
    assert said.lower() in read(code, text).lower()


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "dostęp 6 miesięczny", "sześciomiesięczny"),
        ("pl", "20. letnie doświadczenie", "dwudziestoletnie"),
        ("uk", "6-ти місячного сина", "шестимісячного"),
        ("uk", "5-ти поверхового будинку", "п'ятиповерхового"),
        # The eighteenth day of the moon is no day of eighteen months.
        ("uk", "18 місячний день", " місячний день"),
        ("uk", "3 місячні зарплати", " місячні зарплати"),
        ("ru", "50-ти летии", "пятидесятилетии"),
        ("ru", "2 комнатная квартира", "двухкомнатная"),
        ("ru", "в стиле 70х", "семидесятых"),
        ("cs", "70kilometrový úsek", "sedmdesátikilometrový"),
        ("de", "6 monatige Probezeit", "sechsmonatige"),
        ("de", "3 Fächer", "drei Fächer"),
    ],
)
def test_adjectives_that_begin_with_a_number(code: str, text: str, said: str) -> None:
    assert said.lower() in read(code, text).lower()
