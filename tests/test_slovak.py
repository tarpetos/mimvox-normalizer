"""What people write in Slovak chats, adverts, notes and news."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("sk"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("2 študenti a 2 študentky", "Dvaja študenti a dve študentky"),
        ("Hľadáme 3 vodičov", "troch vodičov"),
        ("3 noví kolegovia", "Traja noví kolegovia"),
        ("v posledných 5 rokoch", "posledných piatich rokoch"),
        ("za posledných 5 rokov", "posledných päť rokov"),
        ("okolo 5 hodín", "okolo piatich hodín"),
        ("v 8 z 10 prípadov", "v ôsmich z desiatich prípadov"),
        ("Po 30, 60 a 90 minútach", "Po tridsiatich, šesťdesiatich a deväťdesiatich minútach"),
        ("s 300 ľuďmi", "s tristo ľuďmi"),
        ("vo výške 21000 eur", "dvadsaťjedentisíc eur"),
        ("k 13. a 17. výročiu", "k trinástemu a sedemnástemu výročiu"),
        ("v kalendári 17., 19. i 20.6.", "sedemnásteho, devätnásteho i dvadsiateho júna"),
        ("V 4. kole s 7 bodmi", "Vo štvrtom kole so siedmimi bodmi"),
        ("od 12 týždňa", "od dvanásteho týždňa"),
        ("na 11 alebo 12 strane", "na jedenástej alebo dvanástej strane"),
        ("v 1. pol. 20. stor.", "v prvej polovici dvadsiateho storočia"),
        ("2. Takmer žiadna údržba", "Dva. Takmer"),
        ("Skončil 3. v cieli", "Skončil tretí v cieli"),
        ("Klesla o 1,8 percenta", "o jednu celú osem percenta"),
        ("Pracuje od 9 do 17 h", "od deviatej do sedemnástej hodiny"),
        ("Otvorené 8:00 - 12:00", "od ôsmej do dvanástej"),
        ("Medzi 14:00 a 15:00", "štrnástou a pätnástou"),
        ("kto ide o 6 do fitka", "o šiestej do fitka"),
        ("vzrástol o 5.", "o päť."),
        ("o 5 minút", "o päť minút"),
        ("Stál 12,-€ za kus", "dvanásť eur za kus"),
        ("35 €/noc/os.", "eur za noc za osobu"),
        ("Hlavná 21 A, Bratislava", "dvadsaťjeden A, Bratislava"),
        ("230 V zásuvka", "voltov zásuvka"),
        ("rok 2024 s nami", "dvadsaťštyri s nami"),
        ("1/3 obyvateľov", "Tretina obyvateľov"),
        ("s 5 % zľavou", "s päťpercentnou zľavou"),
        ("4 - 5 ročné deti", "Štvor až päťročné deti"),
        ("slnečný 3,5-izbový byt", "troj a pol izbový byt"),
        ("811 01 Bratislava", "Osem jeden jeden, nula jeden Bratislava"),
        ("Káva č. 3 a č. 5", "číslo tri a číslo päť"),
        ("tzv. rýchla pomoc", "akzvaná rýchla pomoc"),
        ("nwm či prídem, pls zavolaj", "eviem či prídem, prosím zavolaj"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Obliečky sú zo 100% bavlny", "Obliečky sú zo stopercentnej bavlny"),
        ("Bunda je na 100% vodotesná", "Bunda je na sto percent vodotesná"),
        ("Súhlasí 100% hostí", "Súhlasí sto percent hostí"),
        ("Kupón na 20% zľavu", "Kupón na dvadsaťpercentnú zľavu"),
        ('bicykel, 24" kolesá', "bicykel, dvadsaťštyripalcové kolesá"),
        ("max. nosnosť 90 kg, max. 2 kusy", "Maximálna nosnosť deväťdesiat kilogramov, maximálne dva kusy"),
        ("Dodanie do 3 prac. dní", "Dodanie do troch pracovných dní"),
        ("Užívajte 2-3x denne", "Užívajte dva až trikrát denne"),
        ("Zaplať do 20., prosím", "Zaplať do dvadsiateho, prosím"),
        ("Napočítaj do 10.", "Napočítaj do desiatich."),
        ("Čakám o pol 7, príď", "Čakám o pol siedmej, príď"),
        ("Žiaci z VII.B a 6.C", "Žiaci zo siedmej B a šiesta C"),
        ("Oct 5, 2020", "Piateho októbra dvetisíc dvadsať"),
        ("trailer 02:15", "trailer dve minúty pätnásť sekúnd"),
        ("vlak o 02:15", "vlak o druhej pätnásť"),
        ("Zisk 90$. 3 dni ticho", "Zisk deväťdesiat dolárov. Tri dni ticho"),
        ("cena 45.00 €, objem 2,00 L", "cena štyridsaťpäť eur, objem dva litre"),
        ("byt na 3. NP, 2+kk", "byt na treťom nadzemnom podlaží, dva plus ká ká"),
        ("š. 80 cm x v. 200 cm", "Šírka osemdesiat centimetrov krát výška dvesto centimetrov"),
        ("So 8 - 12", "Sobota od ôsmej do dvanástej"),
        ("prof. J. Malý a doc. A. Nová", "Profesor J. Malý a docentka A. Nová"),
        ("vypni to o 5 min.", "vypni to o päť minút."),
        ("Bol 5 miesto, má 2 miesta", "Bol piate miesto, má dve miesta"),
    ],
)
def test_second_round(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Čakám na 3. nástupišti", "Čakám na treťom nástupišti"),
        ("Sporím v 3. pilieri", "Sporím v treťom pilieri"),
        ("Bývam v 2. hoteli na 2. ulici", "Bývam v druhom hoteli na druhej ulici"),
        ("Píše sa to v 4. balíku", "Píše sa to vo štvrtom balíku"),
        ("Mám 1 vajce, 1 posteľ", "Mám jedno vajce, jedna posteľ"),
        ("Prišiel 1 futbalista", "Prišiel jeden futbalista"),
        ("Bolesť na 1 strane", "Bolesť na jednej strane"),
        ("Mám 2 bundy, 2 koberce a 2 skládky", "Mám dve bundy, dva koberce a dve skládky"),
        ("Treba 1. zaniesť bundu", "Treba prvý zaniesť bundu"),
        ("byt, 2/6 poschodie", "byt, druhé poschodie zo šiestich"),
        ("dobehol v čase 12:40 min.", "dobehol v čase dvanásť minút štyridsať sekúnd."),
        ("Čakali sme 3,5 hodiny", "Čakali sme tri a pol hodiny"),
        ("bicykel kúpený 6/2021", "bicykel kúpený v júni dvetisíc dvadsaťjeden"),
        ("podľa ust. § 12 zákona", "podľa ustanovenia paragrafu dvanásť zákona"),
        (
            "Otec (*3.2.1940 + 5.6.2010)",
            "Otec (narodenie tretieho februára tisíc deväťsto štyridsať, úmrtie piateho júna dvetisíc desať)",
        ),
        ("Zubár ut 4.3. o 8:00", "Zubár utorok štvrtého marca o ôsmej"),
        ("rozmery (výška x šírka)", "rozmery (výška krát šírka)"),
        ("plocha (m2)", "plocha (metre štvorcové)"),
        ("To zodpovedá 15 g cukru", "To zodpovedá pätnástim gramom cukru"),
        ("Stan pre 4", "Stan pre štyroch"),
    ],
)
def test_last_round(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Kladivo SDS max MAKITA.", "Kladivo SDS max MAKITA."),
        ("Zabudnuté heslo 0850 211 112", "Zabudnuté heslo nula osem päť nula, dva jeden jeden, jeden jeden dva"),
        ("PIN od brány 4471.", "PIN od brány štyri štyri sedem jeden."),
        ("Vyhral 5 000 korún (2. miesto).", "Vyhral päťtisíc korún (druhé miesto)."),
        ("Koniec. 2.5 Digitálny podpis.", "Koniec. Dva bodka päť Digitálny podpis."),
        ("Látka 2,2,6,6-tetrametylpiperidín.", "Látka dva, dva, šesť, šesť-tetrametylpiperidín."),
        ("Dnes je št 17:00 rodičovské združenie.", "Dnes je štvrtok sedemnásť hodín rodičovské združenie."),
        (
            "Otvorené po-pi 8-16h, so 9-12h.",
            "Otvorené pondelok až piatok od ôsmej do šestnástej hodiny, sobota od deviatej do dvanástej hodiny.",
        ),
        ("Otvorené Po - Pi 8:30 - 17:00.", "Otvorené pondelok až piatok od ôsmej tridsať do sedemnástej."),
        ("Investícia €3,5 milióna.", "Investícia tri celé päť eura milióna."),
        ("Stojí 4,9 €.", "Stojí štyri eurá deväťdesiat centov."),
        ("Cena 14.99€Do košíka.", "Cena štrnásť eur deväťdesiatdeväť centov Do košíka."),
        ("Stretnutie 16.2. (v nedeľu).", "Stretnutie šestnásteho februára (v nedeľu)."),
        ("Akcia do 31.12: mäso.", "Akcia do tridsiateho prvého decembra: mäso."),
        ("Vidíme sa 27.12 o 18h.", "Vidíme sa dvadsiateho siedmeho decembra o osemnástej hodine."),
        ("Presúvam z 13h na 14.30.", "Presúvam z trinástej na štrnástu tridsať."),
        ("Prihlášky do 15. Ďakujem.", "Prihlášky do pätnásteho. Ďakujem."),
        ("Prehra s Brightonom (0-2).", "Prehra s Brightonom (nula dva)."),
        (
            "Kartička 1234 5678 9012 3456.",
            "Kartička jeden dva tri štyri, päť šesť sedem osem, deväť nula jeden dva, tri štyri päť šesť.",
        ),
        ("Moje nové č je 0905 123 456.", "Moje nové číslo je nula deväť nula päť, jeden dva tri, štyri päť šesť."),
        ("Sieť 60HZ.", "Sieť šesťdesiat hertzov."),
        ("Mesto má 15 000 obyv.", "Mesto má pätnásťtisíc obyvateľov."),
        ("V sezóne 2018/2019 získal pohár.", "V sezóne dvetisíc osemnásť dvetisíc devätnásť získal pohár."),
        ("Skrutky x4 kusy.", "Skrutky krát štyri kusy."),
        ("Strih po–pi 9.00–17.00.", "Strih pondelok až piatok od deviatej do sedemnástej."),
    ],
)
def test_notes_tables_and_adverts(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("Kurz je Ut a Št 15.00 - 18.00", "Kurz je Utorok a Štvrtok od pätnástej do osemnástej"),
        ("kurz v Po a St", "kurz v pondelok a stredu"),
        ("stretko v pi o 19", "stretko v piatok o devätnástej"),
        ("nemysli na ne", "nemysli na ne"),
        ("koncert, pi 13. 6. v sále", "koncert, piatok trinásteho júna v sále"),
        ("tréning 16.30-18.00", "tréning od šestnástej tridsať do osemnástej"),
        ("vlak ide 6.42", "vlak ide šesť hodín štyridsaťdva minút"),
        ("hra sa o 17,30", "hra sa o sedemnástej tridsať"),
        ("od 14 do 16 nejde voda", "od štrnástej do šestnástej nejde voda"),
        ("čísla od 1 do 10", "čísla od jedného do desiatich"),
        ("príď do 6", "príď do šiestej"),
        ("volaj medzi 17-19", "volaj medzi sedemnástou a devätnástou"),
        ("správa zo sept. 2023", "správa zo septembra dvetisíc dvadsaťtri"),
        ("zavreté 25. dec. - 1. jan.", "zavreté dvadsiateho piateho decembra až prvého januára"),
        ("rodič, zač. 20. stor.", "rodič, začiatkom dvadsiateho storočia."),
        ("už v 28. tt", "už v dvadsiatom ôsmom týždni tehotenstva"),
        ("po 2. sv. vojne", "po druhej svetovej vojne"),
        ("výlet s 3.A, nie pre 4.B", "výlet s treťou A, nie pre štvrtú B"),
    ],
)
def test_days_hours_and_dates(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("chlieb 1,80, rožky 0,12", "chlieb jedno osemdesiat, rožky dvanásť centov"),
        ("visíš mi 12,50 za lístky", "visíš mi dvanásť päťdesiat za lístky"),
        ("drevo 60 €/prm", "drevo šesťdesiat eur za priestorový meter"),
        ("vajcia 10 ks/2,50 €", "vajcia desať kusov za dve eurá päťdesiat centov"),
        ("už 50 %-ná zľava", "už päťdesiatpercentná zľava"),
        ("nová 9V batéria", "nová deväťvoltová batéria"),
        ("hľadá 30r. žena", "hľadá tridsaťročná žena"),
        ("má 8-hod. prac. čas", "má osemhodinový pracovný čas"),
        ("deti 3-6 rokov a 4-6 vajec", "deti troch až šiestich rokov a štyri až šesť vajec"),
        ("pridaj 3 pol. lyžice hl. múky", "pridaj tri polievkové lyžice hladkej múky"),
        ("piecť na 180 st.", "piecť na sto osemdesiat stupňov."),
        ("riediť 1:10, TK 140/90", "riediť jeden ku desiatim, tlak sto štyridsať na deväťdesiat"),
        ("nástroj 8v1", "nástroj osem v jednom"),
        ("od p. učiteľky pre p. Nováka", "od pani učiteľky pre pána Nováka"),
        ("byt na Kpt. Jaroša 7, č. dv. 12", "byt na Kapitána Jaroša sedem, číslo dverí dvanásť"),
        ("ihrisko (do 3 km)", "ihrisko (do troch kilometrov)"),
        ("z matiky som dostal 2", "z matiky som dostal dvojku"),
    ],
)
def test_prices_sizes_and_short_forms(reader, text, said):
    assert reader.read(text) == said
