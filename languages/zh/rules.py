"""Mandarin Chinese: 二 or 两, years digit by digit, and the words of a text in traditional letters."""

import re
from typing import TYPE_CHECKING, ClassVar

from mimvox_normalizer import east_asian
from mimvox_normalizer.east_asian import OTHER

if TYPE_CHECKING:
    from mimvox_normalizer.rules import Found

# Before these 2 is 二, and before every other word 两: "二月", "二楼", but "两个", "两年".
SECOND = re.compile(
    r"月|日|号(?!人)|號(?!人)|[楼樓]|[级級]|期|区|區|班(?!次)|季度|年[级級]|维|維|次元|元[一二三论論]|代|等|[战戰]|胎|本|手(?![机機])|审|審|路"
    r"|[线線]|进制|進制|[队隊]|院|[环環]|中(?![队隊])|[的是和与與或及、比至到就在第]|甲|品|[点點][一二三四五六七八九〇零]|航站|合一|[选選]一"
    r"|以[上下]|[没沒]有|表示",
)
# After these words a number such as 2014 is a count, elsewhere a year: "2014人", but "2014世界杯".
COUNTED = re.compile(
    r" ?(?:[个個人名位元块塊家辆輛次条條只隻件吨噸米斤克天日月小分秒号號平公"
    r"厘毫里亩畝倍票场場部套户戶所座张張本篇字度点點多余餘万萬亿億股"
    r"支片台间間层層岁歲例宗起项項港美欧歐英日韩韓]|[A-Za-z%°])"
)
# Letters that only traditional Chinese has.
TRADITIONAL = re.compile(
    "[個歲號萬億點兩們這來時為與說對會學國開後發過還進長間問題車東見養隻貓門關電話書買賣錢將當從樣實際應該讓沒給經濟業務員報導變體聽"
    "觀眾華區議處總統動場廠產機構運輸達選舉結銀圖館鐵雙歡樂難記錄語詞習飛魚鳥馬黃龍齊麼嗎氣溫熱風雲戰爭勝負傷藥醫師檢驗項條單價賽隊級屆樓層]"
)
TO_TRADITIONAL = str.maketrans("两点万亿负温摄华后数码马镑欧厘", "兩點萬億負溫攝華後數碼馬鎊歐釐")
YEARS = re.compile(r"年(?!前|[历歷]史|的[历歷]史|[来來]|[间間]|以[上来來前]|之[久前]|多|左右|的[时時][间間光])")


class Rules(east_asian.Rules):
    to, score, times, minus, point, zero, pause = "到", "比", "乘", "负", "点", "零", "，"
    hyphen = "杠"
    scales = "百千万亿萬億"
    scored = (
        r"比分|[战戰][胜勝平]|[击擊][败敗]|[负負]于|[负負]於|取[胜勝]|大[胜勝]|小[胜勝]"
        r"|[险險][胜勝]|不[敌敵]|[总總]比分|[逼战戰]平|完[胜勝]|横[扫掃]"
    )
    padded = r"[月日时時点點分秒号號]"
    parts_of_day = "上午|下午|晚上|中午|早上|凌晨|次日"
    units: ClassVar[dict[str, str]] = {
        "concentr-percent": "百分之{}",
        "concentr-permille": "千分之{}",
        "mass-tonne": "吨",
        "duration-second": "秒",
        "power-watt": "瓦",
        "power-megawatt": "兆瓦",
        "electric-volt": "伏",
        "energy-calorie": "卡",
        "digital-kilobyte": "KB",
        "digital-megabyte": "兆",
        "digital-gigabyte": "G",
        "digital-terabyte": "T",
        "pressure-hectopascal": "百帕",
        "pressure-megapascal": "兆帕",
        "speed-kilometer-per-hour": "公里每小时",
        "speed-meter-per-second": "米每秒",
    }
    money: ClassVar[dict[str, str]] = {
        "¥": "元",
        "￥": "元",
        "RMB": "元",
        "CNY": "元",
        "$": "美元",
        "US$": "美元",
        "USD": "美元",
        "€": "欧元",
        "EUR": "欧元",
        "£": "英镑",
        "GBP": "英镑",
        "HK$": "港元",
        "HKD": "港元",
        "NT$": "新台币{}元",
        "NTD": "新台币{}元",
        "₩": "韩元",
        "JPY": "日元",
    }

    def prepare(self, text: str) -> str:
        text = re.sub(r"(?<![A-Za-z])(?:No|NO|no)[.．] ?(?=\d)", "第", super().prepare(text))
        return re.sub(r"(?<=第)[IVX]+(?![A-Za-z])", lambda m: ROMANS.get(m[0], m[0]), text)

    def fixed(self, text: str) -> list[Found]:
        out = super().fixed(text)
        if TRADITIONAL.search(text):
            out = [place._replace(said=place.said.translate(TO_TRADITIONAL)) for place in out]
        return out

    def count(self, number: int, digits: str, before: str, after: str) -> str:
        if self._by_digits(number, digits, before, after):
            return self.digits(digits)
        if number >= 10**12:
            whole, rest = divmod(number, 10**8)
            less = "零" if 0 < rest < 10**7 else ""
            return f"{self.count(whole, '', '', '亿')}亿{less}{self.count(rest, '', '', '') if rest else ''}"
        if number == 2:
            two = re.match(OTHER, after) and not re.match(r"[，。！？；：）」』】》、…\s]", after)
            return "两" if two and not re.search(r"第[\d、,，和至到~-]*$", before) and not SECOND.match(after) else "二"
        if re.search(r"第[\d、,，和至到~-]*$", before) or number == 200:
            return self.language.say("%spellout-cardinal", number)
        return self.language.say("%spellout-cardinal-alternate2", number)

    def digits(self, digits: str) -> str:
        return "".join("零一二三四五六七八九"[int(d)] for d in digits)

    @staticmethod
    def _by_digits(number: int, digits: str, before: str, after: str) -> bool:
        """Years, birth years such as "90后" and numbers for calling."""
        if not digits.isdecimal():
            return False
        if before.endswith("公元前") and after.startswith("年"):
            return True
        if len(digits) == 4 and 1000 <= number <= 2100:
            if after.startswith("年"):
                year = not re.match(r"年[级級]", after) and (
                    (number > 1900 and number != 2000) or bool(YEARS.match(after))
                )
                return year and not (number % 1000 == 0 and not YEARS.match(after))
            return number >= 1900 and bool(
                re.match(r"[款版届屆]|[赛賽]季|[财財]年|[-–—~～至到/] ?(?:19|20)?\d\d(?:年|[赛賽]季)", after)
                or (number % 100 and not COUNTED.match(after))
            )
        if len(digits) == 2 and re.match(r"[级級届屆]", after):
            return 70 <= number <= 99
        if len(digits) == 2 and after.startswith("年"):
            return 70 <= number <= 99 and YEARS.match(after) is not None and not after.startswith(("年代", "年的"))
        if len(digits) == 2 and re.match(r"[后後](?!来|來|天|年)", after):
            return digits[1] in "05" and (number >= 50 or number < 20)
        return digits in {"110", "119", "120", "122", "12306", "12315", "12345"} and bool(
            re.search(r"[拨撥]打?|打|[报報]警|[热熱][线線]|[电電][话話]", before)
        )

    def below_zero(self, said: str, unit: str) -> str:
        return ("零下" if unit in {"°C", "°", "°F"} else self.minus) + said

    def time(self, hour: int, minute: int, second: str | None) -> str:
        said = f"{self.count(hour, '', '', '点')}点"
        if minute or second:
            said += f"{'零' if 0 < minute < 10 else ''}{self.count(minute, '', '', '月')}分"
        return said + (f"{self.count(int(second), '', '', '月')}秒" if second else "")

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}分之{self.count(a, '', '', '')}"


ROMANS = {"I": "一", "II": "二", "III": "三", "IV": "四", "V": "五", "VI": "六"}
ROMANS |= {"VII": "七", "VIII": "八", "IX": "九", "X": "十", "XI": "十一", "XII": "十二"}
