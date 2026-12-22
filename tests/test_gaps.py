"""Short forms that no offered reading had right. Without a model the first reading in order is said."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Finder, Reader


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [("pt", 'Ataque normal:"1, 2, 3" (teclado)', 'três"'), ("de", 'Taste="5" drücken', 'fünf"')],
)
def test_a_quote_opened_after_a_sign_is_no_inch_mark(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # Units with a slash.
        ("cs", "Uhání 90 cm/s rychle", "centimetrů za sekundu"),
        ("ru", "составляет 130 л/сек", "в секунду"),
        ("pl", "1 mg/ml", "miligram na mililitr"),
        ("pl", "5 zł/zwierzę/dobę", "za zwierzę za dobę"),
        ("ja", "300kJ/m3高磁力", "三百キロジュール毎立方メートル"),
        ("ja", "送り50mm/min", "五十ミリメートル毎分"),
        ("ja", "10円/ページ", "十円毎ページ"),
        # "Nx" is N times.
        ("cs", "2x rychleji", "Dvakrát"),
        ("cs", "1x Válec", "jedna krát"),
        ("cs", "Zobrazeno 45885x", "pětkrát"),
        # Pieces and other units.
        ("cs", "čepičky 8ksNaskladňujeme", "osm kusů Naskladňujeme"),
        ("de", "Kiste à 12 Stk.", "zwölf Stück"),
        ("de", "(91,2 KB)", "Kilobyte"),
        ("ru", "емкостью 4000 мАч.", "миллиампер-часов"),
        ("pl", "do 6000 mkw.", "metrów kwadratowych"),
        ("pl", "lokal 162 m kw. otwarty", "metry kwadratowe"),
        ("cs", "bod (5416 m.n.m.) na", "metrů nad mořem"),
        ("cs", "402 kNm", "kilonewtonmetrů"),
        ("cs", "5 kN", "kilonewtonů"),
        ("tr", "8 MM mineli", "milimetre"),
        ("ja", "1.8ohm", "一点八オーム"),
        ("ko", "시속 50mph까지", "오십 마일"),
        ("ko", "101 ° F 이상", "화씨 백일"),
        # Money and words that follow a number at once.
        ("cs", "asi 6 miliard Kč a", "miliard korun"),
        ("pl", "koszt $61.99 za", "dolarów dziewięćdziesiąt dziewięć centów"),
        ("pl", "to 74,29 PLN", "złote dwadzieścia dziewięć groszy"),
        ("tr", "300TLdevlet", "lira devlet"),
        ("tr", "1k$ bonus", "bin dolar"),
        # Zeros after the point: none for a unit, kept inside a number.
        ("pl", "a 1664.00 m²", "cztery metry kwadratowe"),
        ("pl", "o 32,01 m²", "przecinek zero jeden metra"),
        # ":00", and minutes are no ordinals.
        ("ru", "Начало в 20:00.", "ноль ноль."),
        ("cs", "od 15:00", "patnácti hodin"),
        ("cs", "v 15:00", "nula nula"),
        ("ru", "в 9:00 утра", "девятая утра"),
        # Words glued to numbers and abbreviations.
        ("ru", "ул. Невского, д.14", "дом четырнадцат"),
        ("ru", "сети 5G", "пять джи"),
        ("ru", "дети 4 «Б» класса", "четвёртого бэ класса"),
        ("pl", "1991, s.378.", "strona"),
        ("pl", "latach 80-tych", "osiemdziesiątych"),
        ("pl", "szafka 10 calowa", "dziesięciocalowa"),
        ("cs", "90tých let", "Devadesátých"),
        ("cs", "Bylo mi 21 let", "dvacet jedna let"),
        ("cs", "trh 21,67 %", "jedna celých"),
        ("cs", "No. 8 Grey", "číslo osm"),
        ("ko", "새로운 3D 그래픽", "삼디"),
        ("ko", "대파 1뿌리", "한 뿌리"),
        ("tr", "720p olarak", "yirmi pe"),
        ("tr", '43"üncü sırada', "üçüncü"),
        # Dates and ranges.
        ("ru", "21 Апр 2017", "семнадцатого года"),
        ("pl", "Czas 3-6 dni", " do "),
        ("ja", "Posted at 7月 02, 2015", "二千十五年七月二日"),
        ("ja", "2020,Jul,10", "二千二十年七月十日"),
        ("ja", "単行本 – 2007/7", "二千七年七月"),
        ("ja", "5000P～10000P", "ポイントから"),
        ("ja", "第1話～第18話", "第一話から第十八話"),
        # Numbers of places and names.
        ("ja", "住所：〒179-0073", "一七九の〇〇七三"),
        ("ja", "字鎌先1－51", "一の五十一"),
        ("ja", "1stミニアルバム", "ファースト"),
        ("ko", "149*210mm", "곱하기"),
    ],
)
def test_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


def test_a_sign_written_without_its_space():
    """German knows "US $"; "US$ 7" in a text must not break the reading."""
    assert "sieben Dollar" in Reader(Language("de")).read("Preis US$ 7.")


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # A compound number before the plural of many has its plain last word.
        ("cs", "trvá 52 min", "padesát dva minut"),
        ("cs", "stojí 22 Kč", "dvacet dva korun"),
        ("cs", "Čas 1:52:22", "padesát dva minut dvacet dva sekund"),
        # "r." is the year in the case of the word before it.
        ("cs", "v r. 2016 jsme", "v roce dva tisíce šestnáct jsme"),
        ("cs", "před r. 2016", "před rokem dva tisíce šestnáct"),
        ("cs", "v 2016 r. jsme", "v roce dva tisíce šestnáct jsme"),
        ("cs", "Praha, 2016 r.", "Praha, roku dva tisíce šestnáct."),
        # A time of the day with seconds names its hours.
        ("es", "a las 10:30:15", "diez horas treinta minutos quince segundos"),
        ("it", "alle 10:30:15", "dieci ore trenta minuti quindici secondi"),
        # Inch marks, also curly ones.
        ("pt", 'TV 32" Samsung', "trinta e duas polegadas Samsung"),
        ("pt", "Smart TV 32” Samsung", "trinta e duas polegadas Samsung"),
        ("de", "Ein 17” Monitor", "siebzehn Zoll Monitor"),
        ("en", "a 3/8″ bolt", "three eighths inch bolt"),
        ("en", "said “I have 2”", "two”"),
        # ZIP codes, and codes of money.
        ("en", "Beverly Hills, CA 90210", "nine zero two one zero"),
        ("en", "Austin, TX 78701-1234", "seven eight seven zero one dash one two three four"),
        ("en", "It costs 500 AED", "five hundred dirhams"),
        ("en", "Pay AED 500", "five hundred dirhams"),
        ("en", "Pay CAD$ 20", "twenty Canadian dollars"),
        # Round ends of a range weigh: "1500-2000 г." are grams.
        ("ru", "вес 1500-2000 г.", "граммов"),
    ],
)
def test_more_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "unit"),
    [
        ("en", "a 6” pipe", "length-inch"),
        ("en", 'a 55" TV', "length-inch"),
        ("ru", "в 1941-1945 г.", "duration-year"),
        ("ru", "В 1900-2000 г. население росло.", "duration-year"),
        ("ru", "в начале 1900-2000 г.", "duration-year"),
        ("ru", "Вес 1500-2000 г.", "mass-gram"),
        ("ru", "1900-2000 г. были бурными.", "duration-year"),
    ],
)
def test_unit_of_the_last_number(code, text, unit):
    finder = Finder(Language(code))
    assert [place.key for place in finder.find(finder.prepare(text)) if place.key][-1][2] == unit


@pytest.mark.parametrize(
    ("code", "text"),
    [("cs", "od 3. až 12. třídy"), ("pl", "od 18. do 25 lat"), ("de", "vom 3. bis 12. Mai")],
)
def test_a_full_stop_before_a_small_letter_ends_no_sentence(code, text):
    language = Language(code)
    finder = Finder(language)
    first = finder.find(finder.prepare(text))[0]
    assert not any(said.endswith(".") for said in language.choices(first.key))


@pytest.mark.parametrize(
    ("code", "text", "said"),
    [
        ("pt", 'o filme "1 dia"', ["um", "uma"]),
        ("pt", "o filme “1 dia”", ["um", "uma"]),
        ("pt", 'Ataque normal:"1, 2, 3"', ["um", "uma"]),
        ("fr", 'le film "1 jour"', ["un", "une"]),
    ],
)
def test_one_after_an_opening_quote_is_a_count(code, text, said):
    language = Language(code)
    finder = Finder(language)
    assert language.choices(finder.find(finder.prepare(text))[0].key) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Сдаётся склад 300 кв.м. недорого", "квадратными метрами"),
        ("Трактор на 80 л.с. продан", "лошадиных сил"),
        ("Тираж 500 экз. разошёлся", "экземпляр"),
        ("Пришли 2 чел. из соседнего села", "два человека"),
        ("Назначено 10 ед. инсулина", "единиц"),
        ("Доставка за 3 раб. дн. по городу", "рабоч"),
        ("Цены выросли на 7 проц за год", "процент"),
        ("Очки на 3 дптр подошли", "диоптри"),
        ("Камера 12 Мп снимает днём", "мегапиксел"),
        ("Поток 128 kbps без потерь", "килобит"),
        ("Пульс 72 уд./мин. в покое", "удар"),
        ("Цена 50 у.е. за час", "условн"),
        ("Добавьте 3 зуб. чеснока", "зубчик"),
        ("Расход 4 кВт/ч в сутки", "киловатт-час"),
        ("Билет стоит 2 тенге", "два тенге"),
        ("Раствор 5 мг/мл для уколов", "на миллилитр"),
        ("Плотность 700 кг/м3 у сосны", "на кубический метр"),
        ("Давление 2 кг/см2 в шине", "на квадратный сантиметр"),
        ("Насос даёт 20 м³/сут. воды", "в сутки"),
        ("В 1941-1945 гг. страна воевала", "сорок пятого годов"),
        ("В XV—XVI вв. город рос", "В пятнадцатом–шестнадцатом веках"),
        ("В 1812-1814 г.г. армия шла на запад", "четырнадцатого годов"),
        ("Его судят по ст. 111.4 УК", "сто одиннадцать точка четыре"),
        ("Смотрите пункт 7.3 договора", "семь точка три"),
        ("Final Fantasy VIII вышла давно", "восемь"),
        ("Залейте масло 5W-40 в двигатель", "пять вэ сорок"),
        ("|Поезд||2 ч 15 м|", "минут"),
        ("Длина доски 1,5 м", "одна целая пять десятых метра"),
        ("Уровень 4,2 мкЕд/мл в норме", "микроединиц"),
        ("Норма 12 пмоль/л у взрослых", "пикомол"),
        ("ФСГ 8 мЕд/л в начале цикла", "миллиединиц"),
        ("Привезли 1000 кг зерна", "тысяча килограммов"),
    ],
)
def test_russian_gaps(text, part):
    assert part in Reader(Language("ru")).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("cs", "podle vyhlášky č. 50/2003 Sb. platí", "Sbírky"),
        ("cs", "dle § 8 odst. 3 písm. b) zákona", "písmeno"),
        ("cs", "ustanovení § 52h zákona", " há "),
        ("cs", "podle § 19 c zákona", " cé "),
        ("cs", "příloha (48,5 KB)", "kilobajtu"),
        ("cs", "akumulátor 5000mAh vydrží", "miliampérhodin"),
        ("cs", "baterie 12 V / 45 Ah", "ampérhodin"),
        ("cs", "kufr o objemu 480 dm3 pojme", "decimetrů krychlových"),
        ("cs", "jízdenka za 12 CHF", "švýcarských franků"),
        ("cs", "spropitné 20 EGP na osobu", "dvacet egyptských liber"),
        ("cs", "lék stojí 250 UAH", "hřiven"),
        ("cs", "kurz 380 HUF/EUR", "za euro"),
        ("cs", "dávkujte 15 g/hl moštu", "na hektolitr"),
        ("cs", "limit 0,3 mg/l dusičnanů", "na litr"),
        ("cs", "výkon čerpadla 8 m³/h", "za hodinu"),
        ("cs", "nájem 250 Kč/m2 měsíčně", "za metr čtvereční"),
        ("cs", "přidejte 12 kapek oleje", "dvanáct kapek"),
        ("cs", "váží 40 lb", "liber"),
        ("cs", "tlak 30 PSI v pneumatice", "liber na čtvereční palec"),
        ("cs", "láhev 16,9 oz vody", "unce"),
        ("cs", "přidejte 250 gr mouky", "gramů"),
        ("cs", "kostel ze 14. st. stojí", "století"),
        ("cs", "doma máme 2 psi a kočku", "psi a kočku"),
        ("cs", "koalice s VV se rozpadla", "s VV se"),
        ("cs", "kurz má 15 dílů", "patnáct dílů"),
        ("cs", "motor má 150 hp", "koňských sil"),
    ],
)
def test_czech_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(("text", "count"), [("hraje Diablo III", "tři"), ("Final Fantasy XII. Vyšla", "dvanáct.")])
def test_a_roman_number_after_a_name_may_be_its_count(text, count):
    language = Language("cs")
    finder = Reader(language).finder
    (place,) = finder.find(finder.prepare(text))
    assert count in language.choices(place.key)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # Rupees before the number, and crore and lakh after it.
        ("en", "The fee is Rs 350.", "three hundred fifty rupees"),
        ("en", "It sold for Rs.80.", "eighty rupees"),
        ("en", "The film earned Rs 120 crore in a week", "one hundred twenty crore rupees"),
        ("en", "a salary of ₹6 lakhs a year", "six lakh rupees"),
        ("en", "a budget of Rs 3 lakh crore", "three lakh crore rupees"),
        # Dollars written "$US" and "$AU".
        ("en", "Copper closed at $US9,120.", "nine thousand one hundred twenty dollars"),
        ("en", "The flight cost $AU850.", "eight hundred fifty Australian dollars"),
        # Units and short forms after a number.
        ("en", "The line gives 40 Mbit/s.", "forty megabits per second"),
        ("en", "Keep chlorine under 2 mg/L in the tank", "two milligram"),
        ("en", "a wall rated 0.18 W/m2K", "zero point one eight watts per square meter kelvin"),
        ("en", "The pump moves 12 GPM.", "twelve gallons per minute"),
        ("en", "The flat has 85 sqm of space", "eighty-five square meter"),
        ("en", "The shelf is 40 cms deep", "forty centimeter"),
        ("en", "Call the desk at ext. 42 today", "extension forty-two"),
        # Inches with other quotes, and the sides of a box.
        ("en", "The frame is 11″x14″ in size", "eleven by fourteen inches"),
        ("en", 'A 20"X30" poster', "twenty by thirty inches"),
        ("en", 'The desk is 48"W x 24"D x 30"H.', "inches wide by twenty-four inches deep by thirty"),
        # A short month before a dash.
        ("en", "Open 2 Apr – 9 April 2025", "the second of April"),
        # Articles of a law, and a range of two dates.
        ("tr", "Bu suç (m.86) kapsamında", "madde seksen altı"),
        ("tr", "Ceza (TCK.m.53) uygulanır", "TCK madde elli üç"),
        ("tr", "Başvuru 15.03.2024-30.04.2024 arasında", "otuz Nisan iki bin yirmi dört"),
        # Units, degrees and numbered things.
        ("tr", "Fan 450 m³/h hava taşır", "saatte dört yüz elli metreküp"),
        ("tr", "Hat 380 kV gerilimle çalışır", "üç yüz seksen kilovolt"),
        ("tr", "Doz 5 mg/kg olarak verilir", "beş miligram bölü kilogram"),
        ("tr", "Film 1 Saat 45 Dk. sürer", "kırk beş dakika"),
        ("tr", "Kek 180° fırında pişer", "yüz seksen derece fırında"),
        ("tr", "Araba 90°lik bir dönüş yaptı", "doksan derecelik"),
        ("tr", "Su 100°C/212°F sıcaklıkta kaynar", "yüz derece, iki yüz on iki fahrenhayt"),
        ("tr", "Ankara 2 No'lu İdare Mahkemesi", "iki numaralı"),
        ("tr", "Kooperatifin 5 Nolu Şubesi", "beş numaralı"),
    ],
)
def test_web_gaps_in_english_and_turkish(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("es", "El coche iba a 80 mph por la autopista", "ochenta millas por hora"),
        ("es", "El motor gira a 3.000 rpm en reposo", "tres mil revoluciones por minuto"),
        ("es", "Costaba 500 ptas. en 1990", "quinientas pesetas"),
        ("es", "Invirtieron 300 mdd en la planta", "trescientos millones de dólares"),
        ("es", "Un préstamo de 40 mdp", "cuarenta millones de pesos"),
        ("es", "Pagó S/ 250 por la entrada", "doscientos cincuenta soles"),
        ("es", "Un generador de 30 kVA", "treinta kilovoltiamperios"),
        ("es", "Caja de 50 pzas surtidas", "cincuenta piezas"),
        ("es", "Paquete de 12 uds. de jabón", "doce unidades"),
        ("es", "Envase de 30 comp. recubiertos", "treinta comprimidos"),
        ("es", "Perdió 21 kilos en un año", "veintiún kilos"),
        ("es", "Una resistencia de 220 ohm", "doscientos veinte ohmios"),
        ("es", "Un parque eólico de 450 MWs", "cuatrocientos cincuenta megavatios"),
        ("es", "Un caudal de 3 m³/s", "tres metros cúbicos por segundo"),
        ("es", "Una dosis de 2 mg/L", "dos miligramos por litro"),
        ("es", "BOGOTÁ, 4 Feb. (EFE)", "cuatro de febrero"),
        ("es", "Publicado el 7.Oct.2018 en el foro", "siete de octubre de dos mil dieciocho"),
        ("es", "Precio 120€ 10% menos", "diez por ciento"),
        ("es", "Abrió a las 18:45 200 tiendas", "doscient"),
        ("pt", "O motor chega a 6000 RPM", "seis mil rotações por minuto"),
        ("pt", "Torque de 25,5 kgfm", "quilogramas-força-metro"),
        ("pt", "Um gerador de 75 kVA", "setenta e cinco quilovolts-ampères"),
        ("pt", "A taxa subiu 2,5 p.p. no trimestre", "dois vírgula cinco pontos percentuais"),
        ("pt", "Apartamento com 3 Dorm. e garagem", "três dormitórios"),
        ("pt", "Uma vazão de 8 m³/s", "oito metros cúbicos por segundo"),
        ("pt", "Teor de 4 mg/L na água", "quatro miligramas por litro"),
        ("pt", "Um prejuízo de 30 M€", "trinta milhões de euros"),
        ("pt", "RECIFE, 12 nov. (Agência)", "doze de novembro"),
        ("pt", "Publicado em 3.mar.2021 às dez", "três de março de dois mil e vinte e um"),
        ("pt", "Um revólver calibre .38 apreendido", "calibre ponto trinta e oito"),
        ("pt", "Conforme o nº.7 do contrato", "número sete"),
        ("pt", "Nos termos do artº.12 da lei", "artigo doze"),
        ("pt", "Bônus 200 R$ 50 grátis", "cinquenta"),
        ("pt", "Publicado às 09:15 120 visualizações", "cento e vinte"),
    ],
)
def test_spanish_and_portuguese_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("fr", "Ajoutez 250 gr de farine", "grammes"),
        ("fr", "Filmé à 60 fps", "images par seconde"),
        ("fr", "Le repas coûte 300 THB", "bahts"),
        ("fr", "Le moteur tourne à 3000 tr/min", "tours par minute"),
        ("fr", "Un câble de 1,5 mm²", "millimètre carré"),
        ("fr", "Les tomates à 2$/lb", "la livre"),
        ("fr", "Publié le 4 sept. 2019", "septembre"),
        ("fr", "Paris, Gallimard, 1998, 310 p.", "pages"),
        ("fr", "Ajoutez 1 CaC de cannelle", "cuillère à café"),
        ("fr", "Ajoutez 3 CS de sucre", "cuillères à soupe"),
        ("fr", "Comptez 45 mins de cuisson", "minutes"),
        ("fr", "Il a reçu 2 BTC", "bitcoins"),
        ("fr", "La chambre coûte 400 AED", "dirhams"),
        ("fr", "Un sac à 2.500 د.ج", "dinars algériens"),
        ("fr", "Seulement 3€/semaine", "par semaine"),
        ("fr", "Le livre à 9€99 seulement", "neuf euros quatre-vingt-dix-neuf"),
        ("fr", "Avant 29,90 € après 19,90 €", "dix-neuf euros"),
        ("fr", "Mis à jour 2015.06.30", "trente juin"),
        ("fr", "Bureau au 12 av. Victor Hugo", "avenue Victor"),
        ("fr", "Né en 52 av. J.-C.", "avant Jésus-Christ"),
        ("it", "Confezione da 12 pz", "dodici pezzi"),
        ("it", "Video a 60 fps", "fotogrammi al secondo"),
        ("it", "Anello in oro 18kt", "diciotto carati"),
        ("it", "Assumere 20 mg/die", "al giorno"),
        ("it", "Una rete da 100 Mbit", "megabit"),
        ("it", "Un processore a 32bit", "trentadue bit"),
        ("it", "Roma, 1990, 250 pp.", "pagine"),
        ("it", "Due 30enni arrestati", "trentenni"),
        ("it", "Gol al 25'pt di Rossi", "minuto venticinque del primo tempo"),
        ("it", "ai sensi dell'articolo 2043 c.c.", "codice civile"),
        ("it", "Aggiornato il 2012.05.14", "quattordici maggio"),
        ("it", "Prima 99,90 € ora 79,90 €", "settantanove euro"),
    ],
)
def test_gaps_in_french_and_italian(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        # Hindi short forms, and a sign between two numbers.
        ("hi", "बच्चों को 5 मि.ग्रा. दवा दें", "पाँच मिलीग्राम"),
        ("hi", "हर बार 10 मि.ली. सिरप लें", "दस मिलीलीटर"),
        ("hi", "खबर 3 hrs पहले आई", "तीन घंटे"),
        ("hi", "मैच 1 hr बाद शुरू होगा", "एक घंटा"),
        ("hi", "विज्ञापन 30 sec का है", "तीस सेकंड"),
        ("hi", "इंजन 120 bhp की ताकत देता है", "एक सौ बीस बीएचपी"),
        ("hi", "मोटर 200 Nm टॉर्क देती है", "दो सौ न्यूटन-मीटर"),
        ("hi", "इनाम 500 ₹ 300 स्पिन", "पाँच सौ रुपये तीन सौ स्पिन"),
        # Indonesian money, units and counted words.
        ("id", "Motor bekas tahun 2019 Rp. 7.500.000 saja", "sembilan belas tujuh juta lima ratus ribu rupiah"),
        ("id", "Pasang keramik Rp15.000/m2 sudah termasuk semen", "lima belas ribu rupiah per meter persegi"),
        ("id", "Pasir urug Rp500.000/m3 diantar", "per meter kubik"),
        ("id", "Bawang merah Rp 12.000/kg hari ini", "per kilogram"),
        ("id", "Kos putri Rp 2.000.000/bulan dekat kampus", "dua juta rupiah per bulan"),
        ("id", "Desa itu berada di 1.200 mdpl", "seribu dua ratus meter di atas permukaan laut"),
        ("id", "Irit hingga 20 km/liter di jalan tol", "dua puluh kilometer per liter"),
        ("id", "Banjir membuat 15 KK mengungsi", "lima belas kepala keluarga"),
        ("id", "Masukkan 3 btg serai", "tiga batang serai"),
        ("id", "Kocok 4 btr telur", "empat butir telur"),
        ("id", "Iris 2 bh tomat", "dua buah tomat"),
        ("id", "Mobil melaju 60 mph di jalan", "enam puluh mil per jam"),
        ("id", "Siapkan 250 Gr. tepung terigu", "dua ratus lima puluh gram"),
        ("id", "Selamat tahun baru 1446 H.", "seribu empat ratus empat puluh enam Hijriah"),
        # Japanese money, ordinals, units and times.
        ("ja", "料金は8,000yenです", "八千円"),
        ("ja", "彼らの2nd アルバムが出た", "セカンド アルバム"),
        ("ja", "営業時間:10:30から", "十時三十分"),
        ("ja", "本日はPM6:30開店です", "午後六時三十分"),
        ("ja", "窓口はAM9:00～PM5:00です", "午前九時から午後五時"),
        ("ja", "発電所の出力は2GWです", "二ギガワット"),
        ("ja", "年間5GWhの電力", "五ギガワット時"),
        ("ja", "手数料は約3percentです", "三パーセント"),
        # Korean money, words, ordinals and units.
        ("ko", "가격은 12,000won입니다", "만 이천 원"),
        ("ko", "매주 1on1 미팅을 한다", "원온원 미팅"),
        ("ko", "그들의 3rd 앨범이 나왔다", "서드 앨범"),
        ("ko", "연간 7GWh를 생산한다", "칠 기가와트시"),
        ("ko", "약 2percent의 이자", "이 퍼센트"),
        ("ko", "AM 10:00 ~ PM 6:00 영업", "오전 열 시에서 오후 여섯 시"),
        # Chinese units and times glued to days.
        ("zh", "净利率同比下降1.5pct", "一点五个百分点"),
        ("zh", "新增装机容量4GW", "四吉瓦"),
        ("zh", "储能项目规模8GWh", "八吉瓦时"),
        ("zh", "2021-05-1709:30发布", "二零二一年五月十七日 九点三十分"),
        ("zh", "更新于12:405月3日", "十二点四十分 五月三日"),
        ("zh", "营业到PM22:00为止", "到二十二点"),
    ],
)
def test_gaps_in_asian_languages(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Er lebt seit Jahren von Hartz IV und", "Hartz vier und"),
        ("In Gruppe II und III spielen", "zwei und drei spielen"),
        ("Siehe Kapitel V im Anhang", "Kapitel fünf im"),
        ("Heinrich VIII heiratete sechsmal", "achte"),
        ("Nach dem II. Weltkrieg", "zweite Weltkrieg"),
        ("Die Frist steht in § 15 h UStG", "fünfzehn h UStG"),
        ("gemäß Abs. 1d der Satzung", "eins d der"),
        ("Damals kostete er 300 DM", "dreihundert D-Mark"),
        ("Die Tour hat 850 hm", "Höhenmeter"),
        ("Brille mit -1,5 dpt", "Dioptrien"),
        ("Kabel mit 2,5 mm² Querschnitt", "Quadratmillimeter"),
        ("Ab der 20. SSW wird es", "zwanzigste Schwangerschaftswoche"),
        ("Der Motor liefert 250 Nm", "Newtonmeter"),
        ("Handy mit 64 GByte Speicher", "Gigabyte"),
        ("Das Ticket kostet 99 USD", "Dollar"),
        ("Er stößt 95 g/km aus", "Gramm pro Kilometer"),
        ("Der Wagen braucht 17 kWh/100 km", "pro hundert Kilometer"),
        ("Im 3. Teil der Reihe", "dritte Teil der"),
        ("Der Bau kostet 40 Mill. Euro", "vierzig Millionen Euro"),
        ("Ein Zimmer für 4 Pers. Danach", "vier Personen. Danach"),
        ("Packung mit 20 stk", "zwanzig Stück"),
        ("Die Stadt wurde um 800 n. Chr. gegründet", "nach Christus"),
        ("Hamburg, 3. Aufl., 1990", "Auflage"),
        ("4 Vgl. dazu Meier", "Vergleiche dazu"),
        ("Wie auf Seite 12 ff. beschrieben", "und folgende beschrieben"),
        ("nach Art. 6 Abs. 1 lit. a DSGVO", "litera a"),
        ("Im Paket: 2 x Akku", "zwei mal Akku"),
        ("Musik der 70ziger Jahre", "siebziger Jahre"),
        ("Geöffnet bis 20. Uhr", "zwanzig Uhr"),
        ("Versand ab $40. Danach", "vierzig Dollar. Danach"),
        ("Geöffnet 0800-1600 Uhr", "acht Uhr bis sechzehn Uhr"),
    ],
)
def test_german_gaps(text, part):
    assert part in Reader(Language("de")).read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Do ciasta dodaj 15 dag cukru.", "dekagram"),
        ("Weź 30 dkg sera.", "dekagram"),
        ("Powerbank ma 10000 mAh pojemności.", "miliamperogodzin"),
        ("Akumulator 60 Ah do auta.", "amperogodzin"),
        ("Bateria roweru 500 Wh wystarcza.", "watogodzin"),
        ("Tabletka zawiera 25 µg jodu.", "mikrogramów"),
        ("Folia ma grubość 80 µm.", "mikrometrów"),
        ("Kamera z matrycą 12 MPx.", "megapikseli"),
        ("Bilet kosztuje 200 UAH.", "hrywien"),
        ("Zapłacił 15 GBP za książkę.", "funtami"),
        ("Kurs wynosił 4,25 zł za 1 CHF.", "jeden frank"),
        ("Obiad za 250 CZK w Pradze.", "koron"),
        ("Mleko kosztuje 3 NZD.", "dolarach nowozelandzkich"),
        ("Stopa wzrosła o 0,25 p.p. w maju.", "punktu procentowego"),
        ("Nagroda wynosi 500 dol. dla zwycięzcy.", "dolarach"),
        ("Laptop za 3 tyś. zł to okazja.", "tysiącach złotych"),
        ("Silnik ma 150 KM mocy.", "koni mechanicznych"),
        ("Papier 80 g/m2 do drukarki.", "gramów na metr kwadratowy"),
        ("Najem za 45 zł/m2 miesięcznie.", "złotymi za metr kwadratowy"),
        ("Woda ma 50 mg/l wapnia.", "na litr"),
        ("Dawka 5 mg/kg masy ciała.", "na kilogram"),
        ("Mamy 3 osobowy namiot.", "trzyosobowy"),
        ("Cena wzrosła 4 krotnie w rok.", "czterokrotnie"),
        ("Sklep ma 24 godzinny serwis.", "dwudziestoczterogodzinny"),
        ("Zamek XVI wieczny stoi nad rzeką.", "szesnastowieczny"),
        ("Mamy XVII-wieczne meble.", "siedemnastowieczne"),
        ("Zjazd odbędzie się 12-14.03.2019 r. w Gdańsku.", "czternasta marca"),
        ("Wystawa trwa 3.04.2019-5.04.2019 w muzeum.", " do piąci kwietnia"),
        ("Próba chóru godz.18.30 w auli.", "godzina osiemnasta trzydziest"),
        ("Msza o 17.30 w kościele.", "o siedemnasta trzydziest"),
    ],
)
def test_polish_gaps(text, part):
    assert part in Reader(Language("pl")).read(text)


@pytest.mark.parametrize(
    ("text", "option"),
    [
        ("Most zbudowano w XIV w. nad rzeką.", "czternastym wieku"),
        ("Telefon z 8 GB pamięci.", "ośmioma gigabajtami"),
        ("Wyjechał z 3000 zł w kieszeni.", "trzema tysiącami złotych"),
    ],
)
def test_polish_options(text, option):
    reader = Reader(Language("pl"))
    prepared = reader.finder.prepare(text)
    keys = [place.key for place in reader.finder.find(prepared) if place.key]
    assert any(option in reader.language.choices(key) for key in keys)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("uk", "Кут між прямими становить 30° точно.", "градус"),
        ("uk", "На зборах було 40 чол. з району.", "чоловік з"),
        ("uk", "Посібник має 120 стор. з малюнками.", "сторінк"),
        ("uk", "Брошура на 16 стр. вийшла.", "сторінк"),
        ("uk", "Oxford, 2010, 215 pp. Видання", "сторінк"),
        ("uk", "Ціна 500 руб. за кілограм.", "рубл"),
        ("uk", "Зібрали 40 ц/га пшениці.", "центнер"),
        ("uk", "Придбали 12 од. обладнання.", "одиниц"),
        ("uk", "Кабель перерізом 1,5 мм² для ламп.", "квадратного міліметра"),
        ("uk", "Юпітер на відстані 5,2 а. о. від Сонця.", "астрономічної одиниці"),
        ("uk", "Квартира 54 кв.м у центрі.", "квадратн"),
        ("uk", "Витратили 3 куб м води.", "кубічн"),
        ("uk", "Двигун на 125 куб. см тягне.", "сантиметр"),
        ("uk", "Ліси займають 12 тис. км2 території.", "квадратних кілометрів"),
        ("uk", "Файл 640 KB завантажився.", "кілобайт"),
        ("uk", "Архів 12,5 Mb завантажився.", "мегабайта"),
        ("uk", "Внесок 200 UAH щомісяця.", "гривн"),
        ("uk", "Внесли 3 т/га добрив.", "на гектар"),
        ("uk", "Викид 5 мг/м3 пилу.", "на кубічний метр"),
        ("uk", "Оренда 300 грн/доба влітку.", "на добу"),
        ("uk", "Їхали 90 км/ч трасою.", "на годину трасою"),
        ("uk", "Ціна 25 000 грн/кв.м у новобудові.", "за квадратний метр"),
        ("uk", "Йшли 4 км/годину пішки.", "на годину пішки"),
        ("uk", "Зерно по 6000 грн/т на елеваторі.", "за тонну"),
        ("uk", "Оновлено 14 лис. 2021", "листопада"),
        ("uk", "Зустріч о 18.10 біля школи.", "вісімнадцята десята"),
        ("uk", "Голод 1932–1933 pp. забрав мільйони.", "роки"),
        ("uk", "Купили 3 уп. бинтів.", "упаковк"),
        ("uk", "Додати 1 фл. йоду.", "флакон"),
        ("uk", "Налити 2 скл. молока.", "склянк"),
    ],
)
def test_uk_gaps(code, text, part):
    assert part in Reader(Language(code)).read(text)


@pytest.mark.parametrize(
    ("code", "text", "part"),
    [
        ("uk", "У 1941–1944 рр. місто було окуповане.", "тисяча дев'ятсот сорок четвертому роках"),
        ("uk", "Гравці чекають на Civilization VI давно.", "шість"),
    ],
)
def test_uk_offers(code, text, part):
    reader = Reader(Language(code))
    prepared = reader.finder.prepare(text)
    places = [place for place in reader.finder.find(prepared) if place.key]
    assert any(part in reader.language.choices(place.key) for place in places)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        # Each case is followed by a near one that must stay as it was.
        ("Скидка от 0 до 30 рублей", "от нуля до"),
        ("Счёт 0 после тайма", "Счёт ноль"),
        ("Шланг длиной 0,7 метра", "целых семь десятых метра"),
        ("Билет за 2500 р у входа", "рубл"),
        ("В Чернигове в 2013 р было", " р было"),
        ("Видео 1080р на экране", "восемьдесят пэ"),
        ("Цена 1080р. за пару", "рубл"),
        ("Отчёт 6-НДФЛ сдан", "шесть-НДФЛ"),
        ("Большое 100-ЛЕТИЕ завода", "стоЛЕТИЕ"),
        ("Плита 1200х1500.", "двести на одну тысячу пятьсот"),
        ("Плита 1200х600.", "двести на шестьсот"),
        ("Жильцы дома 7/2 спят", " дробь "),
        ("Дорога 7/2 закрыта", "семь два"),
        ("На улице Гоголя, 15А, вход", "пятнадцать а,"),
        ("Нужен автомат на 16А, новый", "ампер"),
        ("Бумага 80 г/м² белая", "на квадратный метр"),
        ("Плитка 900 ₽/м² белая", "за квадратный метр"),
        ("Урок для 7б класса", "седьмого бэ класса"),
        ("Их было 5 в классе", " в классе"),
        ("Шли 1,5 часа", "полтора часа"),
        ("Шли около 1,5 часа", "около полутора часов"),
        ("Шли 11,5 часа", "одиннадцать с половиной часов"),
        ("Память 6/128GB у него", "гигабайт у"),
        ("Звонок в 18.07 на пульт", " ноль седьмая на"),
        ("Вырос в 18.07 раза", "сотым раза"),
        ("Наука, 1991. - 240 с.", "страниц"),
        ("Пауза в 240 с.", "секунд"),
        ("Слова (1 Петра 2:9) о нас", "первое Петра"),
        ("У 2 Петров и 3 Иванов", " Петров"),
        ("Май 2016 указан", "две тысячи шестнадцатого"),
        ("Они жили в Анапе.21.08.2017 вернулись", "Анапе. "),
        ("Прибыл в 21:00 ч. Потом ушёл", "час"),
    ],
)
def test_ru_gaps(text, part):
    assert part in Reader(Language("ru")).read(text)


def test_ru_whole_hour_is_a_count():
    """The hour before "ч" may bend, but it is no ordinal: "в двадцать первый час" is wrong."""
    reader = Reader(Language("ru"))
    place = reader.finder.find(reader.finder.prepare("Прибыл в 21:00 ч."))[0]
    offered = reader.language.choices(place.key)
    assert {"двадцать один час", "двадцати одного часа"} <= set(offered)
    assert not any("перв" in said for said in offered)
