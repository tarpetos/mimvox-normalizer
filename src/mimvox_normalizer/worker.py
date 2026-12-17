"""Trains on one PC for the coordinator."""

import hashlib
import json
import math
import platform
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import Future
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import torch
from torch.nn.utils import parameters_to_vector, vector_to_parameters

from . import graphics, score
from .language import LANGUAGES, Language
from .model import Normalizer, Size, loss_of
from .pack import Letters, Pairs
from .text import Reader

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

CACHE = Path.home() / ".cache" / "mimvox-normalizer"


class Coordinator:
    def __init__(self, url: str, token: str) -> None:
        self.url, self.token = url.rstrip("/"), token

    def open(self, path: str, body: bytes | None = None, **headers: str) -> urllib.request.http.client.HTTPResponse:
        headers = {"Authorization": f"Bearer {self.token}"} | {k.replace("_", "-"): v for k, v in headers.items()}
        return urllib.request.urlopen(urllib.request.Request(self.url + path, body, headers), timeout=600)

    def ask(self, path: str, value: object) -> dict:
        with self.open(path, json.dumps(value, ensure_ascii=False).encode()) as reply:
            return json.loads(reply.read())

    def weights(self) -> np.ndarray:
        with self.open("/weights") as reply:
            return np.frombuffer(reply.read(), np.float32).copy()

    def file(self, name: str, sha256: str) -> Path:
        """A file of the run; kept on this PC, so it is copied once."""
        target = CACHE / sha256
        if target.exists():
            return target
        CACHE.mkdir(parents=True, exist_ok=True)
        print(f"copying {name}", flush=True)
        digest = hashlib.sha256()
        with self.open(f"/files/{name}") as reply, tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as part:
            while block := reply.read(1024**2):
                digest.update(block)
                part.write(block)
        if digest.hexdigest() != sha256:
            Path(part.name).unlink()
            raise OSError(f"{name} arrived broken")
        return Path(part.name).replace(target)


class Worker:
    def __init__(self, url: str, token: str, name: str = "") -> None:
        self.coordinator = Coordinator(url, token)
        self.device = graphics.device()
        self.short_numbers = graphics.short_numbers()
        graphics.stay_in_memory()
        joined = self.coordinator.ask("/join", {"name": name or platform.node(), "card": graphics.name()})
        self.sending = 0.0  # seconds the last weights were on their way
        self.number, self.settings, self.files = joined["number"], joined["settings"], joined["files"]
        self.letters = Letters(json.loads(self._file("letters").read_text("utf-8")))
        self.train = Pairs.load(self._file("train"))
        self.held: Pairs | None = None
        self.language: Language | None = None
        torch.manual_seed(self.number)
        self.random = np.random.default_rng(self.number)
        self.model = Normalizer(Size(**self.settings["size"])).to(self.device)
        self.optimizer = torch.optim.AdamW(
            self.model.parameters(), lr=0.0, weight_decay=0.01, betas=(0.9, 0.98), fused=self.device.type == "cuda"
        )
        self.letters_in_batch = self.settings["letters_in_batch"]
        self.batches = self._batches()

    def _file(self, name: str) -> Path:
        return self.coordinator.file(name, self.files[name])

    def _batches(self) -> Iterator[np.ndarray]:
        while True:
            yield from self.train.batches(self.letters_in_batch, self.random)

    def _rate(self, progress: float) -> float:
        warm = min(1.0, (progress + 1e-4) / self.settings["warm_up"])
        return self.settings["rate"] * (warm * (0.5 + 0.5 * math.cos(math.pi * progress)) + 0.01)

    def _scores(self, pairs: Pairs, rows: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
        arrays = [torch.from_numpy(a).to(self.device, non_blocking=True) for a in pairs.batch(rows)]
        with torch.autocast(self.device.type, torch.bfloat16, enabled=self.short_numbers):
            return self.model(*arrays[:4]), arrays[4]

    def _learn(self, rows: np.ndarray) -> torch.Tensor | None:
        # Apart from the loop: a variable there would keep a failed batch in the card's memory.
        try:
            surprise, _ = loss_of(*self._scores(self.train, rows))
            surprise.mean().backward()
        except torch.OutOfMemoryError:
            return None
        return surprise.detach()

    def _train(self, start: dict, going: Callable[[], bool]) -> None:
        begun, last = time.monotonic(), None
        while going():
            share = min(1.0, (time.monotonic() - begun) / max(1.0, start["seconds"]))
            for group in self.optimizer.param_groups:
                group["lr"] = self._rate(start["progress"] + share * (start["progress_after"] - start["progress"]))
            self.optimizer.zero_grad()
            surprise = self._learn(next(self.batches))
            if surprise is None:
                self._smaller()
                continue
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            self.places += len(surprise)
            self.surprise += surprise.sum()
            # One step may wait in the card's queue. Without a limit the queue grows and the round ends late.
            if self.device.type == "cuda":
                if last:
                    last.synchronize()
                last = torch.cuda.Event()
                last.record()

    def _smaller(self) -> None:
        """Another program took the card's memory: go on with half of the batch."""
        if self.letters_in_batch < 2000:
            raise RuntimeError("the graphics card has no free memory")
        self.letters_in_batch //= 2
        self.batches = self._batches()
        torch.cuda.empty_cache()
        print(f"the card's memory is full, going on with {self.letters_in_batch:,} letters in a batch", flush=True)

    @torch.inference_mode()
    def _check(self) -> dict:
        self.held = self.held or Pairs.load(self._file("held"))
        self.model.eval()
        surprise, right, places = 0.0, 0, 0
        for rows in self.held.batches(self.letters_in_batch):
            one, good = loss_of(*self._scores(self.held, rows))
            surprise, right, places = surprise + float(one.sum()), right + int(good.sum()), places + len(good)
        out = {"held_loss": surprise / places, "held_right": right / places}
        code = self.settings["language"]
        if (test := LANGUAGES / code / "test.txt").exists():
            self.language = self.language or Language(code)
            result = score.check(Reader(self.language, self.model, self.letters).read, test, self.language.plain)
            out |= {"test_right": result.right, "test_total": result.total, "kinds": result.kinds}
            out["sentences"] = result.sentences
        self.model.train()
        return out

    def _weights(self) -> torch.Tensor:
        return parameters_to_vector(self.model.parameters()).detach()

    def _load(self, weights: torch.Tensor) -> None:
        vector_to_parameters(weights, self.model.parameters())

    def _start(self) -> tuple[dict, torch.Tensor]:
        start = self.coordinator.ask("/start", {"number": self.number})
        start["ends"] = time.monotonic() + start["seconds"] - self.sending
        return start, torch.from_numpy(self.coordinator.weights())

    def _exchange(self, number: int, weights: torch.Tensor) -> Future:
        """Send the work of a round, get whether it was in time and the new average, while the card goes on."""
        about = {"number": self.number, "round": number, "places": self.places}
        about["loss"] = float(self.surprise) / max(1, self.places)
        body, answer = weights.float().cpu().numpy().tobytes(), Future()

        def run() -> None:
            try:
                about["state"] = graphics.state()
                with self.coordinator.open("/update", body, X_About=json.dumps(about)) as reply:
                    update = json.loads(reply.read())
                self.sending = update["seconds"]
                answer.set_result((update["taken"], *self._start()))
            except Exception as error:  # noqa: BLE001
                answer.set_exception(error)

        # Not a pool: leaving must not wait for a round to end.
        threading.Thread(target=run, daemon=True).start()
        return answer

    def work(self) -> None:
        start, average = self._start()
        own = average = average.to(self.device)
        self.places, self.surprise = 0, torch.zeros((), device=self.device)
        while True:
            if start["check"]:
                self._load(average)
                self.coordinator.ask("/check", self._check())
            if start["finished"]:
                return
            self._load(own)
            self._train(start, lambda: time.monotonic() < start["ends"])  # noqa: B023
            sent, places, surprise = self._weights(), self.places, self.surprise.clone()
            answer = self._exchange(start["round"], sent)
            self._train(start, lambda: not answer.done())  # noqa: B023
            taken, start, new = answer.result()
            new = new.to(self.device)
            # The average takes the place of what was sent; the steps made since then stay, and so does late work.
            own = self._weights() + new - (sent if taken else average)
            average = new
            if taken:
                self.places, self.surprise = self.places - places, self.surprise - surprise


def join(url: str, token: str, name: str = "") -> None:
    """Train until the run is finished. A short break of the network or a restart of the coordinator is waited out."""
    worker, failures = None, 0
    while True:
        try:
            worker = worker or Worker(url, token, name)
            worker.work()
        except KeyboardInterrupt:
            if worker:
                worker.coordinator.ask("/leave", {"number": worker.number})
            print("left the training", flush=True)
            return
        except urllib.error.HTTPError as error:
            if error.code != HTTPStatus.GONE:
                raise
            worker = None
        except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
            failures += 1
            if failures > 30:
                raise
            print(f"no connection ({error}), trying again", flush=True)
            time.sleep(5)
        else:
            return
