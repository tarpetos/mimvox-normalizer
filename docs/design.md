# How Normox is made

## Why not rules

Whether "5" is "п'ять", "п'яти", "п'ятьма", "п'ятий" or "п'ятого" depends on the sentence. Hand-written rules cover the
common cases of one language; 70 languages would need 70 sets of them. Here a language is data: Unicode's tables plus a
short file of additions.

Rules are enough where the word next to a number decides its form. Chinese, Hindi, Indonesian, Japanese, Korean and
Vietnamese are such languages, and so are the fifteen of [the section below](#fifteen-languages-more-by-rules-alone),
[Dutch, Swedish and Swahili](#dutch-swedish-and-swahili-by-rules-alone), [Norwegian, Danish, Tagalog, Kazakh, Uzbek and
Bashkir](#norwegian-danish-tagalog-kazakh-uzbek-and-bashkir-by-rules-alone), [Catalan, Galician, Romanian, Bulgarian,
Macedonian and Hungarian](#catalan-galician-romanian-bulgarian-macedonian-and-hungarian-by-rules-alone), [Tamil,
Telugu, Kannada, Malayalam, Georgian and
Mongolian](#tamil-telugu-kannada-malayalam-georgian-and-mongolian-by-rules-alone) and [the last
seventeen](#the-last-seventeen-languages-by-rules-alone). They have no model.

## Why not a model that writes the answer

A model that writes text sometimes writes another number. This one only picks from options that all say the right number,
so the worst mistake is a wrong case or gender.

## The pieces

| File | What it does |
| --- | --- |
| `tables.py` | CLDR's XML into `languages/<code>/cldr.json` |
| `language.py` | every way to say a number, with or without a unit |
| `corpus.py` | training pairs from real text |
| `digits.py` | training pairs from the digits of writers |
| `pack.py` | pairs into arrays, arrays into batches |
| `model.py` | Normox itself |
| `text.py` | finds the places in a text and puts the words in |
| `shapes.py` | dates, times, big numbers and signs between numbers, brought to one form |
| `everyday.py` | sums, telephone numbers, days of the week, codes and short forms of everyday text, from the key `everyday` in `languages/<code>/additions.json` |
| `cases.py` | short forms that stand for words ("woj.", "ст.", "соц."), from `languages/<code>/shorts.json`, and the case of the word |
| `case_training.py` | the weights for it, `languages/<code>/cases.npz`, from real text |
| `written.py` | signs, Roman numerals and endings as people write them |
| `east_asian.py` | reads Chinese, Japanese and Korean, which put no spaces around numbers |
| `east_everyday.py` | the same everyday text in Chinese, Japanese and Korean |
| `rules.py` | loads `languages/<code>/rules.py`, the code that only one language needs |
| `light.py` | Normox with NumPy instead of PyTorch, for the demo |
| `score.py` | the test sentences and the real sentences kept apart |
| `run.py`, `server.py`, `worker.py` | training on one or several PCs |
| `page/index.html` | the training page |
| `demo/` | the page that reads text in the browser |

Normox reads the letters of the sentence once (2 transformer layers, width 256) and the letters of each option with a
small convolution network. The score of an option is the dot product of the two. Options are read as letters, so a new
unit or a new language needs no change in the model. Each language has its own model. A release stores each weight in 8
bits with one scale for each row, and the reader turns them back into 32 bits: 2.5 MB instead of 10, with the same results.

## What the code reads and what the model picks

The code finds a number and lists every right way to say it; the model picks by the sentence. Where only one way is right,
the code says it and the model is not asked: "294/20", "100x100x2", a Czech year, "LibreOffice 5.2". The shapes are the same
in every language and are in `shapes.py`. The words for them ("krát", "na", "mal") and the forms that grow together with a
number ("szesnasto-", "dvou-") are data in `additions.json`.

A number that is a part of a name ("CO2", "MP3") stays as it is. The speech program knows such names.

## Short forms

"woj." is "województwo", "województwa" or "województwie". The words are data in `shorts.json`, each with its 6 or 12 cases
or the 11 forms of an adjective. A small table picks the form from the words before and after and from their endings. It is
no part of Normox, so a new word needs no training of the model. `python -m mimvox_normalizer.case_training pl <text.parquet>`
makes the table: it takes places where people wrote the word in full, so the text itself says which form is right.
For words that Normox has learned too, such as "м." and "ul.", both have a say.

## Training pairs

- Digits appear in the pairs about as often as people write them in the same place. Otherwise the model learns that
  "1 раз" is common because "один раз" is.
- A number is swapped for another only where grammar leaves exactly one way to say it.
- The writer's own digits teach too: in "у 2014 році" the word "році" gives the case of the number.
- Sometimes that word goes after it has given the case: "у 2014 році" becomes "у 2014", "о сьомій годині" becomes "о 7:00".
- Two numbers that share a noun share its form: "2-3 години", "між 1939 і 1945 роками". The reader keeps to it: the model
  picks for each end, and then the pair gets the one form (table) that both ends can have, the best of the two shares
  together (`Reader._agree`), so "6-12 м/мин" is never "шесть двенадцати".
- Nobody writes a page, a section or the cell of a table in words, so these come from digits (`digits.py`). What stands
  beside the number tells how to read it: "ст. 332", "2.1. Вступ", "вул. Тургенівська, 28", "Windows 10". The reader finds
  these places itself, so the model learns them as it will see them.
- "One" is often a pronoun ("один до одного"), so it becomes "1" only before words that mostly follow a one.

## Training on several PCs

A round takes 5 seconds. Every PC starts it with the same weights, trains alone, and sends its weights back; the new
weights are the average, weighted by how much each PC trained. The card does not wait for the network: it goes on
while the weights travel, and those steps are added to the average when it arrives. Sending gradients at every step
would need a much faster network than a home has, and the same library on every card. A PC that does not answer is
left out of the round. Work that arrives late is not lost, it goes with the next round, and a PC with a slow network
sends earlier.

With `--share` anyone in the local network can open the page, which only shows things. To train, a PC needs the secret
word that is made new for each run. Nothing is encrypted, so use `--share` only in your own network.

## Results for Ukrainian

The test sentences were written for this project. The 3,000 real sentences come from text that was not used in training,
and count as right only if every word matches the writer's.

| | Trained on | Test sentences | Real sentences | One sentence, 1 / 4 threads |
| --- | --- | --- | --- | --- |
| First version, 4 layers | RTX 4070 and RX 9070 XT, 27 minutes | 230 of 267 | 92.4 % | 9.8 / 5.6 ms |
| This version, 2 layers | RTX 4070, RX 9070 XT and GTX 1650, 37 minutes | 258 of 267 | 92.3 % | 7.9 / 3.0 ms |
| This version in 8 bits | | 257 of 267 | 91.0 % | 7.9 / 3.0 ms |

The new pairs brought times (21 to 31 of 31), years (24 to 33 of 34) and ranges (11 to 15 of 16). On the real sentences
the two versions differ in about 120 of 3,000, half each way, and most of these are the writer's own slips, such as "40
вміє щось робити" for the bird "сорока". So that number shows little more.

A bare "1" is a count ("1 донька" is "одна"), and "1-ша" is "перша", except before words that people number: "1 вересня",
"1 клас", "1 місце". Known weak points: fractions, which have one form only
("1/2 склянки" is always "одна друга"), and the case of money and percent after a verb or a
noun ("бракує 200 грн", "знижку 15 %").

### A second opinion beside the model

Ukrainian also has rules that pick the form (`choose.py`, with its word lists in `choose.json`). They look at the noun
after a number and the word that governs it. Where the model is nearly certain, its form stands. Where the two differ
otherwise, both are offered: the model's form first, or that of the rules if the model is weak. The model stays, as it
reads more of the writers' own words right than the rules alone.

Some signs mean two things: "20.09" is a date or a fraction. `doubts.py` writes such a sign as its other meaning, the
text is read again, and where the words differ both readings are options of one `Piece`. At most 8 signs of a text are
read again. A language takes part through `Rules.second` and `Rules.others`; the other languages have neither.

On 228 web lines that nobody had read before, 95.2 % had nothing wrong or unread, and 96.5 % with the options counted.
Version 0.10.0 has 90.4 % and 94.7 % on the same lines. With so few lines the first number may lie between 92 and 98 %.
A model trained again on 572,000 pairs was no better: of 5,997 sentences it put 45 right and 39 wrong.

## Results for Czech, Polish and German

Czech and German write an ordinal with a full stop ("3. místo", "am 3. Oktober"), so "3." before a word is an ordinal
and before a capital letter it may also end a sentence. German groups thousands with a full stop ("50.000") and says a
year as "neunzehnhundertfünfundachtzig". Czech and German say the hour of a time as a count ("v devět třicet", "um sieben
Uhr fünfzehn"), and the program says it, since the form never changes. Each model was trained from zero (Czech and Polish
7.5 passes, German 5), and then 2 more passes at half the rate on pairs with mistakes of the pair builder fixed, on the
same three cards, about 9 minutes each. The Czech model then had 1.5 more passes at a lower rate on pairs that also
take the writer's digits (`digits.py`), about 17 minutes on the RX 9070 XT and the GTX 1650. The same for Polish and
Russian read more web lines right but lost on the test sentences, so their models stayed.

| | Test sentences | Real sentences | One sentence, 1 / 4 threads |
| --- | --- | --- | --- |
| Czech, 8 bits | 85 of 86 | 90.5 % | 5.1 / 2.8 ms |
| Polish, 8 bits | 79 of 82 | 87.3 % | 4.8 / 2.7 ms |
| German, 8 bits | 76 of 78 | 94.6 % | 5.4 / 3.0 ms |

The test sentences were written for this project and have not yet been checked by people who speak these languages.
A lone "I" is also the Polish word "and". `languages/pl/rules.py` takes it as a number by the words beside it ("I wojna
światowa", "klasa I", "Jan Paweł I", "I i II etap") and leaves it as it is at the start of "I poszedł" and in names such
as "Tom I Jerry". Where neither side tells, it stays unread.

Training longer gives little: the held-out pairs stop improving after about 5 passes. Of the places that are still
wrong, about a third the sentence does not decide, and about a quarter carry a wrong answer from the writer.

## Results for Russian, Spanish, Italian, Portuguese and French

Russian works like Ukrainian: the model picks among six cases and three genders. The hour of a time is a count in the
case of the sentence ("до 18:00" is "до восемнадцати"), and "г." is a year after a number from 1000 to 2100 and grams after
any other. People almost always write dates in digits, so few pairs taught them. Now the word before a date gives its
case: "14 октября" is "четырнадцатого", "на 14 октября" is "четырнадцатое". The year after a month is said by the program.

The other four need the model less, because most of their numbers have one form. It learns "1" and the numbers that end
in one ("21 pages" is "vingt-et-une pages"), the Spanish and Portuguese hundreds and the Portuguese two, which take the
gender of the noun, and the ordinals ("1.º", "2ª", "1er", "3e"). Articles in the text tell the gender of a noun: a word that
mostly follows "las" is feminine, so "200 personas" teaches "doscientas" even though the writer used digits.

What has one reading is said by the program: Roman numerals after a noun ("siglo XXI", "Louis XIV"), times ("9h30" is
"neuf heures trente"), money with cents ("R$ 12,50" is "doze reais e cinquenta centavos") and millions of money ("3 millones
de €").

Each model was trained from zero on the same three cards, Russian in 5 passes and the others in 6, in 18 to 33 minutes.
Spanish then had 2 more passes at half the rate on better pairs, and Russian 4.

| | Test sentences | Real sentences | One sentence, 1 / 4 threads |
| --- | --- | --- | --- |
| Russian, 8 bits | 139 of 140 | 93.3 % | 4.5 / 2.8 ms |
| Spanish, 8 bits | 103 of 103 | 98.5 % | 7.2 / 4.1 ms |
| Italian, 8 bits | 97 of 97 | 98.6 % | 6.8 / 3.8 ms |
| Portuguese, 8 bits | 99 of 100 | 98.4 % | 6.6 / 3.7 ms |
| French, 8 bits | 96 of 96 | 98.7 % | 6.1 / 3.4 ms |

The numbers of the last four say less than they seem to: only 20 % (French) to 61 % (Portuguese) of the places in their
real sentences leave a choice, against 97 % in Russian. The test sentences were written for this project, the same ones
guided the corrections, and people who speak these languages have not yet checked them. "Завтра будет 31
августа." names the day and gets a nominative, and "Встреча будет 31 августа" says when and gets a genitive.

## Results for English, Turkish and Indonesian

These three leave little to choose, so most of the work is in the rules.

English has two questions for the model. "1995" is "nineteen ninety-five" as a year and "one thousand nine hundred
ninety-five" as a count, and a unit before a noun stays singular: "a five kilometer run". The program says dates ("May 5"
is "May fifth"), decades, money and ranges of years.

Where no noun follows the unit the program picks the plural itself, also when the full stop of the unit ends the sentence:
"90 min. Then" is "ninety minutes". The training pairs are single sentences, so the model has never seen a unit with
another sentence after it, and took the next word for the noun in 263 of 718 such places of web text.

The training pairs have years only after words such as "in" and "since", so the model read "The 1982 election" as a count.
Now `languages/en/rules.py` decides it. Four digits from 1100 to 2099 without a comma are a year, except before a unit or
before what people count ("1250 votes", "1500 new jobs"). Between 1901 and 2060 only clear counts are left, such as "1995
people", because web text hardly has others without a comma. The model is asked only where code or signs stand beside the
number. A season such as "2014-15" is "twenty fourteen fifteen", and "1914-18" is "nineteen fourteen to eighteen".

Turkish puts the ending of a number after an apostrophe, and the program gives it the sounds of the last word: "1990'da"
is "bin dokuz yüz doksanda", "5 km'de" is "beş kilometrede". The model decides one thing only: whether "5." is "beşinci" or
the end of a sentence. Few writers end a sentence with a number in words, so the pair builder joins such a sentence with the
next one.

Indonesian has one way to say each number. In 10,170 places of real text none had a choice, so there is no model. Roman
numerals are the exception, "pihak III" is "ketiga" and "tingkat II" is "dua", and rules on the word before decide it. Most
misses on real sentences are there: the pair builder writes "kedua" as "II" also where no writer would.

Both models were trained from zero on the same three cards, English in 6 passes and 4 minutes, Turkish in 10 passes and
1.5 minutes.

| | Test sentences | Real sentences | One sentence, 1 / 4 threads |
| --- | --- | --- | --- |
| English, 8 bits | 130 of 130 | 99.0 % | 5.8 / 3.4 ms |
| Turkish, 8 bits | 136 of 136 | 97.9 % | 5.7 / 3.3 ms |
| Indonesian, no model | 116 of 116 | 94.3 % | |

Only 25 % of the places in the English real sentences leave a choice, and 5 % in the Turkish ones. The test sentences were
written for this project, the same ones guided the corrections, and people who speak these languages have not yet checked
them.

## Results for Chinese, Japanese, Korean and Hindi

None of the four has a model. The word next to a number decides how it is said, and rules know these words.

Chinese, Japanese and Korean put no spaces around numbers, so they have a reader of their own, `east_asian.py`, and the
rules of each language build on it. Chinese says 2 as "二" or "两" by the next word ("二楼", "两个人"), and years digit by
digit. Korean has two sets of numbers: "3명" is "세 명" and "3층" is "삼층". Japanese numbers become kanji, and the one who
speaks knows that "一人" is "ひとり".

Hindi goes through the same code as the languages with spaces. Its rules add ordinals ("5वीं" is "पाँचवीं"), the time with
"बजे", telephone numbers, and years in hundreds: "1947" is "उन्नीस सौ सैंतालीस".

The rules were measured in three ways. The second and third use web text from FineWeb-2. One half of it served to find
faults, and the scores below are from the other half. Nobody had read that half before, but counts of words from all of
the text had helped to choose the first rules.

1. Test sentences, written for this project.
2. Numbers that writers spelled out. A separate script turns "세 명" into "3명", the program reads that, and its answer is
   compared with what the writer wrote.
3. 250 random sentences with digits per language. A language model that did not know the rules read each sentence beside
   its reading and marked every fault.

| | Test sentences | Writers' own words | Sentences without a fault | Without a serious fault |
| --- | --- | --- | --- | --- |
| Japanese, no model | 83 of 83 | 99.9 % of 3,148 | 96 % | 98 % |
| Korean, no model | 84 of 84 | 93.5 % of 2,135 | 94 % | 97 % |
| Hindi, no model | 81 of 81 | 99.6 % of 15,934 | 93 % | 98 % |
| Chinese, no model | 89 of 89 | 98.8 % of 9,444 | 90 % | 96 % |

A serious fault gives the listener a wrong meaning. The last two columns were counted before the faults they showed were
corrected, so they are a little lower than today's program. In the second column, Korean loses most where writers use
both kinds of numbers ("2단계" is "두 단계" or "이단계") and where "열" is no number but "heat". "二百" and "两百" count as
the same.

Known weak points: numbers that are names ("91" of a website is "九一", "860棋牌"), codes without a word such as "电话"
before them, "2" after the name of a film or a game, which is "二" and not "两", sets and steps in Korean ("4세트" is the
fourth set or four sets), and a verse of a Hindi holy book written as "2-29", which is read as a range.

## A test on web lines nobody had read

The test sentences were written for this project, and the real sentences are read by the same code that made their
answers. So the 16 languages of that time were also tested on 300 random web lines each, drawn before any fault was looked for and
read by nobody while the code was fixed. Two writers wrote the right readings apart from each other, and only the places
where they agreed count; codes, telephone numbers and names with a number ("CO2", "MP3") are left out.

| | 0.5.2 | This version | | 0.5.2 | This version |
| --- | --- | --- | --- | --- | --- |
| Czech | 65.8 % | 83.8 % | French | 92.4 % | 94.4 % |
| Polish | 62.5 % | 70.5 % | English | 91.8 % | 92.9 % |
| Russian | 76.7 % | 80.6 % | Italian | 93.1 % | 94.7 % |
| German | 81.8 % | 91.1 % | Turkish | 95.4 % | 97.2 % |
| Ukrainian | 82.1 % | 84.3 % | Indonesian | 95.8 % | 97.0 % |
| Portuguese | 89.1 % | 91.5 % | Japanese | 96.2 % | 96.6 % |
| Hindi | 91.8 % | 91.8 % | Korean | 96.5 % | 96.8 % |
| Spanish | 92.7 % | 95.5 % | Chinese | 94.9 % | 94.9 % |

All together 87.5 % rose to 90.9 %: 153 lines read right that were wrong, 3 the other way, all three a wrong case from the
new Czech model. Of what is still wrong, most is code: the right reading is not among the options at all. The models of
Polish, Russian, Czech and Ukrainian make most of the rest, and most of those are faults the code could prevent: the two
ends of a range chosen apart ("6-12 м/мин"), and a case where nothing asks for one ("Boże Ciało 2021", "Opinie (0)").

The real sentences of the tables above are chosen by the short forms a language knows, so they changed with this version
and are not the same sentences as before.

## Vietnamese, by rules alone

Vietnamese words do not bend, so its tables and rules were written without training text. What makes it hard is how people
write: "2tr5" is two and a half million, "7g" is seven o'clock or seven grams, "3/4" is a date or a fraction, and "e" in a
chat is "em". An Opus model wrote two sets of 300 everyday sentences. The rules were frozen before each set was read, and
other Opus agents judged the readings beside those of a simple reader based on num2words, without knowing which was which.
A sentence counts when nothing in it is wrong or unread.

| | Vietnamese rules | Simple reader |
| --- | --- | --- |
| First set | 94.3 % | 27.7 % |
| Second set, after the faults of the first were fixed | 96.0 % | 35.0 % |

26 sentences of the second set are close to older ones; without them it is 95.6 %. The faults of the second set are fixed
too, except a mail address, which stays as it is written in every language. No person who speaks Vietnamese has checked the
readings.

Then the rules met random lines of FineWeb-2, 300 at a time, with one marked number each. Two Opus agents wrote the right
answers apart from each other. The whole lines were read by one model that knew what it was reading.

| | Marked number | Whole line |
| --- | --- | --- |
| First lines, rules of the table above | 281 of 288 (97.6 %) | 284 of 300 (94.7 %) |
| New lines, same rules | 268 of 276 (97.1 %) | 282 of 300 (94.0 %) |
| New lines, after the faults of the first lines were fixed | 268 of 276 (97.1 %) | 285 of 300 (95.0 %) |

So the fixes hardly change numbers. They help words that only look like short forms: "a" in an English sentence was "anh",
"GD&ĐT" was "GDvàĐT", and "ĐT" before a team was "điện thoại". Of 7450 new lines without a digit 5.5 % are changed. Among the
first 150 of these 9 have a wrong change, and about 16 had one before. The faults of the new lines were fixed after this
count, and no new lines were read since.

## Fifteen languages more, by rules alone

These languages share one small runner, `steps.py`: a language gives a list of patterns with what to say for each, and
the first that finds a place takes it. One Opus agent wrote the rules of each language, with 300 lines of FineWeb-2 to
look at. The rules were frozen, read texts nobody had looked at, and their faults were fixed. Then they were frozen
again and read other unseen texts for the table: 50 everyday sentences, written by other agents, and 150 web lines.
Another Opus agent judged them, a text counting as right when nothing in it is wrong or unread. In 16 of the 200 texts
of each language one digit was read wrong on purpose. The judges caught all 240, and they are left out of the counts.

| | Sentences | Web lines |
| --- | --- | --- |
| Assamese | 98 % | 98 % |
| Bengali | 98 % | 99 % |
| Burmese | 98 % | 99 % |
| Cantonese | 96 % | 97 % |
| Gujarati | 100 % | 99 % |
| Khmer | 96 % | 98 % |
| Lao | 98 % | 95 % |
| Malay | 98 % | 94 % |
| Marathi | 96 % | 99 % |
| Nepali | 98 % | 99 % |
| Odia | 93 % | 99 % |
| Persian | 93 % | 97 % |
| Punjabi | 96 % | 99 % |
| Thai | 100 % | 97 % |
| Urdu | 98 % | 99 % |

Persian and Odia are below 95 % on sentences, with three faults each in 46 sentences, and Malay is on web lines. After
this test only the sign of the power of glasses ("-2.25") was put right, in Persian, Urdu, Assamese and Marathi. The
other faults found by it are open.

Fifty sentences can be off by six points or more, and one fault is worth two. Nobody who speaks these languages has
checked the readings, and the same kind of model wrote the rules, the sentences and the verdicts. So a word that this
model has wrong would pass. The number words are the best example. They come from Unicode's tables, and were counted in
the web texts where the rules and the tables differ. For Odia the texts were against the table in nearly every case they
could decide ("24" is "ଚବିଶ" 19 times and never "ଚଉବିଶ"), so Odia has words of its own. Unicode has none for Assamese.
All words from 11 to 99 in both languages were compared with lists on the web, and each stands in at least one. The
lists differ among themselves, most of all for 45, 65 and 99 in Odia and for 61, 71, 75, 82 and 91 to 99 in Assamese.

## Dutch, Swedish and Swahili, by rules alone

These three were made in the same way as the fifteen above. In Swedish "1" is "en" or "ett" after the noun, and in
Swahili 1 to 5 and 8 take the class of the noun, also at the end of a bigger number: "vitabu viwili", "watu ishirini na
watatu". So their rules have lists of nouns, and Swahili also looks at the verb and at a noun counted earlier.

Each blind test had 100 everyday sentences and 150 web lines nobody had looked at, with one digit read wrong on purpose
in 16 of the 250 texts. After each test but the last the faults were fixed, and the next test used other texts. Dutch
had two tests, Swedish and Swahili three. The table has the last one, and nothing was changed after it. Its judges
caught all 48 planted digits, which are left out of the counts.

| | Sentences | Web lines | All texts |
| --- | --- | --- | --- |
| Dutch | 100 % | 96 % | 98 % |
| Swahili | 98 % | 94 % | 96 % |
| Swedish | 96 % | 91 % | 93 % |

Swedish web lines had 94 %, 94 % and 91 % in the three tests, so fixing the faults found did not raise the score: other
texts bring other rare ones. Of the last 17 faults, 8 are signs with two meanings: "21 A" is a house number and was
read as ampere, "6/7" is a hair colour and was read as a date. Another 6 are short forms that are missing or guessed
wrong, such as "rv" for "riksväg". Number words that bend with the noun are a small part of the faults in all three.
In Swahili the hour is said as it is written and is not moved to the Swahili clock, which starts six hours later.

The limits are the same as above: nobody who speaks these languages has checked the readings, and the same kind of
model wrote the rules, the sentences and the verdicts.

## Norwegian, Danish, Tagalog, Kazakh, Uzbek and Bashkir, by rules alone

These six were made in the same way. Norwegian and Danish pick between two forms of "1" after the noun. Tagalog joins a
number and its noun with a linker ("limang tao") and says prices and times with English or Spanish number words. Kazakh,
Uzbek and Bashkir add endings to the number word that follow its last sound, and use ordinals for years, days and floors.
Uzbek is read in Latin and in Cyrillic letters, and Kazakh, Uzbek and Bashkir also read short Russian lines. Unicode has
no number words for Uzbek, so its rules have words of their own.

Each language had two blind tests of 100 everyday sentences and 150 web lines, with 16 digits read wrong on purpose. The
faults of the first were fixed before the second, which used other texts. The table has the second. Its judges caught all
96 planted digits, which are left out of the counts.

| | Sentences | Web lines | All texts |
| --- | --- | --- | --- |
| Bashkir | 99 % | 99 % | 99 % |
| Danish | 97 % | 96 % | 96 % |
| Kazakh | 98 % | 96 % | 97 % |
| Norwegian | 99 % | 94 % | 96 % |
| Tagalog | 95 % | 97 % | 96 % |
| Uzbek | 99 % | 95 % | 97 % |

The limits are the same as above. The Cyrillic lines of Uzbek come from the folder `uzn_Cyrl` of the same collection,
which `docs/texts.tsv` does not list. The choice between Tagalog, Spanish and English number words is the guess of the
model that wrote the rules.

## Everyday sentences that people wrote

The sentences of the tests above were written by a model. So the 25 languages that were added by rules alone since
Vietnamese were also read on sentences that people wrote for [Tatoeba](https://tatoeba.org) (CC BY 2.0), up to 100 with a
digit for each language. Judges of the same kind caught all 127 planted digits. Of the other 1,501 sentences 1,476, or
98 %, had no fault.

| | Clean | Sentences |
| --- | --- | --- |
| Assamese, Bengali, Tagalog, Thai | 100 % | 92 each |
| Nepali | 100 % | 68 |
| Dutch, Kazakh, Marathi, Norwegian, Persian, Vietnamese | 99 % | 92 each |
| Cantonese, Danish, Swedish | 98 % | 92 each |
| Swahili | 97 % | 76 |
| Malay | 89 % | 92 |

Urdu with 26 sentences and Khmer with 20 had no fault. Bashkir, Burmese, Gujarati, Lao, Odia, Punjabi and Uzbek have only
1 to 7 such sentences there, which says nothing about them. Nine of the ten faults in Malay were one sign: in Arabic
letters "٢" after a word means that the word is said twice. After the test 24 of the 25 faults were fixed, and the fixed
rules have not had a blind test of their own. Tatoeba has clean sentences with few short forms, so this says little about
careless chat messages.

## Catalan, Galician, Romanian, Bulgarian, Macedonian and Hungarian, by rules alone

These six were made in the same way. In the first five "1", "2" and sometimes the hundreds take the gender of the noun,
so their rules have lists of nouns and look at the ending of a word that is not in them. Bulgarian and Macedonian have a
form of their own for men and groups of people, and Romanian puts "de" between a number from 20 on and its noun.
Hungarian adds endings to the number word that follow its vowels, and says "két" ahead of a noun but "kettő" alone.
Unicode has no number words for Galician, so its rules have words of their own.

Each language had two blind tests with 150 web lines and 100 sentences. In the second, which is in the table, half of
the sentences came from a model and half from people on [Tatoeba](https://tatoeba.org) (CC BY 2.0). The faults of the
first test were fixed before the second, which used other texts. In 16 of the 250 texts a digit was read wrong on
purpose. The judges caught all 96, which are left out of the counts.

| | Sentences | Web lines | All texts |
| --- | --- | --- | --- |
| Bulgarian | 98 % | 94 % | 96 % |
| Catalan | 96 % | 96 % | 96 % |
| Galician | 97 % | 97 % | 97 % |
| Hungarian | 95 % | 96 % | 96 % |
| Macedonian | 94 % | 96 % | 95 % |
| Romanian | 98 % | 95 % | 96 % |

The 283 sentences of people had 6 faults, so 98 % of them were clean. The second test found 58 faults, and all of them
were fixed after it. The fixed rules have not had a blind test of their own, so the table is the score from before the
fixes. The other limits are the same as above.

## Tamil, Telugu, Kannada, Malayalam, Georgian and Mongolian, by rules alone

These six were made in the same way. In all of them a case ending grows into the number word, so the rules join an
ending behind the digits to it and set the form that the word needs. Telugu and Kannada have number words of their own
for people. Georgian counts in twenties, and its number loses a vowel ahead of a noun in some cases. Mongolian has one
form ahead of a noun and another alone. Unicode has no number words for Mongolian, so its rules have words of their own.

Each language had two blind tests with 150 web lines and 100 sentences. The faults of the first test were fixed before
the second, which is in the table and used other texts. Few sentences of people in these languages have a number on
[Tatoeba](https://tatoeba.org) (CC BY 2.0), so only 35 of the 600 came from people and a model wrote the others. In 16
of the 250 texts a digit was read wrong on purpose. The judges caught all 96, which are left out of the counts.

| | Sentences | Web lines | All texts |
| --- | --- | --- | --- |
| Georgian | 93 % | 96 % | 94 % |
| Kannada | 98 % | 95 % | 96 % |
| Malayalam | 96 % | 98 % | 97 % |
| Mongolian | 94 % | 96 % | 95 % |
| Tamil | 99 % | 98 % | 98 % |
| Telugu | 93 % | 97 % | 95 % |

The second test found 56 faults, and all of them were fixed after it. The fixed rules have not had a blind test of
their own, so the table is the score from before the fixes. The other limits are the same as above.

## The last seventeen languages, by rules alone

Arabic, Basque, Belarusian, Bosnian, Croatian, Estonian, Finnish, Greek, Hebrew, Icelandic, Latvian, Lithuanian,
Maltese, Serbian, Slovak, Slovenian and Welsh complete the 70 languages. They were made in the same way, and most are
harder: the number itself takes the case and the gender that the sentence asks for. The rules look at the word ahead of
the number and at the ending of the noun behind it. Serbian is read in both of its alphabets, and the words put in are
in the letters of the text around them.

In Estonian, Latvian and Lithuanian lists of words written by hand were not enough. So the web text was searched for
numbers that the writers had spelled out, and the case after each verb, preposition and noun was counted. These counts
are in the additions of the language. For Estonian they are small weights for the words around the number. On web text
that was kept apart, the reading gave the writer's own form in 85 % of the places instead of 79 % in Estonian, in 95 %
instead of 91 % in Latvian and in 87 % instead of 84 % in Lithuanian.

Each language had blind tests with 150 web lines and 100 sentences, of which 2 to 50 came from people on
[Tatoeba](https://tatoeba.org) (CC BY 2.0) and the others from a model. The faults of a test were fixed before the next,
which used other texts. The table has the second test. Belarusian, Estonian, Latvian and Lithuanian got one or two more
with new web lines, and their column has the last one. In 10 or 16 of the texts of a test a digit was read wrong on
purpose. The judges caught all but 2 of the 332, which are left out of the counts.

| | Sentences | Web lines |
| --- | --- | --- |
| Arabic | 93 % | 94 % |
| Basque | 93 % | 96 % |
| Belarusian | 71 % | 89 % |
| Bosnian | 99 % | 94 % |
| Croatian | 98 % | 93 % |
| Estonian | 87 % | 92 % |
| Finnish | 91 % | 92 % |
| Greek | 100 % | 92 % |
| Hebrew | 93 % | 94 % |
| Icelandic | 93 % | 93 % |
| Latvian | 85 % | 87 % |
| Lithuanian | 85 % | 85 % |
| Maltese | 96 % | 95 % |
| Serbian | 98 % | 94 % |
| Slovak | 89 % | 93 % |
| Slovenian | 94 % | 91 % |
| Welsh | 94 % | 96 % |

One wrong spelling of fifty and sixty made 14 of the 27 faults in the Belarusian sentences. It was fixed, but the
sentences were not tested again. Lithuanian and Latvian are the weakest: a number still gets a wrong case where the word
that asks for it is far away or unknown. After every last test most of its faults were fixed too, so the table is the
score from before those fixes. The other limits are the same as above.

## Long texts

The time for a text grows with the square of its length, and the training sentences have at most 320 letters. So the
reader gives the model a long text in parts of whole sentences. 10,000 letters take 1.5 seconds on one thread of the
processor, 12 before this.

## What the program says without the model

These are read in the same way in every language:

- "1,000,000" and "1.000.000" are both a million, also where the language groups thousands with another sign.
- "2024-05-03" is a date. "3.5.1", "192.168.0.1" and "+380 44 123 45 67" are read number by number.
- A number of nine digits or more is read digit by digit, because it is a telephone or a code: "601234567". It is a count
  if it is round, has a unit or money, or is written in groups: "250000000", "$123456789", "123,456,789".
- "=" between numbers is a word, and "-" before it is "minus": "10-3=7".
- "24/7" is two counts. "½" and "1/2" are words from the language's data.
- Letters right after the digits stand apart ("3D", "2x"), except where the language writes such words as one, as in
  German "40jährig".
- A lone letter after the digits is a unit only where people write that unit so. "6s" is six seconds, but "iPhone 6s",
  "5G", "4K" and "§ 2a" keep their letter. Czech "2017 s rodinou" and Polish "2016 w sieci" have the words "with" and
  "in", not seconds and a century, and "2015 V. Klaus" has a first name. In Polish "pkt 3. W latach" a new sentence starts.
- The full stop of "ст. 10" or "art. 5" ends no sentence, so the number after it has no capital letter.
- "&" is the language's word for "and": "Tom & Jerry" is "Tom and Jerry" and "Q&A" is "Q and A". The word after it may
  change it: Russian, Ukrainian and Hindi say the English "and" in their own letters before a Latin letter ("H&M" is
  "H энд M"), Spanish has "e" before an "i", and Italian "ed" before an "e". Japanese and Korean always say the English word.
- Links and e-mail addresses stay as they are, also with "&" in them, and so do codes of web pages such as "&nbsp;" and
  signs such as "+", "=" and "²" in "5+3=8" and "10²".
