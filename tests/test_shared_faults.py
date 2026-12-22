"""Faults that several languages shared, each with a near case that must stay as it was."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader

READERS: dict[str, Reader] = {}


def reader(code: str) -> Reader:
    if code not in READERS:
        READERS[code] = Reader(Language(code))
    return READERS[code]


def keys(code: str, text: str) -> list:
    finder = reader(code).finder
    return [place.key for place in finder.find(finder.prepare(text))]


@pytest.mark.parametrize(
    ("code", "text", "found"),
    [
        # A number glued after a full stop, a comma or "_" behind letters is read.
        ("en", "cat.3 rules", [(3, "", "", "")]),
        ("it", "per_24 ore", [(24, "", "", "")]),
        # A decimal behind a word stays one number.
        ("en", "Rated 4.5 stars", [(4, "5", "", "")]),
        # A list of numbers with commas is a list; a number in groups of three is one number.
        ("uk", "номери 897,942,1050 тут", [(897, "", "", ""), (942, "", "", ""), (1050, "", "", "#")]),
        # The lakhs of India are one number.
        ("hi", "करीब 2,29,631 कर्मचारी", [(229631, "", "", "")]),
    ],
)
def test_numbers_after_signs(code, text, found):
    assert keys(code, text) == found


def test_groups_of_three_are_one_number():
    assert reader("en").read("about 1,234,567 people") == (
        "about one million two hundred thirty-four thousand five hundred sixty-seven people"
    )


@pytest.mark.parametrize(
    ("code", "text", "word", "said"),
    [
        ("en", "Showing 1-1 of 1", " to ", True),
        ("en", "verse 48:2-4", " to ", True),
        ("en", "between 5 and 10", " and ", True),
        ("pl", "pies żyje 12-15 lat.", " do ", True),
        ("es", "entre 15-20 años", " y ", True),
        ("es", "del 3-7 de mayo", " al ", True),
        ("pt", "IVA 5-10%", " a ", True),
        ("fr", "de 50-2000 Hz", " à ", True),
        # A postal code, a week of a year, a model and one season are no ranges.
        ("pl", "27-570 Iwaniska", " do ", False),
        ("fr", "semaine 4-2017", " à ", False),
        ("fr", "Édition 2017-2018", " à ", False),
        ("pt", "aeronave ATR 72-600 com", " a ", False),
    ],
)
def test_range_words(code, text, word, said):
    assert (word in reader(code).read(text)) is said


def test_both_ends_after_a_word_of_their_own():
    # Polish "między 12:00 - 15:00" is "między dwunastą a piętnastą": "a", not "do".
    read = reader("pl").read("między 12:00 - 15:00")
    assert " a " in read
    assert " do " not in read


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("es", "(Lc 18,8).", "(Lc dieciocho ocho)."),
        ("es", "(Mt 5,3-12)", "(Mt cinco tres a doce)"),
        ("fr", "(Josué 15:19).", "(Josué quinze dix-neuf)."),
        ("ko", "(루카19,41-42).", "(루카십구장 사십일절에서 사십이절)."),
        ("ko", "Luke 21:20-28", "Luke 이십일장 이십절에서 이십팔절"),
    ],
)
def test_bible_verses(code, text, said):
    assert reader(code).read(text) == said


@pytest.mark.parametrize(
    ("code", "text", "kept"),
    [
        # A decimal with a unit after a name is no verse.
        ("es", "Juan tiene 3,5 kg", "coma"),
        ("fr", "Luc arrive à 15:30", "heures"),
        ("ko", "가격 1,500원", "천오백"),
    ],
)
def test_no_verses(code, text, kept):
    assert kept in reader(code).read(text)


@pytest.mark.parametrize(
    ("code", "text", "found", "rest"),
    [
        ("pl", "gdzie 9,8 mln zł trafiło", (9, "8", "", ""), "miliona złotych"),
        ("uk", "— 3,7 млн грн застави", (3, "7", "", ""), "мільйона гривень"),
        ("ru", "Всего 1,5 млн. человек", (1, "5", "", ""), "миллиона"),
    ],
)
def test_decimals_before_millions(code, text, found, rest):
    finder = reader(code).finder
    places = finder.find(finder.prepare(text))
    assert places[0].key == found
    assert places[1].said == rest


def test_whole_millions_stay():
    assert keys("pl", "ma 3 mln mieszkańców") == [(3000000, "", "", "")]


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("zh", "“体艺2+1项目”", "“体艺二加一项目”"),
        ("zh", "100000+▲", "十万加▲"),
        ("ja", "常に「20+」の", "常に「二十プラス」の"),
    ],
)
def test_plus(code, text, said):
    assert reader(code).read(text) == said


def test_plus_before_a_counted_word():
    assert reader("zh").read("有200+位用户") == "有二百多位用户"


@pytest.mark.parametrize(
    ("code", "text", "fixed"),
    [
        # Czech "8. HK" may be "osmý": the model chooses.
        ("cs", "8. HK Opava", False),
        # Polish "3. Akceptacja" stays a fixed list number.
        ("pl", "3. Akceptacja", True),
    ],
)
def test_list_numbers(code, text, fixed):
    finder = reader(code).finder
    place = finder.find(finder.prepare(text))[0]
    assert bool(place.said) is fixed


@pytest.mark.parametrize(
    ("code", "text", "unit"),
    [
        ("it", "pesa 800 Kcal", "energy-kilocalorie"),
        ("de", "Preis 700 Chf", "x-franken"),
    ],
)
def test_units_in_other_cases(code, text, unit):
    assert keys(code, text)[0][2] == unit


@pytest.mark.parametrize(
    ("code", "text", "point"),
    [
        ("ru", "Avast 12.3 вышел", "точка"),
        ("fr", "Android 5.1 sort", "point"),
        # A unit after it makes it a decimal.
        ("fr", "PH de 5.8 cm", "virgule"),
    ],
)
def test_versions(code, text, point):
    assert point in reader(code).read(text)


def test_word_glued_after_digits():
    assert reader("de").read("Seite 19Bei uns").endswith("neunzehn Bei uns")
    assert reader("de").read("40jährig").lower() == "vierzigjährig"


def prepared(code: str, text: str) -> str:
    return reader(code).finder.prepare(text)


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("uk", "Крем 2в1 і маска 3 в 1 для рук", "Крем два в одному і маска три в одному для рук"),
        ("ru", "Крем 2в1 для рук", "Крем два в одном для рук"),
        ("pl", "Krem 2w1 do rąk", "Krem dwa w jednym do rąk"),
        ("cs", "Krém 2v1 na ruce", "Krém dva v jednom na ruce"),
        ("de", "Ein 4-in-1-Gerät", "Ein vier-in-eins-Gerät"),
        ("en", "A 2in1 cream", "A two in one cream"),
        ("es", "Crema 2en1 suave", "Crema dos en uno suave"),
        ("tr", "Bu 2in1 krem", "Bu ikisi bir arada krem"),
        ("id", "Krim 3in1 baru", "Krim tiga dalam satu baru"),
        ("hi", "यह 2in1 क्रीम", "यह टू इन वन क्रीम"),
        ("ja", "3in1クリーム", "スリーインワンクリーム"),
        ("ko", "2in1 크림", "투인원 크림"),
        ("zh", "这款2in1面霜", "这款二合一面霜"),
    ],
)
def test_several_things_in_one(code, text, said):
    assert reader(code).read(text) == said


@pytest.mark.parametrize(
    ("code", "text"),
    [
        ("uk", "Навчаються 5 в 1 класі"),
        ("ru", "Было 2 в 1 группе"),
        ("de", "Es waren 3 in 1 Stunde"),
        ("en", "We saw 3 in 1 day"),
        ("en", "from 2 in 1.5 hours"),
    ],
)
def test_a_count_in_one_group_stays(code, text):
    assert prepared(code, text) == text


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("uk", "Змішали у пропорції 4:1.", "Змішали у пропорції чотири до одного."),
        ("ru", "Развести водой 1:5.", "Развести водой один к пяти."),
        ("pl", "Model w skali 1:4.", "Model w skali jeden do czterech."),
        ("es", "Una escala 1:5.", "Una escala uno a cinco."),
        ("en", "A ratio of 4:1.", "A ratio of four to one."),
        ("de", "Ein 18:20-Sieg", "Ein achtzehn zu zwanzig-Sieg"),
        ("pt", "Foi um empate de 2-2", "Foi um empate de dois a dois"),
        # Points of a match have no word between them, and two numbers of other things have none either.
        ("uk", "Виграли 4:1.", "Виграли чотири один."),
        ("pt", "Veja as salas 2-2", "Veja as salas dois dois"),
    ],
)
def test_proportions_and_scores(code, text, said):
    assert reader(code).read(text) == said


def test_a_colon_after_a_chapter_is_no_score():
    assert prepared("de", "Siehe Kapitel 2 : 3") == "Siehe Kapitel 2 : 3"


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("cs", "Výstava 12.-15.4.2018", "Výstava 12. - 15. dubna 2018"),
        ("cs", "Výstava 3.4.2018 - 5.6.2018", "Výstava 3. dubna 2018 až 5. června 2018"),
        ("de", "Fest 3.4.2018 - 5.6.2018", "Fest 3. April 2018 bis 5. Juni 2018"),
        ("ru", "Сборы 17.07-28.08", "Сборы 17 июля - 28 августа"),
        ("ru", "Сборы 26-28.03", "Сборы 26-28 марта"),
        ("ru", "Было в Перми.14.03.2016", "Было в Перми. 14 марта 2016 г."),
        # Hours of a shop, decimals and a price.
        ("ru", "Часы 10.05-11.10", "Часы 10.05-11.10"),
        ("ru", "Длина 26-28.03 м", "Длина 26-28.03 м"),
        ("en", "A rise of 15.06-30.08", "A rise of 15.06-30.08"),
    ],
)
def test_ranges_of_days(code, text, said):
    assert prepared(code, text) == said


def test_the_first_day_of_a_range_is_an_ordinal():
    assert keys("cs", "Zavřeno 12. - 15. dubna.") == [(12, "", "", "o"), (15, "", "", "o")]
    assert keys("cs", "Je jich 12 - 15 kusů")[0] == (12, "", "", "")


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("cs", "Postup do 1/8 finále", "Postup do osmifinále"),
        ("de", "Im 1/4-Finale", "Im Viertelfinale"),
        ("es", "Los 1/8 de final", "Los octavos de final"),
        ("it", "Gara dei 1/8 di finale", "Gara degli ottavi di finale"),
        ("fr", "Le 1/16 de finale", "Le seizième de finale"),
    ],
)
def test_rounds_of_a_cup(code, text, said):
    assert reader(code).read(text) == said


def test_slavic_rounds_offer_every_case():
    language = reader("ru").language
    assert {"одна восьмая", "одной восьмой", "одну восьмую"} <= set(language.part_forms(1, 8))
    assert (keys("ru", "Матч 1/8 финала")[0] or ("",))[0] == "w"
    # A part of something else keeps its reading.
    assert all(not key or key[0] != "w" for key in keys("ru", "Съели 1/8 торта"))


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("ru", "Поезд ушёл в 7.48", "Поезд ушёл в 7:48"),
        ("pl", "Pociąg odjechał o 7.48", "Pociąg odjechał o 7:48"),
        ("uk", "Початок: 19.45", "Початок: 19:45"),
        ("de", "Einlass: 19.45", "Einlass: 19:45"),
        ("en", "Friday 9.30-11.20", "Friday 9:30 to 11:20"),
        # "7.48 раза" and a day after the label.
        ("ru", "Вырос в 7.48 раза", "Вырос в 7.48 раза"),
        ("en", "Costs 9.30-11.20", "Costs 9.30-11.20"),
    ],
)
def test_hours_with_a_full_stop(code, text, said):
    assert prepared(code, text) == said


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("cs", "Displej 40“ a deska", "Displej 40 palce a deska"),
        ("de", "Ein 40“ Bildschirm", "Ein 40 Zoll Bildschirm"),
        ("pl", "Ekran 40″ i rura 3/4''", "Ekran 40 cali i rura 3/4 cala"),
        ("ru", 'Экран 40" новый', "Экран 40 дюйм новый"),
        # A quote that was opened before is closed by the sign.
        ("cs", "Napsal „Bylo jich 40“ a šel", "Napsal „Bylo jich 40“ a šel"),
        ("ru", 'Клуб "Зал 40" закрыт', 'Клуб "Зал 40" закрыт'),
        ("ru", 'Клуб "Зал 4" и клуб"Зал 5" тут', 'Клуб "Зал 4" и клуб"Зал 5" тут'),
        ("cs", "Poloha 50° 5′ 40″", "Poloha 50° 5′ 40″"),
    ],
)
def test_inches(code, text, said):
    assert reader(code).finder.joints.prepare(text) == said


def test_a_group_of_zeros_after_a_space():
    assert prepared("en", "about 14, 000 people") == "about 14,000 people"
    assert prepared("en", "rooms 14, 100") == "rooms 14, 100"


@pytest.mark.parametrize(
    ("code", "text", "stop"),
    [
        ("pl", "Pomoc 24/7. Pisz", ". Pisz"),
        ("de", "Hilfe 24/7. Schreib", ". Schreib"),
        ("cs", "Pomoc 24/7. Piš", ". Piš"),
        ("tr", "Yardım 24/7. Yaz", ". Yaz"),
        ("pl", "Odjazd o 7:48. Czekaj", ". Czekaj"),
        ("cs", "Odjezd v 7:48. Čekej", ". Čekej"),
        ("de", "Code 0034. Merke", ". Merke"),
    ],
)
def test_the_stop_of_a_sentence_stays_after_a_number_that_is_no_ordinal(code, text, stop):
    assert reader(code).read(text).endswith(stop)


@pytest.mark.parametrize(
    ("code", "text"),
    [("cs", "Hrálo se o 3/3 a do 2/2 bodů."), ("cs", "Zbylo od 2/4 dál."), ("de", "Der 1th Level und 2st Class.")],
)
def test_odd_numbers_do_not_stop_the_reading(code, text):
    assert Reader(Language(code)).read(text)
