"""Korean: native numbers ("세 명") or Sino-Korean ones ("삼 층"), by the word that is counted."""

import re
from typing import ClassVar

from mimvox_normalizer import east_asian
from mimvox_normalizer.rules import ahead

# Words that native numbers count. Up to 99 before the first ones, and only small numbers before the others.
PEOPLE = r"명(?!령)|사람|살|개(?!월|년|국|소|사|조|교|동|항|[가-힣]?부[처문])|마리|가지|곳|여자|남자|번째|째|시간"
THINGS = (
    r"달(?!러)|번(?!지|길|가|호|방|대|홀|타자|출구|국도|버스|선발|주자|시드|트랙|레인|게이트|마"
    r"| ?(?:출구|타자|버스|국도|홀|트랙|문제|문항|질문|확진|환자|선수|후보|자리|채널|창구|좌석))"
    r"|잔|권(?! ?분립)|장(?!조|관)|배(?!럴|당|송|터)|병|컵|통|벌|켤레|송이|그루|자루|봉지|상자|박스|팀"
    r"|경기(?!도)|골|차례|군데|척|쌍|줄|끼|모금|방울"
    r"|숟가락|큰술|작은술|스푼|캡슐|조각|글자|나라|세트|판|채|표|곡|작품|자리|방(?!향)|알|편|종류|건(?!물)"
    r"|가구|마디|바퀴|걸음|갈래|문장|그릇"
    r"|뿌리|접시|포기|다발|시즌|과목|칸|잎|발(?![표행전생견매])|부분|요소|그룹|브랜드|회사|제품|옵션|플랫폼|컬러"
    r"|교회|학교|도시|기관|분야|자녀|아들|딸|친구|소년"
    r"|소녀|단어|근(?![거접로])|줌|티스푼|컨테이너|꼬집|계단|축(?![구제])"
)
NATIVE, SMALL = re.compile(rf" ?(?:{PEOPLE})"), re.compile(rf" ?(?:{THINGS})")
# People counted politely: "2분을 모셨다" are two people, "2분을 기다렸다" two minutes.
GUESTS = re.compile(
    r" ?분(?:이서| ?모두| ?다 |의? ?(?:선생|고객|손님|어르신|회원|독자|교수|작가|배우)|께(?! ?(?:대구|서울|경"
    r"|부|인천|광주|울산|제주))"
    r"|[을를이은의]? ?(?:추첨|모집|모시|모셨|모십|뽑|초대|선정|선발|만났|만나|신청|참여|참석|당첨|등록))"
)
GUESTS_BEFORE = re.compile(
    r"(?:추첨|선착순|회원|선생님|어르신|손님|고객|당첨자|독자|작가님|신청자)(?:[은는을를의]| 중| 총)? ?$"
)
# "2단계 모두" are both steps, "2단계" alone is the second one.
ALL = re.compile(
    r" ?(?!년|월|일|분|초|주|개월|원|회|층|위|등|학년|호|차|부|인|기|세대|점|퍼센트"
    r"|[만억천백])[가-힣]{2,6}(?<![는은이가을를의에]) (?:모두|전부|다|간에?|사이)(?![가-힣])"
)
# The second set of a match is "이 세트", and two sets of a thing are "두 세트".
OF_A_MATCH = re.compile(
    r" ?세트 ?(?:초반|중반|후반|막판|스코어|들어|에서|에[도만는]|에 "
    r"|부터|까지|[만은는을를도]? ?(?:따|내[주준줬]|가져|잡|[0-9]))"
)
# A chapter of a book is Sino-Korean: "6장에서", "요한복음 17장". Sheets of paper are native: "3장을".
CHAPTER_OF = re.compile(r"(?:복음|[가-힣]{1,3}서|시편|잠언|책|부록) ?$")
HOUR = re.compile(r" ?시(?!간|즌|리|그|도|민|장|군|속|내|가지|범|행|설|험)")
CARS = re.compile(r" ?대(?=[가를의로와는은도만씩]|까지|에서|에 |였|입|뿐|당|[,.]|$)")
MACHINES = re.compile(
    r"(?:차|차량|버스|트럭|택시|헬기|컴퓨터|카메라|오토바이|자전거|PC|폰|노트북|장비|로봇|TV"
    r"|(?:항공|비행|전투|여객|수송|폭격|초계|세탁|건조|발전|굴착|굴삭|복사|정수|청정|단말|자판|인쇄)기"
    r"|예인선|어선|함선|여객선|유람선|군함|구축함|잠수함|함정|드론|전차|탱크|크레인"
    r"|엔진|서버|냉장고|에어컨|모니터|프린터|피아노)[가는를은이]? ?$"
)
# The last syllables of native numbers before a counted word. No Sino-Korean number ends in them.
NATIVE_ENDS = "한두세네섯곱덟홉열무른흔쉰순든첫"
ORDINALS = ["퍼스트", "세컨드", "서드", "포스", "피프스"]
SPACED = re.compile(r"원|주(?!년|차|기)|달러|유로|엔|퍼센트|킬로|미터|센티|밀리|그램|리터|톤|평|제곱")


class Rules(east_asian.Rules):
    to, score, times, minus, point, zero, pause, gap = "에서 ", " 대 ", " 곱하기 ", "마이너스 ", "점", "공", ", ", " "
    hyphen = " 다시 "
    scales = "백천만억조"
    scored = r"승리|이겼|졌|꺾|패배|완승|역전승|역전패|무승부|비겼|비기|제압|신승|대승|완파|격파|스코어"
    padded = r"월|일|시|분|초"
    street = r"(?:길|로|동|리|번지)(?:\d+(?:번)?길)?"
    calls = r"전화|문의|팩스|연락처|내선|계좌|우\)|우편번호|TEL|Tel|tel|FAX|번호"
    parts = (
        r"정도|이상|이하|분기|박자|만큼|지점|크기|수준|비율|컵|큰|작은|[개통쪽잎모단포줌]|인치|핀|로 |[이가을를은는의]"
    )
    about = r"약|의|중"
    cold = r"도|점|배|퍼센트|[만억조]|원|달러|포인트"
    halves = ("오전", "오후")
    ratio = "의? ?(?:비율|화면비|종횡비|화면)"
    numbered = "호"
    seasons = "시즌"
    per = "{} 퍼 {}"
    glued = r"[년월원명%만억]|시간|일(?![가-힣])"
    books = (
        r"(?<![가-힣])(?:창|출|레|민|신|수|삿|룻|삼상|삼하|왕상|왕하|대상|대하|스|느|에|욥|시|잠|전|아|사|렘|애|겔|단|호|욜|암|욘|미|합|습|학|슥|말|마|막|눅"
        r"|요|행|롬|고전|고후|갈|엡|빌|골|살전|살후|딤전|딤후|딛|몬|히|약|벧전|벧후|요일|계)"
        r"|복음|창세기|출애굽기|레위기|민수기|신명기|여호수아|사사기|시편|잠언|전도서|이사야|예레미야|에스겔|다니엘|사도행전|로마서|고린도[전후]서"
        r"|갈라디아서|에베소서|빌립보서|골로새서|데살로니가[전후]서|디모데[전후]서|히브리서|야고보서|베드로[전후]서|요한[일이삼]서|계시록"
    )
    verse = ("장", "절")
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
        "mass-microgram": "마이크로그램",
        "power-horsepower": "마력",
        "length-mile": "마일",
        "speed-mile-per-hour": "마일",
        "x-milliampere-hour": "밀리암페어시",
        "x-ohm": "옴",
        "x-pascal": "파스칼",
        "length-inch": "인치",
        "area-hectare": "헥타르",
        "x-decibel": "데시벨",
        "x-kilobit": "킬로비트",
        "x-floz": "플루이드 온스",
        "x-megabit": "메가비피에스",
        "x-gigabit": "기가비피에스",
        "x-gigawatt-hour": "기가와트시",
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
        "GBP": "파운드",
        "¥": "엔",
        "￥": "엔",
        "JPY": "엔",
    }

    def prepare(self, text: str) -> str:
        for square, name in (("㎥", "세제곱미터"), ("㎡", "제곱미터"), ("㎏", "킬로그램")):
            text = text.replace(f"{square}당", f"{name}당")
        # "149*210mm", "101 ° F", "3D" and the war of "6.25".
        text = re.sub(r"(?<=\d)\*(?=\d)", "×", text)
        text = re.sub(r"° F(?![A-Za-z])", "°F", text)
        text = super().prepare(text)
        text = re.sub(r"(?<=\d)D(?![A-Za-z])", "디", text)
        text = re.sub(r"(?<=\d)won(?![A-Za-z])", "원", text)
        text = re.sub(r"(?<![\dA-Za-z])1on1(?![\dA-Za-z])", "원온원", text)
        text = re.sub(r"(?<![\dA-Za-z.])(?:1st|2nd|3rd|[45]th)(?= ?[가-힣])", self._english_ordinal, text)
        text = re.sub(r"(?<![\d.])6\.25(?= ?전쟁)", "육이오", text)
        text = re.sub(r"(?<=\d)(%| ?퍼센트) ?[pP](?![A-Za-z])", "%포인트", text)
        # English numbers: "No.1", "1+1" and the news agency "뉴스1".
        text = re.sub(r"(?<![A-Za-z])(?:No|NO|no|№)[.．]? ?1(?!\d|[.,-]\d)", "넘버 원", text)
        text = re.sub(r"(?<![\d.,+])1\+1(?!\d|[.,+=]\d)", "원 플러스 원", text)
        text = re.sub(r"(?<=뉴스)1(?!\d|[.,]\d)", "원", text)
        # "고2" is the second year of a high school.
        text = re.sub(
            r"(?<![가-힣A-Za-z])([초중고])([1-6])(?![\d.,]|[가-힣]?[개명])",
            lambda m: m[1] + self.language.say("%spellout-cardinal-sinokorean", int(m[2])),
            text,
        )
        text = re.sub(r"(?<![A-Za-z])(?:No|NO|no|№)[.．]? ?(?=\d)", "넘버 ", text)
        text = re.sub(
            r"(?<![\d·])(\d{1,2})·(\d{1,2})(?![\d·])(?! ?(?:%|대|[년월명개세살층회]))", self._day_of_history, text
        )
        # Web pages write days as "20-05-28", and "4+2개월" is a sum.
        text = re.sub(r"(?<![\d./-])([12]\d)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])(?![\d/-])", r"20\1-\2-\3", text)
        text = re.sub(r"(?<!\d)([12]\d{3}\.(?:0[1-9]|1[0-2]))\.(?=[)\]])", r"\1", text)
        text = re.sub(r"(?<=\d)\+(?=\d)", " 플러스 ", text)
        # "2~30명" is "이삼십 명".
        text = re.sub(r"(?<![\d.,~-])([2-8]) ?[~-] ?([3-9])0(?=[만억조명개년분일%여대]|퍼센트)", self._about, text)
        # "1대1 상담", "4대4 농구", and telephones without a code of a city: "문의 398-5209", "1588-1234".
        text = re.sub(r"(?<![\d.])(\d{1,2})대 ?(\d{1,2})(?![\d.]|[가-힣]?대|년)", self._versus, text)
        text = re.sub(r"(?<![\w.-])(\d{3,4}|1[5-9]\d\d)-(\d{4})(?![\d-]|[.,]\d)", self._local, text)
        text = re.sub(r"(\d{1,2})/(\d{1,2})(?= ?분기)", r"\1사", text)
        # "2014. 5. 3." ends with a full stop that belongs to the date.
        return re.sub(
            r"(?<!\d)([12]\d{3})\. ?(0?[1-9]|1[0-2])\. ?(0?[1-9]|[12]\d|3[01])\.(?=\s?[^\s\d])", r"\1. \2. \3", text
        )

    @staticmethod
    def _english_ordinal(found: re.Match[str]) -> str:
        if re.search(
            r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? $", ahead(found.string, found.start())
        ):
            return found[0]
        return ORDINALS[int(found[0][0]) - 1]

    def _about(self, found: re.Match[str]) -> str:
        low, high = int(found[1]), int(found[2])
        return self.digits(f"{low}{high}") + "십" if high == low + 1 else found[0]

    def _versus(self, found: re.Match[str]) -> str:
        return "대".join(self.count(int(number), "", "", "") for number in found.groups())

    def _local(self, found: re.Match[str]) -> str:
        a, b = found.groups()
        called = re.search(rf"(?:{self.calls})[^\d.,]{{0,6}}$", ahead(found.string, found.start()))
        service = re.match(r"1[5689]", a) and len(a) == 4 and not 1500 <= int(b) <= 2100
        odd = (
            len(a) == 3 and int(b) % 100 and int(b) > 1000 and not re.match(r" ?[가-힣%]", found.string[found.end() :])
        )
        return f"{self.digits(a)}, {self.digits(b)}" if called or service or odd else found[0]

    def _day_of_history(self, found: re.Match[str]) -> str:
        """As in "5·18", which is "오일팔", and "12·12" is "십이십이"."""
        if not 1 <= int(found[1]) <= 12 or not 1 <= int(found[2]) <= 31:
            return found[0]
        month, day = int(found[1]), found[2]
        return self.count(month, "", "", "") + ("십이" if day == "12" else self.digits(day))

    def count(self, number: int, digits: str, before: str, after: str) -> str:
        if number == 0:
            return "영"
        if before.rstrip(" -").endswith(("코로나", "감염증", "COVID")) and digits == "19":
            return "일구"
        if len(digits) == 2 and re.match(r" ?학번", after):
            return self.digits(digits)
        # The numbers of the police and of the fire brigade: "119 구급대".
        if digits in {"112", "119"} and re.search(r"신고|구급|소방|전화|긴급", before[-10:] + after[:8]):
            return self.digits(digits)
        if digits == "1" and after.startswith("만"):
            return ""
        if after.lstrip().startswith("월") and number in {6, 10}:
            return {6: "유", 10: "시"}[number]
        if not re.search(r"(?<![가-힣])제 ?$", before) and self.native(number, before, after):
            if number == 1 and re.match(r" ?번째", after):
                return "첫"
            if number < 5 and re.match(r" ?째", after):
                return ("첫", "둘", "셋", "넷")[number - 1]
            return self.language.say("%spellout-cardinal-native-attributive", number)
        return self.language.say("%spellout-cardinal-sinokorean", number)

    @staticmethod
    def native(number: int, before: str, after: str) -> bool:
        if re.match(r" ?장", after) and CHAPTER_OF.search(before):
            return False
        if re.match(r" ?번(?!째)", after) and re.search(r"(?:번호|내선|기호|정답|문항)(?:[은는])? ?$", before):
            return False
        if NATIVE.match(after):
            return number < 100 and not (number > 20 and re.match(r" ?시간", after))
        if re.match(r" ?분", after):
            return (
                number <= 20
                and not re.search(r"시 ?$", before)
                and bool(GUESTS.match(after) or GUESTS_BEFORE.search(before))
            )
        if re.match(r" ?세트", after) and (OF_A_MATCH.match(after) or re.search(r"\d, ?$", before)):
            return False
        if ALL.match(after):
            return number <= 10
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
        if (
            word == self.to
            and a[-1] in NATIVE_ENDS
            and b.rstrip()[-1] not in NATIVE_ENDS
            and re.match(r" ?(?:번|편|장)", after)
        ):
            # "1~28번" are numbers: "일에서 이십팔번".
            a = next(
                (
                    self.language.say("%spellout-cardinal-sinokorean", n)
                    for n in range(1, 21)
                    if self.language.say("%spellout-cardinal-native-attributive", n) == a
                ),
                a,
            )
        if word == self.to and a in {"유", "시"}:
            # "10~12월" is "시월에서 십이월".
            a += "월"
        counter = next((m for what in (NATIVE, SMALL, HOUR, CARS) if (m := what.match(after))), None)
        if word == self.to and counter and a[-1] in NATIVE_ENDS:
            # "두 개에서 세 개", never "두에서 세 개".
            a = f"{a} {counter[0].strip()}"
        return super().joined(a, word, b, after)

    def below_zero(self, said: str, unit: str) -> str:
        return ("영하 " if unit == "°C" else self.minus) + said

    def day(self, year: str, month: int, day: int) -> str:
        said = self.digits(year) if len(year) == 2 and year[0] == "0" else self.count(int(year), "", "", "년")
        return f"{said}년 " + (self.month_day(month, day) if day else f"{self.count(month, '', '', '월')}월")

    def month_day(self, month: int, day: int) -> str:
        return f"{self.count(month, '', '', '월')}월 {self.count(day, '', '', '일')}일"

    def time(self, hour: int, minute: int, second: str | None) -> str:
        said = f"{self.count(hour, '', '', '시')}{' ' if 0 < hour <= 12 else ''}시"
        if minute or second:
            said += f" {self.count(minute, '', '', '분')}분"
        return said + (f" {self.count(int(second), '', '', '초')}초" if second else "")

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}분의 {self.count(a, '', '', '')}"
