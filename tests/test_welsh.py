"""What people write in Welsh chats, adverts, notes and news."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("cy"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Mae hi'n 25 oed", "hi'n bump ar hugain oed"),
        ("bachgen 13 oed", "tair ar ddeg oed"),
        ("rhwng 14-15 oed", "pedair ar ddeg a phymtheg oed"),
        ("o'r tîm dan 18 i fyny", "dan ddeunaw i fyny"),
        ("ym 1860 ac yn 2002", "ym mil wyth cant chwe deg ac yn nwy fil a dau"),
        ("am fwy nag 20 mlynedd", "nag ugain mlynedd"),
        ("Agorodd 10 mlynedd yn ôl", "ddeng mlynedd yn ôl"),
        ("cant o 6kg", "o chwe chilogram"),
        ("Yn yr 11eg bennod", "yr unfed bennod ar ddeg"),
        ("yn y 16eg ganrif", "yn yr unfed ganrif ar bymtheg"),
        ("Dydd Mercher, 27 a 28 Awst", "y seithfed ar hugain a'r wythfed ar hugain o Awst"),
        ("O 26ain o fis Mai ymlaen", "O'r chweched ar hugain o fis Mai ymlaen"),
        ("Medi 2020 - Mawrth 2021", "dwy fil ac ugain i Fawrth dwy fil"),
        ("ar agor o 9.15 i 11.45 o ddydd Llun", "o chwarter wedi naw i chwarter i ddeuddeg o ddydd Llun"),
        ("nos Fercher 9 Tachwedd am 19.00 yn yr ysgol", "am saith o'r gloch yn yr ysgol"),
        ("Llun-Gwe 9yb-5yh", "Dydd Llun i ddydd Gwener naw o'r gloch y bore tan bump"),
        ("£1.50 yr un neu 4 am £5", "neu bedwar am bum punt"),
        ("costau o £905.44", "o naw cant a phum punt a phedwar deg pedair ceiniog"),
        ("£175 miliwn+ o fuddsoddiad", "miliwn o bunnoedd a mwy o fuddsoddiad"),
        ("20+ mlynedd o brofiad", "Ugain mlynedd a mwy o brofiad"),
        ("2½ awr", "Dwy awr a hanner"),
        ("ENNILL 1 o 3 gwobr", "un o dair gwobr"),
        ("Pob plentyn 2 a 3 oed", "dwy a thair oed"),
        ("Bws i Gaerdydd, CF10 3NS", "CF deg, tri NS"),
        ("ym mharagraff 5.10", "pump pwynt deg"),
        ("Cyhoeddwyd: 11 May 2018", "May eleventh, twenty eighteen"),
        ("Gwaith yn Marks & Spencer, bara & chaws", "Marks and Spencer, bara a chaws"),
        ("fideo 9:16", "naw i un deg chwech"),
        ("Cyfres 5 yn dechrau", "Cyfres pump yn dechrau"),
        ("Ar 1/2/24", "y cyntaf o Chwefror dwy fil dau ddeg pedwar"),
        ('teledu 32"', "tri deg dwy fodfedd"),
        ("Oed: 16+", "un ar bymtheg a mwy"),
        ("Pecyn 40 x 60mm, best for small photos", "forty by sixty millimetres"),
        ("Delivery takes 3-5 weeks to your address", "three to five weeks"),
        ("The shop opened in 1985 and is still open", "nineteen eighty-five"),
        ("Tickets cost £12.50 for adults", "twelve pounds fifty"),
        ("Please call us on 01970 623111 today", "zero one nine seven zero"),
        ("Gwelais i 40 First Dates neithiwr", "forty First Dates"),
        ("Fflat 3 ystafell yn y dref", "tair ystafell"),
        ("Te nos Sul, 2 gwrs am £9 neu 3 chwrs am £12", "dau gwrs am naw punt neu dri chwrs"),
        ("Bylb 60W a phlwg 230V 2-pin", "dau gant tri deg folt dau pin"),
        ("Dyfynnwch cyf. AB/2025/031", "cyfeirnod AB dwy fil dau ddeg pump sero tri un"),
        ("Parti Nain 07/06", "y seithfed o Fehefin"),
        ("Trip i'r traeth 17/6", "yr ail ar bymtheg o Fehefin"),
        (
            "bardd (g. 4 Mai 1901, m. 1980)",
            "ganwyd y pedwerydd o Fai mil naw cant ac un, bu farw mil naw cant wyth deg",
        ),
        ("potel 2 litr/2kg", "dau gilogram"),
        ("Aros ers 6.30 bore ddoe", "hanner awr wedi chwech"),
        ("Caws £8.50 y kg", "y cilogram"),
        ("ar Mawrth, 12", "Mawrth y deuddegfed"),
        ("2 gi a 8 cath", "ac wyth cath"),
        ("rhwng 2015-2016", "a dwy fil un deg chwech"),
        ("Ar agor rhwng 10-4", "rhwng deg a phedwar"),
        ("rhwng 2 am a 6 am", "dau o'r gloch y bore a chwech o'r gloch y bore"),
        ("rhwng 3-9 Mehefin", "rhwng y trydydd a'r nawfed o Fehefin"),
        ("ers 17 mlynedd", "dwy flynedd ar bymtheg"),
        ("ers 43 mlynedd", "pedwar deg tair blynedd"),
        ("tua 42 milltir", "phedwar deg dwy filltir"),
        ("Cod y larwm yw 3719", "tri saith un naw"),
        ("Salm 23.4", "dau ddeg tri, adnod pedwar"),
        ("Ffwrn 200C/180C", "dau gan gradd Celsius, cant wyth deg gradd Celsius"),
        ("Ar gau 3, 4 a 5 Ionawr", "y trydydd, y pedwerydd a'r pumed o Ionawr"),
        ("bonws +50 pwynt", "plws pum deg"),
        ("1½ kg o siwgr", "Un cilogram a hanner"),
        ("6 blasus", "Chwech blasus"),
        ("yn ystod 12 mis cyntaf y swydd", "deuddeg mis"),
        ("Codwyd y bont yn 1873", "ym mil wyth cant saith deg tri"),
        ("melinau'r 1600au", "mil chwe channoedd"),
        ("brwydrau'r 340au", "tri chant pedwardegau"),
        ("Prynais 4 moronen", "bedair moronen"),
        ("Safonau Gwe 1.0", "Safonau Gwe un pwynt sero"),
        ("y rhif yw 2,416 nid 2,406", "un deg chwech nid"),
        ("Ychwanegwch 3 llwyaid o fêl", "Ychwanegwch dair"),
        ("Olwyn 205/55 R16", "dau gant a phump pum deg pump"),
        ("ffeil tnd_40613", "pedwar sero chwech un tri"),
        ("DX 604213", "chwech sero pedwar dau un tri"),
        ("Canais i 3 gwaith", "dair gwaith"),
        ("Golch 12 gwaith", "deuddeg gwaith"),
        ("Bwrdd 6' x 3'", "chwe throedfedd wrth dair troedfedd"),
        ("Casglu heddiw, cyf. 60752", "cyfeirnod chwech sero saith pump dau"),
        ("Siawns 50/50 sydd", "pum deg pum deg"),
        ("Posted on 3 Tachwedd 2020 by", "y trydydd o Dachwedd dwy fil ac ugain"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "Dw i'n hy ac yn hapus",
        "Gwylio'r BBC ac UEFA",
        "yr ar6ein a'r mar6nat",
        "Ewch i www.bbc.co.uk/cymru",
        "#cwmni16 ar @s4c",
    ],
)
def test_what_stays(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("CHWEFROR 22 - 3.00PM - 5.00PM", "CHWEFROR yr ail ar hugain - tri o'r gloch y prynhawn tan bump"),
        ("Cyhoeddwyd: 17 Jul 2018", "yr ail ar bymtheg o Orffennaf dwy fil un deg wyth"),
        ("Jul 17, 2018", "Yr ail ar bymtheg o Orffennaf"),
        ("Y Gwir Anrh Alun Michael", "Y Gwir Anrhydeddus Alun Michael"),
        ("2 x 2.5l gwyn", "Dwywaith dau pwynt pump litr"),
        ("2 x 3 m", "Dau wrth dri metr"),
        ("Tud. 12", "Tudalen un deg dau"),
        ("Graddfa 1:50", "un i bum deg"),
        ("Am 1:50", "munud i ddau"),
        ("Pris £/kWh", "punnoedd y cilowat awr"),
        ("1500 rpm", "cylchdro y funud"),
        ("5 ng/ml", "nanogram y mililitr"),
        ("Cod y blwch allweddi 3906", "tri naw sero chwech"),
        ("O 1.7. ymlaen", "O'r cyntaf o Orffennaf ymlaen"),
        ("31.12: ar gau", "ar hugain o Ragfyr: ar gau"),
        ("LxBxH", "Hyd wrth led wrth uchder"),
        ("06/2027", "Mehefin dwy fil"),
        ("Wilson, WY 83014", "WY wyth tri sero un pedwar"),
        ("Finland8 Hydref, 2019", "Finland yr wythfed o Hydref"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
