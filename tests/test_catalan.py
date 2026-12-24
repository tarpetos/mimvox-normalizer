"""What people write in Catalan chats, adverts, notes and news."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("ca"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Hi havia 2.200 cadires", "dues mil dues-centes cadires"),
        ("Han vingut 21 homes i 21 dones", "vint-i-un homes i vint-i-una dones"),
        ("1 o 2 persones", "una o dues persones"),
        ("2 grans ciutats i 2 grans pobles", "dues grans ciutats i dos grans pobles"),
        ("Els 200 alumnes i les 200 alumnes", "dos-cents alumnes i les dues-centes alumnes"),
        ("2 programes, 2 viatges i 2 imatges", "dos programes, dos viatges i dues imatges"),
        ("2 diputats de 2 ciutats", "dos diputats de dues ciutats"),
        ("sala 21, número 1", "sala vint-i-u, número u"),
    ],
)
def test_the_number_goes_with_its_noun(reader, text, part):
    assert part.lower() in reader.read(text).lower()


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Vam quedar el 11 de juny", "l'onze de juny"),
        ("La memòria de 2018 presentada ahir", "de dos mil divuit presentada"),
        ("El 2021 ha pujat", "dos mil vint-i-u ha pujat"),
        ("Mor Rius (Reus, 1799 - Olot, 1889)", "mil set-cents noranta-nou - Olot"),
        ("creat 2023-04-11 20:26:35", "onze d'abril de dos mil vint-i-tres, vint i vint-i-sis"),
        ("va arribar a les 14.32", "catorze i trenta-dos"),
        ("La volta ràpida: 3:48.68", "tres minuts, quaranta-vuit coma seixanta-vuit segons"),
        ("Va durar 1 h 5 min 30 s", "Va durar una hora, cinc minuts i trenta segons"),
        ("Va perdre a terra batuda 6/4 i 6/2", "sis a quatre i sis a dos"),
        ("lloguer a 13 € / m2/mes", "tretze euros per metre quadrat al mes"),
        ("Vam pagar 15 euros i 20 cèntims", "quinze euros i vint cèntims"),
        ("Tel.93 412 34 56", "telèfon nou tres, quatre u dos, tres quatre"),
        ("El Porsche 911 i truca al 911", "nou-cents onze i truca al nou u u"),
        ("segles IX, X i XI", "novè, desè i onze"),
        ("la 2a fila, pis de 3 hab. i un poble de 300 hab.", "tres habitacions i un poble de tres-cents habitants"),
        ("hi ha 1 1/2 hores", "una hora i mitja"),
        ("Windows 7/8", "set barra vuit"),
        ("200,000 persones", "dues-centes mil persones"),
        ("Preu: 1'85 m", "un coma vuitanta-cinc metres"),
        ("més de 200 policies", "dos-cents policies"),
        ("i més de 250 han resultat ferides", "dues-centes cinquanta han"),
        ("3 medalles d'or i 1 de plata", "tres medalles d'or i una de plata"),
        ("Qingdao 206 Sea Apartment", "dos-cents sis Sea"),
        ("els articles 20 i 21 de la Llei", "vint i vint-i-u de la"),
        ("1 pot de mel i 1 nou client", "un pot de mel i un nou client"),
        ("els socis de 24pm surten a les 11pm", "vint-i-quatre pm surten a les onze de la nit"),
        ("Va nedar 8 hores i 58 minuts. Després va dormir", "cinquanta-vuit minuts. Després"),
        ("57-47 180 metres", "cinquanta-set a quaranta-set, cent vuitanta metres"),
        ("Pl Major nº1, 2º 4ª", "Plaça Major número u, segon quarta"),
        ("Dijous 9 de febrer, 20.00 h, al vestíbul", "vint hores, al"),
        ("inferior a 15,00 treballadors", "a quinze treballadors"),
        ("pot arribar als 10-12 cm", "als deu o dotze centímetres"),
        ("dentífric 5 en 1", "cinc en un"),
        ("Cotxe amb matrícula 4821 LKM", "quatre vuit dos u LKM"),
        ("un augment del 53'82%", "cinquanta-tres coma vuitanta-dos per cent"),
        ("Tensió 13/8", "tretze, vuit"),
        ("1 comp. cada 8 h, 1-0-1", "un comprimit cada vuit hores, u zero u"),
        ("La prof. de mates i el dir. del centre", "La professora de mates i el director del centre"),
        ("Examen de cat. dt. 14 a 4tB", "català dimarts catorze a quart B"),
        ("Ibuprofèn 600 mg c/8h", "mil·ligrams cada vuit hores"),
        ("tel.nr. 93 123 45 67", "número de telèfon nou tres"),
        ("Concert 15:30h\\ud83d a la plaça", "quinze i trenta\\ud83d"),
        ("Glucosa 95 mg/dl", "mil·ligrams per decilitre"),
        ("2 paq. de sucre", "dos paquets de sucre"),
        ("Està 100x boig", "cent vegades boig"),
        ("Art. 12.3 i apartat 4.b)", "Article dotze punt tres i apartat quatre b)"),
        ("xq no vens? pq plou", "Per què no vens? Perquè plou"),
    ],
)
def test_what_was_hard(reader, text, part):
    assert part.lower() in reader.read(text).lower()


@pytest.mark.parametrize(
    "text",
    [
        "No hi ha cap art. en venda",
        "Va marxar cap a l'est. Després va tornar",
        "Tinc set i son",
        "El meu ex. company de pis",
        "No sé quant. Demà ho diré",
        "És detenci\\u00f3 il·legal",
        "Una sala per l'alteració dels plànols",
        "Va durar poc",
        "La BBC i la UEFA",
        "Ens ho ha de dir. La Marta ho sap",
        "El Govern insta el ministre",
        "Escriu a info24@exemple.cat o mira https://exemple.cat/2024/12",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("L'alfabet té 8 vocals i 21 consonants", "vint-i-una consonants"),
        ("Per els altres 600 millons de persones", "sis-cents mili"),
        ("6.3. Increment de l'oferta", "Sis punt tres"),
        ("Fibra de 600 Mb i 2 línies", "sis-cents megabits"),
        ("El codi del portal és 4071#, no el donis", "coixinet"),
        ("Seguretat, cra. de Valldemossa", "carretera de Valldemossa"),
        ("Són 10'80 hectàrees sense pla", "deu coma vuitanta hectàrees"),
        ("ENTENÇA 157 3º 08029", "tercer"),
        ("Ona Blasco (Marconi XXI Terrassa)", "Marconi vint-i-u Terrassa"),
        ("Disputaran el XLI Trofeo Liceo", "el quaranta-unè Trofeo"),
    ],
)
def test_faults_of_the_last_check(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Div 12 em va perfecte", "Divendres dotze"),
        ("Ens veiem dij. 8 i dium. 11", "dijous vuit i diumenge onze"),
        ("La temporada 22/23", "temporada vint-i-dos vint-i-tres"),
        ("Avui 10 km en 49:50", "quaranta-nou minuts i cinquanta segons"),
        ("a la sala 2.4", "sala dos punt quatre"),
        ("fins al 3.5 i el 27.12 a les 10", "fins al tres de maig i el vint-i-set de desembre"),
        ("el 31.12: tancat", "trenta-u de desembre: tancat"),
        ("07 DE MAIG", "Set de maig"),
        ("Oct 9, dimecres", "Nou d'octubre"),
        ("Cargol de 800MM i 20M2", "vuit-cents mil·límetres i vint metres quadrats"),
        ("1200 U/min", "revolucions per minut"),
        ("2× cafè", "Dues vegades cafè"),
        ("targeta 4539 1488 0343 6467", "quatre cinc tres nou, u quatre vuit vuit"),
        ("Peça A-031710-4", "A zero tres u, set u zero, quatre"),
        ("612 345 678 612 345 679", "set vuit, sis u dos"),
        ("Proporció 2:1, partit a les 21:00", "a les vint-i-una"),
        ("entre 1 i 2 milions d'euros (MEUR)", "milions d'euros (MEUR)"),
    ],
)
def test_faults_of_real_texts(reader, text, part):
    assert part in reader.read(text)
