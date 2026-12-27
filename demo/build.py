"""Puts the demo together: the page, the program, the tables and the models. Run: python demo/build.py <models> <to>."""

import json
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
PROGRAM = HERE.parent / "src" / "mimvox_normalizer"
MODULES = (
    "__init__",
    "cases",
    "east_everyday",
    "east_asian",
    "everyday",
    "joints",
    "units",
    "language",
    "light",
    "pack",
    "rules",
    "shapes",
    "slavic",
    "steps",
    "tables",
    "text",
    "written",
)


def build(models: Path, target: Path) -> None:
    shutil.rmtree(target, ignore_errors=True)
    (target / "models").mkdir(parents=True)
    for name in ("index.html", "worker.js", "icon.svg", "preview.png"):
        shutil.copy(HERE / name, target)
    with zipfile.ZipFile(target / "program.zip", "w", zipfile.ZIP_DEFLATED) as program:
        for module in MODULES:
            program.write(PROGRAM / f"{module}.py", f"mimvox_normalizer/{module}.py")
        codes = {}
        for folder in sorted((PROGRAM / "languages").iterdir()):
            needs_model = json.loads((folder / "additions.json").read_text("utf-8")).get("needs_model", True)
            model = models / f"normox-{folder.name}.safetensors"
            if needs_model and not model.exists():
                continue
            codes[folder.name] = needs_model
            if needs_model:
                shutil.copy(model, target / "models" / f"{folder.name}.safetensors")
            for part in sorted(folder.iterdir()):
                if part.suffix in {".json", ".npz", ".py"}:
                    program.write(part, f"mimvox_normalizer/languages/{folder.name}/{part.name}")
    (target / "languages.json").write_text(json.dumps(codes))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
