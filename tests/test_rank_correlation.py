import numpy as np
import pytest
from scipy import stats

from phantomcontrol import DegenerateInputError, kendall_tau_b, spearman_rho


# ---- hand-verified values -------------------------------------------------------------
def test_perfect_and_reversed_order():
    x = [1, 2, 3, 4, 5]
    assert spearman_rho(x, x) == pytest.approx(1.0)
    assert kendall_tau_b(x, x) == pytest.approx(1.0)
    assert spearman_rho(x, x[::-1]) == pytest.approx(-1.0)
    assert kendall_tau_b(x, x[::-1]) == pytest.approx(-1.0)


def test_one_swap_hand_values():
    x, y = [1, 2, 3, 4], [1, 3, 2, 4]
    # Spearman: sum d^2 = 2 -> 1 - 6*2/(4*15) = 0.8 ; Kendall: C=5, D=1 -> 4/6
    assert spearman_rho(x, y) == pytest.approx(0.8)
    assert kendall_tau_b(x, y) == pytest.approx(4 / 6)


def test_tied_hand_values():
    x, y = [1, 2, 2, 3], [1, 2, 3, 3]
    # tau-b: C=4, D=0, n0=6, n1=1, n2=1 -> 4/sqrt(5*5) = 0.8
    assert kendall_tau_b(x, y) == pytest.approx(0.8)
    # average ranks x=[1,2.5,2.5,4], y=[1,2,3.5,3.5]: cov 3.75 / var 4.5 -> 5/6
    assert spearman_rho(x, y) == pytest.approx(5 / 6)


def test_invariant_to_monotone_transform():
    x = np.array([0.1, 0.5, 0.2, 0.9, 0.4])
    y = np.array([3.0, 1.0, 2.0, 5.0, 4.0])
    assert spearman_rho(x, y) == pytest.approx(spearman_rho(np.exp(x), y**3))
    assert kendall_tau_b(x, y) == pytest.approx(kendall_tau_b(np.exp(x), y**3))


def test_symmetric_in_arguments():
    x, y = [3, 1, 2, 5, 4], [1, 2, 3, 4, 5]
    assert spearman_rho(x, y) == pytest.approx(spearman_rho(y, x))
    assert kendall_tau_b(x, y) == pytest.approx(kendall_tau_b(y, x))


def test_two_observations():
    assert spearman_rho([1, 2], [5, 9]) == pytest.approx(1.0)
    assert kendall_tau_b([1, 2], [9, 5]) == pytest.approx(-1.0)


# ---- cross-check against SciPy on random data with heavy ties -------------------------
@pytest.mark.parametrize("seed", range(8))
@pytest.mark.parametrize("n_levels", [3, 10, 1000])
def test_matches_scipy(seed, n_levels):
    rng = np.random.default_rng(seed)
    x = rng.integers(0, n_levels, size=40).astype(float)
    y = (x + rng.integers(-2, 3, size=40)).astype(float)
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        pytest.skip("degenerate draw")
    assert spearman_rho(x, y) == pytest.approx(stats.spearmanr(x, y).statistic, abs=1e-12)
    assert kendall_tau_b(x, y) == pytest.approx(stats.kendalltau(x, y).statistic, abs=1e-12)


# ---- invalid / degenerate inputs --------------------------------------------------------
@pytest.mark.parametrize("fn", [spearman_rho, kendall_tau_b])
def test_constant_input_is_degenerate(fn):
    with pytest.raises(DegenerateInputError):
        fn([1, 1, 1], [1, 2, 3])
    with pytest.raises(DegenerateInputError):
        fn([1, 2, 3], [4, 4, 4])


def test_degenerate_error_is_a_value_error():
    assert issubclass(DegenerateInputError, ValueError)


@pytest.mark.parametrize("fn", [spearman_rho, kendall_tau_b])
@pytest.mark.parametrize(
    "x,y",
    [
        ([1.0], [1.0]),  # too few
        ([], []),
        ([1, 2, 3], [1, 2]),  # length mismatch
        ([1, 2, float("nan")], [1, 2, 3]),
        ([1, 2, float("inf")], [1, 2, 3]),
        ([[1, 2], [3, 4]], [[1, 2], [3, 4]]),  # not 1-D
    ],
)
def test_invalid_inputs(fn, x, y):
    with pytest.raises(ValueError):
        fn(x, y)
