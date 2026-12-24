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
        ("uk", "вул. Садова, буд. 15, кв. 7", "вул. Садова, буд. 15, квартира 7"),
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
        # A day with a point, a day of history, and a decimal that looks like one.
        ("zh", "12.31之前必须回家，涨了12.31元", "十二月三十一日之前必须回家，涨了十二点三一元"),
        ("zh", "5.4运动，10.1国庆，6.18大促", "五四运动，十一国庆，六一八大促"),
        ("ja", "12.31までに帰る、1.25に増えた", "十二月三十一日までに帰る、一点二五に増えた"),
        ("ja", "2.26事件、3・11", "二・二六事件、三・一一"),
        ("ko", "12.25까지 신청", "십이월 이십오일까지 신청"),
        ("ko", "1.25까지 떨어졌다", "일 점 이오 까지 떨어졌다"),
        ("ko", "5.4 운동, 3.1절, 2.5 세대", "오사 운동, 삼일절, 이 점 오 세대"),
        # Signs of a product and of a sum beside words, but the name "宝马x5".
        ("zh", "复印件x2，宝马x5", "复印件乘二，宝马x5"),
        ("zh", "（本月-上月）/上月×100%", "（本月减上月）除以上月乘百分之一百"),
        ("ja", "5個入り×3、W100×D50", "五個入りかける三、W100かけるD50"),
        ("ja", "横40cm×高さ30cm", "横四十センチメートルかける高さ三十センチメートル"),
        ("ko", "24 * 27 * 2cm", "이십사 곱하기 이십칠 곱하기 이 센티미터"),
        # Codes of a door, cards, rooms and foreign postal codes.
        (
            "zh",
            "门禁密码0915*，卡号6222 0212 3456 7890",
            "门禁密码零九一五星号，卡号六二二二，零二一二，三四五六，七八九零",
        ),
        ("zh", "Jaya, 31350 Ipoh，5号楼1203", "Jaya, 三一三五零 Ipoh，五号楼一二零三"),
        ("ja", "暗証番号0915*、6410教室", "暗証番号ゼロ九一五こめじるし、六四一ゼロ教室"),
        ("ko", "비번 0915* 누르면", "비번 공구일오 별표 누르면"),
        # Figures of a chapter, but a range before a counted word.
        ("zh", "图7-12，图1-3折", "图七杠十二，图一到三折"),
        ("ja", "図7-12", "図七の十二"),
        ("ko", "그림 7-12, 표 2-3장", "그림 칠 다시 십이, 표 두 장에서 세 장"),
        # A height, a telephone and its memory, and prices of one piece.
        ("zh", "1米83，1m80，3块50", "一米八三，一米八，三块五"),
        ("zh", "iPhone 15,256G", "iPhone 十五, 两百五十六G"),
        ("zh", "10元/kg，500g/袋，3000r/min", "十元每公斤，五百克每袋，三千转每分钟"),
        ("ja", "R6.4.1、B1F、100円/kg、1080p", "令和六年四月一日、地下一階、百円毎キログラム、千八十ピー"),
        ("ko", "500원/개, 5만원/월, 2h30min", "개당 오백 원, 월 오만 원, 두 시간 삼십 분"),
        # Both days of a month, and quarters of a year.
        ("ja", "5月3-5日", "五月三日から五日"),
        ("ko", "5월 3~5일, 2023Q3", "오월 삼일에서 오일, 이천이십삼년 삼분기"),
        # Bunches, machines, a company and the rent of a room.
        ("ko", "대파 1단, 우산 3단", "대파 한 단, 우산 삼단"),
        ("ko", "모터를 2대 채용하여, 2대 주주", "모터를 두 대 채용하여, 이대 주주"),
        ("ko", "19F/W 신상, 2F", "십구F/W 신상, 이층"),
        ("ko", "3M에서는, 길이 3M", "쓰리엠에서는, 길이 삼M"),
        ("ko", "월세 500/45, ‘범죄도시2’", "월세 오백에 사십오, ‘범죄도시투’"),
    ],
)
def test_everyday_asian_text(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("uk", "Каса працює з 8 до 20 год, далі ні", "з восьмої до двадцятої години,"),
        ("uk", "Аптека: пн-пт 8-20, сб 9-18", "з восьмої до двадцятої, субота з дев'ятої до вісімнадцятої"),
        ("uk", "Перерва 13:00–14:00.", "з 13:00 до 14:00."),
        ("uk", "Дощитиме в сб і нд, чекай до пт.", "в суботу і неділю, чекай до п'ятниці."),
        ("uk", "Запитання 1–4 і вправи 12-15", "від першого до четвертого і вправи від дванадцятої до п'ятнадцятої"),
        ("uk", "Графік: 4 черга", "четверта черга"),
        ("uk", "Сусід 1/2 землі віддав", "половину землі"),
        ("uk", "Дитині 2,5 року.", "два з половиною роки."),
        ("uk", "Батарея 5000 мА·год", "п'ять тисяч міліампер-годин"),
        ("uk", "Революція 1917-1921 років", "сімнадцятого — тисяча дев'ятсот двадцять першого років"),
        ("ru", "Созвон в 11:30 по мск", "по московскому времени"),
        ("ru", "Опоздаю мин на 15", "минут на"),
        ("ru", "Квартира, 9/16 эт., 38 м²", "9 этаж из 16,"),
        ("ru", "Вопросы 1-4 и страницы 40-42", "с первого по четвёртый и страницы с сороковой по сорок вторую"),
        ("ru", "Начало матча в 20:00", "в 20:00"),
        ("pl", "Pobrania od 7 do 10.", "od siódmej do dziesiątej."),
        ("pl", "Czynne wt.–niedz. 10–17, zapraszamy", "od dziesiątej do siedemnastej,"),
        ("pl", "Będę za kwadrans 9, czekaj", "za kwadrans dziewiąta,"),
        ("pl", "Ostatni set skończył się 15:13.", "piętnaście do trzynastu."),
        ("pl", "Kod do bramy to 2580, wejdź", "dwa pięć osiem zero,"),
        ("pl", "Serwis po 15 000 km", "po piętnastu tysiącach kilometrów"),
        ("pl", "Brzuszki 3 serie po 20.", "po dwadzieścia."),
        ("pl", "Dzwonić: 22 512 30 40 lub 601 234 567.", "lub sześćset jeden, dwieście trzydzieści cztery,"),
        ("cs", "Objednávka 55210 byla odeslána", "padesát pět tisíc dvě stě deset byla"),
        ("en", "Hours: Sat 10-6, Sun 12-5.", "Saturday 10 to 6, Sunday 12 to 5."),
        ("it", "Il tempo di 1'44\"72 è buono", "un minuto quarantaquattro secondi e settantadue centesimi"),
        ("it", "Ha perso 4 a 1 ma bene", "4 a uno ma"),
        ("es", "Pon la lavadora a 40º y listo", "a 40 grados y"),
        ("fr", "Il fait 1,90 m de haut", "un mètre quatre-vingt-dix de haut"),
        ("tr", "Bölüm 9. Kasım geldi", "Bölüm dokuz. Kasım"),
        ("id", "Menang 21-16, 19-21, 21-17 tadi", "dua puluh satu enam belas, sembilan belas dua puluh satu,"),
        ("hi", "क्षेत्रफल 81 वर्ग सेमी होगा", "वर्ग सेंटीमीटर"),
    ],
)
def test_hours_places_and_parts(code, text, part):
    assert part in Finder(Language(code)).prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("zh", "打我手机，139 0000 5678，住9号院4栋703。", "一三九，零零零零，五六七八，住九号院四栋七零三"),
        ("ja", "2時間で何km進みますか", "何キロメートル"),
        ("ko", "3시간에 몇 km를 갈까요?", "몇 킬로미터를"),
    ],
)
def test_numbers_and_units_people_type_in_asia(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("uk", "для дорослих 160 грн", {"сто шістдесят гривень"}),
        ("pl", "do jeziora 400 m", {"czterysta metrów"}),
        # A depth and an age govern the number.
        ("uk", "до глибини 160 м", None),
        ("pl", "od ukończenia 6 miesięcy", None),
    ],
)
def test_prices_and_ways_stand_alone(code, text, said):
    reader = Reader(Language(code))
    place = reader.finder.find(text)[0]
    options = [(option, 0.1) for option in reader.language.options(*place.key)]
    free = {option for option, _ in reader._free(text[: place.start], place.key, options)}
    assert free == (said or {option for option, _ in options})


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("uk", "Скільки хвилин у 2,5 години?", "у двох з половиною годинах"),
        ("uk", "лікарняний з 3 по 7, вийду", "з третього по сьоме,"),
        ("uk", "Випий 1–2 склянки води", "одну-дві склянки"),
        ("uk", "флешка на 64гб за 250 грн", "64 ГБ"),
        ("uk", "Набираємо дітей 5-7 років", "від п'яти до семи років"),
        ("uk", "самовивіз, с. Вільшанка", "село Вільшанка"),
        ("uk", "Труба Ø 32 мм", "діаметр 32"),
        ("uk", "Авто 2012 р. в., дизель", "2012 року випуску, дизель"),
        ("uk", "У відпустці 7.07–18.07.2025", "7 липня–18 липня 2025"),
        ("ru", "Мы в отпуске с 7.07 по 18.07, потом дома", "с 7 июля по 18 июля,"),
        ("ru", "Заедем числа 25-26, не раньше", "двадцать пятого — двадцать шестого,"),
        ("ru", "залить водой 1:2 и накрыть", "один к двум и"),
        ("ru", "Запись: каб. 17, пр. Ленина, 77, стр. 1", "пр. Ленина, 77, строение 1"),
        ("ru", "Нормой считается 1-2 бутылки", "считается одна-две бутылки"),
        ("ru", "Варить в течение 1-2 минут", "в течение 1-2 минут"),
        ("ru", "сын принёс две 5 и одну 2 по русскому", "две пятёрки и одну двойку"),
        ("ru", "скорость до 100 МБ/с.", "МБ в секунду"),
        ("ru", "состояние отл, з/п 45 тыс", "отличное, зарплата"),
        ("ru", "Отдам щенков, 1,5 мес., привиты", "полтора месяца, привиты"),
        ("pl", "zwolnienie mam do 16, wracam", "do szesnastego,"),
        ("pl", "oddam w pon, kartkówka w pt, tak", "w poniedziałek, kartkówka w piątek,"),
        ("pl", "Odstawić na 30–40 minut", "trzydzieści do czterdziestu minut"),
        ("pl", "Dzieci w wieku 6–10 lat", "w wieku 6–10 lat"),
        ("pl", "Hydraulik, 695 113 842, można dzwonić do 21.", "sto trzynaście, osiemset czterdzieści dwa,"),
        ("pl", "Hydraulik Marek, można dzwonić do 21.", "do dwudziestej pierwszej."),
        ("pl", "Odbiór paczki od 8,70 zł", "od 8,70"),
        ("pl", "Trasa: 2 godz. 20 min i jesteś", "dwie godziny dwadzieścia minut i"),
        ("pl", "Jazda trwa ok. 1 godz. 8 min.", "jednej godziny ośmiu minut."),
        ("pl", "Hotel ***, 310 zł", "Hotel trzygwiazdkowy,"),
        ("pl", "3/4 z 60 to 45", "z sześćdziesięciu to"),
        ("pl", "Obwód: 2 · (7 + 4) = 22", "razy (siedem plus cztery)"),
        ("pl", "nie ma jeszcze 12.", "dwunastej."),
        ("pl", "Opony 205/55 R16, tanio", "R szesnaście,"),
        ("pl", "22 mb listwy", "22 metry bieżące"),
        ("pl", "W dniach 7.07–18.07 zamknięte", "7 lipca do 18 lipca"),
        ("cs", "Hotel Angelina06.05 - 13.05.2017, 8 dní", "Angelina 6. května"),
        ("de", "Urlaub vom 7.07.–18.07.2025", "7. Juli bis 18. Juli 2025"),
        ("en", "1/2 + 1/4 = 3/4", "one half plus one quarter equals three quarters"),
    ],
)
def test_ranges_marks_and_ways(code, text, part):
    assert part in Finder(Language(code)).prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("ru", "Проехали 1240 км за день", {"одну тысячу двести сорок километров"}),
        ("ru", "магнитудой 6,1 произошло", {"шесть целых одна десятая"}),
        ("pl", "Matura, rozszerzenie 54%", {"pięćdziesiąt cztery procent"}),
    ],
)
def test_counts_after_ways_and_labels(code, text, said):
    reader = Reader(Language(code))
    found = reader.finder.find(text)
    options = [(option, 0.1) for option in reader.language.options(*found[0].key)]
    assert {option for option, _ in reader._one_case(text, found, 0, options)} == said


def test_a_century_at_the_start_ends_no_sentence():
    finder = Finder(Language("pl"))
    assert not finder.find("W XIX w. Łódź była duża")[0].stop
    assert finder.find("Miasto powstało w XIX w. Potem rosło")[0].stop


def test_a_day_after_a_verb_of_going_is_no_count():
    reader = Reader(Language("ru"))
    text = "Он прошёл 17 октября"
    place = reader.finder.find(text)[0]
    assert reader._dated(text, place)
    assert not reader._dated("Он прошёл 17 километров", place)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "Wracam w pon. Odstawić to", "poniedziałek. Odstawić"),
        ("pl", "Czekam w sali 207. Potem idę", "siedem. Potem"),
        ("uk", "Додай 1 ч. л. Потім чекай", "ложку. Потім"),
        ("uk", "Хліб, сіль та ін. Потім їдемо", "інші. Потім"),
        ("ru", "Живёт 20 тыс. Потом больше", "тысяч. Потом"),
        ("de", "Offen von Mo.-Fr. Danach zu", "Freitag. Danach"),
        ("de", "Offen bis 29.6. Danach zu", "Juni. Danach"),
        ("pl", "Dziś jest ich 15 tys. Miasto rośnie", ". Miasto"),
        ("cs", "Přišlo jich 15 tis. Město roste", "tisíc. Město"),
        # A name, a noun and a street go on.
        ("de", "Offen für Fr. Müller", "Müller"),
        ("pl", "Mieszka tu 5 tys. Polaków", "tysiącami Polaków"),
        ("fr", "Bureau au 12 av. Victor Hugo", "avenue Victor"),
        ("ru", "Дом 77, ул. Мира", "улица Мира"),
        ("pl", "1. W Polsce", "W Polsce"),
        ("cs", "Stálo to 15 tis. Kč celkem", "tisíc korun"),
    ],
)
def test_a_stop_that_ends_a_short_form_and_the_sentence_stays(code, text, said):
    assert said in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Wyszli o godz. 6.30.", "o godzinie szóstej trzydzieści."),
        ("Autobus o godz. 20.15 i 22.30.", "dwudziestej piętnaście i dwudziestej drugiej trzydzieści."),
        ("Zdążymy przed godz. 7.15.", "przed godziną siódmą piętnaście."),
        ("Przyjdź przed godz. 7", "przed godziną siódmą"),
        ("Czekam między godz. 7 a 8", "między godziną siódmą a ósmą"),
        ("Wrócę po godz. 17", "po godzinie siedemnastej"),
    ],
)
def test_polish_hours_take_the_case_of_the_preposition(text, said):
    assert said in Reader(Language("pl")).read(text)
