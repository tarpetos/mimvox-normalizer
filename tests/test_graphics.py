import pytest
import torch

from mimvox_normalizer import graphics


@pytest.mark.parametrize(("platform", "share"), [("linux", 0.85), ("win32", 0.9)])
def test_training_leaves_part_of_the_card_free(monkeypatch, platform, share):
    shares = []
    monkeypatch.setattr("sys.platform", platform)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(torch.cuda, "set_per_process_memory_fraction", shares.append)
    graphics.stay_in_memory()
    assert shares == [share]
