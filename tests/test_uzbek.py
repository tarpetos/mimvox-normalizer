"""What people write in Uzbek chats, adverts and notes, in Latin and in Cyrillic letters."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("uz"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Savatda 1 ta nok bor", "Savatda bitta nok"),
        ("Tog'am 40ga kirdi", "Tog'am qirqqa kirdi"),
        ("Narxi 50ga chiqdi", "ellikka chiqdi"),
        ("U 3-sinfda, akasi 2 kursda", "uchinchi sinfda, akasi ikkinchi kursda"),
        ("3-xonali uy, 25-yillik to'y", "ch xonali uy, yigirma besh yillik to'y"),
        ("5, 6 va 7-sinflar", "eshinchi, oltinchi va yettinchi sinflar"),
        ("kv. 15, 4-qavat", "vartira oʻn besh, toʻrtinchi qavat"),
        ("Bu bundan 1500 yil oldin bo'lgan", "ming besh yuz yil oldin"),
        ("U 1500 yilda tug'ilgan", "ming besh yuzinchi yilda"),
        ("Jangchi (1918—20) haqida", "(ming toʻqqiz yuz oʻn sakkizinchi – ming toʻqqiz yuz yigirmanchi yillar)"),
        ("Ayol, 1978 y.t.", "ming toʻqqiz yuz yetmish sakkizinchi yilda tugʻilgan"),
        ("Bugun 17 mayda, kecha 2 marta", "oʻn yettinchi mayda, kecha ikki marta"),
        ("Yig'ilish 12.05.2024da", "ikki ming yigirma to'rtinchi yil o'n ikkinchi mayda"),
        ("Soat 9-00 dan 18-00 gacha", "Soat toʻqqizdan oʻn sakkizgacha"),
        ("Hisob 3:1, vaqt 15:20", "uch-bir, vaqt oʻn besh yigirma"),
        ("Bo'yi 1,7 metr, eni 0,5 metr", "bir butun o'ndan yetti metr, eni yarim metr"),
        ("Yer 5 ga, U 20 ga kirdi", "Yer besh gektar, U yigirmaga kirdi"),
        ("Go'sht 90 ming so'm/kg", "kilogrammiga to'qson ming so'm"),
        ("45 min kutdim, 50 min so'm berdim", "irq besh daqiqa kutdim, ellik ming so'm"),
        ("XIX-XX asrlar va XL razmer", "oʻqqizinchi-yigirmanchi asrlar va XL razmer"),
        ("Sputnik V, I. Karimov", "Sputnik V, I. Karimov"),
        ("Tel: (90) 123-45-07", "toʻqson, yuz yigirma uch, qirq besh, nol yetti"),
        ("103 ga qo'ng'iroq qiling", "ir nol uchga qo'ng'iroq"),
        ("Bu odam arab. Yoz va qish. U keldi", "Bu odam arab. Yoz va qish. U keldi"),
        ("Karimov B. 45 yoshda, B. 45-46", "yoshda, bet qirq besh – qirq olti"),
        ("Harorat -10 dan +5 gacha", "Harorat minus oʻndan plyus beshgacha"),
        ("Qaynoq suv >50%", "ellik foizdan ortiq"),
        ("Non 6 500 so'm 1 donasi", "besh yuz so'm bir donasi"),
        ("1 bosqich tugadi, 4 bosqichida yutdi", "irinchi bosqich tugadi, toʻrtinchi bosqichida"),
        ("Loyiha 3 bosqichda amalga oshadi", "uch bosqichda"),
        ("Jami 5 bosqich bor", "besh bosqich"),
        ("2-5 o'rinlarni olishdi", "kkinchi-beshinchi o'rinlarni"),
        ("5 maktab o'quvchilari, 5 maktab qurildi", "eshinchi maktab o'quvchilari, besh maktab qurildi"),
        ("4 -usul, 1- qadam", "oʻrtinchi usul, birinchi qadam"),
        ("COVID 19 -bu kasallik", "oʻn toʻqqiz -bu"),
        ("Navoiy ko'chasi 7 uy, 3 xonadon", "yettinchi uy, uchinchi xonadon"),
        ("Bu ko'chada 7 uy qurildi", "yetti uy qurildi"),
        ("Qoidaning 14.2-bandi, 1.5 punkt", "oʻn toʻrt nuqta ikkinchi bandi, bir nuqta beshinchi punkt"),
        ("Kodeksning 97-1-moddasi", "toʻqson yetti – birinchi moddasi"),
        ("03-04/22-07-son xat", "ol uch – nol toʻrt, yigirma ikki – nol yettinchi son xat"),
        ("08:45 21.03.2020", "Soat sakkiz qirq besh, ikki ming yigirmanchi yil"),
        ("Reys 3 iyun kuni 17.40 da", "uchinchi iyun kuni oʻn yetti qirqda"),
        ("Kurs 11 034,25 so'm", "o'n bir ming o'ttiz to'rt so'm yigirma besh tiyin"),
        ("RUB 12.50, USD 12.50", "butun yuzdan ellik rubl, oʻn ikki dollar ellik sent"),
        ("№ 27 shartnoma", "igirma yettinchi raqamli shartnoma"),
        ("Interleykin II, Aleksandr II", "Interleykin ikki, Aleksandr ikkinchi"),
        ("V Osiyo o'yinlari, Van I Pekinda", "eshinchi Osiyo o'yinlari, Van I Pekinda"),
        ("(2014/15) mavsumsiz", "(ikki ming oʻn toʻrt – ikki ming oʻn besh)"),
        ("VEKA W 70.2 profili", "W yetmish nuqta ikki profili"),
        ("GOST 5781-2012", "besh ming yetti yuz sakson bir – ikki ming oʻn ikki"),
        ("Yer 900 sqft, Shim. Afrika", "toʻqqiz yuz kvadrat fut, Shimoliy Afrika"),
        ("78' Norchayev", "etmish sakkizinchi daqiqa Norchayev"),
        ("Китобнинг 2 -қисми, 4-7 ўринлар", "иккинчи қисми, тўртинчи-еттинчи ўринлар"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize("mark", list("'’‘ʻ`´"))
def test_every_apostrophe_stays_in_its_word(reader, mark):
    text = f"5 so{mark}m, 3-o{mark}rin, bog{mark}, 10-o{mark}quvchi"
    assert reader.read(text) == f"Besh so{mark}m, uchinchi o{mark}rin, bog{mark}, o{mark}ninchi o{mark}quvchi"


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Мактаб 1-сентябрда, соат 8:30 да очилади", "Мактаб биринчи сентябрда, соат саккиз яримда очилади"),
        ("10 га ер, 40 ц/га ҳосил", "Ўн гектар ер, гектаридан қирқ центнер ҳосил"),
        ("ХХI аср, 14 июль, 4 та йўл", "Йигирма биринчи аср, ўн тўртинчи июль, тўртта йўл"),
        ("Galaxy S9 янги, нархи 300 $", "Galaxy S тўққиз янги, нархи уч юз доллар"),
        ("Тошкент ш., 5-уй ва ҳ.к.", "Тошкент шаҳри, бешинчи уй ва ҳоказо."),
        ("Просмотров: 174, 2-sinf", "Просмотров: сто семьдесят четыре, ikkinchi sinf"),
        ("Yangi video March 5, 2021", "Yangi video March fifth, twenty twenty-one"),
    ],
)
def test_each_text_in_its_own_letters(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("dars du-chor-juma 15:00-16:30", "dars dushanba, chorshanba, juma oʻn beshdan oʻn olti oʻttizgacha"),
        ("Shan. 10:00 dan", "Shanba soat oʻndan"),
        ("+22+27 daraja", "Plyus yigirma ikki plyus yigirma yetti daraja"),
        ("va -1-2 daraja sovuqda", "va minus bir-ikki daraja sovuqda"),
        ("4061/71 markali", "Toʻrt ming oltmish bir, yetmish bir markali"),
        ("3-, 4- va 5-mashqlar", "Uchinchi, toʻrtinchi va beshinchi mashqlar"),
        ("Ibroniylarga 9,13 da", "Ibroniylarga, toʻqqizinchi bob oʻn uchinchi oyatda"),
        ("Ariza 27.12 gacha qabul qilinadi", "Ariza yigirma yettinchi dekabrgacha qabul qilinadi"),
        ("31.12: bayram", "Oʻttiz birinchi dekabr: bayram"),
        ("Batareya x4", "Batareya toʻrt karra"),
        ("2x tezroq", "Ikki karra tezroq"),
        ("Quvvati 800VT, uzunligi 800MM", "Quvvati sakkiz yuz vatt, uzunligi sakkiz yuz millimetr"),
        ("1 osh q. shakar, 2 ch.q. tuz", "Bir osh qoshiq shakar, ikki choy qoshiq tuz"),
        ("Pochta indeksi 100010", "Pochta indeksi yuz, nol oʻn"),
        ("Masshtab 1:50 000", "Masshtab birga ellik ming"),
        ("16 GB/512 GB", "Oʻn olti gigabayt/besh yuz oʻn ikki gigabayt"),
    ],
)
def test_faults_of_the_test_of_all_languages(reader, text, said):
    assert reader.read(text) == said
