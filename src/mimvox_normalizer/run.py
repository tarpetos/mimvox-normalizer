"""The state of one training run. The coordinator keeps the model; every PC trains a copy for some seconds.

A round: all PCs start from the same weights, train on their own for `seconds`, and send their weights back. The new
weights are the average, weighted by how much each PC trained. So a fast card and a slow one work together without
waiting for each other, and the network carries about 16 MB a round instead of every step.
"""

import hashlib
import json
import threading
import time
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from pathlib import Path


FORGET = 180.0  # seconds without an answer until a PC leaves the page


@dataclass(frozen=True)
class Settings:
    language: str
    size: dict
    places: int  # places to train on in the whole run
    seconds: float = 20.0  # of training in a round
    letters_in_batch: int = 40_000
    rate: float = 1.5e-3
    warm_up: float = 0.03  # share of the run
    check_every: int = 6  # rounds


@dataclass
class Worker:
    name: str
    card: str
    number: int
    trained: int = 0
    round: int = -1
    seen: float = 0.0
    state: dict = field(default_factory=dict)


@dataclass
class Update:
    worker: int
    weights: np.ndarray
    places: int
    loss: float


class Run:
    def __init__(self, folder: Path, settings: Settings, weights: np.ndarray, files: dict[str, Path]) -> None:
        self.folder, self.settings, self.weights = folder, settings, weights
        self.files = {name: {"path": path, "sha256": _hash(path)} for name, path in files.items()}
        self.workers: dict[int, Worker] = {}
        self.updates: dict[int, Update] = {}
        self.round, self.trained, self.finished = 0, 0, False
        self.started = time.time()
        self.ends = 0.0
        self.rounds: list[dict] = []
        self.checks: list[dict] = []
        self.changed = threading.Condition()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "settings.json").write_text(json.dumps(asdict(settings), indent=2), "utf-8")

    @property
    def progress(self) -> float:
        return min(1.0, self.trained / self.settings.places)

    def join(self, name: str, card: str) -> Worker:
        with self.changed:
            for worker in self.workers.values():
                if (worker.name, worker.card) == (name, card) and not self._here(worker):
                    worker.round, worker.seen = -1, time.time()
                    return worker
            worker = Worker(name, card, len(self.workers), seen=time.time())
            self.workers[worker.number] = worker
            return worker

    def leave(self, number: int) -> None:
        with self.changed:
            worker = self.workers[number]
            worker.round, worker.seen = -1, 0.0
            self.changed.notify_all()

    def _here(self, worker: Worker) -> bool:
        return worker.seen > time.time() - 3 * self.settings.seconds - 15

    def start(self, number: int) -> dict:
        """What a PC needs for the round that is running now."""
        with self.changed:
            now = time.time()
            worker = self.workers[number]
            if not self.updates and not any(w.round == self.round for w in self.workers.values()):
                self.ends = now + self.settings.seconds
            worker.round, worker.seen = self.round, now
            speed = sum(r["places"] for r in self.rounds[-1:])
            return {
                "round": self.round,
                "seconds": max(0.0, self.ends - now),
                "progress": self.progress,
                "progress_after": min(1.0, (self.trained + speed) / self.settings.places),
                "finished": self.finished,
                "check": number == min(self.workers) and (self.finished or self.round % self.settings.check_every == 0),
            }

    def update(self, update: Update, number: int, state: dict) -> bool:
        """Take the work of one PC and wait until the round is over. False: too late, the PC sends it with the next."""
        with self.changed:
            worker = self.workers[update.worker]
            worker.seen, worker.state = time.time(), state
            if number != self.round or self.finished:
                return False
            if not np.isfinite(update.weights).all():
                raise ValueError("the weights are not numbers")
            self.updates[update.worker] = update
            worker.trained += update.places
            self.changed.notify_all()
            limit = time.time() + max(10.0, self.settings.seconds / 2)
            while number == self.round:
                missing = [w for w in self.workers.values() if w.round == number and w.number not in self.updates]
                if not missing or time.time() > limit:
                    self._merge()
                    break
                self.changed.wait(1.0)
            return True

    def _merge(self) -> None:
        updates = [u for u in self.updates.values() if u.places]
        places = sum(u.places for u in updates)
        if places:
            self.weights = sum(u.weights * (u.places / places) for u in updates).astype(np.float32)
            self.trained += places
            entry = {
                "round": self.round,
                "time": round(time.time() - self.started, 1),
                "places": places,
                "trained": self.trained,
                "loss": sum(u.loss * u.places for u in updates) / places,
                "workers": {str(u.worker): {"places": u.places, "loss": u.loss} for u in updates},
            }
            self.rounds.append(entry)
            self._log({"kind": "round", **entry})
        self.updates = {}
        self.round += 1
        self.finished = self.trained >= self.settings.places
        self.changed.notify_all()

    def checked(self, check: dict) -> None:
        with self.changed:
            check |= {"time": round(time.time() - self.started, 1), "trained": self.trained}
            self.checks.append(check)
            self._log({"kind": "check", **check})

    def _log(self, entry: dict) -> None:
        with (self.folder / "log.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def status(self, rounds: int = 0, checks: int = 0) -> dict:
        """Everything the page shows; only rounds and checks after the given counts."""
        with self.changed:
            now = time.time()
            recent = self.rounds[-5:]
            took = recent[-1]["time"] - (self.rounds[-6]["time"] if len(self.rounds) > 5 else 0) if recent else 0
            speed = sum(r["places"] for r in recent) / took if took else 0
            last = self.checks[-1] if self.checks else {}
            return {
                "name": self.folder.name,
                "language": self.settings.language,
                "finished": self.finished,
                "progress": self.progress,
                "time": round(now - self.started, 1),
                "left": (self.settings.places - self.trained) / speed if speed and not self.finished else 0,
                "speed": speed,
                "trained": self.trained,
                "places": self.settings.places,
                "seconds": self.settings.seconds,
                "workers": [
                    {**asdict(w), "here": self._here(w), "gone": w.seen < now - FORGET} for w in self.workers.values()
                ],
                "rounds": self.rounds[rounds:],
                "checks": [{k: v for k, v in c.items() if k != "sentences"} for c in self.checks[checks:]],
                "sentences": last.get("sentences", []),
            }


def _hash(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()
