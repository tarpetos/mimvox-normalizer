import pytest
import torch

from mimvox_normalizer.model import Normalizer, Size, carry, load, save


def test_empty_space_after_a_text_changes_nothing():
    torch.manual_seed(0)
    model = Normalizer(Size(40, 32, 2, 2, 16)).eval()
    letters, places = torch.randint(2, 40, (1, 20)), torch.tensor([[0, 15, 19]])
    longer = torch.nn.functional.pad(letters, (0, 12))
    assert torch.allclose(model.places(letters, places), model.places(longer, places), atol=1e-5)


def test_carry_keeps_known_letters():
    old = Normalizer(Size(5, 16, 1, 2, 8))
    new = Normalizer(Size(6, 16, 1, 2, 8))
    carry(new, ["б", "в", "г", "ґ"], old, ["а", "б", "в"])
    for name in ("sentence.letters.weight", "option.letters.weight"):
        before, after = old.state_dict()[name], new.state_dict()[name]
        assert torch.equal(after[[0, 1, 2, 3]], before[[0, 1, 3, 4]])
    assert torch.equal(new.state_dict()["place.0.weight"], old.state_dict()["place.0.weight"])


@pytest.mark.parametrize(("bits", "near"), [(32, 0), (16, 1e-3), (8, 2e-2)])
def test_fewer_bits_read_back_almost_the_same(tmp_path, bits, near):
    torch.manual_seed(0)
    model = Normalizer(Size(40, 32, 2, 2, 16)).eval()
    save(model, ["а", "б"], tmp_path / "model.safetensors", bits, language="uk")
    again, letters = load(tmp_path / "model.safetensors")
    assert letters == ["а", "б"]
    for name, tensor in model.state_dict().items():
        assert torch.allclose(again.state_dict()[name], tensor, atol=near * tensor.abs().max().item())
