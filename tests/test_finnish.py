"""Finnish: the case of a number, written endings, dates, and short forms of adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("fi"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Kurssi pidetään 25 päivässä", "kahdessakymmenessäviidessä päivässä"),
        ("Tulimme 14 maasta", "neljästätoista maasta"),
        ("Jäi 3 vuoden tauko", "kolmen vuoden"),
        ("Hinta nousi 7,5 prosenttiin", "seitsemään pilkku viiteen prosenttiin"),
        ("Jopa 3 neljästä vastasi", "kolme neljästä"),
        ("Talossa on 1 kissa ja 1 tulostin", "yksi kissa ja yksi tulostin"),
        ("Esitys koskee 6 perhettä", "kuutta perhettä"),
        ("Yli 200:aa autoa korjataan", "kahtasataa autoa"),
        ("Kokous siirtyi 15:een", "viiteentoista"),
        ("Vuoden 2010:n malli", "kahdentuhannenkymmenen malli"),
        ("Palaan 3 kk:n päästä", "kolmen kuukauden päästä"),
        ("Koko on 6 ja 9 mm.", "yhdeksän millimetriä."),
        ("Tarvitaan laastaria, teippiä mm.", "muun muassa."),
    ],
)
def test_case_of_a_number(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Haku päättyy 5.5. mennessä", "viidenteen toukokuuta mennessä"),
        ("Loma 24.12.–6.1.", "kahdennestakymmenennestäneljännestä joulukuuta kuudenteen tammikuuta."),
        ("Auki 1.9. alkaen", "ensimmäisestä syyskuuta alkaen"),
        ("Kausi 2019-20 loppui", "kaksituhattayhdeksäntoista viiva kaksituhattakaksikymmentä"),
        ("Suljettu la-su klo 10-12", "kello kymmenestä kahteentoista"),
        ("Tule ennen klo 9", "ennen kello yhdeksää"),
        ("Aika oli 1:45:30", "yksi tunti neljäkymmentäviisi minuuttia kolmekymmentä sekuntia"),
        ("Asuu 4. krs:ssa", "neljännessä kerroksessa"),
        ("Kaarle XII kaatui", "Kaarle kahdestoista"),
    ],
)
def test_dates_times_and_ordinals(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Myydään 2h+kk, 38 m2", "kaksi huonetta ja keittokomero, kolmekymmentäkahdeksan neliömetriä"),
        ("Vuokra 850 e/kk", "kahdeksansataaviisikymmentä euroa kuukaudessa"),
        ("Hinta 1.000,00 €", "Hinta tuhat euroa"),
        ("Voitto oli 3,2 M€", "kolme pilkku kaksi miljoonaa euroa"),
        ("Malli 1:43", "yksi suhde neljäänkymmeneenkolmeen"),
        ("Lista: TNS 1:221 000", "suhde kahteensataankahteenkymmeneenyhteentuhanteen"),
        ("Kotitie 21 A", "Kotitie kaksikymmentäyksi A"),
        ("Koira 4v", "neljä vuotta"),
        ("Peli päättyi 2-2-tasapeliin", "kaksi kaksi-tasapeliin"),
        ("Tuolla on 3-kerroksinen talo", "kolmikerroksinen"),
    ],
)
def test_adverts_and_notes(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize("text", ["Katso www.example.fi/a1 tai kirjoita info@example.fi.", "Koko S-XXL", "Se on alas."])
def test_what_stays(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Näyttely on auki 1.6-20.8", "ensimmäisestä kesäkuuta kahdenteenkymmenenteen elokuuta"),
        ("Auto rek. 03/2015, kats. 9/24", "maaliskuussa kaksituhattaviisitoista, katsastettu syyskuussa"),
        ("Bussi klo 7.40, perillä 8.05.", "perillä kahdeksan nolla viisi."),
        ("Portti sulkeutuu 9:00", "sulkeutuu kello yhdeksän"),
        ("Tilanne 1.3.2020 tilanteen mukaan", "ensimmäisen maaliskuuta kaksituhattakaksikymmentä tilanteen"),
        ("Varattu 9.6 asti", "yhdeksänteen kesäkuuta asti"),
        ("Synttärit 12. pvä", "kahdestoista päivä"),
        ("(1. Kor. 3: 5,7)", "ensimmäinen Korinttilaiskirje kolme viisi, seitsemän"),
        ("Pakkasta -8...-3 °C", "miinus kahdeksasta miinus kolmeen celsiusastetta"),
    ],
)
def test_other_shapes_of_dates_and_times(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Asiakasnro 77120", "Asiakasnumero seitsemän seitsemän yksi kaksi nolla"),
        ("Asia VN/88/2021", "VN kautta kahdeksankymmentäkahdeksan kautta kaksituhattakaksikymmentäyksi"),
        ("Näyttö on 4K", "neljä K"),
        ("Hinta 60k€", "kuusikymmentätuhatta euroa"),
        ("Video 720p", "seitsemänsataakaksikymmentä p"),
        ("Paksuus (mm): 3", "(millimetriä): kolme"),
        ("Vastaus on 12: kaksi", "kaksitoista: kaksi"),
        ("Tee 250g3,50 €", "kaksisataaviisikymmentä grammaa kolme euroa viisikymmentä senttiä"),
        ("Pussi 0,30 €", "Pussi kolmekymmentä senttiä"),
        ("Talossa on 40 asukkaan yhteisö", "neljänkymmenen asukkaan"),
        ("Etsin 25v miehelle työtä", "kaksikymmentäviisivuotiaalle miehelle"),
        ("Määrä kasvoi 10-kertaisiksi", "kymmenkertaisiksi"),
        ("Tj. Aho, lab. auki ark. 8-15", "Toimitusjohtaja Aho, laboratorio auki arkisin kahdeksasta viiteentoista"),
        ("Myydään 3 kplUusia tuoleja", "kolme kappaletta Uusia"),
    ],
)
def test_neighbours_of_faults(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize("text", ["Nike Air max", "Se maksoi min. verran.", "Kerro Hannalle ja Ollille."])
def test_words_like_short_forms(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Laatikko 20*35cm", "kaksikymmentä kertaa kolmekymmentäviisi senttimetriä"),
        ("Hinta nousi 1 % eilisestä", "nousi yhden prosentin"),
        ("Matkaa oli 3,5 mi kotiin", "kolme pilkku viisi mailia"),
        ("Varaosa 40217755", "neljä nolla kaksi, yksi seitsemän seitsemän, viisi viisi"),
        ("Kahvi maksaa 4,20 euroa", "neljä euroa kaksikymmentä senttiä"),
        ("Teho (3200-4500 kierrosta)", "kolmestatuhannestakahdestasadasta neljääntuhanteenviiteensataan"),
        ("Hyvä 6 mm poranterä", "kuuden millimetrin poranterä"),
        ("Lipuista 45 myytiin heti", "neljäkymmentäviisi myytiin"),
        ("Näin kävi talossa 7:ssäkin", "seitsemässäkin"),
        ("Noin 30 kadulle pysäköityä autoa", "kolmekymmentä kadulle"),
        ("Kuva 40 v vaimosta", "neljäkymmentävuotiaasta vaimosta"),
        ("Se seuraa lauseesta 2.4.", "kaksi piste neljä."),
        ("Lähetetty 11/25/2009 04:15:00", "viides marraskuuta kaksituhattayhdeksän neljä viisitoista"),
        ("Käynti 14/Feb/2018", "neljästoista helmikuuta kaksituhattakahdeksantoista"),
        ("Alkuaineen järjestysnumero 26 tähdellä", "kaksikymmentäkuusi"),
        ("Jäseniä on paljon, yli 20 000, ja lisää tulee", "yli kaksikymmentätuhatta,"),
        ("Lähtö on lauantaina klo 11.02. Kisassa ajetaan kovaa", "nolla kaksi. Kisassa"),
        ("Oon syntyny -89", "syntyny kahdeksankymmentäyhdeksän"),
        ("Koti, 3/6 krs, mh. 98 000 €", "kolmas kerros kuudesta, myyntihinta yhdeksänkymmentäkahdeksantuhatta"),
        ("Puhelinnumeroni on 456.", "neljä viisi kuusi."),
        ("Ne, jotka 1. tulivat ajoissa; 2. lähtivät", "yksi, tulivat ajoissa; kaksi, lähtivät"),
    ],
)
def test_last_faults(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tämä oli uutinen yht'äkkiä", "uutinen yht'äkkiä"),
        ("Paketti on noudettava ma mennessä", "maanantaihin mennessä"),
        ("Treenit ma, ke ja pe klo 18", "maanantaina, keskiviikkona ja perjantaina"),
        ("Tarjous on voimassa 31.12 asti", "kolmanteenkymmenenteenensimmäiseen joulukuuta asti"),
        ("Nähdään 31.12: juhlat", "kolmaskymmenesensimmäinen joulukuuta: juhlat"),
        ("Kirje tuli lokakuun 15 p:n jälkeen", "lokakuun viidennentoista päivän jälkeen"),
        ("Levy 18X300X800MM", "kahdeksantoista kertaa kolmesataa kertaa kahdeksansataa millimetriä"),
        ("Vuoden 2019 MM kisat", "MM kisat"),
        ("Rajoitus 2 kalaa/talous", "kaksi kalaa per talous"),
        ('Pyörä 16", käytetty', "kuusitoista tuumaa, käytetty"),
        ("Ohjuksen 300-400 kilometrin kantama", "kolmensadan–neljänsadan kilometrin kantama"),
        ("Hän teki 500. NHL-maalinsa", "viidennensadannen NHL-maalinsa"),
        ("Hänen sijoituksensa oli 19.", "oli yhdeksästoista."),
        ("Kirja, ISBN: 9789529415236Katso alta", "yhdeksän seitsemän kahdeksan, yhdeksän viisi kaksi"),
        ("Oliko häitä?..201", "häitä?..kaksisataayksi"),
        ("Kortti 4920 1234 5678 9012", "neljä yhdeksän kaksi nolla, yksi kaksi kolme neljä"),
    ],
)
def test_kinds_of_short_text(reader, text, part):
    assert part in reader.read(text)
