"""Indonesian: times with seconds, ratios, and dates typed with a backslash."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules
from mimvox_normalizer.rules import Found, ahead

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

# "10:55:36": hours, minutes and seconds.
HMS = re.compile(r"(?<![\d:.,])(\d{1,2}):([0-5]\d):([0-5]\d)(?![\d:]|[.,]\d)")
# What tells that it is a time of the day: a clock word before it, a date before it or a time zone after it.
CLOCK = re.compile(r"(?i)(?<!\w)(?:pukul|jam|pkl\.?)[ :]*$")
DATED = re.compile(
    r"(?:(?<!\d)(?:19|20)\d\d|\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}),?[ \u00a0]*$"
    r"|(?<!\w)(?:Jan|Feb|Mar|Apr|Mei|Jun|Jul|Agu|Agt|Sep|Okt|Nov|Des)\w*\.?[ \u00a0]*$"
)
ZONE = re.compile(r"[ \u00a0]?(?:WIB|WITA|WIT|GMT|UTC|IST)(?!\w)")
# "4:1" is a ratio, "empat banding satu"; but "Kejadian 1:1" is a chapter and a verse, and "pukul 9:5" no ratio.
RATIO = re.compile(r"(?<![\w:.,;/])(\d{1,2}):(\d)(?![\d:]|[.,]\d)")
NAMED = re.compile(r"(?:(?<!\w)[A-Z][a-z]+\.?|(?i:pukul|jam|pkl\.?|ayat|pasal))[ \u00a0]?$")
LIST = re.compile(r"(?:-\d+)?,?[ \u00a0]?(?:dan |atau |sampai |; ?)?")
# "(17/4\2020)": a backslash typed for the slash before the year.
BACKSLASH = re.compile(r"(?<![\w/])(\d{1,2}/\d{1,2})\\((?:19|20)\d\d)(?!\d)")

# Short forms of a chat that mean nothing else.
CHAT = rules.pairs(
    "gw=gue, bsk=besok, jgn=jangan, tdk=tidak, yg=yang, udh=udah, sdh=sudah, blm=belum, blom=belum, bnyk=banyak, "
    "byk=banyak, tp=tapi, tpi=tapi, klo=kalau, klu=kalau, kmrn=kemarin, skrg=sekarang, skrng=sekarang, dlu=dulu, "
    "dgn=dengan, utk=untuk, krn=karena, karna=karena, jg=juga, bgmn=bagaimana, gmn=gimana, gmna=gimana, knp=kenapa, "
    "knpa=kenapa, ntr=nanti, sy=saya, kpd=kepada, thd=terhadap, dlm=dalam, trs=terus, mksh=makasih, tlg=tolong, "
    "ttg=tentang, jd=jadi, msh=masih, tmn=teman, rmh=rumah, sblm=sebelum, stlh=setelah, gpp=nggak apa-apa, gk=nggak, "
    "ngga=nggak, bbrp=beberapa, spt=seperti, sprti=seperti, dpt=dapat, dtg=datang, brp=berapa, bgt=banget, "
    "bgtt=banget, td=tadi, tf=transfer, sbg=sebagai, dmn=di mana, kmn=ke mana, kpn=kapan, pdhl=padahal, emg=emang, "
    "bkn=bukan, ktmu=ketemu, slmt=selamat, pgn=pengen, sllu=selalu, org=orang, lg=lagi, mlm=malam, gt=gitu"
)
# These may be units after a number: "2 hrs", "5 kl".
CHAT_WORDS = {"hrs": "harus", "bs": "bisa", "kl": "kalau", "sm": "sama"}
MONTHS = {"Jan": "Januari", "Feb": "Februari", "Mar": "Maret", "Apr": "April", "Jun": "Juni", "Jul": "Juli"}
MONTHS |= {"Agu": "Agustus", "Agt": "Agustus", "Agust": "Agustus", "Agus": "Agustus", "Sep": "September"}
MONTHS |= {"Sept": "September", "Okt": "Oktober", "Nov": "November", "Des": "Desember"}
SHORT_MONTH = re.compile(rf"(?<![\w.,/-])([12]?\d|0[1-9]|3[01]) ({rules.either([*MONTHS])})(?![\w-])(?:\.(?= \w|,))?")
DAYS = {"Sen": "Senin", "Sel": "Selasa", "Rab": "Rabu", "Kam": "Kamis", "Jum": "Jumat", "Sab": "Sabtu", "Min": "Minggu"}
DAY = "|".join(DAYS)
DAY_SPAN = re.compile(rf"(?<![\w.-])({DAY}) ?(?:-|–|s/d|sd) ?({DAY}|{'|'.join(DAYS.values())})(?![\w-])")
DAY_ALONE = re.compile(rf"(?<![\w.-])({DAY})(?=, \d{{1,2}}[ /-]| \d{{1,2}}[.:]\d\d(?!\d))")
# "tgl 27.12"
DOTTED_DAY = re.compile(r"(?i)(?<!\w)((?:tanggal|tgl\.?) )(0?[1-9]|[12]\d|3[01])\.(0[1-9]|1[0-2])(?![\w/%-]|[.,]\d)")
# "BP 8307 TG" is a car. Regions have one or two letters, and "B 1200 KM" is a way.
PLATE = re.compile(
    r"(?<![\w/-])([ABDEFGHKLMNPRSTWZ]|A[ABDEG]|B[ABDEGHKLMNP]|D[A-EGHKLMNPRST]|E[ABD]|K[BHTU]|P[AB])"
    r"[ -]?(?!20[0-2]\d)(\d{3,4})[ -]?"
    r"(?!AC|RS|KM|KG|CC|ML|MM|CM|GB|MB|TB|KB|HP|VA|WH|RB|JT|MP|DPI|PCS|WIB|KWH|USD|IDR|PK|TV|AH|VDC|HZ|GR"
    r"|MAH)([A-Z]{2,3})(?![\w-])"
)
NAMED_PLATE = re.compile(
    r"(?i:((?<!\w)(?:plat|nopol|nomor polisi|no\.? polisi|bernopol"
    r"|TNKB)(?: nomor)?:? ))([A-Z]{1,2})[ -]?(\d{1,4})[ -]?([A-Z]{0,3})(?![\w-])"
)
ACCOUNT = re.compile(
    r"(?i)((?<!\w)(?:rek|rekening)\.?(?: (?:BCA|BRI|BNI|BSI|BTN|mandiri|no\.?"
    r"|nomor))?:? ?)(\d{3,4}(?:[ -]\d{2,4}){2,4})(?![\w-]| \d)"
)
CODE = re.compile(
    r"(?i)((?<!\w)(?:invoice|faktur|pesanan|order|resi|tiket|booking|pelanggan|kontrak)(?: (?:no\.?"
    r"|nomor))?:? )(\d{6,8})(?<!000)"
    r"(?!\w|[.,]\d| (?:rupiah|orang|unit|buah))"
)
VOLTS = r"(?:1[,.]5|3|3[,.]3|3[,.]7|5|6|9|12|19|24|36|48|110|220|230|240|380|400)"
WORDS = (
    r"(?i:((?<!\w)(?:per|setengah|seperempat|tiga perempat|sekilo|satu|tiap|setiap|dalam|berapa|beberapa"
    r"|sekian|1/[24]|3/4) |[½¼¾] ?))"
)
# How the text is written in one way before numbers are looked for.
WRITTEN = (
    # "dr rumah" is "dari rumah", but "dr Budi" may be a doctor.
    (rf"{rules.CHAT_START}dr(?= [a-z\d])", "dari"),
    (rf"{rules.CHAT_START}(?<!kurang )(?<!lebih )(?<!nggak )(?<!gak )pd(?= (?!banget|bgt|aja|sekali)[\w])", "pada"),
    (r"(?<!\w)[Yy][Tt][Hh](?:\.|(?= [A-Z]))", "Yang terhormat"),
    (r"(?<!\w)([Bb])pk\.?(?= [A-Z])", r"\1apak"),
    (rf"{rules.CHAT_START}([Jj])ln(?=\.? [A-Z])\.?", r"\1alan"),
    (rf"{rules.CHAT_START}jln(?= [a-z])", "jalan"),
    (rf"{rules.CHAT_START}bpk{rules.CHAT_END}", "bapak"),
    # "Dg 02" may be a name of a thing.
    (rf"{rules.CHAT_START}dg{rules.CHAT_END}", "dengan"),
    rules.chat(CHAT),
    (rf"(?<!\d ){rules.chat(CHAT_WORDS)[0]}", rules.chat(CHAT_WORDS)[1]),
    (r"(?<!\w)([Hh])r (?=(?:ini|itu|libur|kerja|raya|Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu)(?!\w))", r"\1ari "),
    (
        (
            r"(?<!\w)([Hh])ub\.?(?=:? ?(?:\(?\+?\d|[Ww][Aa](?!\w)|[Kk]ami|[Ss]aya|[Nn]o(?:mor|\.)|[Aa]dmin|CS|[Tt]elp"
            r"|[Bb]apak|[Ii]bu))"
        ),
        r"\1ubungi",
    ),
    (r"(?<!\w)([Rr])ek\.?(?=:? (?:BCA|BRI|BNI|BSI|BTN|[Mm]andiri|bank|saya|aku|gue|ini|\d))", r"\1ekening"),
    (r"(?<!\w)([Nn])o\.? rek(?:\.|(?!\w))", r"\1omor rekening"),
    (r"(?<!\w)([Mm])aks (?=\d)", r"\1aksimal "),
    (r"(?<!\w)([Mm])in (?=\d)", r"\1inimal "),
    (r"(?<![\w/])a/n(?![\w/])", "atas nama"),
    (r"(?<![\w/])u/ ?(?=\w)", "untuk "),
    (r"(?<!\w)([Dd])ll(?![\w.])", r"\1an lain-lain"),
    (r"(?<!\w)([Dd])sb(?![\w.])", r"\1an sebagainya"),
    (r"(?<!\w)([Dd])st(?![\w.])", r"\1an seterusnya"),
    (r"(?<!\w)([Dd])kk(?![\w.])", r"\1an kawan-kawan"),
    # "@25rb", "@ 12 pcs"
    (
        (
            r"(?<![\w.])@ ?(?=(?:Rp\.? ?)?\d[\d.,]*(?: ?(?:rb|ribu|k|K|jt|juta|pcs|orang|kg|gr|gram|ml|buah"
            r"|lembar))?(?:[\s,;!?)/]|\.(?!\w)|$))"
        ),
        "masing-masing ",
    ),
    # Rooms, streets, pages.
    (r"(?<!\w)L[Tt] (?=\d)", "lantai "),
    (r"(?<!\w)([Hh])al (?=\d{1,3}(?!\d))", r"\1alaman "),
    (r"(?<!\w)([Hh])lm (?=\d)", r"\1alaman "),
    (r"(?<!\w)Kav\. ?(?=\w)", "Kaveling "),
    (r"(?<!\w)([Kk])ls\.? (?=\d|[XVI])", r"\1elas "),
    (r"(?<!\w)([Ss])em\. (?=\d)", r"\1emester "),
    (r"(?<!\w)([Gg])ol\. (?=[Dd]arah)", r"\1olongan "),
    # Units after a word, after a number with zeros, and short words after a number.
    (rf"{WORDS}[kK]g(?![\w/²])", r"\1kilogram"),
    (rf"{WORDS}[kK]m(?![\w/²]| ?\d)", r"\1kilometer"),
    (rf"{WORDS}m[²2](?![\w/])", r"\1meter persegi"),
    (rf"{WORDS}[kK][wW]h(?![\w/])", r"\1kilowatt-jam"),
    (r"(?<=[½¼¾])(?=kilo)", " "),
    (r"(?<![\w.,])(0\d{2,}) ?[kK][wW]h(?![\w/])", r"\1 kilowatt-jam"),
    (r"(?<![\w.,])(0\d{2,}) ?m[³3](?![\w/])", r"\1 meter kubik"),
    (r"(?<=\d) ?°(?! ?[CFKLSBTUR\d])(?!\w)", " derajat"),
    (r"(?<=\d) ?(?:rpm|RPM)(?!\w)", " rotasi per menit"),
    (r"(?<=\d )bks(?!\w)", "bungkus"),
    (r"(?<=\d )lbr(?!\w)", "lembar"),
    (r"(?<=\d )jm(?!\w)", "jam"),
    (rf"(?<![\w.,/-])({VOLTS}) ?[vV] ?[/,]? ?(\d{{1,2}}(?:[.,]\d)?) ?A(?!\w)", r"\1 volt \2 ampere"),
    (rf"(?<![\w.,/-])({VOLTS})v(?!\w)", r"\1 volt"),
    # Signs, and a name of a player or a page: "Joker123".
    (r"(?<![\w./@#:&_=-])([A-Za-z]{3,})123(?![\w./@-])", r"\1 satu dua tiga"),
    (r"(?<![\w:.,])(\d) : (\d)(?=\s*(?:[,.;!?)](?!\d)|$))", r"\1 banding \2"),
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+\+(?![\w+])", r"\1 plus plus plus"),
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+(?![\w+])", r"\1 plus plus"),
    (r"(?<![\w+#.-])(AB|[ABO]|Rh|RH)\+(?![\w+])", r"\1 plus"),
    (rules.TIMES, "kali "),
    (r"(?<=\d) ?×(?!\w| ?\d)", " kali"),
)


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.written = rules.written(WRITTEN)

    def prepare(self, text: str) -> str:
        text = BACKSLASH.sub(r"\1/\2", self._ratios(text))
        return self._everyday(text.replace("\u00a0", " ").replace("\u202f", " "))

    def _everyday(self, text: str) -> str:
        """Short forms, days, codes and units as people type them."""
        language = self.language
        text = rules.dialled(language, rules.english_dates(language, rules.dashed_dates(text)), "bintang", "pagar")
        text = NAMED_PLATE.sub(lambda m: f"{m[1]}{m[2]} {rules.spelled(language, m[3])} {m[4]}".rstrip(), text)
        text = PLATE.sub(lambda m: f"{m[1]} {rules.spelled(language, m[2])} {m[3]}", text)
        text = ACCOUNT.sub(lambda m: m[1] + rules.spelled(language, m[2]), text)
        text = CODE.sub(lambda m: m[1] + rules.spelled(language, m[2]), text)
        text = SHORT_MONTH.sub(lambda m: f"{int(m[1])} {MONTHS[m[2]]}", text)
        text = DOTTED_DAY.sub(lambda m: f"{m[1]}{int(m[2])} {language.months[int(m[3]) - 1]}", text)
        text = DAY_SPAN.sub(lambda m: f"{DAYS[m[1]]} sampai {DAYS.get(m[2], m[2])}", text)
        text = DAY_ALONE.sub(lambda m: DAYS[m[1]], text)
        return self.written(text)

    @staticmethod
    def _ratios(text: str) -> str:
        out, at, verse = [], 0, -1
        for m in RATIO.finditer(text):
            # "Kejadian 1:1 dan 1:2": the second verse follows the first one.
            if NAMED.search(ahead(text, m.start())) or (verse >= 0 and LIST.fullmatch(text, verse, m.start())):
                verse = m.end()
                continue
            out += [text[at : m.start()], f"{m[1]} banding {m[2]}"]
            at = m.end()
        return "".join([*out, text[at:]])

    def fixed(self, text: str) -> list[Found]:
        out = []
        for m in HMS.finditer(text):
            before = ahead(text, m.start())
            hours, minutes, seconds = (int(part) for part in m.groups())
            clock = CLOCK.search(before) or DATED.search(before) or ZONE.match(text, m.end())
            if not clock and not hours and minutes + seconds:
                # "00:02:27" of a video is two minutes and twenty-seven seconds.
                parts = ((minutes, "menit"), (seconds, "detik"))
                out.append(Found(m.start(), m.end(), None, " ".join(f"{self._say(n)} {w}" for n, w in parts if n)))
                continue
            if hours > 23 or not clock:
                # "1:11:35" may be a time of the day or the time of a race: it is read as before.
                continue
            said = self._say(hours)
            if minutes:
                said += f" lewat {self._say(minutes)} menit"
            if seconds:
                said += f"{'' if minutes else ' lewat'} {self._say(seconds)} detik"
            out.append(Found(m.start(), m.end(), None, said))
        return out

    def _say(self, number: int) -> str:
        return self.language.say(self.language.first, number) or str(number)
