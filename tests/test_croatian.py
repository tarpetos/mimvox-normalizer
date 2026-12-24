"""What people write in Croatian chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("hr"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Bez 1 osobe nećemo moći", "Bez jedne osobe"),
        ("Pomogli smo 21 osobi", "dvadeset jednoj osobi"),
        ("Razgovarali su s 3 obiteljima", "s trima obiteljima"),
        ("Dogovor između 2 država", "između dviju država"),
        ("U dvorištu je 5 djece", "petero djece"),
        ("Kupila je 2 hlače", "dvoje hlače"),
        ("Sve je manje mjesta, ostalo ih je 5. Požurite!", "je pet. Požurite"),
        ("Sretna 2025. svima", "Sretna dvije tisuće dvadeset peta svima"),
        ("U 2024. Hrvatska raste", "U dvije tisuće dvadeset četvrtoj Hrvatska"),
        ("Bitka je bila 1593. Turci su izgubili.", "devedeset treće. Turci"),
        ("Cijene u 2022. i 2023. godini", "dvadeset drugoj i dvije tisuće dvadeset trećoj godini"),
        ("Živio je ovdje od 2000. do 2010.", "od dvijetisućite do dvije tisuće desete."),
        ("U sezoni 2023./24. nije igrao", "dvije tisuće dvadeset treće dvadeset četvrte nije"),
        ("Rok je za 14.8.", "za četrnaesti osmog."),
        ("Radovi od 12.3.-15.3. na cesti", "od dvanaestog trećeg do petnaestog trećeg na"),
        ("Izmjereno 2023-04-11 20:26:35", "treće, dvadeset sati, dvadeset šest minuta i trideset pet sekundi"),
        ("Gubitak je čest u 7. i 8. razredu", "sedmom i osmom razredu"),
        ("Pobjeda na jubilarnom 10. CMC festivalu", "desetom CMC festivalu"),
        ("Dvorac iz XV. ili XVI. stoljeća", "petnaestog ili šesnaestog stoljeća"),
        ("Za vladavine Ivana Pavla II. i Karla I. bilo je mirno", "Pavla Drugog i Karla Prvog bilo"),
        ("Temeljem čl. 23. st. 1. Zakona", "članka dvadeset trećeg stavka prvog Zakona"),
        ("Sukladno članku 68. ugovora", "članku šezdeset osmom ugovora"),
        ("Odigrali su 1-1 (0-1)", "jedan jedan (nula jedan)"),
        ("U 1/8 finala idu dalje", "U osmini finala"),
        ("Istrčao je 5 km za 23:45", "za dvadeset tri minute i četrdeset pet sekundi"),
        ("Dva puta tjedno, pon. i sri. u 9.15 h", "ponedjeljak i srijeda u devet sati i petnaest minuta"),
        ("Mama ima 21 god. staža", "dvadeset jednu godinu staža"),
        ("Tlak je 140/90 ujutro", "sto četrdeset sa devedeset"),
        ("Cijena je 999,99 € s popustom", "devetsto devedeset devet eura i devedeset devet centi"),
        ("Proračun od 1,2 mlrd. eura", "jedan zarez dvije milijarde eura"),
        ("Stan od 72,5 m², 2.100 €/m2", "metara, dvije tisuće sto eura po kvadratnom metru"),
        ("Okupilo se 200-tinjak ljudi", "dvjestotinjak ljudi"),
        ("Slijedi 10-minutna stanka", "desetominutna stanka"),
        ("Ulica bana Jelačića 21 A, Split", "dvadeset jedan A, Split"),
        ("Nova narukvica od 14k zlata", "četrnaest karata zlata"),
        ("Kip sv. Nikole i crkva sv. Ane", "svetog Nikole i crkva svete Ane"),
        ("Predaje prof. dr. sc. Ana Kos", "profesorica doktorica znanosti Ana Kos"),
        ("Imam 5 min, nzm hoću li stići", "pet minuta, ne znam hoću"),
        ("Pjesma I Want You Back is one of the 10 best", "of the ten best"),
        ("Diplomirao je u svibnju 2009. godine", "u svibnju dvije tisuće devete godine"),
    ],
)
def test_reading(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "Pet prijatelja sjedi u hladu.",
        "Pišite na info@skola.hr ili www.skola.hr/upis.",
        "HRT i UEFA potpisali su ugovor.",
        "Max je sub u timu.",
    ],
)
def test_left_alone(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Kupi sir, šunku i dr. Nakon toga dođi.", "Kupi sir, šunku i drugo. Nakon toga dođi."),
        ("Prosjek je pao na 2.5.", "Prosjek je pao na dva zarez pet."),
        ("Rođen je 1.5. u Osijeku.", "Rođen je prvog petog u Osijeku."),
        ("Perilica na 1200 okr/min", "Perilica na tisuću dvjesto okretaja u minuti"),
        (
            "Koncert s početkom u 19.45 dvorana Lisinski",
            "Koncert s početkom u devetnaest i četrdeset pet dvorana Lisinski",
        ),
        ("Oko 1800 manje nego lani", "Oko tisuću osamsto manje nego lani"),
        ("14.02. Gradska knjižnica", "Četrnaestog drugog. Gradska knjižnica"),
        ("Zvijezda HD 0212-340", "Zvijezda HD nula dva jedan dva, tristo četrdeset"),
        ("Natjecanje će se održati 2027.", "Natjecanje će se održati dvije tisuće dvadeset sedme."),
        ("Sestra ide u 3e razred", "Sestra ide u treći e razred"),
        ("Učenici 7e idu na izlet", "Učenici sedam e idu na izlet"),
        ("Sok je 3e", "Sok je tri eura"),
        ("Galaćanima 5:22", "Galaćanima pet, dvadeset dva"),
        ("Marko 10:45 kreće", "Marko deset i četrdeset pet kreće"),
        ("RK Sisak 21-25 RK Karlovac", "RK Sisak dvadeset jedan prema dvadeset pet RK Karlovac"),
        ("Ilica 19-24 Zagreb", "Ilica devetnaest do dvadeset četiri Zagreb"),
        ("Dobro je bilo u 2016.-toj!", "Dobro je bilo u dvije tisuće šesnaestoj!"),
        ("Umro je 1912.[3] Pokopan je u Zadru.", "Umro je tisuću devetsto dvanaeste. Pokopan je u Zadru."),
        ("Bila je 3., a on 7. u svijetu", "Bila je treća, a on sedmi u svijetu"),
        ("Sastanak je 13. ovog mjeseca", "Sastanak je trinaestog ovog mjeseca"),
        ("Proljeće '71. pamte svi", "Proljeće sedamdeset prve pamte svi"),
        ("Objavljeno 02. nov 2015", "Objavljeno drugog studenoga dvije tisuće petnaeste"),
        ("Radi preko 30. godina", "Radi preko trideset godina"),
        ("Djeca od 2. do 7.", "Djeca od drugog do sedmog."),
        ("Prijenos od 10 Gb/s", "Prijenos od deset gigabita u sekundi"),
        ("Zadatak je na str. 12", "Zadatak je na stranici dvanaest"),
        ("Popij 1 tbl. navečer", "Popij jednu tabletu navečer"),
        ("Tel.br. 01/2345-678", "Broj telefona nula jedan, dva tri četiri pet, šest sedam osam"),
        ("Stan na 3./5. katu", "Stan na trećem katu od pet"),
        ("3-sob. stan, 3./5. kat", "Trosoban stan, treći kat od pet"),
        ("OD GODINE 2024. RADIMO", "OD GODINE dvije tisuće dvadeset četvrte RADIMO"),
        ("Žene su jači pol.", "Žene su jači pol."),
        ("Gol u 2. pol. utakmice", "Gol u drugom poluvremenu utakmice"),
        ("U 2. pol. 19. st. grad raste", "U drugoj polovici devetnaestog stoljeća grad raste"),
        ("Zakon (br. 36/06 i 9/11)", "Zakon (broj trideset šest kroz nula šest i devet kroz jedanaest)"),
        ("Plaća je od 1500 do 2000 EUR", "Plaća je od tisuću petsto do dvije tisuće eura"),
        ("Datum: 01/02/2020", "Datum: prvog drugog dvije tisuće dvadesete"),
        ("Dodaj 5g soli za razred", "Dodaj pet grama soli za razred"),
        ("Dizajn,100% pamuk", "Dizajn,sto posto pamuk"),
        ("Svirali su The XX i drugi", "Svirali su The XX i drugi"),
        ("Na ovogodišnjem 25. Svehrvatskom susretu", "Na ovogodišnjem dvadeset petom Svehrvatskom susretu"),
        ("Gosti su vodili sa 17:14", "Gosti su vodili sa sedamnaest četrnaest"),
        ("Pomaknuto s 17:15 na 18:30", "Pomaknuto s sedamnaest i petnaest na osamnaest i trideset"),
        ("- 38721 Pitanja građana", "- trideset osam tisuća sedamsto dvadeset jedan Pitanja građana"),
        ("Danas je 18-sti dan", "Danas je osamnaesti dan"),
        ("Dajem 150 e za stol", "Dajem sto pedeset eura za stol"),
        ("Prva večer 39. Ri Rocka", "Prva večer trideset devetog Ri Rocka"),
        ("Uvjet 2. (objava rada)", "Uvjet drugi (objava rada)"),
        ("-11.00 sati: misa", "-jedanaest sati: misa"),
        ("Održan je III memorijalni turnir", "Održan je treći memorijalni turnir"),
        ("Dvorana Alojzija kard. Stepinca", "Dvorana Alojzija kardinala Stepinca"),
        ("Nakon Corone 19. ljudi putuju", "Nakon Corone devetnaest ljudi putuju"),
        ("Razgovor s prof. Ivanom Kos", "Razgovor s profesoricom Ivanom Kos"),
    ],
)
def test_second_round(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Procesor arhitekture x86.", "Procesor arhitekture x osamdeset šest."),
        (
            "Kartica 1234 5678 9012 3456.",
            "Kartica jedan dva tri četiri, pet šest sedam osam, devet nula jedan dva, tri četiri pet šest.",
        ),
        ("Akcija do 31.12: meso.", "Akcija do trideset prvog dvanaestog: meso."),
        ("Vidimo se 27.12 u 18h.", "Vidimo se dvadeset sedmog dvanaestog u osamnaest sati."),
        ("Trebate platiti do 25.", "Trebate platiti do dvadeset petog."),
        ("Rok je do 15. Hvala.", "Rok je do petnaestog. Hvala."),
        ("Izgubili su (0-2) kod kuće.", "Izgubili su (nula dva) kod kuće."),
        ("Imam sastanak s 13h na 14.30.", "Imam sastanak s trinaest sati na četrnaest i trideset."),
        ("Cijena raste s 5.25 na 5.50.", "Cijena raste s pet zarez dvadeset pet na pet zarez pedeset."),
        ("Od 11.30 igrati će finale.", "Od jedanaest i trideset igrati će finale."),
        ("Vijci x4 komada.", "Vijci puta četiri komada."),
        ("Učenici VII-b razreda.", "Učenici sedmog b razreda."),
        ("Imam 2x2 karte.", "Imam dva puta dvije karte."),
        ("Mreža 220V, 60HZ.", "Mreža dvjesto dvadeset volti, šezdeset herca."),
        ("Min. širina 3 cm.", "Minimalna širina tri centimetra."),
    ],
)
def test_notes_tables_and_adverts(reader, text, said):
    assert reader.read(text) == said
