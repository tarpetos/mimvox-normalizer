"""What people write in Estonian chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("et"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Sõidab 5 päevaga", "viie päevaga"),
        ("üle 200 000 aktiivse kliendi", "üle kahesaja tuhande aktiivse kliendi"),
        ("Tule 5 minuti pärast", "viie minuti pärast"),
        ("Kahtlustatakse 2 meest", "kaks meest"),
        ("Ära anda 3 kassipoega", "kolm kassipoega"),
        ("Tal on 2 väikest last", "kaks väikest last"),
        ("Ei tohi ületada 48 tundi", "ületada nelikümmend kaheksa tundi"),
        ("Sisaldab 3 erinevat osa", "kolme erinevat osa"),
        ("Haiglas vajab ravi 71 patsienti", "seitsekümmend üks patsienti"),
        ("See on 1. ja 2. tüübi viirus", "esimese ja teise tüübi"),
        ("Leiti 7 taskukohast viisi", "seitse taskukohast viisi"),
        ("Leiti 6 liivakastist vana", "kuuest liivakastist"),
        ("Saadaval on 25 805 auhinnalist kohta", "kakskümmend viis tuhat kaheksasada viis auhinnalist"),
        ("Tehtud on kokku 866 koroonaviiruse testi.", "kaheksasada kuuskümmend kuus koroonaviiruse"),
        ("Täna toimub 200m tillusõit", "kahesaja meetri tillusõit"),
        ("Iga purk sisaldab 1g soola", "ühte grammi soola"),
        ("Koosolek toimub E, 5. juunil", "esmaspäeval, viiendal juunil"),
        ("Avaldatud 24 Mai 2012", "kahekümne neljandal mail kaks tuhat kaksteist"),
        ("Vastu võetud 25.9.2014. a otsusega", "septembril kahe tuhande neljateistkümnenda aasta otsusega"),
        ("Tule saali (Kompanii 3/5).", "Kompanii kolm viis"),
        ("Väärtus on 5 W / mK", "viis vatti meeter-kelvini kohta"),
        ("Ta jõi (v-o mõni lonks)", "võib-olla"),
        ("Tule minu 30. sünnipäeva pidu vaatama", "kolmekümnenda sünnipäeva pidu"),
        ("Asub 200 miili lääne pool", "kakssada miili lääne"),
        ("Asub 20. paralleelist põhja pool", "kahekümnendast paralleelist"),
        ("Ta töötab 5 päeval nädalas", "viiel päeval nädalas"),
        ("Sõja 3. päeval said nad teada", "kolmandal päeval"),
        ("Langes 16 ja 13 protsendi võrra", "kuueteistkümne ja kolmeteistkümne protsendi"),
        ("Tõusis 0,23 ja 0,27 protsendiga", "nulli koma kahekümne kolme ja nulli koma kahekümne seitsme protsendiga"),
        ("Vaja on 2 või enama inimese abi", "kahe või enama inimese"),
        ("See on kooskõlas § 1-ga", "paragrahv ühega"),
        ("Nii on kirjas (1 Sm 12,21)", "Esimene Saamueli kaksteist kakskümmend üks"),
        ("Uus 12″ puuteekraan", "kaksteist tolli puuteekraan"),
        ("Maal on valminud c. 1492", "umbes tuhat nelisada üheksakümmend kaks"),
        ("Kohtume kell 7.30 õ.", "seitse kolmkümmend õhtul"),
        ("Loeng on Küüni 5 ruumis 115", "Küüni viis ruumis sada viisteist"),
        ("Visited 17 times by many of the users", "seventeen times"),
        ("Pärast 1 kuud", "Pärast ühte kuud"),
        ("Parim 10 seas", "kümne seas"),
        ("Kasvas 540-lt 612-ni", "viiesaja neljakümnelt kuuesaja kaheteistkümneni"),
        ("2,5 mln-le inimesele", "Kahe koma viiele miljonile inimesele"),
    ],
)
def test_a_number_has_the_case_of_its_noun(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Sündis 2014. aastal", "kahe tuhande neljateistkümnendal aastal"),
        ("1941. aasta juunis", "Tuhande üheksasaja neljakümne esimese aasta juunis"),
        ("2023. aasta oli raske", "kahekümne kolmas aasta oli raske"),
        ("asutatud 1995. a.", "üheksakümne viiendal aastal."),
        ("1995. a mais", "üheksakümne viienda aasta mais"),
        ("90. aastate keskel", "Üheksakümnendate aastate"),
        ("14.-15. kohta jagab", "Neljateistkümnendat kuni viieteistkümnendat kohta"),
        ("18. ja 19. sajandil", "Kaheksateistkümnendal ja üheksateistkümnendal sajandil"),
        ("18. saj lõpus", "Kaheksateistkümnenda sajandi lõpus"),
        ("Müük lõpeb 30.09!", "kolmekümnendal septembril!"),
        ("4. b klassi lapsed", "Neljanda B klassi"),
        ("Peeter I ajal", "Peeter esimese ajal"),
        ("Osa 12 Hooaeg 1", "Osa kaksteist Hooaeg üks"),
    ],
)
def test_ordinals_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("6. aastane poiss ja 4. aastane tüdruk", "Kuueaastane poiss ja nelja-aastane tüdruk"),
        ("4- ja 5-aastased", "Nelja- ja viieaastased"),
        ("Isa on 50ne", "viiekümnene"),
        ("ilma km-ta 100 €", "ilma käibemaksuta sada eurot"),
        ("Oodatakse 500 külalist", "viissada külalist"),
        ("30-päeva jooksul", "Kolmekümne päeva jooksul"),
        ("Vene tn. 6. (kolmas korrus)", "Vene tänav kuus."),
        ("Tel Avivi lennujaam", "Tel Avivi"),
        ("kella 7.00 kuni 19.00", "ella seitsmest kuni üheksateistkümneni"),
        ("Bensiin 1.689 eurot liiter", "üks koma kuussada kaheksakümmend üheksa eurot"),
        ("Kontol on 1.234,56 €", "tuhat kakssada kolmkümmend neli eurot ja viiskümmend kuus senti"),
        ("Jõudis 1/2-finaali", "poolfinaali"),
        ("We have 25 offices in 12 countries", "twenty-five offices in twelve"),
        ("Majutus alates €87/öö.", "alates kaheksakümne seitsmest eurost öö kohta"),
        ("30 miljoni krooni suurused võlad", "Kolmekümne miljoni krooni"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Paavst Johannes XXIII matusel", "Johannes kahekümne kolmanda matusel"),
        ("1. mai 2019 - 30. aprill 2020", "kuni kolmekümnes aprill"),
        ("Avame 2024 sügisel", "kahekümne neljanda aasta sügisel"),
        ("Ööbisime 3* hotellis", "kolmetärnihotellis"),
        ("Aeg: 05.03.2022-08.03.2022Koht: Tartu", "kaheksanda märtsini kaks tuhat kakskümmend kaks Koht"),
        ("Läbis raja ajaga 41.07", "nelikümmend üks minutit seitse sekundit"),
        ("Uksed suletakse 9.05", "suletakse üheksa null viis"),
        ("Näeme 17.30 pargis", "Näeme seitseteist kolmkümmend pargis"),
        ("1/2 kl piima ja 2 kl jahu", "Pool klaasi piima ja kaks klaasi jahu"),
        ("80 tk hinnaga 1,50 €", "Kaheksakümmend tükki hinnaga"),
        ("Peeti kinni 41 joobes juhti", "nelikümmend üks joobes juhti"),
        ("Võta 1 tbl ja 2 kaps", "üks tablett ja kaks kapslit"),
        ("Kapp 60x40xH180 cm", "nelikümmend korda kõrgus sada kaheksakümmend sentimeetrit"),
        ("Kingitus 3 ja 6 a lapsele", "kolme ja kuueaastasele lapsele"),
        ("Tulen 4-5 ajal", "nelja kuni viie ajal"),
        ("Kursusel on 2 vaba kohta", "kaks vaba kohta"),
        ("Kehtib kuni 08/2027", "kuni augustini kaks tuhat"),
        ("Vastuvõtt kab. 12", "kabinet kaksteist"),
        ("2/4 korrus", "Teine korrus neljast"),
        ("Aadress on 7a", "seitse a"),
        ("Kohtusime teisip kell 9", "teisipäeval kell üheksa"),
    ],
)
def test_short_forms_dates_and_times(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Avatud E–R alates 8.30", "esmaspäevast reedeni alates kaheksa kolmkümmend"),
        ("Hind alates 7.50 euroni", "alates seitsme koma"),
        ("Vastuvõtt E ja K 9–11", "esmaspäeval ja kolmapäeval üheksast üheteistkümneni"),
        ("Ole 19.00 kohal", "Ole üheksateist kohal"),
        ("Otsib 1250 inimest", "tuhat kakssada viiskümmend inimest"),
        ("nüüd 49 €, enne 65 €", "enne kuuskümmend viis eurot"),
        ("Otsin 6 mm puur ja 10 m toru", "kuue millimeetri puur ja kümne meetri toru"),
        ("Pirn E14 5 W", "viis vatti"),
        ("Väljas on +4 C", "pluss neli kraadi"),
        ("vanus 3–6 a, tasuta", "kolm kuni kuus aastat,"),
        ("Vend on 4 a noorem", "neli aastat noorem"),
        ("Odoo 14 ERP lahendus tootjal", "Odoo neliteist ERP"),
        ("Seaduse § 7 lõikes 3", "paragrahvi seitse lõikes kolm"),
        ("Tähtaeg on 5. mai 2021 a.", "viies mai kahe tuhande kahekümne esimene aasta."),
        ("Otsime C-kat juhti", "C-kategooria juhti"),
        ("Pese 2-3x päevas", "kaks kuni kolm korda päevas"),
        ("With more than 3,000 students in the city", "three thousand students"),
    ],
)
def test_units_prices_and_names(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tulime ka's ja kl'i", "Tulime ka's ja kl'i"),
        ("Helistas P. Kask", "Helistas P. Kask"),
        ("Avatud E–R 9–19, L 10–15", "laupäev kümnest viieteistkümneni"),
        ("Kohtume 1.7. ja 3.7.", "esimesel juulil ja kolmandal juulil"),
        ("Vaata punkt 3.7. all", "kolm punkt seitse"),
        ("Koerad x4", "neli korda"),
        ("Kott 20KG", "kakskümmend kilogrammi"),
        ("Kuni 2 kala/pere", "kaks kala pere kohta"),
        ("Kaart 4920 1234 5678 9012", "neli üheksa kaks null, üks kaks kolm neli"),
        ("Uksekood 482 915", "neli kaheksa kaks, üheksa üks viis"),
        ("Seaduse nr 4734 artiklile", "Seaduse number neli tuhat"),
        ("Jõuab 1 kuni 3 päeva jooksul", "ühe kuni kolme päeva jooksul"),
        ("Diameeter Ø20 cm", "kakskümmend sentimeetrit"),
        ("Kestab 1h30min", "üks tund kolmkümmend minutit"),
        ("Külma -15…-20 kraadi", "miinus viisteist kuni kakskümmend kraadi"),
        ("Müüa Audi A4 2014. a, diisel", "kahe tuhande neljateistkümnenda aasta, diisel"),
        ("Too poest 2 piima ja leiba", "kaks piima ja leiba"),
        ("Võit 3–2 lisaajal", "kolm kaks lisaajal"),
        ("Müüa puud, 40 l võrk", "neljakümne liitri võrk"),
        ('Müüa jalgratas 16", kasutatud', "kuusteist tolli, kasutatud"),
    ],
)
def test_kinds_of_short_text(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Praam läheb 11.40", "üksteist nelikümmend"),
        ("Saame kokku 17.30 Balti jaama ees", "seitseteist kolmkümmend Balti"),
        ("Võta lapsed 16.00 peale", "kuusteist peale"),
        ("Neljapäeval 8.10 vereproov", "kaheksa kümme vereproov"),
        ("Trenn T, N 17.30", "teisipäeval, neljapäeval seitseteist"),
        ("Enne 12 ei saa", "Enne kahtteist ei"),
        ("Enne 1. maid", "Enne esimest maid"),
        ("Vahe on üle 100 A. Sellistes tingimustes", "saja ampri."),
        ("Al. 18.00", "Alates kaheksateistkümnest"),
        ("Olen 3.–7. märtsini haiguslehel", "kolmandast kuni seitsmenda märtsini"),
        ("Pakkumine kehtib 28.02 kuni 15.03", "kahekümne kaheksandast veebruarist kuni viieteistkümnenda märtsini"),
        ("1. ja 2. jaan suletud", "Esimesel ja teisel jaanuaril"),
        ("24. dets on pood kinni", "Kahekümne neljandal detsembril on"),
        ("KT neljap.", "neljapäeval."),
        ("Esmasp. tuleb KT", "Esmaspäeval tuleb"),
        ("k.a. suvel", "Käesoleva aasta suvel"),
        ("Läksime ka suvel", "ka suvel"),
        ("5 km 24:15", "kakskümmend neli minutit viisteist sekundit"),
    ],
)
def test_hours_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Olen 35 a naine", "kolmekümne viie aastane naine"),
        ("Alla 7 a tasuta", "Alla seitsme aasta"),
        ("Laps 3 a 4 k", "kolm aastat neli kuud"),
        ("Õppisid 18a saamisel", "kaheksateistkümne aasta saamisel"),
        ("3. a. tudeng", "Kolmanda aasta tudeng"),
        ("Müüa 3t korter", "kolmetoaline korter"),
        ("XIX saj. talumaja", "sajandi talumaja"),
        ("18. saj II pool", "sajandi teine pool"),
        ("Puudusin 2 p", "kaks päeva"),
        ("Sain 18 p 20st", "kaheksateist punkti kahekümnest"),
        ("Üle 170-ne", "Üle saja seitsmekümne"),
        ("Päris 5te kassi", "viite kassi"),
        ("Oleme 4kesi", "neljakesi"),
        ("Müüa kutsikad, 3 isast ja 2 emast", "kolm isast ja kaks emast"),
        ("Alates 50 võrgust vedu tasuta", "Alates viiekümnest võrgust"),
        ("Toiduabi sai 142 leibkonda", "sada nelikümmend kaks leibkonda"),
        ("Teatas 65 draiverite ostmisest", "kuuekümne viie draiverite"),
        ("Kasutatud 2 suve", "kaks suve"),
        ("6 A. Ärmpalu", "Kuus A. Ärmpalu"),
        ("Lossi 3, III k", "kolmas korrus"),
        ("The coffee was stored from the 1800s", "eighteen hundreds"),
    ],
)
def test_ages_and_counted_things(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Leib 1.20, piim 0,95", "üks kakskümmend, piim üheksakümmend viis senti"),
        ("Munad 2,50 €/10 tk", "kümne tüki kohta"),
        ("Küttepuud 55 €/rm", "ruumimeetri kohta"),
        ("350 €/kuu + kom.", "pluss kommunaalkulud."),
        ("Kapp k 180 x l 80 x s 40 cm", "kõrgus sada kaheksakümmend korda laius"),
        ("Lahjenda 1:10 veega", "üks kümnele"),
        ("Tilgad 2 tilka 4x p", "neli korda päevas"),
        ("Suurus 38-40", "kolmkümmend kaheksa kuni nelikümmend"),
        ("Vähe kantud, s 36", "suurus kolmkümmend kuus"),
        ("12V aku", "voldi aku"),
        ("Uksekood 1234#", "neli trellid"),
        ("Õp lk 56, TV lk 12 h 5", "töövihik lehekülg kaksteist harjutus viis"),
        ("Matem. ül. 145", "Matemaatika ülesanne"),
        ("Helista 56 78 90 12 pärast lõunat", "viis kuus, seitse kaheksa"),
    ],
)
def test_prices_sizes_and_short_forms(reader, text, part):
    assert part in reader.read(text)
