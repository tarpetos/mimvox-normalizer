"""What people write in Basque chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("eu"))


@pytest.mark.parametrize(
    ("number", "said"),
    [
        ("19", "hemeretzi"),
        ("35", "hogeita hamabost"),
        ("60", "hirurogei"),
        ("99", "laurogeita hemeretzi"),
        ("101", "ehun eta bat"),
        ("1.100", "mila eta ehun"),
        ("1.110", "mila ehun eta hamar"),
        ("21.500", "hogeita bat mila eta bostehun"),
        ("234.567", "berrehun eta hogeita hamalau mila bostehun eta hirurogeita zazpi"),
        ("3.500.000", "hiru milioi eta bostehun mila"),
        ("2.000.000.000", "bi mila milioi"),
    ],
)
def test_counts_by_twenties(reader, number, said):
    assert reader.read(f"Guztira {number} dira") == f"Guztira {said} dira"


@pytest.mark.parametrize(
    ("written", "said"),
    [
        ("1etik 2ra", "batetik bira"),
        ("3ak", "hirurak"),
        ("4an", "lauan"),
        ("5an", "bostean"),
        ("10ek", "hamarrek"),
        ("11n", "hamaikan"),
        ("11etan", "hamaiketan"),
        ("3ren", "hiruren"),
        ("2018n", "bi mila eta hemezortzian"),
        ("2000n", "bi milan"),
        ("2024-ko", "bi mila eta hogeita lauko"),
        ("25ekoa", "hogeita bostekoa"),
        ("5na", "bosna"),
        ("2.a", "bigarrena"),
        ("5garren", "bosgarren"),
    ],
)
def test_endings_join_the_number(reader, written, said):
    assert reader.read(f"Hori {written} da") == f"Hori {said} da"


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("1 urteko haurra", "Urte bateko haurra"),
        ("Bilera 1:00etan da", "ordu batean"),
        ("Bilera 15:30etik aurrera", "hamabost eta erdietatik"),
        ("Irteera 17:45ean", "hamazazpiak eta berrogeita bostean"),
        ("Autoa 90 km/h-tik gora", "orduko laurogeita hamar kilometrotik gora"),
        ("Pisua: 900 €/hilean", "hileko bederatziehun euro"),
        ("Kafea 1,50€", "euro bat eta berrogeita hamar zentimo"),
        ("Azpitik %3,2koa", "ehuneko hiru koma bikoa"),
        ("Karlos V.ak agindu zuen", "Karlos bosgarrenak"),
        ("I. Urkullu etorri da", "I. Urkullu"),
        ("Epea: abuztuak 12. Gero itxita", "abuztuak hamabi. Gero"),
        ("Iruñeko 40. Azoka", "berrogeigarren Azoka"),
        ("39/2015 Legea", "ogeita hemeretzi barra bi mila eta hamabost Legea"),
        ("Data: 12/31/2020 edo 31/12/2020", "bi mila eta hogeiko abenduaren hogeita hamaika"),
        ("10k egin dute, 3k ez", "hiruk ez"),
        ("Itxaron 1/4 ordu", "ordu laurden"),
        ("La reunión es el lunes a las 18:30", "dieciocho treinta"),
        ("<18 urte", "emezortzi urte baino gutxiago"),
        ("al.-or. 9:00-14:00", "stelehenetik ostiralera bederatzietatik hamalauretara"),
        ("Ikusi 56-73 or. gaur", "hirurogeita hamahiru orrialdeak gaur"),
        ("Hemen 2:30k arte", "ordu bi eta erdiak arte"),
        ("Gaur 3:20ak dira", "hirurak eta hogei dira"),
        ("Goizeko 9,30ean irten", "bederatzi eta erdietan"),
        ("Asteko 8:30etik-9:30era", "zortzi eta erdietatik-bederatzi eta erdietara"),
        ("6. MAILAKO GELA", "Seigarren MAILAKO"),
        ("5. Aldi berean, ez", "Bost. Aldi berean"),
        ("Internet Explorer 11. Eskerrik asko", "hamaika. Eskerrik"),
        ("Kontua: 3035.0188.9218. 8101.4603", "hiru zero hiru bost, zero bat zortzi zortzi, bederatzi bi"),
        ("IDa: 875 6896 4141", "zortzi zazpi bost, sei zortzi bederatzi sei"),
        ("Gehiago dira -%24,1- hemen", "-ehuneko hogeita lau koma bat-"),
        ("En el Decreto 218/2005 de la Junta", "doscientos dieciocho barra dos mil cinco"),
        ("km0ko produktuak", "ilometro zeroko produktuak"),
        ("Set hauek: 6-2, 3-6 eta 7-6", "hiru eta sei eta zazpi eta sei"),
        ("Hau 1/4 finaletan", "final-laurdenetan"),
        ("250 mg/5 ml-ko jarabea", "ost mililitroko berrehun eta berrogeita hamar miligramoko"),
        ("Hemen 100dik gora", "ehundik gora"),
        ("Hau Jaume I Unibertsitatea da", "Jaume lehena Unibertsitatea"),
        ("pdf dokumentua jaitsi (943,2k)", "hiru koma bi kilobyte"),
        ("Y luego volver a Karabieta (km 12)", "kilómetro doce"),
        ("It is about ten meters (33ft) tall", "thirty-three feet"),
        ("Zuntza 600 Mb/s da", "seiehun megabit segundoko"),
        ("Gehitu 1 tipula eta 1 neurri arroz", "tipula bat eta neurri bat arroz"),
        ("Logela 330 € + gastuak", "euro gehi gastuak"),
        ("Ebatzi x³ + 2x² − x − 2 = 0", "x ber hiru gehi bi x ber bi ken x ken bi berdin zero"),
        ("Bere latitudea + 55 ° da", "plus berrogeita hamabost gradu"),
        ("Oinetakoak: 36-41 neurriak", "hogeita hamaseitik berrogeita batera neurriak"),
        ("Gorka Molero2022.03.21", "Molero bi mila eta hogeita biko martxoaren hogeita bata"),
        ("Azterketa 0.14 gelan da", "zero puntu hamalau gelan"),
        ("Hau 2017zko ekaina da", "bi mila eta hamazazpiko ekaina"),
        ("2003/12/05-12 En zonas de la ribera", "el cinco al doce de diciembre de dos mil tres"),
        ("Hau 2003/12/05-12 da", "abenduaren bostetik hamabira"),
        ("Hor -1 eta 1 arteko balioak", "minus bat eta bat arteko"),
        ("Etorri 3 lagun, adib. Ane", "adibidez Ane"),
    ],
)
def test_parts(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "ESK sindikatuak deitu du",
        "EITB, BBC eta UEFA",
        "Lan hori ondo egin du, eta or konpon",
        "Ikusi https://adibidea.eus/2024/12 edo idatzi kaixo24@adibidea.eus helbidera",
        "Ordu t'erdi eman dugu zain",
    ],
)
def test_what_only_looks_like_a_short_form_stays(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("21/22 ikasturtea", "Hogeita bat–hogeita bi ikasturtea"),
        ("domina irabazi du 17:52ko denborarekin", "hamazazpi minutu eta berrogeita hamabi segundoko"),
        ("10 km 49:50ean egin ditut", "berrogeita bederatzi minutu eta berrogeita hamar segundoan"),
        ("17:52ko trena", "amazazpiak eta"),
        (
            "1936-1945 Conculcación de los Derechos Humanos durante la Guerra Civil",
            "seis a mil novecientos cuarenta y cinco",
        ),
        ("astel. 5, og. 8", "stelehena bost, osteguna zortzi"),
        ("2.4 aretoan", "Bi puntu lau aretoan"),
        ("27.12an itxita", "Abenduaren hogeita zazpian"),
        ("31.12: itxita", "Abenduaren hogeita hamaika: itxita"),
        ("07 MAIATZA", "Zazpi MAIATZA"),
        ("1200 bira/min", "Minutuko mila eta berrehun bira"),
        ("800MM eta 20M2", "ortziehun milimetro eta hogei metro karratu"),
        ("Nagusia k. 25", "Nagusia kalea hogeita bost"),
        ("eskaera 45678", "skaera lau bost sei"),
        ("matrikula 1234 BCD", "bat bi hiru lau BCD"),
        ("eskala 1:50", "skala bat berrogeita hamar"),
        ("espediente zk. 12345/2024", "bost barra bi mila"),
        ("2 h 30 min falta dira", "Bi ordu eta erdi falta"),
        ("erref. 12345-6", "rreferentzia bat bi hiru, lau bost, sei"),
        ("20 pers. etorri dira", "Hogei pertsona etorri"),
        ("A-031710-4", "zazpi bat zero, lau"),
        ("tel 612345678", "lefonoa sei bat bi"),
        ("Tel Aviveko gobernua", "Tel Aviveko"),
        ("612 345 678 612 345 679", "zazpi zortzi, sei"),
    ],
)
def test_faults_of_real_texts(reader, text, part):
    assert part in reader.read(text)
