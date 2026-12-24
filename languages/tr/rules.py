"""Turkish writes the ending of a number after an apostrophe: "2014'te" is "iki bin on dörtte"."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import LETTER, Found, ahead
from mimvox_normalizer.written import from_roman, roman

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

BACK, FRONT = "aıou", "eiöü"
HARD = "çfhkpsşt"
HIGH = {**dict.fromkeys("aı", "ı"), **dict.fromkeys("ei", "i"), **dict.fromkeys("ou", "u"), **dict.fromkeys("öü", "ü")}
ORDINAL = re.compile(r"[ıiuü]?nc[ıiuü](.*)")
# Borrowed words that take front vowels after a back one.
SOFT = ("saat", "gol")
DATE_RANGE = re.compile(r"(?<![\d.])(\d{1,2}\.\d{1,2}\.\d{4})[-–](?=\d{1,2}\.\d{1,2}\.\d{4}(?!\d))")
# "29/03.2020": a day, a month and a year with two different marks between them.
MIXED_DATE = re.compile(r"(?<![\w./-])(\d{1,2})([./-])(\d{1,2})(?!\2)[./-](\d{4})(?!\w|/\S|[.,]\d)")
# "1/28/2003" has the month first, as there is no month 28.
MONTH_FIRST = re.compile(r"(?<![\w./-])(0?[1-9]|1[0-2])/(1[3-9]|2\d|3[01])/((?:19|20)\d\d)(?!\w|/\S|[.,]\d)")
# The first three letters of each month: "25.Ağu.11", "3 Kas 2020".
MONTH_ABBR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]

# Short forms of a chat that mean nothing else.
CHAT = rules.pairs(
    "slm=selam, nbr=naber, tmm=tamam, tşk=teşekkürler, tşkler=teşekkürler, tskler=teşekkürler, mrb=merhaba, "
    "mrhb=merhaba, bnm=benim, snn=senin, cnm=canım, grş=görüşürüz, grşrz=görüşürüz, inş=inşallah, kdr=kadar, "
    "nslsn=nasılsın, nslsnz=nasılsınız, bşy=bir şey, tlf=telefon, msj=mesaj, ltf=lütfen, ltfn=lütfen, "
    "kib=kendine iyi bak, knk=kanka, krdş=kardeş, snra=sonra, yrn=yarın, bgn=bugün, pzt=pazartesi, çrş=çarşamba, "
    "çarş=çarşamba, prş=perşembe, cmt=cumartesi, cts=cumartesi, bknz=bakınız, svyrm=seviyorum, hrkse=herkese, "
    "gnydn=günaydın"
)
DAYS = {"Pzt": "Pazartesi", "Pts": "Pazartesi", "Sal": "Salı", "Çar": "Çarşamba", "Çrş": "Çarşamba", "Per": "Perşembe"}
DAYS |= {"Prş": "Perşembe", "Cum": "Cuma", "Cmt": "Cumartesi", "Cts": "Cumartesi", "Paz": "Pazar"}
DAY = "|".join(DAYS)
WEEKDAY = "Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar"
# "Pzt-Cum", and one of them alone before a time or with its full stop: "Paz 14:00", "Cum. akşam".
DAY_SPAN = re.compile(rf"(?<![\w.-])({DAY})\.?( ?[-–] ?| ve )({DAY}|{WEEKDAY})(?![\w-])\.?")
DAY_ALONE = re.compile(rf"(?<![\w.-])({DAY})(?:\.(?= \w)|(?= \d{{1,2}}[:.]\d\d(?!\d)))")
PART_OF_DAY = r"(?i:sabah|sabahı|akşam|akşamı|öğlen|öğle|öğleden sonra|gece|gecesi|ikindi)"
UNITS = (
    r"(?:[%€$₺°]|(?:TL|lira|kuruş|dolar|avro|euro|bin|milyon|milyar|kilo|k?g|gr|gram|k?m|cm|metre|puan"
    r"|derece|litre|lt|oran|kat)\w*(?!\w))"
)
RIDE = (
    r"(?:otobüs|vapur|tren|uça[ğk]|seans|servis|ders|toplantı|maç|feribot|metro(?!k)|uçuş|randevu|matine"
    r"|sefer|haberler|namaz)"
    r"(?!l[ae]r)\w*"
)
# "sabah 6.45 otobüsü", "7.45 vapuru": a full stop between the hour and the minutes.
CLOCK = re.compile(rf"(?<![\w.,/%])(0?\d|1\d|2[0-3])\.([0-5]\d)(?!\d|[.,/]\d| ?{UNITS})(?P<ride>(?= {RIDE}))?")
AT_DAY = re.compile(rf"(?<!\w){PART_OF_DAY} $")
# "20.01'e ertelendi", "27.12 günü": a day and a month.
DATED = re.compile(
    r"(?<![\w.,/%-])(0?[1-9]|[12]\d|3[01])\.(0[1-9]|1[0-2])(?:(?P<word>(?= (?:günü|tarihi|tarihli|akşamı|sabahı|gecesi"
    rf"|{WEEKDAY})(?!\w)|(?= tarihin)))|'(?P<suffix>de|da|te|ta|den|dan|ten|tan|e|a|ye|ya|ne|na)(?!\w))"
)
HOUR = re.compile(
    rf"(?i)(?<!\w)(?:saat\w*:?|{PART_OF_DAY}|yüzde|versiyon|sürüm|bölüm|madde"
    r"|şekil|tablo|resim|grafik|çizelge|denklem|kısım|konu|başlık|ek|no:?) $"
)
LAST_HOUR = 23
# "Bakara suresi 216. Ayeti", "123. Sk.": a noun with a capital after an ordinal, never the first word of a sentence.
ORDINAL_NOUN = re.compile(
    r"(?:(?<=\w )|(?<=Mh\. )|(?<=Mah\. ))(\d{1,4})\. ?(?=(?:Ayet|Madde|Bölüm|Cilt|Fıkra|Bent|Yüzyıl|Dönem"
    r"|Sınıf|Kat|Gün|Yıl|Sayfa|Baskı|Kısım|Kısm|Hafta"
    r"|Sezon|Etap|Grup|Cad|Sok|Alay|Tümen|Kolordu|Dair|Asliye|Ağır Ceza|Noter|İcra|Sulh|Hukuk|Olağan"
    r"|Yıldönümü|Kongre|Bas[ıi]m)"
    r"(?!l[ae]r)\w*|S[kn]\.|C[dn]\.)"
)
# "20260114 no'lu", "fatura no: 20260114": nobody counts them.
CODE = re.compile(
    r"(?<![\w.,/-])(\d{6,8})(?<!000) ?'?(?:no'?lu|nolu|numaralı)(?!\w)"
    r"|(?i:(?<!\w)(no|numara(?:sı)?)[:.]? ?)(\d{6,8})(?<!000)(?!\w|[.,]\d)"
)
VOLTS = r"(?:1[,.]5|3|3[,.]3|3[,.]7|5|6|9|12|19|24|36|48|110|220|230|240|380|400)"
# How the text is written in one way before numbers are looked for.
WRITTEN = (
    (rf"{rules.CHAT_START}([Tt])şk (?=eder|ettim)", r"\1eşekkür "),
    (r"(?<!\w)([İi])nş\.(?= [a-zçğıöşü])", r"\1nşallah"),
    (r"(?<!\w)([Tt])lf\.?(?=:? ?\(?\+?\d)", r"\1elefon"),
    rules.chat(CHAT),
    (r"(?<!\w)M\.? ?Ö\.?(?= ?\d)", "milattan önce"),
    (r"(?<!\w)M\. ?S\.?(?= ?\d)", "milattan sonra"),
    (r"(?<!\w)İ\.? ?Ö\.?(?= ?\d)", "İsa'dan önce"),
    (r"(?<!\w)İ\. ?S\.?(?= ?\d)", "İsa'dan sonra"),
    (r"(?<!\w)m\.ö\.?(?= ?\d)", "milattan önce"),
    (r"(?<!\w)m\.s\.?(?= ?\d)", "milattan sonra"),
    (r"(?<!\w)M\.Ö\.?(?!\w)", "milattan önce"),
    (r"(?<![\w.,/%-])(\d)\.(1[3-9]|[2-5]\d)(?='[dt][ea](?:n|ki)?(?!\w))", r"\1:\2"),
    # "14:00 te mi", "saat 14:00 de": the ending stands apart.
    (r"(?<=\d) (?=t[ea](?:n|ki)?(?!\w))", "'"),
    (r"(?i)(?<!\w)(saat \d{1,2}(?:[:.]\d\d)?) (?=d[ea](?:n|ki)?(?!\w))", r"\1'"),
    # Streets, rooms, pages.
    (r"(?<=\w )Cd\.", "Caddesi"),
    (r"(?<=\w )M[ha]h?\.(?= )", "Mahallesi"),
    (r"(?<!\w)(?:[Ss]yf?|[Ss]f)\.? ?(?=\d)", "sayfa "),
    (r"((?:No|no): ?\d+\w?(?:,? D(?:aire)?: ?\d+)?,? )K: ?(?=\d)", r"\1kat "),
    (r"(?<!\w)max\.?(?= \d)|(?<!\w)maks\.?(?= \d)", "maksimum"),
    (r"(?<!\w)M(?:ax\.|aks\.?)(?= \d)", "Maksimum"),
    (r"(?<!\w)([Mm])in\.(?= \d)", r"\1inimum"),
    (r"(?<=\d )ad\.(?= \w)", "adet"),
    # Units after a word, after a number with zeros, and those without a word of their own.
    (r"(?i:(?<!\w)((?:yarım|bir|çeyrek|kaç|her|buçuk|birkaç|[½¼¾]|1/2|1/4|3/4) ?))kg(?![\w'/²])", r"\1kilo"),
    (r"(?i:(?<!\w)((?:yarım|bir|kaç|her|buçuk|birkaç) ))km(?![\w'/²])", r"\1kilometre"),
    (r"(?<!\d )(?<![\w½¼¾])kg(?= (?:fiyat|başına|cinsinden))", "kilo"),
    (r"(?<!\d )(?<![\w½¼¾])km(?= (?:başına|cinsinden))", "kilometre"),
    (r"(?<=[a-zçğıöşü] )[kK][wW]h(?![\w'/])", "kilovatsaat"),
    (r"(?<=[a-zçğıöşü] )km/(?:h|sa|saat)(?![\w'])", "kilometre bölü saat"),
    (r"(?<![\w.,])(0\d{2,}) ?[kK][wW]h(?![\w'/])", r"\1 kilovatsaat"),
    (r"(?<![\w.,])(0\d{2,}) ?m[³3](?![\w'/])", r"\1 metreküp"),
    (r"(?<=\d) ?(?:rpm|RPM|d/dk|dev/dk)(?![\w'])", " devir"),
    (rf"(?<![\w.,/-])({VOLTS}) ?[vV] ?[/,]? ?(\d{{1,2}}(?:[.,]\d)?) ?A(?![\w'])", r"\1 volt \2 amper"),
    (rf"(?<![\w.,/-])({VOLTS})v(?!\w)", r"\1 V"),
    # Signs.
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+\+(?![\w+])", r"\1 artı artı artı"),
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+(?![\w+])", r"\1 artı artı"),
    (r"(?<![\w+#.-])(AB|[ABO]|Rh|RH)\+(?![\w+])", r"\1 artı"),
    (rules.TIMES, "çarpı "),
    (r"(?<=\d)×(?!\w| ?\d)", " kat"),
    (
        r"(?<![\w.,/-])(\d{1,3}) ?[x×](?= (?:hızlı|daha|fazla|büyük|küçük|yavaş|yakınlaştır|zoom|optik|dijital))",
        r"\1 kat",
    ),
)


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        upper = {month: month.replace("i", "İ").upper() for month in [*language.months, *MONTH_ABBR]}
        months = "|".join(
            sorted({form for month in language.months for form in (month, upper[month])}, key=len, reverse=True)
        )
        abbr = "|".join(f"{short}|{upper[short]}" for short in MONTH_ABBR)
        # A full stop or a space on both sides, and a year after: "Mar 5" or "5 Mar" alone is no date.
        self.short_month = re.compile(
            rf"(?<![\w.])(\d{{1,2}})(?:\.({abbr})\.(\d{{2}}|\d{{4}})|[ ]({abbr})[ ](\d{{4}}))(?![\w.]|[.,]\d)"
        )
        # "15 Oca", without a year. "Mar", "May" and "Ara" are words and names too.
        self.full_months = dict(zip(MONTH_ABBR, language.months, strict=True))
        self.day_and_month = re.compile(
            r"(?<![\w.,/-])([12]?\d|3[01]) (Oca|Şub|Nis|Haz|Tem|Ağu|Eyl|Eki|Kas)(?![\w'])(?:\.(?= \w|,))?"
        )
        self.written = rules.written(WRITTEN)
        # "06-07 EKİM": the days of a range with a zero before them.
        self.zero_days = re.compile(rf"(?<![\w.,:/-])0([1-9])([-–])0?([1-9]|[12]\d|3[01])(?= (?:{months})(?!\w))")

    def prepare(self, text: str) -> str:
        """Dates in one shape: "01.01.2012-30.09.2012" with spaces around the dash, "29/03.2020" as "29.03.2020"."""
        text = DATE_RANGE.sub(r"\1 - ", text)
        text = MIXED_DATE.sub(self._mixed, text)
        text = MONTH_FIRST.sub(r"\2.\1.\3", text)
        text = self.short_month.sub(self._short_month, text)
        text = self.zero_days.sub(r"\1\2\3", text)
        return self._everyday(re.sub("[’`´]", "'", text.replace("\u00a0", " ").replace("\u202f", " ")))

    def _everyday(self, text: str) -> str:
        """Short forms, days, times and units as people type them."""
        text = rules.dialled(
            self.language, rules.english_dates(self.language, rules.dashed_dates(text)), "yıldız", "kare"
        )
        text = CODE.sub(self._code, text)
        text = DAY_SPAN.sub(lambda m: f"{DAYS[m[1]]}{m[2]}{DAYS.get(m[3], m[3])}", text)
        text = DAY_ALONE.sub(lambda m: DAYS[m[1]], text)
        text = self.day_and_month.sub(lambda m: f"{m[1]} {self.full_months[m[2]]}", text)
        text = DATED.sub(self._dated, text)
        text = CLOCK.sub(self._clock, text)
        text = ORDINAL_NOUN.sub(lambda m: f"{self.language.ordinal(int(m[1]), '', '') or m[1] + '.'} ", text)
        return self.written(text)

    def _code(self, found: re.Match[str]) -> str:
        said = rules.spelled(self.language, found[1] or found[3])
        if found[1]:
            return f"{said} numaralı"
        return f"{'numara' if found[2].lower() == 'no' else found[2]} {said}"

    def _dated(self, found: re.Match[str]) -> str:
        """Write "20.01'e" as "20 Ocak'a"; "18.05'te" is a time, and so is all after "saat"."""
        day, month = int(found[1]), found[2]
        timed = found["word"] is None and day <= LAST_HOUR and month in {"05", "10"}
        if timed or HOUR.search(ahead(found.string, found.start())):
            return found[0]
        name, suffix = self.language.months[int(month) - 1], found["suffix"]
        return f"{day} {name}" + (f"'{self.attach(name, suffix)[len(name) :]}" if suffix else "")

    @staticmethod
    def _clock(found: re.Match[str]) -> str:
        known = found["ride"] is not None or AT_DAY.search(ahead(found.string, found.start()))
        return f"{found[1]}:{found[2]}" if known else found[0]

    @staticmethod
    def _mixed(found: re.Match[str]) -> str:
        day, month = int(found[1]), int(found[3])
        return f"{found[1]}.{found[3]}.{found[4]}" if 1 <= day <= 31 and 1 <= month <= 12 else found[0]

    @staticmethod
    def _short_month(found: re.Match[str]) -> str:
        short, year = found[2] or found[4], found[3] or found[5]
        month = next(i for i, name in enumerate(MONTH_ABBR, 1) if short in (name, name.replace("i", "İ").upper()))
        return f"{found[1]}.{month:02}.{year}"

    def finish(self, text: str, place: Found) -> Found:
        """What follows an apostrophe after the digits is the ending of the last word: "5 km'de", "3'üncü"."""
        suffix = re.compile(rf"'({LETTER}+)").match(text, place.end)
        if not suffix or place.minutes:
            return place
        said, letters = place.said, suffix[1].lower()
        if place.key:
            number = place.key[0]
            if (ordinal := ORDINAL.fullmatch(letters)) and not place.key[2] and isinstance(number, int):
                said, letters = self.language.ordinal(number, "", ""), ordinal[1]
            elif place.key[3:] == ("o",):
                said = self.language.say(self.language.first, number) or ""
            else:
                said = next(iter(self.language.choices(place.key)), "")
        if not said:
            return place
        if re.search(rf"{LETTER} \d+\.\d$", ahead(text, place.end)) and not (place.key and place.key[2]):
            # "Endüstri 4.0'a": a version, not the number 4,0.
            said = said.replace(" virgül ", f" {self.language.point} ")
        return Found(place.start, suffix.end(), None, self.attach(said, letters) if letters else said)

    def roman(self, found: re.Match[str], noun: str, dot: int) -> list[Found]:
        text, (start, end), digits = found.string, found.span(), found["digits"]
        number = from_roman(digits)
        if roman(number) != digits:
            return []
        if dot and noun and (len(digits) > 1 or noun.lower() in self.language.roman_before):
            return [Found(start, end + 1, None, self.language.ordinal(number, "", ""))]
        word = re.search(rf"({LETTER}{{3,}}) $", ahead(text, start))
        suffix = re.compile(rf"'{LETTER}").match(text, end)
        if (suffix and digits != "I") or (len(digits) > 1 and word and not word[1].isupper()):
            return [Found(start, end, None, self.language.say(self.language.first, number) or "")]
        return []

    @staticmethod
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
