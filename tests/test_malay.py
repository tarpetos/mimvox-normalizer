"""What Malaysians write: chat, web pages, prices and dates, and what must stay as it is."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("ms"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("tunggu depan 7E", "depan Seven E"),
        ("Kelas 7E menang", "tujuh E menang"),
        ("no baru dia 019-876 5432", "Nombor baru dia kosong satu sembilan, lapan tujuh enam"),
        ("Ini invois no. INV-2025-0042", "invois nombor INV dua ribu dua puluh lima, kosong kosong empat dua"),
        ("boleh datang x?", "boleh datang tak?"),
        ("Baca doa (3 X sehari)", "(tiga kali sehari)"),
        ("Laptop terpakai, kondisi 8/10", "lapan daripada sepuluh"),
        ("Rujukan 73004518 sudah tutup", "tujuh tiga kosong kosong, empat lima satu lapan"),
        ("Lori terbalik di KM 312 lebuh raya", "di kilometer tiga satu dua lebuh raya"),
        ("Dia melihat2 dan menari2", "melihat-lihat dan menari-nari"),
        ("Menteri2 dan berita2", "Menteri-menteri dan berita-berita"),
        ("Harga rm 30/40 sahaja", "tiga puluh, empat puluh ringgit"),
        ("RM5/3 keping", "Lima ringgit untuk tiga keping"),
        ("dr. Aminah dtg dr Johor", "Doktor Aminah datang dari Johor"),
        ("2/3 hari lagi", "Dua, tiga hari"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("IPOH, 7 Mac 2021 – 4 lelaki ditahan", "dua puluh satu – empat lelaki"),
        ("Dikemas kini 7 Mac 2021 8:15 PM", "dua puluh satu, lapan lima belas malam"),
        ("Dikemas kini June 4, 2010", "empat Jun dua ribu sepuluh"),
        ("Yuran bulan 4/2019 dan kes 4/2019", "April dua ribu sembilan belas dan kes empat per dua ribu"),
        ("bernilai AS$40 juta", "empat puluh juta dolar Amerika"),
        ("| $ 2.5 Juta |", "dua perpuluhan lima juta dolar"),
        ("kaunter 24-jam", "dua puluh empat jam"),
        ("lelaki itu m4ngsa s3ks", "mangsa seks"),
        ("selama3bulan", "tiga bulan"),
        ("Rupa²nya ala² Korea", "Rupa-rupanya ala-ala Korea"),
        ("seluas 9,000 km2", "sembilan ribu kilometer persegi"),
        ("RAM 6GB/128GB", "enam gigabait, seratus dua puluh lapan gigabait"),
        ("Tel: 019-2223333/012-4445555", "tiga tiga tiga tiga, kosong satu dua"),
        ("Jalan Pasar 50480 Kuala Lumpur", "lima kosong empat lapan kosong Kuala"),
        ("Langkah V : Penutup", "Langkah lima"),
    ],
)
def test_web_pages(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "Sungai Skrang di Sarawak",
        "Malcolm X dan Generasi Z",
        "Dia kata no. Saya pun pergi",
        "Tel Aviv dan Jen Psaki",
        "BBC, GST dan SMK",
        "Saiz S, M, L dan XL",
        "Lihat #merdeka60 oleh @ali_123",
        "Muat turun borang_2020.pdf di contoh.com.my/2020",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("6 ways to cook rice", "Six ways to cook rice"),
        ("Friday, June 4, 2010", "Friday, June fourth, twenty ten"),
        ("The 12th meeting is on 3 March 2018", "The twelfth meeting is on three March twenty eighteen"),
        ("Updated on 11/25/2013 09:05:00 AM", "November twenty-fifth, twenty thirteen nine oh five AM"),
        ("Rooms from RM85.50 with 15% off", "eighty-five point five zero ringgit with fifteen percent"),
        ("lagu of the 80s yang sedap", "lapan puluhan"),
        ("Surah An-Nur, ayat 35", "ayat tiga puluh lima"),
        ("Pejabat IT buka pukul 9", "pukul sembilan"),
    ],
)
def test_english_lines_have_english_numbers(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("aku xsedar pun, xpnh tgk", "aku tak sedar pun, tak pernah tengok"),
        ("tlg bgtaukan kwnnya", "olong beritahukan kawannya"),
        ("xray dan xbox", "xray dan xbox"),
        ("abah Sy tdo lagi", "abah saya tidur lagi"),
        ("no brp rumah dia", "Nombor berapa rumah"),
        ("dia tercari2 bab2 lama, Bab2", "tercari-cari bab-bab lama, Bab dua"),
        ("Resepi2Raya", "Resepi-resepi Raya"),
        ("hehe3 lawaknya", "Hehehe lawaknya"),
        ("lagi3 dia", "Lagi-lagi-lagi dia"),
        ("Oppo 7X murah, basuh 2X sehari", "tujuh X murah, basuh dua kali sehari"),
        ("300 orang x RM9", "ratus orang darab sembilan ringgit"),
        ("sehingga $ / £ 250", "dua ratus lima puluh dolar atau paun"),
        ("Rp 2,7 trilion", "Dua perpuluhan tujuh trilion rupiah"),
        ("Selasa - Khamis, Feb - Apr", "Selasa hingga Khamis, Februari hingga April"),
        ("IPOH, Okt 9 : Seramai", "sembilan Oktober : Seramai"),
        ("SSD 256GB", "dua ratus lima puluh enam gigabait"),
        ("varian BA.2.75", "BA titik dua titik tujuh puluh lima"),
        ("wanita dibvnuh", "dibunuh"),
    ],
)
def test_chat_and_names(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tambang R300-400ribu", "tiga ratus hingga empat ratus ribu rupiah"),
        (
            "rugi AS2.35 bilion dan US7 juta",
            "dua perpuluhan tiga lima bilion dolar Amerika dan tujuh juta dolar Amerika",
        ),
        ("Rim R16 dan tayar R17", "R enam belas dan tayar R tujuh belas"),
        ("umur 30/40/50 pun sama", "tiga puluh, empat puluh, lima puluh pun"),
        ("dalam 30/40 orang datang, 7/8 hari lagi", "tiga puluh, empat puluh orang datang, tujuh, lapan hari"),
        ("markah 30/40", "tiga puluh daripada empat puluh"),
        ("RUPANYA2 DIA BAWA KAWAN2 KE KLIA2", "RUPA-RUPANYA DIA BAWA KAWAN-KAWAN KE KLIA dua"),
        ("Dikemas kini. 2 weeks ago", "Two weeks ago"),
        ("dail *124# dulu", "bintang satu dua empat pagar"),
        ("Talian Heal 15555 dibuka", "satu lima lima lima lima dibuka"),
        ("bas bertolak 7.20", "tujuh dua puluh"),
        ("tamat 21-17, 15-21, 21-12", "lima belas dua puluh satu, dua puluh satu dua belas"),
        ("pada 7 / 3 / 2021", "tujuh Mac dua ribu dua puluh satu"),
        ("untung 2x% sahaja", "dua puluhan peratus"),
        ("iPhone 13 256gb", "dua ratus lima puluh enam gigabait"),
    ],
)
def test_codes_scores_and_choices(reader, text, part):
    assert part in reader.read(text)


def test_a_long_line_is_read_in_a_moment(reader):
    assert "satu" in reader.read("1 kg-a.b " * 5000)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("54K tanda suka", "Lima puluh empat ribu tanda suka"),
        ("dari 10 pagi sehingga 10 malam", "dari sepuluh pagi sehingga sepuluh malam"),
        ("Daftar keluar sebelum 12:00", "Daftar keluar sebelum pukul dua belas"),
        ("Thu Jul 07 2022", "Thursday July seventh, twenty twenty-two"),
        ("Posted on Monday, 19 August 2019", "Posted on Monday, nineteenth August twenty nineteen"),
        ("Bateri x4", "Bateri kali empat"),
        ("2× lebih laju", "Dua kali lebih laju"),
        ("3000 pusingan/min", "Tiga ribu pusingan seminit"),
        ("100 KM/J, 100GM", "Seratus kilometer sejam, seratus gram"),
        (
            "Kad 4400 1234 5678 9012",
            "Kad empat empat kosong kosong, satu dua tiga empat, lima enam tujuh lapan, sembilan kosong satu dua",
        ),
        ("Tarikh 27.12", "Tarikh dua puluh tujuh Disember"),
        ("31.12: cuti", "Tiga puluh satu Disember: cuti"),
        ("Malaysia menang 3:2", "Malaysia menang tiga dua"),
        ("Isn, Rab, Jum 8 mlm", "Isnin, Rabu, Jumaat lapan malam"),
        ("-5-10 darjah", "Negatif lima hingga sepuluh darjah"),
        ("1 sudu b. gula, 2 sudu t. garam", "Satu sudu besar gula, dua sudu teh garam"),
    ],
)
def test_faults_of_the_test_of_all_languages(reader, text, part):
    assert part in reader.read(text)
