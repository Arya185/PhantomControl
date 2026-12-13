import numpy as np
import pytest

from phantomcontrol import holm_adjust


def test_holm_hand_values():
    # sorted: .01, .03, .04 ; scaled by 3,2,1 -> .03, .06, .04 ; running max -> .03, .06, .06
    assert holm_adjust([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_holm_caps_at_one_and_single_test_unchanged():
    assert holm_adjust([0.6, 0.7]) == pytest.approx([1.0, 1.0])
    assert holm_adjust([0.2]) == pytest.approx([0.2])


def test_holm_ties_and_order_preserved():
    assert holm_adjust([0.02, 0.02]) == pytest.approx([0.04, 0.04])  # 2*.02 both, running max
    p = np.array([0.5, 0.001, 0.2])
    adj = holm_adjust(p)
    assert adj[1] == pytest.approx(0.003)  # smallest * 3


def test_holm_never_smaller_than_raw_and_monotone_in_p():
    rng = np.random.default_rng(0)
    for _ in range(50):
        p = rng.uniform(size=7)
        adj = holm_adjust(p)
        assert np.all(adj >= p - 1e-15) and np.all(adj <= 1.0)
        o = np.argsort(p)
        assert np.all(np.diff(adj[o]) >= -1e-15)


def test_holm_matches_step_down_rejection_procedure():
    # Independent check: Holm at level alpha rejects H_(k) iff p_(j) <= alpha/(m-j+1) for all j<=k.
    rng = np.random.default_rng(1)
    for _ in range(40):
        p = rng.uniform(size=6) ** 2
        adj = holm_adjust(p)
        m = len(p)
        order = np.argsort(p)
        for alpha in (0.01, 0.05, 0.1, 0.3):
            rejected = np.zeros(m, bool)
            for pos, idx in enumerate(order):
                if p[idx] <= alpha / (m - pos):
                    rejected[idx] = True
                else:
                    break
            assert np.array_equal(adj <= alpha + 1e-15, rejected)


@pytest.mark.parametrize("bad", [[], [-0.1, 0.2], [1.2], [float("nan")], [[0.1, 0.2]]])
def test_holm_invalid(bad):
    with pytest.raises(ValueError):
        holm_adjust(bad)
