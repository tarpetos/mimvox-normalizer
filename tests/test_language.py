import pytest

from mimvox_normalizer.language import Language, plural_rule


@pytest.mark.parametrize(
    ("number", "decimals", "count"),
    [
        (1, "", "one"),
        (2, "", "few"),
        (5, "", "many"),
        (11, "", "many"),
        (21, "", "one"),
        (112, "", "many"),
        (1, "5", "other"),
    ],
)
def test_plural(uk, number, decimals, count):
    assert uk.plural(number, decimals) == count


def test_unknown_plural_rule_is_an_error():
    with pytest.raises(ValueError, match="unknown plural rule"):
        plural_rule("n is 1")


@pytest.mark.parametrize(
    ("table", "number", "said"),
    [
        ("%spellout-cardinal-feminine", 1, "одна"),
        ("%spellout-cardinal-masculine", 342, "триста сорок два"),
        ("%spellout-cardinal-masculine-genitive", 8, "восьми"),
        ("%spellout-ordinal-masculine", 21, "двадцять перший"),
        ("%spellout-ordinal-masculine", 1987, "тисяча дев'ятсот вісімдесят сьомий"),
    ],
)
def test_numbers(uk, table, number, said):
    assert uk.say(table, number) == said


def test_unit_agrees_with_the_number(uk):
    options = uk.options(2, "", "x-hryvnia")
    assert "дві гривні" in options
    assert "двох гривень" in options
    assert "два гривні" not in options


def test_decimals(uk):
    assert any(said.startswith(("дві цілих", "дві цілі")) for said in uk.options(2, "5"))


def test_ending_keeps_only_forms_that_end_so(uk):
    options = uk.options(5, "", "", "го")
    assert options
    assert all(said.endswith("го") for said in options)


def test_equal_wordings(uk):
    assert uk.plain("Близько однієї тисячі людей.") == uk.plain("близько тисячі людей")
    assert uk.plain("п'ять людей") != uk.plain("п'яти людей")


def test_ordinal_with_a_full_stop_or_a_count_at_the_end_of_a_sentence():
    options = Language("cs").choices((3, "", "", "."))
    assert "třetí" in options
    assert "tři." in options


def test_german_years_have_their_own_form():
    assert "neunzehnhunderteinundneunzig" in Language("de").choices((1991, "", "", ""))
