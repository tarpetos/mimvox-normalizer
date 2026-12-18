// Python and Normox run here, so that the page itself never freezes.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const START = `
import json, os, sys
os.environ["NORMALIZER_LANGUAGES"] = "/normox/languages"
sys.path.insert(0, "/normox")
from pathlib import Path
from mimvox_normalizer.language import Language
from mimvox_normalizer.light import Normox
from mimvox_normalizer.text import Reader

readers = {}

def add(code):
    path = Path(f"/normox/{code}.safetensors")
    model = Normox.load(path) if path.exists() else None
    readers[code] = Reader(Language(code), model, model and model.letters)

def say(code, text):
    lines = []
    for line in text.split("\\n"):
        lines.append([[p.said, p.written, p.options[:6]] for p in readers[code].pieces(line)])
    return json.dumps(lines)
`;

const tell = (step) => postMessage({ step });

async function bytes(path) {
  const answer = await fetch(path);
  if (!answer.ok) throw new Error(`${path}: ${answer.status}`);
  return new Uint8Array(await answer.arrayBuffer());
}

async function start() {
  tell("Loading Python, about 9 MB the first time…");
  const python = await loadPyodide();
  await python.loadPackage("numpy", { messageCallback: () => {} });
  tell("Loading the program…");
  python.unpackArchive(await bytes("program.zip"), "zip", { extractDir: "/normox" });
  python.runPython(START);
  return python;
}

const ready = start();
const added = new Map();

async function load(python, code, needsModel) {
  if (needsModel) {
    tell("Loading the model, 2.5 MB…");
    python.FS.writeFile(`/normox/${code}.safetensors`, await bytes(`models/${code}.safetensors`));
  }
  python.globals.get("add")(code);
}

function add(python, code, needsModel) {
  if (!added.has(code)) {
    const adding = load(python, code, needsModel);
    adding.catch(() => added.delete(code));
    added.set(code, adding);
  }
  return added.get(code);
}

let latest = 0;

onmessage = async ({ data: { id, code, text, needsModel } }) => {
  latest = id;
  try {
    const python = await ready;
    await add(python, code, needsModel);
    // Requests that came in meanwhile get their turn first, and only the last one is read.
    await new Promise((resolve) => setTimeout(resolve));
    if (id !== latest) return;
    const from = performance.now();
    const lines = JSON.parse(python.globals.get("say")(code, text));
    postMessage({ id, lines, time: performance.now() - from });
  } catch (error) {
    postMessage({ id, error: String(error.message ?? error) });
  }
};
