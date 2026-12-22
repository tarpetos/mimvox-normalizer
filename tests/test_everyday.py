"""What people type first into a speech program: prices, telephones, codes, versions, addresses."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("en", "2+2=4", "Two plus two equals four"),
        ("en", "10-3=7", "Ten minus three equals seven"),
        ("en", "1 km = 1000 m", "One kilometer equals one thousand meters"),
        ("ru", "1 кг = 1000 г", "Один килограмм равно одна тысяча грамм"),
        ("de", "2+2=4", "Zwei plus zwei gleich vier"),
        ("fr", "6+1 = 7", "Six plus un égale sept"),
        ("uk", "2+2=4", "Два плюс два дорівнює чотири"),
        ("en", "Call +1 (555) 123-4567 now.", "Call plus one, five five five, one two three, four five six seven now."),
        (
            "de",
            "Ruf +49 176 1234567 an.",
            "Ruf plus neunundvierzig, einhundertsechsundsiebzig, eins zwei drei vier fünf sechs sieben an.",
        ),
        ("pl", "Mój numer 601234567.", "Mój numer sześć zero jeden dwa trzy cztery pięć sześć siedem."),
        ("ru", "Мой номер 89123456789.", "Мой номер восемь девять один два три четыре пять шесть семь восемь девять."),
        # A round number, an amount and a number written in groups are counts.
        ("en", "They paid 250000000 for it.", "They paid two hundred fifty million for it."),
        (
            "en",
            "They paid $123456789.",
            "They paid one hundred twenty-three million four hundred fifty-six thousand seven hundred eighty-nine dollars.",  # noqa: E501
        ),
        (
            "en",
            "We have 123,456,789 users.",
            "We have one hundred twenty-three million four hundred fifty-six thousand seven hundred eighty-nine users.",
        ),
        ("uk", "Версія 2.0.1 вийшла", "Версія два нуль один вийшла"),
        ("ru", "Версия 2.0.1 вышла", "Версия два ноль один вышла"),
        ("en", "Population: 2.9M.", "Population: two point nine million."),
        ("en", "20% off until 12/31.", "Twenty percent off until December thirty-first."),
        ("ru", "Цена 230 руб.", "Цена двести тридцать рублей."),
    ],
)
def test_everyday_places_with_one_reading(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "written"),
    [
        ("uk", "Знижка до 31.12.", "Знижка до 31 грудня."),
        ("uk", "Висота до 31.12 м", "Висота до 31.12 м"),
        ("uk", "Працюємо до 18.00", "Працюємо до 18:00"),
        ("ru", "Скидка до 31.12.", "Скидка до 31 декабря."),
        ("uk", "вул. Садова, буд. 15, кв. 7", "вул. Садова, будинок 15, квартира 7"),
        ("uk", "Живе в кв. 7", "Живе в квартирі 7"),
        ("uk", "За 3 кв. 2020 року", "За 3 кв. 2020 року"),
        ("ru", "Живёт в кв. 7", "Живёт в квартире 7"),
        ("ru", "Он 1985 г.р. и живёт тут", "Он 1985 года рождения и живёт тут"),
        ("pl", "ul. Długa 15 m. 7", "ul. Długa 15 mieszkanie 7"),
        ("pl", "Skok na 15 m. 7 osób", "Skok na 15 m. 7 osób"),
        ("cs", "Projekt CZ.1.07/1.5.00", "Projekt CZ.1.07/1 5 00"),
    ],
)
def test_everyday_places_brought_to_one_form(code, text, written):
    assert Finder(Language(code)).prepare(text) == written


@pytest.mark.parametrize(
    ("code", "text", "fits", "not_offered"),
    [
        ("uk", "Купи 2 кг картоплі.", "два кілограми", "двох кілограмів"),
        ("uk", "Візьми 5 л води.", "п'ять літрів", "п'ятьма літрами"),
        ("uk", "Залишилось 1 год.", "одна година", "одну годину"),
        ("ru", "Возьми 5 л воды.", "пять литров", "пятью литрами"),
        ("pl", "Kod 4821.", "cztery tysiące osiemset dwadzieścia jeden", "czterech tysięcy ośmiuset dwudziestu jeden"),
        ("cs", "Kup 5 kg brambor.", "pět kilogramů", "pěti kilogramů"),
    ],
)
def test_the_word_before_gives_the_case(code, text, fits, not_offered):
    class AllOptions(Reader):
        def _pick(self, _, places):
            return [[(said, 1.0) for said in self.language.choices(key)] for _, _, key in places]

    options = [said for piece in AllOptions(Language(code)).pieces(text) for said, _ in piece.options]
    assert fits in options
    assert not_offered not in options
