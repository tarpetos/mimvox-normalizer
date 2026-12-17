import random

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import torch

from mimvox_normalizer.language import Language

torch.set_num_threads(2)

SENTENCES = [
    "У шістнадцятому столітті тут стояла невелика фортеця.",
    "На зборах було сто двадцять п'ять людей з усього міста.",
    "Він заплатив двадцять гривень за квиток на автобус.",
    "Вона прожила в цьому будинку п'ять років і поїхала.",
    "Ми зустрілися у двадцять першому столітті на півночі.",
    "Завод збудували за три роки на краю великого міста.",
    "Потяг приїхав о сьомій годині ранку без запізнення.",
    "До школи залишалося два кілометри по старій дорозі.",
    "У дві тисячі чотирнадцятому році він повернувся додому.",
    "За десять хвилин вони дійшли до мосту через річку.",
]


@pytest.fixture(scope="session")
def uk():
    return Language("uk")


@pytest.fixture(scope="session")
def texts(tmp_path_factory):
    """A small parquet file like the real ones: many sentences, some with digits of the writer."""
    path = tmp_path_factory.mktemp("texts") / "texts.parquet"
    rng = random.Random(0)
    digits = [
        "У 16 столітті було так само.",
        "Було 125 людей і 20 грн у касі.",
        "За 5 років і 3 роки по тому все змінилося.",
    ]
    digits += ["У 2014 році тут було 10 хвилин тиші.", "На 5-й день о 7-й годині ранку вони пішли."]
    documents = ["\n".join(rng.choices(SENTENCES + digits, k=6)) for _ in range(400)]
    pq.write_table(pa.table({"text": documents}), path, row_group_size=100)
    return path
