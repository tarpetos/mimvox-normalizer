import numpy as np
import pytest
import torch

from mimvox_normalizer.light import Normox
from mimvox_normalizer.model import Normalizer, Size, save


@pytest.mark.parametrize("bits", [32, 16, 8])
def test_numpy_calculates_the_same_as_torch(tmp_path, bits):
    torch.manual_seed(0)
    path = tmp_path / "model.safetensors"
    save(Normalizer(Size(40, 32, 2, 2, 16)), ["а", "б"], path, bits, language="uk")
    from_file = Normox.load(path)
    assert (from_file.language, from_file.letters.letters) == ("uk", ["а", "б"])

    again = Normalizer(Size(40, 32, 2, 2, 16)).eval()
    again.load_state_dict({name: torch.from_numpy(weight.copy()) for name, weight in from_file.weights.items()})
    rng = np.random.default_rng(0)
    text, spans = rng.integers(2, 40, (1, 30)), np.array([[0, 3, 5], [0, 20, 29]])
    options = rng.integers(2, 40, (3, 9))
    options[1, 5:] = 0
    assert np.allclose(from_file.read_places(text, spans), again.read_places(text, spans), atol=1e-4)
    assert np.allclose(from_file.read_options(options), again.read_options(options), atol=1e-4)
