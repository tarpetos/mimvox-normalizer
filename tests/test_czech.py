"""Czech places that have one reading by the words and signs beside them, and near ones that must stay."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("cs"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        # Times after a word that asks for a case.
        ("Hrajeme od 7:40 venku", "od sedmi čtyřiceti venku"),
        ("Čekáme do 21:05 doma", "do jednadvaceti nula pěti doma"),
        ("Bazén je volný od 10:00-14:00 hod", "od deseti do čtrnácti hodin"),
        ("Volejte po 17:00 domů", "po sedmnácté hodině domů"),
        ("Volejte mezi 9:00 - 15:00 domů", "mezi devátou a patnáctou hodinou domů"),
        ("Rozvoz mezi 10h - 14h zdarma", "mezi desátou a čtrnáctou hodinou zdarma"),
        ("Trvá to mezi 2h a 4h podle počasí", "mezi "),
        ("Vlak jede v 7:40 ráno", "v sedm čtyřicet ráno"),
        ("Po 8:00 - 16:00", "osm nula nula"),
        # Counts after such a word.
        ("Bydlí tam od 13 let", "od třinácti let"),
        ("Dárek pro děti u 31 stolů", "u jednatřiceti stolů"),
        ("Vstupné od 7,50 Kč", "od sedmi korun padesáti haléřů"),
        ("Vstupné 7,50 Kč", "sedm korun padesát haléřů"),
        # Days and years.
        ("Schůze 26.10 2019 byla dlouhá", "října dva tisíce devatenáct"),
        ("Dnes 26.10 svítilo slunce", "října svítilo"),
        ("Dnes 26.10 Kč", "dvacet šest korun deset haléřů"),
        ("- 23.6.Koncert v parku", "června Koncert"),
        ("Zapsal to loni. 23. 6. Přečtěte si více", "června. Přečtěte"),
        ("Verze 23.6. Nová", "Verze dvacet tři"),
        ("Psal ji v letech 1911-14", "jedenáct až čtrnáct"),
        ("Sezona 2008-09 skončila", "osm až devět skončila"),
        ("Zpráva 2008-11 skončila", "osm jedenáct skončila"),
        ("|Pokladna||08,30-15,00|", "osm třicet až patnáct nula nula"),
        ("Hrad ze 12. - 13. století", " až "),
        # Paragraphs and articles.
        ("Podle § 40 zákona", "Podle paragrafu čtyřicet"),
        ("Soulad s § 40 zákona", "s paragrafem čtyřicet"),
        ("Platí § 40 zákona", "Platí paragraf čtyřicet"),
        ("Dle čl. 9 smlouvy", "Dle článku "),
        ("Viz odst. 9 smlouvy", "odstavec "),
        ("Dle odst. 9 smlouvy", "odstavce "),
        # Letters after the digits.
        ("Dodání do 7ti dnů", "do sedmi dnů"),
        ("Večeře o 7-ti chodech", "sedmi chodech"),
        ("Bylo to 7-ti chodové menu", "sedmichodové menu"),
        ("Slavili 40 - ti leté výročí", "čtyřicetileté výročí"),
        ("Koupil starou 386tku", "tři sta osmdesát šestku"),
        ("Jede tam 14ka", "čtrnáctka"),
        ("Jede tam 25ka", "pětadvacítka"),
        ("Chodí do 7.třídy", " třídy"),
        ("Stáhni 7.jpg", "sedm.jpg"),
        # Per cent as an adjective, and a part of an amount.
        ("Metoda je 100% účinná", "stoprocentně účinná"),
        ("Je to 100% jistota", "stoprocentní jistota"),
        ("Hořká 85% čokoláda", "osmdesátipětiprocentní čokoláda"),
        ("Vyplatí 100% hrubé mzdy", " procent hrubé mzdy"),
        ("Složení: 100 % polyester", " procent polyester"),
        ("Koupil 85% čokolády", "osmdesát pět procent čokolády"),
        ("Čistota >98,5 % je dobrá", "více než devadesát osm"),
        ("Domů > 98 dílů", "> devadesát osm dílů"),
        # Parts of a unit.
        ("Přidej 1/4 kg cukru", "čtvrt kilogramu cukru"),
        ("Přidej 1 1/2 l vody", "a půl litru vody"),
        ("Přidej ½ l vody", "půl litru vody"),
        ("Vařte 1/2 hodiny", "půl hodiny"),
        ("Zkrátit o 1/4 a zašít", "o jednu čtvrtinu a"),
        ("Zbyla 1/4 a zašít", "jedna čtvrtina a"),
        # Units and money.
        ("Vlasec 50g389 Kč", " gramů "),
        ("Olej 50 mlKód zboží", "mililitrů Kód"),
        ("Tlak 5 mBar", " mBar"),
        ("Proud do 63 A je povolen", "šedesáti tří ampérů"),
        ("Bydlí na Praze 5 A nikam nejde", " A nikam"),
        ("Vrchol má 1200m n. m.", " nad mořem"),
        ("BMI 25 kg / m 2 stačí", "kilogramů na metr čtvereční stačí"),
        ("Škola stojí 900 Kč/školní rok", "korun za školní rok"),
        ("Stálo to 900,-Kc/mesic", "korun za měsíc"),
        ("Dali 30 tisíc € na opravu", "tisíc eur na"),
        ("Víno má 88/100 b. celkem", "osmdesát osm ze sta bodů celkem"),
        # A name of a model is no word that starts a sentence.
        ("Měl jsem hlad. Snědl 4x denně polévku", "Snědl čtyřikrát denně"),
        ("Nový Alcatel 4X je tu", "Alcatel čtyři"),
    ],
)
def test_said(reader, text, part):
    assert part in reader.read(text)


def test_a_number_past_a_hundred_agrees_with_its_last_part():
    language = Language("cs")
    assert "dvě stě čtyři koruny" in language.choices((204, "", "x-crown", ""))
    assert "dvacet čtyři korun" in language.choices((24, "", "x-crown", ""))
