"""Rules of one language that its tables cannot hold. They are code in languages/<code>/rules.py."""

import importlib.util
import re
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from types import ModuleType

    from .language import Key, Language

LETTER = r"[^\W\d_]"
SPACE = "[  ]"


class Found(NamedTuple):
    """A place to say: `key` for the model, or `said` when there is nothing to choose."""

    start: int
    end: int
    key: Key | None
    said: str = ""
    minutes: bool = False
    # A full stop that may belong to the sentence, and a space that the short form ate.
    stop: bool = False
    space: bool = False
    # The word and the number after it that agree: "ч. 5" is "частину п'яту", with the number in the case of the word.
    agrees: tuple = ()


class Other(NamedTuple):
    """The whole text with one sign written as its other meaning, and what the words there must have now."""

    text: str
    only: str = ""


def ahead(text: str, at: int) -> str:
    """The last letters ahead of a place. All of them would make the time for a long text grow with its square."""
    return text[max(0, at - 80) : at]


def either(texts: list[str]) -> str:
    longest_first = sorted(set(texts), key=len, reverse=True)
    return "|".join(re.escape(text).replace(r"\ ", SPACE + "?") for text in longest_first) or "(?!)"


class Shorts:
    """Short forms that mean one thing wherever they stand, each with its word: "inkl.", "pls", "nn".

    They may begin with a capital, except those in `small`, which are a name or another short form then.
    """

    def __init__(self, words: dict[str, str], small: dict[str, str] | None = None) -> None:
        self.words = {k[0].upper() + k[1:]: w[0].upper() + w[1:] for k, w in words.items() if k.islower()}
        self.words |= words | (small or {})
        forms = "|".join(re.escape(short) for short in sorted(self.words, key=len, reverse=True))
        # Not in a link, a name or a longer word: "pls.com", "@nn", "x-pls".
        self.found = re.compile(rf"(?<![\w.@#/&'’_-])(?:{forms})(?!(?<!\.)\w|[@_]|[-./]\w|['’]\w)")

    def open(self, text: str) -> str:
        return self.found.sub(self._word, text)

    def _word(self, found: re.Match[str]) -> str:
        """The full stop of "inkl." stays only where the line ends too."""
        word, rest = self.words[found[0]], found.string[found.end() :]
        if not found[0].endswith("."):
            return word
        return word + ("." if re.match(r"[ \t]*(?:\n|$)", rest) else " " if rest[0].isalnum() else "")


class Rules:
    """Nothing to add. A language with rules of its own has a subclass with this name in its rules.py."""

    # Whether `prepare` and `fixed` read everything, without the way of the other languages.
    alone = False

    def __init__(self, language: Language) -> None:
        self.language = language

    def prepare(self, text: str) -> str:
        """The text with its numbers written in one way."""
        return text

    def fixed(self, _text: str) -> list[Found]:
        """Places that have one reading by the words around them."""
        return []

    def said(self, _found: re.Match[str], _number: int, _decimals: str, _unit: str, _ending: str, _end: int) -> str:
        """The words for a number, which may have a unit and goes up to `_end`, when the place leaves no choice."""
        return ""

    def money_case(self, _text: str, _start: int, _end: int) -> str:
        """The case of the money in "$2 million"."""
        return ""

    def roman(self, _found: re.Match[str], _noun: str, _dot: int) -> list[Found] | None:
        """What to say for a Roman number, None for the way of the other languages."""
        return None

    def second(
        self, _text: str, _places: list[tuple[int, int, Key]], picked: list[list[tuple[str, float]]]
    ) -> list[list[tuple[str, float]]]:
        """The model's options for each place after a second opinion, where the language has one."""
        return picked

    def others(self, _text: str) -> list[Other]:
        """The text as it would be if a sign with two meanings means the other thing, once for each such sign."""
        return []

    def finish(self, _text: str, place: Found) -> Found:
        """A place together with what belongs to it in the text after it."""
        return place


def quoted(line: str) -> bool:
    """Whether a straight quote is open at the end of the line. One after a number closes a quote or is an inch."""
    is_open = False
    for sign in re.finditer(r'(\d ?)?"', line):
        is_open = not is_open and not sign[1]
    return is_open


def module(language: Language, name: str) -> ModuleType:
    """The code of one language, languages/<code>/<name>.py."""
    spec = importlib.util.spec_from_file_location(
        f"mimvox_normalizer_{name}_{language.code}", language.folder / f"{name}.py"
    )
    assert spec
    assert spec.loader
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def load(language: Language) -> Rules:
    return module(language, "rules").Rules(language) if (language.folder / "rules.py").exists() else Rules(language)
