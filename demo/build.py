"""Puts the demo together: the page, the program, the tables and the models. Run: python demo/build.py <models> <to>."""

import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
PROGRAM = HERE.parent / "src" / "mimvox_normalizer"
MODULES = ("__init__", "language", "light", "pack", "tables", "text", "written")


def build(models: Path, target: Path) -> None:
    shutil.rmtree(target, ignore_errors=True)
    (target / "models").mkdir(parents=True)
    for name in ("index.html", "worker.js", "icon.svg"):
        shutil.copy(HERE / name, target)
    with zipfile.ZipFile(target / "program.zip", "w", zipfile.ZIP_DEFLATED) as program:
        for module in MODULES:
            program.write(PROGRAM / f"{module}.py", f"mimvox_normalizer/{module}.py")
        for model in sorted(models.glob("normox-*.safetensors")):
            code = model.stem.removeprefix("normox-")
            shutil.copy(model, target / "models" / f"{code}.safetensors")
            for table in ("cldr.json", "additions.json"):
                program.write(HERE.parent / "languages" / code / table, f"languages/{code}/{table}")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
