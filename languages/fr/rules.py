"""French: short forms of everyday life and of chats, dates with full stops, sizes with a letter."""

import re

from mimvox_normalizer import rules
from mimvox_normalizer.rules import SPACE, Shorts, ahead

SHORTS = Shorts(
    {
        "stp": "s'il te plaît",
        "tkt": "t'inquiète",
        "tqt": "t'inquiète",
        "dsl": "désolé",
        "ds": "dans",
        "bcp": "beaucoup",
        "slt": "salut",
        "bjr": "bonjour",
        "bsr": "bonsoir",
        "pcq": "parce que",
        "pck": "parce que",
        "psk": "parce que",
        "ajd": "aujourd'hui",
        "auj": "aujourd'hui",
        "qd": "quand",
        "tjs": "toujours",
        "tjrs": "toujours",
        "tjr": "toujours",
        "qqch": "quelque chose",
        "qqn": "quelqu'un",
        "cmtv": "comme tu veux",
        "jtm": "je t'aime",
        "msg": "message",
        "nn": "non",
        "jms": "jamais",
        "vrmt": "vraiment",
        "rdc": "rez-de-chaussée",
        "pces": "pièces",
        "ét.": "étage",
        "rte": "route",
        "tél": "téléphone",
        "tél.": "téléphone",
        "qté": "quantité",
        "kdo": "cadeau",
    },
    small={
        "pk": "pourquoi",
        "mtn": "maintenant",
        "tt": "tout",
        "svt": "souvent",
        "num": "numéro",
        "cmt": "comment",
    },
)
DAYS = {"lun": "lundi", "mar": "mardi", "mer": "mercredi", "jeu": "jeudi", "ven": "vendredi", "sam": "samedi"}
DAYS["dim"] = "dimanche"
MONTHS = "janv|févr?|mars|avril|mai|juin|juil|août|sept|oct|nov|déc"
BETWEEN = r"(?:et|ou|au|à|de|du|matin|midi|soir|après|fermé|ouvert)(?!\w)"
SHORT_MONTHS = {"janv": "janvier", "févr": "février", "fév": "février", "avr": "avril", "juil": "juillet"}
SHORT_MONTHS |= {"sept": "septembre", "oct": "octobre", "nov": "novembre", "déc": "décembre"}
# "mer" is the sea and "jeu" a game, so without a full stop a day needs a clear place.
# After a dash the day ends a span ("lun. - ven."), which is read as one.
ALONE = r"(?<![\w.–-])(?<![–-] )"
DAY_PLACES = [
    re.compile(what)
    for what in (
        rf"{ALONE}(?P<day>(?i:lun|mer|jeu|ven|sam|dim))\.(?=[,;)]| {BETWEEN}| \d)",
        rf"{ALONE}(?P<day>(?i:mar))\.(?=[,;)]| {BETWEEN}| \d{{1,2}} (?:{MONTHS}))",
        r"(?m)(?<= (?:et|au|ou|le) )(?P<day>lun|mar|mer|jeu|ven|sam|dim)(?=\.[ \t]*$)",
        rf"{ALONE}(?P<day>(?i:lun|mar|mer|jeu|ven|sam|dim))(?= \d{{1,2}} (?:{MONTHS})| \d{{1,2}} ?h(?!\w))",
        rf"{ALONE}(?P<day>lun|ven|sam|dim)(?= (?:matin|midi|soir|après-midi|(?:et|ou) (?:lun|sam|dim)(?!\w)))",
        r"(?<=di (?:et|ou) )(?P<day>sam|dim)(?![\w.-])",
        r"(?<!\w)(?:ce|le|du|au|chaque) (?P<day>lun|ven|sam|dim)(?![\w.-])",
    )
]
DAY = "lun|mar|mer|jeu|ven|sam|dim"
SPAN = re.compile(rf"(?<![\w.-])((?i:{DAY}))\.? ?[-–] ?((?i:{DAY}))(?![\w-])(?:\.(?! *$))?")
MONTH_YEAR = re.compile(rf"(?<!\w)({'|'.join(SHORT_MONTHS)})\. (?=(?:19|20)\d\d(?!\d))")
# "3 févr.," keeps no full stop.
MONTH_STOP = re.compile(rf"(?<=\d )({'|'.join(SHORT_MONTHS)})\.(?=[,;:)])")
# "le 27.12", "du 1.7. au 15.7.": a number with decimals has a comma here, a version stands after its name.
DOTTED_DAY = re.compile(
    r"(?<!\w)((?:[Ll]e|[Aa]u|[Dd]u) )(0?[1-9]|[12]\d|3[01])\.(?:(0[1-9]|1[0-2])(?:\.(?=[ ,;)]))?|([1-9])\.(?=[ ,;)]))"
    rf"(?![\d%€$°]|[.,]\d|{SPACE}?(?:[kcm]?m|k?g|l|L|cl|ml|h|[GMTK]o|[GM]Hz|euros?|pour|millions?|milliards?)(?!\w))"
)
# Sizes with a letter: "L 210 cm", "L 210 x l 90 x H 75 cm".
SIDES = {"L": "longueur", "l": "largeur", "H": "hauteur", "h": "hauteur", "P": "profondeur"}
NUMBER = r"\d+(?:[.,]\d+)?"
SIDE = rf"[LlHhP]\.? ?:? ?{NUMBER}(?: ?(?:cm|mm|m)(?!\w))?"
SIZE = re.compile(rf"(?<![\w.'’-])(?:{SIDE}(?: ?[x×*,/-] ?| ))*[LlHhP]\.? ?:? ?{NUMBER} ?(?:cm|mm|m)(?![\w²³])")
ONE_SIDE = re.compile(rf"( ?[x×*/-] ?|, ?| |^)([LlHhP])\.? ?:? ?(?={NUMBER})")
FLAT = re.compile(
    r"(?i)(?<!\w)(?:m²|m2|pièces|appart\w*|maison|étage|loue|loyer|cuisine|sdb|villa|studio|T[1-6])(?!\w)"
)
OTHERS = [
    (re.compile(what), by)
    for what, by in (
        (r"(?<!\w)cv ?(?=\?)", "ça va "),
        (r"(?<=\d )msg(?!\w)", "messages"),
        (r"(?<=\d )(?:pcs|p\.)(?=,? (?:\d+ ?m[²2]|cuisine))", "pièces"),
        # "le kg", "prix au m2", "par kWh"
        (r"(?<=\b(?:[Ll]e|[Aa]u|[Dd]u) )kg(?![\w/])", "kilo"),
        (r"(?<=\b[Pp]ar )kg(?![\w/])", "kilo"),
        (r"(?<=\b(?:[Ll]e|[Aa]u|[Dd]u) )(?:m²|m2)(?![\w/])", "mètre carré"),
        (r"(?<=\b[Pp]ar )(?:m²|m2)(?![\w/])", "mètre carré"),
        (r"(?<=\b(?:[Ll]e|[Aa]u|[Dd]u) )(?:m³|m3)(?![\w/])", "mètre cube"),
        (r"(?<=\b(?:[Ll]e|[Aa]u|[Dd]u) )[kK][Ww]h(?![\w/])", "kilowatt-heure"),
        (r"(?<=\b[Pp]ar )[kK][Ww]h(?![\w/])", "kilowatt-heure"),
        (r"(?<=\b(?:[Ll]e|[Aa]u) )km(?![\w/])", "kilomètre"),
        # "200K de fichiers", but not "en 4K de"
        (r"(?<![\w.,])(\d{2,3})[kK](?= (?:de |d'|vues|abonnés|followers|personnes|euros))", r"\1 000"),
        # "tu me dois 23,50 pour le resto"
        (
            (
                r"(?<!\w)((?:me|te|lui|nous|vous|leur) (?:dois|doit|devez|doivent) |[Çç]a (?:fait|coûte) )(\d+,\d\d)"
                r"(?= (?:pour|chacun|chacune|en tout|au total|de plus)(?!\w)| ?[?!;)]|[,.] |\.? *$)"
            ),
            r"\1\2 €",
        ),
        (r"(?<=€ )(?:cc|CC)(?!\w)", "charges comprises"),
        (r"(?<=€ )(?:hc|HC)(?!\w)", "hors charges"),
        (r"(?<=[Hh]ors )ch\.", "charges"),
        (r"(?<=\d )r\. (?=(?:de|du|des|d'|[A-ZÉ][a-zé]))", "rue "),
        (r"(?<![\w.])([Pp])l\. (?=(?:de|du|des|d'|[A-ZÉ][a-zé]))", r"\1lace "),
        (r"(?<![\w.])([Ii])mp\. (?=(?:de|du|des|d'))", r"\1mpasse "),
        (r"(?<!\w)([Vv])ol\. ?(?=\d)", r"\1olume "),
        (r"(?<!\w)([Nn])o\.? (?=\d)", r"\1uméro "),
        (r"(?<!\w)([Mm])in\. (?=\d)", r"\1inimum "),
        (r"(?<!\w)([Mm])ax\. (?=\d)", r"\1aximum "),
        # "à 3 max 4", but not "Nike Air Max 90"
        (r"(?m)((?:^|[,;:(] ?|(?<!\w)(?!air )[a-zà-ÿ\d][a-zà-ÿ]* )[Mm])ax (?=\d)(?<!\w Max )", r"\1aximum "),
        (r"(?<=\d) pers(?![\w.])", " personnes"),
        (
            r"(?<![\w.@/-])pr(?= (?:les?|la|un|une|moi|toi|lui|nous|vous|eux|ce|ça|ma|mon|ta|ton|demain|\d+)(?!\w))",
            "pour",
        ),
        (r"(?<=\d )mns(?!\w)", "minutes"),
        (r"(?<!\w)env (?=\d)", "environ "),
        (r"(?<!\w)([Tt])el(?= ?:? ?0\d)", r"\1éléphone"),
        # "Vis x4", but not "Windows x64"
        (r"(?<=[a-zé][a-zé] )[x×](?!86|64|32|16)(\d{1,2})(?= *(?:$|[,;!?)\n])|\.(?!\d))", r"fois \1"),
    )
]


class Rules(rules.Rules):
    def prepare(self, text: str) -> str:
        text = SHORTS.open(text)
        if FLAT.search(text):
            # "T3, 2 ch." has bedrooms, "90 ch." of a car horses.
            text = re.sub(r"(?<![\w.,])([1-9]) ch(?:\.(?! *$)|(?![\w.]))", r"\1 chambres", text)
            text = text.replace("1 chambres", "1 chambre") if re.search(r"(?<!\d)1 chambres", text) else text
        text = SPAN.sub(lambda m: f"{DAYS[m[1].lower()]} à {DAYS[m[2].lower()]}", text)
        for what in DAY_PLACES:
            text = what.sub(self._weekday, text)
        for what, by in OTHERS:
            text = what.sub(by, text)
        text = MONTH_YEAR.sub(lambda m: f"{SHORT_MONTHS[m[1]]} ", text)
        text = MONTH_STOP.sub(lambda m: SHORT_MONTHS[m[1]], text)
        text = SIZE.sub(self._size, text)
        return DOTTED_DAY.sub(self._dotted, text)

    @staticmethod
    def _weekday(found: re.Match[str]) -> str:
        name = DAYS[found["day"].lower()]
        return found[0][: found.start("day") - found.start()] + (
            name.capitalize() if found["day"][0].isupper() else name
        )

    @staticmethod
    def _size(found: re.Match[str]) -> str:
        """Say "L 210 x l 90 cm" as "longueur 210, largeur 90 cm"; a lone "l" is more often a mistake for "1"."""
        before = ahead(found.string, found.start())
        if before.lower().endswith("taille ") or (
            found[0][0] in "lhP" and not ONE_SIDE.search(found[0], 1) and not re.search(r"\d ?(?:cm|mm|m),? $", before)
        ):
            return found[0]
        return ONE_SIDE.sub(lambda m: ("" if not m[1] else ", " if m[1].strip() else " ") + f"{SIDES[m[2]]} ", found[0])

    def _dotted(self, found: re.Match[str]) -> str:
        day, month = int(found[2]), int(found[3] or found[4])
        return f"{found[1]}{'1er' if day == 1 else day} {self.language.months[month - 1]}"
