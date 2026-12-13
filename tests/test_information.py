import math

import numpy as np
import pytest

from phantomcontrol import shannon_entropy


def test_fair_coin_is_one_bit():
    assert shannon_entropy([0.5, 0.5]) == pytest.approx(1.0)


def test_uniform_over_four_is_two_bits():
    assert shannon_entropy([0.25] * 4) == pytest.approx(2.0)


def test_point_mass_is_zero_and_not_negative_zero():
    h = shannon_entropy([1.0, 0.0, 0.0])
    assert h == 0.0
    assert math.copysign(1.0, h) == 1.0


def test_skewed_binary_hand_value():
    # H(1/4, 3/4) = 1/4*2 + 3/4*log2(4/3) = 0.5 + 0.75*0.4150375 = 0.8112781
    assert shannon_entropy([0.25, 0.75]) == pytest.approx(0.8112781244591328)


def test_base_e_of_fair_coin_is_ln2():
    assert shannon_entropy([0.5, 0.5], base=math.e) == pytest.approx(math.log(2))


def test_zero_probability_entries_contribute_nothing():
    assert shannon_entropy([0.5, 0.5, 0.0]) == pytest.approx(1.0)


def test_batched_rows():
    h = shannon_entropy([[0.5, 0.5], [1.0, 0.0]])
    assert h.shape == (2,)
    assert h == pytest.approx([1.0, 0.0])


def test_bounded_by_log_k_on_random_distributions():
    rng = np.random.default_rng(0)
    p = rng.dirichlet(np.ones(6), size=200)
    h = shannon_entropy(p)
    assert np.all(h >= 0) and np.all(h <= math.log2(6) + 1e-12)


def test_tiny_denormal_probability_is_finite():
    assert np.isfinite(shannon_entropy([1.0 - 1e-300, 1e-300]))


@pytest.mark.parametrize(
    "bad",
    [[0.5, 0.6], [-0.1, 1.1], [0.5, float("nan")], [float("inf"), 0.0], [], [0.2, 0.2]],
)
def test_invalid_probabilities_rejected(bad):
    with pytest.raises(ValueError):
        shannon_entropy(bad)


@pytest.mark.parametrize("base", [1.0, 0.0, -2.0, float("nan"), float("inf")])
def test_invalid_base_rejected(base):
    with pytest.raises(ValueError):
        shannon_entropy([0.5, 0.5], base=base)


def test_non_numeric_rejected():
    with pytest.raises(ValueError):
        shannon_entropy(["a", "b"])
