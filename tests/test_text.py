import pytest
import torch

from mimvox_normalizer.language import LANGUAGES, Language
from mimvox_normalizer.model import Normalizer, Size, load, save
from mimvox_normalizer.pack import Letters
from mimvox_normalizer.score import check, examples
from mimvox_normalizer.shapes import Shapes
from mimvox_normalizer.text import Finder, Reader, parts

ALPHABET = sorted(set("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя' 0123456789.,:-"))
NO_MODEL = [folder.name for folder in sorted(LANGUAGES.iterdir()) if not Language(folder.name).needs_model]


@pytest.fixture(scope="module")
def finder(uk):
    return Finder(uk)


@pytest.mark.parametrize(
    ("text", "keys"),
    [
        ("Це коштує 250 грн.", [(250, "", "x-hryvnia", "")]),
        ("Ціна $5 за штуку", [(5, "", "x-dollar", "")]),
        ("Відстань 12,5 км", [(12, "5", "length-kilometer", "")]),
        ("Населення 1.500 людей", [(1500, "", "", "#")]),
        ("Населення 12 345 людей", [(12345, "", "", "#")]),
        # The number of "2,5 млн" is bent by the sentence; "мільйона гривень" has one form.
        ("Бюджет на 2,5 млн грн", [(2, "5", "", ""), None]),
        # The sign and the case stay: the million is not a decimal of its own.
        ("собрал $7,7 млн на проект", [(7700000, "", "x-dollar", "")]),
        ("Около 1,5 млн. человек", [(1, "5", "", ""), None]),
        ("О 14:30 почнемо", [(14, "", "", ""), (30, "", "", "")]),
        ("На 5-му поверсі", [(5, "", "", "му")]),
        ("У XXI столітті", [(21, "", "", "o")]),
        ("На вул. Садовій", [("w", "вулиця")]),
    ],
)
def test_places(finder, text, keys):
    assert [place.key for place in finder.find(finder.prepare(text))] == keys


def test_dates_and_phrases(finder):
    assert finder.prepare("Підписано 25.12.2023.").startswith("Підписано 25 грудня 2023 ")
    assert finder.prepare("Будинок № 5") == "Будинок номер 5"


def test_model_is_the_same_after_saving(tmp_path, uk):
    torch.manual_seed(0)
    model = Normalizer(Size(len(ALPHABET) + 2, width=32, layers=1, heads=2, option_width=16)).eval()
    save(model, ALPHABET, tmp_path / "normox.safetensors")
    again, letters = load(tmp_path / "normox.safetensors")
    text = "Було 5 людей о 9:05, -3 градуси, 007 і 3.5.1."
    one, two = (Reader(uk, m, Letters(ALPHABET)).read(text) for m in (model, again))
    assert letters == ALPHABET
    assert one == two
    assert not any(c.isdigit() for c in one)
    assert "мінус" in one
    assert "нуль нуль сім" in one


def test_test_sentences(tmp_path, uk):
    path = tmp_path / "test.txt"
    path.write_text("# count\nБуло {5|п'ять|п'ятеро} людей.\n", "utf-8")
    assert examples(path)[0].right == ["Було п'ять людей.", "Було п'ятеро людей."]
    result = check(lambda _: "було П'ЯТЕРО людей", path, uk.plain)
    assert (result.right, result.total, result.kinds) == (1, 1, {"count": [1, 1]})


@pytest.mark.parametrize("code", [code for code in NO_MODEL if code != "id"])
def test_every_sentence_is_right_without_a_model(code):
    language = Language(code)
    result = check(Reader(language).read, LANGUAGES / code / "test.txt", language.plain)
    assert [sentence["said"] for sentence in result.sentences if not sentence["good"]] == []


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("zh", "0755-28311164", "零七五五，二八三一一一六四"),
        ("zh", "他住在1-24-7。", "他住在一杠二十四杠七。"),
        ("zh", "来了2014人，2014世界杯", "来了两千零一十四人，二零一四世界杯"),
        ("zh", "1月1日-3日，第1、2名", "一月一日到三日，第一、二名"),
        ("zh", "https://a.com/5x10", "https://a.com/5x10"),
        ("ja", "7月9日 (土)〜8月28日", "七月九日 (土)から八月二十八日"),
        ("ja", "美しが丘2-19-6", "美しが丘二の十九の六"),
        ("ko", "20대 여성, 차 3대가, 4대 보험", "이십대 여성, 차 세 대가, 사대 보험"),
        ("ko", "지급결제 3개, 제3장, 종이 3장", "지급결제 세 개, 제삼장, 종이 세 장"),
        ("ko", "오전 11시~오후 11시에", "오전 열한 시에서 오후 열한 시에"),
        ("ko", "월암길 75-6", "월암길 칠십오 다시 육"),
        ("hi", "+91 70170 85440", "प्लस नौ एक, सात शून्य एक सात शून्य, आठ पाँच चार चार शून्य"),
        ("hi", "₹2.5 लाख करोड़", "दो दशमलव पाँच लाख करोड़ रुपये"),
        ("hi", "Class 12th", "Class बारहवीं"),
    ],
)
def test_numbers_of_asian_languages(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("zh", "周2美国，初2下午，共 2 个，2km", "周二美国，初二下午，共两个，两公里"),
        ("zh", "第1976章，民国78年，1976年", "第一千九百七十六章，民国七十八年，一九七六年"),
        ("zh", "RNG3周年，A4纸，7808.cn", "RNG三周年，A四纸，7808.cn"),
        ("zh", "从14-15赛季到18-19赛季", "从一四一五赛季到一八一九赛季"),
        ("zh", "电话24226963，电话费1500", "电话二四二二六九六三，电话费一千五百"),
        ("zh", "WS/T 79-2011，GDP6.5%", "WS/T 七十九杠二零一一，GDP百分之六点五"),
        ("zh", "10mg/d，100公里/小时", "十毫克每天，一百公里每小时"),
        ("zh", "的-1级别，3分-5分", "的负一级别，三分到五分"),
        ("zh", "9·11事件，6/17 出发，约1/3", "九一一事件，六月十七日 出发，约三分之一"),
        (
            "ja",
            "10/14発売、約1/199、東京7/8, 札幌7/15",
            "十月十四日発売、約百九十九分の一、東京七月八日, 札幌七月十五日",
        ),
        ("ja", "23.09.04、H30年、半年～3年", "二十三年九月四日、平成三十年、半年から三年"),
        ("ja", "No.1ヒーロー、2ショット、30dB", "ナンバーワンヒーロー、ツーショット、三十デシベル"),
        ("ja", "6月30日 0:00～9月15日 23:59", "六月三十日 零時から九月十五日 二十三時五十九分"),
        ("ja", "3 損害賠償、5 匹、F1日本", "三 損害賠償、五匹、F1日本"),
        ("ko", "2그룹 모두, 3권 분립, 2집", "두 그룹 모두, 삼권 분립, 이집"),
        ("ko", "마 26:6-13, 오후 3:16", "마 이십육장 육절에서 십삼절, 오후 세 시 십육분"),
        ("ko", "문의 (398-5209), 1588-1234", "문의 (삼구팔, 오이공구), 일오팔팔, 일이삼사"),
        ("ko", "20·30대, 1대1 채팅, 5·18", "이십·삼십대, 일대일 채팅, 오일팔"),
        ("ko", "10∼12월, 했다.3차, 25.1%P", "시월에서 십이월, 했다.삼차, 이십오 점 일 퍼센트포인트"),
        ("ko", "9.8(일), 05/31/2019, 2019.10", "구월 팔일(일), 이천십구년 오월 삼십일일, 이천십구년 시월"),
        ("ko", "예인선 4대, 개선 3대 과제", "예인선 네 대, 개선 삼대 과제"),
        ("hi", "डॉ0 अहमद, सी० एम० ओ०", "डॉक्टर अहमद, सी॰ एम॰ ओ॰"),
        ("hi", "Dec 10,2021, 12:14 PM", "दस दिसंबर दो हज़ार इक्कीस, दोपहर बारह बजकर चौदह मिनट"),
        ("hi", "900-1000 रुपये, -4 अधिकारी", "नौ सौ से एक हज़ार रुपये, - चार अधिकारी"),
        ("hi", "केस १९/२००८, टी20, 12 जनवरी,2016", "केस उन्नीस बटा दो हज़ार आठ, टी ट्वेंटी, बारह जनवरी, दो हज़ार सोलह"),
        ("hi", "40,64,81,493", "चालीस करोड़ चौंसठ लाख इक्यासी हज़ार चार सौ तिरानवे"),
        ("hi", "@Moh38157375 ने", "@Moh38157375 ने"),
        ("zh", "第III章，第V36号，第XX章，路易XIV", "第三章，第V36号，第XX章，路易XIV"),
        ("ja", "第II部、FINAL FANTASY XV", "第二部、FINAL FANTASY XV"),
        ("ko", "제III장, 경제I면, 디아블로IV", "제삼장, 경제I면, 디아블로IV"),
        ("hi", "अध्याय III, कक्षा I से V", "अध्याय तीन, कक्षा एक से पाँच"),
        ("hi", "100 करोड़, शाम 5.20 बजे हुआ", "सौ करोड़, शाम पाँच बजकर बीस मिनट पर हुआ"),
        ("zh", "ICP备15000193号-2，1号-3号", "ICP备一五零零零一九三号杠二，一号到三号"),
        (
            "zh",
            "16:9的比例，7:30 pm，ISO 14971:2019",
            "十六比九的比例，晚上七点三十分，ISO 一万四千九百七十一，二零一九",
        ),
        ("ja", "2014/04/01-2017/03/31、12.000円", "二千十四年四月一日から二千十七年三月三十一日、一万二千円"),
        ("ja", "43km/hで、時速43km/h", "時速四十三キロで、時速四十三キロメートル"),
        ("ko", "2~30명, 1~28번까지, 10~20개", "이삼십명, 일에서 이십팔번까지, 열 개에서 스무 개"),
        ("ko", "4세트 초반, 3세트 구매, 83학번", "사세트 초반, 세 세트 구매, 팔삼학번"),
        ("zh", "截面不小于25mm2的线，完成816jia省", "截面不小于25mm2的线，完成816jia省"),
        ("zh", "买了365bet网站", "买了三六五bet网站"),
    ],
)
def test_numbers_found_in_real_asian_text(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize("code", ["cs", "de", "en", "fr", "uk", *NO_MODEL])
@pytest.mark.parametrize("number", ["9" * 5000, "1" + ".234" * 1500, "1" + ",234" * 1500, "1" + " 234" * 1500])
def test_a_giant_number_does_not_stop_the_reader(code, number):
    said = Reader(Language(code)).read(f"5 {number} % – {number}/7, 8.")
    assert not said.endswith("8.")


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("cs", "Tom & Jerry", "Tom a Jerry"),
        ("de", "Beim Anbieter 1&1", "Beim Anbieter eins und eins"),
        ("en", "Q&A with Foo & Co.", "Q and A with Foo and Co."),
        ("es", "padres & hijos, frío & hielo", "padres e hijos, frío y hielo"),
        ("fr", "Golf&Spa", "Golf et Spa"),
        ("hi", "चाय & नाश्ता, H&M", "चाय और नाश्ता, H एंड M"),
        ("id", "Tom & Jerry", "Tom dan Jerry"),
        ("it", "Sale&Pepe, Anna & Elena", "Sale e Pepe, Anna ed Elena"),
        ("ja", "Q&A、トム＆ジェリー", "QアンドA、トムアンドジェリー"),
        ("ko", "Q&A, 커피 & 디저트", "Q앤A, 커피 앤 디저트"),
        ("pl", "Dolce & Gabbana", "Dolce i Gabbana"),
        ("pt", "Frost&Sullivan", "Frost e Sullivan"),
        ("ru", "Том & Джерри, H&M", "Том и Джерри, H энд M"),
        ("tr", "Tom & Jerry", "Tom ve Jerry"),
        ("uk", "Том & Джеррі, H&M", "Том і Джеррі, H енд M"),
        ("zh", "汤姆&杰瑞", "汤姆和杰瑞"),
    ],
)
def test_every_language_says_the_ampersand(code, text, said):
    assert Reader(Language(code)).read(text) == said


def test_there_is_a_word_for_the_ampersand_in_every_language():
    for folder in LANGUAGES.iterdir():
        assert any(what.match("") for what, _ in Language(folder.name).ampersand), folder.name


@pytest.mark.parametrize("code", ["en", "ja"])
@pytest.mark.parametrize(
    "text",
    ["https://a.com/?a=b&c=d", "?a=b&c=d", "a&nbsp;b", "a &ldquo b", "a &#x2026; b", "a && b", "a &", "a &, b"],
)
def test_an_ampersand_of_a_link_or_a_code_stays(code, text):
    assert Finder(Language(code)).prepare(text) == text


def test_ampersand_of_a_web_page():
    assert Finder(Language("en")).prepare('Tom &amp; Jerry (& "friends")') == 'Tom and Jerry (and "friends")'


def test_hour_with_a_zero_is_a_number(uk):
    found = Finder(uk).find("Початок о 09:30.")
    assert [place.key for place in found] == [(9, "", "", ""), (30, "", "", "")]


def test_score_is_two_plain_numbers(uk):
    found = Finder(uk).find("Рахунок 3:1, початок о 9:15.")
    assert [(place.key, place.said) for place in found[:2]] == [(None, "три"), (None, " один")]
    assert [place.key and place.key[0] for place in found[2:]] == [9, 15]


@pytest.mark.parametrize(
    ("code", "text", "hour", "said"),
    [
        ("cs", "Sejdeme se v 9:30.", "devět", "devět třicet."),
        ("cs", "Přijdu ve 2:15.", "dvě", "dvě patnáct."),
    ],
)
def test_counted_clock_hour_is_said_by_the_code(code, text, hour, said):
    found = Finder(Language(code)).find(text)
    assert [(place.key, place.said) for place in found[:1]] == [(None, hour)]
    assert Reader(Language(code)).read(text).endswith(said)


@pytest.mark.parametrize(
    ("code", "text", "key"),
    [
        ("cs", "Skončil na 3. místě.", (3, "", "", "o")),
        ("de", "Am 3. Oktober.", (3, "", "", ".")),
        ("de", "Die Stadt hat 50.000 Einwohner.", (50000, "", "", "")),
        ("cs", "Hrad je z XIV. století.", (14, "", "", "o")),
    ],
)
def test_numbers_of_languages_with_a_full_stop(code, text, key):
    language = Language(code)
    finder = Finder(language)
    assert [place.key for place in finder.find(finder.prepare(text))] == [key]


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("fr", "Il est 9h30.", "neuf heures trente"),
        ("it", "Aperto alle 9.30.", "nove e trenta"),
        ("es", "Empieza a las 9:30.", "nueve treinta"),
        ("fr", "Ça coûte 3,50 €.", "trois euros cinquante"),
        ("pt", "Custa R$ 12,50.", "doze reais e cinquenta centavos"),
        ("pt", "Custa R$ 3 milhões.", "três milhões de reais"),
        ("es", "Cuesta 3 millones de €.", "tres millones de euros"),
        ("fr", "La ville a 1 000 000 habitants.", "un million d'"),
        ("es", "Es del siglo XXI.", "veintiuno"),
        ("it", "Nel secolo XXI.", "ventunesimo"),
        ("fr", "Louis XIV est mort.", "quatorze"),
    ],
)
def test_numbers_with_one_reading_are_said_by_the_code(code, text, said):
    finder = Finder(Language(code))
    assert [(place.key, place.said) for place in finder.find(finder.prepare(text))] == [(None, said)]


@pytest.mark.parametrize(
    ("code", "text", "key"),
    [
        ("fr", "Au XVIIe siècle.", (17, "", "", "e")),
        ("fr", "Le 1er mai.", (1, "", "", "er")),
        ("es", "La 2.ª edición.", (2, "", "", ".ª")),
        ("pt", "A 2ª edição.", (2, "", "", "ª")),
        ("ru", "В 2019 г. он уехал.", (2019, "", "duration-year", "")),
        ("ru", "Вес до 5 г.", (5, "", "mass-gram", "")),
        ("de", "Seit 2 J fährt er.", (2, "", "duration-year", "")),
    ],
)
def test_endings_and_units_of_the_new_languages(code, text, key):
    finder = Finder(Language(code))
    assert [place.key for place in finder.find(finder.prepare(text))] == [key]


@pytest.mark.parametrize(
    ("text", "keys"),
    [
        ("До II мировой войны.", [(2, "", "", "o")]),
        ("Это был Петр I.", [(1, "", "", "o")]),
        ("Новый iPhone X и I am.", []),
        ("Цирк на пр-т Вернадского.", [("w", "проспект")]),
    ],
)
def test_roman_numbers_and_short_words_in_russian(text, keys):
    assert [place.key for place in Finder(Language("ru")).find(text)] == keys


@pytest.mark.parametrize(
    ("text", "keys"),
    [
        ("Vers midi, il part.", []),
        ("La route des Indes est longue.", []),
        ("François Ier a fait construire ce château.", [(1, "", "", "er")]),
        ("La IIe République.", [(2, "", "", "e")]),
        ("L'article 10-A du code.", [(10, "", "", "")]),
        ("Les 3-quarts du travail.", [(3, "", "", "")]),
    ],
)
def test_french_words_that_look_like_roman_numbers(text, keys):
    found = Finder(Language("fr")).find(text)
    assert [place.key for place in found] == keys
    assert all(text[place.end - 1] != "-" for place in found)


def test_second_that_is_a_misread_pronoun():
    finder = Finder(Language("fr"))
    assert finder.prepare("II est tard. II a faim.") == "Il est tard. Il a faim."
    assert finder.prepare("Jean-Paul II est mort.") == "Jean-Paul II est mort."


@pytest.mark.parametrize(
    ("text", "keys"),
    [
        ("Il 3° e il quarto rullo.", [(3, "", "", "°")]),
        ("Bottas è 9°.", [(9, "", "", "°")]),
        ("Il 25° anniversario.", [(25, "", "", "°")]),
        ("In forno a 180° per mezz'ora.", [(180, "", "angle-degree", "")]),
        ("Ci sono 30°.", [(30, "", "angle-degree", "")]),
    ],
)
def test_italian_degree_sign_is_an_ordinal_or_a_temperature(text, keys):
    assert [place.key for place in Finder(Language("it")).find(text)] == keys


def test_round_number_after_a_month_may_count():
    assert Finder(Language("ru")).find("В мае 2000 рублей хватало.")[0].key == (2000, "", "", "")
    assert Finder(Language("ru")).find("В мае 2000 года было тепло.")[0].said == "двухтысячного"


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Он родился 5 мая 1985 г. в Москве.", "тысяча девятьсот восемьдесят пятого года"),
        ("Летом 1986 они уехали.", "тысяча девятьсот восемьдесят шестого"),
        ("В мае 2014 года всё началось.", "две тысячи четырнадцатого"),
    ],
)
def test_year_after_a_month_is_a_genitive_in_russian(text, said):
    assert Finder(Language("ru")).find(text)[-1].said == said


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("uk", "Працює 24/7", "Працює двадцять чотири сім"),
        ("uk", "Додайте 1/2 склянки", "Додайте пів склянки"),
        ("uk", "Дивись https://example.com/5?x=10", "Дивись https://example.com/5?x=10"),
        ("uk", "Пиши на me5@example.com", "Пиши на me5@example.com"),
        ("uk", "Фільм у 3D", "Фільм у три ді"),
        ("pl", "Dom ma 55m2 i 40okien", "Dom ma pięćdziesiąt pięć metrów kwadratowych i czterdzieści okien"),
        ("de", "Das 40jährige Haus", "Das vierzigjährige Haus"),
        ("de", "Es war 12:30:15 Uhr", "Es war zwölf dreißig fünfzehn Uhr"),
        ("id", "Anak ke-2 dari 3 bersaudara", "Anak kedua dari tiga bersaudara"),
        ("id", "Ada 2.000.000.000 orang", "Ada dua miliar orang"),
        (
            "id",
            "Telepon 0812 3456 7890",
            "Telepon nol delapan satu dua, tiga empat lima enam, tujuh delapan sembilan nol",
        ),
        ("id", "Acara yang VIII untuk pihak III", "Acara yang kedelapan untuk pihak ketiga"),
        ("id", "Rapat pukul 08.00-17.00", "Rapat pukul delapan sampai tujuh belas"),
        ("en", "The war of 1914-1918", "The war of nineteen fourteen to nineteen eighteen"),
        ("en", "Henry ruled from 1509 to 1547", "Henry ruled from fifteen oh-nine to fifteen forty-seven"),
        ("en", "Between 1939 and 1945", "Between nineteen thirty-nine and nineteen forty-five"),
        ("en", "It takes 5 mins.", "It takes five minutes."),
        ("en", "It grew 0.2%-0.35%.", "It grew zero point two percent to zero point three five percent."),
        ("en", "It takes 2.5-10 hours.", "It takes two point five to ten hours."),
        ("pt", "Preço R$222.51 / Peça", "Preço duzentos e vinte e dois reais e cinquenta e um centavos / Peça"),
        ("tr", "Yaklaşık 7.5 yıldır cezaevinde.", "Yaklaşık yedi virgül beş yıldır cezaevinde."),
        ("tr", "Android 5.0 ve sonrası.", "Android beş nokta sıfır ve sonrası."),
        ("tr", "Bilgisayarda yeni Ubuntu 6.2 kurulu.", "Bilgisayarda yeni Ubuntu altı nokta iki kurulu."),
        ("en", "It grew 10%-15%.", "It grew ten percent to fifteen percent."),
        ("de", "Es waren 10%-15%.", "Es waren zehn Prozent bis fünfzehn Prozent."),
        ("id", "Suhu 25°C-30°C.", "Suhu dua puluh lima derajat Celsius sampai tiga puluh derajat Celsius."),
        ("en", "We met on May 5, 2014", "We met on May fifth, twenty fourteen"),
        ("tr", "1990'da 5 km'de durdu", "Bin dokuz yüz doksanda beş kilometrede durdu"),
    ],
)
def test_first_option_without_a_model(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "prepared"),
    [
        ("uk", "Минуло 5½ години", "Минуло 5 з половиною години"),
        ("uk", "Адреса 192.168.0.1", "Адреса 192, 168 0 1"),
        (
            "uk",
            "Дзвоніть +380 44 123-45-67",
            "Дзвоніть плюс триста вісімдесят, сорок чотири, сто двадцять три, сорок п'ять, шістдесят сім",
        ),
        ("uk", "У 90х роках, 5ти людям", "У 90-х роках, 5-ти людям"),
        ("cs", "Přišel 3.5. ráno", "Přišel 3. května ráno"),
        ("cs", "Přišel 3.5. Potom odešel", "Přišel 3. května. Potom odešel"),
        ("pl", "Od 2016r. w Łodzi, 3.10.2014 r. Potem", "Od 2016 roku w Łodzi, 3 października 2014 roku. Potem"),
        ("de", "Seit 1.7. Pflege", "Seit 1. Juli Pflege"),
        ("de", "Am 2024-05-03 kam er", "Am 3. Mai 2024 kam er"),
    ],
)
def test_other_ways_to_write_a_number(code, text, prepared):
    assert Finder(Language(code)).prepare(text) == prepared


def test_thousands_with_commas_and_a_stop_after_decimals():
    assert [p.key for p in Finder(Language("uk")).find("Це 1,000,000 доларів")] == [(1000000, "", "", "")]
    (place,) = Finder(Language("cs")).find("Je to 5,5. Potom přišel")
    assert (place.end, place.key) == (9, (5, "5", "", ""))


def test_a_long_text_is_read_in_parts_of_whole_sentences():
    text = "Das ist ein Satz mit 5 Wörtern. " * 40
    found = parts(text)
    assert "".join(text[a:b] for a, b in found) == text
    assert all(b - a <= 320 and text[a:b].endswith(". ") for a, b in found)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("en", "The iPhone 6s is old.", "The iPhone six s is old."),
        ("en", "It took 6s.", "It took six seconds."),
        ("en", "Apartment 5c", "Apartment five c"),
        ("cs", "Síť 5G", "Síť pět gé"),
        ("cs", "iPhonu 5c", "iPhonu pět cé"),
        ("de", "Ein Video in 4K, iPhone 5s, 6s", "Ein Video in vier K, iPhone fünf s, sechs s"),
        ("it", "Il Pixel 3a, la 3a volta", "Il Pixel tre a, la terza volta"),
        ("es", "El iPhone 6s a 180o C", "El iPhone seis s a ciento ochenta grados Celsius"),
        ("pt", "O 2o dia, minha 2a vez", "O segundo dia, minha segunda vez"),
        ("ru", "У айфона 6s", "У айфона шесть s"),
        ("uk", "Будинок 5а, 9В клас", "Будинок п'ять а, дев'ять В клас"),
        ("ja", "60s、iPhone 6s", "六十秒、iPhone 六s"),
        ("ko", "아이폰6s", "아이폰육s"),
    ],
)
def test_a_letter_after_a_number_is_not_always_a_unit(code, text, said):
    assert Reader(Language(code)).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "units"),
    [
        ("cs", "V roce 2017 s rodinou", []),
        ("cs", "Za 12 s a 5 s.", ["duration-second"] * 2),
        ("pl", "Mamy sieć 5 G dziś", [""]),
        ("cs", "Roku 2015 V. Klaus a 230 V", ["electric-volt"]),
        ("pl", "Euro 2016 w sieci", [""]),
        ("pl", "Na początku XX w. i w XIX w powstał", ["duration-century"] * 2),
        ("uk", "У 2017 В Україні", [""]),
    ],
)
def test_a_short_word_after_a_number_is_not_a_unit(code, text, units):
    found = Finder(Language(code)).find(text)
    assert [place.key[2] for place in found if place.key and place.key[0] != "w"] == units


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("ru", "Завтра будет 31 августа.", "тридцать первое"),
        ("ru", "Послезавтра будет 5 мая 2020 года.", "пятое"),
        ("ru", "Завтра будет 31 августа проведён концерт.", ""),
        ("ru", "Встреча будет 31 августа.", ""),
        ("uk", "Вчора було 14 жовтня.", "чотирнадцяте"),
        ("uk", "Завтра вже 1 вересня, друзі", "перше"),
    ],
)
def test_day_that_tomorrow_is(code, text, said):
    assert Finder(Language(code)).find(text)[0].said == said


@pytest.mark.parametrize(
    ("text", "numbers"),
    [
        ("I poszedł do domu. I część z nich też.", 0),
        ("Tom I Jerry, Karol I Anna", 0),
        ("NIEDZIELE I ŚWIĘTA", 0),
        ("Port I/O, klasy I–III", 0),
        ("But I think so", 0),
        ("I wojna światowa, I miejsce", 2),
        ("Po I wojnie, w I połowie roku, I LO", 3),
        ("I, II i III etap", 3),
        ("Część I, liga I i II", 3),
    ],
)
def test_lone_roman_one_in_polish(text, numbers):
    assert len(Finder(Language("pl")).find(text)) == numbers


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Jan Paweł I był papieżem", "pierwszy"),
        ("Za Mieszka I", "pierwszego"),
        ("O Janie Pawle I", "pierwszym"),
        ("Za Elżbiety I", "pierwszej"),
    ],
)
def test_polish_name_of_a_ruler_gives_the_case(text, said):
    assert Finder(Language("pl")).find(text)[0].said == said


@pytest.mark.parametrize("year", ["1801", "1866", "1982", "1995", "2019"])
@pytest.mark.parametrize(
    "text",
    [
        "It happened in {}.",
        "He died {}.",
        "The {} election was close.",
        "The {} Olympics opened.",
        "Her {} memoir became a bestseller.",
        "The story of Triestina {} is long.",
        "Her first book ({}) sold well.",
        "{} was a good year.",
        "A {}-built house",
    ],
)
def test_four_digits_are_a_year_in_english(text, year):
    language = Language("en")
    said = language.say(language.year_table, int(year))
    read = Reader(language).read(text.format(year))
    assert read.lower() == text.format(said).lower()


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("1250 people came", "One thousand two hundred fifty people came"),
        ("In 1995, 1995 people", "In nineteen ninety-five, one thousand nine hundred ninety-five people"),
        ("a crowd of 1990 soldiers", "a crowd of one thousand nine hundred ninety soldiers"),
        ("It weighs 1830 kg", "It weighs one thousand eight hundred thirty kilograms"),
        ("the 1650 meter race", "the one thousand six hundred fifty meter race"),
        ("1250 new jobs", "One thousand two hundred fifty new jobs"),
        (
            "between 1250 and 1850 calories",
            "between one thousand two hundred fifty and one thousand eight hundred fifty calories",
        ),
        ("the 1984 elections", "the nineteen eighty-four elections"),
        ("Compared to 2019 levels", "Compared to twenty nineteen levels"),
        ("our 2024 accounting books", "our twenty twenty-four accounting books"),
        ("May 2016If", "May twenty sixteen If"),
    ],
)
def test_four_digits_that_count_in_english(text, said):
    assert Reader(Language("en")).read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("It cost $5 Million.", "It cost five million dollars."),
        ("£20 MILLION", "Twenty million pounds"),
        ("$25.0 million", "Twenty-five million dollars"),
        ("at 10.30 am", "at ten thirty a.m"),
        ("at 5.30PM", "at five thirty p.m"),
        ("It is 2.5 a month", "It is two point five a month"),
    ],
)
def test_headlines_and_times_with_a_full_stop_in_english(text, said):
    assert Reader(Language("en")).read(text) == said


def test_a_section_is_read_number_by_number(uk):
    (place,) = Finder(uk).find("2.1. Вступ")
    assert place.key == (2, "1", "", "§")
    assert {"два один", "дві цілих одна десята"} <= set(uk.choices(place.key))
    assert uk.section(3, "05") == "три нуль п'ять"
    (place,) = Finder(uk).find("Це 2,1 рази більше.")
    assert "два один" not in uk.choices(place.key)


@pytest.mark.parametrize(("code", "digits"), [("uk", 12), ("ru", 12), ("pl", 10)])
def test_a_fraction_longer_than_the_tables(code, digits):
    said = Reader(Language(code)).read(f"3,{'1' * digits}")
    assert said in {f"3,{'1' * digits}", Reader(Language(code)).read(f"3,{'1' * 15}").rsplit(" ", 15 - digits)[0]}


def test_money_has_no_ordinals(uk):
    (place,) = Finder(uk).find("від 330 грн")
    assert "триста тридцятих гривень" not in uk.choices(place.key)
    assert "трьохсот тридцяти гривень" in uk.choices(place.key)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("The 2004–05 season", "The two thousand four oh five season"),
        ("the 2014-15 season", "the twenty fourteen fifteen season"),
        ("the 1998/99 season", "the nineteen ninety-eight ninety-nine season"),
        ("the 1999-00 season", "the nineteen ninety-nine two thousand season"),
        ("the war of 1914-18", "the war of nineteen fourteen to eighteen"),
    ],
)
def test_seasons_and_short_ranges_of_years_in_english(text, said):
    assert Reader(Language("en")).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "units"),
    [
        ("uk", "ч. 3 ст. 594 ЦК України", []),
        ("uk", "на початку 20 ст. були", ["duration-century"]),
        ("pl", "pkt 3. W latach", []),
        ("cs", "čl. 5. V letech", [""]),
        ("cs", "Měří napětí 230 V.", ["electric-volt"]),
    ],
)
def test_article_and_sentence_after_a_number_are_not_units(code, text, units):
    found = Finder(Language(code)).find(text)
    assert [place.key[2] for place in found if place.key and place.key[0] != "w"] == units


def test_full_stop_of_an_abbreviation_ends_no_sentence():
    assert Reader(Language("uk")).read("за ст. 5 закону. 5 людей") == "за статтею п'ятою закону. П'ята людей"


def test_years_of_a_list_share_their_case():
    places = Finder(Language("uk")).find("виборів 1976, 1980 та 1988 років")
    assert [place.said.split()[-1] for place in places] == ["шостого", "вісімдесятого", "восьмого"]
    assert Finder(Language("uk")).find("1500 та 2000 років тому")[0].key


@pytest.mark.parametrize(("text", "ending"), [("1222 спортсмени", "#"), ("У 1240 монголи", ""), ("1762 стала", "")])
def test_large_number_counts_the_next_word(text, ending):
    (place,) = Finder(Language("uk")).find(text)
    assert place.key[3] == ending
    assert (ending == "#") == all("друг" not in said for said in Language("uk").choices((1222, "", "", ending)))


def _share(language, key, best):
    """What a model could give: every option of a place with `best` first."""
    options = language.choices(key)
    return [(said, 0.9 if said == best else 0.1 / len(options)) for said in sorted(options, key=lambda s: s != best)]


@pytest.mark.parametrize(
    ("code", "text", "likes"),
    [
        # Chosen apart these would be "шесть двенадцати" and "три пяти".
        ("ru", "6-12 м/мин", ("шесть", "двенадцати метров")),
        ("ru", "детьми 3-5 лет", ("три", "пяти лет")),
        ("ru", "до 15-20 метров", ("пятнадцати", "двадцать метров")),
        ("pl", "w klasach 1-3", ("jeden", "trzech")),
        ("cs", "1-2 tablety", ("jednu", "dvou")),
    ],
)
def test_ends_of_a_range_agree(code, text, likes):
    language = Language(code)
    reader = Reader(language)
    text = reader.finder.prepare(text)
    found = reader.finder.find(text)
    keys = [place.key for place in found]
    lists = [_share(language, key, best) for key, best in zip(keys, likes, strict=True)]
    reader._agree(text, found, lists)
    one, two = (language.options(*key)[shares[0][0]] for key, shares in zip(keys, lists, strict=True))
    if language.range_case and not language.range_from:
        # Polish "jeden do trzech": the end after "do" is a genitive.
        assert any(language.tables[table][2] == language.range_case for table in two)
    else:
        assert one & two


def test_range_with_a_long_dash(uk):
    assert Reader(uk).read("10—20 відсотків") == Reader(uk).read("10-20 відсотків")


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pl", "na Boże Ciało 2021.", "dwa tysiące dwadzieścia jeden"),
        ("pl", "Opinie i oceny (0)", "zero"),
        ("pl", "3. Akceptacja różnic", "trzy."),
        ("pl", "Ostatnia rodzina 2016", "dwa tysiące szesnaście"),
        ("pl", "Cena: 130 zł", "sto trzydzieści złotych"),
        ("ru", 'студии "Квартал 95" Олены', "девяносто пять"),
        ("ru", "1) Диета", "один"),
        ("uk", "Mavic 2 Enterprise", "два"),
        ("cs", "Adobe Photoshop Elements 21", "dvacet jedna"),
    ],
)
def test_number_that_no_word_governs_has_one_reading(code, text, said):
    places = [
        p for p in Finder(Language(code)).find(Finder(Language(code)).prepare(text)) if not p.key or p.key[0] != "w"
    ]
    assert places[0].key is None
    assert places[0].said == said


@pytest.mark.parametrize(
    ("code", "text"),
    [
        ("pl", "w 2021 roku"),
        ("pl", "Do 100 g mąki"),
        ("pl", "8 sierpnia 2007"),
        ("pl", "Mam 2 psy"),
        ("ru", "до 95 лет"),
        ("uk", "з 95 років"),
        ("uk", "Травень 2017"),
        ("ru", "на 95 человек"),
        ("cs", "Tobey Maguire (1945)"),
        ("cs", "Je to 21. STOLETÍ"),
        # "ł", "ś", "č" and "ř" are no capitals; a first word is no name; a short line is the whole line.
        ("pl", "• 2 łyżki cukru"),
        ("pl", "• 1 łyżka"),
        ("cs", "2. řada"),
        ("cs", "4. čtvrtletí 2021"),
        ("pl", "Brakuje 50 zł"),
        ("uk", "Серед 15 Німців"),
        ("pl", "w Barwach 20 Pułku Ułanów"),
        ("ru", "Ученики 8 С класса"),
        ("pl", "2. Bundesligi. W 2015 roku"),
        ("cs", "Cena je tak vysoká, že přesáhne hranici 400."),
        # A bare year after a label or at the end of a sentence is a year, not a count.
        ("uk", "Рік випуску: 1999"),
        ("uk", "Видано: 2008"),
        ("ru", "Год выпуска: 1999"),
        ("pl", "Rok produkcji: 1999"),
        ("uk", "Він народився 1985."),
        # A year on a bullet line or after the name of an event is a year with a case; a part has its own case.
        ("uk", "- 1986: Joan Baez"),
        ("uk", "- 1975 Далі нікуди"),
        ("uk", "Чемпіонату Світу 2006, він"),
        ("pl", "Koniec części 1"),
        # A first word before a unit is no name.
        ("cs", "Oslavy 650 let Obce Stružinec"),
    ],
)
def test_governed_number_stays_with_the_model(code, text):
    finder = Finder(Language(code))
    places = [p for p in finder.find(finder.prepare(text)) if not p.key or p.key[0] != "w"]
    assert places[0].key


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # "5 PM", "5pm" and "5 p.m." are said the same way.
        ("en", "open at 5pm and 7:00 PM", "open at five p.m and seven p.m"),
        # A unit that was in the data but cut by the list of letters that are no units, and capital letters.
        ("it", "Uomo 75 ML e 30ML", "Uomo settantacinque millilitri e trenta millilitri"),
        ("pt", "59 Cm", "cinquenta e nove centímetros"),
        ("it", "55.19 MBytes", "cinquantacinque virgola diciannove megabyte"),
        ("es", "2250 usd", "dos mil doscientos cincuenta dólares"),
        ("de", "3Tb und 170qm", "drei Terabyte und einhundertsiebzig Quadratmeter"),
        ("fr", "56 $US", "cinquante-six dollars américains"),
        ("fr", "11 in", "onze pouces"),
        ("en", "~36kb", "about thirty-six kilobytes"),
        ("en", "14K Yellow Gold", "fourteen karat Yellow Gold"),
        # Money with a code before the number.
        ("pt", "INR 50 por dia", "cinquenta rupias por dia"),
        ("es", "8.03 Bs.", "ocho coma cero tres bolívares."),
        # "$" stays dollars however large the amount is, and the word of the money is not said twice.
        ("es", "los $160.000 de", "los ciento sesenta mil dólares de"),
        ("es", "de $3 millones", "de tres millones de dólares"),
        ("es", "de $20.000 pesos", "de veinte mil pesos"),
        ("es", "unos $30", "unos treinta dólares"),
        ("es", "CL$ 59.356", "cincuenta y nueve mil trescientos cincuenta y seis pesos chilenos"),
        # The words of money stand apart from the letters beside them.
        (
            "pt",
            "CapuccinoR$ 5,50R$ 6,50 no",
            "Capuccino cinco reais e cinquenta centavos seis reais e cinquenta centavos no",
        ),
        ("pt", "R$ 0,01Limoeiro", "um centavo Limoeiro"),
    ],
)
def test_units_and_money_that_were_not_read(code, text, said):
    assert Reader(Language(code)).read(text).casefold() == said.casefold()


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # Hindi: the spelling of writers, English words for lakhs, "k" and "cc", a stroke in a recipe.
        ("hi", "15 जून, 63 लोग, 95 और 99", "पंद्रह जून, तिरसठ लोग, पंचानवे और निन्यानवे"),
        ("hi", "10 Million, 2 Lakh, 5 crore, 3 billion", "दस मिलियन, दो लाख, पाँच करोड़, तीन बिलियन"),
        ("hi", "184k ऐप, 4K टीवी, 350cc बाइक", "एक सौ चौरासी हज़ार ऐप, चार K टीवी, तीन सौ पचास सीसी बाइक"),
        ("hi", "-1/2 छोटी चम्मच", "आधा छोटी चम्मच"),
        # Chinese: years without a word after them, a room, an emergency number, a name with digits, minutes.
        ("zh", "© 2022 www.a.com，2019台湾，2019美元", "© 二零二二 www.a.com，二零一九台湾，两千零一十九美元"),
        ("zh", "CopyRight 2003 - 2017 All Right", "CopyRight 二零零三到二零一七 All Right"),
        ("zh", "来到了3002年，连续工作1000年", "来到了三零零二年，连续工作一千年"),
        ("zh", "A栋1709室，在911呼叫，请拨打12306", "A栋一七零九室，在九一一呼叫，请拨打一二三零六"),
        ("zh", "订票网站（12306）", "订票网站（一二三零六）"),
        ("zh", "价格是12306元，酒店有300室", "价格是一万两千三百零六元，酒店有三百室"),
        ("zh", "工作2015年开始，他工作2015年了", "工作二零一五年开始，他工作两千零一十五年了"),
        ("zh", "365bet在线，2823AM，3Dmax，64K，25th", "三六五bet在线，二八二三AM，三Dmax，六十四K，25th"),
        ("zh", "上午10点06分，8点05分", "上午十点零六分，八点零五分"),
        ("zh", "2004.11—2004.12铁道部，最大生命+75", "二零零四年十一月到二零零四年十二月铁道部，最大生命加七十五"),
        # Japanese: a number in an English name, a plus, a house, the zero behind a point, seconds, two lines.
        ("ja", "2Dと5G、BB-8", "ツーディーとファイブジー、BB-エイト"),
        ("ja", "+3する、56.05€", "プラス三する、五十六点〇五ユーロ"),
        ("ja", "字惣慶1830-8、20:18:11.54", "字惣慶千八百三十の八、二十時十八分十一点五四秒"),
        ("ja", "玉31/32系統", "玉三十一、三十二系統"),
        # Korean: the police and the fire brigade, a school year, a chapter, a unit.
        ("ko", "119 구급대, 고2 아들, 64Kb", "일일구 구급대, 고이 아들, 육십사 킬로비트"),
        ("ko", "요한복음 17장, 종이 3장을, 사진 6장에 담았다", "요한복음 십칠장, 종이 세 장을, 사진 여섯 장에 담았다"),
        ("ko", "가격은 119달러, 112 신고", "가격은 백십구 달러, 일일이 신고"),
        # Turkish: a plus, a number with a zero and three digits, words glued to digits, a unit.
        ("tr", "lvl +3 ve +4", "lvl artı üç ve artı dört"),
        ("tr", "0.554 kg, Çocukları%30", "sıfır virgül beş yüz elli dört kilogram, Çocukları yüzde otuz"),
        ("tr", "Mart 2018den bu yana, 10 GBps", "Mart iki bin on sekizden bu yana, on gigabayt bölü saniye"),
        ("tr", "04:37Konya", "dört otuz yedi Konya"),
        # Indonesian: a version, a range with a space, a word glued to a number, a floor, a root.
        (
            "id",
            "versi 0.13.0, 2 -7 cm, 2in1",
            "versi nol titik tiga belas titik nol, dua sampai tujuh sentimeter, dua dalam satu",
        ),
        (
            "id",
            "Rp 35.000Tukang, Lt. 1, ke 9 kalinya",
            "tiga puluh lima ribu rupiah Tukang, lantai satu, kesembilan kalinya",
        ),
        (
            "id",
            "29 psi, 12 mtr, 18+, √2",
            "dua puluh sembilan pon per inci persegi, dua belas meter, delapan belas plus, akar dua",
        ),
    ],
)
def test_kinds_of_faults_found_in_real_web_lines_of_eight_languages(code, text, said):
    # The reader gives a capital letter to the first word of a text.
    assert Reader(Language(code)).read(text).lower() == said.lower()


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("de", "1x Frühstück", "einmal Frühstück"),
        ("de", "3x", "dreimal"),
        ("pt", "12x de 28,94", "doze vezes de vinte e oito vírgula noventa e quatro"),
        ("pt", "2x", "duas vezes"),
        ("es", "1x y 4x", "una vez y cuatro veces"),
        ("de", "E1 siegt 8:1 gg. A und 2:1", "E eins siegt acht zu eins gegen A und zwei zu eins"),
        ("de", "Zeit 4:28:59", "Zeit vier Stunden achtundzwanzig Minuten neunundfünfzig Sekunden"),
        ("de", "Er lief 1:11:35", "Er lief eine Stunde elf Minuten fünfunddreißig Sekunden"),
        ("de", "Zeit 2:01:09", "Zeit zwei Stunden eine Minute neun Sekunden"),
        ("de", "Um 12:30:15 geschah es", "Um zwölf Uhr dreißig Minuten fünfzehn Sekunden geschah es"),
        ("fr", "à 16:04:10.", "à seize heures quatre minutes dix secondes."),
        ("de", "Es war 12:30:15 Uhr", "Es war zwölf dreißig fünfzehn Uhr"),
        (
            "de",
            "279,8 Mrd. Euro und 1,3 Mio Follower",
            "zweihundertneunundsiebzig Komma acht Milliarden Euro und eins Komma drei Millionen Follower",
        ),
        ("de", "Gr. 46 von", "Größe sechsundvierzig von"),
        ("de", "100%ige Zufriedenheit", "einhundertprozentige Zufriedenheit"),
        ("de", "13,0 %vol.", "dreizehn Komma null Volumenprozent"),
        ("de", "2 x 65 VDC", "zwei mal fünfundsechzig Volt DC"),
        ("de", '13" Zoll', "dreizehn Zoll Zoll"),
        ("es", 'un televisor de 46",', "un televisor de cuarenta y seis pulgadas,"),
    ],
)
def test_times_ratios_and_signs_that_have_one_reading(code, text, said):
    assert Reader(Language(code)).read(text).casefold() == said.casefold()


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # A cue word is a whole word: "Zeitstempel", "Zeitung", "Timestamp", "range" and "Dobrý" are no cue.
        ("de", "Zeitstempel: 14:52:59", "vierzehn Uhr zweiundfünfzig Minuten"),
        ("de", "Die Zeitung meldet 14:52:59", "vierzehn Uhr zweiundfünfzig Minuten"),
        ("de", "Zeitpunkt 14:52:59 genau", "vierzehn Uhr zweiundfünfzig Minuten"),
        ("de", "Am Ziel um 14:52:59 Uhr", "vierzehn zweiundfünfzig neunundfünfzig Uhr"),
        ("en", "Timestamp 14:52:59", "fourteen fifty-two and fifty-nine seconds"),
        ("en", "The range 14:52:59 is wide", "fourteen fifty-two and fifty-nine seconds"),
        ("en", "Local time: 14:52:59", "fourteen fifty-two and fifty-nine seconds"),
        ("en", "Last run: 14:52:59", "fourteen fifty-two and fifty-nine seconds"),
        ("uk", "Часто о 14:52:59", "чотирнадцята годині п'ятдесят дві хвилини"),
        ("pl", "Długo czekał do 14:52:59", "czternasta pięćdziesiąt dwie minuty"),
        ("cs", "Dobrý den 14:52:59", "čtrnáct hodin padesát dva minut"),
        ("es", "el 5 de marzo 14:52:59", "catorce horas cincuenta y dos minutos"),
        ("fr", "Le temps 14:52:59", "quatorze heures cinquante-deux minutes"),
        ("pt", "Às 14:52:59 chegou", "catorze horas cinquenta e dois minutos"),
        # Words that say a duration: races, videos and the weak word "time" before an hour of one digit.
        ("de", "Bestzeit 2:05:30 beim Marathon", "zwei Stunden fünf Minuten dreißig Sekunden"),
        ("de", "Das Video dauert 0:03:25", "drei Minuten fünfundzwanzig Sekunden"),
        ("en", "Time 1:11:35", "one hour eleven minutes thirty-five seconds"),
        ("en", "He ran the marathon in 2:45:12", "two hours forty-five minutes twelve seconds"),
        ("en", "The video runtime is 0:03:25", "three minutes twenty-five seconds"),
        ("uk", "Час 1:11:35 на фініші", "одна година одинадцять хвилин тридцять п'ять секунд"),
        ("uk", "Відео тривалістю 0:03:25", "три хвилини двадцять п'ять секунд"),
        ("uk", "Він пробіг марафон за 3:05:12", "три години п'ять хвилин дванадцять секунд"),
        ("ru", "Забег 2:05:30 на марафоне", "два часа пять минут тридцать секунд"),
        ("ru", "Видео длится 0:03:25", "три минуты двадцать пять секунд"),
        ("pl", "Bieg ukończył w 2:59:01", "dwie godziny pięćdziesiąt dziewięć minut jedna sekunda"),
        ("pl", "Film trwa 0:03:25", "trzy minuty dwadzieścia pięć sekund"),
        ("cs", "Maraton v čase 3:01:09", "tři hodiny jedna minuta devět sekund"),
        ("es", "Su marca fue 2:05:30 en el maratón", "dos horas cinco minutos treinta segundos"),
        ("es", "El vídeo dura 0:03:25", "tres minutos veinticinco segundos"),
        ("fr", "Il a couru en 3:05:12", "trois heures cinq minutes douze secondes"),
        ("fr", "La vidéo dure 0:03:25", "trois minutes vingt-cinq secondes"),
        ("it", "Ha corso la maratona in 3:05:12", "tre ore cinque minuti dodici secondi"),
        ("it", "Il video dura 0:03:25", "tre minuti venticinque secondi"),
        ("pt", "Correu a maratona em 3:05:12", "três horas cinco minutos doze segundos"),
        ("pt", "O vídeo dura 0:03:25", "três minutos vinte e cinco segundos"),
        # 00:mm:ss beside a date is just after midnight, and keeps its hour.
        ("de", "2020-01-01 00:15:30 Start", "null Uhr fünfzehn Minuten dreißig Sekunden"),
        ("en", "2020-01-01 00:15:30 Start", "zero fifteen and thirty seconds"),
        ("ru", "2020-01-01 00:15:30 начало", "ноль часов пятнадцать минут тридцать секунд"),
        ("fr", "2020-01-01 00:15:30 début", "zéro heure quinze minutes trente secondes"),
        ("cs", "2020-01-01 00:15:30 start", "nula hodin patnáct minut třicet sekund"),
        ("pt", "2020-01-01 00:15:30 início", "zero hora quinze minutos trinta segundos"),
        # The seconds are joined with "and", and PM comes last.
        ("en", "It was 12:30:15 PM", "twelve thirty and fifteen seconds p.m"),
        ("en", "Meet at 9:05:10 AM", "nine oh five and ten seconds a.m"),
        # A lone hour is counted in Ukrainian, so hour and noun share a case; the date after it keeps its ordinal.
        ("uk", "14:52:59 02-06-2014", "Чотирнадцять годин п'ятдесят дві хвилини п'ятдесят дев'ять секунд,"),
        ("uk", "Оновлено 14:52:59", "Оновлено чотирнадцять годин п'ятдесят дві хвилини"),
        ("uk", "2020-01-01 00:15:30", "нуль годин п'ятнадцять хвилин тридцять секунд"),
        # A clock word right before the time, or AM and PM, make it a time of the day whatever words stand near.
        ("en", "Time: 9:05:10 AM", "nine oh five and ten seconds a.m"),
        ("en", "Our run began at 6:30:00 AM.", "six thirty a.m."),
        ("de", "Der Film läuft um 20:15:00.", "um zwanzig Uhr fünfzehn."),
        # Words said for a duration at the start of a sentence take its capital.
        ("de", "1:11:35 lief er.", "Eine Stunde elf Minuten"),
    ],
)
def test_hours_minutes_and_seconds_are_a_clock_unless_the_words_say_a_duration(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # Letters that stand right after the digits are a word of their own unless they grow together.
        ("de", "24auto.de und 40mehr", "vierundzwanzig auto.de und vierzig mehr"),
        ("de", "ein 40jähriger und 5fach", "ein vierzigjähriger und fünffach"),
        ("de", "30-Tage und der 30-Jährige", "dreißig-Tage und der dreißigJährige"),
        ("pt", "Garantia 07 Dias", "Garantia sete Dias"),
        ("pt", "das 09h com", "das nove horas com"),
    ],
)
def test_digits_and_letters_that_touch(code, text, said):
    assert Reader(Language(code)).read(text).casefold() == said.casefold()


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("es", "firmware 1.5.0 y", "firmware uno punto cinco punto cero y"),
        ("pt", "Android 2.3.4 ou", "Android dois ponto três ponto quatro ou"),
        ("en", "http://192.168.1.254", "http://one nine two dot one six eight dot one dot two five four"),
        ("pt", "o inquérito (70/2016) e", "o inquérito (setenta barra dois mil e dezesseis) e"),
        ("pt", "concurso 0001/2023 estarão", "concurso zero zero zero um barra dois mil e vinte e três estarão"),
        ("it", "n° 39/93", "numero trentanove barra novantatré"),
        ("es", "la Liga 1995/96", "la Liga mil novecientos noventa y cinco noventa y seis"),
        ("pt", "1/2 xícara e 1/2 dia", "meia xícara e um meio dia"),
        ("it", "1/2 giornata", "mezza giornata"),
        ("pt", "crianças de 7 + anos", "crianças de sete mais anos"),
        ("it", 'Eccezionale : 4.5 +".', 'Eccezionale : quattro punto cinque più".'),
        ("it", "(64′ Seddaiu)", "(sessantaquattresima minuto Seddaiu)"),
        ("fr", "Linda Tahir (34’), le", "Linda Tahir (trente-quatre minutes), le"),
        ("fr", "(§ 99)", "(paragraphe quatre-vingt-dix-neuf)"),
        ("en", "(Volume 1, §579)", "(Volume one, section five hundred seventy-nine)"),
        ("en", "1/6 Scale and 1/4th of", "one sixth Scale and one fourth of"),
        ("en", "21st/03/2016", "March twenty-first, twenty sixteen"),
        ("pt", "apenas R$ 29,90/mês", "apenas vinte e nove reais e noventa centavos por mês"),
        ("es", "los 60's y", "los sesenta y"),
    ],
)
def test_shapes_of_numbers_that_were_not_read(code, text, said):
    assert Reader(Language(code)).read(text).casefold() == said.casefold()


def test_money_per_month_keeps_its_amount():
    assert Shapes(Language("en")).signs("pay $20/mo. and 5 kg/day") == "pay $20 a month. and 5 kg a day"
    assert Shapes(Language("pt")).signs("R$ 29,90/mês") == "R$ 29,90 por mês"


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        # A quote that closes one opened before is no inch mark, a size is.
        ("es", 'el "club de los 28".', 'el "club de los veintiocho".'),
        ("it", 'il "club dei 28".', 'il "club dei ventotto".'),
        ("pt", 'o "clube dos 28".', 'o "clube dos vinte e oito".'),
        ("de", 'Er sagte "die 28". Dann', 'Er sagte "die achtundzwanzig". Dann'),
        ("de", 'Ein 17" Monitor', "Ein siebzehn Zoll Monitor"),
        ("es", 'un monitor de 17" nuevo', "un monitor de diecisiete pulgadas nuevo"),
        # The slash is said for a number of a file after "nº", not for scores, months or a ratio.
        ("en", "20/20 vision and 50/50", "Twenty twenty vision and fifty fifty"),
        ("de", "von 03/2002 bis 10/2007", "von März zweitausendzwei bis Oktober zweitausendsieben"),
        ("fr", "numéro 3/5", "numéro trois cinq"),
        ("es", "nº 70/2016 de la ley", "número setenta barra dos mil dieciséis de la ley"),
        # A telephone number with dots is no version.
        (
            "fr",
            "le 01.64.98.73.93",
            "le zéro un soixante-quatre quatre-vingt-dix-huit soixante-treize quatre-vingt-treize",
        ),
        ("it", "il 02 36.58.00.10", "il zero due trentasei cinquantotto zero zero dieci"),
        ("en", "version 3.5.1", "version three dot five dot one"),
        # "1/2" before a word in -a that is not feminine, a name before "1X", the euro with a capital letter.
        ("es", "1/2 mapa y 1/2 taza", "Un medio mapa y media taza"),
        ("pt", "1/2 mapa e 1/2 xícara", "Um meio mapa e meia xícara"),
        ("es", "1/2 copa, 1/2 sopa y 1/2 forma", "Media copa, media sopa y media forma"),
        ("pt", "1/2 copa e 1/2 cama", "Meia copa e meia cama"),
        # Money after the big word; a code of letters and digits has no "times"; a citation has no ratio.
        (
            "de",
            "4,2 Mrd. € und 1,3 Mio. $ und 3,5 Mio. EUR.",
            "Vier Komma zwei Milliarden Euro und eins Komma drei Millionen Dollar und drei Komma fünf Millionen Euro.",
        ),
        # A unit that is no money after the big word: the number is a count of it.
        (
            "de",
            "Fläche von 2,5 Mio. m² und 2,3 Mio. t",
            "Fläche von zwei Millionen fünfhunderttausend Quadratmeter und zwei Millionen dreihunderttausend Tonnen",
        ),
        ("pt", "Código 9884x-2x8x, fim", "Código nove mil oitocentos e oitenta e quatro x-dois x oito x, fim"),
        ("de", "Lancet 2013;75:1-7 zeigt", "Lancet zweitausenddreizehn;fünfundsiebzig:ein sieben zeigt"),
        ("it", "Alcatel 1X è", "Alcatel uno X è"),
        ("it", "ho letto 1x il libro", "ho letto una volta il libro"),
        ("fr", "35 €uro et 5 €uro", "Trente-cinq euros et cinq euros"),
        ("es", "Cuesta $5000", "Cuesta cinco mil dólares"),
    ],
)
def test_signs_that_have_one_reading(code, text, said):
    assert Reader(Language(code)).read(text) == said


def test_years_of_a_range_with_a_unit_are_ordinals(uk):
    reader = Reader(uk)
    text = reader.finder.prepare("реставрації 1992-2000 рр. церква")
    found = reader.finder.find(text)
    # The model likes the cardinals of both ends best.
    lists = [
        _share(uk, place.key, "одної тисячі дев'ятисот дев'яноста двох" if i == 0 else "двох тисяч років")
        for i, place in enumerate(found)
    ]
    reader._agree(text, found, lists)
    assert "двох тисяч" not in lists[1][0][0]
    assert "одної" not in lists[0][0][0]


def test_a_long_text_is_never_cut_inside_a_number():
    text = "Перше речення тут. " * 16 + "Чекай 5 хв. Потім їдемо. " + "Друге речення тут. " * 9
    start = text.index("5 хв.")
    whole = (start, start + len("5 хв. П"))
    assert any(whole[0] < end < whole[1] for _, end in parts(text))
    found = parts(text, [whole])
    assert not any(whole[0] < end < whole[1] for _, end in found)
    assert "".join(text[start:end] for start, end in found) == text
