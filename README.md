# Mimvox normalizer

Makes and trains **Normox**, the small model that turns numbers, symbols, units, dates, Roman numerals and abbreviations
into words, in the form that the sentence needs. [Mimvox](https://github.com/tarpetos/mimvox) needs this before speech.

**[Try it in the browser](https://tarpetos.github.io/mimvox-normalizer/)**: the model runs on the page, so the text stays on
your computer.

| Language | Code | Text | Normox says |
| --- | --- | --- | --- |
| Arabic | `ar` | موعد د. سامي يوم 15/3 الساعة 10:30 ص، والكشف بـ 200 ر.س. | موعد الدكتور سامي يوم الخامس عشر من مارس الساعة العاشرة والنصف صباحا، والكشف بمئتي ريال سعودي. |
| Assamese | `as` | ড° বৰা পুৱা ১০.৩০ বজাত ৫ কিঃমিঃ দূৰৰ গাঁৱলৈ যাব। | ডক্টৰ বৰা পুৱা চাৰে দহ বজাত পাঁচ কিলোমিটাৰ দূৰৰ গাঁৱলৈ যাব। |
| Bashkir | `ba` | Йыйылыш 15 июлдә сәғәт 9:30-ҙа, ит, һөт һ.б. алып килегеҙ. | Йыйылыш ун бишенсе июлдә сәғәт туғыҙ утыҙҙа, ит, һөт һәм башҡалар алып килегеҙ. |
| Basque | `eu` | Bilera maiatzaren 5ean da, 9:30ean, 3. solairuan. | Bilera maiatzaren bostean da, bederatzi eta erdietan, hirugarren solairuan. |
| Belarusian | `be` | Сустрэча 5 мая а 18:30, білет каштуе 15 руб. | Сустрэча пятага мая а васямнаццатай трыццаць, білет каштуе пятнаццаць рублёў. |
| Bengali | `bn` | ডা. রহমান সকাল ১০:৩০ এ ২ কিমি হাঁটেন। | ডাক্তার রহমান সকাল সাড়ে দশটায় দুই কিলোমিটার হাঁটেন। |
| Bosnian | `bs` | Vidimo se u pet. 12.5. u 19:30, nzm hoću li stići prije. | Vidimo se u petak dvanaestog petog u devetnaest i trideset, ne znam hoću li stići prije. |
| Bulgarian | `bg` | Среща на 5 май в 10:30 ч. на ул. Шипка 21, ет. 2. | Среща на пети май в десет и трийсет часа на улица Шипка двайсет и едно, етаж две. |
| Burmese | `my` | မနက် ၉:၃၀ မှာ 5km ပြေးပြီး ၃၅၀၀ ကျပ် သုံးတယ်။ | မနက် ကိုးနာရီခွဲ မှာ ငါးကီလိုမီတာ ပြေးပြီး သုံးထောင့်ငါးရာကျပ် သုံးတယ်။ |
| Cantonese | `yue` | 聽日3pm喺12/F開會，pls帶$50。 | 聽日下晝三點喺十二樓開會，please 帶五十蚊。 |
| Catalan | `ca` | La Dra. Puig us espera dj. 21 de maig a les 9.30 h. | La Doctora Puig us espera dijous vint-i-u de maig a les nou i trenta. |
| Chinese | `zh` | 2018年有2000人跑了5km。 | 二零一八年有两千人跑了五公里。 |
| Croatian | `hr` | Vidimo se u pet. 12.5. u 19:30, nzm hoću li stići prije. | Vidimo se u petak dvanaestog petog u devetnaest i trideset, ne znam hoću li stići prije. |
| Czech | `cs` | V roce 2014 ujel 5 km. | V roce dva tisíce čtrnáct ujel pět kilometrů. |
| Danish | `da` | Lejl. på 2. sal til 6.500 kr. pr. md., ring kl. 17.30. | Lejlighed på anden sal til seks tusind femhundrede kroner per måned, ring klokken sytten tredive. |
| Dutch | `nl` | Dhr. De Vries komt a.s. vrijdag om 8:30 uur. | De heer De Vries komt aanstaande vrijdag om half negen. |
| English | `en` | Henry VIII was king from 1509 to 1547. | Henry the eighth was king from fifteen oh-nine to fifteen forty-seven. |
| Estonian | `et` | Kohtume 5. mail kell 18.30, pilet maksab 12 €. | Kohtume viiendal mail kell kaheksateist kolmkümmend, pilet maksab kaksteist eurot. |
| Finnish | `fi` | Tavataan pe 12.4. klo 9.30, matkaa on n. 15 km. | Tavataan perjantaina kahdestoista huhtikuuta kello yhdeksän kolmekymmentä, matkaa on noin viisitoista kilometriä. |
| French | `fr` | Louis XIV est mort le 1er septembre 1715. | Louis quatorze est mort le premier septembre mille sept cent quinze. |
| Galician | `gl` | Alugo piso na r/ Real, 3º D, 2 hab., 550 €/mes, tel. 986 12 34 56. | Alugo piso na rúa Real, terceiro D, dúas habitacións, cincocentos cincuenta euros por mes, teléfono nove oito seis, un dous, tres catro, cinco seis. |
| Georgian | `ka` | შეხვედრა 5 მაისს 10:30-ზეა, ქ. თბილისში, მე-3 სართულზე. | შეხვედრა ხუთ მაისს ათ საათსა და ოცდაათ წუთზეა, ქალაქ თბილისში, მესამე სართულზე. |
| German | `de` | Am 3. Oktober waren es 5 km. | Am dritten Oktober waren es fünf Kilometer. |
| Greek | `el` | Ο κ. Νίκου μένει στον 3ο όροφο και πληρώνει 450 €/μήνα. | Ο κύριος Νίκου μένει στον τρίτο όροφο και πληρώνει τετρακόσια πενήντα ευρώ τον μήνα. |
| Gujarati | `gu` | ડૉ. શાહ તા. 5/4/2025ના રોજ સવારે 10:30 વાગ્યે મળશે. | ડૉક્ટર શાહ તારીખ પાંચ એપ્રિલ બે હજાર પચીસના રોજ સવારે સાડા દસ વાગ્યે મળશે. |
| Hebrew | `he` | ד"ר לוי יקבל אתכם ב-8:30, רח' הרצל 12. | דוקטור לוי יקבל אתכם בשמונה וחצי, רחוב הרצל שתים עשרה. |
| Hindi | `hi` | वह 5वीं कक्षा में है और 8:30 बजे आती है। | वह पाँचवीं कक्षा में है और आठ बजकर तीस मिनट पर आती है। |
| Hungarian | `hu` | Kb. 5-kor érünk oda, 20 km-re vagyunk. | Körülbelül ötkor érünk oda, húsz kilométerre vagyunk. |
| Icelandic | `is` | Fundurinn er þri. 2. maí kl. 9:30, sjá bls. 3 o.fl. | Fundurinn er þriðjudag annan maí klukkan níu þrjátíu, sjá blaðsíðu þrjú og fleira. |
| Indonesian | `id` | Rapat pukul 08.00-17.00 di lantai 3. | Rapat pukul delapan sampai tujuh belas di lantai tiga. |
| Italian | `it` | Il 3° treno parte alle 9:30. | Il terzo treno parte alle nove e trenta. |
| Japanese | `ja` | 5月3日の気温は25℃です。 | 五月三日の気温は二十五度です。 |
| Kannada | `kn` | ಡಾ. ರಾವ್ ಅವರ ಮನೆ 5 ಕಿ.ಮೀ. ದೂರದಲ್ಲಿದೆ, ಬಾಡಿಗೆ 8,000 ರೂ. | ಡಾಕ್ಟರ್ ರಾವ್ ಅವರ ಮನೆ ಐದು ಕಿಲೋಮೀಟರ್ ದೂರದಲ್ಲಿದೆ, ಬಾಡಿಗೆ ಎಂಟು ಸಾವಿರ ರೂಪಾಯಿ. |
| Kazakh | `kk` | Кездесу 5 мамыр күні сағат 9:30-да, Абай көш. 12, билет 2500 тг. | Кездесу бесінші мамыр күні сағат тоғыз жарымда, Абай көшесі он екі, билет екі мың бес жүз теңге. |
| Khmer | `km` | ជួបគ្នាម៉ោង 8:30 ព្រឹក ចម្ងាយ 5km តម្លៃ 10$។ | ជួបគ្នាម៉ោង ប្រាំបី សាមសិបនាទី ព្រឹក ចម្ងាយ ប្រាំគីឡូម៉ែត្រ តម្លៃ ដប់ដុល្លារ។ |
| Korean | `ko` | 3명이 3층에서 2시까지 기다렸다. | 세 명이 삼층에서 두 시까지 기다렸다. |
| Lao | `lo` | ປະຊຸມ 15/8 ເວລາ 8:30, ຫ່າງຈາກ ຮຮ 3 ກມ. | ປະຊຸມ ວັນທີ ສິບຫ້າ ເດືອນແປດ ເວລາ ແປດໂມງສາມສິບນາທີ, ຫ່າງຈາກ ໂຮງຮຽນ ສາມ ກິໂລແມັດ. |
| Latvian | `lv` | Tiekamies 5. maijā plkst. 18.30, biļete maksā 4 €. | Tiekamies piektajā maijā pulksten astoņpadsmitos trīsdesmit, biļete maksā četrus eiro. |
| Lithuanian | `lt` | Susitinkame gegužės 5 d. 18:30, bilietas kainuoja 12 €. | Susitinkame gegužės penktą dieną aštuonioliktą valandą trisdešimt minučių, bilietas kainuoja dvylika eurų. |
| Macedonian | `mk` | Состанокот е на 4 мај во 10:30 часот, ул. Партизанска бр. 12. | Состанокот е на четврти мај во десет и триесет часот, улица Партизанска број дванаесет. |
| Malay | `ms` | Jumpa Dr. Aminah pukul 8.30 pagi, bayaran RM45. | Jumpa Doktor Aminah pukul lapan tiga puluh pagi, bayaran empat puluh lima ringgit. |
| Malayalam | `ml` | ഡോ. രമേശ് 15-ാം തീയതി രാവിലെ 10.30ന് വരും, ഫീസ് ₹500. | ഡോക്ടർ രമേശ് പതിനഞ്ചാം തീയതി രാവിലെ പത്ത് മുപ്പതിന് വരും, ഫീസ് അഞ്ഞൂറ് രൂപ. |
| Maltese | `mt` | Il-laqgħa hija fid-9:30, il-biljett jiswa €12.50 u hemm post għal 15-il persuna. | Il-laqgħa hija fid-disgħa u nofs, il-biljett jiswa tnax-il ewro u ħamsin ċenteżmu u hemm post għal ħmistax-il persuna. |
| Marathi | `mr` | डॉ. जोशी 10:30 वाजता ₹500 घेऊन येतील. | डॉक्टर जोशी साडेदहा वाजता पाचशे रुपये घेऊन येतील. |
| Mongolian | `mn` | Хурал 5-р сарын 12-нд 18:30 цагт, тасалбар 15,000₮. | Хурал тавдугаар сарын арван хоёронд арван найман цаг гучин минутад, тасалбар арван таван мянган төгрөг. |
| Nepali | `ne` | डा. शर्माको घर वडा नं. ५ मा छ, भाडा रु. १५,००० हो। | डाक्टर शर्माको घर वडा नम्बर पाँच मा छ, भाडा पन्ध्र हजार रुपैयाँ हो। |
| Norwegian | `no` | Møt opp kl. 17.30 i 2. etasje, det koster kr 199,- | Møt opp klokka sytten tretti i andre etasje, det koster hundre og nittini kroner |
| Odia | `or` | ବୈଠକ ୨୨/୦୩/୨୦୨୬ ସକାଳ ୧୦:୩୦ରେ ହେବ, ଫି ₹୨୫୦। | ବୈଠକ ବାଇଶ ମାର୍ଚ୍ଚ ଦୁଇ ହଜାର ଛବିଶ ସକାଳ ଦଶଟା ତିରିଶ ମିନିଟରେ ହେବ, ଫି ଦୁଇ ଶହ ପଚାଶ ଟଙ୍କା। |
| Persian | `fa` | ساعت ۱۰ ق.ظ، خ. آزادی، پ ۱۲. | ساعت ده قبل از ظهر، خیابان آزادی، پلاک دوازده. |
| Polish | `pl` | W 2014 roku przejechał 5 km. | W dwa tysiące czternastym roku przejechał pięć kilometrów. |
| Portuguese | `pt` | A 2ª edição custa R$ 12,50. | A segunda edição custa doze reais e cinquenta centavos. |
| Punjabi | `pa` | ਡਾ. ਗਿੱਲ ਸਵੇਰੇ 9:30 ਵਜੇ 12 ਕਿ.ਮੀ. ਦੂਰ ਪਿੰਡ ਪਹੁੰਚੇ। | ਡਾਕਟਰ ਗਿੱਲ ਸਵੇਰੇ ਸਾਢੇ ਨੌਂ ਵਜੇ ਬਾਰਾਂ ਕਿਲੋਮੀਟਰ ਦੂਰ ਪਿੰਡ ਪਹੁੰਚੇ। |
| Romanian | `ro` | Chiria e 350 euro/lună, str. Unirii nr. 12, et. 2. | Chiria e trei sute cincizeci de euro pe lună, strada Unirii numărul doisprezece, etajul doi. |
| Russian | `ru` | В 2014 году он проехал 5 км. | В две тысячи четырнадцатом году он проехал пять километров. |
| Serbian | `sr` | Видимо се у 18 ч у ул. Краља Петра бр. 21. | Видимо се у осамнаест часова у улици Краља Петра број двадесет један. |
| Slovak | `sk` | Stretneme sa 5. 6. o 9:30 h v izbe č. 12. | Stretneme sa piateho júna o deviatej tridsať v izbe číslo dvanásť. |
| Slovenian | `sl` | Dobimo se 3. maja ob 9.30, vstopnina je 5 €. | Dobimo se tretjega maja ob devetih trideset, vstopnina je pet evrov. |
| Spanish | `es` | Vinieron 200 personas en el siglo XXI. | Vinieron doscientas personas en el siglo veintiuno. |
| Swahili | `sw` | Dkt. Neema na watoto 3 walilipa Sh 25,000/= saa 2:30. | Daktari Neema na watoto watatu walilipa shilingi elfu ishirini na tano saa mbili na nusu. |
| Swedish | `sv` | Möte tis 14/5 kl 9.30, ta med 2 st kopior. | Möte tisdag fjortonde maj klockan nio trettio, ta med två stycken kopior. |
| Tagalog | `tl` | Gng. Reyes, 5 tao ang darating ng alas-8:30, P500 bawat isa. | Ginang Reyes, limang tao ang darating ng alas otso y medya, five hundred pesos bawat isa. |
| Tamil | `ta` | கூட்டம் 15-ந் தேதி காலை 10.30 மணிக்கு, கட்டணம் ரூ.500/-. | கூட்டம் பதினைந்தாம் தேதி காலை பத்தரை மணிக்கு, கட்டணம் ஐநூறு ரூபாய். |
| Telugu | `te` | డా. రావు గారి క్లినిక్ ఇక్కడికి 5 కి.మీ. దూరం, ఫీజు రూ.500. | డాక్టర్ రావు గారి క్లినిక్ ఇక్కడికి ఐదు కిలోమీటర్ల దూరం, ఫీజు ఐదు వందల రూపాయలు. |
| Thai | `th` | พบกันวันที่ 5 ก.พ. เวลา 9.30 น. ที่ รพ.ศิริราช | พบกันวันที่ ห้า กุมภาพันธ์ เวลา เก้านาฬิกาสามสิบนาที ที่ โรงพยาบาลศิริราช |
| Turkish | `tr` | Saat 5'te 3. kata çıktı. | Saat beşte üçüncü kata çıktı. |
| Ukrainian | `uk` | У 2014 році він проїхав 5 км. | У дві тисячі чотирнадцятому році він проїхав п'ять кілометрів. |
| Urdu | `ur` | میٹنگ 8:30 بجے ہے، چائے 2.5 کلو اور چینی Rs.150/kg لے آنا۔ | میٹنگ ساڑھے آٹھ بجے ہے، چائے ڈھائی کلو اور چینی ایک سو پچاس روپے فی کلو لے آنا۔ |
| Uzbek | `uz` | Toshkent sh., 5-uy, narxi 45 mln so'm. | Toshkent shahri, beshinchi uy, narxi qirq besh million so'm. |
| Vietnamese | `vi` | Họp lúc 8h30 ngày 5/4, phòng 204. | Họp lúc tám giờ ba mươi ngày năm tháng tư, phòng hai trăm linh bốn. |
| Welsh | `cy` | Mae'r gêm am 2:30pm ddydd Sadwrn 5 Mai, a'r tocyn yn £12.50. | Mae'r gêm am hanner awr wedi dau y prynhawn ddydd Sadwrn y pumed o Fai, a'r tocyn yn ddeuddeg punt a phum deg ceiniog. |

Each language is data and a model of its own, so more can be [added](#add-a-language).

## How it works

1. **Code** finds the short forms in the text, such as "5 km", and reads them. Normox never makes a reading up.
2. **Tables** of [Unicode CLDR](https://cldr.unicode.org) give every way to say it: all cases, genders and unit forms.
3. **Normox** reads the sentence and picks one of them. It is a file of 2.5 MB for each language.
   Arabic, Assamese, Bashkir, Basque, Belarusian, Bengali, Bosnian, Bulgarian, Burmese, Cantonese, Catalan, Chinese,
   Croatian, Danish, Dutch, Estonian, Finnish, Galician, Georgian, Greek, Gujarati, Hebrew, Hindi, Hungarian, Icelandic,
   Indonesian, Japanese, Kannada, Kazakh, Khmer, Korean, Lao, Latvian, Lithuanian, Macedonian, Malay, Malayalam,
   Maltese, Marathi, Mongolian, Nepali, Norwegian, Odia, Persian, Punjabi, Romanian, Serbian, Slovak, Slovenian,
   Swahili, Swedish, Tagalog, Tamil, Telugu, Thai, Urdu, Uzbek, Vietnamese and Welsh need no model: there the word next
   to a number tells how to say it.

The training text is ordinary text from the internet. Where a writer used words ("fünf Kilometer"), the program puts
digits ("5 km"), and the writer's words are the right answer. Nobody labels anything by hand.

[docs/design.md](docs/design.md) tells more, with the results for each language.

## Set up

Python 3.14 and [uv](https://docs.astral.sh/uv/) on Linux, or on Windows with an NVIDIA card. Pick the line for the graphics
card:

| Card | Command |
| --- | --- |
| NVIDIA | `uv sync --extra cuda` |
| AMD, Linux only | `uv sync --extra rocm` |
| none | `uv sync --extra cpu` |

The AMD version of PyTorch is a 6 GB download. It brings its own ROCm, so the system needs only the kernel driver.

Then use `uv run --no-sync normalizer …`. `normalizer card` shows the card that will be used.

## Train

The examples use German, `de`. For another language, put its code there.

```bash
uv run --no-sync normalizer prepare de --text data/texts/de-train.parquet --held data/texts/de-held.parquet
uv run --no-sync normalizer train de
```

`prepare` needs two parquet files with a column `text`. We use [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2),
and [FineWeb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) for English (both ODC-By 1.0).
[`docs/texts.tsv`](docs/texts.tsv) lists the exact files of every language with their checksums. This downloads those of
German, 5 GB, and checks them:

```bash
grep "^de" docs/texts.tsv | while read -r code use bytes sum address; do
  file="data/texts/$code-$use.parquet"
  curl -fL --create-dirs -o "$file" "$address" && echo "$sum  $file" | sha256sum --check
done
```

A language without a model has only `held`, the text that its rules are tested on.

`train` prints the address of the training page, <http://localhost:8765>. The result is
`runs/<name>/normox.safetensors`. After a change of the training pairs, `--start runs/<name>/normox.safetensors` trains on
from that model instead of from the beginning.

### On several PCs

On the main PC:

```bash
uv run --no-sync normalizer train de --share
```

It prints the address of the page, such as `http://192.168.0.10:8765/`, which opens on any device in the local network,
and a command for the other PCs. They need this repository and `uv sync`, nothing else: the training data comes
from the main PC once. NVIDIA and AMD cards can work together, a slow card does not hold up a fast one, and a PC can join
or leave at any time. The main PC must be reachable on port 8765 from the local network.

## Use

| Command | What it does |
| --- | --- |
| `normalizer say runs/<name>/normox.safetensors de "Es waren 5 Kinder"` | reads one text |
| `normalizer check runs/<name>/normox.safetensors de` | tests a model and shows its mistakes |
| `normalizer speed runs/<name>/normox.safetensors de` | measures speed on the processor |
| `normalizer shrink runs/<name>/normox.safetensors normox-de.safetensors --bits 8` | writes the model in 8 bits for each weight, 2.5 MB instead of 10 |

Another Python 3.14 program can install the reader at a commit. It brings all languages and needs only NumPy; the models
come separately, from the [release page](https://github.com/tarpetos/mimvox-normalizer/releases):

```bash
uv pip install "mimvox-normalizer @ https://github.com/tarpetos/mimvox-normalizer/archive/<commit>.zip"
```

```python
from pathlib import Path

from mimvox_normalizer.language import Language
from mimvox_normalizer.light import Normox
from mimvox_normalizer.text import Reader

model = Normox.load(Path("normox-de.safetensors"))  # None for a language without a model
print(Reader(Language("de"), model, model.letters).read("Am 3. Oktober waren es 5 km."))
```

## The demo

`demo/` is a page that reads text in the browser: [Pyodide](https://pyodide.org) runs the program, and `light.py` calculates
the model with NumPy instead of PyTorch. To see a change of it, put the models into a folder as `normox-<code>.safetensors`:

```bash
gh release download --pattern "normox-*.safetensors" --dir models
python3 demo/build.py models demo/dist
python3 -m http.server --directory demo/dist
```

A change on `master` and every release publish it to GitHub Pages, with the models of the latest release. The
[Space on Hugging Face](https://huggingface.co/spaces/tarpetos/normox) shows the same page. A language with a model
appears there once that model is in a release.

## Add a language

With Dutch, `nl`, as the example:

1. `normalizer fetch nl` writes `cldr.json` into `src/mimvox_normalizer/languages/nl/` from Unicode's tables.
2. `additions.json` beside it holds what CLDR lacks or has wrong: money, short names of units, abbreviations. It
   needs at least the word for "&": `{"ampersand": {"": "en"}}`.
   `"needs_model": false` is for a language where rules can tell every form: it skips step 4, and the commands take `-` in
   place of a model.
   Rules that data cannot hold, such as the Turkish endings, are code in `rules.py`. Most languages have few or none.
3. `test.txt` holds test sentences with the right reading. Best is a check by a person who speaks the
   language.
4. `prepare` and `train`, as above.
5. `LANGUAGES` in `demo/index.html` gets its name and three sentences.
6. The table above and `docs/model-card.md` get an example, the list at the top of the model card gets the code, and
   `docs/texts.tsv` gets the addresses of the texts. The tests fail if one of them is missing.

## Questions and problems

[Open an issue](https://github.com/tarpetos/mimvox-normalizer/issues). Wrong readings in a language you speak are the
most useful reports. Pull requests are open to collaborators only, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). The language tables come from Unicode CLDR and keep their own licence, see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
