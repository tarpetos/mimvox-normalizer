"""What people write in Filipino chats, adverts, news and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("tl"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Dumating ang 7 na bisita", "Dumating ang pitong bisita"),
        ("Dumating ang 6 na bisita", "Dumating ang anim na bisita"),
        ("Umalis ang 31 pulis", "Umalis ang tatlumpu't isang pulis"),
        ("Umabot sa 37 na ang nasagip", "Umabot sa thirty-seven na ang nasagip"),
        ("Pinatay ang 2 sa 5 suspek", "Pinatay ang dalawa sa limang suspek"),
        ("Sa loob ng 6, 9 o 12 buwan", "Sa loob ng anim, siyam o labindalawang buwan"),
        ("Lumikas ang 12,345 pamilya", "Lumikas ang labindalawang libo tatlong daan at apatnapu't limang pamilya"),
        ("May 3 subjects at 3 aso", "May three subjects at tatlong aso"),
        ("Isang 10-taong gulang na bata", "Isang sampung taong gulang na bata"),
        ("Wala pang 5 tao", "Wala pang limang tao"),
        ("Tig-5 piso ang isa", "Tig-limang piso ang isa"),
        ("Utang ko ay 50 mil", "Utang ko ay singkuwenta mil"),
    ],
)
def test_the_linker_and_the_language_of_a_number_follow_the_noun(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("May 21 estudyante rito", "May dalawampu't isang estudyante rito"),
        ("Sa May 21 ang exam", "Sa May twenty-one ang exam"),
        ("Noong ika-8 at 9 ng Agosto", "Noong ikawalo at ikasiyam ng Agosto"),
        ("Ganap na ika-7:30 ng umaga", "Ganap na ikapito at kalahati ng umaga"),
        ("Sale sa 15/07/2024", "Sale sa July fifteen, twenty twenty-four"),
        ("Pasok ay 7:30 n.u. sa Lunes", "Pasok ay alas siyete y medya ng umaga sa Lunes"),
        ("Pasok: 8:00-5:00, Mon-Fri", "Pasok: eight to five, Monday to Friday"),
        ("Dumating ng 4 p.m. Umalis agad.", "Dumating ng four PM. Umalis agad."),
        ("Promo sa 11.11 lang", "Promo sa eleven eleven lang"),
    ],
)
def test_dates_and_hours(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("P5 milyong multa", "Limang milyong pisong multa"),
        ("P0.60 sentimo ang bawas", "Sixty sentimo ang bawas"),
        ("Ayuda na P200, 000 ngayon", "Ayuda na two hundred thousand pesos ngayon"),
        ("Palitan: P56.35:$1", "Palitan: fifty-six pesos and thirty-five centavos to one dollar"),
        ("Batay sa R.A. No. 10175", "Batay sa R.A. Number one zero one seven five"),
        ("Nasa 5/F, 123 Mabini St., Malate", "Nasa fifth floor, one twenty-three Mabini Street, Malate"),
        ("Grade 7 na si ate", "Grade seven na si ate"),
        ("Hakbang 3: pindutin", "Hakbang tatlo: pindutin"),
        ("Type O+ kailangan", "Type O positive kailangan"),
        ("Taas ko 5'4\"", "Taas ko five four"),
        ("iPhone 13 128GB", "iPhone thirteen one hundred twenty-eight gigabytes"),
        ("Pro Max 256gb", "Pro Max two hundred fifty-six gigabytes"),
        ("txt mo q pag andun k na", "Text mo ako pag andun ka na"),
        ("Si DB at si TY", "Si DB at si TY"),
        ("5 PATAY SA BANGGAAN", "Lima PATAY SA BANGGAAN"),
        ("Posted by Ana on June 3", "Posted by Ana on June third"),
    ],
)
def test_money_places_and_short_forms(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        # A linker only where the number counts the next word.
        ("Alam mo ang got 2 believe", "Alam mo ang got two believe"),
        ("Ang dating Star Circle Quest 2 runner up", "Ang dating Star Circle Quest two runner up"),
        ("Sa EDSA 3 bus ang nagbanggaan", "Sa EDSA tatlong bus ang nagbanggaan"),
        ("Bahagi 2 laban sa buhok", "Bahagi dalawa laban sa buhok"),
        ("5 na kaming magkakasama", "Lima na kaming magkakasama"),
        ("FOR SALE: Honda Click 125, 2021 model", "FOR SALE: Honda Click one twenty-five, twenty twenty-one model"),
        # Hours without a word for them.
        ("Anong oras? 6:30 pm ba o 7 na?", "Anong oras? Six thirty PM ba o alas siyete na?"),
        ("Nagising ako ng 4am, nakatulog ulit ng 6.", "Nagising ako ng four AM, nakatulog ulit ng alas sais."),
        ("Bumili siya ng 3 kasi mura.", "Bumili siya ng tatlo kasi mura."),
        ("Umuwi ng 3 beses", "Umuwi ng tatlong beses"),
        ("Kunin bago mag-5 ng hapon", "Kunin bago mag-alas singko ng hapon"),
        ("Mag-10 na ng gabi.", "Mag-aalas diyes na ng gabi."),
        # Codes, and particles that look like units.
        ("Password sa gate 2468", "Password sa gate two four six eight"),
        ("Password ko ay pangalan ng 100 aso", "Password ko ay pangalan ng isang daang aso"),
        ("Flight namin 5J 562", "Flight namin five J five six two"),
        ("Utang mo na 350 ha, gcash mo na", "Utang mo na three hundred fifty ha, gcash mo na"),
        ("Nasunog ang 350 ha sa Tarlac", "Nasunog ang three hundred fifty hectares sa Tarlac"),
        # A number said twice.
        ("Sa loob ng anim (6) na buwan", "Sa loob ng anim na buwan"),
        ("Labing limang (15) araw", "Labing limang araw"),
        ("Dalawang (3) araw", "Dalawang (tatlo) araw"),
        ("Walang trabaho sa July 9 at 10", "Walang trabaho sa July nine at ten"),
        ("May 2 anak sa Hunyo 5 at 7 anak", "May dalawang anak sa Hunyo singko at pitong anak"),
        ("Ref, 7 cu ft", "Ref, seven cubic feet"),
        ("Kaso ng C0VID-19", "Kaso ng COVID nineteen"),
        ("Swagger <3", "Swagger"),
        ("#1stimemom na ako", "#1stimemom na ako"),
        ("Mula 0-6months", "Mula zero to six months"),
        ("Sabi ng Dios (3:1).", "Sabi ng Dios (kabanata tatlo, talata isa)."),
    ],
)
def test_what_a_number_counts(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Mag-aalas 12 na", "Mag-aalas dose na"),
        (
            "Gen 2:1-2.9.10-13,15",
            "Genesis kabanata dalawa, talata isa hanggang dalawa, siyam, sampu hanggang labintatlo, labinlima",
        ),
        ("17 Maghihintay ako kay Yahweh", "Labimpito Maghihintay ako kay Yahweh"),
        ("Face mask 3 in 1 asul", "Face mask three in one asul"),
        ("Sa DWBL 1242khz", "Sa DWBL twelve forty-two kilohertz"),
        ("Malapit na siyang mag-19 years old", "Malapit na siyang mag-nineteen years old"),
        ("P8,500 per sqm", "Eight thousand five hundred pesos per square meter"),
        ("May bitamina B 12 pondo", "May bitamina B twelve pondo"),
        ("Petsa: 12.27", "Petsa: December twenty-seven"),
        ("31.12: sarado", "December thirty-one: sarado"),
        ("Mon, Wed, Fri 8pm", "Monday, Wednesday, Friday eight PM"),
        ("Lun-Biy 9am", "Lunes hanggang Biyernes nine AM"),
        ("Baterya x4", "Baterya times four"),
        ("100KM/H, 100GM", "One hundred kilometers per hour, one hundred grams"),
        (
            "Card 4400 1234 5678 9012",
            "Card four four zero zero, one two three four, five six seven eight, nine zero one two",
        ),
        ("4023 Biñan, Laguna", "Four zero two three Biñan, Laguna"),
        ("Nanalo 3:2", "Nanalo three two"),
        ("Mapa 1:50,000", "Mapa one is to fifty thousand"),
    ],
)
def test_faults_of_the_test_of_all_languages(reader, text, said):
    assert reader.read(text) == said
