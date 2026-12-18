"""Korean: native numbers ("세 명") or Sino-Korean ones ("삼 층"), by the word that is counted."""

import re
from typing import ClassVar

from mimvox_normalizer import east_asian

# Words that native numbers count. Up to 99 before the first ones, and only small numbers before the others.
PEOPLE = r"명(?!령)|사람|살|개(?!월|년|국|소|사|조|교|동|항|[가-힣]?부[처문])|마리|가지|곳|여자|남자|번째|시간"
THINGS = (
    r"달(?!러)|번(?!지|길|가|호|방|대|홀|타자|출구|국도|버스|선발|주자|시드|트랙|레인|게이트|마"
    r"| ?(?:출구|타자|버스|국도|홀|트랙|문제|문항|질문|확진|환자|선수|후보|자리|채널|창구|좌석))"
    r"|잔|권|장(?!조|관)|배(?!럴|당|송|터)|병|컵|통|벌|켤레|송이|그루|자루|봉지|상자|박스|팀|경기(?!도)|골|차례|군데|척|쌍|줄|끼|모금|방울"
    r"|숟가락|큰술|작은술|스푼|캡슐|조각|글자|나라|세트|판|채|집|표|곡|작품|자리|방(?!향)|알|편|종류|건(?!물)|가구|마디|바퀴|걸음|갈래|문장|그릇"
    r"|접시|포기|다발|시즌|과목"
)
NATIVE, SMALL = re.compile(rf" ?(?:{PEOPLE})"), re.compile(rf" ?(?:{THINGS})")
HOUR = re.compile(r" ?시(?!간|즌|리|그|도|민|장|군|속|내|가지|범|행|설|험)")
CARS = re.compile(r" ?대(?=[가를의로와는은도만씩]|까지|에서|에 |였|입|뿐|당|[,.]|$)")
MACHINES = re.compile(
    r"(?:차|차량|버스|트럭|택시|헬기|기|컴퓨터|카메라|오토바이|자전거|PC|폰|노트북|장비|로봇|TV)[가는를은이]? ?$"
)
# The last syllables of native numbers before a counted word. No Sino-Korean number ends in them.
NATIVE_ENDS = "한두세네섯곱덟홉열무른흔쉰순든첫"
SPACED = re.compile(r"원|주(?!년|차|기)|달러|유로|엔|퍼센트|킬로|미터|센티|밀리|그램|리터|톤|평|제곱")


class Rules(east_asian.Rules):
    to, score, times, minus, point, zero, pause, gap = "에서 ", " 대 ", " 곱하기 ", "마이너스 ", "점", "공", ", ", " "
    hyphen = " 다시 "
    scales = "백천만억조"
    scored = r"승리|이겼|졌|꺾|패배|완승|역전승|역전패|무승부|비겼|비기|제압|신승|대승|완파|격파|스코어"
    padded = r"월|일|시|분|초"
    street = r"(?:길|로|동|리|번지)(?:\d+(?:번)?길)?"
    parts_of_day = "오전|오후|새벽|저녁|밤|낮"
    units: ClassVar[dict[str, str]] = {
        "concentr-percent": "퍼센트",
        "concentr-permille": "퍼밀",
        "mass-tonne": "톤",
        "temperature-celsius": "도",
        "temperature-fahrenheit": "화씨 {}도",
        "volume-milliliter": "밀리리터",
        "speed-kilometer-per-hour": "킬로미터",
        "speed-meter-per-second": "미터 퍼 세크",
    }
    money: ClassVar[dict[str, str]] = {
        "₩": "원",
        "￦": "원",
        "KRW": "원",
        "$": "달러",
        "US$": "달러",
        "USD": "달러",
        "€": "유로",
        "EUR": "유로",
        "£": "파운드",
        "¥": "엔",
        "￥": "엔",
        "JPY": "엔",
    }

    def prepare(self, text: str) -> str:
        text = re.sub(r"(?<![A-Za-z])(?:No|NO|no|№)[.．]? ?(?=\d)", "넘버 ", super().prepare(text))
        text = re.sub(r"(?<![\d·])(\d{1,2})·(\d{1,2})(?![\d·])(?! ?[%])", self._day_of_history, text)
        # "2014. 5. 3." ends with a full stop that belongs to the date.
        return re.sub(
            r"(?<!\d)([12]\d{3})\. ?(0?[1-9]|1[0-2])\. ?(0?[1-9]|[12]\d|3[01])\.(?=\s?[^\s\d])", r"\1. \2. \3", text
        )

    def _day_of_history(self, found: re.Match[str]) -> str:
        """As in "5·18", which is "오일팔", and "12·12" is "십이십이"."""
        month, day = int(found[1]), found[2]
        return self.count(month, "", "", "") + ("십이" if day == "12" else self.digits(day))

    def count(self, number: int, digits: str, before: str, after: str) -> str:
        if number == 0:
            return "영"
        if before.rstrip().endswith("코로나") and digits == "19":
            return "일구"
        if digits == "1" and after.startswith("만"):
            return ""
        if after.lstrip().startswith("월") and number in {6, 10}:
            return {6: "유", 10: "시"}[number]
        if not re.search(r"(?<![가-힣])제 ?$", before) and self.native(number, before, after):
            if number == 1 and re.match(r" ?번째", after):
                return "첫"
            return self.language.say("%spellout-cardinal-native-attributive", number)
        return self.language.say("%spellout-cardinal-sinokorean", number)

    @staticmethod
    def native(number: int, before: str, after: str) -> bool:
        if NATIVE.match(after):
            return number < 100 and not (number > 20 and re.match(r" ?시간", after))
        if HOUR.match(after):
            return number <= 12
        if re.match(r" ?대", after):
            # "20대" are people in their twenties and "4대 보험" the four kinds, but "차 3대" are three cars.
            return number <= 20 and bool(MACHINES.search(before) or (number % 10 and CARS.match(after)))
        return number <= (10 if re.match(r" ?배", after) else 20) and SMALL.match(after) is not None

    def digits(self, digits: str) -> str:
        return "".join("공일이삼사오육칠팔구"[int(d)] for d in digits)

    def links(self, word: str, after: str) -> str:
        native = word[-1:] in NATIVE_ENDS
        return (
            " "
            if (after[:1].isalnum() or after.startswith("%"))
            and (native or " 점 " in word or NATIVE.match(after) or SPACED.match(after))
            else ""
        )

    def joined(self, a: str, word: str, b: str, after: str) -> str:
        counter = next((m for what in (NATIVE, SMALL, HOUR, CARS) if (m := what.match(after))), None)
        if word == self.to and counter and a[-1] in NATIVE_ENDS:
            # "두 개에서 세 개", never "두에서 세 개".
            a = f"{a} {counter[0].strip()}"
        return super().joined(a, word, b, after)

    def below_zero(self, said: str, unit: str) -> str:
        return ("영하 " if unit == "°C" else self.minus) + said

    def day(self, year: str, month: int, day: int) -> str:
        return f"{self.count(int(year), '', '', '년')}년 {self.month_day(month, day)}"

    def month_day(self, month: int, day: int) -> str:
        return f"{self.count(month, '', '', '월')}월 {self.count(day, '', '', '일')}일"

    def time(self, hour: int, minute: int, second: str | None) -> str:
        said = f"{self.count(hour, '', '', '시')}{' ' if 0 < hour <= 12 else ''}시"
        if minute or second:
            said += f" {self.count(minute, '', '', '분')}분"
        return said + (f" {self.count(int(second), '', '', '초')}초" if second else "")

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}분의 {self.count(a, '', '', '')}"
