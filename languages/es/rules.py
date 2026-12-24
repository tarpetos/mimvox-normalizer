"""Spanish: "22.Nov.2012" and "20/May/2013" are dates, "2h07m" is a time in hours and minutes."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

SEPTEMBER = 9
# "2h07m", "22h00": the letters name the hours and the minutes, so they are said. "22h30" alone is a clock.
HOURS = re.compile(r"(?<![\w.,:])(\d{1,2}) ?h ?([0-5]\d)(?: ?(min|m)(?!\w))?(?![\w:]|[.,]\d)")
# "la 5° y 6° fecha", "el 5° lugar": after an article and before a word, "°" stands for "º" or "ª".
ORDINAL = re.compile(
    r"(?<!\w)(?P<article>[Ll]a|[Ee]l|[Dd]el|[Aa]l) (?P<first>\d{1,2})°"
    r"(?: (?P<join>y|e|o|a) (?P<second>\d{1,2})°)?(?= [^\W\d_]{3})(?! (?:grados|centígrados)\b)"
)
# "Fecha de inicio: 01/2021" is a month and a year; "Ley 3/2002" and "Decreto 01/2021" are numbers of a law.
MONTH_YEAR = re.compile(r"(?<![\w/.,-])(0[1-9]|1[0-2])/((?:19|20)\d\d)(?![\w/]|[.,]\d)")
LAW = re.compile(
    r"(?i)(?:ley|decreto|resoluci[oó]n|orden|expediente|circular|acuerdo|n[º°o]\.?|n\.º|número|nro\.?)\W{0,3}$"
)
# "rodeando 180º en la vertiente": an angle, but "el 90º lugar" and "180º aniversario" are ordinals.
ANGLE = re.compile(
    r"(?<![\w.,])(?<!\b[Ee]l )(?<!\b[Ll]a )(?<!\b[Dd]el )(?<!\b[Aa]l )(?<!\bsu )(45|90|120|180|270|360)º"
    r"(?=\s*(?:[.,;:)!?]|$)|\s+(?:en|de|y|con|a|hacia|por|sobre|para|alrededor|desde|hasta|respecto"
    r"|durante|la|el)(?!\w))"
)
# "$6,590" in a text about Colombia is in pesos, unless the text speaks of dollars too.
PESOS = re.compile(
    r"(?i)(?<!\w)(?:colombia|colombian[oa]s?|chile|chilen[oa]s?|bogotá|medellín|argentina|argentin[oa]s?|buenos aires"
    r"|méxico|mexican[oa]s?|uruguay|uruguay[oa]s?)(?!\w)"
)
DOLLARS = re.compile(r"(?i)d[oó]lar|(?<!\w)(?:USD?|U\$S|EE\. ?UU|estados unidos|export\w+|import\w+)(?!\w)")
PRICE = re.compile(
    r"(?<![\w$])\$ ?([1-9]\d{0,2}(?:([.,])\d{3})(?:\2\d{3})*)"
    r"(?![\w$/]|[.,]\d| ?(?:pesos|mil|mill\w*|[A-Z]{3}|M|bill\w+)(?!\w))"
)
# "empate 1-1": a score after its word.
SCORE = re.compile(
    r"(?<!\w)((?:[Ee]mpat\w+|[Vv]enci\w+|[Vv]ictoria|[Dd]errot\w*|[Mm]arcador|[Pp]erdi\w+|[Gg]ole\w+)"
    r"(?: [^\W\d_]+){0,2} )"
    r"(\d)-(\d)(?![\w%-]|[.,:/]\d| [^\W\d_]*(?:años|horas|días|meses|puntos))"
)
# "2ºNI": an ordinal sign glued to the next word.
SIGN_GLUED = re.compile(r"(?<=\d[ºª])(?=[^\W\d_a-z])")
# "11:42Citación": a time glued to the next word.
GLUED = re.compile(r"(?<![\d:.,])(\d{1,2}:[0-5]\d)(?=[^\W\d_a-z][^\W\d_]{2})")

# Short forms of a chat that mean nothing else.
CHAT = rules.pairs(
    "tmb=también, tbn=también, tmbn=también, xfa=porfa, xfi=porfi, tqm=te quiero mucho, "
    "tkm=te quiero mucho, ntp=no te preocupes, msj=mensaje, vdd=verdad, bss=besos, grax=gracias, dsps=después, "
    "fds=fin de semana, tlf=teléfono, mñn=mañana, salu2=saludos, cdo=cuando"
)
# The full stop of a short form, unless it ends the sentence too.
STOP = r"(?:\.(?!\s*$|\s+[^\W\d_a-zà-ÿ]|\s+[¿¡]))?"
# Words before a unit that has no number: "a 5:30 el km", "peso en kg".
ONE = r"(?i:(?<!\w)((?:el|del|al|por|cada|un|medio|cuarto de|cuartos de) ))"
MANY = r"(?i:(?<!\w)((?:en|los|de|cuántos|cuantos|muchos|pocos|unos) ))"
HALVES_A = r"horas?|tazas?|cucharadas?|cucharaditas?|libras?|semanas?|onzas?|docenas?|pulgadas?"
HALVES_O = r"litros?|años?|mes(?:es)?|kilos?|metros?|vasos?|días?|kilómetros?|minutos?"
VOLTS = r"(?:1[,.]5|3|3[,.]3|3[,.]7|5|6|9|12|19|24|36|48|110|115|120|127|220|230|240|380|400)"
# No sizes and no ends of a range: "1,90 x 2,00 m", "1,50-1,80 m".
ALONE = r"(?<![\w.,/-])(?<!\d [xya×-] )(?<!\d [ao] )(?<!entre )"
HEAT = re.compile(
    r"(?<!\w)(?:[Hh]ac(?:e|en|ía|ían)|[Hh]ará|[Cc]on|[Uu]nos|[Cc]asi|[Hh]asta(?: los)?|[Aa]|[Aa] los"
    r"|[Tt]emperaturas? de"
    r"|[Mm][áa]ximas? de|[Mm][íi]nimas? de|[Ss]uper\w+(?: los)?|\d[º°](?: de máxima| a la sombra)? [yao](?: los)?) $"
)
WARM = re.compile(
    r"(?<![\w.,/-])(\d{1,2}) ?º(?=\s*(?:[,.;:!?)]|$)|\s+(?:(?P<sure>a la sombra|al sol|de (?:fiebre"
    r"|temperatura|calor|máxima"
    r"|mínima))|en|y|o|a|hoy|ayer|aquí|ahora)(?!\w))"
)
# "el 27.12 a las 20.30", "el 1/7 en Madrid": "el 1/3 de los votos" is a part.
DAY = re.compile(
    r"(?<!\w)((?:[Ee]l|[Dd]el|[Aa]l|[Dd]ía) )(0?[1-9]|[12]\d|3[01])(?:\.(0[1-9]|1[0-2])|/(0?[1-9]|1[0-2]))"
    r"(?=\s*(?:[,;!?)]|\.(?!\d)|$)|\s+(?:a las?|por la|desde|hasta|al|y|o|en)(?!\w))"
)
DAY_AND_HOUR = re.compile(r"(?<![\w.,/-])(0?[1-9]|[12]\d|3[01])/(0?[1-9]|1[0-2])(?= a las? \d)")
# The number of a case in a court: "004509-29.2019.8.26.0609".
CASE = re.compile(r"(?<![\w.,/-])\d{5,7}-\d\d\.\d{4}\.\d\.\d\d\.\d{4}(?![\w-]|[.,]\d)")
# "pedido 20260114", "DNI 12345678Z": nobody counts them.
CODE = re.compile(
    r"(?i)((?<!\w)(?:pedido|factura|expediente|referencia|contrato|póliza|albarán|cliente|ticket|reserva"
    r"|DNI|NIF|cédula|RUT"
    r"|matrícula|cuenta|incidencia|trámite)(?: (?:n[º°o]\.?|n\.º|núm\.|número"
    r"|nro\.?))?:? )(\d{6,8})(?<!000)(?!\w|[.,]\d"
    r"| ?(?:€|euros?|pesos|dólares|personas)(?!\w))"
)
IDENTITY = re.compile(r"(?<![\w.,/-])(\d{8})-?([A-HJ-NP-TV-Z])(?![\w-])")
PARTS = {(1, 2), (1, 3), (2, 3), (1, 4), (3, 4)}
# "Madrid 3 x 1 Betis", "Madrid 3 - 1 Betis"
MATCH = re.compile(
    r"(?<=[a-zà-ÿ]) (\d{1,2})( ?[xX] ?| ?[-–] ?)(\d{1,2}) (?=[A-ZÁÉÍÓÚÑ][a-zà-ÿ]{2})"
    r"(?! (?:Enero|Febrero|Marzo|Abril|Mayo|Junio|Julio|Agosto|Septiembre|Octubre|Noviembre|Diciembre)(?!\w))"
)
TEAM = re.compile(r"(?<!\w)[A-ZÁÉÍÓÚÑ][\wà-ÿ]+$")
WON = re.compile(
    r"(?i)((?<!\w)(?:gan[óoa]\w*|empat\w+|venci\w+|victoria|derrot\w+|marcador|perdi\w+|gole\w+)(?: [^\W\d_]+){0,4} )"
    r"(\d) ?x ?(\d)(?![\w,.]*\d| ?(?:c?m|euros|€)(?!\w))"
)
DUE = (
    r"(?i)(?<!\w)((?:deb|pag|cuest|cost|cobr)[a-záéíóú]{1,4}(?: (?:solo|sólo|unos|ya|casi|hoy))? )([1-9]\d{0,2}),(\d\d)"
    r"(?=\s*(?:[,.;!?)](?!\d)|$)|\s+(?:del?|por|al?|en|cada|la|el|y|más|entre)(?!\w))"
)


def why(found: re.Match[str]) -> str:
    """Say "xq" as "por qué" where a question starts with it, else as "porque"."""
    before, after = found.string[: found.start()].rstrip(" ¿"), re.search(r"[.!?\n]", found.string[found.end() :])
    starts = not before or before[-1] in ".,!?\n:;" or re.search(r"(?i)(?<!\w)(?:y|pero|tú|tu|oye|entonces)$", before)
    said = "por qué" if starts and after and after[0] == "?" else "porque"
    return said.capitalize() if found[0][0].isupper() else said


def counted(found: re.Match[str]) -> str:
    """Write one of a thing in the singular: "1 1/2 cucharadas" is "1 cucharada"."""
    one = "mes" if found[2].startswith("mes") else found[2].removesuffix("s")
    return f"{found[1]} {one if found[1] == '1' else found[2]}"


def volts(found: re.Match[str]) -> str:
    return f"{found[1]} V {found[2]} amperio{'' if found[2] == '1' else 's'}"


# How the text is written in one way before numbers are looked for.
WRITTEN = (
    (r"(?<![\w@])([Tt])fno\.?(?!\w)", r"\1eléfono"),
    rules.chat(CHAT),
    # "1 Tb" is a size of a disk.
    (rf"{rules.CHAT_START}(?<!\d )(?<!\bum )(?<!\bun )([Tt])b{rules.CHAT_END}", r"\1ambién"),
    (
        (
            rf"{rules.CHAT_START}(?<![-–•*] )(?<!letra )(?<!carga )(?<!valor )(?<!variable )(?<!\b\w y )(?<!\b\w, )"
            r"q(?= [^\W\d_]{2}| [a\d]|[?!,])"
        ),
        "que",
    ),
    (rf"{rules.CHAT_START}Q(?= (?:tal|haces|pasa|no|te|me|se|es|si)(?!\w))", "Que"),
    (rf"{rules.CHAT_START}[xXpP]q{rules.CHAT_END}", why),
    (rf"{rules.CHAT_START}(?<!\d )x (?=(?:fa|favor|eso|todo|ti|mí|mi|aquí|ahora|la|el|internet)(?!\w))", "por "),
    (
        (
            r"(?<=[a-zà-ÿ]{2} )(?<!eje )(?<!iable )(?<!valor )(?<!letra )(?<!nita )x (?=(?!(?:es|de|en|son"
            r"|se)(?!\w))[a-zà-ÿ]{2})"
        ),
        "por ",
    ),
    (r"(?<![\w./])c/u(?!\w)", "cada uno"),
    (r"(?<!\w)(?<!\bel )([Ss])/n(?![\w/])", r"\1in número"),
    # "antes d los": "vitamina d" is a letter.
    (
        (
            r"(?<=[a-zà-ÿ]{2} )(?<!vitamina )(?<!letra )(?<!clase )(?<!grupo )(?<!punto )(?<!pl"
            r"an )(?<!opción )(?<!apartado )(?<!inciso )(?<!tipo )(?<!sección )d (?=[a-zà-ÿ]{2})"
        ),
        "de ",
    ),
    # Days and months.
    (r"(?<!\w)([Mm])ar\. (?=\d{1,2} de )", r"\1artes "),
    (r"(?<!\w)([Ll])un\.? (?=\d)", r"\1unes "),
    (r"(?<![\w-])L ?[-–] ?V(?![\w-])", "lunes a viernes"),
    (r"(?<![\w-])L ?[-–] ?D(?![\w-])", "lunes a domingo"),
    # Room, page, telephone and other things with a number.
    (rf"(?<![\w.,])1 hab(?!\w){STOP}", "1 habitación"),
    (rf"(?<![\w.,])([2-9]|1\d) habs?(?!\w){STOP}(?!/)", r"\1 habitaciones"),
    (rf"(?<=\d) habs?(?!\w){STOP}(?!/)", " habitantes"),
    (r"(?<!\w)([Hh])ab\.? (?=\d)", r"\1abitación "),
    (r"(?<!\w)([Pp])[áa]g\.? ?(?=\d)", r"\1ágina "),
    (r"(?<!\w)([Pp])[áa]gs\.? ?(?=\d)", r"\1áginas "),
    (r"(?<!\w)([Aa])rt (?=\d)", r"\1rtículo "),
    (r"(?<!\w)([Vv])ol (?=\d)", r"\1olumen "),
    (r"(?<!\w)([Tt])el (?=\+?\d)", r"\1eléfono "),
    (r"(?<!\w)([Rr])ef\. ?(?=\d)", r"\1eferencia "),
    (r"(?<!\w)([Mm])áx\.?(?= \d)", r"\1áximo"),
    (r"(?<!\w)([Mm])ín\.?(?= \d)", r"\1ínimo"),
    (r"(?<!\w)([Aa])prox(?![\w.])", r"\1proximadamente"),
    (r"(?<=%) ?[Dd]to(?!\w)\.?|(?<!\w)dto\.?(?= (?:del )?\d+ ?%)", " descuento"),
    # A unit after a word: "a 5:30 el km", "3 € el kg".
    (rf"{ONE}kg(?![\w/²])", r"\1kilo"),
    (rf"{ONE}km(?![\w/²]|\.\w| ?\d)", r"\1kilómetro"),
    (rf"{ONE}m[²2](?![\w/])", r"\1metro cuadrado"),
    (rf"{ONE}[kK][wW]h(?![\w/])", r"\1kilovatio hora"),
    (rf"{MANY}kg(?![\w/²])", r"\1kilos"),
    (rf"{MANY}km(?![\w/²]|\.\w| ?\d)", r"\1kilómetros"),
    (rf"{ONE}km/h(?!\w)", r"\1kilómetro por hora"),
    (r"(?<=[a-z] )km/h(?!\w)", "kilómetros por hora"),
    (rf"{MANY}m[²2](?![\w/])", r"\1metros cuadrados"),
    (rf"{MANY}[kK][wW]h(?![\w/])", r"\1kilovatios hora"),
    (r"(?<![\w.,])(0\d{2,}) ?[kK][wW]h(?![\w/])", r"\1 kilovatios hora"),
    (r"(?<![\w.,])(0\d{2,}) ?m[³3](?![\w/])", r"\1 metros cúbicos"),
    (r"(?<![\w.,:/-])0([1-9]) (?=(?:min|h|hs|hrs|seg|kg|km|cm)(?!\w))", r"\1 "),
    # "5v 2A", "corriente de 10A": "calle 10A" is a house.
    (rf"(?<![\w.,/-])({VOLTS}) ?[vV] ?[/,y]? ?(\d{{1,2}}(?:[.,]\d)?) ?A(?!\w)", volts),
    (rf"(?<![\w.,/-])(?<!\bf\. )(?<!fol\. )({VOLTS})v(?!\w)", r"\1 V"),
    (
        r"(?i)((?<!\w)(?:corriente|fusible|magnetotérmico|intensidad|disyuntor)[^\d\n.]{0,20}\d+) ?A(?!\w)",
        r"\1 amperios",
    ),
    # A range of whole hours: "de 13:00 a 16:00 h".
    (r"(?<![\w:.,])0?(\d{1,2}):00 ?(?:h|hs|hrs)(?![\w/])(?:\.(?=\s+[a-zà-ÿ\d(]))?", r"\1 horas"),
    # "1,90 m" is "un metro noventa".
    (rf"{ALONE}1[.,]([1-9]\d) ?m(?![\w/²³]|\. ?\w)", r"un metro \1"),
    (rf"{ALONE}([2-9])[.,]([1-9]\d) ?m(?![\w/²³]|\. ?\w)", r"\1 metros \2"),
    (DUE, r"\1\2 con \3"),
    # "4 1/2 horas" is "cuatro horas y media".
    (rf"{ALONE}(\d{{1,2}}) ?(?:1/2|½) ({HALVES_A})(?!\w)", lambda m: f"{counted(m)} y media"),
    (rf"{ALONE}(\d{{1,2}}) ?(?:1/2|½) ({HALVES_O})(?!\w)", lambda m: f"{counted(m)} y medio"),
    (r"(?<=\d) ?r\.p\.m\.?(?!\w)", " rpm"),
    # Signs.
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+\+(?![\w+])", r"\1 más más más"),
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+(?![\w+])", r"\1 más más"),
    (r"(?<![\w+#.-])(AB|[ABO]|Rh|RH)\+(?![\w+])", r"\1 más"),
    (rules.TIMES, "por "),
    (r"(?<![\w.,/-])1(?= ?[¿¡])", "uno"),
)


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.months = {short: month for month in language.months for short in (month.lower(), month[:3].lower())}
        self.months |= dict.fromkeys(["sept", "set"], language.months[SEPTEMBER - 1])
        months = rules.either([*self.months])
        self.written = rules.written(WRITTEN)
        # "sept. 2024", "dic/2024": "mar 2024" is a month too, as no weekday stands before a year.
        short = rules.either([name for name in self.months if len(name) < 5 and name not in language.months])
        self.short_month = re.compile(
            rf"(?<![\w./-])((?i:{short}))(?:\.? |/|\. ?/ ?)(?=(?:19|20)\d\d(?![\w/-]|[.,]\d))"
        )
        self.dotted_date = re.compile(rf"(?<![\w.,])(\d{{1,2}})([./])((?i:{months}))\2((?:19|20)\d\d)(?!\w|[.,]\d)")

    def _month_year(self, found: re.Match[str]) -> str:
        if LAW.search(found.string[max(0, found.start() - 30) : found.start()]):
            return found[0]
        return f"{self.language.months[int(found[1]) - 1]} de {found[2]}"

    def prepare(self, text: str) -> str:
        text = self.dotted_date.sub(lambda m: f"{m[1]} de {self.months[m[3].lower()]} de {m[4]}", text)
        text = GLUED.sub(r"\1 ", text)
        text = ORDINAL.sub(ordinal, text)
        say = self.language.unbent
        text = SCORE.sub(lambda m: f"{m[1]}{say(int(m[2]))} a {say(int(m[3]))}", text)
        text = ANGLE.sub(r"\1°", text)
        if "$" in text and PESOS.search(text) and not DOLLARS.search(text):
            text = PRICE.sub(lambda m: f"{m[1].replace(',', '.')} pesos", text)
        text = SIGN_GLUED.sub(" ", text)
        text = MONTH_YEAR.sub(self._month_year, text)
        text = HOURS.sub(lambda m: hours_and_minutes(self.language, m, " "), text)
        return self._everyday(text.replace("\u00a0", " ").replace("\u202f", " "))

    def _everyday(self, text: str) -> str:
        """Short forms, days, units and scores as people type them."""
        text = rules.dialled(
            self.language,
            rules.english_dates(self.language, rules.dashed_dates(text), " de "),
            "asterisco",
            "almohadilla",
        )
        text = CASE.sub(lambda m: rules.spelled(self.language, m[0]), text)
        text = CODE.sub(lambda m: f"{m[1]}{rules.spelled(self.language, m[2])}", text)
        text = IDENTITY.sub(lambda m: f"{rules.spelled(self.language, m[1])} {m[2]}", text)
        text = self.short_month.sub(self._short_month, text)
        text = DAY.sub(self._day, text)
        text = DAY_AND_HOUR.sub(lambda m: f"{int(m[1])} de {self.language.months[int(m[2]) - 1]}", text)
        text = WARM.sub(self._warm, text)
        text = MATCH.sub(self._match, text)
        say = self.language.unbent
        text = WON.sub(lambda m: f"{m[1]}{say(int(m[2]))} a {say(int(m[3]))}", text)
        return self.written(text)

    def _short_month(self, found: re.Match[str]) -> str:
        """Say "Dic. 2024" as "Diciembre de 2024", but in "15 dic. 2024" the date is read later."""
        if re.search(r"\d (?:de )?$", rules.ahead(found.string, found.start())):
            return found[0]
        month = self.months[found[1].lower()]
        return f"{month.capitalize() if found[1][0].isupper() else month} de "

    @staticmethod
    def _warm(found: re.Match[str]) -> str:
        """Say "hace 41º en Sevilla" as degrees, as "el 41º" and "el puesto 41º" are ordinals."""
        return (
            f"{found[1]} grados" if found["sure"] or HEAT.search(rules.ahead(found.string, found.start())) else found[0]
        )

    def _day(self, found: re.Match[str]) -> str:
        day, month = int(found[2]), int(found[3] or found[4])
        if found[4] and (day, month) in PARTS | {(24, 7)}:
            return found[0]
        return f"{found[1]}{day} de {self.language.months[month - 1]}"

    def _match(self, found: re.Match[str]) -> str:
        """The points of a match between two names. "3 - 5" may be a range, "3 - 1" is none."""
        one, two = int(found[1]), int(found[3])
        team = TEAM.search(rules.ahead(found.string, found.start()))
        if not team or max(one, two) > 15 or ("x" not in found[2].lower() and one < two and one):
            return found[0]
        return f" {self.language.unbent(one)} a {self.language.unbent(two)} "


def hours_and_minutes(language: Language, found: re.Match[str], join: str) -> str:
    """Say "2h07m" as "dos horas siete minutos" and "22h00" as "veintidós horas"."""
    hour, minute = int(found[1]), int(found[2])
    if hour > 24 or (minute and not found[3]):
        return found[0]
    said = language.choices((hour, "", "duration-hour", ""))[0]
    if minute:
        said += join + language.choices((minute, "", "duration-minute", ""))[0]
    return said


def ordinal(found: re.Match[str]) -> str:
    sign = "ª" if found["article"].lower() == "la" else "º"
    second = f" {found['join']} {found['second']}{sign}" if found["second"] else ""
    return f"{found['article']} {found['first']}{sign}{second}"
