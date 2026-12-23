"""Dates, times, big numbers and signs between numbers, as people write them in each language."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


@pytest.mark.parametrize(
    ("code", "text", "prepared"),
    [
        # Days and months.
        ("cs", "Termín je 28.2. v Praze", "Termín je 28. února v Praze"),
        ("cs", "Dne 20.6. 2013 a 14. 2. 2020", "Dne 20. června 2013 a 14. února 2020"),
        ("cs", "Od 17.listopadu", "Od 17. listopadu"),
        ("uk", "Подія 24.03.16р. у залі", "Подія 24 березня 2016 р. у залі"),
        ("uk", "Виставка 26.10-30.11.2009р.", "Виставка 26 жовтня-30 листопада 2009 р."),
        ("de", "Am 18.08.17 kam er", "Am 18. August 2017 kam er"),
        ("de", "Am Freitag, 22.3.", "Am Freitag, 22. März."),
        ("es", "Pregunta del 24/06/11", "Pregunta del 24 de junio de 2011"),
        ("pt", "No dia 22/02 e em 02-02-2022", "No dia 22 de fevereiro e em 2 de fevereiro de 2022"),
        ("pt", "Em 21 Jan 2010", "Em 21 de janeiro de 2010"),
        ("fr", "Du 12/09 au 18/10", "Du 12 septembre au 18 octobre"),
        ("fr", "Le 07 décembre", "Le 7 décembre"),
        ("it", "Il 16/12/2019da noi", "Il 16 dicembre 2019 da noi"),
        ("id", "Kamis (6/7/23)", "Kamis (6 Juli 2023)"),
        # What looks like a date and is none.
        ("uk", "за спеціальністю 08.02.03", "за спеціальністю 08 02 03"),
        ("de", "Mit LibreOffice 5.2. Das Video", "Mit LibreOffice 5.2. Das Video"),
        ("pl", "PrestaShop w wersji 1.6.x", "PrestaShop w wersji 1.6.x"),
        # Times.
        ("uk", "Початок о 08.00", "Початок о 8:00"),
        ("de", "Von 9.00 bis 18.00 Uhr", "Von 9:00 bis 18:00 Uhr"),
        ("pl", "Otwarte 8.30 - 10.30", "Otwarte 8:30 - 10:30"),
        ("cs", "Od 12.00 do 18.00", "Od 12:00 do 18:00"),
        ("cs", "Cena 12.00 Kč", "Cena 12.00 Kč"),
        # Big numbers and money.
        ("pl", "Cena 3.500,00 zł", "Cena 3500,00 zł"),
        ("de", "Preis 25,- pro Person", "Preis 25 € pro Person"),
        ("cs", "Za 6.200,-Kč", "Za 6.200 Kč"),
        ("it", "Costa EUR 15 a persona", "Costa 15 EUR a persona"),
        # A price or a speed for each of something.
        ("pl", "Przepływ 5 l/min, 300 zł/m-c", "Przepływ 5 l na minutę, 300 zł na miesiąc"),
        ("es", "Son 15€/mes", "Son 15€ al mes"),
        ("de", "Mit 90 km/h", "Mit 90 km/h"),
        ("es", "Lección #6", "Lección número 6"),
    ],
)
def test_shapes(code, text, prepared):
    said = Finder(Language(code)).prepare(text)
    assert " ".join(said.split()) == prepared


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("fr", "Il y a 100.000 habitants.", "Il y a cent mille habitants."),
        ("fr", "Il paye 17.000€.", "Il paye dix-sept mille euros."),
        ("it", "L'industria 4.0 cresce.", "L'industria quattro punto zero cresce."),
        ("it", "Creme da 0,50 €.", "Creme da cinquanta centesimi."),
        ("it", "Un 55enne e un 26enne.", "Un cinquantacinquenne e un ventiseienne."),
        ("de", "Um 15.45 Uhr.", "Um fünfzehn Uhr fünfundvierzig."),
        ("de", "Es waren 1965 in Berlin.", "Es waren eintausendneunhundertfünfundsechzig in Berlin."),
        ("de", "Es sind 16x13mm.", "Es sind sechzehn mal dreizehn Millimeter."),
        ("de", "Note 8 / 10.", "Note acht von zehn."),
        ("cs", "Cena 0 Kč.", "Cena nula korun."),
        ("cs", "V roce 1992.", "V roce tisíc devět set devadesát dva."),
        ("cs", "Ulice 294/20 a 1+1.", "Ulice dvě stě devadesát čtyři lomeno dvacet a jedna plus jedna."),
        ("cs", "Jeho 2letého syna.", "Jeho dvouletého syna."),
        ("pl", "Jego 16-letni syn i 41-latek.", "Jego szesnastoletni syn i czterdziestojednolatek."),
        ("pl", "Płyta 100x100x2.", "Płyta sto na sto na dwa."),
        ("uk", "Моя 4-річна донька.", "Моя чотирирічна донька."),
        ("uk", "Прийшло 5-ро дітей.", "Прийшло п'ятеро дітей."),
        ("tr", "Fiyat 19,88 oldu.", "Fiyat on dokuz virgül seksen sekiz oldu."),
        ("ja", "店は1Fです。", "店は一階です。"),
        ("ko", "등록일:20-05-28", "등록일:이천이십년 오월 이십팔일"),
        ("ko", "혜택 4+2개월", "혜택 사 플러스 이개월"),
        ("tr", "Endüstri 4.0'a uygun.", "Endüstri dört nokta sıfıra uygun."),
        ("de", "Für 10,- CHF.", "Für zehn Franken."),
        ("ru", "Нет 3,5-дюймового диска.", "Нет трёх с половиной дюймового диска."),
        ("de", "Ein 2,5-Liter-Motor.", "Ein zwei Komma fünf-Liter-Motor."),
        ("en", "A 0.25-inch-thick foam.", "A zero point two five-inch-thick foam."),
        (
            "tr",
            "Onun boyu 5.50 ve Android 5.0, pazar 19.00.",
            "Onun boyu beş virgül elli ve Android beş nokta sıfır, pazar on dokuz.",
        ),
        ("it", "Un 43enne.", "Un quarantatreenne."),
        ("it", "Tel. 0984.964720", "Telefono zero nove otto quattro nove sei quattro sette due zero"),
    ],
)
def test_one_reading(code, text, said):
    assert Reader(Language(code)).read(text) == said


def test_czech_decimals_go_by_the_whole_part():
    czech = Language("cs")
    said = [czech.say(czech.first, *number) for number in ((1, "8"), (3, "05"), (82, "76"), (0, "8"))]
    assert said == ["jedna celá osm", "tři celé nula pět", "osmdesát dva celých sedmdesát šest", "nula celá osm"]


def test_part_of_a_law_is_no_unit():
    found = Finder(Language("ru")).find("п. 8 ч. 4 ст. 42 Закона, 2 ч. 30 мин")
    assert [place.key[2] for place in found if place.key and place.key[0] != "w" and place.key[2]] == [
        "duration-hour",
        "duration-minute",
    ]


@pytest.mark.parametrize(
    "code", ["uk", "ru", "pl", "cs", "de", "es", "pt", "it", "fr", "en", "tr", "hi", "id", "ja", "ko", "vi", "zh"]
)
def test_hours_minutes_and_seconds_never_stop_the_reader(code):
    assert "12:30:15" not in Reader(Language(code)).read("Koniec 12:30:15 i 01:11:35.")
