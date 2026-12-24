"""What people write in Maltese chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("mt"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Għandi 3 itfal u 2 klieb", "tlitt itfal u żewġ klieb"),
        ("Kien hemm 105 persuni u 112-il tifel", "mija u ħames persuni u mija u tnax-il tifel"),
        ("Kien hemm 1,500 persuna", "elf u ħames mitt persuna"),
        ("19 mietu u 40 weġġgħu", "Dsatax mietu u erbgħin weġġgħu"),
        ("ghandi 12 il ktieb", "tnax-il ktieb"),
        ("Għandna 1 flat vojt", "Għandna flat wieħed vojt"),
        ("2 klijenti, Sodda 1", "Żewġ klijenti, Sodda waħda"),
        ("Kamra tas-sodda 1", "tas-sodda wieħed"),
    ],
)
def test_form_before_a_noun(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Twieled fl-2014", "fl-elfejn u erbatax"),
        ("Bejn it-3 u l-5 ta' Lulju", "Bejn it-tlieta u l-ħamsa ta' Lulju"),
        ("Il-5 darba", "Il-ħames darba"),
        ("Il-5 persuni", "Il-ħames persuni"),
        ("L-4 ħbieb", "L-erbat ħbieb"),
        ("iltqajna fl 2018", "fl-elfejn u tmintax"),
        ("Dar ta '60,000 ewro", "ta' sittin elf ewro"),
        ("Inqasmu f'3 gruppi u f'10", "fi tliet gruppi u f'għaxra"),
        ("Papa Benedittu XVI", "Benedittu s-Sittax"),
        ("għal 16-il sena", "għal sittax-il sena"),
        ("Kellem l-Avv. Mifsud", "l-Avukat Mifsud"),
    ],
)
def test_article_goes_with_the_number(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Ejja fis-2", "fis-sagħtejn"),
        ("Nibdew fis-1:30", "fis-siegħa u nofs"),
        ("Il-quddiesa fis-19:30", "fis-sebgħa u nofs ta' filgħaxija"),
        ("Bejn 9:00-12:00", "Bejn id-disgħa u t-tnax"),
        ("fl-1500m ġera 3:48.68", "tliet minuti u tmienja u erbgħin punt tmienja u sittin sekondi"),
        ("It-Tlieta 5/3", "ħamsa ta' Marzu"),
        ("għaddew 6 xhur", "sitt xhur"),
    ],
)
def test_hours_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Swiet €2m", "żewġ miljuni ewro"),
        ("kważi 1.500 ewro", "elf u ħames mitt ewro"),
        ("3 x €4.50 = €13.50", "Tlieta għal erba' ewro u ħamsin ċenteżmu ugwali għal"),
        ("Karta 0123456M", "żero wieħed tnejn, tlieta erbgħa ħamsa sitta M"),
        ("Direttiva 2004/23/KE", "elfejn u erbgħa, tlieta u għoxrin, KE"),
        ("L-Artikolu 14(2)", "erbatax (tnejn)"),
        ("iPhone 13 128GB", "tlettax, mija u tmienja u għoxrin gigabyte"),
        ("Ara 1 Kor 13:4", "l-Ewwel Korintin tlettax, erbgħa"),
        ("4.33 out of 5 stars from 9 reviews", "Four point three three out of five stars from nine"),
    ],
)
def test_money_codes_and_english(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Ġiet it-2 fil-100m", "it-tieni fil-mitt metru"),
        ("Hu wasal it-3 minn 50", "it-tielet minn"),
        ("Ixtri 2 u ħu t-3 b'xejn", "ħu t-tielet b'xejn"),
        ("Il-festa ssir fit-3 Ħadd ta' Lulju", "fit-tielet Ħadd"),
        ("Bejn it-3 u l-5", "it-tlieta u l-ħamsa"),
        ("Mis-2 sal-5 ta' Mejju", "Mit-tnejn sal-ħamsa ta' Mejju"),
        ("Fl-1 ta 'Lulju, 1958", "Fl-ewwel ta' Lulju elf disa' mija u tmienja u ħamsin"),
        ("Rapport 09-2021", "Rapport Settembru elfejn u wieħed u għoxrin"),
        ("Miftuħ 9:00-13:00 u 16:00-19:00", "sas-siegħa ta' wara nofsinhar u mill-erbgħa sas-sebgħa ta' filgħaxija"),
        ("Fit-13:27:18", "sebgħa u għoxrin u tmintax-il sekonda"),
        ("Miftuħ 1-2 pm", "mis-siegħa sas-sagħtejn ta' wara nofsinhar"),
        ("Issa 2 ta' filgħodu", "is-sagħtejn ta' filgħodu"),
        ("Damna 2 sigħat u nofs", "sagħtejn u nofs"),
        ("Il-baħar 10m bil-mixi", "għaxar minuti bil-mixi"),
        ("Pixxina 20m twila", "għoxrin metru"),
        ("Dar 3 kmamar", "Dar tliet kmamar"),
        ("Mar 3 darbiet", "Mar tliet darbiet"),
        ("Hija 15-il km bogħod", "ħmistax-il kilometru"),
        ("Hemm 15 minuti", "ħmistax-il minuta"),
    ],
)
def test_places_dates_and_lengths(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Tenda 2/4 Persuna", "tnejn jew erba' Persuna"),
        ("Tazza u 1/4 zokkor", "kwart zokkor"),
        ("Pinnola 1 filgħodu, 1 filgħaxija", "waħda filgħaxija"),
        ("2 x kmamar kbar", "Żewġ kmamar"),
        ("3 X'għandek tara", "X'għandek"),
        ("Sufan 95 ċm x 120 ċm", "ċentimetru b'mija u għoxrin ċentimetru"),
        ("L-azzar 304L", "tliet mija u erbgħa L"),
        ("Spanja rebħet l-EURO 2012", "Euro elfejn u tnax"),
        ("Jiswa EURO 20", "għoxrin ewro"),
        ("Minn Grupp C jgħaddu", "Grupp C jgħaddu"),
        ("Ġwanni 14,1-4", "erbatax, wieħed sa erbgħa"),
        ("Televixin 3D u 5G", "three D u five G"),
        ("Il-binarju 8 tagħna", "tmienja tagħna"),
    ],
)
def test_goods_names_and_letters(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Bed & breakfast, 8 min drive to the beach", "Bed and breakfast, eight minute drive to the beach"),
        ("The kitchen was built in the 1980s", "The kitchen was built in the nineteen eighties"),
        ("Call us on 2144 5566", "Call us on two one four four, five five six six"),
        ("See u at 7pm, I have 2 tickets", "See u at seven PM, I have two tickets"),
        ("Nixtieq 2 tickets għall-concert please", "Nixtieq żewġ tickets għall-concert please"),
        ("Dokument (Working Document, 72) tal-Knisja", "Dokument (Working Document, tnejn u sebgħin) tal-Knisja"),
    ],
)
def test_english_lines(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ('The kitchen has a 50" TV for your family', "fifty inch TV"),
        ("The impact of Covid-19 on the health service was huge", "Covid nineteen"),
        ("Niltaqgħu għal 1 u nofs, ok?", "is-siegħa u nofs"),
        ("Ħallejt għal 1 u nofs", "wieħed u nofs"),
        ("Seħħ għall-ħabta ta' 12.30", "it-tnax u nofs"),
        ("Studja kapitlu 4 u 5 sewwa", "erbgħa u ħamsa sewwa"),
        ("Dar 20m' il bogħod", "għoxrin metru 'il bogħod"),
        ("Studio33m2 modern", "Studio tlieta u tletin metru kwadru"),
        ("Miftuħ 24 / 7", "erbgħa u għoxrin fuq sebgħa"),
        ("Dr Maria Borg u Dr Mario Vella", "Dottoressa Maria Borg u Dottor Mario Vella"),
        ("Rebaħ il-premju. 2014 ART OSAKA", "Elfejn u erbatax ART"),
        ("Fuljett Nru 5, 250 kopja", "Numru ħamsa, mitejn u ħamsin kopja"),
        ("Bejgħu 5,250 kopja", "ħamest elef mitejn u ħamsin kopja"),
        ("Hemm 4 tfal", "erbat itfal"),
        ("Fl-Atti k1, v8 naqraw", "kapitlu wieħed, vers tmienja"),
        ("Qrib Hwy 45/84", "ħamsa u erbgħin, erbgħa u tmenin"),
    ],
)
def test_last_faults(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("(Ġożwè 1:8; Salm 1:1-3)", "Ġożwè wieħed, tmienja"),
        ("1 Slaten 8:28-30", "L-Ewwel Slaten tmienja, tmienja u għoxrin sa"),
        ('Daħħal "4" karburanti', '"erba\'" karburanti'),
        ("fattura Nru 0482 għal €354.00", "għal tliet mija u erbgħa u ħamsin ewro"),
        ("Checkin: Wara 12:00", "Wara t-tnax"),
        ("Irid $6 Triljun", "sitt triljun dollaru"),
        ("Ħu pillola 1 darbtejn", "pillola waħda"),
        ("qabel did-data: Ott 9.", "disgħa ta' Ottubru"),
        ("07 TA' MEJJU", "Sebgħa ta' Mejju"),
        ("studio 20M2 -WIFI", "għoxrin metru kwadru"),
        ("il-kg €3", "Il-kilogramm tliet"),
        ("Ġim 9, il-Ġim.", "Il-Ġimgħa disgħa, il-Ġimgħa"),
        ("L-istaġun 22/23", "tnejn u għoxrin, tlieta u għoxrin"),
        ("Illum 10 km f'49:50", "f'disgħa u erbgħin minuta u ħamsin sekonda"),
        ("31.12: magħluq", "Wieħed u tletin ta' Diċembru: magħluq"),
        ("fil-15/3 niltaqgħu", "Fil-ħmistax ta' Marzu"),
        ("x4 blalen", "Għal erbgħa blalen"),
        ("Ir-rotta X300", "rotta X tliet mija"),
        ("kam. 12, ap. 4", "amra tnax, appartament erbgħa"),
        ("kard 4539 1488 0343 6467", "erbgħa ħamsa tlieta disgħa, wieħed"),
        ("Valletta VLT 1117", "VLT wieħed wieħed wieħed sebgħa"),
        ("ZenFone Max Pro M2", "M tnejn"),
        ("A-031710-4", "sebgħa wieħed żero, erbgħa"),
        ("9912 3456 9912 3457", "ħamsa sitta, disgħa"),
        ("proporzjon 2:1, il-logħba fil-21:00", "fil-wieħed u għoxrin"),
    ],
)
def test_faults_of_real_texts(reader, text, part):
    assert part in reader.read(text)
