"""What people write in Hungarian chats, adverts, notes and news."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("hu"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Kérek 2-t a 3-asból meg 4-et a 6-osból", "kettőt a hármasból meg négyet a hatosból"),
        ("Osztható 5-tel, 6-tal, 8-cal és 20-szal", "öttel, hattal, nyolccal és hússzal"),
        ("Ketten voltunk, ők 3-an, a többiek 1000-en", "hárman, a többiek ezren"),
        ("Ez 2,5-szeres, az 1,5-szeres ár", "két és félszeres, az másfélszeres"),
        ("Az átlagom 4,75-ös, tavaly 3,8-as volt", "négy egész hetvenötös, tavaly három egész nyolcas"),
        ("Van 2 kutyám, 2 az 5-ből fekete", "Van két kutyám, kettő az ötből"),
        ("A ház 2012 nyarán épült, 2002 óta tervezték", "kétezer-tizenkettő nyarán épült, kétezer-kettő óta"),
        ("Nyitva május 1-jétől 15-ig", "május elsejétől tizenötödikéig"),
        ("Tábor: július 3-5-én", "július harmadika-ötödikén"),
        ("Ünnepek: december 6., 13. és 20.", "december hatodika, tizenharmadika és huszadika."),
        ("Akció: 2024.05.01-2024.05.31.", "május elsejétől kétezer-huszonnégy május harmincegyedikéig."),
        ("A 326/2013. (VIII. 30.) Korm. rendelet", "per kétezer-tizenhárom (augusztus harmincadika) kormányrendelet"),
        (
            "A 2012. évi CXCV. törvény 5. §-ának (2) bekezdése",
            "törvény ötödik paragrafusának második bekezdése",
        ),
        ("Fő u. 12. III. em. 5.", "Fő utca tizenkettő, harmadik emelet öt."),
        ("A 100. születésnapja volt", "századik születésnapja"),
        ("A XVIII-XIX. században", "tizennyolcadik-tizenkilencedik században"),
        ("Az 1. sz. melléklet a 19. sz. végéről", "egyes számú melléklet a tizenkilencedik század végéről"),
        ("Elfogták B. Zsoltot és V. Pétert", "B. Zsoltot és V. Pétert"),
        ("Tegnap 1/2 6-kor keltem, fél 2-re értem haza", "fél hatkor keltem, fél kettőre"),
        ("A földrengés 19.26 órakor volt", "tizenkilenc óra huszonhatkor"),
        ("Ügyfélfogadás: H: 8-12, Sze: 13-17:30", "hétfő: nyolctól tizenkettőig, szerda: tizenháromtól tizenhét óra"),
        ("A meccs 3:2 lett, a szett 25:18", "három-kettő lett, a szett huszonöt-tizennyolc"),
        ("Máté 7,7 szerint", "Máté hét hét szerint"),
        ("Albérlet 220e Ft/hó + rezsi", "kétszázhúszezer forint per hó plusz rezsi"),
        ("Ára 12.990,- Ft/db", "tizenkétezer-kilencszázkilencven forint per darab"),
        ("Az infláció 3,7%-ról 4,1%-ra nőtt", "három egész hét tized százalékról négy egész egy tized százalékra"),
        ("Ára m2-enként 450 €, 100 g-onként 2 $", "négyzetméterenként négyszázötven euró, száz grammonként két dollár"),
        ("A motor 150 LE és 320 Nm", "háromszázhúsz newtonméter"),
        ("Szia, h vagy? Holnap 5kor tali", "hogy vagy? Holnap ötkor"),
        ("Hívj: 06 30 123 4567", "nulla hat, harminc, egy kettő három, négy öt hat hét"),
        ("Leszállt a VC-25A", "VC huszonöt A"),
        ("A 133E busz, a 4-es-6-os villamos", "százharminchárom E busz, a négyes hatos"),
        ("Lakás 45. old., 5. o., ld. 12. o.", "ötödik osztály, lásd tizenkettedik oldal"),
        ("Este nézem a tv. Holnap gyere, ha tudsz", "nézem a tv. Holnap gyere, ha tudsz"),
        ("Az üzlet szept. 1 - okt. 15. között zárva", "szeptember elseje és október tizenötödike között"),
        ("Az asztal 80 cm x 120 cm", "nyolcvanszor százhúsz centiméter"),
        ("A 7B-ből 20-án jöttek, és 23-ig maradnak", "hét B-ből huszadikán jöttek, és huszonharmadikáig"),
        ("Lapméret:29,7 cm", "huszonkilenc egész hét tized centiméter"),
        ("Hívd a 06 30 555 1212-t, érd.: Kati", "egy kettő egy kettőt, érdeklődni: Kati"),
        ("Az 5. § (1). bek 3. pontja", "ötödik paragrafus első bekezdés harmadik pontja"),
        ("A május 12-i jegy", "május tizenkettedikei jegy"),
        ("1,85 magas vagyok", "Egy nyolcvanöt magas"),
        ("Ady u. 4. II/7.", "Ady utca négy, második emelet hét."),
        ("A versek Radnóti Miklós ford. szerint", "Radnóti Miklós fordítása szerint"),
        ("A 0:12-vel a vége előtt lőtt gól", "tizenkét másodperccel a vége előtt"),
        ("It is a 5-minute walk and we are open 24/7", "a five-minute walk and we are open twenty-four seven"),
        ("Fájl: kep_20230412_uj, v2.1", "kep_20230412_uj, v kettő pont egy"),
        ("https://pelda.hu/x?id=e4&view=abcd5e3a-e632", "https://pelda.hu/x?id=e4&view=abcd5e3a-e632"),
        ("Átlagosan 11.8 pontot dobott, lásd 4.2. fejezet", "nyolc tized pontot dobott, lásd négy pont kettes fejezet"),
        ("Áruk 86. 000 Ft, a 917K és 25K követő", "nyolcvanhatezer forint, a kilencszáztizenhét K és huszonötezer"),
        ("A tagok 88%- a és 5-en, 2en", "nyolcvannyolc százaléka és öten, ketten"),
        ("Süsd 35-40 p.-ig, 120/70 Hgmm", "harmincöt-negyven percig, százhúsz per hetven higanymilliméter"),
        ("Az 1. vh. után, a 20. sz. 2. felében", "első világháború után, a huszadik század második felében"),
        ("Bérlet 160e+rezsi, 2 v. 3 fő", "százhatvanezer plusz rezsi, két vagy három fő"),
        ("Fordulat: 3000 ford./perc, 10A-es", "háromezer fordulat per perc, tíz amperes"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Méretre igazítás +2 500.", "plusz kétezer-ötszáz"),
        ("A víz 32 Fahrenheit fokon fagy meg", "harminckét Fahrenheit fokon"),
        (
            "Tábor: 07.05-10., 07.12-17., mindkettőben",
            "július ötödikétől tizedikéig, július tizenkettedikétől tizenhetedikéig, mind",
        ),
        ("Napozó testtej SPF 50 150 ml", "ötven, százötven milliliter"),
        ("Várakozás: H-P 8-17, Szo 8-12.", "szombat nyolctól tizenkettőig"),
        ("2 HB ceruza, 1 körző", "Két HB ceruza"),
        ("Az ú.n. dobos-tető", "úgynevezett dobos-tető"),
        ("5. töltse ki az adatait", "Öt. Töltse ki"),
        ("A legutóbbi, 2020.évi jelentés", "kétezer-huszadik évi jelentés"),
        ("Hétfőtől péntekig 8: 00 között", "nyolc óra között"),
        ("Szombat-vasárnap szabadnap", "Szombat-vasárnap szabadnap"),
        ("Kollégium, 2 fő/szoba.", "két fő per szoba"),
        ("2017. július. 19. 22:00", "július tizenkilencedike, huszonkét óra"),
        ("Memória, 512 GB SSD", "ötszáztizenkét gigabájt SSD"),
    ],
)
def test_faults_of_the_last_check(reader, text, part):
    assert part in reader.read(text)


def test_a_number_of_sixteen_figures(reader):
    assert "ezerbillió" in reader.read("Összesen 1000000000000000 Ft.").lower()
    assert reader.read("HTTPS://WWW.FACEBOOK.COM/SET=A.1137020169651619.1073741834")


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("A kb'os és a db'nak", "A kb'os és a db'nak"),
        ("Nyitva Szo és V 11-15", "tizenegytől tizenötig"),
        ("Érvényes: 12.27-12.31.", "december huszonhetedikétől december harmincegyedikéig"),
        ("Találkozunk 12.28. este", "december huszonnyolcadik"),
        ("Kávé x4", "négyszer"),
        ("A lap 300X800MM", "háromszázszor nyolcszáz milliméter"),
        ("A 10 MM-HEZ doboz", "tíz MM-HEZ"),
        ("A motor 3000 U/min", "háromezer fordulat per perc"),
        ("Kell 2 cs. vaníliás cukor", "két csomag vaníliás cukor"),
        ("Maximum 5 kg/vásárló", "öt kilogramm per vásárló"),
        ("Csomag, kód 738 204", "hét három nyolc, kettő nulla négy"),
        (
            "A Bíróság 42.K.27.963/2019/7. számú végzése",
            "huszonhétezer-kilencszázhatvanhárom per kétezer-tizenkilenc per hetes",
        ),
        ("Kb. 1,5 óra lesz", "másfél óra lesz"),
        ("Hideg, -15…-20 fok", "mínusz tizenöt, mínusz húsz fok"),
        ('Gyerekbicikli 16", használt', "tizenhat colos, használt"),
        ('I have a 15" screen and the laptop', 'fifteen" screen'),
        ("Az I. o., a II. o. áru", "első osztály, a második osztály áru"),
    ],
)
def test_kinds_of_short_text(reader, text, part):
    assert part in reader.read(text)
