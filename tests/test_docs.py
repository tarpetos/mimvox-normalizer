import re
from pathlib import Path

import pytest

from mimvox_normalizer.language import LANGUAGES, Language
from mimvox_normalizer.text import Reader

ROOT = Path(__file__).parents[1]
CODES = sorted(folder.name for folder in LANGUAGES.iterdir())


def test_the_model_card_lists_every_language():
    """Hugging Face counts the languages of the model by this list."""
    listed = re.search(r"^language:\n((?:  - \w+\n)+)", (ROOT / "docs/model-card.md").read_text("utf-8"), re.MULTILINE)
    assert re.findall(r"\w+", listed[1]) == CODES


@pytest.mark.parametrize("page", ["README.md", "docs/model-card.md"])
def test_the_examples_are_what_the_program_says(page):
    rows = re.findall(r"^\| \w+ \| `(\w+)` \| (.+) \| (.+) \|$", (ROOT / page).read_text("utf-8"), re.MULTILINE)
    assert sorted(code for code, _, _ in rows) == CODES
    for code, text, said in rows:
        # The models are not in the repository.
        if not (language := Language(code)).needs_model:
            assert Reader(language).read(text) == said


def test_the_list_of_texts_has_every_language():
    """The texts are too big for the repository, so only this list says what the models learned from."""
    _, *rows = [line.split("\t") for line in (ROOT / "docs/texts.tsv").read_text("utf-8").splitlines()]
    needed = [(code, use) for code in CODES for use in (("train", "held") if Language(code).needs_model else ("held",))]
    assert [(code, use) for code, use, *_ in rows] == needed
    for _, _, size, checksum, address in rows:
        assert int(size) > 0
        assert re.fullmatch(r"[0-9a-f]{64}", checksum)
        # An address with a commit in it always gives the same file.
        assert re.fullmatch(
            r"https://huggingface\.co/datasets/[\w/-]+/resolve/[0-9a-f]{40}/data/[\w/-]+\.parquet", address
        )
