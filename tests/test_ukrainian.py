"""Ukrainian: signs, Roman numbers and short forms of web pages, and the second opinion beside the model."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.rules import load
from mimvox_normalizer.text import Finder, Reader, doubted


@pytest.fixture(scope="module")
def language():
    return Language("uk")


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Продано 56 обʼєктів", "56 об'єктів"),
        ("Плівка 70гр/м2", "70 г на квадратний метр"),
        ("фліс (320 г/м2)", "320 г на квадратний метр"),
        ("ціна 5,5 тис.грн.", "5,5 тис. грн."),
        ("x³ + 2x² − x − 2 = 0", "ікс у кубі плюс 2 ікс у квадраті мінус ікс мінус 2 дорівнює нулю"),
        ("площа 5 м²", "5 м²"),
        ("Довжина, мм | 25", "Довжина, міліметрів"),
        ("до 35000 об/хв", "обертів на хвилину"),
        ("служив у в/ч А1234", "у військовій частині"),
        ("командир в/ч 3017", "командир військової частини"),
        ("Керуючись ст.ст. 15 та 5", "Керуючись статтями 15"),
        ("18.III.1940 р. народився", "березня"),
        ("Закон № 1700-VII", "одна тисяча сімсот дефіс сім"),
        ("за заг. ред. Коваля", "за загальною редакцією"),
        ("30к підписників", "30 тис. підписників"),
        ("коштує 120 у. о.", "120 умовних одиниць"),
        ("змішати з сіллю (1:4)", "(один до чотирьох)"),
        ("Масштаб 1:1000.", "один до одної тисячі"),
        ("роз'єм HDMI 2.0b", "два крапка нуль b"),
        ("берег річки, р. Десна", "річка Десна"),
        ("заплава на р. Десна", "на річці Десна"),
        ("5. Сливка Р. Принципи виділення", "Сливка Р."),
        ("щодо ст. 364-365 Кодексу", "статей триста шістдесят четвертої"),
        ("у 17—13 вв. до нашої ери", "у сімнадцятому – тринадцятому століттях"),
        ("I.Звіт директора", "Один. Звіт"),
        ("камера 13 Мпікс", "13 мегапікселів"),
        ("Вдалі дні в червні: 4, 5, 18.", "четверте, п'яте, вісімнадцяте"),
        ("святкування 1025-річчя", "тисячадвадцятип'ятиріччя"),
        ("паломника Феодосія (590 р.)", "дев'яностого року"),
        ("температура до -20 * С.", "20°C"),
        ("духовка при температурі 180 гр.", "180°C"),
        ("зареєстровано за №2494", "за номером 2494"),
        ("багатоборств19 червня", "багатоборств 19 червня"),
        ("100 мільярдів грн.", "мільярдів гривень"),
        ("Секретний фронт, 20.09", "20 вересня"),
        ("енциклопедія : у 3 т. / Київ", "у 3 томах"),
        ("XII століття до Р. Х.", "до Різдва Христового"),
        ("у т.ч. діти", "у тому числі"),
        ("приверне £ 1,3 млрд від", "1,3 млрд фунтів"),
        ("о 9 год. 00 хв.", "9 год"),
        ("оновлено 4 г. тому", "4 години тому"),
        ("скачати мр3, тексти", "мр3"),
        ("спасіння (Мт. 5:21)", "(Матвія "),
        ("більше 20 кг/см2 на підвіс", "кілограмів на квадратний сантиметр"),
        ("4 млрд куб. метрів", "кубічних метрів"),
        ("Пер. з англ. Львів", "Переклад з англійської"),
        ("по 1 таблетці 3 р. на день", "3 рази на день"),
        ("температура до +8 С.", "8°C"),
        ("при температурі 50℃", "50°C"),
        ("День Валентина (14.02)", "лютого"),
        ("телефон 720, дод. 4.", "додатковий 4"),
        ("кожні 10 т.км.", "10 тис. км"),
        ("ЗСО І-ІІІ ст. №1", "ступенів"),
        ("підроблення (ч. 2 ст. 364)", "(частина друга"),
        ("аудиторія 20+", "двадцять плюс"),
        ("час в дорозі 22 г 15 хв", "22 год"),
        ("у 2017-2018 н.р.", "навчальному році"),
        ("Дивись https://example.com/5?x=10", "https://example.com/5?x=10"),
        ("Екс-учасник Х-Фактора", "Х-Фактора"),
    ],
)
def test_signs_and_short_forms(language, text, part):
    assert part in Finder(language).prepare(text)


@pytest.mark.parametrize(
    ("text", "written"),
    [
        ("Відбулося засідання Х сесії", {10: "o"}),
        ("на XXVIII Міжнародній виставці", {28: "o"}),
        ("На ХІІ з'їзді", {12: "o"}),
        ("І етап завершено", {1: "o"}),
        ("І коли прийшли гості", {}),
        ("I-II курси", {1: "o", 2: "o"}),
    ],
)
def test_roman_numbers_that_say_which_one(language, text, written):
    finder = Finder(language)
    found = finder.find(finder.prepare(text))
    assert {place.key[0]: place.key[3] for place in found if place.key} == written


def test_roman_number_goes_with_the_noun_before_it(language):
    assert Reader(language).read("поповненням призову І – 2021").startswith("поповненням призову першого")


def test_inches_after_a_name_are_a_quote(language):
    assert "дюйм" not in Finder(language).prepare('щеплення від COVID-19" - написав')


@pytest.mark.parametrize(
    ("share", "first", "options"),
    [(0.6, "два", 2), (0.9, "дві", 2), (0.995, "дві", 1)],
)
def test_second_opinion(language, share, first, options):
    rules = load(language)
    text, model = "у неї 2 коти", [("дві", share), ("два", 1 - share)]
    (offered,) = rules.second(text, [(6, 7, (2, "", "", ""))], [model])
    assert offered[0][0] == first
    assert sum(part for _, part in offered) == pytest.approx(1)
    assert (offered[0][1] < 0.9) == (options == 2)


@pytest.mark.parametrize(
    ("text", "ending"),
    [
        ("військовий 119 бригади", "o"),
        ("у 26 країнах", ""),
        ("від МНС - 193 осіб", "#"),
        ("має 15 бригад", ""),
    ],
)
def test_noun_tells_a_count_from_an_ordinal(language, text, ending):
    finder = Finder(language)
    (found,) = [place for place in finder.find(finder.prepare(text)) if place.key]
    assert found.key[3] == ending


@pytest.mark.parametrize(
    ("number", "said"),
    [(10**9, "мільярд"), (2 * 10**12, "два трильйони"), (5 * 10**15, "п'ять квадрильйонів")],
)
def test_large_numbers_have_their_ukrainian_names(language, number, said):
    assert said in language.unbent(number)


@pytest.mark.parametrize(
    ("text", "said", "other"),
    [
        ("Секретний фронт – 20.09", "ціл", "вересня"),
        ("Купив 5 гр. за ціною", "грам", "грив"),
        ("Крутий V і тут", "V", "п'ят"),
        ("-4 бункери для сировини", "Мінус ", "– "),
        ("Мотор ТПЛ-10 205", "тисяч", ", "),
    ],
)
def test_sign_with_two_meanings_offers_both(language, text, said, other):
    rules = Finder(language).rules
    reader = Reader(language)
    for changed in rules.others(text):
        pieces = doubted(reader.pieces(text), reader.read(changed.text), changed.only)
        if len(pieces[-1].options) > 1 or any(len(piece.options) > 1 for piece in pieces):
            break
    (options,) = [piece.options for piece in pieces if len(piece.options) > 1]
    assert said in options[0][0]
    assert other in options[1][0]
    assert options[0][1] < 0.9
    assert "".join(piece.said for piece in pieces) == reader.read(text)


@pytest.mark.parametrize(
    "text",
    ["Мороз -15 вночі", "Рахунок 3:1", "ціна 20.09 грн", "Зустріч о 18:30", "І Новий рік, і Різдво", "3 т піску"],
)
def test_sign_with_one_meaning_is_in_no_doubt(language, text):
    reader = Reader(language)
    for other in Finder(language).rules.others(text):
        pieces = reader.pieces(text)
        assert doubted(pieces, reader.read(other.text), other.only) == pieces


def test_minutes_before_a_noun_are_no_ordinal(language):
    places = Finder(language).find("О 14.30 дівчинку")
    assert [place.key[3] for place in places if place.key][-1] != "o"


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Виручка (тис.грн)", "(тисяч гривень)"),
        ("У 395 р. після правління імператора", "У 395-му році"),
        ("приблизно з 800 р. до н.е., говорить", "з 800-го року"),
        ("9,7 тис. люд. — год. Продукція", "людино-годин. Продукція"),
        ("у 10.0 km від центру", "у 10 km"),
        ("Розмір: 25*32см", "25 на 32"),
        ("Станом на 9.00 13 вересня", "9:00"),
        ("за 3.9 секунди", "3,9 секунди"),
        ("о 10.00 годині", "10.00 годині"),
        ("при плані 1,3 п.м на місяць", "1,3 погонного метра"),
        ("пожежа на 300 м.кв. гасла", "300 м²"),
        ("Оновлення iOS 14.5 від Apple", "iOS чотирнадцять крапка п'ять"),
        ("вийшли в 1/8 фіналу", "в одну восьму фіналу"),
        ("зіграли у 1/4 фіналу", "у одній четвертій фіналу"),
        ("кл.керівник Ткачук", "класний керівник"),
    ],
)
def test_signs_of_web_pages(language, text, part):
    assert part in Finder(language).rules.prepare(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("нас і / або інших", "нас і або інших"),
        ("потужністю 182 к.с. і більше", "кінських сил"),
        ("відведення військ рф", "ер еф"),
        ("тираж 200 прим. накладом", "примірників"),
        ("на 1 грн/дол дешевше", "за долар"),
    ],
)
def test_short_forms_without_a_case(language, text, said):
    assert said in Reader(language).read(text)


def test_part_with_one_number_is_no_plural(language):
    reader = Reader(language)
    found = reader.finder.find("з аналізу ч. 1 ст. 559")
    options = [("частин", 0.4), ("частини", 0.3), ("частиною", 0.3)]
    assert [said for said, _ in reader._of_one("з аналізу ч. 1 ст. 559", found, 0, options)] == ["частини", "частиною"]
