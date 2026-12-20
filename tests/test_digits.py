import random
from collections import Counter

import pytest

from mimvox_normalizer.digits import Digits
from mimvox_normalizer.language import Language


def made(digits, text, *, change=False, times=40):
    """Every (text, number -> right words) that comes out of a text."""
    out = set()
    for seed in range(times):
        for pair, places in digits.pairs(text, random.Random(seed), change=change):
            out |= {(pair[a:b], *right) for a, b, _, right in places}
    return out


@pytest.fixture(scope="module")
def ukrainian(uk):
    return Digits(uk, Counter())


@pytest.mark.parametrize(
    ("text", "right"),
    [
        ("3. Контроль за виконанням", ("3", "три")),
        ("2.1. Сутність і особливості", ("2.1", "два один")),
        ("|Тираж||1150|", ("1150", "одна тисяча сто п'ятдесят")),
        ("Кількість сторінок: 552", ("552", "п'ятсот п'ятдесят два")),
        ("Ціна: 500 грн", ("500 грн", "п'ятсот гривень")),
        ("за статтею 97 Кодексу", ("97", "дев'яносто сім")),
        ("вул. Тургенівська, 28", ("28", "двадцять вісім")),
        ("літак Су-34 збили", ("34", "тридцять чотири")),
        ("Працює на Windows 10.", ("10", "десять")),
        ("Команда виграла 3-1.", ("3", "три")),
    ],
)
def test_places_that_tell_the_reading(ukrainian, text, right):
    assert right in made(ukrainian, text)


@pytest.mark.parametrize(
    ("text", "right"),
    [
        ("Він приїхав 5 травня.", ("5", "п'ятого")),
        ("Ярмарок триватиме по 28 вересня", ("28", "двадцять восьме")),
        ("Це сталося у 1981 році", ("1981", "тисяча дев'ятсот вісімдесят першому")),
        ("Видано: 2008", ("2008", "дві тисячі восьмий", "дві тисячі восьмого")),
        ("Депозит від 1200 до 5000 доларів", ("1200", "однієї тисячі двохсот")),
        ("Це не менше 90 см", ("90 см", "дев'яноста сантиметрів")),
    ],
)
def test_dates_years_and_cases(ukrainian, text, right):
    said = {written: {ukrainian.language.plain(one) for one in ones} for written, *ones in made(ukrainian, text)}
    assert {ukrainian.language.plain(one) for one in right[1:]} <= said[right[0]]


@pytest.mark.parametrize(
    "text",
    [
        "Сьогодні 5 травня",
        "У 2015 гривень немає",
        "Windows 10 травня оновили",
        "Зустріч о 18:30.",
        "Від 1 до 3 років",
        "Це було 2-3 рази",
        "Минуло 5 років.",
        "10.00 Екскурсія",
        "400 000 000 разів",
    ],
)
def test_places_that_do_not(ukrainian, text):
    assert not made(ukrainian, text)


def test_a_decimal_with_a_full_stop_is_no_section(ukrainian):
    ((written, *right),) = made(ukrainian, "Це у 2,5 рази більше.", change=True)
    assert written == "2.5"
    assert "двох цілих п'яти десятих" in right
    assert "два п'ять" not in right


def test_new_numbers_keep_their_places(ukrainian):
    for seed in range(50):
        for text, places in ukrainian.pairs("згідно зі ст. 332 і п. 4 Кодексу", random.Random(seed), change=True):
            for start, end, key, right in places:
                assert text[start:end] == str(key[0])
                assert right == [ukrainian.language.say(ukrainian.language.counting, key[0])]


@pytest.mark.parametrize(
    ("code", "text", "right"),
    [
        ("pl", "Wtorek, 30 września 2014", ("2014", "dwa tysiące czternastego")),
        ("pl", "Wraca na 5 maja do domu", ("5", "piąty")),
        ("pl", "Rihanna i jej Loud Tour 2011", ("2011", "dwa tysiące jedenaście")),
        ("pl", "Warszawa, ul. Ogrodowa 51", ("51", "pięćdziesiąt jeden")),
        ("pl", "Czarcie żebro 100 g", ("100 g", "sto gramów")),
        ("cs", "Praha 14, Kyje", ("14", "čtrnáct")),
        ("cs", "Sleva platí do 80 %", ("80 %", "osmdesáti procent")),
        ("ru", "Это было в 2011 году", ("2011", "две тысячи одиннадцатом")),
        ("ru", "Посмотрите на таблицу 3.", ("3", "три")),
    ],
)
def test_digits_of_other_languages(code, text, right):
    assert right in made(Digits(Language(code), Counter()), text)


@pytest.mark.parametrize(
    ("code", "text", "wrong"),
    [
        ("pl", "Wydanie: 2016 roku.", "dwa tysiące szesnaście lat"),
        ("pl", "|Data|2016 r.|", "dwa tysiące szesnaście lat"),
        ("ru", "Год выпуска: 2016 г.", "две тысячи шестнадцать лет"),
        ("uk", "Видано: 2016 р.", "дві тисячі шістнадцять років"),
        ("ru", "Это век около 2300 г. до нашей эры", "двух тысяч трёхсот грамм"),
        ("pl", "Zasiłek przysługuje od 34 dnia", "trzydziestu czterech dni"),
        ("pl", "Jechał z prędkością 90 km/h", "dziewięćdziesiąt kilometrów na godzinę"),
        ("pl", "Samochód miał prędkość 90 km/h.", "dziewięćdziesiąt kilometrów na godzinę"),
    ],
)
def test_digits_teach_no_wrong_form(code, text, wrong):
    assert not any(wrong in right for _, *right in made(Digits(Language(code), Counter()), text))
