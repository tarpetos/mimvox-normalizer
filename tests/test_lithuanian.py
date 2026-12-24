"""Lithuanian: numbers agree in gender and case, dates and years are ordinals, "m." and "d." have many readings."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("lt"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        # The unit agrees with 1, 2 to 9 and 10 to 20.
        ("Sumokėjau 1 eurą, 1 € ir 21 €.", "ir dvidešimt vieną eurą"),
        ("Nupirk 3 kg obuolių.", "tris kilogramus obuolių"),
        ("Nupirk 12 kg obuolių.", "dvylika kilogramų obuolių"),
        ("Iki stoties liko 200 m.", "du šimtai metrų"),
        # The words before a number choose its case.
        ("Atvyko su 5 vaikais.", "su penkiais vaikais"),
        ("Dirba nuo 7 iki 16 val.", "nuo septintos iki šešioliktos valandos"),
        ("Šąla iki -3 laipsnių.", "iki minus trijų laipsnių"),
        ("Kainos augo 6 proc. per metus.", "šešiais procentais per metus"),
        # Nouns without a singular have numbers of their own.
        ("Jai 4 metai.", "ketveri metai"),
        ("Per 2 metus išmoko groti.", "dvejus metus"),
        ("Namas turi 3 duris.", "trejas duris"),
        ("Sulaikytas 31 metų vyras.", "trisdešimt vienerių metų vyras"),
        # "m." is a year, an age or a way.
        ("Gimė 1987 m. Kaune.", "tūkstantis devyni šimtai aštuoniasdešimt septintais metais"),
        ("Tai buvo 2022 m. rudenį.", "du tūkstančiai dvidešimt antrų metų rudenį"),
        ("Vaikams iki 7 m. nemokamai.", "iki septynerių metų"),
        # "d." is a day of a month, a number of days or a part of an article.
        ("Išvykstame balandžio 14 d.", "balandžio keturioliktą dieną"),
        ("Galioja nuo liepos 1 d.", "nuo liepos pirmos dienos"),
        ("Taikoma 8 str. 3 d.", "aštunto straipsnio trečia dalis"),
        ("Susitinkame 2023-11-05.", "dvidešimt trečių metų lapkričio penktą dieną"),
        # Endings written after the digits.
        ("Švenčiame 25-ąjį gimtadienį.", "dvidešimt penktąjį gimtadienį"),
        ("Muzika iš 1990-ųjų.", "tūkstantis devyni šimtai devyniasdešimtųjų"),
        ("Laimėjo 3-ią kartą.", "trečią kartą"),
        ("Atšventė 10-metį.", "dešimtmetį"),
        # "Skyrių" is one in the accusative and many in the genitive.
        ("Knygą sudaro 12 skyrių.", "dvylika skyrių"),
        ("Mokosi 5 klasėje.", "penktoje klasėje"),
        ("Mokykloje yra 5 klasės.", "penkios klasės"),
        ("Jau XIX a. pradžioje mieste kilo gaisras.", "devyniolikto amžiaus pradžioje"),
        ("Per III ketv. pelnas augo.", "trečią ketvirtį pelnas"),
        ("Įdėk 2 valg. šaukštus cukraus.", "du valgomuosius šaukštus"),
        ("Laukėme 1,5 val.", "pusantros valandos"),
        ("Bilietas kainuoja 3,20 Eur.", "tris eurus dvidešimt centų"),
        ("Parduotuvė dirba 9–20 val.", "nuo devintos iki dvidešimtos valandos"),
        ("Biuras yra Gedimino pr. 9.", "Gedimino prospekte devyni"),
        # A noun further on, a list, a share.
        ("Duok man šituos 8 labai raudonus obuolius.", "aštuonis labai"),
        ("Paramą skyrė 13 smulkaus verslo įmonių ir 24 socialinio būsto projektams.", "dvidešimt keturiems socialinio"),
        ("Reikia 4 kiaušinių, 300 g miltų ir 2 a. š. sodos.", "trijų šimtų gramų miltų ir dviejų arbatinių šaukštelių"),
        ("Kompensacija sudaro 40 % kainos.", "keturiasdešimt procentų kainos"),
        ("Gal 200 kartų sakiau.", "du šimtus kartų"),
        ("Pakartok 2,3,4 kartus.", "du, tris, keturis kartus"),
        ("Uz 15 min busiu.", "penkiolikos minučių"),
        # Dates and times of other shapes.
        ("Posėdis 04-12 9 val., 210 kab.", "balandžio dvyliktą dieną devintą valandą, du šimtai dešimtame kabinete"),
        ("Pamokos prasideda 2025 rugs. 2.", "dvidešimt penktų metų rugsėjo antrą"),
        ("Autobusas iš Utenos 7.48, Vilniuje 9.21.", "septintą valandą keturiasdešimt aštuonias minutes"),
        ("Temperatūra dieną 9–14, naktį 5 laipsniai.", "nuo devynių iki keturiolikos"),
        ("1.2. Bendrosios nuostatos", "Vienas taškas du."),
        ("Atvykome 14 val. Šiaulių stotyje laukė draugai.", "keturioliktą valandą Šiaulių"),
        # Short forms in the case of the name or the noun by them.
        ("Kalbamės su prof. dr. Jonu Kazlausku.", "profesoriumi daktaru Jonu"),
        ("Paskaitą skaitė doc. Rasa Petraitienė.", "docentė Rasa"),
        ("Teisė (doc. dr. Ž. Terebeiza) antradienį", "(docentas daktaras Ž."),
        ("Gerb. kolegos, posėdžio nebus.", "Gerbiami kolegos"),
        ("Pranešė Alytaus m. policija.", "Alytaus miesto policija"),
        ("Anglų k. pamoka perkelta.", "Anglų kalbos pamoka"),
        ("Mokosi Kauno r. sav. mokykloje.", "Kauno rajono savivaldybės"),
        ("Nuo 1700 € per mėnesį.", "tūkstančio septynių šimtų eurų"),
        # The case of a count: by the verb, the preposition and the noun it belongs to.
        ("Vakar išlošiau 200 000 jenų.", "išlošiau du šimtus tūkstančių"),
        ("Darželis priims 240 vaikų.", "du šimtus keturiasdešimt vaikų"),
        ("Gali mokėti ir 650 eurų.", "šešis šimtus penkiasdešimt eurų"),
        ("Jis nesumokėjo 5 eurų.", "penkių eurų"),
        ("Tarp jų 5 vyrai.", "penki vyrai"),
        ("Praėjus 5 minutėms, išjunkite.", "penkioms minutėms"),
        ("Praėjus 15 minučių, išjunkite.", "penkiolikai minučių"),
        ("Tinka vyresniems nei 40 metų žmonėms.", "keturiasdešimties metų"),
        ("Laukėme ilgiau nei 100 dienų.", "ilgiau nei šimtą dienų"),
        ("Gerkite po 12 valandų per dieną, o po 12 valandų baikite.", "po dvylika valandų per dieną, o po dvylikos"),
        ("Pardavėme 120 ha žemės sklypą.", "šimto dvidešimties hektarų žemės sklypą"),
        ("Atėjo 18 metų Lėja.", "aštuoniolikos metų Lėja"),
        ("Skambėjo 5 jaunų vaikinų orkestras.", "penkių jaunų vaikinų orkestras"),
        ("Žuvo 4 policijos pareigūnai.", "keturi policijos pareigūnai"),
        ("Viena iš 3 Baltijos šalių.", "trijų Baltijos šalių"),
        ("Kompiuterį įkrauna 3 „Jaguar“ modeliai.", "trys „Jaguar“ modeliai"),
        ("Vaikams nuo 6 iki 12 metų.", "nuo šešerių iki dvylikos metų"),
        ("Per savaitę numečiau 4 kg svorio.", "keturis kilogramus svorio"),
        ("Sutartis galioja 3 (tris) mėnesius.", "galioja tris (tris) mėnesius"),
        # Roman numerals before any noun, working days, classes, rows.
        ("Paskaita vyks III rūmuose.", "trečiuosiuose rūmuose"),
        ("Skaitė pranešimą per XV simpoziumą.", "penkioliktąjį simpoziumą"),
        ("Dirbu I–VI, nuo 9 val.", "nuo pirmadienio iki šeštadienio,"),
        ("Ateikit 8a ir 8b klasių mokiniai.", "aštuntos a ir aštuntos b klasių"),
        ("Atvyko svečiai iš Latvijos, Estijos ir kt. šalių.", "Estijos ir kitų šalių"),
        ("Pailgintuvas 5 m.", "penki metrai."),
        ("Savaitgalį vyks 3x3 turnyras.", "trys prieš tris turnyras"),
        ("Keliuosi 5 ryto.", "penktą ryto."),
        ("Kaina 22 €/para.", "eurai per parą"),
        # What a page glues together, signs with two meanings.
        ("Pritarė projektui2023-05-17", "projektui du tūkstančiai dvidešimt trečių metų gegužės"),
        ("2014.07.29Praėjusią savaitę lijo.", "liepos dvidešimt devintą dieną Praėjusią"),
        ("Dažai antakiams24,95 € / 1 vnt.", "antakiams dvidešimt keturi eurai devyniasdešimt penki centai už vieną"),
        ("Telefonas:862210997El. paštas", "devyni devyni septyni El."),
        ("Pompos nuoma 1 d.-10 €.", "viena diena – dešimt eurų"),
        ("Knygos net -35% pigiau!", "net trisdešimt penkiais procentais pigiau"),
        ("Reikia + 21–23 laipsnių.", "nuo plius dvidešimt vieno iki dvidešimt trijų laipsnių"),
        ('Vamzdis 1/4" ir 1/2" ilgio.', "ketvirtadalis colio ir pusė colio"),
        ("Auksinis žiedas, 14K auksas.", "keturiolikos karatų auksas"),
        ("Gaminame 3,4 ir 6 variantų žaislus.", "trijų, keturių ir šešių variantų"),
        ("Kainavo 3,4 ir 6 eurų.", "tris ir keturias dešimtąsias"),
        ("Vertinimas 10 balų sistemoje.", "dešimties balų"),
        ("Kai Tanaka buvo 116 metų, ji mirė.", "šimto šešiolikos metų"),
        ("Jonui buvo 20 metų, kai išvyko.", "buvo dvidešimt metų"),
        ("Vertei pasikeitus 1 proc.", "vienu procentu."),
        ("Skiepyti pradeda 35 000 gydytojų.", "trisdešimt penki tūkstančiai"),
        ("MINIME 700 METŲ JUBILIEJŲ.", "septynių šimtų METŲ"),
        ("6 mėn. NordPass Premium nemokamai", "mėnesiai NordPass"),
        ("Nuo 1998 m. Kerry Keys gyvena Vilniuje.", "aštuntų metų Kerry"),
        ("Lazeris 5 mW, žymė 125khz.", "milivatai, žymė šimtas dvidešimt penki kilohercai"),
        # English stays English, links stay as they are.
        ("Žiūrėk www.delfi.lt/12 puslapyje.", "www.delfi.lt/12"),
        ("The meeting starts in 15 minutes and we need 3 more people.", "fifteen minutes"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Atėjo 2 d'Artagnan ir 10 k-pop", "du d'Artagnan ir dešimt k-pop"),
        ("Dirbame Pr–Pn 9-18, Š 10-15, S nedirbame", "šeštadienį nuo dešimties iki penkiolikos, sekmadienį nedirbame"),
        ("Susitinkam penkt. 12 val.", "penktadienį dvyliktą valandą"),
        ("Gimtadienį švęsim 12.28, ateik", "gruodžio dvidešimt aštuntą dieną, ateik"),
        ("Akcija 12.27-12.31.", "nuo gruodžio dvidešimt septintos iki gruodžio trisdešimt pirmos dienos"),
        ("Priėmė 78 balsais už, 31 buvo prieš", "už, trisdešimt vienas buvo prieš"),
        ("Gali pasakyti 1-2 skiemenis", "vieną du skiemenis"),
        ("Pasaulio sveikatos nutarimu 63.17", "šešiasdešimt trys taškas septyniolika"),
        ("Po 1991 m. rugpjūčio 19 d. pučo", "rugpjūčio devynioliktos dienos pučo"),
        ("Liepos 5 d. įvyko koncertas", "penktą dieną įvyko"),
        ("Maždaug 2, 5 ir net 20 minučių laikotarpius", "dviejų, penkių ir net dvidešimties minučių"),
        ("Kūčioms turim sugalvoję tik 7.", "tik septynis."),
        (
            "Kaune 1973–84 redaktorius",
            "septyniasdešimt trečių iki tūkstantis devyni šimtai aštuoniasdešimt ketvirtų metų",
        ),
        ("Įdėti (1-2 val.) aliejaus", "valgomieji šaukštai) aliejaus"),
        ("Taukai ir kitų Omega 3 rūgščių", "Omega trys rūgščių"),
        ("Audi 1.8 benzinas", "vienas aštuoni benzinas"),
        ("VW Golf, 2014 m., dyzelis", "du tūkstančiai keturioliktų metų, dyzelis"),
        ("Kava x4", "keturis kartus"),
        ("Variklis 3000 aps/min", "trys tūkstančiai apsisukimų per minutę"),
        ("Iki 2 vnt./pirkėjui", "pirkėjui"),
        ("Kortelė 4920 1234 5678 9012", "keturi devyni du nulis, vienas du trys keturi"),
        ("Šalta, -15...-20 laipsnių", "nuo minus penkiolikos iki minus dvidešimties laipsnių"),
        ("Vamzdis Ø20 cm", "dvidešimties centimetrų skersmens"),
        ("Trunka 1h30min", "trisdešimt minučių"),
        ("Labas, atvažiuosiu 5 val.", "penktą valandą"),
        ("Žr. 5 p.", "penktą puslapį"),
    ],
)
def test_kinds_of_short_text(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Ateik apie 5", "apie penktą"),
        ("Būsiu namie nuo 4", "nuo ketvirtos"),
        ("Aš grįšiu tik po 19", "po devynioliktos"),
        ("Rytoj nuo 14 iki 16 nebus vandens", "nuo keturioliktos iki šešioliktos nebus"),
        ("Nevalgyti 12 val.!", "dvylika valandų"),
        ("2 val. laukiau eilėje", "Dvi valandas laukiau"),
        ("Prašau iki penkt. 12 val.", "iki penktadienio dvyliktos valandos"),
        ("Penktadienio 19 val. treniruotė", "devynioliktos valandos treniruotė"),
        ("Paskyrė vizitą 01-14 9:40", "sausio keturioliktą dieną devintą valandą"),
        ("Nedirbsim 12.23-01.06 d.", "nuo gruodžio dvidešimt trečios iki sausio šeštos dienos"),
        ("Mokėti iki kiekvieno mėn. 10 d.", "kiekvieno mėnesio dešimtos dienos"),
        ("Gruodžio 28 d. skrydžiu", "dvidešimt aštuntos dienos skrydžiu"),
        ("Rasa Balsienė (g. 1974-04-28 Telšiuose)", "(gimusi tūkstantis"),
        ("Poilsio dienos: VI, VII", "šeštadienis, sekmadienis"),
        ("XIX a. pab. pastatas", "Devyniolikto amžiaus pabaigos pastatas"),
        ("XX a. 9 deš. muzika", "devinto dešimtmečio muzika"),
        ("Kviečiame 10-18 metų vaikus", "nuo dešimties iki aštuoniolikos metų"),
    ],
)
def test_hours_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Teigė R. Petraitis", "Teigė R. Petraitis"),
        ("Pas gyd. R. Petrauskaitę", "gydytoją R. Petrauskaitę"),
        ("Dr. A. Petrauskaitė", "Daktarė A."),
        ("Prof. R. Lazutka", "Profesorius R."),
        ("Gerb. p. Kazlauskiene, siunčiu", "Gerbiama ponia Kazlauskiene"),
        ("Butas 48 kv. m, 3 a. iš 5", "trečias aukštas iš penkių"),
        ("Mokiniams 5-8 kl.", "nuo penktos iki aštuntos klasės"),
        ("2b kl. mokiniai", "Antros b klasės mokiniai"),
        ("Susitinkam prie 3 įėjimo", "prie trečio įėjimo"),
        ("32 nėštumo savaitė", "Trisdešimt antra nėštumo"),
        ("Matematika: 5 pratimas, 34 psl.", "trisdešimt ketvirtas puslapis"),
        ("Dėmė 21 amžiaus istorijoje", "dvidešimt pirmo amžiaus"),
        ("Gerti 3 kartus per dieną 7 d.", "septynias dienas."),
    ],
)
def test_names_and_numbered_things(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Duona 1,80, bandelė 0,45", "vienas aštuoniasdešimt, bandelė keturiasdešimt penki centai"),
        ("Malkos 65 €/erdm.", "eurai už erdmetrį"),
        ("Medus 7 €/0,5 l", "eurai už pusę litro"),
        ("Pudra 33,71 € / 8 g", "už aštuonis gramus"),
        ("Tel. 861286008", "aštuoni šeši vienas, du aštuoni šeši"),
        ("Modeliai 2011 2012 2013 2014", "du tūkstančiai vienuolika du tūkstančiai dvylika"),
        ("Kepti 40 min. 180 °C", "šimto aštuoniasdešimties laipsnių Celsijaus temperatūroje"),
        ("1/2 a. š. aliejaus", "Pusė arbatinio šaukštelio"),
        ("1 ir 1/2 stiklinės cukraus", "Pusantros stiklinės"),
        ("Skiesti 1:10", "vienas su dešimčia"),
        ("Nubėgau 10 km per 52:14", "per penkiasdešimt dvi minutes"),
        ("Cukrus 5,6 mmol/l", "milimolio litre"),
        ("Kamuolys (1.97 in)", "šimtosios colio"),
        ("Darbinė temperatūra: -40-85 laipsnių", "nuo minus keturiasdešimties iki aštuoniasdešimt penkių"),
        ("Lemputė E27, 3000K", "trys tūkstančiai kelvinų"),
        ("Rasa, vid. tel. 215", "vidaus telefonas"),
        ("Įm. kodas 304567891", "Įmonės kodas"),
        ("Framework 4.5", "keturi taškas penki"),
        ("2 suaug. ir 1 vaikas", "Du suaugusieji"),
        ("Geriausia 1 minutės sistema", "vienos minutės"),
        ("Tai yra 100-procentinis", "šimtaprocentinis"),
    ],
)
def test_prices_sizes_and_short_forms(reader, text, part):
    assert part in reader.read(text)
