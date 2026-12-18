"""Hindi: ordinals such as "5वीं", years in hundreds and the time with "बजे"."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found

# The first ordinals have words of their own; the ending tells which form it is.
FIRST = {
    1: ("पहला", "पहले", "पहली"),
    2: ("दूसरा", "दूसरे", "दूसरी"),
    3: ("तीसरा", "तीसरे", "तीसरी"),
    4: ("चौथा", "चौथे", "चौथी"),
    6: ("छठा", "छठे", "छठी"),
}
ORDINAL = re.compile(
    r"(?<![\w.,/])(?P<digits>\d{1,4})(?: ?-? ?(?P<nasal>व(?:ां|ाँ|ें|ीं|ीँ))|-?(?P<plain>(?:व|ल|र|थ|ठ)[ाीे]))"
    r"(?![\w\u0900-\u097f])"
)
TIME = re.compile(
    r"(?<![\w.,:])(?P<hour>[01]?\d|2[0-4])(?::(?P<minute>[0-5]\d)(?![\d:])|[.](?P<dotted>[0-5]\d)(?= ?बजे))(?: ?बजे)?"
)
PHONE = re.compile(
    r"(?<![\w.,-])(?:[6-9]\d{9}|[6-9]\d{4}[ -]\d{5}|0\d{2,4}[ -]\d{6,8}|1800(?:[ -]\d{3,4}){2})"
    r"(?![\w-]|[.,]\d)"
)
# The program has put commas into a number of other countries' form before: "+91, 98765, 43210".
ABROAD = re.compile(r"(?<!\w)\+91(?:[ ,-]{0,2}\d){10}(?!\w)")
# The code of a post office: "पिन 302006".
PIN = re.compile(r"(?i)(?<=पिन |पिन:|कोड |कोड:|pin )[ -]*(\d{6})(?!\d)")
# An English ending: "Class 12th".
ENGLISH = re.compile(r"(?<![\w.,/])(?P<digits>\d{1,3})(?:st|nd|rd|th)(?!\w)")
CLASS = re.compile(r"(?i)(?:class|क्लास|कक्षा|सदी) ?$")


class Rules(rules.Rules):
    def fixed(self, text: str) -> list[Found]:
        return self._ordinals(text) + self._times(text) + self._phones(text)

    def said(self, found: re.Match[str], number: int, decimals: str, unit: str, ending: str, _end: int) -> str:
        """1100 to 1999 are said in hundreds, years and counts alike: "1995" is "उन्नीस सौ पचानवे"."""
        if unit or decimals or ending or not 1100 <= number <= 1999 or "," in found["digits"]:
            return ""
        hundreds, rest = divmod(number, 100)
        return f"{self._say(hundreds)} सौ {self._say(rest) if rest else ''}".rstrip()

    def _say(self, number: int) -> str:
        return self.language.say(self.language.first, number) or str(number)

    def _ordinals(self, text: str) -> list[Found]:
        out = []
        for m in ORDINAL.finditer(text):
            ending = m["nasal"] or m["plain"]
            if ending[0] == "व" or int(m["digits"]) in FIRST:
                out.append(Found(m.start(), m.end(), None, self._ordinal(int(m["digits"]), "ाेी".index(ending[1]))))
        for m in ENGLISH.finditer(text):
            form = 2 if CLASS.search(text[: m.start()]) else 1
            out.append(Found(m.start(), m.end(), None, self._ordinal(int(m["digits"]), form)))
        return out

    def _ordinal(self, number: int, form: int) -> str:
        return FIRST[number][form] if number in FIRST else self._say(number) + ("वाँ", "वें", "वीं")[form]

    def _times(self, text: str) -> list[Found]:
        out = []
        for m in TIME.finditer(text):
            hour, minute = self._say(int(m["hour"])), int(m["minute"] or m["dotted"])
            said = f"{hour} बजकर {self._say(minute)} मिनट" if minute else f"{hour} बजे"
            out.append(Found(m.start(), m.end(), None, said))
        return out

    def _phones(self, text: str) -> list[Found]:
        out = []
        for m in PHONE.finditer(text):
            said = ", ".join(self._digits(part) for part in re.findall(r"\d+", m[0]))
            out.append(Found(m.start(), m.end(), None, said))
        for m in ABROAD.finditer(text):
            parts = ["91", *re.findall(r"\d+", m[0][3:])]
            out.append(Found(m.start(), m.end(), None, "प्लस " + ", ".join(map(self._digits, parts))))
        return out + [Found(m.start(1), m.end(1), None, self._digits(m[1])) for m in PIN.finditer(text)]

    def _digits(self, digits: str) -> str:
        return " ".join(self._say(int(digit)) for digit in digits)
