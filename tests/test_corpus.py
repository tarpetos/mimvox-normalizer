import json
import pickle
import random
from collections import Counter

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from mimvox_normalizer import corpus
from mimvox_normalizer.language import Language
from mimvox_normalizer.pack import Letters, Pairs, pack


def test_roman():
    assert [corpus.roman(n) for n in (4, 9, 14, 21)] == ["IV", "IX", "XIV", "XXI"]


def test_finds_numbers_in_words(uk):
    miner = corpus.Miner(uk)
    text = "На зборах було сто двадцять п'ять людей."
    words = miner.words_of(text)
    assert [(text[words[a][0] : words[b - 1][1]], number) for a, b, number, _ in miner.find(text, words)] == [
        ("сто двадцять п'ять", 125)
    ]


def test_pairs_from_text(texts, tmp_path):
    counts, pairs = tmp_path / "counts.pkl", tmp_path / "pairs.jsonl"
    corpus.count("uk", texts, counts, processes=2)
    written = corpus.build("uk", texts, counts, pairs, 10_000, change=False, processes=2)
    rows = [json.loads(line) for line in pairs.read_text("utf-8").splitlines()]
    assert len(rows) == written > 100
    uk = Language("uk")
    for text, places, original in rows:
        if original is None:
            # A pair from the writer's own digits.
            continue
        back, position = [], 0
        for start, end, _, right in places:
            back += [text[position:start], right[0]]
            position = end
        assert text != original
        if all(len(place[3]) == 1 for place in places):
            assert uk.plain("".join([*back, text[position:]])) == uk.plain(original)
    letters = Letters.of(pairs)
    packed = pack(pairs, uk, letters)
    packed.save(tmp_path / "pairs.npz")
    again = Pairs.load(tmp_path / "pairs.npz")
    seen = 0
    for batch in again.batches(2000):
        text, places, options, which, right = again.batch(batch)
        assert text.size <= 2000 + 16 * len(text)
        assert right.any(1).all()
        assert not right[which < 0].any()
        assert which.max() < len(options)
        seen += len(places)
    assert seen == len(again.places)


@pytest.fixture(scope="module")
def miner(uk):
    """Counts as if people wrote every number both ways equally often."""
    words = ["роки", "років", "році", "року", "роками", "роках", "години", "годині", "один", "до", "<до", "<"]
    sizes = range(9)
    digits = Counter({(group, word): 50 for group in sizes for word in words})
    digits[corpus.size(5), "до"] = digits[corpus.size(5), "<до"] = 100
    spoken = Counter({(group, True, word): 50 for group in sizes for word in ("році", "року", "годині", "роках")})
    spoken |= Counter(
        {(group, False, word): 50 for group in sizes for word in ("роки", "років", "години", "до", "<до")}
    )
    cases = Counter({(True, "році", "locative"): 99, (True, "року", "genitive"): 99, (True, "року", "dative"): 1})
    units = Counter({"р": 50, "год": 50})
    return corpus.Miner(uk, corpus.Counts(digits, spoken, Counter(), Counter(), units, cases, {}))


def made(miner, text, times=200):
    """Every pair that the text can become: its digits and the words for them."""
    pairs = [miner.pair(text, random.Random(seed), change=False) for seed in range(times)]
    return {(pair[0], *(tuple(place.right) for place in pair[1])) for pair in pairs if pair}


def test_year_without_its_noun(miner):
    pairs = made(miner, "До 2014 року тут був завод.")
    assert ("До 2014 тут був завод.", ("дві тисячі чотирнадцятого",)) in pairs


def test_hour_becomes_a_time(miner):
    pairs = made(miner, "Магазин працює до двадцять другої години щодня.")
    assert ("Магазин працює до 22:00 щодня.", ("двадцять другої",)) in pairs


def test_years_that_share_a_noun_are_singular(miner):
    pairs = made(miner, "Між 1939 і 1945 роками завод не працював.")
    right = ("тисяча дев'ятсот тридцять дев'ятим",), ("тисяча дев'ятсот сорок п'ятим",)
    assert ("Між 1939 і 1945 роками завод не працював.", *right) in pairs


def test_range_takes_the_gender_of_its_unit(miner):
    assert ("Це триває 2-3 години.", ("дві",), ("три",)) in made(miner, "Це триває 2-3 години.")


def test_range_in_words_changes_whole(miner):
    texts = {text for text, *_ in made(miner, "Це триває два-три роки.")}
    assert "Це триває 2-3 роки." in texts
    assert not any("2-три" in text or "два-3" in text for text in texts)


def test_pronoun_is_rarely_a_number(miner):
    changed = [miner.pair("Вони звикли один до одного.", random.Random(seed), change=False) for seed in range(300)]
    assert sum(map(bool, changed)) < 60


def test_ruler_gets_a_roman_number(miner):
    assert ("Це палац Людовика XIV.", ("чотирнадцятого",)) in made(miner, "Це палац Людовика Чотирнадцятого.")


def test_first_of_two_days(miner):
    pairs = made(miner, "Виставка триває з першого до п'ятнадцятого липня.")
    assert any(text.startswith("Виставка триває з 1 до") and right == ("першого",) for text, right, *_ in pairs)


def test_one_is_a_count_and_first_has_an_ending(miner):
    counts = {text for text, *_ in made(miner, "У неї одна донька.")}
    first = {text for text, *_ in made(miner, "Це його перша донька.")}
    assert "У неї 1 донька." in counts
    assert "Це його 1 донька." not in first


def test_numbered_words_have_first(uk, miner):
    counts = miner.counts._replace(digits=miner.counts.digits + Counter({(corpus.size(5), "клас"): 90}))
    school = corpus.Miner(uk, counts)
    assert ("Він пішов у 1 клас.", ("перший",)) in made(school, "Він пішов у перший клас.")


def test_roman_numbers_of_the_writer_are_counted(tmp_path):
    texts = tmp_path / "texts.parquet"
    pq.write_table(pa.table({"text": ["У XIX столітті тут було село.\nУ XX столітті тут було місто."] * 20}), texts)
    corpus.count("uk", texts, tmp_path / "counts.pkl", processes=1)
    counts = pickle.loads((tmp_path / "counts.pkl").read_bytes())
    assert counts.roman["столітті"] == 40


def test_articles_tell_the_gender_of_a_noun():
    language = Language("es")
    empty = [Counter() for _ in range(6)]
    counts = corpus.Counts(*empty, {}, Counter({("feminine", "personas"): 50, ("masculine", "libros"): 50}))
    pairs = made(corpus.Miner(language, counts), "Vinieron 200 personas y trajeron 300 libros.")
    assert ("Vinieron 200 personas y trajeron 300 libros.", ("doscientas",), ("trescientos",)) in pairs


def test_word_before_the_number_tells_its_case():
    miner = corpus.Miner(Language("ru"), corpus.Counts(*[Counter() for _ in range(6)], {}))
    text = "к 2006 году"
    options = miner.language.options(2006)
    said = miner._cased(text, 2, options)
    assert "две тысячи шестому" in said
    assert "две тысячи шестом" not in said


def test_dates_of_the_writer_teach_their_case():
    miner = corpus.Miner(Language("ru"), corpus.Counts(*[Counter() for _ in range(6)], {}))
    pairs = made(miner, "Договор подписали 25 декабря 2023 г. в Москве.", 5)
    right = ("двадцать пятого",), ("две тысячи двадцать третьего года",)
    assert pairs == {("Договор подписали 25 декабря 2023 г. в Москве.", *right)}
    assert made(miner, "Срок продлён на 14 октября.", 5) == {("Срок продлён на 14 октября.", ("четырнадцатое",))}
    assert made(miner, "Летом 1986 они уехали.", 5) == {
        ("Летом 1986 они уехали.", ("тысяча девятьсот восемьдесят шестого",))
    }
