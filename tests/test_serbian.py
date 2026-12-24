"""What people write in Serbian chats, adverts and notes, in Cyrillic and in Latin letters."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("sr"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Дете од 1 године", "од једне године"),
        ("Vidi 21 osobu", "dvadeset jednu osobu"),
        ("u 21 gradu", "dvadeset jednom gradu"),
        ("Имамо 3 деце и 12 внука", "троје деце и дванаест внука"),
        ("Haos je sa 2 dece", "dvoje dece"),
        ("Иде у 5 разред", "у пети разред"),
        ("živi na 4 spratu", "na četvrtom spratu"),
        ("на 23. редовној седници", "на двадесет трећој редовној седници"),
        ("u 2. ligi", "u drugoj ligi"),
        ("са 3. генерацијом", "са трећом генерацијом"),
        ("Radimo 1. i 2. septembra", "prvog i drugog septembra"),
        ("У 2015. Србија је победила", "У две хиљаде петнаестој Србија"),
        ("od 1999. i 2022, Vi", "hiljadu devetsto devedeset devete i dve hiljade dvadeset druge, Vi"),
        ("Бомбе су падале 1999.", "деведесет девете."),
        ("u periodu 2014-2019. godine", "četrnaeste do dve hiljade devetnaeste godine"),
        ("пре 2000 година", "пре две хиљаде година"),
        ("Mira Lukić (1957 - 2023)", "hiljadu devetsto pedeset sedme do dve hiljade dvadeset treće"),
        ("trudna je u 8. mesecu", "u osmom mesecu"),
        ("Taj 28-godišnji mladić", "dvadesetosmogodišnji"),
        ("на 2-месечном одмору", "двомесечном"),
        ("ima 10ak ljudi", "desetak ljudi"),
        ("као 80-их година", "осамдесетих година"),
        ("Papa Jovan Pavle II", "Pavle Drugi"),
        ("за време Александра I", "Александра Првог"),
        ("Елизабета II је умрла", "Елизабета Друга"),
        ("Danas VIII-2 ide na izlet", "osmo dva"),
        ("под бр. 5", "под бројем пет"),
        ("na str. 21", "na strani dvadeset jedan"),
        ("Zove se tzv. bela kuga", "takozvana bela"),
        ("Црква Св. Петке", "Свете Петке"),
        ("Cena je 1500,- din", "hiljadu petsto dinara"),
        ("od 9:15h", "devet časova i petnaest minuta"),
        ("ma nmg veceras, vrv sutra", "ne mogu veceras, verovatno sutra"),
        ("Zovi 911 odmah", "devet jedan jedan"),
        ("beba od 2-6 meseci", "od dva do šest meseci"),
        ("за 2-6 недеља", "две до шест недеља"),
        ("Стигла је 3. на циљ", "Стигла је трећа на циљ"),
        ("Данас је 24.12. и пада снег", "двадесет четврти децембар и"),
        ("Rođen je 24.12.1990. u Šapcu", "dvadeset četvrtog decembra"),
        ("Pon, sre i pet radimo", "Ponedeljak, sreda i petak"),
        ("Плата 1.200 КМ, пут 200 КМ", "двеста километара"),
        ("Osuđen je M.P. (34) na 2 godine", "M.P. (trideset četiri) na dve godine"),
        ("reg. do 05/2025", "do maja dve hiljade dvadeset pete"),
        ("rate 12x2.500 din", "dvanaest puta dve hiljade petsto dinara"),
        ("radi 24/7", "dvadeset četiri sedam"),
        ("диоптрија -2,25", "минус два зарез двадесет пет"),
        ("пласман у 1/4 финала", "у четвртфинала"),
        ("после 4 1/2 године", "четири и по године"),
        ("The best of 25 songs for you", "twenty-five songs"),
        ("Резултат 3:48.68 на 1500 м", "три минута и четрдесет осам зарез шездесет осам секунди"),
        ("Čuli smo 7 puta. Imam ih 5. Danas nema", "pet. Danas"),
        ("Боравак 2 ноћи", "две ноћи"),
        ("Ljudi, 5 min i stižem", "pet minuta i stižem"),
        ("Брзина је 5 Мб/с код нас", "пет мегабита у секунди"),
        ("Objavljeno: maj-03-2022", "treći maj dve hiljade dvadeset druge"),
        ("Вреди 3,2 милијарде евра", "три зарез две милијарде"),
        ("Dugačko je 3,2 metra", "tri zarez dva metra"),
        ("Почетак је од 22х.", "од двадесет два часа"),
        ("Пијем од 3х дневно", "три пута"),
        ("crkva Sv. Vladike Nikolaja", "crkva Svetog Vladike"),
        ("за време султана Османа II", "Османа Другог"),
        ("Kralj Ahmed I je umro", "Ahmed Prvi je"),
        ("ПОБЕДНИК 4. ПУТ НА ЧЕЛУ", "четврти ПУТ"),
        ("види одл. 7 на крају", "одломак седам"),
        ("Druga knjiga Mojsijeva 20:13 kaže", "Mojsijeva dvadeset, trinaest"),
        ("Izbori u Hrvatskoj 2020", "dve hiljade dvadesete"),
        ("Kurs traje od 15. Do 17. marta", "od petnaestog Do sedamnaestog marta"),
        ("Prodajem Stojadina 101, 1985. godište", "sto jedan, hiljadu devetsto osamdeset peto"),
        ("Објава града Чачка14.06.2021. ДАЉЕ", "Чачка четрнаестог јуна две хиљаде двадесет прве"),
        ("Soba je uska-4m sa 5m", "četiri metra sa pet metara"),
        ("Радим од 20h до 06h", "од двадесет до шест часова"),
        ("U petak, 9. oktobara, je slava", "devetog oktobara"),
        ("Писма (1452 и 1467, године)", "педесет друге и хиљаду четиристо шездесет седме године"),
        ("Добили смо резултатом 3.0 синоћ", "резултатом три нула"),
        ("Prvak u sezoni 2017-2018. je pao", "dve hiljade sedamnaesta, osamnaesta"),
        ("Ђаци 3.-6. разреда", "од трећег до шестог разреда"),
        ("Radnici od 2-5. grupe", "od druge do pete grupe"),
        ("Piše u 2. Kor. 4:8-10", "Drugoj Korinćanima četiri, osam do deset"),
        ("Sub Nov 14, 2009 7:20 pm", "četrnaesti novembar dve hiljade devete, sedam i dvadeset popodne"),
        ("Видимо се у 8pm", "осам поподне"),
        ("Ово је моја 1ст песма", "прва песма"),
        ("STVARNO?!!!!!11", "STVARNO?!!!!!"),
        ("On je No.1 kod nas", "broj jedan"),
        ("Radi 24/7. I leti je gužva", "sedam. I leti"),
        ("Гости 12. Фестивала вина на 7. Сајму", "дванаестог Фестивала вина на седмом Сајму"),
        ("Radimo 3, 4 i 5.12. do kasno", "trećeg, četvrtog i petog decembra"),
        ("Odmor od 10-17.8. na moru", "od desetog do sedamnaestog avgusta"),
        ("Купљен 5.марта.2017. у граду", "петог марта две хиљаде седамнаесте у"),
        ("U XVIII i XIX v. bilo je ratova", "osamnaestom i devetnaestom veku"),
        ("Око 300. г. пре н. е.", "тристоте године пре нове ере"),
        ("Идем у 5. раз. код куће", "у петом разреду"),
        ("Rođen u 2. pol. 17. veka", "u drugoj polovini sedamnaestog veka"),
        ("Рачун за окт. 2023.", "за октобар две хиљаде двадесет треће"),
        ("U dec. idemo na more", "U decembru idemo"),
        ("Тел.бр. 011/2345-678", "Телефон број нула један један"),
        ("Dostava rad. danima i sub.", "radnim danima"),
        ("Сер. бр. 5512", "Серијски број"),
        ("Stan 40 m2, CG, lift", "centralno grejanje"),
        ("Kontrolni iz mat. i srp. jezika", "iz matematike i srpskog jezika"),
        ("Kiria 200e mes. plus struja", "dvesta evra mesečno"),
        ("Cena 45.000e nije mala", "četrdeset pet hiljada evra"),
        ("Dodaj 1 kes. vanile", "jednu kesicu vanile"),
        ("Vreme 41:20 na 10 km", "četrdeset jedan minut i dvadeset sekundi"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Преузмите Samsung Galaxy app за 5 евра", "Преузмите Samsung Galaxy app за пет евра"),
        ("Кутија од 5 kg", "Кутија од пет килограма"),
        ("Kutija od 5 кг je teška", "Kutija od pet kilograma je teška"),
        ("Има 5 комада\nIma 5 komada", "Има пет комада\nIma pet komada"),
        ("BIĆE 21 GOST", "BIĆE dvadeset jedan GOST"),
        ("20 љубимаца, 30 људи", "Двадесет љубимаца, тридесет људи"),
        ("Na 9 njiva", "Na devet njiva"),
    ],
)
def test_the_words_have_the_letters_of_the_text(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    "text",
    [
        "Vi ste rekli da su BBC i UEFA u pravu.",
        "Пет пријатеља иде на море.",
        "Čekaj sat, ne mogu sam. Hvala i pozdrav svima.",
        "Nalog je dat. Rekao je nam. Živim za rad. Posle sve prođe.",
        "Prodajem stan u CG, blizu mora.",
        "Волим мед. посебно багремов. То је факт.",
        "Pogledaj https://primer.rs/2024/12 ili piši na ana24@primer.rs",
    ],
)
def test_ordinary_words_and_links_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize("latin", [False, True])
@pytest.mark.parametrize(
    ("number", "said", "in_latin"),
    [
        ("11", "једанаест", "jedanaest"),
        ("40", "четрдесет", "četrdeset"),
        ("101", "сто један", "sto jedan"),
        ("300", "триста", "trista"),
        ("1.000", "хиљаду", "hiljadu"),
        ("2.000", "две хиљаде", "dve hiljade"),
        ("22.000", "двадесет две хиљаде", "dvadeset dve hiljade"),
        ("3.000.000.000", "три милијарде", "tri milijarde"),
    ],
)
def test_counts(reader, number, said, in_latin, latin):
    if latin:
        assert reader.read(f"Ima ih {number} ovde") == f"Ima ih {in_latin} ovde"
    else:
        assert reader.read(f"Има их {number} овде") == f"Има их {said} овде"


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Процесор архитектуре x86.", "Процесор архитектуре x осамдесет шест."),
        (
            "Картица 1234 5678 9012 3456.",
            "Картица један два три четири, пет шест седам осам, девет нула један два, три четири пет шест.",
        ),
        ("Акција до 31.12: месо.", "Акција до тридесет првог децембра: месо."),
        ("Видимо се 27.12 у 18h.", "Видимо се двадесет седмог децембра у осамнаест часова."),
        ("Треба платити до 25.", "Треба платити до двадесет петог."),
        ("Рок је до 15. Хвала.", "Рок је до петнаестог. Хвала."),
        ("Изгубили су (0-2) код куће.", "Изгубили су (нула два) код куће."),
        ("Уторак - петак, 11h – 21h", "Од уторка до петка, једанаест до двадесет један час"),
        ("Радимо пон-суб.", "Радимо од понедељка до суботе."),
        ("Узети 1/2 увече.", "Узети пола увече."),
        ("Мрежа 220V, 60HZ.", "Мрежа двеста двадесет волта, шездесет херца."),
        ("Мин. ширина 3 cm.", "Минимална ширина три центиметра."),
    ],
)
def test_notes_tables_and_adverts(reader, text, said):
    assert reader.read(text) == said
