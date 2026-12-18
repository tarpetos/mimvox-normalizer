"""Japanese: numbers in kanji, which leave the reading ("ひとり", "ついたち") to the one who speaks."""

import re
from typing import ClassVar

from mimvox_normalizer import east_asian


class Rules(east_asian.Rules):
    to, score, times, minus, point, zero, pause = "から", "対", "かける", "マイナス", "点", "ゼロ", "、"
    hyphen = "の"
    scales = "百千万億兆"
    scored = r"勝|敗|破|下し|スコア|引き分け|ドロー|で迎え"
    padded = r"[月日時分秒号]"
    street = r"丁目|[町台丘]|番地"
    parts_of_day = "午前|午後|朝|夜|翌"
    slash_dates = True
    units: ClassVar[dict[str, str]] = {
        "length-foot": "フィート",
        "temperature-celsius": "度",
        "temperature-fahrenheit": "華氏{}度",
        "volume-milliliter": "ミリリットル",
        "speed-kilometer-per-hour": "キロメートル毎時",
        "speed-meter-per-second": "メートル毎秒",
    }
    money: ClassVar[dict[str, str]] = {
        "¥": "円",
        "￥": "円",
        "JPY": "円",
        "$": "ドル",
        "US$": "米ドル",
        "USD": "米ドル",
        "€": "ユーロ",
        "EUR": "ユーロ",
        "£": "ポンド",
        "GBP": "ポンド",
        "₩": "ウォン",
        "NT$": "台湾ドル",
        "HK$": "香港ドル",
    }

    def prepare(self, text: str) -> str:
        return re.sub(r"(?<![A-Za-z])(?:No|NO|no|№)[.．]? ?(?=\d)", "ナンバー", super().prepare(text))

    def count(self, number: int, digits: str, _before: str, after: str) -> str:
        if not number:
            return "零" if digits[:2] == "0." or re.match(r"[.時分秒点度]", after) else "ゼロ"
        said = self.language.say(self.language.first, number)
        # "千万" alone is "一千万", but "二千万" and "千二百万" stay.
        return re.sub(r"(?<![二三四五六七八九])千(?=[万億兆])", "一千", said + after[:1])[: -1 if after else None]

    def digits(self, digits: str) -> str:
        return "".join("ゼロ" if d == "0" else "一二三四五六七八九"[int(d) - 1] for d in digits)

    def time(self, hour: int, minute: int, second: str | None) -> str:
        said = f"{self.count(hour, '', '', '時')}時"
        if minute or second:
            said += f"{self.count(minute, '', '', '分')}分"
        return said + (f"{self.count(int(second), '', '', '秒')}秒" if second else "")

    def fraction(self, a: int, b: int) -> str:
        return f"{self.count(b, '', '', '')}分の{self.count(a, '', '', '')}"
