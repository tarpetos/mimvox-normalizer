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
    model = Normox.load(Path(f"/normox/{code}.safetensors"))
    readers[code] = Reader(Language(code), model, model.letters)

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

function add(python, code) {
  if (!added.has(code)) {
    tell("Loading the model, 2.5 MB…");
    const adding = bytes(`models/${code}.safetensors`).then((model) => {
      python.FS.writeFile(`/normox/${code}.safetensors`, model);
      python.globals.get("add")(code);
    });
    adding.catch(() => added.delete(code));
    added.set(code, adding);
  }
  return added.get(code);
}

onmessage = async ({ data: { id, code, text } }) => {
  try {
    const python = await ready;
    await add(python, code);
    const from = performance.now();
    const lines = JSON.parse(python.globals.get("say")(code, text));
    postMessage({ id, lines, time: performance.now() - from });
  } catch (error) {
    postMessage({ id, error: String(error.message ?? error) });
  }
};
