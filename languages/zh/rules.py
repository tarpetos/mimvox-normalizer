"""Mandarin Chinese: 二 or 两, years digit by digit, and the words of a text in traditional letters."""

import re
from typing import TYPE_CHECKING, ClassVar

from mimvox_normalizer import east_asian
from mimvox_normalizer.east_asian import DASH, OTHER

if TYPE_CHECKING:
    from mimvox_normalizer.rules import Found

# Before these 2 is 二, and before every other word 两: "二月", "二楼", but "两个", "两年".
SECOND = re.compile(
    r"月|日|号(?!人)|號(?!人)|[楼樓]|[级級]|期|区|區|班(?!次)|季度|年[级級]|维|維|次元|元[一二三论論]|代|等|[战戰]|胎|本|手(?![机機](?!械))|审|審|路"
    r"|[线線]|进制|進制|[队隊]|院|[环環]|中(?![队隊])|[的是和与與或及、比至到就在第]|甲|品|[点點][一二三四五六七八九〇零]|航站|合一|[选選]一"
    r"|[幢栋棟]\d|平台|了|攻略|手游|下[载載]|官[网網]|以[上下]|[没沒]有|表示",
)
# After these words 2 is a name and no count: "周二", "初二", "光绪二年".
NAMED = re.compile(
    r"(?:(?:[周週初老大不高研]|星期|[礼禮]拜)|(?:光[绪緒]|康熙|乾隆|嘉[庆慶]|[咸鹹]丰|同治|宣[统統]|雍正|道光|[万萬][历曆]|洪武"
    r"|永[乐樂]|[贞貞][观觀]|[开開]元|昭和|平成|令和|明治|大正|[民建][国國]))$"
)
# After these words a number such as 2014 is a count, elsewhere a year: "2014人", but "2014世界杯".
# "2019台湾" and "2019美国" are a year and a country, but "2019美元" is money.
WORDS = (
    r" ?(?:[个個人名位元块塊家辆輛次条條只隻件吨噸米斤克天月小分秒号號平公"
    r"厘毫里亩畝倍票场場部套户戶所座张張本篇字度点點多余餘万萬亿億股"
    r"支片间間层層岁歲例宗起项項]|台(?![湾灣北])|日(?![本语語])|[港美欧歐英日韩韓](?=[元币幣镑鎊]))"
)
COUNTED = re.compile(WORDS + r"|[A-Za-z%°]")
NAMED_COUNT = re.compile(WORDS)
# "© 2022", "Copyright 2003 - 2017"
COPY = re.compile(r"(?:©|\(c\)|copyright|版权所有|版權所有)\W*$", re.IGNORECASE)
# Letters that only traditional Chinese has.
TRADITIONAL = re.compile(
    "[個歲號萬億點兩們這來時為與說對會學國開後發過還進長間問題車東見養隻貓門關電話書買賣錢將當從樣實際應該讓沒給經濟業務員報導變體聽"
    "觀眾華區議處總統動場廠產機構運輸達選舉結銀圖館鐵雙歡樂難記錄語詞習飛魚鳥馬黃龍齊麼嗎氣溫熱風雲戰爭勝負傷藥醫師檢驗項條單價賽隊級屆樓層]"
)
TO_TRADITIONAL = str.maketrans("两点万亿负温摄华后数码马镑欧厘", "兩點萬億負溫攝華後數碼馬鎊歐釐")
YEARS = re.compile(r"年(?!前|期|[历歷]史|的[历歷]史|[来來]|[间間]|以[上来來前]|之[久前]|多|左右|的[时時][间間光])")


class Rules(east_asian.Rules):
    to, score, times, minus, point, zero, pause = "到", "比", "乘", "负", "点", "零", "，"
    hyphen = "杠"
    counted = "个"
    calls = (
        r"[电電][话話]|[热熱][线線]|[传傳]真|手[机機][号號]|[帐账帳賬][号號]|[编編][号號]|ICP[备備证證]|[邮郵][编編]"
        r"|QQ群?|微信|TEL|Tel|tel|FAX|[号號][码碼]|[证證][号號]|端口"
    )
    parts = r"[个個杯寸处處强強量部以左的]|比例|[决決][赛賽]|多|[页頁]|包|大?匙|步"
    about = r"[约約近的占佔达達过過]|[评評]分|步[骤驟]|[页頁]"
    cold = r"[度点點元倍级級层層楼樓]|[万億亿萬]"
    since = "起|今天|今日|目前|[现現]在|至今"
    spaced = (
        "[个個人名位元块塊条條只隻件年月日号號点點分小秒米公斤克吨噸岁歲次家辆輛张張本篇层層楼樓页頁倍万萬亿億百千台部种種天周週期度级級届屆"
        "集章回篇款项項场場间間起例把套支片瓶杯盒包所座组組倍折%]"
    )
    seasons = r"[赛賽]季|[财財][报報年]|[学學]年"
    ratio = r"的?(?:比例|[宽寬][高屏]|[画畫]面)"
    numbered = r"号|號|[歼轰运直辽苏图]|米格|[东東][风風]"
    short_years = True
    zero_of_minutes = True
    names_by_digits = True
    per = "{}每{}"
    glued = r"[点點]|[周週]年|小[时時]|平[米方]|年(?![级級])|月|日(?!本)|[元岁歲%]|分[钟鐘]|[万亿萬億]"
    scales = "百千万亿萬億"
    scored = (
        r"比分|[战戰][胜勝平]|[击擊][败敗]|[负負]于|[负負]於|取[胜勝]|大[胜勝]|小[胜勝]"
        r"|[险險][胜勝]|不[敌敵]|[总總]比分|[逼战戰]平|完[胜勝]|横[扫掃]"
    )
    padded = r"[月日时時点點分秒号號]"
    books = (
        r"福音|[创創]世[记記]|出埃及[记記]|利未[记記]|民[数數][记記]|申命[记記]|[诗詩]篇|箴言|以[赛賽][亚亞][书書]|耶利米[书書]|但以理[书書]|使徒行[传傳]"
        r"|[罗羅][马馬][书書]|哥林多[前后後][书書]|加拉太[书書]|以弗所[书書]|腓立比[书書]|[启啟]示[录錄]|希伯[来來][书書]|彼得[前后後][书書]"
    )
    verse = ("章", "节")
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
        "power-horsepower": "马力",
        "length-mile": "英里",
        "x-milliampere-hour": "毫安时",
        "x-ohm": "欧",
        "x-pascal": "帕",
        "x-decibel": "分贝",
        "x-megabit": "兆",
        "x-gigabit": "G",
        "x-percentage-point": "{}个百分点",
        "x-gigawatt-hour": "吉瓦时",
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
        text = re.sub(r"(?<![\d-])([12]\d{3}-[01]\d-[0-3]\d)(?=[0-2]\d:[0-5]\d)", r"\1 ", text)
        text = re.sub(r"(?<![\d:])([0-2]?\d:[0-5]\d)(?=(?:1[0-2]|[1-9])月)", r"\1 ", text)
        text = re.sub(r"(?<!\d)(\d\d)(?=[xX×*]{2}年)", lambda m: self.digits(m[1]), text)
        # "9·11事件", "5·12地震"
        text = re.sub(r"(?<![\d·])([1-9])[·•](\d\d)(?![\d·%])", lambda m: self.digits(m[1] + m[2]), text)
        text = re.sub(r"第[(（]?(\d+)/(\d+)[)）]?([页頁])", r"第\1\3，共\2\3", text)
        # "最大生命+75"; but "+86 138 0000 0000" is a telephone and "T+0" a name.
        text = re.sub(r"(?<![A-Za-z\d+])\+(?=\d{1,3}(?:\.\d+)?(?!\d|[ -]\d))", "加", text)
        text = re.sub(r"(?<=\d)\+(?=[位例家人个個名种種款件台项項篇])", "多", text)
        # "280元/人", "100公里/小时"
        return re.sub(
            r"(\d ?[a-zA-Z$%²³一-鿿]{0,3})(?<![\d月日年])/(?=[人天日月年次件吨噸斤个個只張张米盎小公平千克份晚位台])",
            r"\1每",
            text,
        )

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
            named = NAMED.search(before) and not re.match(r"[个個次天小名位倍]", after)
            return (
                "两"
                if two and not named and not re.search(r"第[\d、,，和至到~-]*$", before) and not SECOND.match(after)
                else "二"
            )
        if re.search(r"第[\d、,，和至到~-]*$", before) or number == 200:
            return self.language.say("%spellout-cardinal", number)
        return self.language.say("%spellout-cardinal-alternate2", number)

    def digits(self, digits: str) -> str:
        return "".join("零一二三四五六七八九"[int(d)] for d in digits)

    @staticmethod
    def _by_digits(number: int, digits: str, before: str, after: str) -> bool:
        """Years, birth years such as "90后" and numbers for calling."""
        if not digits.isdecimal() or re.search(r"第 ?$", before):
            return False
        if (
            re.search(r"公元前?$", before)
            and (len(digits) > 2 or before[-1] == "前")
            and re.match(r"年|至|到|$|[-~～]", after)
        ):
            return True
        if re.search(r"(?:[价價]值?|售|[仅僅只]需|只要)$", before):
            return False
        if (len(digits) == 2 and digits[1] != "0" and after.startswith("折")) or (
            digits in {"211", "985"} and re.match(r"工程|[高院名]校|大[学學]|重[点點]", after)
        ):
            return True
        if len(digits) in {3, 4} and re.match(r"[pP](?![A-Za-z])", after):
            return True
        # A room: "1709室"; an alarm number: "911呼叫".
        # (but "酒店有300室" is a count: a building, floor or letter must stand before it.)
        if len(digits) in {3, 4} and re.match(r"室|号房|號房", after):
            return bool(re.search(r"[栋棟幢座楼樓层層元厦廈院区區]$|[A-Za-z][- ]?$|\d-$", before)) or after[0] != "室"
        if digits == "911" and re.match(r"呼叫|报警|報警|事件|恐[怖袭襲]", after):
            return True
        if len(digits) == 4 and COPY.search(before) and 1900 <= number <= 2100:
            return True
        if len(digits) == 4 and 2100 < number < 5000 and number % 100 and YEARS.match(after):
            # A year of the future: "来到了3002年的高科技时代".
            return True
        if len(digits) == 4 and 1000 <= number <= 2100:
            if after.startswith("年"):
                year = not re.match(r"年[级級]", after) and (
                    (number > 1900 and number != 2000) or bool(YEARS.match(after))
                )
                # How long something takes is a count: "连续工作1000年".
                last = re.search(r"[工作活等待熬]$", before)
                # "工作2015年开始" is a year, "工作2015年了" is how long.
                if last and 1900 <= number <= 2100 and not re.match(r"年[了多个個]", after):
                    last = None
                return year and not last and not (number % 1000 == 0 and not YEARS.match(after))
            return number >= 1900 and bool(
                re.match(r"[款版届屆]|[赛賽]季|[财財]年|[-–—~～至到/] ?(?:19|20)?\d\d(?:年|[赛賽]季)", after)
                or (number % 100 and not COUNTED.match(after))
            )
        if len(digits) == 2 and re.match(r"[级級届屆]", after):
            return 70 <= number <= 99
        if len(digits) == 2 and after.startswith("年") and not re.search(r"[民建][国國] ?$", before):
            return 70 <= number <= 99 and YEARS.match(after) is not None and not after.startswith(("年代", "年的"))
        if len(digits) == 3 and re.match(r" ?[国國省县縣]道", after):
            return True
        if len(digits) == 2 and re.match(r"(?:[、和与與/]\d[05])*[后後](?!来|來|天|年)", after):
            return digits[1] in "05" and (number >= 50 or number < 20)
        # 12306 needs a word of calling near it, or brackets alone: "价格是12306元" is a count.
        if digits == "12306":
            return bool(
                re.search(r"[电電][话話]|[热熱][线線]|[拨撥]打?|打|[网網]站|客服|[报報]警$", before[-8:] + after[:6])
                or (re.search(r"[(（\[【]$", before) and re.match(r"[)）\]】]", after))
            )
        return digits in {"110", "119", "120", "122", "12315", "12345"} and bool(
            re.search(r"[拨撥]打?|打|[报報]警|[热熱][线線]|[电電][话話]", before)
        )

    def half_of_day(self, hour: int) -> str:
        return next(
            name for end, name in ((5, "凌晨"), (12, "上午"), (13, "中午"), (18, "下午"), (24, "晚上")) if hour < end
        )

    def season(self, a: str, b: str) -> str:
        return self.digits(a) + self.digits(b)

    def _range(self, m: re.Match[str], before: str, after: str, first: str, last: str) -> str:
        a, b = m["a"], m["b"]
        if (
            not (first or last or NAMED_COUNT.match(after))
            and all(re.fullmatch(r"19\d\d|20[0-4]\d", n) for n in (a, b))
            and a < b
        ):
            return self.digits(a) + self.to + self.digits(b)
        if not last and m["to"] in DASH and re.search(r"第$", before) and a[0] != "0" and float(b) < float(a):
            return f"{super().count(int(a), a, '', '')}{self.hyphen}{super().count(int(b), b, '', '')}"
        return super()._range(m, before, after, first, last)

    def below_zero(self, said: str, unit: str) -> str:
        return ("零下" if unit in {"°C", "°", "°F"} else self.minus) + said

    def time(self, hour: int, minute: int, second: str | None) -> str:
        said = f"{self.count(hour, '', '', '点')}点"
        if minute or second:
            said += f"{'零' if 0 < minute < 10 else ''}{self.count(minute, '', '', '月')}分"
        return said + (f"{self.count(int(second), '', '', '月')}秒" if second else "")

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}分之{self.count(a, '', '', '')}"
