"""What people write in Swahili chats, adverts, notes and news. Numbers take the prefix of the noun beside them."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("sw"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Watoto wake 3 na mbuzi 21", "Watoto wake watatu na mbuzi ishirini na mmoja"),
        ("Vyumba vya kulala 2, sebule 1", "Vyumba vya kulala viwili, sebule moja"),
        ("Vyumba: 3", "Vyumba: vitatu"),
        ("Miaka 28 na miezi 8", "Miaka ishirini na minane na miezi minane"),
        ("Mabao 5 na mechi 5", "Mabao matano na mechi tano"),
        ("Viongozi 2 na vitabu 2", "Viongozi wawili na vitabu viwili"),
        ("Wageni 4 wako mjini", "Wageni wanne wako mjini"),
        ("Chumba 1 na chumba 5", "Chumba kimoja na chumba tano"),
        ("Darasa la 2 lina wanafunzi 2", "Darasa la pili lina wanafunzi wawili"),
        ("Watu zaidi ya 5 walifika", "Watu zaidi ya watano walifika"),
        ("Miongoni mwao, 3 ni wanawake", "Miongoni mwao, watatu ni wanawake"),
        ("Watu 2,000 na watu 1,002", "Watu elfu mbili na watu elfu moja na wawili"),
        ("Mahali 2 na upande 1", "Mahali pawili na upande mmoja"),
        ("Alipigwa risasi 3 kifuani na 1 mguuni", "Alipigwa risasi tatu kifuani na moja mguuni"),
        ("Mikopo 3 ya miaka 2.5", "Mikopo mitatu ya miaka mbili nukta tano"),
    ],
)
def test_number_agrees_with_its_noun(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Kura 1,237,984", "Kura milioni moja laki mbili elfu thelathini na saba mia tisa themanini na nne"),
        ("Tangu 1952 hadi 2005", "Tangu elfu moja mia tisa hamsini na mbili hadi elfu mbili na tano"),
        ("Nambari 20,005 si 25,000", "Nambari ishirini elfu na tano si elfu ishirini na tano"),
        ("Bei 25,000/= tu", "Bei shilingi elfu ishirini na tano tu"),
        ("Zawadi ya Sh17 bilioni", "Zawadi ya shilingi bilioni kumi na saba"),
        ("Deni la $2.50", "Deni la dola mbili na senti hamsini"),
        ("Ada ni $50/siku", "Ada ni dola hamsini kwa siku"),
        ("Kinauzwa 8m, mita 8", "Kinauzwa milioni nane, mita nane"),
        ("Saa 6:45 usiku", "Saa saba kasorobo usiku"),
        ("Leo 8pm", "Leo saa nane PM"),
        ("Vidonge 2 usiku", "Vidonge viwili usiku"),
        ("Vidonge 2x3 kwa siku", "Vidonge viwili mara tatu kwa siku"),
        ("Joto la 30-35°C", "Joto la nyuzi joto thelathini hadi thelathini na tano za Selsiasi"),
        ("Kesi namba 12/2023", "Kesi namba kumi na mbili ya mwaka elfu mbili na ishirini na tatu"),
        ("Mwaka 2004/05", "Mwaka elfu mbili na nne, sifuri tano"),
        ("Mei 1 na Mei 2", "Mei mosi na Mei mbili"),
        ("Simu +254712345678", "Simu jumlisha mbili tano nne, saba moja mbili, tatu nne tano, sita saba nane"),
        ("Mfumo wa 4-3-3", "Mfumo wa nne tatu tatu"),
        ("Mt. Kenya na Mt. Petro", "Mlima Kenya na Mtakatifu Petro"),
        ("Yuko Form 4", "Yuko Form four"),
    ],
)
def test_numbers_money_and_hours(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Wa2 wengi 2tafika", "Watu wengi tutafika"),
        ("Cjafika, ntakupigia j5", "Sijafika, nitakupigia Jumatano"),
        ("Nitumie cm yako", "Nitumie simu yako"),
        ("Upana wa 5 cm", "Upana wa sentimita tano"),
        ("Samsung J5 na CM", "Samsung J tano na CM"),
        ("Posted by Asha at 18:38", "Posted by Asha at eighteen thirty-eight"),
        ("Bi Hawa na mama wa BBC", "Bi Hawa na mama wa BBC"),
    ],
)
def test_short_forms_and_words_that_stay(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Wanachama 14 wamelipa, 3 bado", "Wanachama kumi na wanne wamelipa, watatu bado"),
        ("Kati ya vijiji 12, 5 havina maji", "Kati ya vijiji kumi na viwili, vitano havina maji"),
        ("Miti 50 ilipandwa lakini 8 imekauka", "Miti hamsini ilipandwa lakini minane imekauka"),
        ("Mayai 30: 5 yameoza", "Mayai thelathini: matano yameoza"),
        ("Kiti 1 kimepona, 1 kimevunjika", "Kiti kimoja kimepona, kimoja kimevunjika"),
        (
            "Wabunge 187 walikubali huku 92 wakipinga",
            "Wabunge mia moja themanini na saba walikubali huku tisini na wawili wakipinga",
        ),
        ("Tumefika 4 tu", "Tumefika wanne tu"),
        ("Walifunga 2 jana", "Walifunga mbili jana"),
        ("Mechi iliisha Simba 2 Yanga 1", "Mechi iliisha Simba mbili Yanga moja"),
        ("Wanne wa kike na 3 wa kiume", "Wanne wa kike na watatu wa kiume"),
        ("Vijiji vyake kutoka 8 hadi 3", "Vijiji vyake kutoka vinane hadi vitatu"),
        ("Umri wake 28, watoto wake 3", "Umri wake ishirini na nane, watoto wake watatu"),
        ("Mtoto wa miezi13", "Mtoto wa miezi kumi na mitatu"),
        ("Vitabu vya Std 4: 5", "Vitabu vya darasa la nne: vitano"),
        ("Siku ya 1, 2 na 3", "Siku ya kwanza, pili na tatu"),
        ("Dawa: tabs 2, tab 1", "Dawa: vidonge viwili, kidonge kimoja"),
        ("Vyumba 2br, kipindi 1 dk 40", "Vyumba viwili, kipindi kimoja dakika arobaini"),
    ],
)
def test_noun_that_stands_far_from_its_number(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Eneo la 1000sq m2 na 1 sq. m", "Eneo la mita za mraba elfu moja na mita moja ya mraba"),
        ("J'mosi hadi J/nne, sio J'5", "Jumamosi hadi Jumanne, sio Jumatano"),
        ("Kumb. Na. 12 na Rej. barua", "Kumbukumbu namba kumi na mbili na Rejea barua"),
        ("No yangu na M/kiti", "Namba yangu na Mwenyekiti"),
        ("Hakuna no problem", "Hakuna no problem"),
        ("Ni tar 26/12 na tar. 3", "Ni tarehe ishirini na sita Desemba na tarehe tatu"),
        ("Leo--01/04/2011---", "Leo--tarehe mosi Aprili elfu mbili na kumi na moja---"),
        ("Mwaka 2007/2008", "Mwaka elfu mbili na saba, elfu mbili na nane"),
        ("Jumla Sh. Bilioni saba", "Jumla shilingi Bilioni saba"),
        ("Vifaa 350 + kazi 800", "Vifaa mia tatu na hamsini jumlisha kazi mia nane"),
        ("Dozi ya kipimo2, wa2 wote", "Dozi ya kipimo mbili, watu wote"),
        ("Klabu ya Schalke 04", "Klabu ya Schalke sifuri nne"),
        ("Bei 12k p.m, saa 5 p.m", "Bei elfu kumi na mbili kwa mwezi, saa tano PM"),
        ("Ucku mwema xana, taxi ipo", "Usiku mwema sana, taxi ipo"),
        ("Lita 2 kwa dk 14", "Lita mbili kwa dakika kumi na nne"),
    ],
)
def test_short_forms_dates_and_signs_of_the_second_round(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("A long search and rescue exercise killed 19 passengers", None),
        ("Its height helps to maximize the package", None),
        ("BWANA, uone", None),
        ("Vitamini c kwa wingi, hepatitis c mwaka jana", None),
        ("They sold the 5-6 years old car", "They sold the five to six years old car"),
        ("Posts : 43 Thanks14Thanked 5 Times", "Posts : forty-three Thanks fourteen Thanked five Times"),
        ("Page 3 of 12", "Page three of twelve"),
        ("P. O. Box 3070, Moshi", "Sanduku la posta elfu tatu na sabini, Moshi"),
        ("Ckujui, cjaona, uckose kexho", "Sikujui, sijaona, usikose kesho"),
        ("Core i5, picha za 4K na News24", "Core i five, picha za four K na News twenty-four"),
        ("Google na CI&T", "Google na CI and T"),
    ],
)
def test_english_words_and_numbers_stay_english(reader, text, said):
    assert reader.read(text) == (said or text.replace("19", "nineteen"))


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Kwa dakika 3:48.68", "Kwa dakika tatu, sekunde arobaini na nane nukta sita nane"),
        ("Siagi g 250, mji upo m 358", "Siagi gramu mia mbili na hamsini, mji upo mita mia tatu hamsini na nane"),
        ("Alishinda 2 dhidi ya Simba 1", "Alishinda mbili dhidi ya Simba moja"),
        ("Amepata daraja la I", "Amepata daraja la kwanza"),
        ("Yule wa Kipekee IX | Dondoo", "Yule wa Kipekee tisa | Dondoo"),
        ("Kivu Dr Congo na Dr Ali", "Kivu DR Congo na Daktari Ali"),
        ("COVID -19 na Covid19", "COVID kumi na tisa na Covid kumi na tisa"),
        ("Ana miaka 19, bwana ni zaidi ya 45", "Ana miaka kumi na tisa, bwana ni zaidi ya arobaini na mitano"),
        ("Mungu akasema (69:12)", "Mungu akasema (sura ya sitini na tisa aya ya kumi na mbili)"),
        ("Iliisha (3:2)", "Iliisha (tatu kwa mbili)"),
        ("Shs 200 milion", "Shilingi milioni mia mbili"),
        ("Inagharimu $ 3,13", "Inagharimu dola tatu na senti kumi na tatu"),
        ("Tuma neno BIMA kwa 40227", "Tuma neno BIMA kwa nne sifuri mbili mbili saba"),
        (
            "Makini2023-04-11 08:30:00NYUMBA",
            "Makini tarehe kumi na moja Aprili elfu mbili na ishirini na tatu saa nane na nusu NYUMBA",
        ),
    ],
)
def test_web_lines_of_the_third_round(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Toka 500 mpaka 700 jamani", "Toka mia tano mpaka mia saba jamani"),
        ("Deluxe 3bdr/2ba in Clarendon Hills", "Deluxe three bedroom, two bath in Clarendon Hills"),
        (
            "Biblia, Kumbukumbu 4:1–6, na pia 4:3",
            "Biblia, Kumbukumbu sura ya nne aya ya kwanza hadi sita, na pia sura ya nne aya ya tatu",
        ),
        ("Kitanda1 cha sofa", "Kitanda kimoja cha sofa"),
        ("Kwamba moja ya 2 kuponi", "Kwamba moja ya mbili kuponi"),
        ("Sehemu ya auto co., Ltd. Kiwanda", "Sehemu ya auto co., Ltd. Kiwanda"),
        ("Tarehe 27.12 hadi 31.12", "Tarehe ishirini na saba Desemba hadi thelathini na moja Desemba"),
        ("31.12: likizo", "Tarehe thelathini na moja Desemba: likizo"),
        ("Latitudo 70 – 8.30", "Latitudo sabini, nane nukta tatu sifuri"),
        ("27/12 - 31/12", "Tarehe ishirini na saba Desemba hadi thelathini na moja Desemba"),
        ("2x haraka zaidi", "Mara mbili haraka zaidi"),
        ("100KM/H, 100GM", "Kilomita mia moja kwa saa, gramu mia moja"),
        (
            "Kadi 4400 1234 5678 9012",
            "Kadi nne nne sifuri sifuri, moja mbili tatu nne, tano sita saba nane, tisa sifuri moja mbili",
        ),
        ("11101 Dar es Salaam", "Moja moja moja sifuri moja Dar es Salaam"),
        ("Ramani 1:50,000", "Ramani moja kwa elfu hamsini"),
        ("Jtt-Iju 8:00", "Jumatatu hadi Ijumaa saa nane"),
        ("Jtt, Jtn na Iju", "Jumatatu, Jumatano na Ijumaa"),
    ],
)
def test_faults_of_the_test_of_all_languages(reader, text, said):
    assert reader.read(text) == said
