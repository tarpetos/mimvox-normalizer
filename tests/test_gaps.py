"""Short forms that no offered reading had right. Without a model the first reading in order is said."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [("pt", 'Ataque normal:"1, 2, 3" (teclado)', 'três"'), ("de", 'Taste="5" drücken', 'fünf"')],
)
def test_a_quote_opened_after_a_sign_is_no_inch_mark(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # Units with a slash.
        ("cs", "Uhání 90 cm/s rychle", "centimetrů za sekundu"),
        ("ru", "составляет 130 л/сек", "в секунду"),
        ("pl", "1 mg/ml", "miligram na mililitr"),
        ("pl", "5 zł/zwierzę/dobę", "za zwierzę za dobę"),
        ("ja", "300kJ/m3高磁力", "三百キロジュール毎立方メートル"),
        ("ja", "送り50mm/min", "五十ミリメートル毎分"),
        ("ja", "10円/ページ", "十円毎ページ"),
        # "Nx" is N times.
        ("cs", "2x rychleji", "dvakrát"),
        ("cs", "1x Válec", "jedna krát"),
        ("cs", "Zobrazeno 45885x", "pětkrát"),
        # Pieces and other units.
        ("cs", "čepičky 8ksNaskladňujeme", "osm kusů Naskladňujeme"),
        ("de", "Kiste à 12 Stk.", "zwölf Stück"),
        ("de", "(91,2 KB)", "Kilobyte"),
        ("ru", "емкостью 4000 мАч.", "миллиампер-часов"),
        ("pl", "do 6000 mkw.", "metrów kwadratowych"),
        ("pl", "lokal 162 m kw. otwarty", "metry kwadratowe"),
        ("cs", "bod (5416 m.n.m.) na", "metrů nad mořem"),
        ("cs", "402 kNm", "kilonewtonmetrů"),
        ("cs", "5 kN", "kilonewtonů"),
        ("tr", "8 MM mineli", "milimetre"),
        ("ja", "1.8ohm", "一点八オーム"),
        ("ko", "시속 50mph까지", "오십 마일"),
        ("ko", "101 ° F 이상", "화씨 백일"),
        # Money and words that follow a number at once.
        ("cs", "asi 6 miliard Kč a", "miliard korun"),
        ("pl", "koszt $61.99 za", "dolarów dziewięćdziesiąt dziewięć centów"),
        ("pl", "to 74,29 PLN", "złote dwadzieścia dziewięć groszy"),
        ("tr", "300TLdevlet", "lira devlet"),
        ("tr", "1k$ bonus", "bin dolar"),
        # Zeros after the point: none for a unit, kept inside a number.
        ("pl", "a 1664.00 m²", "cztery metry kwadratowe"),
        ("pl", "o 32,01 m²", "przecinek zerem jednym"),
        # ":00", and minutes are no ordinals.
        ("ru", "Начало в 20:00.", "ноль ноль."),
        ("cs", "od 15:00", "nula nula"),
        ("ru", "в 9:00 утра", "девятая утра"),
        # Words glued to numbers and abbreviations.
        ("ru", "ул. Невского, д.14", "дом четырнадцат"),
        ("ru", "сети 5G", "пять джи"),
        ("ru", "дети 4 «Б» класса", "четвёртого бэ класса"),
        ("pl", "1991, s.378.", "strona"),
        ("pl", "latach 80-tych", "osiemdziesiątych"),
        ("pl", "szafka 10 calowa", "dziesięciocalowa"),
        ("cs", "90tých let", "Devadesátých"),
        ("cs", "Bylo mi 21 let", "dvacet jedna let"),
        ("cs", "trh 21,67 %", "jedna celých"),
        ("cs", "No. 8 Grey", "číslo osm"),
        ("ko", "새로운 3D 그래픽", "삼디"),
        ("ko", "대파 1뿌리", "한 뿌리"),
        ("tr", "720p olarak", "yirmi pe"),
        ("tr", '43"üncü sırada', "üçüncü"),
        # Dates and ranges.
        ("ru", "21 Апр 2017", "семнадцатого года"),
        ("pl", "Czas 3-6 dni", " do "),
        ("ja", "Posted at 7月 02, 2015", "二千十五年七月二日"),
        ("ja", "2020,Jul,10", "二千二十年七月十日"),
        ("ja", "単行本 – 2007/7", "二千七年七月"),
        ("ja", "5000P～10000P", "ポイントから"),
        ("ja", "第1話～第18話", "第一話から第十八話"),
        # Numbers of places and names.
        ("ja", "住所：〒179-0073", "一七九の〇〇七三"),
        ("ja", "字鎌先1－51", "一の五十一"),
        ("ja", "1stミニアルバム", "ファースト"),
        ("ko", "149*210mm", "곱하기"),
    ],
)
def test_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


def test_a_sign_written_without_its_space():
    """German knows "US $"; "US$ 7" in a text must not break the reading."""
    assert "sieben Dollar" in Reader(Language("de")).read("Preis US$ 7.")
