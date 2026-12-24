import numpy as np
import pytest

from paper7_small_cnn.networks import OneCycle, build, scale
from paper7_small_cnn.pretrained import move_back


@pytest.mark.parametrize("desync, weights", [(0, 16960), (50, 87279), (100, 142044)])
def test_networks_have_the_size_in_the_paper(desync, weights):
    assert build(desync).count_params() == weights


def test_learning_rate_goes_up_and_down():
    rate = OneCycle(top=1.0, steps=1000)
    at = [round(float(rate(s)), 3) for s in (0, 200, 400, 800, 1000)]
    assert at == [0.1, 0.55, 1.0, 0.1, 0.001]


def test_scaling_uses_the_training_traces_only():
    train, other = scale(np.array([[0.0], [10.0]]), np.array([[20.0]]), how="0to1")
    assert train.ravel().tolist() == [0, 1]
    assert other.item() == pytest.approx(2)


def test_move_back_undoes_a_shift_and_fills_the_gap():
    original = np.arange(20.0)
    shifted = np.array([original[3:15], original[5:17]])  # 12 samples, moved left by 3 and by 5
    positions = np.array([7, 5])  # sample 10 of the original
    back = move_back(shifted, positions, home=10, average=np.full(12, -1.0))
    assert back[0].tolist() == [-1] * 3 + list(range(3, 12))
    assert back[1].tolist() == [-1] * 5 + list(range(5, 12))
