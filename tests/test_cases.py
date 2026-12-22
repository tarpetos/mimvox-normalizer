"""Short forms that stand for words, and the case of the word."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "Mieszka w woj. pomorskim, w pow. słupskim.", "Mieszka w województwie pomorskim, w powiecie słupskim."),
        ("pl", "komisarz ds. rolnych, protest ws. płac", "komisarz do spraw rolnych, protest w sprawie płac"),
        ("pl", "Atesty i/lub znak. W maju br. Potem nic.", "Atesty i lub znak. W maju bieżącego roku. Potem nic."),
        (
            "pl",
            "Rozmawiał z dr. Kowalskim z powodu tzw. polityki.",
            "Rozmawiał z doktorem Kowalskim z powodu tak zwanej polityki.",
        ),
        ("pl", "Zamknij drzwi, druga drużyna jest na www.", "Zamknij drzwi, druga drużyna jest na www."),
        ("uk", "податок та/або збір у соц. мережах", "податок та або збір у соціальних мережах"),
        ("uk", "Він живе у смт Буштино.", "Він живе у селищі Буштино."),
        ("uk", "храм св. Миколая на просп. Миру", "храм святого Миколая на проспекті Миру"),
        ("uk", "в.о. начальника відділу", "виконувач обов'язків начальника відділу"),
        ("ru", "Т.е. и/или так.", "То есть и или так."),
        ("ru", "для юр. лиц в соц.сетях", "для юридических лиц в социальных сетях"),
        ("ru", "и пр. Потом ушли", "и пр. Потом ушли"),
        ("ru", "см. www.example.org/и/или", "см. www.example.org/и/или"),
    ],
)
def test_short_forms(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # Roman numbers typed with Cyrillic letters. There is no model here to pick the case.
        ("uk", "вже в ХІ ст. є місто", "вже в одинадцяте століття є місто"),
        ("uk", "дипломом ІІ ступеня", "дипломом друга ступеня"),
        ("uk", "Телефон ХХ ХХ, а І група", "Телефон ХХ ХХ, а І група"),
        ("uk", "школа І-ІІІ ступенів", "школа першого–третього ступенів"),
        ("ru", "в XVIII–XIX вв. жили", "в восемнадцатом–девятнадцатом веках жили"),
        ("pl", "w XVIII–XIX w. żyli", "w osiemnastym–dziewiętnastym wieku żyli"),
    ],
)
def test_roman_centuries(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "before", "after", "name", "form"),
    [
        ("pl", "napisano na ", "7 książki", "strona", "stronie"),
        ("pl", "o ", "10 m", "wysokość", "wysokości"),
        ("ru", "в ", "3 книги", "глава", "главе"),
        ("uk", "за ч. 4 ", "209 КК", "стаття", "статті"),
    ],
)
def test_the_words_around_give_the_case(code, before, after, name, form):
    found = Language(code).cases.choose(name, before, after)
    assert found[0][0] == form
    assert sum(share for _, share in found) == pytest.approx(1)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("pl", "Początek 27.09 o godz. 18:00", "dwudziestego siódmego września"),
        ("pl", "Czynne do 17ej, 20go maja", "20-go maja"),
        ("pl", "Ciśnienie 135/85", "135 na 85"),
        ("pl", "Rano +8..10°C", "od plus ośmiu do plus"),
        ("uk", "Концерт 16.09 о 18:00", "шістнадцятого вересня"),
        ("uk", "3x + 6 = 12", "три ікс плюс 6"),
        ("uk", "Збір у 2га..", "2га"),
        ("uk", "графік роботи 5/2", "п'ять через два"),
        ("ru", "Запись на 14.03 в 9:45", "четырнадцатого марта"),
        ("ru", "мода 90е годы", "90-е"),
        ("ru", "рост на 3 п. п.", "3 процентных пункта"),
        ("ru", "Детям 3х-9 лет, микроскоп 40x-1600x", "Детям"),
    ],
)
def test_everyday_dates_and_codes(code, text, part):
    said = Finder(Language(code)).prepare(text)
    assert part.lower() in said.lower()
    assert "икс" not in said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Офис переехал на пр-т Мира, 87, стр. 2, 5-й этаж.", "строение 2"),
        ("Москва, Лялин переулок, дом 21, стр. 2", "строение 2"),
        ("Варшавское шоссе, 125 стр. 1", "строение 1"),
        ("ул. Ленина, д. 5, корп. 2, стр. 1", "строение 1"),
        ("Смотри рис. 3, стр. 12", "стр. 12"),
        ("Издательство «Проспект», 2010, стр. 45", "стр. 45"),
    ],
)
def test_russian_building_or_page(text, part):
    assert part in Finder(Language("ru")).prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("ru", "Вырастают до 1,5 метра", "до полутора метров"),
        ("ru", "Не менее 1,5 литра воды", "менее полутора литров"),
        ("ru", "Детям до 1,5 года", "до полутора лет"),
        ("ru", "В 1,5 километрах от дома", "в полутора километрах"),
        ("ru", "Залейте 1,5 литрами воды", "полутора литрами"),
        ("ru", "Купи 1,5 литра молока", "полтора литра"),
        ("ru", "Ждали 1,5 часа", "полтора часа"),
        ("pl", "- 1/2 puszki kukurydzy", "pół puszki"),
        ("pl", "Temat 1/2 omawia ułamki", "temat jeden dwa"),
        ("pl", "Patrz strona 1/2", "strona jeden dwa"),
        ("uk", "Дивись сторінка 1/2", "сторінка один два"),
        ("uk", "Частка становить 1/2.", "половину"),
        ("ru", "Смотри страница 1/2", "страница один два"),
        ("ru", "Доля составляет 1/2.", "половину"),
    ],
)
def test_one_and_a_half_and_a_half(code, text, part):
    assert part in Reader(Language(code)).read(text).lower()
