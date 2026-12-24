"""What people write in Latvian chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("lv"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tiekamies 7. jūnijā 17.30", "septītajā jūnijā septiņpadsmitos trīsdesmit"),
        ("Strādājam 11. un 25. jūlijā", "vienpadsmitajā un divdesmit piektajā jūlijā"),
        ("no 2. līdz 4. septembrim", "otrā līdz ceturtajam septembrim"),
        ("Atvaļinājums 17.-25. janvārī", "no septiņpadsmitā līdz divdesmit piektajam janvārim"),
        ("Darba laiks: P-Pk 9-18", "no pirmdienas līdz piektdienai no deviņiem līdz astoņpadsmitiem"),
        ("Veikals ciet no plkst. 13:00 līdz 14:00", "no pulksten trīspadsmitiem līdz četrpadsmitiem"),
        ("Vilciens atiet 7.05", "septiņos un piecās minūtēs"),
        ("Satiekam 9os?", "deviņos?"),
        ("2. pasaules karš", "Otrais pasaules karš"),
        ("Pēc 2. pasaules kara", "otrā pasaules kara"),
        ("7.-9. klašu skolēni", "Septīto līdz devīto klašu"),
        ("90-tie gadi", "Deviņdesmitie gadi"),
        ("Kaķenei ir 5.gadi", "pieci gadi"),
        ("Kopš 1998", "tūkstoš deviņsimt deviņdesmit astotā gada"),
        ("Ar 3 draugiem un 21 skolēnu", "trim draugiem un divdesmit vienu skolēnu"),
        ("Bez 2 eiro nepietiks", "diviem eiro"),
        ("Samaksāju 4 eur", "četrus eiro"),
        ("Cena 4 €", "četri eiro"),
        ("Nopirku 5 kg maisu", "piecu kilogramu maisu"),
        ("Notiek 20 % gadījumu", "divdesmit procentos gadījumu"),
        ("Budžets 1,5 milj. eiro", "pusotrs miljons eiro"),
        ("par 2,99 €", "diviem eiro un deviņdesmit deviņiem centiem"),
        ("Ielej 1/2 l piena", "puslitru piena"),
        ("Dzīvoklis 4/5 stāvs", "ceturtais stāvs no pieciem"),
        ("Brīvības ielā 21A-5", "divdesmit viens A, pieci"),
        ("Zvani 112!", "viens viens divi!"),
        ("Pa tālr. 29123456", "tālruni divi deviņi, viens divi trīs, četri pieci seši"),
        ("Hokejā zaudēja 2-4", "divi četri"),
        ("Vecajā Sv. Ģertrūdes baznīcā", "Svētās Ģertrūdes"),
        ("Karalienes Elizabetes II laikā", "Elizabetes Otrās laikā"),
        ("XIX gs. beigās", "Deviņpadsmitā gadsimta beigās"),
        ("Naktī -3..-8 grādi", "mīnus trīs līdz mīnus astoņi grādi"),
        ("Brilles -2.25", "mīnus divi komats divdesmit pieci"),
        ("Bērni līdz 3 g.v.", "triju gadu vecumam"),
        ("Tērē 5 l/100 km", "piecus litrus uz simt kilometriem"),
        ("2015. gadā izdeva grāmatu", "piecpadsmitajā gadā izdeva"),
        ("2. lielākā pilsēta", "Otrā lielākā pilsēta"),
        ("Dēlis ir 2 m garš", "divus metrus garš"),
        ("Piešķīra pēdējiem 3 uzņēmumiem", "trim uzņēmumiem"),
        ("Rīt angļu val. plkst. 9.15", "angļu valoda pulksten deviņos piecpadsmit"),
        ("2.3. Pasūtītājs maksā", "Divi punkts trīs. Pasūtītājs"),
        ("Vilciens no Ogres 8.12, Rīgā 8.47", "astoņos un četrdesmit septiņās minūtēs"),
        ("Vējš līdz 6-8 m/s", "līdz sešiem, astoņiem metriem sekundē"),
        ("Cēla jau 5.gs.p.m.ē.", "piektajā gadsimtā pirms mūsu ēras"),
        ("Svinam 30. dzimšanas dienu", "trīsdesmito dzimšanas dienu"),
        ("Slēgts no plkst. 22.00 līdz 7. maijam", "divdesmit diviem līdz septītajam maijam"),
        ("Notikušas 43 ceļu satiksmes avārijas", "četrdesmit trīs ceļu satiksmes avārijas"),
        ("Lēmums Nr. 3.2-4/18", "numur trīs punkts divi, četri, astoņpadsmit"),
        ("Zvans 7:30 pm", "deviņpadsmitos trīsdesmit"),
        ("Vārtu kods 14B", "četrpadsmit B"),
        ("Pieaugušajiem – 7 eiro", "Pieaugušajiem – septiņi eiro"),
        ("Cep 200 °C 15 min", "divsimt grādos pēc Celsija piecpadsmit minūšu"),
        ("Laiva ar 6 airētāju komandu", "sešu airētāju komandu"),
        ("Pa 1 tabl. 2 x dienā", "vienai tabletei divas reizes dienā"),
        ("Koncerts 9.XI plkst. 19.00", "devītajā novembrī pulksten deviņpadsmitos"),
        ("Pusfinālā uzvarēja ar 25:23", "divdesmit pieci pret divdesmit trīs"),
        ("No 1,20 līdz 2,40 eiro", "viena eiro un divdesmit centiem līdz diviem eiro un četrdesmit centiem"),
        ("Š.g. 9. jūnijā", "Šā gada devītajā jūnijā"),
        ("Viņš zina daudz. Tad 2 stundas klusē", "daudz. Tad divas stundas"),
        ("Nopirka iPhone 14 Pro Max", "Pro Max"),
        ("Vai tev ir 6 mm urbis?", "sešu milimetru urbis"),
        ("Ņem ar 15 % rezervi", "piecpadsmit procentu rezervi"),
        ("Tikās ar 5 valstu ministriem", "piecu valstu ministriem"),
        ("Uguns iznīcināja 85% meža", "astoņdesmit piecus procentus"),
        ("Skola izmaksājusi 3,4 milj. EUR", "trīs komats četrus miljonus eiro"),
        ("Nobalsoja 54% vēlētāju", "četri procenti vēlētāju"),
        ("Hotel Riga 3 * ir tukša", "trīs zvaigznes ir"),
        ("Bērni aug. Un mēs arī", "Bērni aug. Un"),
        ("Balle ir 40. izmērā, vajag 41., paldies", "četrdesmit pirmajā, paldies"),
        ("Zvanīt pēc 17.", "pēc septiņpadsmitiem."),
        ("Zvanīt pēc 17. maija", "septiņpadsmitā maija"),
        ("Pieņem P. un T. 10-12", "pirmdienās un trešdienās"),
        ("Datums 5. III 2019", "deviņpadsmitā gada piektajā martā"),
        ("Līdz š.g.5.maijam", "šā gada piektajam maijam"),
        ("Bija 1 203 aktuālās brīvās darba vietas", "divsimt trīs aktuālās"),
        ("Vērtējums ir 8.8. Šī grāmata", "astoņi komats astoņi. Šī"),
        ("Guļu ilgāk par 7:30", "par septiņiem trīsdesmit"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Pētnieki strādāja, aptaujājot 3500 skolēnu", "trīs tūkstošus piecsimt skolēnu"),
        ("Turnīrs notika 14 svara un 12 vecuma grupās", "divpadsmit vecuma grupās"),
        ("Turnīrs notika 24 svara un vecuma grupās", "divdesmit četrās svara"),
        ("Līgums par 20 000 jaunu grāmatu iegādi", "tūkstoš"),
        ("Bērni no 7 līdz 14 gadu vecumam", "septiņiem līdz četrpadsmit gadu"),
        ("Pusei jeb 45% nav darba", "četrdesmit pieci"),
        ("Trešajai daļai jeb 34% nav darba", "trīsdesmit četriem procentiem"),
        ("Tas atbilst 2,25 eiro", "diviem eiro un divdesmit pieciem centiem"),
        ("Bija 4 nāves gadījumi", "četri nāves gadījumi"),
        ("Runāja ar 3 mākslas kritiķiem", "trim mākslas kritiķiem"),
        ("Pirms 2000 gadu te bija mežs", "diviem tūkstošiem gadu"),
        ("Muzikā valda 2000 gadu mode", "divtūkstošo gadu"),
        ("Pagāja pirmie 2 no 5 mačiem", "divi no pieciem"),
        ("Dators ar Windows 7. Tas ir vecs", "Windows septiņi. Tas"),
        ("Foto /14.05.2018.", "divi tūkstoši astoņpadsmitā gada četrpadsmitais maijs"),
        ("Rīgā 5/3-2016", "divi tūkstoši sešpadsmitā gada piektajā martā"),
        ("Žurnāls (04. 2012.) ir te", "divi tūkstoši divpadsmitā gada aprīlis"),
        ("Jau 2016. g Jānis brauca", "divi tūkstoši sešpadsmitajā gadā Jānis"),
        ("Konkurss “Zelta zivs 2013. Jūras balva”", "divi tūkstoši trīspadsmit. Jūras"),
        ("Opel 2011 2012 2013", "divi tūkstoši vienpadsmit, divi tūkstoši divpadsmit, divi tūkstoši trīspadsmit"),
        ("Licences Nr. 45", "Licences numurs četrdesmit pieci"),
        ("Sāka to ražot. Cena auga", "ražot. Cena"),
        ("Raksti vai tel.29123456", "tālrunis divi deviņi"),
        ("Vērtējums: 85/100", "astoņdesmit pieci no simta"),
        ("Maksā $2,500", "divus tūkstošus piecsimt dolāru"),
        ("Svars 0.35lb.", "trīsdesmit piecas svara mārciņas"),
        ("Pagaidīja 1-2 stundas", "vienu līdz divas stundas"),
        ("Vidēji 12, 5 miljoni", "divpadsmit komats pieci miljoni"),
    ],
)
def test_case_of_a_count(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Uzvara ar 81:70 (20:15, 16:15, 18:24)", "sešpadsmit pret piecpadsmit, astoņpadsmit pret divdesmit četri"),
        ("Uzvara ar 4:2 (1:0, 1:2, 2:0)", "(viens nulle, viens divi, divi nulle)"),
        ("Der 1/2 tase miltu", "puse tases miltu"),
        ("Notiks (10:30, 11:15)", "desmitos trīsdesmit"),
        ("Krāsns sasilst līdz +200°c", "grādiem pēc Celsija"),
        ("Skars 3500 privātos Swed Bank klientus", "trīs tūkstošus piecsimt privātos"),
        ("Izpildi 3. – 6. Punktu", "trešo līdz sesto Punktu"),
        ("Menstruāciju cikla 22-25 dienā", "divdesmit otrajā līdz divdesmit piektajā dienā"),
        ("Foto: May 12, 2016", "May twelfth, two thousand sixteen"),
        ("Ilgums: 4-9 diena.", "četras līdz deviņas diena"),
        ("|3.||Anna||Latvija|", "|trešais.||Anna"),
        ("Redzēju NX 300h pilsētā", "NX trīssimt h pilsētā"),
        ("Krava svēra 300t", "trīssimt tonnu"),
        ("Izmērs Eur 36-40 Krāsa", "trīsdesmit seši līdz četrdesmit Krāsa"),
        ("Spuldze balta 4000k", "četri tūkstoši kelvinu"),
        ("Shēma 1a der", "viens a der"),
        ("1/2 glāze ūdens", "Puse glāzes ūdens"),
        ("Tas ir 1/8 collas biezumā", "vienas astotās daļas collas"),
        ("1910.-1912. g. būvēta skola", "divpadsmitajā gadā būvēta"),
        ("Tas ir = 6 / (1 + 2)", "seši dalīts ar (viens"),
        ("Plaukti ir 90cm un 60cm platumā", "deviņdesmit centimetru un sešdesmit centimetru"),
        ("Dzīvo Alejas ielā 52-3B, Rīgā", "piecdesmit divi, trīs B"),
        ("Atbrauca 15 jaunāko klašu skolēni", "piecpadsmit jaunāko klašu"),
        ("Atbrauca 22 jaunāko klašu skolēni", "divdesmit divi jaunāko"),
        ("Ielēja eļļu 10W40 motorā", "eļļu desmit W četrdesmit motorā"),
        ("Pāreja uz 100% elektroauto", "simt procentu elektroauto"),
        ("Philips 6 sarkanā mirgošanas kods", "Philips seši sarkanā"),
        ("Strādā 7-9 stundas dienā", "septiņas līdz deviņas stundas"),
    ],
)
def test_last_faults(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Atnāca 5 d'Artanjani un 10 k-pop", "pieci d'Artanjani un desmit k-pop"),
        ("- 1 Lūdzu, atnāc", "viens Lūdzu"),
        ("Mans jaunais nr 29 481 736", "jaunais numurs divi deviņi"),
        ("Strādā S. 10.00–16.00, svētdien slēgts", "sestdien no desmitiem"),
        ("Slēgts S, Sv 10-15", "sestdiena, svētdiena no desmitiem"),
        ("Piektd. 18.00 tiekamies", "astoņpadsmitos"),
        ("Cien. vecāki, sapulce", "Cienījamie vecāki"),
        ("Cien. Ozola kungs", "Cienījamais Ozola kungs"),
        ("Atdzisīs līdz -15…-20 grādiem", "līdz mīnus piecpadsmit, mīnus divdesmit grādiem"),
        ("Maska, 808nm diožu lāzera mašīna", "astoņsimt astoņu nanometru diožu"),
        ("-320 EUR + komunālie maksājumi", "– trīssimt divdesmit eiro plus"),
        ("Dzimšanas diena 31.12: nāciet", "trīsdesmit pirmajā decembrī: nāciet"),
        ("Akcija 27.12-31.12.", "no divdesmit septītā decembra līdz trīsdesmit pirmajam decembrim"),
        ("Kafija x4", "četras reizes"),
        ("Karte 4920 1234 5678 9012", "četri deviņi divi nulle, viens divi trīs četri"),
        ("IBAN LV80 BANK 0000 4351 9500 1", "astoņi nulle, BANK, nulle nulle nulle nulle"),
        ("Caurule Ø20 cm", "divdesmit centimetru diametrā"),
        ("Līdz 2 gab./pircējam", "pircējam"),
        ("Ilgst 1h30min", "trīsdesmit minūtes"),
        ("Pārdodu par 10e", "desmit eiro"),
        ("Gaidu jau 7 d.", "septiņas dienas"),
    ],
)
def test_kinds_of_short_text(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tiekamies piektd. plkst. 18.30", "piektdien pulksten"),
        ("Atsūti līdz piektd. 12.00", "līdz piektdienai divpadsmitiem"),
        ("Būšu ap 19", "ap deviņpadsmitiem"),
        ("Rīt no 14 līdz 16 nebūs ūdens", "no četrpadsmitiem līdz sešpadsmitiem nebūs"),
        ("Pusdienu pārtraukums 12-13", "no divpadsmitiem līdz trīspadsmitiem"),
        ("Pārtraukums 1-2 dienas", "vienu līdz divas dienas"),
        ("Treniņš šodien 17.30, nevis 18.00", "nevis astoņpadsmitos"),
        ("Vilciens brauc apm. 1 h 15 min.", "vienu stundu piecpadsmit minūtes"),
        ("Noskrēju 10 km 52:14", "piecdesmit divas minūtes četrpadsmit sekundes"),
        ("P. nestrādāsim", "Pirmdien nestrādāsim"),
        ("TA līdz 2025.05", "divdesmit piektā gada maijam"),
        ("Katra mēn. 10. datumā", "mēneša desmitajā datumā"),
        ("19. gs. b. ēka", "gadsimta beigu ēka"),
        ("2015. g. VW Passat", "piecpadsmitā gada VW"),
        ("Būšu pec 15 min", "piecpadsmit minūtēm"),
    ],
)
def test_hours_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Pie dr. Ozoliņas", "doktores Ozoliņas"),
        ("Dr. Kalniņa pieņem otrd.", "Doktore Kalniņa pieņem otrdien"),
        ("Pie dr. Bērziņa", "doktora Bērziņa"),
        ("God. Bērziņa kgs, paldies", "Godājamais Bērziņa kungs"),
        ("5.b kl. ekskursija", "Piektās b klases ekskursija"),
        ("9.-12. kl. skolēniem", "Devītās līdz divpadsmitās klases skolēniem"),
        ("Kr. Valdemāra ielā 38", "Krišjāņa Valdemāra"),
        ("Brīvības g. 178, 2. korp.", "gatve simt septiņdesmit astoņi, otrais korpuss"),
        ("Lāčplēša ielā 10 k-2", "desmit korpuss divi"),
        ("Puika 5 gadi, meita 8 g.", "meita astoņi gadi."),
        ("Meklē auklīti 3 g. meitenītei", "triju gadu meitenītei"),
        ("2. pas. karš", "Otrais pasaules karš"),
        ("Cilvēki, u.c. preces", "un citas preces"),
        ("32. grūtn. ned.", "Trīsdesmit otrā grūtniecības nedēļa"),
        ("Pa 5 ml 3 r. dienā", "trīs reizes dienā"),
        ("Istaba ar 2 pieaug.", "diviem pieaugušajiem"),
        ("Vērtība pieaug.", "pieaug."),
        ("Piezvani Aldim 29 123 456", "divi deviņi, viens divi trīs"),
    ],
)
def test_names_and_numbered_things(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Maize 1,80, piens 0,99", "viens astoņdesmit, piens deviņdesmit deviņi centi"),
        ("Cena no 9,90", "no deviņiem deviņdesmit"),
        ("Malka 55 €/ber.m³", "eiro par beramo kubikmetru"),
        ("Medus 7 €/0,5 l", "eiro par puslitru"),
        ("Biļetes à 5 €", "pa pieciem eiro"),
        ("Ņemot 5 kg - 3 €/kg", "kilogramus - trīs eiro"),
        ("Šķīdums 1:5", "viens pret pieci"),
        ("Pārdod siltumnīcu 3x8 m", "trīs reiz astoņi metri"),
        ("Paņem 35m3 konteineru", "trīsdesmit piecu kubikmetru konteineru"),
        ("2 pers. gulta", "Divu personu gulta"),
        ("12V lampiņa", "Divpadsmit voltu lampiņa"),
        ('Caurule 1/2"', "puscolla"),
        ("Cept 30 min. 200 °C temp.", "Celsija temperatūrā."),
        ("Min. 2 naktis", "Minimāli divas naktis"),
        ("Zemes gabals 6 a", "seši āri"),
        ("Pārd. sivēnus", "Pārdod sivēnus"),
        ("Līgums uz 1 g.", "uz vienu gadu."),
    ],
)
def test_prices_sizes_and_short_forms(reader, text, part):
    assert part in reader.read(text)
