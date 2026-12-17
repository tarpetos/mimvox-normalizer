import io
import json
import threading
import time
import urllib.error
import urllib.request

import numpy as np
import pytest
import torch

from mimvox_normalizer import corpus
from mimvox_normalizer.language import LANGUAGES, Language
from mimvox_normalizer.model import Normalizer, Size, load, save
from mimvox_normalizer.pack import Letters, pack
from mimvox_normalizer.run import Run, Settings, Update
from mimvox_normalizer.score import examples
from mimvox_normalizer.server import Server
from mimvox_normalizer.worker import Worker, join


def settings(**more):
    return Settings(**{"language": "uk", "size": {}, "places": 100, "seconds": 0.1} | more)


def test_average_is_weighted_by_work(tmp_path):
    run = Run(tmp_path, settings(), np.zeros(2, np.float32), {})
    for name in ("one", "two"):
        run.start(run.join(name, "card").number)
    updates = [Update(0, np.float32([1, 1]), 30, 2.0), Update(1, np.float32([5, 5]), 10, 4.0)]
    threads = [threading.Thread(target=run.update, args=(update, 0, {})) for update in updates]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(5)
    assert run.weights.tolist() == [2, 2]
    assert (run.round, run.trained, run.rounds[0]["loss"]) == (1, 40, 2.5)


def test_late_and_broken_work_is_not_used(tmp_path):
    run = Run(tmp_path, settings(), np.zeros(2, np.float32), {})
    run.start(run.join("one", "card").number)
    with pytest.raises(ValueError, match="not numbers"):
        run.update(Update(0, np.float32([np.nan, 1]), 10, 1.0), 0, {})
    assert run.update(Update(0, np.float32([1, 1]), 10, 1.0), 0, {})
    assert not run.update(Update(0, np.float32([9, 9]), 10, 1.0), 0, {})
    assert run.weights.tolist() == [1, 1]


def test_a_computer_that_returns_is_the_same_one(tmp_path):
    run = Run(tmp_path, settings(), np.zeros(2, np.float32), {})
    first, other = run.join("one", "card"), run.join("two", "card")
    assert run.join("one", "card").number not in {first.number, other.number}
    first.trained = 5
    run.leave(first.number)
    assert [worker["gone"] for worker in run.status()["workers"]] == [True, False, False]
    again = run.join("one", "card")
    assert (again.number, again.trained) == (first.number, 5)
    assert not run.status()["workers"][0]["gone"]


def test_nobody_waits_for_a_computer_that_left(tmp_path):
    run = Run(tmp_path, settings(seconds=60), np.zeros(1, np.float32), {})
    for name in ("one", "two"):
        run.start(run.join(name, "card").number)
    thread = threading.Thread(target=run.update, args=(Update(0, np.float32([1]), 10, 1.0), 0, {}), daemon=True)
    thread.start()
    run.leave(1)
    thread.join(5)
    assert run.round == 1


@pytest.fixture(scope="session")
def packed(tmp_path_factory, texts):
    folder = tmp_path_factory.mktemp("packed")
    counts, pairs = folder / "counts.pkl", folder / "train.jsonl"
    corpus.count("uk", texts, counts, processes=2)
    corpus.build("uk", texts, counts, pairs, 10_000, change=True, processes=2)
    letters = Letters.of(pairs)
    pack(pairs, Language("uk"), letters).save(folder / "train.npz")
    (folder / "letters.json").write_text(json.dumps(letters.letters), "utf-8")
    return folder, letters


@pytest.fixture
def served(tmp_path, packed):
    """A whole small training run on the processor."""
    folder, letters = packed
    torch.manual_seed(0)
    model = Normalizer(Size(len(letters), width=32, layers=1, heads=2, option_width=16))
    vector = torch.nn.utils.parameters_to_vector(model.parameters()).detach().numpy()
    files = {"train": folder / "train.npz", "held": folder / "train.npz", "letters": folder / "letters.json"}
    wanted = settings(size=vars(model.size), places=6000, seconds=1.0, letters_in_batch=2000, check_every=2)
    run = Run(tmp_path / "run", wanted, vector, files)

    def keep(run):
        torch.nn.utils.vector_to_parameters(torch.from_numpy(run.weights), model.parameters())
        save(model, letters.letters, tmp_path / "run" / "normox.safetensors")

    server = Server(("127.0.0.1", 0), run, "secret", keep)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield run, f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_two_computers_train_one_model(served, monkeypatch, tmp_path):
    monkeypatch.setattr("mimvox_normalizer.worker.CACHE", tmp_path / "cache")
    monkeypatch.setattr("mimvox_normalizer.graphics.device", lambda: torch.device("cpu"))
    run, url = served
    threads = [threading.Thread(target=join, args=(url, "secret", name), daemon=True) for name in ("one", "two")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert run.finished
    assert all(worker.trained for worker in run.workers.values())
    assert any(len(entry["workers"]) == 2 for entry in run.rounds)
    assert run.checks[-1]["held_loss"] < run.checks[0]["held_loss"]
    assert run.checks[-1]["test_total"] == len(examples(LANGUAGES / "uk" / "test.txt"))
    load(tmp_path / "run" / "normox.safetensors")
    with urllib.request.urlopen(f"{url}/status?rounds=1") as reply:
        status = json.loads(reply.read())
    assert status["finished"]
    assert len(status["rounds"]) == len(run.rounds) - 1
    with urllib.request.urlopen(url) as page:
        assert b"<!doctype html>" in page.read()


def test_trains_while_weights_travel(served, monkeypatch, tmp_path):
    monkeypatch.setattr("mimvox_normalizer.worker.CACHE", tmp_path / "cache")
    monkeypatch.setattr("mimvox_normalizer.graphics.device", lambda: torch.device("cpu"))
    run, url = served
    worker = Worker(url, "secret")
    send = worker.coordinator.open

    def slowly(path, *args, **more):
        if path == "/update":
            time.sleep(1.0)
        return send(path, *args, **more)

    train, in_time, on_the_way = worker._train, [], []

    def counted(start, going):
        before = worker.places
        train(start, going)
        (on_the_way if len(in_time) > len(on_the_way) else in_time).append(worker.places - before)

    monkeypatch.setattr(worker.coordinator, "open", slowly)
    monkeypatch.setattr(worker, "_train", counted)
    worker.work()
    assert run.finished
    assert all(on_the_way)
    # What was made while the last weights travelled comes too late for the model.
    assert run.trained == sum(in_time) + sum(on_the_way[:-1])
    assert run.checks[-1]["held_loss"] < run.checks[0]["held_loss"]


def test_late_work_goes_with_the_next(served, monkeypatch, tmp_path):
    monkeypatch.setattr("mimvox_normalizer.worker.CACHE", tmp_path / "cache")
    monkeypatch.setattr("mimvox_normalizer.graphics.device", lambda: torch.device("cpu"))
    run, url = served
    worker = Worker(url, "secret")
    send, sent = worker.coordinator.open, []

    def second_is_late(path, body=None, **headers):
        if path == "/update":
            about = json.loads(headers["X_About"])
            sent.append((about["round"], about["places"]))
            if len(sent) == 2:
                return io.BytesIO(b'{"taken": false, "seconds": 0.5}')
        return send(path, body, **headers)

    monkeypatch.setattr(worker.coordinator, "open", second_is_late)
    worker.work()
    assert run.finished
    (late_round, late), (again_round, again) = sent[1:3]
    assert again_round == late_round
    assert {entry["round"]: entry["places"] for entry in run.rounds}[late_round] == again >= late
    assert run.trained == sum(places for _, places in sent) - late


def test_full_card_makes_batches_smaller(served, monkeypatch, tmp_path):
    monkeypatch.setattr("mimvox_normalizer.worker.CACHE", tmp_path / "cache")
    monkeypatch.setattr("mimvox_normalizer.graphics.device", lambda: torch.device("cpu"))
    worker = Worker(served[1], "secret")
    scores, calls = worker._scores, []

    def full_once(*args):
        calls.append(1)
        if len(calls) == 1:
            raise torch.OutOfMemoryError
        return scores(*args)

    monkeypatch.setattr(worker, "_scores", full_once)
    worker.letters_in_batch = 4000
    worker.places, worker.surprise = 0, torch.zeros(())
    worker._train({"seconds": 1.0, "progress": 0.0, "progress_after": 0.1}, lambda: len(calls) < 4)
    assert worker.places
    assert worker.letters_in_batch == 2000


@pytest.mark.parametrize(
    ("path", "headers", "body"),
    [
        ("/weights", {}, None),
        ("/weights", {"Authorization": "Bearer wrong"}, None),
        ("/join", {}, b"{}"),
        ("/status", {"Host": "evil.example"}, None),
        ("/", {"Host": "evil.example:8765"}, None),
        ("/files/../letters.json", {"Authorization": "Bearer secret"}, None),
    ],
)
def test_refuses_strangers(tmp_path, path, headers, body):
    server = Server(("127.0.0.1", 0), Run(tmp_path, settings(), np.zeros(2, np.float32), {}), "secret", lambda _: None)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    request = urllib.request.Request(f"http://127.0.0.1:{server.server_port}{path}", body, headers)
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(request)
    server.shutdown()
    assert error.value.code in {403, 404}
