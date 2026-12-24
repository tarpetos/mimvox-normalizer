"""What people write in Danish chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("da"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Vi var 25. det var hyggeligt", "femogtyve. det var"),
        ("Butikken åbner kl. 9. derefter er der kaffe", "klokken ni. derefter"),
        ("Vi bor i nr. 12. Du finder det nok", "nummer tolv. Du"),
        ("I dag er det den 24. Glædelig jul!", "den fireogtyvende. Glædelig"),
        ("Betales senest den 1.", "den første."),
        ("Den 31. maj", "enogtredivte maj"),
        ("På 2. hold spiller de godt", "andet hold"),
        ("Den 3. og 4. juni er der lukket", "tredje og fjerde juni"),
        ("Hun går i 2.g og han i 7.b", "anden g og han i syvende B"),
        ("2. Hæld vand i", "To. Hæld"),
        ("Min søn er 7 år, og man skal passe på ham", "Min søn er syv år, og man skal"),
        ("Mød op man, tir og tors kl. 16", "mandag, tirsdag og torsdag klokken seksten"),
        ("Vi har ventet 1½ år i 1½ time", "halvandet år i halvanden time"),
        ("Vi mødes om en 1/2 time", "om en halv time"),
        ("Søndergade 5, st. tv, 8000 Aarhus C", "fem, stuen til venstre, otte tusind Aarhus"),
        ("Vej 3, 5230 Odense M", "tooghalvtreds tredive Odense"),
        ("St. Kongensgade 40 og Nr. Sundby", "Store Kongensgade fyrre og Nørre Sundby"),
        ("Tlf. 86123456", "Telefon seksogfirs, tolv, fireogtredive, seksoghalvtreds"),
        ("Bestil på 702 10 112", "syv nul to, et nul, et et to"),
        ("Send SMS til 1231", "til tolv, enogtredive"),
        ("Mødet er kl. 13.00-15.30", "tretten til femten tredive"),
        ("Fra 2015-2020 var han formand", "to tusind og femten til to tusind og tyve"),
        ("Du kan ringe ml. 9-12", "mellem ni og tolv"),
        ("4-vær. lejl., 9.500 kr. pr. md., dep. 3 mdr.", "per måned, depositum tre måneder."),
        ("Kr. 1.250,- afhentet", "tohundrede og halvtreds kroner afhentet"),
        ("Jeg fik den til 1/4 af prisen", "til en fjerdedel af prisen"),
        ("Fri d. 1/4", "den første april"),
        ("Kampen d. 12/5 endte 2-2", "tolvte maj endte to to"),
        ("Løb 10 km på 48:30, 5:30 min/km", "otteogfyrre tredive, fem tredive minutter per kilometer"),
        ("Bus 5C og linje M3", "fem C og linje M tre"),
        ("Lejl. m. altan v/ havnen", "Lejlighed med altan ved havnen"),
        ("Kvinde i Kbh. K el. N", "København K eller N"),
        ("Efter 14:00 er der kaffe", "Efter fjorten er"),
        ("De 30-40-årige og 10-20'ere", "tredive til fyrreårige og ti til tyvere"),
        ("Copyright 2023 Nykøbing Avis", "to tusind og treogtyve Nykøbing"),
        ("Han er min. Hun er din.", "Han er min. Hun er din."),
        ("Læs mere på dr.dk", "på dr.dk"),
        ("Vi ses tors 14. kl. 13", "torsdag den fjortende klokken tretten"),
        ("Åbent man-fre 10-17, søn lukket", "sytten, søndag lukket"),
        ("Vi har skruer, søm mm. og maling", "søm med mere og maling"),
        ("Længden er angivet i mm", "angivet i millimeter"),
        ("Kom ml. kl. 8 og 9", "mellem klokken otte og ni"),
        ("Dyr som fx Jem og Tom", "som for eksempel Jem"),
        ("Hun er på arb til 22", "på arbejde til toogtyve"),
        ("Møde i lokale 3.12 kl. 3.12", "lokale tre tolv klokken tre tolv"),
        ("Udgivet 3. maj 2021, 7.05", "enogtyve, syv nul fem"),
        ("Toget går 7.52 fra spor 3", "syv tooghalvtreds"),
        ("Festen er på 8. dæk", "på ottende dæk"),
        ("Hun bor Vestergade 19, 3. sal", "nitten, tredje sal"),
        ("5.B og hans 9. kl. på turen", "Femte B og hans niende klasse på"),
        ("Bussen kører hvert 7. min.", "hvert syvende minut"),
        ("Lej en sal på 3. min mor bor der", "min mor bor"),
        ("Et bed på 1,5 x 1,2 m", "en komma fem gange en komma to meter"),
        ("I = 3 / modstand", "er lig med tre divideret med modstand"),
        ("Brød, nu kun 39,95", "kun niogtredive femoghalvfems"),
        ("1 års garanti og 1 dags varsel", "Et års garanti og en dags varsel"),
        ("Min nye Volvo S60", "Volvo S tres"),
        ("Oplys batchnr. 12 og tel.nr. 3", "batchnummer tolv og telefonnummer tre"),
        ("Tag 2 tabl. om dagen, 37 t. pr. uge", "to tabletter om dagen, syvogtredive timer per uge"),
        ("Set oktober 16th i byen", "sekstende oktober"),
        ("Advokat Tom V. Olsen", "Tom V. Olsen"),
        ("Saldo –1.000 kr.", "minus tusind kroner"),
        ("They sold only 40% of the 32nd edition", "forty percent of the thirty-second edition"),
        ("It was released on July 31, 2020", "on July thirty-first, twenty twenty"),
        ("Han har set The Wall 3 gange i 2015", "tre gange i to tusind og femten"),
        ("iPhone 13 128 GB", "tretten, hundrede og otteogtyve gigabyte"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Pris: 219.00", "Pris: tohundrede og nitten"),
        ("5.2. Naftifin", "Fem punkt to. Naftifin"),
        ("WhitepaperPrinter19. januar", "Printer nittende januar"),
        ("SKATM-2010-21-14", "SKATM to tusind og ti, enogtyve, fjorten"),
        ("Formation 3-2-5", "tre to fem"),
        ('Drengecykel 24", 7 gear', "fireogtyve tommer, syv gear"),
        ("En pk smør", "En pakke smør"),
        ("LxBxH i cm", "Længde gange bredde gange højde"),
        ("Vi ses ma 8. marts", "mandag ottende marts"),
        ("Kommer du på lø?", "på lørdag?"),
        ("31.12: lukket", "Enogtredivte december: lukket"),
        ("Fra 1.7. gælder det", "Fra første juli gælder"),
        ("Synet til 06/2027", "til juni to tusind og syvogtyve"),
        ("22. februar - 15.00 - 17.00", "Toogtyvende februar, femten til sytten"),
        ("33,3 pg", "tre pikogram"),
        ("Himla :0)", "Himla :0)"),
    ],
)
def test_faults_of_the_blind_test(reader, text, part):
    assert part in reader.read(text)
