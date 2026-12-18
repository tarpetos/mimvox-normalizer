"""The command line: normalizer <command>."""

import argparse
import json
import os
import secrets
import socket
import sys
import threading
import time
from dataclasses import replace
from pathlib import Path

import torch

from . import corpus, graphics, pack, score, tables
from .language import LANGUAGES, Language
from .model import Normalizer, Size, about, carry, load, save
from .pack import Letters, Pairs
from .run import Run, Settings
from .server import Server
from .text import Reader
from .worker import join


def reader(path: Path, code: str) -> Reader:
    language = Language(code)
    if not language.needs_model:
        return Reader(language)
    model, letters = load(path)
    return Reader(language, model, Letters(letters))


def fetch(args: argparse.Namespace) -> None:
    folder = args.data / "cldr"
    tables.fetch(args.code, folder)
    target = LANGUAGES / args.code
    tables.write(args.code, folder, target / "cldr.json")
    if not (more := target / "additions.json").exists():
        more.write_text("{}\n", "utf-8")
    print(f"wrote {target / 'cldr.json'}")


def prepare(args: argparse.Namespace) -> None:
    code, folder = args.code, args.data / args.code
    counts = folder / "counts.pkl"
    if not counts.exists():
        corpus.count(code, args.text, counts, processes=args.processes)
    for name, source, most in (("held", args.held, 400_000), ("train", args.text, args.most)):
        pairs = folder / f"{name}.jsonl"
        written = corpus.build(code, source, counts, pairs, most, change=name == "train", processes=args.processes)
        print(f"{name}: {written:,} sentences", flush=True)
    letters = Letters.of(folder / "train.jsonl")
    (folder / "letters.json").write_text(json.dumps(letters.letters, ensure_ascii=False), "utf-8")
    for name in ("held", "train"):
        packed = pack.pack(folder / f"{name}.jsonl", Language(code), letters)
        packed.save(folder / f"{name}.npz")
        print(f"{name}: {len(packed.places):,} places to choose at", flush=True)


def lan_address() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        # No packet is sent: this only asks the system which address leads to the local network.
        probe.connect(("192.168.0.1", 9))
        return probe.getsockname()[0]


def train(args: argparse.Namespace) -> None:
    data, code = args.data / args.code, args.code
    letters = json.loads((data / "letters.json").read_text("utf-8"))
    torch.manual_seed(0)
    size = Size(len(letters) + 2, args.width, args.layers)
    if args.start:
        if (language := about(args.start)["language"]) != code:
            sys.exit(f"{args.start} reads {language}, not {code}.")
        old, old_letters = load(args.start)
        size = replace(old.size, letters=size.letters)
    model = Normalizer(size)
    if args.start:
        carry(model, letters, old, old_letters)
    places = int(len(Pairs.load(data / "train.npz").places) * args.epochs)
    every = max(1, round(120 / args.seconds))
    settings = Settings(code, vars(model.size), places, args.seconds, rate=args.rate, check_every=every)
    files = {"train": data / "train.npz", "held": data / "held.npz", "letters": data / "letters.json"}
    vector = torch.nn.utils.parameters_to_vector(model.parameters()).detach().numpy()
    folder = args.runs / (args.name or f"{code}-{time.strftime('%Y%m%d-%H%M%S')}")
    run = Run(folder, settings, vector, files)

    def keep(run: Run) -> None:
        torch.nn.utils.vector_to_parameters(torch.from_numpy(run.weights), model.parameters())
        save(model, letters, folder / "normox.safetensors", language=code, trained=str(run.trained))

    token = os.environ.get("NORMALIZER_TOKEN") or secrets.token_urlsafe(16)
    server = Server(("0.0.0.0" if args.share else "127.0.0.1", args.port), run, token, keep)  # noqa: S104
    threading.Thread(target=server.serve_forever, daemon=True).start()
    address = f"http://{lan_address() if args.share else 'localhost'}:{args.port}"
    print(f"Training page: {address}/")
    if args.share:
        print(f"To add another PC, run there: uv run --no-sync normalizer join {address} {token}")
    print(f"{vector.size:,} parameters, {places:,} places to train on", flush=True)
    join(f"http://127.0.0.1:{args.port}", token)
    keep(run)
    print(f"Finished: {folder / 'normox.safetensors'}")
    if args.stay:
        print("The page stays open until Ctrl+C.", flush=True)
        threading.Event().wait()


def check(args: argparse.Namespace) -> None:
    one = reader(args.model, args.code)
    read, plain = one.read, one.language.plain
    result = score.check(read, LANGUAGES / args.code / "test.txt", plain)
    for sentence in result.sentences:
        if not sentence["good"]:
            print(
                f"[{sentence['kind']}] {sentence['text']}\n    says: {sentence['said']}\n    want: {sentence['want']}"
            )
    print(f"\nTest sentences: {result.right}/{result.total} ({score.by_kind(result)})")
    if 100 * result.right < args.at_least * result.total:
        sys.exit(f"Fewer than {args.at_least} % of the test sentences are right.")
    if (pairs := args.data / args.code / "held.jsonl").exists():
        sentences = score.held_out(pairs, set(one.language.short))
        right, wrong = score.compare(read, sentences, plain)
        for text, said, want in wrong[: args.show]:
            print(f"\n  text: {text}\n  says: {said}\n  want: {want}")
        print(f"Real sentences kept apart: {right}/{len(sentences)} = {right / max(1, len(sentences)):.1%}")


def shrink(args: argparse.Namespace) -> None:
    model, letters = load(args.model)
    kept = {key: value for key, value in about(args.model).items() if key in {"language", "trained"}}
    save(model, letters, args.out, args.bits, **kept)
    print(f"{args.out}: {args.out.stat().st_size / 1e6:.1f} MB")


def say(args: argparse.Namespace) -> None:
    print(reader(args.model, args.code).read(" ".join(args.text)))


def speed(args: argparse.Namespace) -> None:
    """How fast one processor core and four of them read, with the model loaded."""
    shorts = set(Language(args.code).short)
    sentences = [text for text, _ in score.held_out(args.data / args.code / "held.jsonl", shorts, 2000)]
    letters = sum(map(len, sentences))
    for threads in (1, 4):
        torch.set_num_threads(threads)
        one = reader(args.model, args.code)
        one.read(sentences[0])
        begun = time.perf_counter()
        for sentence in sentences:
            one.read(sentence)
        took = time.perf_counter() - begun
        each = took / len(sentences) * 1000
        print(f"{threads} threads: {each:.1f} ms a sentence, {letters / took:,.0f} letters a second")


def main() -> None:
    parser = argparse.ArgumentParser(prog="normalizer", description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"), help="folder for texts and training pairs")
    commands = parser.add_subparsers(required=True, metavar="command")

    def command(
        name: str, action: object, text: str, *, model: bool = False, code: bool = True
    ) -> argparse.ArgumentParser:
        one = commands.add_parser(name, help=text, description=text)
        one.set_defaults(action=action)
        if model:
            one.add_argument("model", type=Path, help='normox.safetensors, or "-" for a language without a model')
        if code:
            one.add_argument("code", help="language code, for example uk")
        return one

    command("fetch", fetch, "read the Unicode tables of a language into languages/<code>/cldr.json")
    one = command("prepare", prepare, "make training pairs from real text")
    one.add_argument("--text", type=Path, required=True, help="parquet file with a column 'text', for training")
    one.add_argument("--held", type=Path, required=True, help="another such file, kept apart for checking")
    one.add_argument("--most", type=int, default=5_000_000, help="training sentences")
    one.add_argument("--processes", type=int, default=8)
    one = command("train", train, "train a model and show the training page")
    one.add_argument("--epochs", type=float, default=2.0, help="how many times to go through the training pairs")
    one.add_argument("--start", type=Path, help="normox.safetensors to train on from, instead of from the beginning")
    one.add_argument("--rate", type=float, default=Settings.rate, help="highest learning rate")
    one.add_argument("--width", type=int, default=256)
    one.add_argument("--layers", type=int, default=2)
    one.add_argument("--seconds", type=float, default=5.0, help="training between two averages of the PCs")
    one.add_argument("--share", action="store_true", help="open the page to the local network and let other PCs join")
    one.add_argument("--port", type=int, default=8765)
    one.add_argument("--runs", type=Path, default=Path("runs"))
    one.add_argument("--name", help="name of the run's folder")
    one.add_argument("--stay", action="store_true", help="keep the page open after the end")
    one = command(
        "join", lambda a: join(a.url, a.token, a.name), "train on this PC for a run on another PC", code=False
    )
    one.add_argument("url")
    one.add_argument("token")
    one.add_argument("--name", default="", help="name of this PC on the page")
    one = command("check", check, "test a model", model=True)
    one.add_argument("--show", type=int, default=10, help="wrong real sentences to show")
    one.add_argument(
        "--at-least", type=float, default=0, metavar="PERCENT", help="fail below this share of test sentences"
    )
    one = command("shrink", shrink, "write a model in fewer bits for each weight", model=True, code=False)
    one.add_argument("out", type=Path)
    one.add_argument("--bits", type=int, choices=(16, 8), default=16)
    one = command("say", say, "read one text", model=True)
    one.add_argument("text", nargs="+")
    command("speed", speed, "measure speed on the processor", model=True)
    command(
        "card",
        lambda _: print(graphics.name(), graphics.state()),
        "show the graphics card that will be used",
        code=False,
    )
    args = parser.parse_args()
    args.action(args)
