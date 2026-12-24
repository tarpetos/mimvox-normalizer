"""What people write in Galician chats, adverts, news and laws."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("gl"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Hai 2.201 solicitudes", "dúas mil duascentas unha solicitudes"),
        ("As 200 asistentes", "As duascentas asistentes"),
        ("1 ou 2 veces ao día", "Unha ou dúas veces"),
        ("2 pacientes ingresadas", "Dúas pacientes ingresadas"),
        ("Teño 1 problema e 1 pregunta", "un problema e unha pregunta"),
        ("durante o ano 2002 fíxose unha obra", "o ano dous mil dous fíxose"),
        ("Mira a páxina 201", "páxina douscentos un"),
        ("Un paro do 74’72 por cento", "setenta e catro coma setenta e dous por cento"),
        ("Gasolina a 1.459 €/l", "un coma catrocentos cincuenta e nove euros por litro"),
        ("Saldo: -50 €", "menos cincuenta euros"),
        ("Consumo de 5,6 l/100 km", "cinco coma seis litros por cen quilómetros"),
        ("1½ horas", "Unha hora e media"),
        ("3/4 partes do alumnado", "Tres cuartas partes"),
        ("Aberto das 9.30 ás 13.30", "das nove e media ás trece trinta"),
        ("ás 20'30 h", "vinte trinta horas"),
        ("Película de 1h45", "unha hora e corenta e cinco minutos"),
        ("Corrín en 3:48.68", "tres minutos, corenta e oito coma sesenta e oito segundos"),
        ("Copia do 2023-04-11 20:26:35", "vinte e tres, vinte vinte e seis e trinta e cinco segundos"),
        ("Data: 23deSetembrode2002", "vinte e tres de setembro de dous mil dous"),
        ("Lun-Ven 8-15h, sáb. 10-13 h", "Luns a venres oito a quince horas, sábado dez a trece horas"),
        ("s. XX e s.IX", "Século vinte e século noveno"),
        ("XXI Xornadas de Teatro", "Vixésimas primeiras Xornadas"),
        ("Vol. II, páx. 25", "Volume dous, páxina vinte e cinco"),
        ("Vive no 5º C", "no quinto C"),
        ("Estamos a 5 ºC", "cinco graos Celsius"),
        ("Pza. España, 7 - 2º esq.", "Praza España, sete, segundo esquerda"),
        ("DNI 12345678Z", "un dous tres, catro cinco seis, sete oito, Z"),
        ("Chama ao 911 se estás en EEUU", "nove un un se estás en Estados Unidos"),
        ("artigo 68.4 da Lei 2/2006", "sesenta e oito punto catro da Lei dous de dous mil seis"),
        ("840 xaponeses", "Oitocentos corenta xaponeses"),
        ("das letras galegas,17 de maio", "galegas, dezasete de maio"),
        ("10-3=7", "Dez menos tres igual a sete"),
        ("Dura 3h.", "Dura tres horas."),
        ("Tod@s os profesores/as", "Todos e todas os profesores e profesoras"),
        ("ola q fas, k tal?", "que fas, que tal?"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("As mulleres (31) e os homes (22)", "As mulleres (trinta e unha) e os homes (vinte e dous)"),
        ("Hai 14 mesas e os outros son 22.", "Hai catorce mesas e os outros son vinte e dous."),
        ("Varias novelas (2002)", "Varias novelas (dous mil dous)"),
        ("As táboas (2) e (3)", "As táboas (dous) e (tres)"),
        ("De 1 a 2 días, en 1 de cada 3", "De un a dous días, en un de cada tres"),
        ("Con 1 maleta de 1 metro", "Cunha maleta dun metro"),
        ("O xoves subiu de 1.20 a 1.35 euros", "O xoves subiu de un coma vinte a un euro con trinta e cinco céntimos"),
        ("Os 90' regulamentarios", "Os noventa minutos regulamentarios"),
        ("A II San Froilán e o II San Froilán", "A segunda San Froilán e o segundo San Froilán"),
        ("Pecha ás 13.00 horas. mañá abre.", "Pecha ás trece horas. mañá abre."),
        ("+3 graos e +200 €", "Máis tres graos e máis douscentos euros"),
    ],
)
def test_near_shapes_differ(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    "text",
    [
        "Vitamina D, plan B e talla L",
        "O valor x e o eixe x tamén",
        "A S.L. e a S.A. de Vigo",
        "O Dr. non veu",
        "CEIP, UEFA e BBC",
        "www.lugo.gal/2024",
    ],
)
def test_what_stays(reader, text):
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("lunes, 15 de mayo de 2017", "lunes, quince de mayo de dos mil diecisiete"),
        ("El 21% de la población y las mujeres", "El veintiún por ciento de la población y las mujeres"),
        ("It takes about 12.5 minutes", "It takes about twelve point five minutes"),
        ("Visita La Rioja e El Bierzo o 21/06", "Visita La Rioja e El Bierzo o vinte e un de xuño"),
        ("The best 25 songs of the year", "The best twenty five songs of the year"),
    ],
)
def test_sentences_of_other_languages_keep_theirs(reader, text, said):
    assert reader.read(text) == said


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("Chegará á súa 21 edición", "vinte e unha edición"),
        ("Obras por D. Charnay (1863)", "por D. Charnay"),
        ("Recepción de asistentes: 09h:00 a 16h00", "nove horas a dezaseis"),
        ("Ramana (30.12.1879-14.04.1950), que morreu", "oitocentos setenta e nove a catorce de abril de mil"),
        ("Chama forte q o timbre non vai", "forte que o timbre"),
        ("O deume 10.000 iens", "dez mil iens"),
    ],
)
def test_faults_of_the_last_check(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("o partido é ás 21:00 no bar", "ás vinte e unha no bar"),
        ("07 de maio", "Sete de maio"),
        ("Out 9, mércores", "Nove de outubro"),
        ("Vémonos xov 8 e dom 11", "xoves oito e domingo once"),
        ("Aberto lu-ve e sáb. pola mañá", "luns a venres e sábado pola"),
        ("Curso 21/22", "vinte e un vinte e dous"),
        ("Hoxe 10 km en 49:50", "corenta e nove minutos e cincuenta segundos"),
        ("aula 1.12", "aula un punto doce"),
        ("antes do 15.3", "quince de marzo"),
        ("o 31.12: pechado", "trinta e un de decembro: pechado"),
        ("2x leite", "Dúas veces leite"),
        ("o kg a 3 €, o m² vale 5 €", "o quilo a tres euros, o metro cadrado vale"),
        ("núm 5, páx 12", "Número cinco, páxina doce"),
        ("CP 15001", "Código postal un cinco"),
        ("matrícula 1234 BCD", "un dous tres catro BCD"),
        ("tarxeta 4539 1488 0343 6467", "catro cinco tres nove, un catro"),
        ("moito tqm", "quérote moito"),
        ("qingzhou fabrica de equipos de oro 241 o de planta", "douscentos corenta e un o de"),
    ],
)
def test_faults_of_real_texts(reader, text, part):
    assert part in reader.read(text)
