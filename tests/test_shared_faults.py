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
        ("ru", "Около 1,5 млн. человек", (1, "5", "", ""), "миллиона"),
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
