"""What people write in Swedish chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("sv"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("1 hus och 1 stuga", "Ett hus och en stuga"),
        ("Hon har 1 stort bord", "Hon har ett stort bord"),
        ("Hon har 1 stor familj", "Hon har en stor familj"),
        ("1 erbjudande till 1 studerande", "Ett erbjudande till en studerande"),
        ("Byn har 61 museer och 51 butiker", "Byn har sextioett museer och femtioen butiker"),
        ("21 000 kronor", "Tjugoettusen kronor"),
        ("Se sida 1 av 2, dag 1 och steg 1", "Se sida ett av två, dag ett och steg ett"),
        ("Bara 1 av 5 svarade", "Bara en av fem svarade"),
        ("Lös 1/2 kg i 1/2 liter", "Lös ett halvt kilo i en halv liter"),
    ],
)
def test_the_noun_tells_the_form_of_one(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Hyr ut 2:a på Söder", "ut tvåa på"),
        ("Hon kom på 3:e plats", "tredje plats"),
        ("50- och 60-talet", "Femtio- och sextiotalet"),
        ("Volvo V70 -08 säljes", "V sjuttio noll åtta säljes"),
        ("Hösten -94 var kall", "Hösten nittiofyra var"),
        ("Med 5g i mobilen", "fem G i"),
        ("Rör ner 5g salt", "fem gram salt"),
        ("Jag ger den 4.5 av 5", "fyra komma fem av fem"),
        ("Det kostar 59 kr. Fri frakt", "kronor. Fri"),
        ("Lägg i 200 kr. så är det klart", "kronor så är"),
        ("ca. 20 personer", "Cirka tjugo personer"),
        ("De vann 4-0 borta", "fyra noll borta"),
        ("Öppet fre 16-01", "fredag sexton till ett"),
        ("iPhone 13 128 GB", "tretton, hundratjugoåtta gigabyte"),
        ("Slå *131#", "stjärna ett tre ett fyrkant"),
        ("500 f.Kr. byggdes", "Femhundra före Kristus byggdes"),
        ("lör-, sön- och helgdagar", "lördags-, söndags- och"),
        ("Drottningg. 5", "Drottninggatan fem"),
        ("Tid i mål 1.42,3", "ett fyrtiotvå komma tre"),
        ("Han har typ 1-diabetes", "typ ett-diabetes"),
        ('En tv på 55" och "rum 17"', 'femtiofem tum och "rum sjutton"'),
        ("Lag (1998:204) gäller", "(nittonhundranittioåtta, tvåhundrafyra)"),
        ("Skål 13½ cm", "tretton och en halv centimeter"),
        ("Anst.form: vikariat, tilltr. omg.", "anställningsform: vikariat, tillträde omgående."),
        ("Batchnr 2217", "batchnummer två två ett sju"),
        ("Möte med proj.gruppen, 3 arb.dagar", "projektgruppen, tre arbetsdagar"),
        ("Hyreslgh 3 rok, driftkostn. ca 500 kr", "hyreslägenhet tre rum och kök, driftkostnad cirka femhundra"),
        ("Tabl. x 3 v.b. i max 5 d", "gånger tre vid behov i max fem dagar"),
        ("Lör el sön, sönd. o helgd. stängt", "lördag eller söndag, söndag och helgdag"),
        ("Avg. 07.12 från Skärholmen, ank. 07.48", "avgår sju tolv från skärholmen, ankommer sju fyrtioåtta"),
        ("Fr.o.m. aug. t.o.m. dec. 2024", "från och med augusti till och med december"),
        ("Jämförpris 24:90/kg", "tjugofyra kronor och nittio öre per kilo"),
        ("Senast ändrad 2023-11.", "november tjugohundratjugotre"),
        ("4:e-10:e pris", "fjärde till tionde pris"),
        (
            "HT 2023 läser åk F-3, s 34-40",
            "höstterminen tjugohundratjugotre läser årskurs f till tre, sidan trettiofyra till",
        ),
        ("Sprang loppet på 2.47.13", "två timmar, fyrtiosju minuter och tretton sekunder"),
        ("Bltr. 125/85", "blodtryck hundratjugofem genom åttiofem"),
        ("Ring 112 vid brand", "ett ett två vid brand"),
        ("om d inte funkar, gift m Lars", "om det inte funkar, gift med lars"),
        ("Ställ fram klockan 1 timme", "klockan en timme"),
        ("Lampor: 3 i köket, 1 i trappan", "tre i köket, en i trappan"),
        ("Fristads f.d. Gästgiveri", "före detta gästgiveri"),
        ("Core i9-12900K och Ryzen 5800X med", "i nio tolvtusen niohundra k och ryzen femtusen åttahundra x med"),
        ("Ny avgångstid 21.55, ställ ut före 6.30", "avgångstid tjugoett femtiofem, ställ ut före sex trettio"),
        ("Tåget kom 17.10", "kom sjutton tio"),
        ("ca10 min. bilresa", "cirka tio minuter bilresa"),
        ("En plats på fre em, imorgon fm", "fredag eftermiddag, imorgon förmiddag"),
        ("Mellan 7 000-15 000 soldater", "mellan sjutusen och femtontusen soldater"),
        ("Utsikterna för den 21. var osäkra", "den tjugoförsta var"),
        ("Incheckning från 13h, ut före 12h", "från klockan tretton, ut före klockan tolv"),
        ("2006-4-2 skrev jag", "andra april tvåtusen sex skrev"),
        ("Meddela ev. allergier och ev. ändring", "meddela eventuella allergier och eventuell ändring"),
        ("Studie 3: 8 i boken", "studie tre, åtta i boken"),
        ("Fick G+ på provet", "g plus på provet"),
        ("Enligt ISO 9001-2000", "niotusen ett, tvåtusen"),
        ("Avtal nr 2026/114", "tjugohundratjugosex snedstreck hundrafjorton"),
        ("Kostnaden per kWh, 50 kuvert per förp.", "per kilowattimme, femtio kuvert per förpackning."),
        ("Sedan 1990- talet", "nittonhundranittiotalet"),
        ("Hem den 25e, 2 x Larry", "den tjugofemte, två gånger larry"),
        ("Ring 0303-33", "noll tre noll tre, tre tre"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part.lower() in reader.read(text).lower()


@pytest.mark.parametrize(
    "text",
    [
        "Flaskan är tom",
        "VI ÄR BÄST I STAN",
        "Min bror har EM-guld",
        "Tröjan i XL från BBC och UEFA",
        "Se https://exempel.se/2024/12 eller skriv till info24@exempel.se",
        "Älskar dig <3",
        "Vi har en ny bil. Han fick en led.",
        "Grundarna a, b, c och d bor i Lincoln. Hon lagar mat.",
        "Reglerna införs. och nästa kapitel. sedan",
        "Bolaget i San Diego, CA, USA",
        "Ingen el på landet",
        "Priset på el idag och el när det blåser",
        "Vitamin d är bra, storlek m finns och rad e har plats",
        "Imorgon kväll/natt",
        "I beg you to stay, the max. and min. of it",
        "Uit ons functieboek met een plan",
        "Ha en bra dag! 8)",
    ],
)
def test_words_and_links_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Pris: 219.00", "Pris: tvåhundranitton"),
        ("5.2. Naftifin", "Fem punkt två. Naftifin"),
        ("Mötet flyttas till må 8 mars", "måndag åttonde mars"),
        ("Kommer du på lö?", "på lördag?"),
        ("Hur må du?", "Hur må du?"),
        ("Kaffe 49:90 st", "fyrtionio och nittio styck"),
        ("Finland8 oktober, 2019", "Finland åttonde oktober tjugohundranitton"),
        ("5 MIN LÄSNING, 800MM bred", "Fem minuter LÄSNING, åttahundra millimeter bred"),
        ("Arbetat bl.a.med handel", "bland annat med handel"),
        ("31.12: stängt", "Trettioförsta december: stängt"),
        ("Från 1.7. gäller", "Från första juli gäller"),
        ("Kod på nyckelskåpet 3906", "tre nio noll sex"),
        ("LxBxH i cm", "Längd gånger bredd gånger höjd"),
        ("SKATM-2010-21-14", "SKATM tvåtusen tio, tjugoett, fjorton"),
        ("Besiktigad till 06/2027", "till juni tjugohundratjugosju"),
        ("Sep. 4, 2019", "Fjärde september tjugohundranitton"),
        ("Färgkod S 1002-Y", "S tio noll två-Y"),
        ("22 februari - 15.00 - 17.00", "Tjugoandra februari, femton till sjutton"),
        ("5 ng/ml", "Fem nanogram per milliliter"),
        ("AWS 70 ST.HI", "sjuttio ST.HI"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
