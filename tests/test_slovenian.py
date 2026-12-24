"""What people write in Slovenian chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("sl"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Imam 2 brata in 2 sestri", "dva brata in dve sestri"),
        ("Prišli so 3 fantje, videl sem 3 fante", "trije fantje, videl sem tri fante"),
        ("Šel je s 4 prijatelji", "s štirimi prijatelji"),
        ("V 5 novih hišah, kupil je 5 novih hiš", "V petih novih hišah, kupil je pet novih hiš"),
        ("V zadnjih 21 letih", "enaindvajsetih letih"),
        ("Od 1 do 5 od 7 dni", "sedmih dni"),
        ("Tehta 3 kg, s 3 kg je lažji", "tri kilograme, s tremi kilogrami"),
        ("Cena s 5 € popusta", "s petimi evri popusta"),
        ("Dolg je 7,5 km", "sedem celih pet kilometra"),
        ("Zraslo je za 1,2 mrd €", "ena cela dva milijarde evrov"),
        ("Kruh je 2,05 €", "dva evra in pet centov"),
        ("Dobimo se ob 1h", "ob enih"),
        ("Dobimo se ob 13.05", "ob trinajstih in pet minut"),
        ("Pridi ob pol 9", "ob pol devetih"),
        ("Med 8.00 in 16.00", "Med osmo in šestnajsto uro"),
        ("Odprto pon-pet 8.00-16.00", "od ponedeljka do petka od osmih do šestnajstih"),
        ("Zmaga v času 3:48,68", "tri minute oseminštirideset celih oseminšestdeset sekunde"),
        ("Od 5. do 9. razreda", "Od petega do devetega razreda"),
        ("Bil je 22. in 26., ona pa 3.", "dvaindvajseti in šestindvajseti, ona pa tri."),
        ("V 90. letih, nato pa v 12. letu", "V devetdesetih letih, nato pa v dvanajstem letu"),
        ("Tekma 11. kroga 2. SNL", "enajstega kroga druge SNL"),
        ("V petek, 12., in soboto, 13. maja", "dvanajstega, in soboto, trinajstega maja"),
        ("Med 1. 7. in 31. 8. bo zaprto", "Med prvim julijem in enaintridesetim avgustom"),
        ("Stran №2", "številka dva"),
        ("Potopil se je na -15m, koča stoji na 1523 m", "minus petnajstih metrih, koča stoji na tisoč petsto triindva"),
        ("Tečeva na 100 m", "na sto metrov"),
        ("Točke: 31. Tine Kos in 41. Ana Zajc", "enaintrideseti Tine Kos in enainštirideseta Ana Zajc"),
        ("12. OKTOBRA, 2021", "Dvanajstega OKTOBRA"),
        ("Pri nakupu 5 vstopnic", "petih vstopnic"),
        ("Hoja v obsegu 6 – 12 km", "šestih do dvanajstih kilometrov"),
        ("15.Martinov pohod", "Petnajsti Martinov pohod"),
        ("Leta 2018 l'Aquila", "osemnajst l'Aquila"),
        ("Pri vas, The Best of the Best, bo 4.junija zabava", "četrtega junija"),
        ("Rob: 20cm+5cm", "dvajset centimetrov plus pet centimetrov"),
        ("Zjutraj 1 tableta", "ena tableta"),
        ("1. pomiti okna, 2. zaliti rože", "Prvič pomiti okna, drugič zaliti rože"),
        ("Pridržali so 63-letnika", "triinšestdesetletnika"),
        ("Plačilo po tar. št. 39/1", "po tarifni številki devetintrideset lomljeno ena"),
        ("Glej II.2.2", "dva pika dva pika dva"),
        ("Škatla 15x7.5x2 cm", "sedem celih pet krat dva centimetra"),
        ("Dobitek 20.000-krat večji", "dvajsettisočkrat"),
        ("Cerkev iz 16 stoletja", "šestnajstega stoletja"),
        ("Film Mad Max 2", "Mad Max dva"),
        ("Uredil L. G. Novak", "L. G. Novak"),
        ("Oddam: 2. nadstr., 400 €/mes. + stroški", "drugo nadstropje, štiristo evrov na mesec plus stroški"),
        ("Pride v 3 del. dneh", "treh delovnih dneh"),
        ("Zadnji del. nato domov", "Zadnji del. nato domov"),
        ("Gol v 90. min tekme", "devetdeseti minuti tekme"),
        ("Jemlji 2 tbl. na dan", "dve tableti na dan"),
        ("Že v 19. in 20. stol.", "devetnajstem in dvajsetem stoletju."),
        ("S 40 mesečno garancijo, v 12 mesečnih obrokih", "štiridesetmesečno garancijo, v dvanajstih mesečnih"),
        ("Dne 01/20/2003", "dvajsetega januarja dva tisoč tri"),
        ("Izdelek iz 100% naravnega lesa", "stoodstotno naravnega"),
        ("Poročilo za projekte 7.OP", "projekte sedmega OP"),
        ("Uvod||9.30-9.45|", "od devetih trideset do devetih petinštirideset"),
        ("Revija Obzorja (V, 1)", "(pet, ena)"),
        ("Friday, May 3, 2019", "May third, twenty nineteen"),
        ("Stroj, 1200 obr./min", "tisoč dvesto obratov na minuto"),
        ("Protein sel1l-jeve vrste", "sel ena l-jeve"),
        ("Ko dobiš 3 razprši", "dobiš tri razprši"),
        ("Koča 0:50, Sedlo 1:00, Vrh 0:40", "Sedlo ena ura, Vrh"),
        ("Učenci 7. a in 7. c", "Učenci sedmega a in sedmega c"),
        ("Dobimo se ob 19 uri, odprto do 15 ure", "ob devetnajsti uri, odprto do petnajste ure"),
        ("Odpade v roku 5-7 dni", "v roku petih do sedmih dni"),
        ('TV 55", 4K, kupljen 5/2023', "štiri k, kupljen maja dva tisoč triindvajset"),
        ("CILJI POLITIKE 6.1 Področje", "šest pika ena Področje"),
        ("Vsak 5. Slovenec", "Vsak peti Slovenec"),
        ("Letala na 15. Hahnweide 2009", "na petnajstem Hahnweide"),
        ("Bil je na 15. Leta 2009 je odšel", "na petnajst. Leta"),
        ("Ni na zalogi8,40 €", "osem evrov in štirideset centov"),
        ("100 % merino volna", "Stoodstotna merino volna"),
        ("Kaj pa pet 8.1. zvečer", "petek osmega januarja"),
        ("Objavljeno 11 maj 2017", "enajsti maj"),
        ("Stanovanje, 4/8 nad., balkon", "četrto od osmih nadstropij, balkon"),
        ("Center je na tel. št. 113", "na telefonski"),
        ("Po obisku Janeza Pavla II. so odšli", "Pavla drugega so odšli"),
        ("V 2. odst. 5. čl. piše", "V drugem odstavku petega člena piše"),
        ("Z 20 % popustom", "Z dvajsetodstotnim popustom"),
        ("Do 20 % popusta", "Do dvajsetih odstotkov popusta"),
        ("Kredit s 3,5-odstotno obrestno mero", "s tri cele pet odstotno obrestno"),
        ("V 80-ih je bil 5-krat prvak", "V osemdesetih je bil petkrat prvak"),
        ("Avto ima 150 KM in 110 kW, prevozil je 90 KM", "sto petdeset konjskih moči in sto deset kilovatov"),
        ("Z 2 mio evrov, za 2 mio evrov", "Z dvema milijonoma evrov, za dva milijona evrov"),
        ("Stanuje na Krki 40a", "štirideset a"),
        ("T. i. pametne ure", "Tako imenovane pametne ure"),
        ("Hodi v 7. razred OŠ Vič, prej na OŠ Trzin", "sedmi razred osnovne šole Vič, prej na osnovni šoli Trzin"),
        ("Pogovor z ga. Kosovo in dr. Mlakarjem", "z gospo Kosovo in doktorjem Mlakarjem"),
        ("Tel. št. 031/123-456", "Telefonska številka nič tri ena, ena dva tri, štiri pet šest"),
        ("Največje št. točk je 40", "Največje število točk"),
        ("Boeing 737-800", "sedemsto sedemintrideset osemsto"),
        ("The price is 20 for all of you", "is twenty for all"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    ["Pet jih je šlo v kino.", "Hiša s petimi sobami", "BBC in UEFA", "V parku je mir.", "Glej www.test.si/5"],
)
def test_what_stays(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Od -30 do +40 stopinj.", "Od minus tridesetih do plus štiridesetih stopinj."),
        ("Pridem okol 10h.", "Pridem okol desetih."),
        ("Prodam, reg. do 4/2026.", "Prodam, registriran do aprila dva tisoč šestindvajset."),
        ("Arhitektura x86 je stara.", "Arhitektura x šestinosemdeset je stara."),
        (
            "Tor 16h govorilne ure, pet 17h trening.",
            "Torek ob šestnajstih govorilne ure, petek ob sedemnajstih trening.",
        ),
        ("Torek-sobota 8-12h", "Od torka do sobote od osmih do dvanajstih"),
        ("Delamo pon-pet 8-16h.", "Delamo od ponedeljka do petka od osmih do šestnajstih."),
        ("Tek je trajal v 1 h 50 min.", "Tek je trajal v eni uri in petdesetih minutah."),
        (
            "It is only 7 km from the airport and 300m from the beach.",
            "It is only seven kilometers from the airport and three hundred meters from the beach.",
        ),
        ("Na 100 HP ProLiant strežnikih.", "Na sto HP ProLiant strežnikih."),
        ("Cena 14.99€V košarico.", "Cena štirinajst evrov in devetindevetdeset centov V košarico."),
        ("Prestavljam s 13h na 14.30.", "Prestavljam s trinajstih na štirinajst trideset."),
        ("Akcija do 31.12: meso.", "Akcija do enaintridesetega decembra: meso."),
        ("Plačati do 25.", "Plačati do petindvajsetega."),
        ("Prijave do 15. Hvala.", "Prijave do petnajstega. Hvala."),
        ("Poraz proti Brightonu (0-2).", "Poraz proti Brightonu (nič dva)."),
        (
            "Kartica 1234 5678 9012 3456.",
            "Kartica ena dva tri štiri, pet šest sedem osem, devet nič ena dva, tri štiri pet šest.",
        ),
        ("Moja nova št je 041 123 456.", "Moja nova številka je nič štiri ena, ena dva tri, štiri pet šest."),
        ("Omrežje 60HZ.", "Omrežje šestdeset hercev."),
        ("Učenci VII. b razred.", "Učenci sedmi b razred."),
        ("Mesto ima 15.000 preb.", "Mesto ima petnajst tisoč prebivalcev."),
        ("Vzeti 1/2 zvečer.", "Vzeti pol zvečer."),
        ("Vijaki x4 kosi.", "Vijaki krat štiri kosi."),
    ],
)
def test_notes_tables_and_adverts(reader, text, said):
    assert reader.read(text) == said
