"""All the ways a language can say a number, alone or with a unit. Nothing here is about one particular language."""

import json
import os
import re
from functools import lru_cache
from pathlib import Path

from .tables import clean

GENDERS = {"masculine", "feminine", "neuter", "plural", "common", "personal", "inanimate"}
PART = re.compile(
    r"\$\((\w+),((?:\w+\{[^}]*\})+)\)\$|<([^<>]*)<|>([^<>]*)>(>?)|=([^=]*)=|\[|\||\]|[^<>=\[\]|$]+|\$",
)
LANGUAGES = Path(os.environ.get("NORMALIZER_LANGUAGES", Path(__file__).parents[2] / "languages"))

# A place in a text: the number as written, its decimals, the unit's name, the ending after the digits ("o": Roman).
# A word without a number is ("w", name).
Key = tuple


def plural_rule(rule: str) -> list[list[tuple[str, int, bool, list[tuple[int, int]]]]]:
    """CLDR's "v = 0 and i % 10 = 2..4 and i % 100 != 12..14 or ..." as lists of conditions."""
    out = []
    for either in filter(None, rule.split(" or ")):
        conditions = []
        for text in either.split(" and "):
            found = re.fullmatch(r"\s*([a-z])(?:\s*%\s*(\d+))?\s*(!?=)\s*([\d.,]+)\s*", text)
            if not found:
                raise ValueError(f"unknown plural rule: {text!r}")
            name, modulo, sign, spans = found.groups()
            ranges = [(int(s.split("..")[0]), int(s.split("..")[-1])) for s in spans.split(",")]
            conditions.append((name, int(modulo or 0), sign == "=", ranges))
        out.append(conditions)
    return out


class Language:
    def __init__(self, code: str, folder: Path = LANGUAGES) -> None:
        self.code = code
        self.folder = folder / code
        cldr = json.loads((self.folder / "cldr.json").read_text("utf-8"))
        more = json.loads((self.folder / "additions.json").read_text("utf-8"))
        self.rules = cldr["numbers"]
        self.plurals = {c: plural_rule(r) for c, r in (cldr["plurals"] or more.get("plurals", {})).items()}
        self.corrections = more.get("corrections", {})
        self.phrases = more.get("phrases", {})
        self.words = more.get("words", {})
        self.joins = set(more.get("and", []))
        self.not_numbers = set(more.get("not_numbers", []))
        self.not_roman = set(more.get("not_roman", []))
        # Czech and German say the hour of the clock as a count ("v devět třicet"), Ukrainian as an ordinal.
        self.clock_ordinal = more.get("clock", "ordinal") == "ordinal"
        self.clock_before = set(more.get("clock_before", []))
        self.clock_units = set(more.get("clock_units", []))
        # German writes "der Dritte" with a capital letter, which is not a ruler's number.
        self.capital_rulers = more.get("capital_rulers", True)
        # Czech and German write an ordinal with a full stop, Polish also without one ("5 maja").
        self.bare_ordinals = more.get("bare_ordinals", True)
        self.roman_before = {word.lower() for word in more.get("roman_before", [])}
        self.equal = {re.compile(a): b for a, b in more.get("same", {}).items()}
        self.minus = more.get("minus", "−")
        # "3. května": a full stop after the digits marks an ordinal.
        self.mark = more.get("ordinal_mark", "")
        self.groups = more.get("groups", " \u00a0")
        self.letters = re.compile(more["foreign_letters"]) if more.get("foreign_letters") else None
        self.scales = cldr["scales"]
        self.months, self.date, self.decimal = cldr["months"], cldr["date"], cldr["decimal"]
        self.tables = {name: self._about(name) for name in self.rules if re.match(r"%spellout-(card|ord)inal", name)}
        # German says 1991 as "neunzehnhunderteinundneunzig", a form of its own.
        self.year_table = ""
        if (years := more.get("year_table")) in self.rules:
            self.tables[years] = (False, "", "", False)
            self.year_table = years
        self.prefix = "%%prefixconjoined" if "%%prefixconjoined" in self.rules else ""
        self.first = more.get("first_table", next(iter(self.tables)))
        self.units = cldr["units"] | {name: self._unit(unit) for name, unit in more.get("units", {}).items()}
        hour = self.units.get("duration-hour", {}).get("gender", "")
        plain = [name for name, (ordinal, gender, case, _) in self.tables.items() if not ordinal and not case]
        self.clock_table = more.get("clock_table") or next((n for n in plain if self.tables[n][1] == hour), self.first)
        self.short: dict[str, list[str]] = {}
        for name, unit in self.units.items():
            for short in unit["short"]:
                self.short.setdefault(short.rstrip("."), []).append(name)
        for name in more.get("units", {}):
            for short in self.units[name]["short"]:
                self.short[short] = [name]
        self.short |= more.get("short", {})
        self.short.pop("", None)
        # Caches belong to the object; processes that read text make millions of calls.
        self.say = lru_cache(200_000)(self._say)
        self.options = lru_cache(300_000)(self._options)
        self._write = lru_cache(400_000)(self._write_once)

    @staticmethod
    def _about(table: str) -> tuple[bool, str, str, bool]:
        """Whether it is ordinal, its gender, its case and whether it is for living things."""
        kind, *rest = table.removeprefix("%spellout-").split("-")
        gender = next((t for t in rest if t in GENDERS), "")
        # Number, people and the article are not cases: "-feminine-plural", "-personal", "-definite".
        case = next(
            (t for t in rest if t not in GENDERS and t not in {"animate", "plural", "personal", "definite"}), ""
        )
        return kind == "ordinal", gender, case, "animate" in rest or "personal" in rest

    @staticmethod
    def _unit(unit: dict) -> dict:
        """A unit from additions.json: "count|case" -> form as in CLDR, or all cases in singular, then in plural."""
        if isinstance(unit["forms"], dict):
            return unit
        cases, forms, out = unit["cases"], unit["forms"], {}
        plural = forms[len(cases) :]
        for i, case in enumerate(cases):
            direct = case in {"", "accusative"}
            out[f"one|{case}"] = forms[i]
            out[f"few|{case}"] = plural[0] if direct else plural[i]
            out[f"many|{case}"] = plural[1] if direct else plural[i]
            out[f"other|{case}"] = forms[1]
        return {"gender": unit["gender"], "short": unit["short"], "forms": out}

    def plural(self, number: int, decimals: str = "") -> str:
        values = {"n": number, "i": number, "v": len(decimals), "w": len(decimals.rstrip("0")), "f": int(decimals or 0)}
        values |= {"t": int(decimals.rstrip("0") or 0), "e": 0, "c": 0}
        for count, rule in self.plurals.items():
            for conditions in rule:
                for name, modulo, equal, ranges in conditions:
                    value = values[name] % modulo if modulo else values[name]
                    if any(a <= value <= b for a, b in ranges) != equal:
                        break
                else:
                    return count
        return "other"

    def _plural_text(self, forms: str, number: int) -> str:
        texts = dict(re.findall(r"(\w+)\{([^}]*)\}", forms))
        return texts.get(self.plural(number), texts.get("other", ""))

    def _write_once(self, table: str, number: int, depth: int = 0) -> str | None:
        """Apply CLDR's number rules: https://unicode.org/reports/tr35/tr35-numbers.html#Rule-Based_Number_Formatting."""
        rule = next((r for r in reversed(self.rules[table]["int"]) if r[0] <= number), None)
        if not rule or depth > 30:
            return None
        first, divisor, body = rule
        whole, rest = divmod(number, divisor) if first else (number, 0)
        out, optional, hidden = [], 0, False
        for part in PART.finditer(body):
            text = part.group()
            if text == "[":
                optional, hidden = optional + 1, rest == 0
                continue
            if text == "|" and optional:
                hidden = not hidden if rest == 0 else True
                continue
            if text == "]":
                optional, hidden = max(0, optional - 1), False
                continue
            if hidden:
                continue
            said: str | None = text
            if part.group(1):
                said = self._plural_text(part.group(2), whole if first else number)
            else:
                for group, value in ((3, whole), (4, rest), (6, number)):
                    if (name := part.group(group)) is not None:
                        name = name or table
                        said = self._write(name, value, depth + 1) if name in self.rules else None
            if said is None:
                return None
            out.append(said)
        return "".join(out)

    def _write_decimal(self, table: str, number: int, decimals: str, depth: int = 0) -> str | None:
        body = self.rules[table].get("dec")
        if body is None:
            rule = next((r for r in self.rules[table]["int"] if r[0] == 0), None)
            other = rule and re.fullmatch(r"=(%[\w%-]+)=", rule[2])
            return self._write_decimal(other[1], number, decimals, depth + 1) if other and depth < 5 else None
        out = []
        for part in PART.finditer(body):
            said: str | None = part.group()
            if part.group(1):
                said = self._plural_text(part.group(2), number)
            elif part.group(3) is not None:
                said = self._write(part.group(3) or table, number)
            elif part.group(4) is not None:
                said = self._fraction(part.group(4) or table, decimals)
            elif part.group(6) is not None:
                said = None
            if said is None:
                return None
            out.append(said)
        return "".join(out)

    def _fraction(self, table: str, decimals: str) -> str | None:
        if not table.startswith("%%"):
            digits = [self._write(table, int(d)) for d in decimals]
            return " ".join(d for d in digits if d) if all(digits) else None
        rule = next((r for r in self.rules[table]["int"] if r[0] == 10 ** len(decimals)), None)
        if not rule:
            return None
        value, out = int(decimals), []
        for part in PART.finditer(rule[2]):
            if part.group(1):
                out.append(self._plural_text(part.group(2), value))
            elif part.group(3) is not None:
                out.append(self._write(part.group(3), value) or "")
            else:
                out.append(part.group())
        return "".join(out)

    def tidy(self, text: str) -> str:
        text = clean(text)
        for wrong, right in self.corrections.items():
            text = text.replace(wrong, right)
        return text

    def plain(self, text: str) -> str:
        """Without case, punctuation and differences that are equally right, to compare two texts."""
        text = re.sub(r"\s+", " ", re.sub(r"[^\w' ]+", " ", clean(text).lower())).strip()
        for pattern, one in self.equal.items():
            text = pattern.sub(one, text)
        return text

    def _say(self, table: str, number: int, decimals: str = "") -> str | None:
        text = self._write_decimal(table, number, decimals) if decimals else self._write(table, number)
        return None if text is None or re.search(r"\d", text) else self.tidy(text)

    def unit(self, name: str, count: str, case: str) -> str | None:
        forms = self.units[name]["forms"]
        keys = (f"{count}|{case}", f"{count}|", f"other|{case}", "other|")
        return next((forms[key] for key in keys if key in forms), None)

    def _options(self, number: int, decimals: str = "", unit: str = "", ending: str = "") -> dict[str, frozenset[str]]:
        """Every way to say it -> the tables that say it so."""
        out: dict[str, set[str]] = {}
        for table, (ordinal, gender, case, living) in self.tables.items():
            if (ordinal and decimals) or (ending and ending != "." and not ordinal):
                continue
            said = self.say(table, number, decimals)
            if not said or (ending not in {"", "o", "."} and not said.endswith(ending)):
                continue
            if ending == "." and not ordinal:
                if unit or decimals:
                    continue
                # The full stop ends the sentence: "Es waren 3. Dann" is "drei.".
                said += "."
            if unit:
                own = self.units[unit]["gender"]
                # Czech and Polish CLDR call a masculine thing "inanimate".
                own = "masculine" if own == "inanimate" else own
                if living or (gender not in {"", own} and not (ordinal and gender == "plural")):
                    continue
                count = self.plural(number, decimals)
                if ordinal:
                    count = "few" if gender == "plural" or "plural" in table else "one"
                noun = self.unit(unit, count, case)
                said = f"{said} {noun}" if noun else ""
            if said:
                out.setdefault(said, set()).add(table)
        return {said: frozenset(tables) for said, tables in sorted(out.items())}

    def choices(self, key: Key) -> list[str]:
        """The texts the model chooses from at one place."""
        if key[0] == "w":
            return sorted(set(self.words[key[1]]["forms"]))
        return list(self.options(*key))
