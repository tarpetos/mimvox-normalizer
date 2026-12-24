"""Portuguese: "14.ago.2019" is a date, "calibre .38" is "calibre ponto trinta e oito" and "05h12m" names its units."""

import re
from typing import TYPE_CHECKING

from mimvox_normalizer import rules

if TYPE_CHECKING:
    from mimvox_normalizer.language import Language

CALIBER = re.compile(r"(?<=[Cc]alibre )\.(\d{2,3})(?!\w|[.,]\d)")
# "05h12m", "23h30min": the letters name the hours and the minutes, so they are said. "22h30" alone is a clock.
HOURS = re.compile(r"(?<![\w.,:])(\d{1,2}) ?h ?([0-5]\d) ?(min|m)(?![\w:]|[.,]\d)")
# "Nos 2ºs anos": an ordinal in the plural, each word with an "s".
PLURAL_ORDINAL = re.compile(r"(?<![\w.,])(\d{1,3})\.?([ºª])s(?!\w)")
# "abre em 90º," is an angle: "º" after a number from 30 with no word after it, and no article before it.
DEGREES = re.compile(
    r"(?<![\w.,])(?<!\b[oa] )(?<!\b[dnOA][oa] )(?<!\bao )(?<!\bseu )(?<!\bsua )"
    r"([3-9]\d|[1-3]\d\d)º(?=\s*(?:[.,;:)!?]|$))"
)
# "15ABR19": a day, a month in capitals and a year, written together.
COMPACT = re.compile(
    r"(?<![\w/.,-])(0?[1-9]|[12]\d|3[01])(JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ)(\d\d|(?:19|20)\d\d)(?!\w)"
)
# "15ABR19" is 2019 and "3MAR98" is 1998.
CENTURY_ENDS = 35
SHORT_MONTHS = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
# "01/2020-12/2020": from one month to another.
MONTHS = re.compile(
    r"(?<![\w./-])(0[1-9]|1[0-2])/((?:19|20)\d\d) ?[-–] ?(0[1-9]|1[0-2])/((?:19|20)\d\d)(?![\w/-]|[.,]\d)"
)
# "empate de 1-1": a score after its word.
SCORE = re.compile(
    r"(?<!\w)((?:[Ee]mpat\w+|[Vv]enc\w+|[Vv]itória|[Dd]errot\w*|[Pp]lacar|[Pp]erd\w+|[Gg]ole\w+)(?: [^\W\d_]+){0,2} )"
    r"(\d)-(\d)(?![\w%-]|[.,:/]\d| [^\W\d_]*(?:anos|horas|dias|meses|pontos))"
)
# "2ºAno": an ordinal sign glued to the next word.
SIGN_GLUED = re.compile(r"(?<=\d[ºª])(?=[^\W\d_a-z])")
# "11:42Citação": a time glued to the next word.
GLUED = re.compile(r"(?<![\d:.,])(\d{1,2}:[0-5]\d)(?=[^\W\d_a-z][^\W\d_]{2})")

# Short forms of a chat that mean nothing else.
CHAT = rules.pairs(
    "vc=você, vcs=vocês, hj=hoje, dps=depois, pfv=por favor, pfvr=por favor, blz=beleza, vlw=valeu, flw=falou, "
    "obg=obrigado, pq=porque, tbm=também, mto=muito, mta=muita, mtos=muitos, mtas=muitas, "
    "qdo=quando, qnd=quando, qndo=quando, qto=quanto, cmg=comigo, ctg=contigo, msm=mesmo, amh=amanhã, sdds=saudades, "
    "bjs=beijos, bj=beijo, kd=cadê, tds=todos, td=tudo, msg=mensagem, msgs=mensagens, vdd=verdade, ngm=ninguém, "
    "mds=meu Deus, gnt=gente, dms=demais, oq=o que, ñ=não, aq=aqui, agr=agora, qlqr=qualquer"
)
# The full stop of a short form, unless it ends the sentence too.
STOP = r"(?:\.(?!\s*$|\s+[^\W\d_a-zà-ÿ]))?"
# Words before a unit that has no number: "R$ 59,90 o kg", "peso em kg".
ONE = r"(?i:(?<!\w)((?:o|do|ao|no|pelo|por|cada|um|meio|quarto de|quartos de) ))"
MANY = r"(?i:(?<!\w)((?:em|os|de|dos|quantos|muitos|poucos|uns) ))"
VOLTS = r"(?:1[,.]5|3|3[,.]3|3[,.]7|5|6|9|12|19|24|36|48|110|115|120|127|220|230|240|380|400|440)"
# No sizes and no ends of a range: "1,90 x 2,00 m", "1,50-1,80 m".
ALONE = r"(?<![\w.,/-])(?<!\d [xeà×-] )(?<!\d [ao] )(?<!entre )"
HALVES_A = r"horas?|xícaras?|colher(?:es)?|libras?|semanas?|dúzias?|polegadas?"
HALVES_O = r"litros?|anos?|m[êe]s(?:es)?|quilos?|metros?|copos?|dias?|quilômetros?|minutos?"
HEAT = re.compile(
    r"(?<!\w)(?:[Ff]az(?:em|endo|ia|iam)?|[Ff]ez|[Cc]om|[Uu]ns|[Qq]uase|[Aa]té(?: os)?|[Cc]heg\w+ (?:a"
    r"|aos)|[Mm]arc\w+|[Bb]at\w+"
    r"|(?:[Tt]emperatura|[Ss]ensação(?: térmica)?|[Mm]áxima|[Mm]ínima|[Ff]ebre) de|\d[º°](?: de máxima"
    r"| à sombra)? [ea]) $"
)
WARM = re.compile(
    r"(?<![\w.,/-])(\d{1,2}) ?º(?=\s*(?:[,.;:!?)]|$)|\s+(?:(?P<sure>à sombra|no sol|de (?:febre"
    r"|temperatura|calor|máxima"
    r"|mínima))|em|no|na|e|ou|a|hoje|ontem|aqui|agora|lá)(?!\w))"
)
# "dia 27.12", "dia 1/7", "27/12 às 20h"
DAY = re.compile(
    r"(?<!\w)([Dd]ias? )(0?[1-9]|[12]\d|3[01])(?:\.(0[1-9]|1[0-2])|/(0?[1-9]|1[0-2]))(?![\w/%-]|[.,]\d)"
    r"|(?<![\w.,/-])(0?[1-9]|[12]\d|3[01])/(0?[1-9]|1[0-2])(?= (?:às|à|as) \d)"
)
# "Flamengo 2 x 0 Vasco", "Flamengo 3 - 1 Vasco"
MATCH = re.compile(
    r"(?<=[a-zà-ÿ]) (\d{1,2})( ?[xX] ?| ?[-–] ?)(\d{1,2}) (?=[A-ZÀ-Ý][a-zà-ÿ]{2})"
    r"(?! (?:Janeiro|Fevereiro|Março|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro)(?!\w))"
)
TEAM = re.compile(r"(?<!\w)[A-ZÀ-Ý][\wà-ÿ]+$")
WON = re.compile(
    r"(?i)((?<!\w)(?:gol\w*|empat\w+|placar|venc\w+|vitória|ganh\w+|perd\w+|derrot\w+)[^\n\d.!?]{0,60} )(\d) ?x ?(\d)"
    r"(?![\w,.]*\d| ?(?:c?m|metros|reais)(?!\w))"
)
DUE = (
    r"(?i)(?<!\w)((?:dev|pag|cust|cobr)[a-záéíóúâêô]{1,4}(?: (?:só|uns|já|quase|hoje))? )([1-9]\d{0,2}),(\d\d)"
    r"(?=\s*(?:[,.;!?)](?!\d)|$)|\s+(?:d[eao]|por|para|pra|em|cada|a|o|e|mais|entre)(?!\w))"
)
# "004509-29.2019.8.26.0609" of a case in a court, "123.456.789-09" of a person, "12.345.678/0001-90" of a company,
# "12.345.678-9" of an identity card and "11726-000" of a post office.
CODES = re.compile(
    r"(?<![\w.,/-])(?:\d{5,7}-\d\d\.\d{4}\.\d\.\d\d\.\d{4}|\d{3}\.\d{3}\.\d{3}-\d\d"
    r"|\d\d\.\d{3}\.\d{3}(?:/\d{4}-\d\d|-\d)"
    r"|\d{5}-\d{3})(?![\w/-]|[.,]\d)"
)
CODE = re.compile(
    r"(?i)((?<!\w)(?:pedido|NF|NF-e|nota fiscal|protocolo|processo|contrato|matrícula|cliente|fatura"
    r"|boleto|reserva|RG|conta"
    r"|código|chamado)(?: (?:n[º°o]\.?|n\.º|número|nr\.?))?:? )(\d{6,8})(?<!000)(?!\w|[.,]\d| ?(?:€"
    r"|euros?|reais|pessoas)(?!\w))"
)
# "11 98765-4321": a mobile telephone.
MOBILE = re.compile(r"(?<![\w.,/+-])(?<!\d )\(?([1-9]\d)\)? ?(9\d{4}[ -]?\d{4})(?![\w-]|[.,]\d| \d)")
# "na R. das Flores", "R. Augusta, 1500": "R. Kelly" is a name.
STREETS = {
    "R": "rua",
    "Tv": "travessa",
    "Trav": "travessa",
    "Al": "alameda",
    "Pç": "praça",
    "Pc": "praça",
    "Est": "estrada",
}
STREET = re.compile(
    r"(?:(?P<at>(?<!\w)(?:[Nn]a|[Dd]a|[Àà]|[Pp]ela|[Nn]esta|[Nn]essa) )|(?:^|(?<=[\n,:;(–-])"
    r"|(?<=[,:;–-] )))(?P<short>R|Tv|Trav|Al|Pç|Pc|Est)\. ?"
    r"(?=(?:d[aeo]s? )?[A-ZÀ-Ý\d])(?P<sure>(?=(?:[A-ZÀ-Ý][\wà-ÿ]*\.? |d[aeo]s? |e "
    r"|\d+ (?:de )?){0,6}[\wà-ÿ]+,? (?:n[º°o]?\.? ?)?\d{1,5}(?!\d)))?"
)


def counted(found: re.Match[str]) -> str:
    """Write one of a thing in the singular: "1 1/2 colheres" is "1 colher"."""
    one = re.sub("(?<=[rs])es$|(?<=[ao])s$", "", found[2])
    return f"{found[1]} {one if found[1] == '1' else found[2]}"


def volts(found: re.Match[str]) -> str:
    return f"{found[1]} V {found[2]} ampere{'' if found[2] == '1' else 's'}"


# How the text is written in one way before numbers are looked for.
WRITTEN = (
    rules.chat(CHAT),
    # "1 Tb" is a size of a disk.
    (rf"{rules.CHAT_START}(?<!\d )(?<!\bum )(?<!\bun )([Tt])b{rules.CHAT_END}", r"\1ambém"),
    # "Mt 28" is a book.
    (rf"{rules.CHAT_START}mt{rules.CHAT_END}", "muito"),
    (
        (
            rf"{rules.CHAT_START}(?<![-–•*] )(?<!letra )(?<!carga )(?<!valor )(?<!variável )(?<!\b\w e )(?<!\b\w, )"
            r"q(?= [^\W\d_]{2}| [aeoéà\d]|[?!,])"
        ),
        "que",
    ),
    (rf"{rules.CHAT_START}Q(?= (?:bom|tal|isso|foi|vc|você|legal|saudades?)(?!\w))", "Que"),
    (
        (
            rf"{rules.CHAT_START}n (?=(?:sei|vou|quero|posso|tem|tenho|tô|to|dá|consigo|precisa|vai|foi|gosto"
            rf"|era|pode)(?!\w))"
        ),
        "não ",
    ),
    (rf"{rules.CHAT_START}pf{rules.CHAT_END}(?=[,.!?]| ?$)", "por favor"),
    (r"(?<=(?:.no|.do|bom|sse|ste) )fds(?!\w)", "fim de semana"),
    (r"(?<![\w/])(?<!\bo )([Ss])/n(?:[º°]|(?![\w/]))", r"\1em número"),
    (r"(?<![\w/])([Cc])/ ?(?=\d)", r"\1om "),
    (r"(?<![\w/])([Pp])/ ?(?=\d)", r"\1ara "),
    (r"(?<![\w-])(?<!freio )(?<!freios )abs(?=\s*(?:[,.!]|$))", "abraços"),
    # "antes d los": "vitamina d" is a letter.
    (
        (
            r"(?<=[a-zà-ÿ]{2} )(?<!vitamina )(?<!letra )(?<!classe )(?<!grupo )(?<!ponto )(?<!"
            r"plano )(?<!opção )(?<!alínea )(?<!inciso )(?<!tipo )(?<!turma )d (?=[a-zà-ÿ]{2})"
        ),
        "de ",
    ),
    # Days.
    (r"(?<!\w)([Qq])ua\.?(?= \d{1,2} ?(?:h|:|/))", r"\1uarta"),
    (r"(?<!\w)([Qq])ui\.?(?= \d{1,2} ?(?:h|:|/))", r"\1uinta"),
    (r"(?<!\w)((?:na|Na|nessa|nesta) )seg(?!\w)", r"\1segunda"),
    (r"(?<!\w)((?:na|Na|nessa|nesta) )ter(?= (?:às|as|à|de manhã|dia|\d)|\s*(?:[,.!?;]|$))", r"\1terça"),
    (r"(?<!\w)((?:na|Na|nessa|nesta) )qua(?!\w)", r"\1quarta"),
    (r"(?<!\w)((?:na|Na|nessa|nesta) )qui(?!\w)", r"\1quinta"),
    (r"(?<!\w)((?:na|Na|nessa|nesta) )sex(?!\w| (?:shop|tape|symbol|appeal))", r"\1sexta"),
    # Money that is named twice: "R$ 100 mil reais".
    (r"(R\$ ?\d[\d.,]*(?: (?:mil|milh\w+|bilh\w+|trilh\w+|mi|bi))?) (?:de )?rea(?:is|l)(?!\w)", r"\1"),
    (r"(€ ?\d[\d.,]*(?: (?:mil|milh\w+))?) (?:de )?euros?(?!\w)", r"\1"),
    # Room, block, page and other things with a number.
    (r"(?<!\w)([Pp])[áa]g\.? ?(?=\d)", r"\1ágina "),
    (r"(?<!\w)([Pp])[áa]gs\.? ?(?=\d)", r"\1áginas "),
    (r"(?<!\w)([Aa])rt (?=\d)", r"\1rtigo "),
    (r"(?<!\w)([Vv])ol (?=\d)", r"\1olume "),
    (r"(?<!\w)([Tt])el (?=\(?\+?\d)", r"\1elefone "),
    (r"(?<!\w)([Nn])(?:úm|um|r)\. ?(?=\d)", r"\1úmero "),
    (r"(?<!\w)([Mm])áx\.?(?= \d)", r"\1áximo"),
    (r"(?<!\w)([Mm])ín\.?(?= \d)", r"\1ínimo"),
    (r"(?<!\w)([Aa])prox(?![\w.])", r"\1proximadamente"),
    (r"(?<!\w)([Bb])l\.? ?(?=(?:[A-Z]|\d{1,2})(?!\w))", r"\1loco "),
    (r"(?<!\w)([Qq])d\.? ?(\d+)(,?) (?:[Ll]t|[Ll]ote)\.? ?(?=\d)", r"\1uadra \2\3 lote "),
    (r"(?<!\w)([Qq])d\.? ?(?=\d)", r"\1uadra "),
    (rf"(?<=\d )q(?:u?a?r)?tos?(?!\w){STOP}", "quartos"),
    (rf"(?<=\d )qts(?!\w){STOP}", "quartos"),
    (rf"(?<![\w.,])1 (?:un|unid)(?!\w){STOP}", "1 unidade"),
    (rf"(?<=\d )(?:un|und|unid|unids|uns)(?!\w){STOP}", "unidades"),
    (rf"(?<![\w.,])1 pçs?(?!\w){STOP}", "1 peça"),
    (rf"(?<=\d )pçs?(?!\w){STOP}", "peças"),
    (rf"(?<![\w.,])1 cx(?!\w){STOP}", "1 caixa"),
    (rf"(?<=\d )cxs?(?!\w){STOP}", "caixas"),
    (r"(?<![\w.,])1 (?:col|c)\. (?=(?:de )?\(?(?:sopa|chá|café|sobremesa))", "1 colher "),
    (r"(?<=\d )(?:col|c)\. (?=(?:de )?\(?(?:sopa|chá|café|sobremesa))", "colheres "),
    # A unit after a word.
    (rf"{ONE}kg(?![\w/²])", r"\1quilo"),
    (rf"{ONE}km(?![\w/²]|\.\w| ?\d)", r"\1quilômetro"),
    (rf"{ONE}m[²2](?![\w/])", r"\1metro quadrado"),
    (rf"{ONE}[kK][wW]h(?![\w/])", r"\1quilowatt-hora"),
    (rf"{MANY}kg(?![\w/²])", r"\1quilos"),
    (rf"{MANY}km(?![\w/²]|\.\w| ?\d)", r"\1quilômetros"),
    (rf"{MANY}m[²2](?![\w/])", r"\1metros quadrados"),
    (rf"{MANY}[kK][wW]h(?![\w/])", r"\1quilowatts-hora"),
    (rf"{ONE}km/h(?!\w)", r"\1quilômetro por hora"),
    (r"(?<=[a-z] )km/h(?!\w)", "quilômetros por hora"),
    (r"(?<![\w.,])(0\d{2,}) ?[kK][wW]h(?![\w/])", r"\1 quilowatts-hora"),
    (r"(?<![\w.,])(0\d{2,}) ?m[³3](?![\w/])", r"\1 metros cúbicos"),
    (r"(?<![\w.,:/-])0([1-9]) (?=(?:min|h|hs|hrs|seg|kg|km|cm)(?!\w))", r"\1 "),
    # "5v 2A", "corrente de 10A": "casa 10A" is a house.
    (rf"(?<![\w.,/-])({VOLTS}) ?[vV] ?[/,e]? ?(\d{{1,2}}(?:[.,]\d)?) ?A(?!\w)", volts),
    (rf"(?<![\w.,/-])(?<!\bf\. )(?<!\bfl\. )({VOLTS})v(?!\w)", r"\1 V"),
    (r"(?i)((?<!\w)(?:corrente|fusível|disjuntor|tomada|intensidade)[^\d\n.]{0,20}\d+) ?A(?!\w)", r"\1 amperes"),
    # "1,90 m" is "um metro e noventa".
    (rf"{ALONE}1[.,]([1-9]\d) ?m(?![\w/²³]|\. ?\w)", r"um metro e \1"),
    (rf"{ALONE}([2-9])[.,]([1-9]\d) ?m(?![\w/²³]|\. ?\w)", r"\1 metros e \2"),
    (DUE, r"\1\2 e \3"),
    # "4 1/2 horas" is "quatro horas e meia".
    (rf"{ALONE}(\d{{1,2}}) ?(?:1/2|½) ({HALVES_A})(?!\w)", lambda m: f"{counted(m)} e meia"),
    (rf"{ALONE}(\d{{1,2}}) ?(?:1/2|½) ({HALVES_O})(?!\w)", lambda m: f"{counted(m)} e meio"),
    # Signs.
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+\+(?![\w+])", r"\1 mais mais mais"),
    (r"(?<![\w+#.-])(AB|[AB0O]|Rh|RH)\+\+(?![\w+])", r"\1 mais mais"),
    (r"(?<![\w+#.-])(AB|[ABO]|Rh|RH)\+(?![\w+])", r"\1 mais"),
    (rules.TIMES, "vezes "),
)


class Rules(rules.Rules):
    def __init__(self, language: Language) -> None:
        super().__init__(language)
        self.months = {short: month for month in language.months for short in (month.lower(), month[:3].lower())}
        months = rules.either([*self.months])
        self.written = rules.written(WRITTEN)
        # "dez/2024", "Dez. 2024", "10/dez"
        short = rules.either([month[:3].lower() for month in language.months])
        self.short_month = re.compile(rf"(?<![\w./-])((?i:{short}))(?:\. |/|\. ?/ ?)(?=(?:19|20)\d\d(?![\w/-]|[.,]\d))")
        self.slash_month = re.compile(rf"(?<![\w.,/-])(0?[1-9]|[12]\d|3[01])/((?i:{short}))(?![\w/.])")
        self.dotted_date = re.compile(rf"(?<![\w.,])(\d{{1,2}})\.((?i:{months}))\.((?:19|20)\d\d)(?![\w.]|,\d)")

        # "Gn 16.14": the chapter and the verse, with a full stop as in Brazil.
        self.verse = re.compile(
            rf"(?<![\w.])((?:{rules.either(language.books)}) )(\d{{1,3}})\.(\d{{1,3}})(?=[-–,;:)\]\s]|\.?$|\.\s)"
        )

    def prepare(self, text: str) -> str:
        text = self.verse.sub(r"\1\2:\3", text)
        text = MONTHS.sub(self._months, text)
        say = self.language.unbent
        text = SCORE.sub(lambda m: f"{m[1]}{say(int(m[2]))} a {say(int(m[3]))}", text)
        text = self.dotted_date.sub(lambda m: f"{m[1]} de {self.months[m[2].lower()]} de {m[3]}", text)
        language = self.language
        text = GLUED.sub(r"\1 ", text)
        text = SIGN_GLUED.sub(" ", text)
        text = COMPACT.sub(self._compact, text)
        text = HOURS.sub(self._hours, text)
        text = PLURAL_ORDINAL.sub(self._plural_ordinal, text)
        text = DEGREES.sub(r"\1°", text)
        text = CALIBER.sub(lambda m: f"ponto {language.say(language.counting, int(m[1])) or m[1]}", text)
        return self._everyday(text.replace("\u00a0", " ").replace("\u202f", " "))

    def _everyday(self, text: str) -> str:
        """Short forms, days, units and scores as people type them."""
        text = rules.dialled(
            self.language,
            rules.english_dates(self.language, rules.dashed_dates(text), " de "),
            "asterisco",
            "jogo da velha",
        )
        said = self.language.unbent
        text = MOBILE.sub(lambda m: f"{said(int(m[1]))}, {rules.spelled(self.language, m[2])}", text)
        text = CODES.sub(lambda m: rules.spelled(self.language, m[0]), text)
        text = CODE.sub(lambda m: f"{m[1]}{rules.spelled(self.language, m[2])}", text)
        text = STREET.sub(self._street, text)
        text = self.short_month.sub(self._short_month, text)
        text = self.slash_month.sub(lambda m: f"{int(m[1])} de {self.months[m[2].lower()]}", text)
        text = DAY.sub(self._day, text)
        text = WARM.sub(self._warm, text)
        text = MATCH.sub(self._match, text)
        text = WON.sub(lambda m: f"{m[1]}{said(int(m[2]))} a {said(int(m[3]))}", text)
        return self.written(text)

    @staticmethod
    def _street(found: re.Match[str]) -> str:
        if not found["at"] and found["sure"] is None:
            return found[0]
        name = STREETS[found["short"]]
        return f"{found['at'] or ''}{name if found['at'] else name.capitalize()} "

    def _short_month(self, found: re.Match[str]) -> str:
        """Say "Dez. 2024" as "Dezembro de 2024", but in "15 dez. 2024" the date is read later."""
        if re.search(r"\d (?:de )?$", rules.ahead(found.string, found.start())):
            return found[0]
        month = self.months[found[1].lower()]
        return f"{month.capitalize() if found[1][0].isupper() else month} de "

    @staticmethod
    def _warm(found: re.Match[str]) -> str:
        """Say "faz 41º no Rio" as degrees, as "o 41º" and "ficou em 41º" are ordinals."""
        return (
            f"{found[1]} graus" if found["sure"] or HEAT.search(rules.ahead(found.string, found.start())) else found[0]
        )

    def _day(self, found: re.Match[str]) -> str:
        day, month = int(found[2] or found[5]), int(found[3] or found[4] or found[6])
        return f"{found[1] or ''}{day} de {self.language.months[month - 1]}"

    def _match(self, found: re.Match[str]) -> str:
        """The points of a match between two names. "3 - 5" may be a range, "3 - 1" is none."""
        one, two = int(found[1]), int(found[3])
        team = TEAM.search(rules.ahead(found.string, found.start()))
        if not team or max(one, two) > 15 or ("x" not in found[2].lower() and one < two and one):
            return found[0]
        return f" {self.language.unbent(one)} a {self.language.unbent(two)} "

    def _months(self, found: re.Match[str]) -> str:
        names = self.language.months
        return f"{names[int(found[1]) - 1]} de {found[2]} a {names[int(found[3]) - 1]} de {found[4]}"

    def _compact(self, found: re.Match[str]) -> str:
        century = "20" if int(found[3]) <= CENTURY_ENDS else "19"
        year = found[3] if len(found[3]) == 4 else century + found[3]
        return f"{int(found[1])} de {self.language.months[SHORT_MONTHS.index(found[2])]} de {year}"

    def _plural_ordinal(self, found: re.Match[str]) -> str:
        """Say "2ºs" as "segundos" and "21ªs" as "vigésimas primeiras"."""
        said = self.language.ordinal(int(found[1]), "feminine" if found[2] == "ª" else "masculine", "")
        return " ".join(f"{word}s" for word in said.split()) if said else found[0]

    def _hours(self, found: re.Match[str]) -> str:
        """Say "05h12m" as "cinco horas e doze minutos"."""
        hour, minute = int(found[1]), int(found[2])
        if hour > 24:
            return found[0]
        said = self.language.choices((hour, "", "duration-hour", ""))[0]
        if minute:
            said += " e " + self.language.choices((minute, "", "duration-minute", ""))[0]
        return said
