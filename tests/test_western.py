"""Faults of German, English, Spanish, Portuguese, Italian, French and Turkish, each with near cases that must stay."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader

READERS: dict[str, Reader] = {}


def said(code: str, text: str) -> str:
    if code not in READERS:
        READERS[code] = Reader(Language(code))
    return READERS[code].read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("de", "Nach §§ 12 bis 14 gilt das nicht.", "Nach Paragrafen zwölf bis vierzehn"),
        ("de", "Nach § 12 gilt das nicht.", "Nach Paragraf zwölf"),
        ("de", "Das 3.4-Update kommt.", "drei Punkt vier-Update"),
        ("de", "Ein 3.4-Liter-Motor läuft.", "drei Komma vier-Liter-Motor"),
        ("de", "Der Anteil liegt bei 0.35 heute.", "null Komma drei fünf"),
        ("de", "Wir nutzen Version 0.35 heute.", "Version null Punkt fünfunddreißig"),
        ("de", "Der Eintritt kostet 30,00 Euro.", "dreißig Euro."),
        ("de", "Der Eintritt kostet 30,50 Euro.", "dreißig Euro fünfzig."),
        ("de", "Am Ziel nach 41.17,205 im Rennen", "einundvierzig Minuten siebzehn Komma zwei null fünf Sekunden"),
        ("de", "Eintrag 23.4.18: neu", "April zweitausendachtzehn"),
        ("de", "Eintrag Version 23.4.18: neu", "dreiundzwanzig Punkt vier Punkt achtzehn"),
        ("de", "Laufzeit 03/2019-11/2021", "März zweitausendneunzehn bis November zweitausendeinundzwanzig"),
        ("de", "Um 1480/90 gebaut", "vierzehnhundertachtzig neunzig"),
        ("de", "Stand 3/17/2004", "März zweitausendvier"),
        ("de", "Zahl der Betten: 1", "Betten: eins"),
        ("de", "Skala (1-5) dazu", "(eins bis fünf)"),
        ("de", "Er spielt 1 gegen 1 im Training.", "eins gegen eins"),
        ("de", "Es sind 04 Gäste im Haus.", "sind vier Gäste"),
        ("de", "Die Vorwahl ist 0421.", "null vier zwei eins"),
        ("de", "Druckt 30 Seiten/min leise", "dreißig Seiten pro Minute"),
        ("de", "Sie zahlen USD 20 Millionen.", "zwanzig Millionen Dollar"),
        ("en", "They paid USD 35 million for it.", "thirty-five million dollars"),
        ("en", "They paid USD 35.", "thirty-five dollars"),
        ("en", "Resolution 1984-37 passed.", "nineteen eighty-four thirty-seven"),
        ("en", "The war of 1984-97 ended.", "nineteen eighty-four to ninety-seven"),
        ("en", "A 1080p screen", "ten eighty p"),
        ("en", "They sold 1080 of them.", "one thousand eighty of"),
        ("en", "A Boeing 737 landed.", "seven thirty-seven"),
        ("en", "We counted 737 people.", "seven hundred thirty-seven"),
        ("en", "My 401K grew.", "four oh one K"),
        ("en", "It got 402K views.", "four hundred two thousand"),
        ("en", "Open Tuesday 9.15 – 17.45 only", "nine fifteen to seventeen forty-five"),
        ("en", "Prices rose 9.15 – 17.45 only", "nine point one five to seventeen point four five"),
        ("en", "Use a 40A & 240V plug.", "forty amps"),
        ("en", "On 07 Aug we met.", "seventh of August"),
        ("en", "Rates rose 2.3pc last year.", "two point three percent"),
        ("en", "A 1/24th scale car", "one twenty-fourth"),
        ("en", "Over 25k+ reviews", "twenty-five thousand plus"),
        ("en", "He lives at 4152 Maple Street now.", "forty-one fifty-two Maple"),
        ("en", "We saw 4152 trees.", "four thousand one hundred fifty-two"),
        ("en", "Add 3 T olive oil.", "three tablespoons olive"),
        ("en", "The 3 T cells moved.", "three T cells"),
        ("en", "Cans 12.5 oz. x 24 here", "ounces times twenty-four"),
        ("en", "We saw 100s of birds.", "hundreds of"),
        ("en", "The screen has 1,920 x 1080 dots.", "one thousand nine hundred twenty by"),
        ("en", "Size 1.92 x 3 m", "one point nine two by"),
        ("en", "On Day 04 we left.", "Day four"),
        ("en", "Agent 007 left.", "zero zero seven"),
        ("es", "En Chile cuesta $14.990 con envío.", "catorce mil novecientos noventa pesos"),
        ("es", "En Miami cuesta $14.990 con envío.", "catorce mil novecientos noventa dólares"),
        ("es", "Chile exportó $14.990 en dólares.", "novecientos noventa dólares"),
        ("es", "Un giro de 180º en la pista", "ciento ochenta grados"),
        ("es", "El 90º aniversario del club", "nonagésimo aniversario"),
        ("es", "Deben USD 30.000 millones al banco.", "treinta mil millones de dólares"),
        ("es", "Deben EUR 30 al banco.", "treinta euros"),
        ("es", "El Nro 6 ganó.", "número seis"),
        ("es", "Un empate 1-1 en casa", "empate uno a uno"),
        ("es", "El distrito 22@ crece.", "veintidós arroba"),
        ("es", "Está a 42°08'15\" norte", "cuarenta y dos grados ocho minutos quince segundos"),
        ("es", "Una escala de 100:1", "cien a uno"),
        ("pt", "O ponto (1) fala disso.", "(um)"),
        ("pt", "Na segunda-feira (1) choveu.", "(primeir"),
        ("de", "Es kommen ~40 Leute.", "etwa vierzig"),
        ("de", "Stil ~ 40 Lieder", "~ vierzig"),
        ("pt", "Lemos (Gn 21.13) hoje.", "Gn vinte e um treze"),
        ("pt", "Pesa 21.13 hoje.", "ponto"),
        ("pt", "Um tubo de 2.1/2 polegadas", "dois e meio"),
        ("pt", "A 5º Copa do bairro", "quinta Copa"),
        ("pt", "O 5º Torneio do bairro", "quinto Torneio"),
        ("pt", "Perdeu por 0-2 em casa", "zero a dois"),
        ("pt", "Uma tela de 1.920 x 1.080 pontos", "mil novecentos e vinte por mil e oitenta"),
        ("pt", "Uma caixa de 25 x7,5 cm", "vinte e cinco por sete vírgula cinco"),
        ("it", "Vince in 11″27 a Roma.", "undici secondi e ventisette centesimi"),
        ("it", "Un colpo calibro .45 nel muro", "punto quarantacinque"),
        ("it", "Vale 0,45 in tutto.", "zero virgola quarantacinque"),
        ("it", "Farina gr 250", "grammi duecentocinquanta"),
        ("it", "Farina 250 gr 3 uova", "duecentocinquanta grammi"),
        ("it", "Chiuso dal 27/2 al 4/3 per ferie", "ventisette febbraio al quattro marzo"),
        ("it", "Riapre dal 9/3 in poi", "nove marzo"),
        ("it", "Prendi il 3/4 di essi", "tre quarti"),
        ("it", "Un vento di 60 mph", "sessanta miglia"),
        ("it", "Numero di bagni: 1", "bagni: uno"),
        ("it", "Il 1 maggio si riposa.", "primo maggio"),
        ("fr", "Le loyer est de 800 sek.", "huit cents couronnes suédoises"),
        ("fr", "Une charge de 47 kOhms", "quarante-sept kilohms"),
        ("fr", "Un broyeur de 150tph", "cent cinquante tonnes par heure"),
        ("fr", "Une note de 4 ⭐ ici", "quatre étoiles"),
        ("fr", "Une note de 1 ⭐ ici", "une étoile"),
        ("fr", "Durée de 2hrs environ", "deux heures"),
        ("fr", "Ouvert du 27/2 au 4/3 inclus", "vingt-sept février au quatre mars"),
        ("fr", "Un bruit de 60 db", "soixante décibels"),
        ("tr", "Sonuçlar (Tablo 3.12) burada.", "üç nokta on iki"),
        ("tr", "Oran (toplam 3.12) burada.", "üç"),
        ("tr", "Video 2.5K İzlenme aldı.", "beş bin İzlenme"),
        ("tr", "Tarih 3/17/2004 idi.", "on yedi Mart iki bin dört"),
    ],
)
def test_readings(code, text, part):
    assert part in said(code, text)


@pytest.mark.parametrize("code", ["de", "en", "es", "pt", "it", "fr"])
def test_colors_are_a_list(code):
    assert said(code, "RGB 12,140,200").count(",") == 2
