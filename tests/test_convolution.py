import pytest
import torch
from torch import nn

from mimvox_normalizer.model import Conv1d


@pytest.mark.parametrize("groups", [1, 8])
def test_matrix_product_equals_convolution(groups):
    convolution = Conv1d(8, 8, 5, padding=2, groups=groups)
    x = torch.randn(3, 8, 20)
    torch.testing.assert_close(convolution.matrix_product(x), nn.Conv1d.forward(convolution, x))
