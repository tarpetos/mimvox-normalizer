"""Faults found in everyday sentences that people wrote, in the languages read by rules alone."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader

CASES = [
    ("sv", "Klockan är 8.45 nu", "Klockan är åtta fyrtiofem nu"),
    ("sv", "Lördagen den 21 blir det fest", "Lördagen den tjugoförsta blir det fest"),
    ("sv", "Ring genast 911!", "Ring genast nio ett ett!"),
    ("sv", "Ring 110 kunder", "Ring hundratio kunder"),
    ("da", "Du skal ringe 911.", "Du skal ringe ni et et."),
    ("da", "Tilsæt 2 spskf. olie", "Tilsæt to spiseskefulde olie"),
    ("nl", "Tot de 21ste maart", "Tot de eenentwintigste maart"),
    ("nl", "Tot 21 maart", "Tot eenentwintig maart"),
    (
        "sw",
        "Watu waliishi kati ya 1348 na 1358",
        "Watu waliishi kati ya elfu moja mia tatu arobaini na nane na elfu moja mia tatu hamsini na nane",
    ),
    ("sw", "Leo ni -5C", "Leo ni nyuzi joto hasi tano za Selsiasi"),
    ("kk", "Олар 1-2 орынды бөлісті", "Олар бірінші-екінші орынды бөлісті"),
    ("kk", "Залда 1-2 орын бар", "Залда бір-екі орын бар"),
    ("mr", "दुकान ५:३० वाजे पर्यंत उघडे", "दुकान साडेपाच वाजेपर्यंत उघडे"),
    ("mr", "तिने ११२ ला फोन केला", "तिने एक एक दोनला फोन केला"),
    ("fa", "عددی بین 2 و -2", "عددی بین دو و منفی دو"),
    ("vi", "Năm đó gọi là năm nhuận, có 366 ngày", "Năm đó gọi là năm nhuận, có ba trăm sáu mươi sáu ngày"),
    ("vi", "Hãy gọi 113", "Hãy gọi một một ba"),
    ("yue", "大約5，000人", "大約五千人"),
    ("yue", "有12，300個", "有一萬二千三百個"),
    ("yue", "100，200，300", "一百，二百，三百"),
    ("uz", "Telefon: 1234-5678", "Telefon: oʻn ikki, oʻttiz toʻrt, ellik olti, yetmish sakkiz"),
    ("ms", "بوکو٢ ايت", "بوکو-بوکو ايت"),
    ("ms", "كامي برجالن٢", "كامي برجالن-جالن"),
    ("ms", "Murid menguasai 3M", "Murid menguasai tiga M"),
    ("ms", "Harganya RM3M", "Harganya tiga juta ringgit"),
]


@pytest.fixture(scope="module")
def readers():
    return {code: Reader(Language(code)) for code in {case[0] for case in CASES}}


@pytest.mark.parametrize(("code", "text", "said"), CASES)
def test_everyday_sentences(readers, code, text, said):
    assert readers[code].read(text) == said


def test_the_apostrophe_is_that_of_the_text(readers):
    # As many of one kind as of the other: the first one wins.
    assert readers["uz"].read("4 ta o'quvchi va qo’shiq") == "To'rtta o'quvchi va qo’shiq"
