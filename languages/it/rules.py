"""Italian: short forms of everyday life and of chats, dates with full stops, telephones and "all'una"."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import SPACE, Shorts, ahead

SHORTS = Shorts(
    {
        "nn": "non",
        "cmq": "comunque",
        "xké": "perché",
        "xkè": "perché",
        "xke": "perché",
        "xchè": "perché",
        "xché": "perché",
        "xche": "perché",
        "xk": "perché",
        "xò": "però",
        "xo'": "però",
        "tvb": "ti voglio bene",
        "tvtb": "ti voglio tanto bene",
        "qlc": "qualcosa",
        "qlcs": "qualcosa",
        "qcs": "qualcosa",
        "qlcn": "qualcuno",
        "qlcuno": "qualcuno",
        "qnd": "quando",
        "nnt": "niente",
        "grz": "grazie",
        "c6": "ci sei",
        "num.": "numero",
        "cell.": "cellulare",
        "tot.": "totale",
        "incl.": "incluso",
    },
    small={"dp": "dopo", "cn": "con", "dv": "dove", "cell": "cellulare", "num": "numero"},
)
# "x favore", "x le 20": the sign of times read as "per", but not in "raggi x" and "3 x 2".
FOR = re.compile(
    r"(?<![\w.,@/+*=-])(?<!\d )(?<!raggi )(?<!asse )(?<!valore )x(?= (?:favore|me|te|lui|lei|noi|voi|loro|il"
    r"|lo|la|i|gli|le|un|una|chi|ora|oggi|domani|stasera|stanotte|cena|pranzo|caso|esempio|sempre|niente|nulla|piacere|questo|questa|quello"
    r"|quella|tutti|tutte|tutto|tutta|fare|andare|avere|essere|sapere|vedere|lunedì|martedì|mercoledì|giovedì|venerdì|"
    r"|sabato|domenica|l')(?:(?<=')|(?!\w)))"
)
SHORT_MONTHS = {"gen": "gennaio", "genn": "gennaio", "feb": "febbraio", "febbr": "febbraio", "mar": "marzo"}
SHORT_MONTHS |= {"apr": "aprile", "mag": "maggio", "giu": "giugno", "lug": "luglio", "ago": "agosto"}
SHORT_MONTHS |= {"set": "settembre", "sett": "settembre", "ott": "ottobre", "nov": "novembre", "dic": "dicembre"}
SHORT_MONTH = "|".join(sorted(SHORT_MONTHS, key=len, reverse=True))
MONTH_YEAR = re.compile(rf"(?<!\w)({SHORT_MONTH})\. (?=(?:19|20)\d\d(?!\d))", re.IGNORECASE)
# "3 feb.," keeps no full stop.
MONTH_STOP = re.compile(rf"(?<=\d )({SHORT_MONTH})\.(?=[,;:)])")
# "il 27.12", "dal 1.7. al 15.7.": a decimal has a comma, and a version stands after its name.
DOTTED_DAY = re.compile(
    r"(?<!\w)((?:[Ii]l|[Aa]l|[Dd]al|[Dd]el|[Ee]ntro) )(0?[1-9]|[12]\d|3[01])\.(?:(0[1-9]|1[0-2])(?:\.(?=[ ,;)]))?"
    r"|([1-9])\.(?=[ ,;)]))"
    rf"(?![\d%€$°]|[.,]\d|{SPACE}?(?:[kcm]?m|mq|mc|k?g|l|L|cl|ml|h|[GMTK]B|[GM]Hz|euro|per|milion[ei]"
    r"|miliard[oi])(?!\w))"
)
# "alle 01:30" is "all'una e trenta".
ONE_HOUR = re.compile(
    r"(?<!\w)([Aa]l|[Dd]al|[Dd]el|[Ss]ul|)([Ll])e 0?1(?=(?::|(?<=lle 1)\.|(?<=lle 01)\.)[0-5]\d(?![\d%])"
    r"| di notte| del pomeriggio)"
)
ZERO_POINT = re.compile(r"(?<![\w.,:/-])0\.(\d+)(?![\w./-]|,\d)")
SOFTWARE = re.compile(r"(?i)(?<!\w)(?:version[ei]|ver\.|v\.?|release|build|firmware|kernel|patch|beta|alpha)\.? ?$")
# "in 1:08 h" lasts.
LASTS = re.compile(r"(?<!\w)([Ii]n|[Dd]urata:?|[Dd]ura|[Dd]urato|[Cc]irca) (\d{1,2}):([0-5]\d) ?(?:h|ore)(?!\w)")
DAYS = {"lun": "lunedì", "mar": "martedì", "mer": "mercoledì", "gio": "giovedì", "ven": "venerdì", "sab": "sabato"}
DAYS["dom"] = "domenica"
DAY = "(?P<day>(?i:lun|mar|mer|gio|ven|sab|dom))"
# After a dash the day ends a span ("lun. - ven."), which is read as one.
ALONE = r"(?<![\w.–-])(?<![–-] )"
DAY_PLACES = [
    re.compile(what)
    for what in (
        # "Lun. chiuso", "sab e dom", "ven sera"
        rf"{ALONE}{DAY}\.(?=[,;)]| (?:chius|apert|matt|pom|sera|ore|dalle|alle|mattina))",
        rf"{ALONE}{DAY}\.?(?= [eo] (?:(?:lun|mar|mer|gio|ven)(?:[a-z]*edì)?|sab(?:ato)?|dom(?:enica)?)(?!\w))",
        r"(?<=(?:edì|ato) [eo] )(?P<day>lun|mar|mer|gio|ven|sab|dom)(?![\w-])(?:\.(?= [a-z]))?",
        rf"{ALONE}{DAY}(?= (?:sera|mattina|pomeriggio)(?!\w))",
    )
]
MONTHS = "gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre"
RANKED = "piano|posto|classificat[oa]|giorno|mese|anno|livello|grado|premio|turno|tempo|secolo|trimestre|semestre|comma"
RANKED += "|capitolo|articolo|gruppo|corso|torneo|trofeo|memorial"
OTHERS = [
    (re.compile(what), by)
    for what, by in (
        (r"(?<=\d )msg(?!\w)", "messaggi"),
        (r"(?<=\b(?:tuoi|miei|suoi) )msg(?!\w)", "messaggi"),
        (r"(?<![\w.@/-])msg(?!\w)", "messaggio"),
        # "1 ° febbraio", "2 ° piano"
        (rf"(?<![\w.,/-])1 ?[°º] ?(?=(?i:{MONTHS})(?!\w))", "primo "),
        (rf"(?<![\w.,])(\d{{1,2}}) [°º] ?(?=(?:{MONTHS}|{RANKED})(?!\w))", r"\1° "),
        # A meter reading with a zero in front: "02754 mc"
        (r"(?<![\w.,])(0\d+) ?mc(?!\w)", r"\1 metri cubi"),
        (r"(?<=\b(?:al|il|un) )mc(?![\w/])", "metro cubo"),
        (r"(?<=\b(?:al|il|un) )(?:mq|m²|m2)(?![\w/])", "metro quadrato"),
        (r"(?<=\b(?:al|il|un) )[Kk]g(?![\w/])", "chilo"),
        (r"(?<=\b(?:al|il|un) )[Kk][Ww]h(?![\w/])", "chilowattora"),
        # A number after "n." that is said digit by digit has no other sign of its word.
        (r"(?<!\w)[Nn]\. ?(?=\d{7,12}(?![\w/]))", "numero "),
        # Before a mobile number, which is read early.
        (r"(?<!\w)([Tt])el\. ?(?=3[2-9]\d \d{6,7}(?!\w))", r"\1elefono "),
        (r"(?<!\w)([Cc])am\. (?=\d)", r"\1amera "),
        (r"(?<!\w)([Ii])nt\. ?(?=\d)", r"\1nterno "),
        (r"(?<=\d )pers(?:\.(?! *$)|(?![\w.]))", "persone"),
        (r"(?<!\w)([Mm])in\. (?=\d)", r"\1inimo "),
        (r"(?<!\w)([Mm])ax\. (?=\d)", r"\1assimo "),
        # "in casa max 4", but not "Boeing 737 Max 8"
        (r"(?m)((?:^|[,;:(] ?|(?<!\w)(?!air )[a-zà-ù\d][a-zà-ù]* )[Mm])ax (?=\d)(?<!\w Max )", r"\1assimo "),
        (r"(?<!\w)ca (?=\d)", "circa "),
        # "Viti x4", but not "Windows x64"
        (r"(?<=[a-z][a-zàèìòù] )[x×](?!86|64|32|16)(\d{1,2})(?= *(?:$|[,;!?)\n])|\.(?!\d))", r"per \1"),
    )
]


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        text = FOR.sub("per", SHORTS.open(text))
        for what, by in OTHERS:
            text = what.sub(by, text)
        for what in DAY_PLACES:
            text = what.sub(self._weekday, text)
        text = MONTH_YEAR.sub(lambda m: f"{SHORT_MONTHS[m[1].lower()]} ", text)
        text = MONTH_STOP.sub(lambda m: SHORT_MONTHS[m[1]], text)
        text = ONE_HOUR.sub(r"\1\2'1", text)
        text = ZERO_POINT.sub(lambda m: m[0] if SOFTWARE.search(ahead(m.string, m.start())) else f"0,{m[1]}", text)
        text = LASTS.sub(self._lasts, text)
        return DOTTED_DAY.sub(self._dotted, text)

    @staticmethod
    def _weekday(found: re.Match[str]) -> str:
        name = DAYS[found["day"].lower()]
        return name.capitalize() if found["day"][0].isupper() else name

    @staticmethod
    def _lasts(found: re.Match[str]) -> str:
        hours, minutes = int(found[2]), int(found[3])
        said = [f"{hours} or{'a' if hours == 1 else 'e'}"] * (hours > 0)
        said += [f"{minutes} minut{'o' if minutes == 1 else 'i'}"] * (minutes > 0)
        return f"{found[1]} {' e '.join(said)}" if said else found[0]

    def _dotted(self, found: re.Match[str]) -> str:
        day, month = int(found[2]), int(found[3] or found[4])
        return f"{found[1]}{'primo' if day == 1 else day} {self.language.months[month - 1]}"
