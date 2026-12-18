"""Turkish writes the ending of a number after an apostrophe: "2014'te" is "iki bin on dörtte"."""

import re

BACK, FRONT = "aıou", "eiöü"
HARD = "çfhkpsşt"
HIGH = {**dict.fromkeys("aı", "ı"), **dict.fromkeys("ei", "i"), **dict.fromkeys("ou", "u"), **dict.fromkeys("öü", "ü")}
ORDINAL = re.compile(r"[ıiuü]?nc[ıiuü](.*)")
# Borrowed words that take front vowels after a back one.
SOFT = ("saat", "gol")


def attach(word: str, suffix: str) -> str:
    """The word with a suffix that people wrote after digits or a short form, in the sounds that fit this word."""
    suffix = suffix.replace("İ", "i").replace("I", "ı").lower()
    last = "e" if word.endswith(SOFT) else next((c for c in reversed(word.lower()) if c in BACK + FRONT), "e")
    if word[-1] in BACK + FRONT:
        if suffix[0] in "ae":
            suffix = "y" + suffix
        elif suffix[0] in "ıiuü":
            suffix = ("n" if suffix[1:2] == "n" else "y") + suffix
    elif re.match(r"[yn][aeıiuü]|s[ıiuü](?!z)|ş[ae]|y[dlmsk]", suffix):
        suffix = suffix[1:]
    if suffix[0] in "dt" and suffix[1:2]:
        suffix = ("t" if word[-1] in HARD else "d") + suffix[1:]
    out = ""
    for i, written in enumerate(suffix):
        # "-ki" and "-ken" keep their vowel: "1990'daki", "5'ken".
        fixed = suffix[i - 1 : i + 2] == "ken" or (suffix[max(0, i - 1) : i + 1] == "ki" and i > 2)
        letter = written
        if written in "ae" and not fixed:
            letter = "a" if last in BACK else "e"
        elif written in "ıiuü" and not fixed:
            letter = HIGH[last]
        last = letter if letter in BACK + FRONT else last
        out += letter
    if word.endswith("dört") and out[0] in BACK + FRONT:
        word = word[:-1] + "d"
    return word + out
