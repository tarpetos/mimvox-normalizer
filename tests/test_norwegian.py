"""What people write in Norwegian chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("no"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("1 hus og 1 hytte", "Ett hus og én hytte"),
        ("Hun har 1 stort bord", "Hun har ett stort bord"),
        ("Hun har 1 stor familie", "Hun har én stor familie"),
        ("1 selskap med 1 egenskap", "Ett selskap med én egenskap"),
        ("Byen har 61 museer og 51 butikker", "Byen har sekstiett museer og femtién butikker"),
        ("21 000 kroner", "Tjueett tusen kroner"),
        ("Se side 1 av 2, dag 1 og nr. 1", "Se side én av to, dag én og nummer én"),
        ("Ha 1/2 kg i 1/2 liter", "Ha et halvt kilo i en halv liter"),
        ("Kl. 1 og kl. 21", "Klokka ett og klokka tjueén"),
    ],
)
def test_the_noun_tells_the_form_of_one(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Vi bor i 2. etasje", "andre etasje"),
        ("Hun fikk 5. Det var bra", "fikk fem. Det"),
        ("3. Sett inn ordet", "Tre. Sett"),
        ("Den 17. var jeg borte", "Den syttende var"),
        ("Åpent 8. og 17. mai", "åttende og syttende mai"),
        ("Stengt 24., 25. og 31. des.", "tjuefjerde, tjuefemte og trettiførste desember."),
        ("Han er nr. 3. i køen", "nummer tre i"),
        ("Fristen er 15.4.", "femtende april."),
        ("Kampen spilles 31.12 hjemme", "trettiførste desember hjemme"),
        ("Pris kr 199,- pr. stk.", "hundre og nittini kroner per stykk."),
        ("Kr. 45,- i gebyr", "Førtifem kroner i gebyr"),
        ("Genser 1,299.00 kr", "tolvhundre og nittini kroner"),
        ("Åpent kl. 0730-1500", "klokka sju tretti til femten"),
        ("Møt opp man. 8 august", "mandag åttende august"),
        ("Tlf. 906 65 450", "ni null seks, seks fem, fire fem null"),
        ("Tlf 22334455", "to to, tre tre, fire fire, fem fem"),
        ("Ring +4712345678", "pluss fire sju, én to, tre fire, fem seks, sju åtte"),
        ("Vipps kr 400,- til 10740", "fire hundre kroner til én null sju fire null"),
        ("Etter aksjeloven § 3-5", "paragraf tre fem"),
        ("Storgata 21 A, 4614 Kristiansand", "tjueén A, fire seks én fire Kristiansand"),
        ("Løp 5-mila på 2.03.37,5", "to timer, tre minutter og trettisju komma fem sekunder"),
        ("Bruk 3/4 time og 1/4 ts salt", "trekvart time og en kvart teskje salt"),
        ("Vi tilbyr 1/2 pris", "halv pris"),
        ("En 21-åring i 1-roms", "tjueettåring i ettroms"),
        ("Endret 2023-04-11 20:26", "ellevte april to tusen og tjuetre, klokka tjue tjueseks"),
        ("Møte v/ Per, m/bad og u/ møbler", "ved Per, med bad og uten møbler"),
        ("Pris eks. mva. og inkl. frakt", "eksklusive merverdiavgift og inklusive frakt"),
        ("Åpent tom 12. mai", "til og med tolvte mai"),
        ("Hun fikk 5/6 på prøven", "fem av seks på"),
        ("Politiet kom 23.55", "tjuetre femtifem"),
        ("Se punkt 4.2", "punkt fire punkt to"),
        ("Magma nr. 3-2018 er ute.", "Magma nummer tre, to tusen og atten er ute."),
        ("Møt opp i rom 312, 2. etg., kl 9.", "Møt opp i rom tre hundre og tolv, andre etasje, klokka ni."),
        ("1.etg.: Gang. 2.etg.: Bad.", "Første etasje: Gang. Andre etasje: Bad."),
        ("Hun løp på 00:08:40.", "Hun løp på åtte minutter og førti sekunder."),
        ("Sparebank1s kunder", "Sparebank éns kunder"),
        ("Koden til boden er 4471.", "Koden til boden er fire fire sju én."),
        ("Koden er 12 tegn lang.", "Koden er tolv tegn lang."),
        ("Ses fred. 12. april", "Ses fredag tolvte april"),
        ("Åpent lør 10-14, søn stengt", "Åpent lørdag ti til fjorten, søndag stengt"),
        ("Vi leser Joh 3,16 i dag.", "Vi leser Joh tre vers seksten i dag."),
        ("Den kom mai 21, 2017 i butikken.", "Den kom tjueførste mai to tusen og sytten i butikken."),
        ("Hun jobber i bhg.", "Hun jobber i barnehagen."),
        ("We have 3 rooms and the 2nd floor is open.", "We have three rooms and the second floor is open."),
        (
            "The meeting on March 5, 2019 starts at 10:30.",
            "The meeting on March fifth, twenty nineteen starts at ten thirty.",
        ),
        ("Kyllingfilet 129,90 per kg", "Kyllingfilet hundre og tjueni komma nitti per kilo"),
        ("Rom 5, 2 senger", "Rom fem, to senger"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "Flaska er tom, og man blir sliten. Tor sover.",
        "VI SES I MORGEN",
        "Genseren i XL fra BBC og UEFA",
        "Se https://eksempel.no/2024/12 eller skriv til info24@eksempel.no",
        "Glad i deg <3",
        "Bilen er min. Den er best.",
        "Vitamin d er bra, og størrelse m finnes",
        "Ingen el på hytta",
        "Mai er fin, og jul er best :-)",
        "De ønsket fred og fikk den.",
        "Gir deg ikke fred.",
        "Han sa bla, bla, bla.",
        "Sola er en søn av Oslo.",
    ],
)
def test_words_and_links_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Pris: 219.00", "Pris: to hundre og nitten"),
        ("5.2. Naftifin", "Fem punkt to. Naftifin"),
        ("27 til 33,3 pg", "tre pikogram"),
        ("Kode på nøkkelboks 3906", "tre ni null seks"),
        ("Det nye nr mitt er 412 07 693", "nummeret mitt er fire én to"),
        ("Formel 1-håpet Hauger", "Formel én-håpet"),
        ("Den første mandagen i mnd.", "i måneden."),
        ("En 2019-mod. til salgs", "nitten-modell"),
        ("EU-godkjent til 06/2027", "til juni to tusen og tjuesju"),
        ("Vi ses ti 9. mars, on 10. mars", "tirsdag niende mars, onsdag tiende mars"),
        ("Vi ses på lø", "på lørdag"),
        ("Finland8 oktober, 2019", "Finland åttende oktober"),
        ("31.12: stengt", "Trettiførste desember: stengt"),
        ("Fra 1.7. gjelder dette", "Fra første juli gjelder"),
        ("4056 Tananger", "Fire null fem seks Tananger"),
        ("LxBxH i cm", "Lengde ganger bredde ganger høyde"),
        ("49 kr inkl. mva. Man blir vant", "merverdiavgift. Man"),
        ("22. februar - 15.00 - 17.00", "Tjueandre februar, femten til sytten"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
