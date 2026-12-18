"""Normox, the model: reads the sentence once, reads every option, and gives each option a score for its place."""

import json
from dataclasses import asdict, dataclass, replace
from typing import TYPE_CHECKING

import torch
from safetensors import safe_open
from safetensors.torch import save_file
from torch import Tensor, nn

if TYPE_CHECKING:
    from pathlib import Path

    import numpy as np


@dataclass(frozen=True)
class Size:
    letters: int
    width: int = 256
    layers: int = 2
    heads: int = 4
    option_width: int = 128


def turned(x: Tensor, cos: Tensor, sin: Tensor) -> Tensor:
    """Rotary positions: https://arxiv.org/abs/2104.09864."""
    a, b = x.chunk(2, -1)
    return torch.cat([a * cos - b * sin, a * sin + b * cos], -1)


class Conv1d(nn.Conv1d):
    def forward(self, x: Tensor) -> Tensor:
        return self.matrix_product(x) if torch.version.hip else super().forward(x)

    def matrix_product(self, x: Tensor) -> Tensor:
        windows = nn.functional.pad(x, self.padding * 2).unfold(2, *self.kernel_size, 1)
        if self.groups == 1:
            joined = windows.transpose(1, 2).flatten(2)
            return nn.functional.linear(joined, self.weight.flatten(1), self.bias).transpose(1, 2)
        weight, bias = self.weight.transpose(0, 1)[:, :, None].to(x.dtype), self.bias[:, None].to(x.dtype)
        return (windows * weight).sum(-1) + bias


class Layer(nn.Module):
    def __init__(self, width: int, heads: int) -> None:
        super().__init__()
        self.heads = heads
        self.before_look, self.before_think = nn.RMSNorm(width), nn.RMSNorm(width)
        self.near = Conv1d(width, width, 5, padding=2, groups=width)
        self.ask, self.answer = nn.Linear(width, 3 * width, bias=False), nn.Linear(width, width, bias=False)
        self.think = nn.Sequential(nn.Linear(width, 4 * width), nn.GELU(), nn.Linear(4 * width, width))

    def forward(self, x: Tensor, cos: Tensor, sin: Tensor, mask: Tensor) -> Tensor:
        rows, length, width = x.shape
        y = self.before_look(x) * mask[:, 0, 0, :, None]
        y = y + self.near(y.transpose(1, 2)).transpose(1, 2)
        query, key, value = self.ask(y).view(rows, length, 3, self.heads, -1).permute(2, 0, 3, 1, 4)
        y = nn.functional.scaled_dot_product_attention(
            turned(query, cos, sin), turned(key, cos, sin), value, attn_mask=mask
        )
        x = x + self.answer(y.transpose(1, 2).reshape(rows, length, width))
        return x + self.think(self.before_think(x))


class Sentence(nn.Module):
    def __init__(self, size: Size) -> None:
        super().__init__()
        self.turn = size.width // size.heads
        self.letters = nn.Embedding(size.letters, size.width, padding_idx=0)
        self.near = Conv1d(size.width, size.width, 5, padding=2)
        self.layers = nn.ModuleList(Layer(size.width, size.heads) for _ in range(size.layers))
        self.last = nn.RMSNorm(size.width)

    def forward(self, letters: Tensor) -> Tensor:
        x = self.letters(letters)
        x = x + nn.functional.gelu(self.near(x.transpose(1, 2)).transpose(1, 2))
        steps = torch.arange(0, self.turn, 2, device=x.device).float() / self.turn
        angle = torch.arange(letters.shape[1], device=x.device).float()[:, None] * 10_000**-steps
        cos, sin = angle.cos().to(x.dtype), angle.sin().to(x.dtype)
        mask = (letters != 0)[:, None, None, :]
        for layer in self.layers:
            x = layer(x, cos, sin, mask)
        return self.last(x)


class Option(nn.Module):
    def __init__(self, size: Size) -> None:
        super().__init__()
        width = size.option_width
        self.letters = nn.Embedding(size.letters, width, padding_idx=0)
        self.near = nn.ModuleList(Conv1d(width, width, 5, padding=2) for _ in range(2))
        self.out = nn.Linear(3 * width, size.width)

    def forward(self, letters: Tensor) -> Tensor:
        mask = (letters != 0)[..., None]
        x = self.letters(letters) * mask
        for near in self.near:
            x = (x + nn.functional.gelu(near(x.transpose(1, 2)).transpose(1, 2))) * mask
        count = mask.sum(1)
        last = x[torch.arange(len(x), device=x.device), count[:, 0] - 1]
        return self.out(torch.cat([x.sum(1) / count, x.masked_fill(~mask, -1e4).amax(1), last], -1))


class Normalizer(nn.Module):
    def __init__(self, size: Size) -> None:
        super().__init__()
        self.size = size
        self.sentence, self.option = Sentence(size), Option(size)
        self.place = nn.Sequential(nn.Linear(2 * size.width, size.width), nn.GELU(), nn.Linear(size.width, size.width))

    def places(self, letters: Tensor, places: Tensor) -> Tensor:
        x = self.sentence(letters)
        return self.place(torch.cat([x[places[:, 0], places[:, 1]], x[places[:, 0], places[:, 2]]], -1))

    @torch.inference_mode()
    def read_options(self, letters: np.ndarray) -> np.ndarray:
        return self.option(self._numbers(letters)).float().cpu().numpy()

    @torch.inference_mode()
    def read_places(self, letters: np.ndarray, spans: np.ndarray) -> np.ndarray:
        return self.places(self._numbers(letters), self._numbers(spans)).float().cpu().numpy()

    def _numbers(self, numbers: np.ndarray) -> Tensor:
        return torch.from_numpy(numbers).to(next(self.parameters()).device)

    def forward(self, letters: Tensor, places: Tensor, options: Tensor, which: Tensor) -> Tensor:
        """`which` (places, most options): rows of `options`, -1 where a place has fewer. Gives a score for each."""
        asked, offered = self.places(letters, places).float(), self.option(options).float()
        scores = (asked[:, None] * offered[which.clamp(min=0)]).sum(-1) / self.size.width**0.5
        return scores.masked_fill(which < 0, -1e4)


def loss_of(scores: Tensor, right: Tensor) -> tuple[Tensor, Tensor]:
    """For each place: how surprised the model is by the right words, and whether it would take them."""
    surprise = -scores.log_softmax(-1).masked_fill(~right, -1e4).logsumexp(-1)
    return surprise, right.gather(1, scores.argmax(-1, keepdim=True))[:, 0]


def stored(tensor: Tensor, bits: int) -> dict[str, Tensor]:
    """The tensor as it is written: 8 bits keep one scale for each row of a matrix."""
    if bits == 32:
        return {"": tensor}
    if bits == 8 and tensor.dim() > 1:
        rows = tensor.flatten(1)
        scale = (rows.abs().amax(1, keepdim=True) / 127).clamp(min=1e-12)
        return {"": (rows / scale).round().to(torch.int8).view_as(tensor), ".scale": scale.half()}
    return {"": tensor.half()}


def save(model: Normalizer, letters: list[str], path: Path, bits: int = 32, **about: str) -> None:
    """Training keeps all 32 bits; a model for people is written in 16 or 8, and is read the same way."""
    path.parent.mkdir(parents=True, exist_ok=True)
    weights = {
        name + end: part.contiguous()
        for name, tensor in model.state_dict().items()
        for end, part in stored(tensor.detach().cpu(), bits).items()
    }
    about |= {
        "name": "Normox",
        "bits": str(bits),
        "size": json.dumps(asdict(model.size)),
        "letters": json.dumps(letters, ensure_ascii=False),
    }
    part = path.with_suffix(".part")
    save_file(weights, part, about)
    part.replace(path)


def about(path: Path) -> dict[str, str]:
    with safe_open(path, "pt") as file:
        return file.metadata()


def load(path: Path) -> tuple[Normalizer, list[str]]:
    with safe_open(path, "pt") as file:
        about = file.metadata()
        model = Normalizer(Size(**json.loads(about["size"])))
        names = set(file.keys())
        weights = {}
        for name in names - {name for name in names if name.endswith(".scale")}:
            tensor = file.get_tensor(name).float()
            if f"{name}.scale" in names:
                tensor = (tensor.flatten(1) * file.get_tensor(f"{name}.scale").float()).view_as(tensor)
            weights[name] = tensor
        model.load_state_dict(weights)
    return model.eval(), json.loads(about["letters"])


def carry(model: Normalizer, letters: list[str], old: Normalizer, old_letters: list[str]) -> None:
    """Gives the model the weights of an earlier one. A letter the earlier model did not know keeps its new start."""
    if replace(old.size, letters=0) != replace(model.size, letters=0):
        msg = f"the earlier model has another size: {old.size}"
        raise ValueError(msg)
    weights, before = model.state_dict(), old.state_dict()
    known = {letter: i for i, letter in enumerate(old_letters, 2)}
    rows = [(0, 0), (1, 1)] + [(i, known[letter]) for i, letter in enumerate(letters, 2) if letter in known]
    new, earlier = torch.tensor([row[0] for row in rows]), torch.tensor([row[1] for row in rows])
    for name, tensor in before.items():
        if name.endswith("letters.weight"):
            weights[name][new] = tensor[earlier]
        else:
            weights[name] = tensor
    model.load_state_dict(weights)
