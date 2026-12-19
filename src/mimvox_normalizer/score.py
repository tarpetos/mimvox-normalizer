"""How good a reader is: on sentences written as a test, and on real sentences kept apart from training."""

import itertools
import json
import random
import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

Read = Callable[[str], str]


@dataclass
class Example:
    kind: str
    text: str
    right: list[str]


@dataclass
class Result:
    right: int = 0
    total: int = 0
    kinds: dict[str, list[int]] = field(default_factory=dict)
    sentences: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


def examples(path: Path) -> list[Example]:
    """A line is a sentence with places written as {digits|right words|other right words}; "# name" starts a kind."""
    kind, out = "", []
    for raw in path.read_text("utf-8").splitlines():
        line = raw.strip()
        if line.startswith("#"):
            kind = line[1:].strip()
        elif line:
            parts = re.split(r"\{([^}]*)\}", line)
            ways = [part.split("|")[1:] if i % 2 else [part] for i, part in enumerate(parts)]
            text = "".join(part.split("|")[0] for part in parts)
            out.append(Example(kind, text, ["".join(way) for way in itertools.product(*ways)]))
    return out


def check(read: Read, path: Path, plain: Read) -> Result:
    result = Result()
    for example in examples(path):
        said = read(example.text)
        good = plain(said) in {plain(r) for r in example.right}
        counts = result.kinds.setdefault(example.kind, [0, 0])
        counts[0] += good
        counts[1] += 1
        result.right += good
        result.total += 1
        result.sentences.append(
            {"kind": example.kind, "text": example.text, "said": said, "want": example.right[0], "good": good}
        )
    return result


def held_out(pairs: Path, shorts: set[str], most: int = 3000) -> list[tuple[str, str]]:
    """Sentences with digits and the writer's own words, without those where the writer used digits or short forms."""
    written = re.compile(r"\d|[%№$€₴°/]|\b[XVI]+\b|(?<!\w)(?:" + "|".join(map(re.escape, shorts)) + r")(?!\w)")
    out = []
    with pairs.open(encoding="utf-8") as lines:
        for line in lines:
            text, _, original = json.loads(line)
            if original and not written.search(original):
                out.append((text, original))
    random.Random(5).shuffle(out)
    # Left out after the choice, so that the scores stay comparable with earlier ones.
    return [(text, original) for text, original in out[:most] if "&" not in original]


def compare(read: Read, sentences: list[tuple[str, str]], plain: Read) -> tuple[int, list[tuple[str, str, str]]]:
    """How many are right, and the wrong ones as (text, what was said, what the writer wrote)."""
    wrong = [(text, said, want) for text, want in sentences if plain(said := read(text)) != plain(want)]
    return len(sentences) - len(wrong), wrong


def by_kind(result: Result) -> str:
    return ", ".join(f"{kind} {right}/{total}" for kind, (right, total) in result.kinds.items())
