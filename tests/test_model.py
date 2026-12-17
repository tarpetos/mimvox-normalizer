import torch

from mimvox_normalizer.model import Normalizer, Size


def test_empty_space_after_a_text_changes_nothing():
    torch.manual_seed(0)
    model = Normalizer(Size(40, 32, 2, 2, 16)).eval()
    letters, places = torch.randint(2, 40, (1, 20)), torch.tensor([[0, 15, 19]])
    longer = torch.nn.functional.pad(letters, (0, 12))
    assert torch.allclose(model.places(letters, places), model.places(longer, places), atol=1e-5)
