import json

from mimvox_normalizer import corpus
from mimvox_normalizer.language import Language
from mimvox_normalizer.pack import Letters, Pairs, pack


def test_roman():
    assert [corpus.roman(n) for n in (4, 9, 14, 21)] == ["IV", "IX", "XIV", "XXI"]


def test_finds_numbers_in_words(uk):
    miner = corpus.Miner(uk)
    text = "На зборах було сто двадцять п'ять людей."
    words = corpus.words_of(text)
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
