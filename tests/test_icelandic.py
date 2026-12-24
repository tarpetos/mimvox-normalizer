"""What people write in Icelandic chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("is"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Ég hitti 2 vini og 3 frænkur", "Ég hitti tvo vini og þrjár frænkur"),
        ("Hún fór með 4 hestum", "Hún fór með fjórum hestum"),
        ("Hann er 23 ára", "Hann er tuttugu og þriggja ára"),
        ("Barnið er 21 árs", "Barnið er tuttugu og eins árs"),
        ("Þetta er 3 daga ferð", "Þetta er þriggja daga ferð"),
        ("Við biðum í 3 daga", "Við biðum í þrjá daga"),
        ("Rúta með 2 svefnherbergjum", "Rúta með tveimur svefnherbergjum"),
        ("Einn af 4", "Einn af fjórum"),
        ("Tapið nam 3 m.kr. í fyrra", "Tapið nam þremur milljónum króna í fyrra"),
        ("Tapið var 2 milljarðar", "Tapið var tveir milljarðar"),
    ],
)
def test_case_and_gender(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Mætum laugardaginn 2. maí", "laugardaginn annan maí"),
        ("Gildir til 22. maí", "til tuttugasta og annars maí"),
        ("Í dag er 3. maí", "er þriðji maí"),
        ("Lið í 2. deild", "annarri deild"),
        ("Hús frá 20. öld", "tuttugustu öld"),
        ("Nemendur í 4., 6. og 7. bekk", "fjórða, sjötta og sjöunda bekk"),
        ("sbr. 2. mgr. 31. gr. laga nr. 19/1991", "aðra málsgrein þrítugustu og fyrstu greinar"),
        ("Kristján 9. og Margrét II", "Kristján níundi og Margrét önnur"),
        ("Það var í okt. sl.", "í október síðastliðnum"),
        ("Á sl. vori og sl. viku", "síðastliðna viku"),
    ],
)
def test_ordinals_and_dates(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Íbúð til leigu, 3ja herb., 85 fm", "þriggja herbergja"),
        ("Fáðu 15% afslátt", "fimmtán prósenta afslátt"),
        ("Verðið hækkaði um 15%", "um fimmtán prósent"),
        ("Verð 4.990 kr. stk.", "fjögur þúsund níu hundruð og níutíu krónur stykkið"),
        ("Verð með vsk. og án vsk.", "með virðisaukaskatti og án virðisaukaskatts"),
        ("Hljóp 10 km hlaup á 52:10 mín.", "tíu kílómetra hlaup á fimmtíu og tveimur mínútum og tíu sekúndum"),
        ("Leikurinn fór 2-1 fyrir KR", "tvö eitt"),
        ("Opið 9-17 alla daga", "níu til sautján"),
        ("Setjið 1 1/2 tsk salt", "eina og hálfa teskeið"),
        ("Sími 581 2345", "fimm átta einn, tveir þrír fjórir fimm"),
        ("Hringdu strax í 112!", "einn einn tveir!"),
        ("Miðasala er í 3 vikur, 2x í viku", "tvisvar í viku"),
        ("Frá 18. nóv. 1954", "átjánda nóvember nítján hundruð fimmtíu og fjögur"),
        ("Pósturinn er í 105 Reykjavík", "hundrað og fimm Reykjavík"),
        ("Komdu á fim. 6/4 kl 20", "fimmtudag sjötta apríl klukkan tuttugu"),
        ("Hann skrifaði o.s.frv. og fór", "og svo framvegis og fór"),
        ("Ég spurði e-n um e-ð", "einhvern um eitthvað"),
        ("BBC og UEFA segja það", "BBC og UEFA segja það"),
        ("Bókin er mín. Þín er þar.", "Bókin er mín. Þín er þar."),
        ("Annað er á www.dæmi.is/2020", "www.dæmi.is/2020"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Hittumst á lau kvöld", "Hittumst á laugardagskvöld"),
        ("Færist til fim. 6. júní", "Færist til fimmtudagsins sjötta júní"),
        ("Vaktir frá mán til fös", "Vaktir frá mánudegi til föstudags"),
        ("Opið mán-fös 8-16.30", "Opið mánudaga til föstudaga átta til sextán þrjátíu"),
        ("Leiga 12.000 kr. á mán", "Leiga tólf þúsund krónur á mánuði"),
        ("Hann fór á mið og veiddi", "Hann fór á mið og veiddi"),
        ("Lokað 23.12-3.1.", "Lokað tuttugasta og þriðja desember til þriðja janúar"),
        ("Borð f. 4 á fös", "Borð fyrir fjóra á föstudag"),
        ("Í gær voru 22 á sjúkrahúsi", "Í gær voru tuttugu og tveir á sjúkrahúsi"),
        ("Hún er 3 cm hærri", "Hún er þremur sentímetrum hærri"),
        ("Þetta er rúmum 20.000 kr. dýrara", "Þetta er rúmum tuttugu þúsund krónum dýrara"),
        ("Þar vinna 2-300 manns", "Þar vinna tvö til þrjú hundruð manns"),
        ("Um miðja 18. öld", "Um miðja átjándu öld"),
        (
            "Hrærið 2 dl af mjólk og 1 msk. af olíu saman",
            "Hrærið tveimur desílítrum af mjólk og einni matskeið af olíu saman",
        ),
        ("Bakið við 180° hita", "Bakið við hundrað og áttatíu gráða hita"),
        ("Íb. 12, 3ja herb. m. bílsk.", "Íbúð tólf, þriggja herbergja með bílskúr."),
        ("Taka 1 tbl. x3 á dag", "Taka eina töflu þrisvar á dag"),
        ("Gjaldd. 3. feb. á reikn.nr. 12", "Gjalddagi þriðja febrúar á reikningsnúmer tólf"),
        ("Batchnr. 5 og 2.stk eftir", "Batchnúmer fimm og tvö stykki eftir"),
        ("Bakkag. 7, 2. h.", "Bakkagata sjö, önnur hæð."),
        ("NA 8-13 m/s", "Norðaustan átta til þrettán metrar á sekúndu"),
        ("5.K vann leikinn", "Fimmti K vann leikinn"),
    ],
)
def test_short_forms_and_their_neighbours(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Tekur 2Klst. 15Mín", "Tekur tvær klukkustundir fimmtán mínútur"),
        ("Birt í 4. tbl. Vikunnar", "Birt í fjórða tölublaði Vikunnar"),
        ("Klukkan 14:10Fundur hefst", "Klukkan fjórtán tíu Fundur hefst"),
        (
            "Um 2,1% milli ára og 3,1% alls",
            "Um tvö komma eitt prósent milli ára og þrjú komma eitt prósent alls",
        ),
        ("20% af bókum og 30% af spilum", "Tuttugu prósent af bókum og þrjátíu prósent af spilum"),
        ("Sjá reglu 12.1b", "Sjá reglu tólf punktur eitt b"),
        ("Hún er í sæti 12C", "Hún er í sæti tólf C"),
        ("Leiga 5.000 kr./mán.", "Leiga fimm þúsund krónur á mánuði."),
        ("Bíddu í c.a. 5 mín", "Bíddu í sirka fimm mínútur"),
        ("Hringdu í 0045 3312", "Hringdu í núll núll fjórir fimm, þrír þrír einn tveir"),
        ("Það vantar 1 í fótbolta", "Það vantar einn í fótbolta"),
        ("Gildi frá -1 til 1", "Gildi frá mínus einn til einn"),
        ("Hann skilaði 1,1 milljarði króna", "Hann skilaði einum komma einum milljarði króna"),
        ("Fullvaxin er hún 3-4 cm á lengd", "Fullvaxin er hún þrír til fjórir sentímetrar á lengd"),
        ("Kemurðu lau 25.?", "Kemurðu laugardag tuttugasta og fimmta?"),
        ("Tollurinn lagði hald á 3 kg", "Tollurinn lagði hald á þrjú kíló"),
        ("Sigur í 4x100 metra boðhlaupi", "Sigur í fjórum sinnum hundrað metra boðhlaupi"),
        ("Skrifstofan 512.4900", "Skrifstofan fimm einn tveir, fjórir níu núll núll"),
        ("Jóhannes Páll II. páfi", "Jóhannes Páll annar páfi"),
        ("Verð er kr. 20.000-30.000", "Verð er tuttugu þúsund til þrjátíu þúsund krónur"),
        ("Föstudaginn 6.Mai", "Föstudaginn sjötta maí"),
        ("Gisting3ja stjörnu", "Gisting þriggja stjörnu"),
    ],
)
def test_last_faults(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Bara á bara 7% eftir", "sjö prósent eftir"),
        ("Ritgerð (800-1000 orð)", "átta hundruð til þúsund orð"),
        ("Hringdu í 800-1000", "átta núll núll, einn núll núll núll"),
        ("Wilson, WY 83014", "WY átta þrír núll einn fjórir"),
        ("Virkar með 25mm stöngum", "fimm millímetra stöngum"),
        ("Það eru 2 í pk", "tvö í pakka"),
        ("Alltaf þetta 3-2-5", "þrjú tvö fimm"),
        ("Taka 10.000 króna og 5.000 króna seðla", "tíu þúsund króna og fimm þúsund króna seðla"),
        ("3,5-stjörnu hótel", "Þriggja komma fimm stjörnu hótel"),
        ("4 stjörnu hótel", "Fjögurra stjörnu hótel"),
        ("Vindur fór þar í 38 m/s", "í þrjátíu og átta metra"),
        ("Bergur VE 44 sekkur", "fjörutíu og fjögur sekkur"),
        ("Lau 14. jan, þr 16. jan", "þriðjudag sextánda janúar"),
        ("Finland8 október, 2019", "Finland áttunda október"),
        ("31.12: lokað", "Þrítugasti og fyrsti desember: lokað"),
        ("Þann 27.12 komum við", "tuttugasta og sjöunda desember"),
        ("Snýst 1500 sn/mín", "fimmtán hundruð snúninga á mínútu"),
        ("Merking: 3,5 x 3,5 cm", "sinnum þrír komma fimm sentímetrar"),
        ("Kynningarkóði fyrir október 2023", "tvö þúsund tuttugu og þrjú"),
        ("Kóði á lyklaboxi 3906", "þrír níu núll sex"),
        ("LxBxH í cm", "Lengd sinnum breidd sinnum hæð"),
        ("22. febrúar - 15.00 - 17.00", "febrúar, fimmtán til sautján"),
        ("5 ng/ml", "Fimm nanógrömm á millilítra"),
        ("SKATM-2010-21-14", "SKATM tvö þúsund og tíu, tuttugu og eitt, fjórtán"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
