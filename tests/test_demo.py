import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent

# What demo/worker.js runs first, and a language that needs no model.
START = """
import os, sys
os.environ["NORMALIZER_LANGUAGES"] = sys.argv[1] + "/languages"
sys.path.insert(0, sys.argv[1])
import mimvox_normalizer
from mimvox_normalizer.language import Language
from mimvox_normalizer.light import Normox
from mimvox_normalizer.text import Reader
assert mimvox_normalizer.__file__.startswith(sys.argv[1])
for code in os.listdir(sys.argv[1] + "/languages"):
    Reader(Language(code), None, None).pieces("5 km, 20.09.")
print("".join(piece.said for piece in Reader(Language("id"), None, None).pieces("Rapat di lantai 3.")))
"""


def test_the_program_of_the_demo_has_every_module_it_needs(tmp_path):
    (tmp_path / "models").mkdir()
    for folder in (ROOT / "languages").iterdir():
        # The page lists a language with a model only if the model is there. An empty file is enough here.
        (tmp_path / "models" / f"normox-{folder.name}.safetensors").touch()
    subprocess.run([sys.executable, ROOT / "demo" / "build.py", tmp_path / "models", tmp_path / "site"], check=True)
    with zipfile.ZipFile(tmp_path / "site" / "program.zip") as program:
        program.extractall(tmp_path / "program")
    run = subprocess.run(
        [sys.executable, "-I", "-c", START, tmp_path / "program"], capture_output=True, encoding="utf-8", check=False
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == "Rapat di lantai tiga."
