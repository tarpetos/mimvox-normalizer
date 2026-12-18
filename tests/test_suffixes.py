import pytest

from mimvox_normalizer.suffixes import attach


@pytest.mark.parametrize(
    ("word", "suffix", "said"),
    [
        ("dokuz", "da", "dokuzda"),
        ("dört", "te", "dörtte"),
        ("dört", "ü", "dördü"),
        ("iki", "e", "ikiye"),
        ("altı", "ın", "altının"),
        ("doksan", "den", "doksandan"),
        ("doksan", "daki", "doksandaki"),
        ("beş", "DE", "beşte"),
        ("kilometre", "ye", "kilometreye"),
    ],
)
def test_a_suffix_takes_the_sounds_of_the_word(word, suffix, said):
    assert attach(word, suffix) == said
