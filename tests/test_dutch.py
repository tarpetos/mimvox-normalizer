"""What people write in Dutch chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("nl"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Doe er 1/2 ui en 1/2 blikje mais bij", "een halve ui en een half blikje mais"),
        ("nog 2½ uur rijden", "tweeënhalf uur"),
        ("Voor 1/3 gevuld", "Voor een derde gevuld"),
        ("Deadline: 1/3", "één maart"),
        ("de max. snelheid, max. 4 personen", "de maximale snelheid, maximaal vier"),
        ("Willem II wint van Koning Willem II", "Willem Twee wint van Koning Willem de Tweede"),
        ("een 1-jarige en een 24-urige staking", "een eenjarige en een vierentwintigurige"),
        ("Er waren 1001 bezoekers", "duizend één bezoekers"),
        (
            "Openingstijden: ma-vr 8.00-18.00 uur, zo gesloten",
            "maandag tot en met vrijdag acht tot achttien uur, zondag",
        ),
        ("We gaan zo 12 mei", "zondag twaalf mei"),
        ("Hij was er zo 10 minuten", "zo tien minuten"),
        ("Aanvang 20.15, entree 20.15 euro", "twintig uur vijftien, entree twintig euro vijftien"),
        ("Film duurt 1:45 uur", "één uur vijfenveertig minuten"),
        ("Kosten: 5 euro 50, of 25 euro 2 stuks", "vijf euro vijftig, of vijfentwintig euro twee stuks"),
        ("Prijs € 1,05 excl. btw", "één euro en vijf cent exclusief btw"),
        ("€ 25 pp en € 850 p.m.", "vijfentwintig euro per persoon en achthonderdvijftig euro per maand"),
        ("Subsidie van 630,000 dollar", "zeshonderddertigduizend dollar"),
        ("Bel +31 (0)6 12345678", "plus drie één, zes, één twee, drie vier, vijf zes, zeven acht"),
        ("Bel 0413-262300", "nul vier één drie, twee zes, twee drie, nul nul"),
        ("Bij 113 helpen ze je", "Bij één één drie helpen"),
        ("De 113 huizen", "honderddertien huizen"),
        ("3-5 minuten na de 3-5 nederlaag", "drie tot vijf minuten"),
        ("Uitslag PSV - Ajax 1-2", "Ajax één twee"),
        ("2 x 500 g gehakt, doos 40x60", "twee keer vijfhonderd gram gehakt, doos veertig bij zestig"),
        ("4K tv voor 4k", "Vier K tv voor vierduizend"),
        ("Pak een A4'tje", "A viertje"),
        ('Een 15" laptop', "vijftien inch laptop"),
        ('Hij zei: "Ik ben 15" en liep weg', '"Ik ben vijftien" en liep'),
        ("J. v.d. Berg en drs. P. de Vries", "J. van de Berg en doctorandus P. de Vries"),
        ("t.a.v. mevr. De Wit", "Ter attentie van mevrouw De Wit"),
        ("Is dat n goed idee? K weet t niet", "Is dat een goed idee? Ik weet het niet"),
        ("Verstuurd05-05-2022", "Verstuurd vijf mei tweeduizend tweeëntwintig"),
        ("1. Lees dit eerst", "Eén. Lees dit eerst"),
        ("Kun je di of do? Wo kan ik niet", "dinsdag of donderdag? Woensdag kan"),
        ("Graag uiterlijk vr. a.s. inleveren", "uiterlijk vrijdag aanstaande inleveren"),
        ("Vr avond eten bij oma", "Vrijdagavond eten"),
        (
            "bus van 16.52 gemist, neem die van 17.07",
            "zestien uur tweeënvijftig gemist, neem die van zeventien uur zeven",
        ),
        ("De koers steeg van 12.40 naar 13.10 vanavond", "twaalf komma veertig naar dertien komma tien"),
        ("Inloop 19.45, tot 23,00u.", "negentien uur vijfenveertig, tot drieëntwintig uur."),
        ("Open: 8u30-12u en 13u.-17u.", "half negen tot twaalf uur en dertien tot zeventien uur."),
        ("5 km gelopen in 24:18", "in vierentwintig minuten en achttien seconden"),
        ("Zij reed 1.54,07 op de baan", "één minuut vierenvijftig nul zeven"),
        ("4 uur x € 12,50 = € 50", "vier uur keer twaalf euro vijftig is vijftig euro"),
        ("Overleg in lokaal 3.08", "lokaal drie punt nul acht"),
        ("We gaan met z'n 7en, of met zijn 6", "met z'n zevenen, of met zijn zessen"),
        ("Getrouwd op 3/7/'09", "drie juli tweeduizend negen"),
        ("Wat is je telnr? De ordernr. staat erop", "je telefoonnummer? De ordernummer staat"),
        ("Levertijd 24/48 uur, 3/4 uur lopen", "vierentwintig tot achtenveertig uur, driekwart uur"),
        (
            "Sluitingstijd 17.30, do koopavond tot 21.00",
            "zeventien uur dertig, donderdag koopavond tot eenentwintig uur",
        ),
        ("In de 87e min. viel de 2-2", "zevenentachtigste minuut viel de twee twee"),
        ("Kleur RAL 7016", "RAL zeventig zestien"),
        ("Neem 3 dd 1 tabl. na het eten", "drie keer daags één tablet na het eten"),
        ("App. met opp. 70 m2 excl. g/w/l", "oppervlakte zeventig vierkante meter exclusief gas, water en licht"),
        ("Marktpln. 3 en Beatrixln. 12", "Marktplein drie en Beatrixlaan twaalf"),
        ("Alv. bedankt, gr. Kees", "Alvast bedankt, groeten Kees"),
    ],
)
def test_everyday_texts(reader, text, part):
    assert part.lower() in reader.read(text).lower()


@pytest.mark.parametrize(
    "text",
    [
        "Vraag het Max. Hij weet het.",
        "Vitamine C en maat XL",
        "Dat doen we zo, ma weet het ook",
        "Ik tel tot tien en do re mi",
        "Tot zo, ma!",
        "BBC en UEFA en 's avonds",
        "kids n fun",
        "Jan de Vries BV. Welkom",
        "Volg #actie24 en @bakker3",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


def test_addresses_of_pages_and_mail_stay(reader):
    text = "Zie https://voorbeeld.nl/2024/12 of mail naar info24@voorbeeld.nl"
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Prijs: 219.00 (klik)", "Prijs: tweehonderdnegentien (klik)"),
        ("Nu 12.50 of 89,90", "twaalf vijftig of negenentachtig negentig"),
        ("Nu slechts 0,05", "nul komma nul vijf"),
        ("5.2. Naftifine", "Vijf punt twee. Naftifine"),
        ("9.53 minuut verlies", "Negen minuten drieënvijftig"),
        ("Max. gewicht 100 kg", "Maximaal gewicht honderd kilo"),
        ("Evt. lokale taxen", "Eventuele lokale taxen"),
        ("Dorpsstraat 16 ,5571LSBergeijk", "vijfenvijftig eenenzeventig LS Bergeijk"),
        ("Wilson, WY 83014, website", "WY acht drie nul één vier"),
        ("Sept 4, 2019", "Vier september tweeduizend negentien"),
        ("We komen op 27.12", "op zevenentwintig december"),
        ("31.12: gesloten", "Eenendertig december: gesloten"),
        ("Vanaf 1.7. open", "Vanaf één juli open"),
        ("Draait op 1500 t/min", "vijftienhonderd toeren per minuut"),
        ("We wonnen 3:1", "drie één"),
        ("Pincode van het kastje is 3906", "drie negen nul zes"),
        ("Mooi :0) ja", "Mooi :0) ja"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
