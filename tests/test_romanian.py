"""What people write in Romanian and Moldovan chats, adverts, notes and web pages."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("ro"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("21 fete si 31 baieti", "una de fete si treizeci și unu de baieti"),
        ("22 de persoane, 22 de ani", "două de persoane, douăzeci și doi de ani"),
        ("112 orase si 112 ani", "o sută douăsprezece orase si o sută doisprezece ani"),
        ("Am 119 lei, el 120 lei", "nouăsprezece lei, el o sută douăzeci de lei"),
        ("Avem 34 noi cazuri", "treizeci și patru de noi cazuri"),
        ("2 noi mașini, 2 livrări, 2 bucătari", "două noi mașini, două livrări, doi bucătari"),
        ("O populație de 21.000", "douăzeci și una de mii"),
        ("Peste 21 milioane euro", "douăzeci și unu de milioane de euro"),
        ("In 2020 persoane varstnice", "două mii douăzeci persoane"),
        ("Hai la 12, nu la 2 ani", "la douăsprezece, nu la doi ani"),
        ("cei 2 și cele 2", "cei doi și cele două"),
        ("cei 3 mai buni elevi", "cei trei mai buni"),
        ("Culmea e ca in 2017 l-am vazut", "șaptesprezece l-am"),
        ("1 mar rosu si 1 lingura de pesmet", "un mar rosu si o lingura"),
        ("Garsoniera 35mp, et 2/4, 280€", "metri pătrați, etajul doi din patru, două sute optzeci de euro"),
        ("Inchiriez ap. 3 cam., bl. nou", "apartament trei camere, bloc nou"),
        ("L-V: 9.00-18.00", "luni până vineri: nouă până la optsprezece"),
        ("Se ia 1 cp de 3 ori/zi", "un comprimat de trei ori pe zi"),
        ("Audi de 150 cp", "o sută cincizeci de cai putere"),
        ("clasele V-VIII", "cinci până la opt"),
        ("Henric al VIII-lea și Ludovic XIV", "al optulea și Ludovic al paisprezecelea"),
        ("Cerere nr. 1234/12.03.2024", "patru din doisprezece martie două mii"),
        ("conform H.G. nr. 1/2020", "HG numărul unu din două mii douăzeci"),
        ("Tel: 021/312.34.56", "zero doi unu, trei unu doi, trei patru, cinci șase"),
        ("suna la 022 23-45-67", "zero doi doi, doi trei, patru cinci, șase șapte"),
        ("minime de -10...-5 grade", "minus zece...minus cinci grade"),
        ("2 1/2 cani de faina", "două cani și jumătate de faina"),
        ("2x2=4, 10-3=7", "doi ori doi egal patru, zece minus trei egal șapte"),
        ("10 km in 48:30", "patruzeci și opt de minute și treizeci de secunde"),
        ("cu Proverbe 11:24-25", "unsprezece, versetele douăzeci și patru până la"),
        ("Videoclip văzut de: 348,160 ori", "trei sute patruzeci și opt de mii o sută șaizeci de ori"),
        ("Conf. univ. dr. Maria Pop", "conferențiar universitar doctor Maria"),
        ("în min. 23, min. 2 persoane", "în minutul douăzeci și trei, minimum două"),
        ("aparţinând sec. al V-lea î.Hr. sau", "aparţinând secolul al cincilea înainte de Hristos sau"),
        ("dc nu vii? pt k nu pot", "de ce nu vii? Pentru că nu pot"),
        ("Tensiune 220 V, 100 mg pe kg", "de volți, o sută de miligrame pe kilogram"),
        ("There are 4 awards in it", "There are four awards"),
        ("Teren cu deschidere de 24 ml", "douăzeci și patru de metri liniari"),
        ("Sticlă de 250 ml", "două sute cincizeci de mililitri"),
        ("conform art. 6 şi art. 9 lit. b", "conform articolului șase şi articolului nouă litera b"),
        ("Art. 6 se modifică", "Articolul șase se modifică"),
        ("ora 10, cab. 12, permis cat. B", "ora zece, cabinetul doisprezece, permis categoria B"),
        ("postul cu ref. 2051", "postul cu referința doi zero cinci unu"),
        ("un bec h4 auto", "un bec h patru auto"),
        ("Pornim la h 16", "la ora șaisprezece"),
        ("cutie 50cm20 cm", "cincizeci de centimetri douăzeci de centimetri"),
        ("text.<br /> 3. Alt text", ".<br /> trei. Alt text"),
        ("Are 1m85", "un metru optzeci și cinci"),
        ("grupa B a Diviziei I a țării", "a Diviziei întâi a țării"),
        ("5 serii x 10 repetări", "cinci serii a câte zece repetări"),
        ("Duster 4×4 nou", "Duster patru pe patru nou"),
        ("2 cp x 3/zi", "două comprimate de trei ori pe zi"),
        ("Trimis la 8:25 am", "opt și douăzeci și cinci dimineața"),
        ("la 8:25 am plecat", "la opt și douăzeci și cinci am plecat"),
        ("HG nr. 12/2018Ministerul", "doisprezece din două mii optsprezece"),
        ("reduceri până la 30-35%", "până la treizeci-treizeci și cinci la sută"),
        ("notată 8,7/10 de clienți", "opt virgulă șapte din zece"),
        ("6 mai 2014 – la muzeu", "două mii paisprezece – la muzeu"),
        ("În 2018 – 12 cazuri", "două mii optsprezece – douăsprezece cazuri"),
        ("Suprafață 85 MP, cameră foto de 12 MP", "metri pătrați, cameră foto de doisprezece megapixeli"),
        ("Ap. 3 cam., s.u. 60 mp, dec., bloc nou", "suprafață utilă șaizeci de metri pătrați, decomandat, bloc"),
        ("Doza 5-10 ml/kg corp", "mililitri pe kilogram"),
        ("un nr. de tel.", "un număr de telefon"),
        ("vineri la 9 p.m. pe TVR", "la nouă seara pe"),
        ("Sondaj: 45% - 30%", "patruzeci și cinci la sută – treizeci la sută"),
        ("Standardul 802.11ac", "opt sute doi punct unsprezece ac"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part.lower() in reader.read(text).lower()


@pytest.mark.parametrize(
    "text",
    [
        "Max a venit, dar min nu",
        "Vitamina C, mărimea XL și un CD",
        "SC Alfa SRL și BBC",
        "E mai bine la noi în mai",
        "Pe Andrei V., în vârstă, nu l-au găsit",
        "Acest exercițiu este util. Prețurile scad. Doarme pe dos. Lac mat. Eu te bat.",
        "Emisiunea e pe ABC, ora de vară ET.",
        "Vezi https://exemplu.ro/2024/12 sau scrie la ion24@exemplu.ro",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("D-nă profesoară, Andrei lipsește azi", "Doamnă profesoară"),
        ("Strada General Coandă 15A. În curte", "cincisprezece A. În"),
        ("Tone and Tighten 711,372 views", "șapte sute unsprezece mii trei sute șaptezeci și doi"),
        ("Domnul ma paste (Ps. 22,1)", "Psalmul douăzeci și doi, versetul unu"),
        ("Un braț cu diam. 150mm", "o sută cincizeci de milimetri"),
        ("Fibră carbon X45", "X patruzeci și cinci"),
        ("Trebuie 2 copii xerox și certificatul", "două copii xerox"),
        ("Decât un om bogat (Lc 18,25)", "Luca optsprezece, versetul douăzeci și cinci"),
        ("Au fost <=0.25%", "cel mult zero virgulă douăzeci și cinci la sută"),
    ],
)
def test_faults_of_the_last_check(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("noul meu nr e 0722 123 456", "noul meu număr e zero"),
        ("Sezonul 22/23", "douăzeci și doi douăzeci și trei"),
        ("în sala 2.04", "sala doi punct zero patru"),
        ("S-031710-4", "S zero trei unu, șapte unu zero, patru"),
        ("0766 182 328 0766 182 326", "trei doi opt, zero șapte"),
        ("CP 030167", "Cod poștal zero trei zero"),
        ("Deschis lu-vi", "luni până vineri"),
        ("Jo 8, vi. 9", "Joi opt, vineri nouă"),
        ("Oct 9, miercuri", "Nouă octombrie"),
        ("pe 1.7 la 10", "pe întâi iulie"),
        ("în 24.12 e liber", "douăzeci și patru decembrie"),
        ("31.12: închis", "unu decembrie: închis"),
        ("2 x 149 lei", "Două ori o sută"),
        ("la min. 1 ora 31 min", "o oră treizeci și unu de minute"),
        ("kg la 3 lei", "Kilogramul la trei"),
        ("- 2 Soiuri de monarda", "două Soiuri"),
        ("bună ziua dna Popescu, dan dna", "doamnei Popescu, dan dna"),
        ("programare la dna dr. Popa", "la doamna doctor Popa"),
        ("raport 2:1, meciul e la 21:00", "meciul e la douăzeci și unu"),
    ],
)
def test_faults_of_real_texts(reader, text, part):
    assert part in reader.read(text)
