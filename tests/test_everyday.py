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
        ("pl", "Zostało 821 zł.", "osiemset dwadzieścia jeden złotych", "ośmiuset dwudziestu jeden złotych"),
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


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("en", "What is 12 x 8? Easy.", "What is twelve times eight?"),
        ("en", "Open Mon-Fri, closed Sundays", "Open Monday to Friday,"),
        ("en", "Gate B17 is far", "Gate B seventeen is"),
        ("en", "Your code is 482 917.", "is four eight two, nine one seven."),
        ("en", "A list of 10 A4 sheets", "10 A4 sheets"),
        ("en", "See https://a.com/x?v=DB2&e=1 now", "https://a.com/x?v=DB2&e=1"),
        ("en", "Times of 34-11-35=80 here", "34-11-35 equals 80"),
        ("de", "Kaiser Wilhelm II. dankte ab.", "Kaiser Wilhelm der Zweite dankte"),
        ("de", "Königin Elisabeth II. kam an.", "Elisabeth die Zweite kam"),
        ("de", "Ich bin 1,82 m groß", "1 Meter 82 groß"),
        ("de", "Offen Mo-Fr 9 Uhr", "Offen Montag bis Freitag 9"),
        ("de", "Das kostet Fr. 50 heute", "Fr. 50"),
        ("fr", "Elle a eu 15,5/20 en maths", "15,5 sur 20"),
        ("es", "Corrí en 52'30\" hoy", "52 minutos 30 segundos"),
        ("it", "In via Roma 27/B, Milano", "27 barra B,"),
        ("pt", "Aberto seg. a sex. das 9h", "Aberto segunda a sexta das"),
        ("tr", "Öğrencilerin 1/3'ü geldi", "üçte biri geldi"),
        ("id", "Rp800.000/bulan saja", "per bulan"),
        ("hi", "12 × 8 = 96 है", "बारह गुणा आठ बराबर"),
        ("hi", "₹12,340.75 बाकी", "रुपये 75 पैसे"),
        ("uk", "Працюємо пн-пт з 9:00", "Працюємо понеділок — п'ятниця з"),
        ("uk", "Додай ½ ч. л. солі", "Додай пів чайної ложки солі"),
        ("uk", "Зустріч о пів на 9", "пів на дев'яту"),
        ("ru", "В чай 1 ч. л. мёда", "одна чайная ложка мёда"),
        ("ru", "Шли более 1,5 часа", "более полутора часов"),
        ("pl", "Spotkanie o godz. 10 w sali", "o godzinie dziesiątej w"),
        ("pl", "Zapisy do 15.09, potem koniec", "do 15 września, potem"),
        ("cs", "Přijď v půl 9 ráno", "v půl deváté ráno"),
        ("cs", "Pobyt od 2. do 9. srpna", "od druhého do"),
    ],
)
def test_what_people_type_every_day(code, text, part):
    assert part in Finder(Language(code)).prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("zh", "25×4+36÷6=106", "二十五乘四加三十六除以六等于一百零六"),
        ("zh", "【验证码】629481，请勿泄露", "【验证码】六二九四八一，请勿泄露"),
        ("zh", "CA1831航班和G4高速", "CA幺八三幺航班和G四高速"),
        ("zh", "局分为25-21、23-25", "局分为二十五比二十一、二十三比二十五"),
        ("zh", "买2送1，9.5折", "买二送一，九五折"),
        ("ja", "36÷4+7=16", "三十六わる四たす七は十六"),
        ("ja", "24%→21%に減った", "二十四パーセントから二十一パーセントに減った"),
        ("ja", "ANA061便", "ANA六十一便"),
        ("ko", "24 + 38 = 62, 7×8=56", "이십사 더하기 삼십팔은 육십이, 칠 곱하기 팔은 오십육"),
        ("ko", "인증번호 [482017]", "인증번호 [사팔이공일칠]"),
        ("ko", "1번부터 10번까지", "일 번부터 십 번까지"),
    ],
)
def test_everyday_asian_text(code, text, said):
    assert Reader(Language(code)).read(text) == said
