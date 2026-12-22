"""Ukrainian, Russian, Polish and Czech: places where the right reading was not offered at all."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


@pytest.mark.parametrize(
    ("code", "text", "written"),
    [
        # A date in digits has the word for the year, like a date with "r." has it.
        ("pl", "Data: 2019-04-29 oraz 28.06.2016 r.", "Data: 29 kwietnia 2019 roku oraz 28 czerwca 2016 roku."),
        ("ru", "Вчера 08 06 2015 было", "Вчера 8 июня 2015 г. было"),
        # The short name of a month after the day.
        ("ru", "МОСКВА, 3 дек — РИА", "МОСКВА, 3 декабря — РИА"),
        ("pl", "Mamy 25 lis. w kalendarzu", "Mamy 25 listopada. w kalendarzu"),
        ("pl", "Mamy 25 lis w kalendarzu", "Mamy 25 lis w kalendarzu"),
        ("uk", "посадили 5 лип", "посадили 5 лип"),
        ("uk", "посадили 5 лип 2020 року", "посадили 5 липня 2020 року"),
        ("cs", "přišel 5 led", "přišel 5 led"),
        ("ru", "5 дек - 7 дек", "5 декабря - 7 декабря"),
        ("pl", "w dniu 20.05.2017 roku jest", "w dniu 20 maja 2017 roku jest"),
        ("pl", "w dniu 20.05.2017 r. jest", "w dniu 20 maja 2017 roku jest"),
        # A short word before a number may stand without a space.
        ("pl", "Mieszka ul.3-go Maja", "Mieszka ul. 3-go Maja"),
        # Hours, minutes and seconds.
        ("ru", "Время 34:24:00", "Время тридцать четыре часа двадцать четыре минуты"),
        ("uk", "Працюємо до 14.00 год. сьогодні", "Працюємо до 14:00 години сьогодні"),
        # After "о" the hour is a locative.
        ("uk", "о 09.00 год. почнемо", "о 09:00 годині почнемо"),
        # A time of the day keeps its clock with the minutes and seconds counted; a duration is counted.
        ("uk", "Початок о 10:00:26.", "Початок о 10:00 годині нуль хвилин двадцять шість секунд."),
        (
            "pl",
            "Czas biegу 1:11:35.".replace("у", "u"),
            "Czas biegu jedna godzina jedenaście minut trzydzieści pięć sekund.",
        ),
        ("ru", "Время 1:11:35 на финише.", "Время один час одиннадцать минут тридцать пять секунд на финише."),
        (
            "pl",
            "2019-01-17T16:42:25 koniec",
            "17 stycznia 2019 roku 16:00 czterdzieści dwie minuty dwadzieścia pięć sekund koniec",
        ),
        ("cs", "Otevřeno do 17:00 hod.", "Otevřeno do 17:00 hodin"),
        # A plus before a number, but not in a phone number.
        ("cs", "Změna +557,5", "Změna plus 557,5"),
        ("ru", "Воздух +15 °C", "Воздух плюс 15°C"),
        ("ru", "звоните +7 495 123 45 67", "звоните +7, 495, 123, 45, 67"),
    ],
)
def test_written(code, text, written):
    assert Finder(Language(code)).prepare(text) == written


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # The name of the letter after a number.
        ("ru", "Кто эксперты? 3D и 3Д", "Кто эксперты? Три дэ и три дэ"),
        ("pl", "USG 3D", "USG trzy de"),
        ("cs", "je 3D", "je tři dé"),
        ("uk", "Це 3D і 3Д", "Це три ді і три де"),
        # One word with a number: "3-х литровую" is "трёхлитровую", and 3,5 is "три с половиной".
        ("ru", "в 3-х литровую банку", "в трёхлитровую банку"),
        ("ru", "диск 3,5-дюймового", "диск трёх с половиной дюймового"),
        # A decimal before "млн" is said as a decimal. "мільйона гривень" has one form;
        # the case of the number is the model's.
        ("uk", "Бюджет 2,5 млн грн", "Бюджет двом цілим п'яти десятим мільйона гривень"),
        ("uk", "сплатить 2,7 млн грн штрафу", "сплатить двом цілим семи десятим мільйона гривень штрафу"),
        # "15%" before a word stays a count.
        ("cs", "15% měsíčně", "Patnáct procent měsíčně"),
        # A sign right before the next word.
        ("uk", "7 500 ₴Немає", "Семи тисяч п'ятисот гривень Немає"),
        # Pieces.
        ("cs", "5ks", "Pět kusů"),
        ("pl", "7 szt.", "Siedem sztuk."),
    ],
)
def test_said(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "word", "form", "number", "said"),
    [
        ("uk", "стаття", "статті", 26, "двадцять шостої"),
        ("uk", "частина", "частину", 5, "п'яту"),
        ("ru", "статья", "статье", 291, "двести девяносто первой"),
        ("ru", "часть", "части", 2, "второй"),
    ],
)
def test_article_agrees(code, word, form, number, said):
    """The number after "ст." and "ч." has the case and the gender of the word before it."""
    language = Language(code)
    assert language.ordinal_of_word(word, form, number) == said
    finder = Finder(language)
    short = language.words[word]["short"][0]
    place = finder.find(finder.prepare(f"{short} {number}"))[-1]
    assert place.agrees == (word, number)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        # Pages, not seconds and no village.
        ("Київ, 2011. – 344 с.", "сторін"),
        ("Забіг тривав 44 с.", "секунд"),
        ("Дивись [3, с. 27].", "сторінка двадцять сім"),
        ("Збірник. – С. 27-31.", "сторінки двадцять сім"),
        ("Твори. Т. 3. Київ", "том"),
        ("Дзвоніть т. 067 123-45-67", "телефон нуль шість сім"),
        ("Привезли 5 т. 20 кг зерна.", "тонн"),
        # An adjective takes its ending from the noun after it.
        ("Стріляли з 105-мм гаубиць.", "стоп'ятиміліметрових гаубиць"),
        ("Стріляли зі 105 мм гаубиць.", "стоп'ятиміліметрових гаубиць"),
        ("Снаряд калібру 105 мм гаубиць.", "міліметр"),
        ("Товщина 8-мм.", " міліметр"),
        # The letter of a house and volts.
        ("Адреса: вул. Садова, 3В.", "три В"),
        ("Батарея Крона, 9В.", "вольт"),
        # Form names, and a headline in capitals.
        ("Подано форму 2-ОСББ вчора.", " ОСББ"),
        ("10-РІЧНИЙ ХЛОПЧИК", "ДесятиРІЧНИЙ"),
        ("Пляшка 1,5-літрова.", "півторалітрова"),
        ("Настав 14 місячний день.", "місячний день"),
        ("Це 6 місячна дитина.", "шестимісячна"),
        ("Рисунок 3.4 – Схема", "три чотири"),
        ("Енергія 185,5 ккал.", "кілокалорії"),
        ("Пам'ять 16 Гб.", "гігабайт"),
        ("Премія $3 тисячі", "доларів"),
        ("Ціна 35 грнЗамовити", " Замовити"),
    ],
)
def test_ukrainian_web_text(text, part):
    assert part.lower() in Reader(Language("uk")).read(text).lower()


@pytest.mark.parametrize(
    ("text", "written"),
    [
        ("від 25.06.2023 року", "від 25 червня 2023 року"),
        ("від 25.06 2023 тут", "від 25 червня 2023 р. тут"),
        ("від 23. 08. 17 р", "від 23 серпня 2017 р."),
        ("ціна $640-655/т", "ціна 640-655 $ за тонну"),
        ("рахунок $655-640", "рахунок $655-640"),
        ("11/12 травня", "11-12 травня"),
        ("11/14 травня", "11/14 травня"),
        ("протягом 12-годин", "протягом 12 годин"),
        ("(див. рис. 5)", "(дивись рис. 5)"),
    ],
)
def test_ukrainian_written(text, written):
    assert Finder(Language("uk")).prepare(text) == written


def test_ukrainian_kinds():
    """The noun after the number leaves only ordinals, only counts, or both to the model."""
    finder = Finder(Language("uk"))
    kinds = {
        "На 7 поверх": "o",
        "Тут 7 поверхів": "",
        "За 2 дні": "",
        "Галерея (24 фото)": "#",
        "Прибула 63 окрема механізована бригада": "o",
        "Зробив 24 фото": "",
    }
    assert {text: finder.find(finder.prepare(text))[0].key[3] for text in kinds} == kinds
    assert {place.key[3] for place in finder.find("За 2-3 дня")} == {"#"}
    assert "восьму" in finder.language.choices((8, "", "", "ю"))
    assert "восьмому" not in finder.language.choices((8, "", "", "ю"))
