"""Ukrainian, Russian, Polish and Czech: places where the right reading was not offered at all."""

import re

import pytest

from mimvox_normalizer import slavic
from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


class FirstOption(Reader):
    """Stands for a model that likes the wrong options best: the nominative first."""

    def _pick(self, _, places):
        picked = []
        for _, _, key in places:
            bent = {
                said: all(self.language.tables[table][0] or self.language.tables[table][2] for table in tables)
                for said, tables in self.language.options(*key).items()
            }
            picked.append([(said, 1 / (n + 2)) for n, said in enumerate(sorted(bent, key=bent.get))])
        return picked


@pytest.mark.parametrize(
    ("code", "text", "written"),
    [
        # A date in digits has the word for the year, like a date with "r." has it.
        ("pl", "Data: 2019-04-29 oraz 28.06.2016 r.", "Data: 29 kwietnia 2019 roku oraz 28 czerwca 2016 roku."),
        ("ru", "Вчера 08 06 2015 было", "Вчера 8 июня 2015 г. было"),
        # The short name of a month after the day.
        ("ru", "МОСКВА, 3 дек — РИА", "МОСКВА, 3 декабря — РИА"),
        ("pl", "Mamy 25 lis. w kalendarzu", "Mamy 25 listopada w kalendarzu"),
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
        ("uk", "о 09.00 год. почнемо", "о 9:00 годині почнемо"),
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
        (
            "ru",
            "звоните +7 495 123 45 67",
            "звоните плюс семь, четыреста девяносто пять, сто двадцать три, сорок пять, шестьдесят семь",
        ),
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
        ("Збірник. – С. 27-31.", "сторінки від двадцять сьомої до тридцять першої"),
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
    ("text", "part"),
    [
        # Hours after "godz.": both ends are genitives. "Do godz. 15-16" has a word that governs, so the model reads it.
        ("Sklep czynny w godz. 9-17 codziennie.", "godzinach od dziewiątej do siedemnastej codziennie"),
        ("Zajęcia w godzinach 8.30 – 14.05.", "od ósmej trzydzieści do czternastej zero pięć"),
        ("Dyżur w godz. od 10 do 18.", "godz. od dziesiątej do osiemnastej."),
        ("Wykład trwał 8-10 godzin.", "trwał osiem do dziesięciu godzin"),
        # The minutes stood above the line.
        ("Msza o godz. 930, potem procesja.", "godzinie dziewiątej trzydzieści, potem"),
        ("Zapłacił za 5 godz. 900 zł.", "dziewięciuset złotych"),
        # Years after "w latach" and "na lata", but not decades.
        (
            "Mieszkał tam w latach 1996-2003 z rodziną.",
            "tysiąc dziewięćset dziewięćdziesiątego szóstego do dwa tysiące",
        ),
        ("Plan na lata 2021-2027 przyjęto.", "dwa tysiące dwadzieścia jeden do dwa tysiące dwadzieścia siedem"),
        ("Nosił to w latach 70-80 często.", "w latach siedemdziesiąci do"),
        # Numbers that share the end of their word.
        ("Zatrzymano 18 i 21-latka.", "Zatrzymano osiemnasto- i dwudziestojednolatka"),
        ("Zjadł 18 i 21 jabłek.", " i dwadzieścia jeden jabłek"),
        ("Gra dla 5-7-latków.", "pięcio- do siedmiolatków"),
        ("Stoliki 5 rzędowe.", "pięciorzędowe"),
        ("Rozmawiał z 5-cioma kolegami i 8-miorgiem dzieci.", "pięcioma kolegami i ośmiorgiem"),
        ("Obóz dla 9-ciu harcerzy.", "dziewięciu harcerzy"),
        ("Silnik 10-stopniowy.", "dziesięciostopniowy"),
        # Money after a word that asks for the genitive.
        ("Bilety od 6,40 zł w kasie.", "od sześciu złotych czterdziestu groszy w kasie"),
        ("Bilety za 6,40 zł w kasie.", "za sześć złotych czterdzieści groszy w kasie"),
        ("Zebrano 30 tysięcy zł.", "tysięcy złotych."),
        ("Zapłacił 12,50 zł14,00 zł", "pięćdziesiąt groszy czternastoma złotymi"),
        ("Nocleg 90/pokój.", " za pokój."),
        # A part of a whole in brackets, but no season.
        ("Galeria (2/17)", "(dwa z siedemnastu)"),
        ("Rozgrywki (18/19)", "(osiemnaście dziewiętnaście)"),
        ("Wsparcie 24/7. Zadzwoń", "dwadzieścia cztery na siedem. Zadzwoń"),
        # The full stop of a sentence stays, and the one of an ordinal goes.
        ("Szkoła przy ul. Leśnej 8. Zapraszamy!", "Leśnej osiem. Zapraszamy"),
        ("Przy ul. Leśnej 8 osób czekało.", "osiem osób"),
        ("Znaleziono ofert: 0. Zmień filtry.", "zero. Zmień"),
        ("Zajął 1. miejsce.", "pierwsi miejsce."),
        # Short forms.
        ("Schronisko leży 950 m n.p.m. Szlak jest łatwy.", "metrami nad poziomem morza. Szlak"),
        ("Dno leży 5 m p.p.m. w zatoce.", "metry pod poziomem morza w zatoce"),
        ("Bus na 15 os. do wynajęcia.", "osobami do wynajęcia"),
        ("Mieszka na os. Zielonym 15.", "osiedlu Zielonym piętnaście."),
        ("Pokój 3 os. od zaraz.", "Pokój trzyosobowy od zaraz"),
        ("Lokal ma 5 pok. i kuchnię.", "pokojami i kuchnię"),
        ("Piętro 5 pok. 12", " pokój dwanaście"),
        ("Dawka 800 j.m. na dobę.", "osiemset jednostek międzynarodowych na dobę"),
        ("Słoik 90 kaps. za darmo.", "dziewięćdziesiąt kapsułek za"),
        ("Drut 25 mm2 w rolce.", "pięć milimetrów kwadratowych"),
        ("Aparat 12 Mpix i pompa 7 Kw.", "dwanaście megapikseli i pompa siedem kilowatów"),
        ("Pierścionek ze złota pr. 585 z rubinem.", "złota próby pięciuset"),
        # The point of a section is said, that of a list item is not.
        ("Opisano to w punkcie 6.2 umowy.", "sześć kropka dwa umowy"),
        ("Wynik 6.2 procent.", " przecinek dwa procent"),
    ],
)
def test_polish_faults(text, part):
    assert part in Reader(Language("pl")).read(text)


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


@pytest.mark.parametrize(
    ("text", "written"),
    [
        ("Remont od 12/06 do 3/09 wieczorem", "Remont od 12 czerwca do 3 września wieczorem"),
        # A season.
        ("Kadra na 08/09 gotowa", "Kadra na 08/09 gotowa"),
        ("OGŁOSZENIE 12.05.2018 R. KOŃCOWE", "OGŁOSZENIE 12 maja 2018 roku KOŃCOWE"),
        ("Ocena 8/10Czytaj dalej", "Ocena osiem na dziesięć Czytaj dalej"),
    ],
)
def test_polish_written(text, written):
    assert Finder(Language("pl")).prepare(text) == written


@pytest.mark.parametrize(
    ("number", "decimals", "unit", "said"),
    [
        # The whole part has the case of the sentence, the digits after the comma have one form.
        (226, "43", "area-square-meter", "dwustu dwudziestu sześciu przecinek czterdzieści trzy metra kwadratowego"),
        (70, "78", "area-square-meter", "siedemdziesięcioma przecinek siedemdziesiąt osiem metra kwadratowego"),
        (1, "5", "", "jednemu przecinek pięć"),
        (1, "5", "", "jedną przecinek pięć"),
        (0, "01", "", "zera przecinek zero jeden"),
        # The nominative is as before, and so is a whole number.
        (226, "43", "", "dwieście dwadzieścia sześć przecinek czterdzieści trzy"),
        (43, "", "", "czterdziestu trzech"),
    ],
)
def test_polish_decimals(number, decimals, unit, said):
    options = Language("pl").choices((number, decimals, unit, ""))
    assert said in options
    if decimals:
        after = {option.split(" przecinek ")[1] for option in options}
        assert len(after) == 1


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # The word for the year stands there already, so the date does not bring its own.
        ("ru", "Письмо от 14.03.2018 года.", "восемнадцатого года."),
        ("ru", "Письмо от 14.03.2018 г. Ответ", "восемнадцатого года. Ответ"),
        ("ru", "Письмо от 14.03.2018 годно.", "восемнадцатого года годно."),
        # The second number of a size is an accusative.
        ("uk", "Аркуш 3000х1200", "три тисячі на одну тисячу двісті"),
        ("uk", "Аркуш 1200х3000", "одна тисяча двісті на три тисячі"),
    ],
)
def test_year_word_once_and_size(code, text, said):
    assert Reader(Language(code)).read(text).endswith(said)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("ru", "Хранить при 5 °C.", "Хранить при пяти градусах Цельсия."),
        ("ru", "Хранить при 20 °C.", "Хранить при двадцати градусах Цельсия."),
        ("ru", "Хранить при 21 °C.", "Хранить при двадцати одном градусе Цельсия."),
        ("ru", "Хранить при 35 °C.", "Хранить при тридцати пяти градусах Цельсия."),
        ("ru", "Хранить при -5 °C.", "Хранить при минус пяти градусах Цельсия."),
        ("ru", "Хранить при 15-20 °C.", "Хранить при пятнадцати двадцати градусах Цельсия."),
        ("ru", "Вода замерзает при 0 °C.", "Вода замерзает при нуле градусов Цельсия."),
        ("ru", "Плавится при 1000 °C.", "Плавится при одной тысяче градусов Цельсия."),
        ("ru", "Работает при 220 В.", "Работает при двухстах двадцати вольтах."),
        ("ru", "Добавьте к 5 кг муки.", "Добавьте к пяти килограммам муки."),
        ("uk", "Працює при 220 В.", "Працює при двохстах двадцяти вольтах."),
        ("uk", "Вода замерзає при 0 °C.", "Вода замерзає при нулі градусів Цельсія."),
        ("pl", "Woda zamarza przy 0 °C.", "Woda zamarza przy zerze stopni Celsjusza."),
        ("cs", "Voda mrzne při 0 °C.", "Voda mrzne při nula stupňů Celsia."),
        ("pl", "Ma komfort przy 10-15 °C.", "Ma komfort przy dziesięciu do piętnastu stopni Celsjusza."),
        ("pl", "Zna blisko 50 języków.", "Zna blisko pięćdziesięciu języków."),
        ("pl", "Trwało blisko 2 tygodnie.", "Trwało blisko dwa tygodnie."),
        ("pl", "Trwało blisko 2 godziny.", "Trwało blisko dwie godziny."),
        ("pl", "Trwało blisko 22 tysiące lat.", "Trwało blisko dwadzieścia dwa tysiące lat."),
        ("uk", "Важить близько 150 кг.", "Важить близько ста п'ятдесяти кілограмів."),
        ("ru", "Ехали около 100 км.", "Ехали около ста километров."),
        ("cs", "Váží okolo 5 kg.", "Váží okolo pěti kilogramů."),
        # A letter that looks like the word.
        ("ru", "Калий К 5 кг", "Калий К пять килограммов"),
        ("ru", "Система КО 5 кг", "Система КО пять килограммов"),
        ("ru", "К 5 кг муки", "К пяти килограммам муки"),
    ],
)
def test_a_word_with_one_case_gives_the_case(code, text, said):
    assert FirstOption(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "Październik 2003", "Październik dwa tysiące trzeciego"),
        ("pl", "Było to w maju 2020", "Było to w maju dwa tysiące dwudziestego"),
        ("uk", "Оновлено 13 травня, 2018", "дві тисячі вісімнадцятого"),
        ("ru", "Обновлено 5 февраля, 2023", "две тысячи двадцать третьего"),
        ("ru", "Это было в мае 2020", "в мае две тысячи двадцатого"),
    ],
)
def test_a_year_after_a_month(code, text, said):
    assert FirstOption(Language(code)).read(text).endswith(said)


def test_the_hours_of_a_time_do_not_bend_alone():
    assert FirstOption(Language("ru")).read("Приходите к 19:30.") == "Приходите к девятнадцать тридцать."


def test_russian_prepositional_of_the_twenties_and_thirties():
    language = Language("ru")
    table = "%spellout-cardinal-masculine-prepositional"
    assert [language.say(table, n) for n in (20, 25, 33)] == ["двадцати", "двадцати пяти", "тридцати трёх"]


FINDERS = {}


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # A day and a month where decimals have a comma, and the decimals beside them.
        ("uk", "Квитки на 27.12 чи на 28.12?", "на 27 грудня чи на 28 грудня?"),
        ("uk", "Курс зріс на 5.12 пункта", "5.12 пункта"),
        ("ru", "Показания за 31.12: 4567", "за 31 декабря: "),
        ("pl", "Stan licznika 30.11: prąd", "licznika trzydziestego listopada: "),
        ("pl", "Python 3.10 lub 3.12", "3.12"),
        ("cs", "Stav k 31. 12.: VT", "k třicátému prvnímu prosinci: VT"),
        ("cs", "Přijdu před 24. 12. večer", "před dvacátým čtvrtým prosincem večer"),
        ("cs", "Koncert 27.12. v 18:00", "dvacátého sedmého prosince v"),
        ("ru", "запись на 24, 25 и 26 декабря", "двадцать четвёртое, двадцать пятое и двадцать шестое декабря"),
        ("uk", "Прийду 12 січ. о 15:00", "12 січня о"),
        # The short names of days, and words that look like them.
        ("uk", "Пн - басейн о 17:00, ср - англійська", "Понеділок - басейн"),
        ("uk", "ср. також розділ 3", "ср. також"),
        ("ru", "в ср в 15:00 совещание", "в среду в"),
        ("ru", "с пн по пт", "с понедельника по пятницу"),
        (
            "pl",
            "Wt. basen 18:00, czw. angielski 17:15",
            "Wtorek basen osiemnasta, czwartek angielski siedemnasta piętnaście",
        ),
        ("cs", "Sejdeme se v so v 9", "v sobotu v"),
        ("cs", "Ne, to není pravda", "Ne, to"),
        ("cs", "v ne příliš velké", "v ne příliš"),
        ("uk", "Прийом: вт. і чт. з 9 до 12", "вівторок і четвер з"),
        ("cs", "Ordinace: út a čt 9-12", "úterý a čtvrtek"),
        ("pl", "kapitan z SB w Sosnowcu", "z SB w"),
        ("ru", "лампы (мощность в Вт): 5", "в Вт):"),
        ("pl", "Doszło do tego po godzinie 21.10: auto", "dwudziestej pierwszej dziesięć: auto"),
        ("pl", "Przyjazd 15.07, wyjazd 20.07", "Przyjazd piętnastego lipca, wyjazd dwudziestego lipca"),
        ("pl", "Buty roz. 42, 3 p.", "rozmiar 42, trzecie piętro"),
        # How many times.
        ("uk", "Молоко 2,5% x4, сир", "на чотири, сир"),
        ("pl", "Na bazie 14cm x 14 cm z papieru", "czternaście na 14 cm"),
        ("cs", "převýšila nabídku 5,75x a", "5,75 krát a"),
        ("cs", "Bílé-100x200 cm", "Bílé - sto krát 200"),
        # Deadlines, contracts and accounts.
        ("uk", "Сплатити до 15.", "до п'ятнадцятого."),
        ("ru", "Подготовить до 15 тестов", "до 15 тестов"),
        ("pl", "Zapłacić czynsz do 15., potem", "do piętnastego, potem"),
        ("cs", "číslo smlouvy 20250318", "dva nula dva pět nula tři jedna osm"),
        ("pl", "Konto 61 1090 1014 0000 0712 1981 2874", "sześć jeden, jeden zero dziewięć zero"),
        # The price of a unit.
        ("uk", "Ціна 45 грн/кВт·год", "за кіловат-годину"),
        ("ru", "45 000 ₽/мес., залог", "в месяц, залог"),
        ("pl", "Drewno 350 zł/mp, dowóz", "za metr przestrzenny, dowóz"),
        ("cs", "Látka 45 Kč/bm", "za běžný metr"),
        # Two numbers below zero, two hours, midnight.
        ("uk", "від -4 до -6 градусів", "від мінус чотирьох до мінус шести градусів"),
        ("pl", "zadzwoń między 7 a 8", "między siódmą a ósmą"),
        ("ru", "вс-чт 12:00-00:00", "до полуночи"),
        # Per cents and a noun are one adjective, a part of something is not.
        ("pl", "z 50% rabatem", "z pięćdziesięcioprocentowym rabatem"),
        ("pl", "dają 50% rabatu", "50% rabatu"),
        # Classes, flats, spoons, engines.
        ("uk", "а ти в якій квартирі живеш, у 47 чи 74?", "у сорок сьомій чи сімдесят четвертій?"),
        ("uk", "Продаж 2к квартира", "двокімнатна квартира"),
        ("uk", "ну ти даєш, 3 год ночі", "третя година ночі"),
        ("uk", "датовані 8 липня 2017 року", "датовані восьмим липня"),
        ("ru", "Контрольная в 8 «А» переносится", "в восьмом «А»"),
        ("ru", "берём 2 яйца, 1/2 ч. л. соли", "половину чайной ложки соли"),
        ("ru", "диски для Киа Рио 1.6?", "Рио один и шесть?"),
        ("ru", "900 тыс. б/с", "баррелей в сутки"),
        ("pl", "Korepetycje, kl. 4-8, 70 zł", "klasy od czwartej do ósmej"),
        ("pl", "dom o pow 168m2 na 660m działce", "na sześćsetsześćdziesięciometrowej działce"),
        ("pl", "VII Bieg Uliczny", "Siódmy Bieg"),
        ("pl", "w tie-breaku było 15:13", "piętnaście do trzynastu"),
        ("cs", "kurz 7. A a 7. B se koná", "sedmé A a sedmé B"),
        ("cs", "přilba zn. Gabel", "přilba značky Gabel"),
        ("cs", "koupíš 2 mlíka a chleba", "dvě mlíka"),
        ("cs", "asi 1,0 m (39 3/8 palců)", "třicet devět a tři osminy palce"),
        # Polish messages: persons, days, hours, short nouns and classes in the case of the word before them.
        ("pl", "Spotkanie z p. Kowalską o 9", "z panią Kowalską"),
        ("pl", "Zgłoś się do p. Wiśniewskiego", "do pana Wiśniewskiego"),
        ("pl", "Kto ma nr do p. Ewy?", "numer do pani Ewy"),
        ("pl", "Rozmowa z kpt. Nowakiem", "z kapitanem Nowakiem"),
        ("pl", "Basen: pn, śr, pt 17:30", "poniedziałek, środa, piątek"),
        ("pl", "W I poł. XIX w.", "W pierwszej połowie"),
        ("pl", "Wyniki w II kw. 2023", "w drugim kwartale"),
        ("pl", "Mieszkam na 4 p., klatka 2", "na czwartym piętrze"),
        ("pl", "Dzieci w wieku 3-6 l. mile widziane", "6 lat mile"),
        ("pl", "W 7a nie ma dziś lekcji", "W siódmej a"),
        ("pl", "zad. 3 i 4 na jutro", "zadania trzy i cztery"),
        ("pl", "Zebranie 14.11, godz. 17", "Zebranie czternastego listopada"),
        ("pl", "Sklep zamknięty 1 i 3 maja", "pierwszego i trzeciego maja"),
        ("pl", "Nocna zmiana 22-6", "od dwudziestej drugiej do szóstej"),
        ("pl", "Paczka będzie między 10 a 14", "między dziesiątą a czternastą"),
        ("pl", "Odpisz do 12", "do dwunastej"),
        ("pl", "Zatrudnię 1 kucharza", "jednego kucharza"),
        ("pl", "1 min. od hotelu", "1 min"),
        ("pl", "Order for 21st Century", "21st Century"),
        ("pl", "wynosiło do 2006 r. 100 % kosztów", "roku"),
        ("pl", "Aemca Sp. z o.o. Oddział", "odpowiedzialnością"),
        # Czech ones.
        ("cs", "Setkání s Ing. Procházkou", "s inženýrem Procházkou"),
        ("cs", "u MUDr. Dvořákové", "u doktorky Dvořákové"),
        ("cs", "Přihlášky u p. učitelky", "u paní učitelky"),
        ("cs", "Kdo má číslo na p. Evu?", "na paní Evu"),
        ("cs", "kostel sv. Anny", "kostel svaté Anny"),
        ("cs", "Bydlím ve 4. p., zvonek 18", "ve čtvrtém patře"),
        ("cs", "Maminka Kuby z 1.C", "z první C"),
        ("cs", "Žáci 4. A 5. ročníku", "4. A 5. ročníku"),
        ("cs", "Bazén: po, st, pá 17:30", "pondělí, středa, pátek"),
        ("cs", "Zavřeno 1. a 8. května", "prvního a osmého května"),
        ("cs", "Dnes mám noční, 22-6", "22 až 6"),
        ("cs", "Vlak jede v 17.08", "v 17:08"),
        ("cs", "Užívejte 1x denně", "jednou denně"),
        ("cs", "K 40. nar. dostal hodinky", "K čtyřicátým narozeninám"),
        ("cs", "Hledáme 1 kuchaře", "jednoho kuchaře"),
        ("cs", "str. 5, kap. III", "kapitola"),
    ],
)
def test_messages_and_small_ads(code, text, part):
    finder = FINDERS.get(code) or FINDERS.setdefault(code, Finder(Language(code)))
    assert part in finder.prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "written"),
    [
        # Short forms of notes and adverts: people, months, days, floors, prices, how often, hours without a colon.
        (
            "ru",
            "Запишите к д-ру Фёдоровой, письмо для г-на Котова",
            "Запишите к доктору Фёдоровой, письмо для господина Котова",
        ),
        (
            "ru",
            "До конца мес. осталось мало, в конце нед. зайду",
            "До конца месяца осталось мало, в конце недели зайду",
        ),
        ("ru", "Каждую ср. и пт. занятия", "Каждую среду и пятницу занятия"),
        ("ru", "По вт и чт тренировка", "По вторникам и четвергам тренировка"),
        ("ru", "Перерыв с 13.00-14.00", "Перерыв с 13:00 до 14:00"),
        ("ru", "Электричка в 7.42, 8.15 и 9.03", "Электричка в 7:42, 8:15 и 9:03"),
        ("ru", "Каникулы с 26.10-03.11", "Каникулы с двадцать шестого октября по третье ноября"),
        ("ru", "С 1.02 новые цены", "С 1 февраля новые цены"),
        ("ru", "Годен до 03.2026", "Годен до марта 2026 года"),
        ("ru", "Сдам на 3 эт.", "Сдам на третьем этаже."),
        ("ru", "Продаю 2-к. кв. срочно", "Продаю двухкомнатную квартиру срочно"),
        ("ru", "Билеты: 300 р./взр., 150 р./дет.", "Билеты: 300 руб со взрослого, 150 руб с ребёнка"),
        ("ru", "Стрижка муж. 700, жен. от 900", "Стрижка мужская 700, женская от 900"),
        ("ru", "По 1 таб. 3 р. в день", "По 1 табл 3 раза в день"),
        ("ru", "Поздравляю с 8 Марта", "Поздравляю с восьмым Марта"),
        ("ru", "Пропорция 1:2:4", "Пропорция один к двум к четырём"),
        ("ru", "Коту 3 г.", "Коту 3 года"),
        ("ru", "Лист для 5 кл.", "Лист для пятого класса"),
        ("ru", "Запишите на чт, 16.30", "Запишите на четверг, 16:30"),
        ("ru", "14.02 с 9 до 13 нет воды", "14 февраля с 9 до 13 нет воды"),
        ("ru", "Темп 5:40 мин/км", "Темп 5 минут 40 секунд на километр"),
        ("ru", "Ветер с-з", "Ветер северо-западный"),
        ("ru", "Куртка дет., р. 128", "Куртка детская, размер 128"),
        ("ru", "Столик на 4-х", "Столик на четверых"),
        ("ru", "2-й 2:1", "второй 2:1"),
        (
            "uk",
            "Запишіть до д-ра Мельника, лист від п. Лисенка, Шановний п. Коваль",
            "Запишіть до доктора Мельника, лист від пана Лисенка, Шановний пане Коваль",
        ),
        ("uk", "До кінця міс. лишилося мало", "До кінця місяця лишилося мало"),
        ("uk", "Кожну ср. і пт. заняття", "Кожну середу і п'ятницю заняття"),
        ("uk", "По вт і чт тренування", "По вівторках і четвергах тренування"),
        ("uk", "Перерва з 13.00-14.00", "Перерва з 13:00 до 14:00"),
        ("uk", "З 13 до 14 обід", "З тринадцятої до чотирнадцятої обід"),
        ("uk", "Електричка о 7.42, 8.15 і 9.03", "Електричка о 7:42, 8:15 і 9:03"),
        ("uk", "Канікули з 26.10-03.11", "Канікули з двадцять шостого жовтня по третє листопада"),
        ("uk", "З 1.02 нові ціни", "З 1 лютого нові ціни"),
        ("uk", "Придатний до 03.2026", "Придатний до березня 2026 року"),
        ("uk", "Здам на 3 пов.", "Здам на третьому поверсі."),
        ("uk", "Здаю 1-кімн. кв. терміново", "Здаю однокімнатну квартиру терміново"),
        ("uk", "Квитки: 300 грн/дор., 150 грн/дит.", "Квитки: 300 грн з дорослого, 150 грн з дитини"),
        ("uk", "Стрижка чол. 300, жін. від 400", "Стрижка чоловіча 300, жіноча від 400"),
        ("uk", "По 1 таб. 3 р/день", "По 1 табл 3 рази на день"),
        ("uk", "Вітаю з 8 Березня", "Вітаю з восьмим Березня"),
        ("uk", "Коту 3 р.", "Коту 3 роки"),
        ("uk", "Для 5 кл. і у 7 кл.", "Для п'ятого класу і у сьомому класі"),
        ("uk", "Збори 5-Б у четвер", "Збори п'ятого Б у четвер"),
        ("uk", "ЄДРПОУ 32855961", "ЄДРПОУ три два вісім п'ять п'ять дев'ять шість один"),
        ("uk", "Запишіть на чт, 16.30", "Запишіть на четвер, 16:30"),
        ("uk", "14.02 з 9 до 13 немає води", "14 лютого з 9 до 13 немає води"),
        ("uk", "Темп 5:40 хв/км", "Темп 5 хвилин 40 секунд на кілометр"),
        ("uk", "Вітер пн-зх", "Вітер північно-західний"),
        ("uk", "Черевики чол., 43 р., нові", "Черевики чоловічі, сорок третій розмір, нові"),
        # Words and numbers that only look like these.
        ("ru", "штрафам, налогам и др.", "и другие"),
        ("ru", "Отпуск 14 к.д.", "14 к.д."),
        ("ru", "ширина 2 м. Кольца стальные", "2 м. Кольца"),
        ("ru", "Подал голос. Все ушли", "голос. Все"),
        ("ru", "за 2021 год", "за 2021 год"),
        ("ru", "место отбора проб. Далее", "отбора проб. Далее"),
        ("ru", "наращивайте темп. Тогда", "темп. Тогда"),
        ("ru", "в положение «Вкл.»", "«Вкл.»"),
        ("uk", "вчителем, кухарем і т.п. Багаторазові вправи", "і тому подібне. Багаторазові"),
        ("uk", "позолота 18 к", "18 к"),
        ("uk", "отець Андрій МІС, який", "МІС, який"),
        ("uk", "ознайомити з ос-новами", "з ос-новами"),
        ("ru", "приготовить р-р Протаргола", "р-р Протаргола"),
        ("ru", "/ сост. Е.С. Рапацевич", "/ сост. Е.С."),
        ("ru", "приказ от 23.03. 2016 г.", "от 23 марта 2016 г."),
        ("ru", "До ст.м.Беляево", "ст. м. Беляево"),
        ("uk", "схожий на гру. З тебе", "на гру. З"),
        ("uk", "візу від 3-х міс. Також", "від 3-х міс. Також"),
        ("uk", "від 24. 12.2010", "від 24 грудня 2010"),
        ("uk", "Подав голос. Усі пішли", "голос. Усі"),
        ("ru", "уроки во 2 «Б» закончатся", "во втором «Б»"),
        ("ru", "Репетитор, 5–9 кл., 900 р.", "Репетитор, с пятого по девятый класс,"),
        ("uk", "Гурток (7-11 кл.)", "(з сьомого по одинадцятий клас)"),
    ],
)
def test_ukrainian_and_russian_notes(code, text, written):
    finder = FINDERS.get(code) or FINDERS.setdefault(code, Finder(Language(code)))
    assert written in finder.prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("ru", "Около 3 бут.", "трёх бутылок"),
        ("ru", "На складе 5 бан.", "пять банок"),
        ("ru", "С 1 рул.", "одним рулоном"),
        ("uk", "Близько 3 бан.", "трьох банок"),
        ("uk", "Нас 4 дор.", "чотири дорослих"),
        ("uk", "Разом з 3 діт.", "трьома дітьми"),
    ],
)
def test_a_short_noun_after_a_number_offers_its_cases(code, text, said):
    language = Language(code)
    finder = Finder(language)
    options = language.options(*finder.find(finder.prepare(text))[0].key)
    assert said in options


def test_the_accusative_after_a_verb_that_takes():
    verbs, people = re.compile("скинь $"), re.compile(" осіб")
    options = [("одна тисяча", 0.6), ("одну тисячу", 0.4)]
    for text, first in (
        ("скинь 1000 грн", "одну тисячу"),
        ("скинь 1000 осіб", "одна тисяча"),
        ("є 1000 грн", "одна тисяча"),
    ):
        start = text.index("1000")
        assert slavic.taken(text, start, start + 4, options, verbs, people)[0][0] == first
