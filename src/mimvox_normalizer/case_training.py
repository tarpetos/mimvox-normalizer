"""Makes languages/<code>/cases.npz, the weights that pick the case of a word behind a short form.

People also write these words in full, and then the text itself says which form is right:
python -m mimvox_normalizer.case_training <code> <text.parquet> [more.parquet ...]
"""

import re
import sys
from collections import Counter
from pathlib import Path
from zlib import crc32

import numpy as np

from .cases import AFTER, BEFORE, Cases, clues
from .language import LANGUAGES

SIZE = 1 << 18
FORMS = 12
# How many places of one word to learn from, how many of them where no short form would stand, and what those count.
PLACES, ELSEWHERE, LESS = 12000, 2400, 0.35
# A clue seen less often than this says nothing. The weights are kept in so many steps on each side of zero.
SEEN, STEPS = 8, 40
ROUNDS, BATCH, RATE, SHRINK = 5, 512, 0.2, 8e-3
STANDS = {
    "number": (r"$", r" ?(?:nr |№ ?)?\d"),
    "before": (r"$", r" [«\"„]?[^\W\d_a-zа-яґєіїąćęłńóśźż]"),
    "after": (r"[^\W\d_]{3} $", ""),
    "word": (r"$", r" \w"),
    "any": (r"$", ""),
}


def places(cases: Cases, texts: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Rows of clues, which forms fit, which forms there are, and how much each place counts."""
    of = {form: name for name, word in reversed(cases.words.items()) for form in word["forms"]}
    forms = "|".join(sorted(map(re.escape, of), key=len, reverse=True))
    shape = re.compile(rf"(?<![\w-])({forms})(?![\w-])", re.IGNORECASE)
    stands = {side: (re.compile(before), re.compile(after)) for side, (before, after) in STANDS.items()}
    taken: Counter[tuple[str, bool]] = Counter()
    rows, right, there, counts = [], [], [], []
    for text in texts:
        for m in shape.finditer(text):
            name = of[m[1].lower()]
            word = cases.words[name]
            before = text[max(0, m.start() - BEFORE) : m.start()].rsplit("\n", 1)[-1]
            after = text[m.end() : m.end() + AFTER].split("\n", 1)[0]
            ahead, behind = stands[word["where"]]
            good = bool(ahead.search(before) and behind.match(after))
            if taken[name, good] >= (PLACES if good else ELSEWHERE):
                continue
            taken[name, good] += 1
            rows.append([crc32(clue.encode()) % SIZE for clue in clues(name, word["kind"], before, after)])
            forms = word["forms"] + [""] * (FORMS - len(word["forms"]))
            right.append([form == m[1].lower() for form in forms])
            there.append([bool(form) for form in forms])
            counts.append(1.0 if good else LESS)
    return np.array(rows), np.array(right, float), np.array(there), np.array(counts)


def shares(weights: np.ndarray, rows: np.ndarray, there: np.ndarray) -> np.ndarray:
    scores = np.where(there, weights[rows].sum(1), -1e9)
    out = np.exp(scores - scores.max(1, keepdims=True))
    return out / out.sum(1, keepdims=True)


def train(rows: np.ndarray, right: np.ndarray, there: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """A softmax over the forms. Where forms are written alike, any of them is right."""
    rare = SIZE
    rows = np.where(np.bincount(rows.ravel(), minlength=SIZE)[rows] >= SEEN, rows, rare)
    weights = np.zeros((SIZE + 1, FORMS))
    squares = np.full_like(weights, 1e-6)
    order = np.random.default_rng(1)
    for _ in range(ROUNDS):
        mixed = order.permutation(len(rows))
        for start in range(0, len(mixed), BATCH):
            at = mixed[start : start + BATCH]
            said = shares(weights, rows[at], there[at])
            fits = said * right[at]
            fits /= fits.sum(1, keepdims=True) + 1e-12
            used, where = np.unique(rows[at], return_inverse=True)
            change = np.zeros((len(used), FORMS))
            np.add.at(change, where.ravel(), np.repeat((said - fits) * counts[at, None], rows.shape[1], 0))
            change += SHRINK * weights[used]
            change[used == rare] = 0
            squares[used] += change * change
            weights[used] -= RATE * change / np.sqrt(squares[used])
    return weights[:SIZE]


def main(code: str, *files: str) -> None:
    import pyarrow.parquet as pq  # noqa: PLC0415

    folder = LANGUAGES / code
    cases = Cases(folder, weights=False)
    texts = [text for file in files for text in pq.read_table(Path(file), columns=["text"])["text"].to_pylist()]
    rows, right, there, counts = places(cases, texts)
    # Every twentieth place is kept apart for the score.
    kept = np.arange(len(rows)) % 20 == 0
    weights = train(rows[~kept], right[~kept], there[~kept], counts[~kept])
    step = np.abs(weights).max() / STEPS
    table = np.round(weights / step).astype(np.int8)
    said = shares(table * step, rows[kept], there[kept])
    best = np.take_along_axis(right[kept], said.argmax(1)[:, None], 1)
    print(f"{code}: {len(rows)} places, {100 * best.mean():.1f} % right on {kept.sum()} kept apart")
    np.savez_compressed(folder / "cases.npz", table=table, step=np.float32(step))


if __name__ == "__main__":
    main(*sys.argv[1:])
