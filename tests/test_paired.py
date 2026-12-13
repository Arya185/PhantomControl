"""Matched-pair utilities. All data are tiny hand-built arrays, not research observations."""

import math

import numpy as np
import pytest
from scipy import stats

from phantomcontrol import (
    DegenerateInputError,
    consistency_rate,
    correct_rate_difference,
    decision_consistency,
    flip_symmetry_test,
    harmful_share_of_flips,
    joint_correct_rate,
    joint_correctness,
    mcnemar_exact_pvalue,
    min_discordant_for_significance,
    paired_binary_comparison,
    paired_binary_table,
)


# ---- exact McNemar ------------------------------------------------------------------
@pytest.mark.parametrize(
    "n10,n01,expected",
    [
        (0, 6, 2 / 64),  # all discordant one way: 2 * 0.5^6
        (1, 9, 2 * 11 / 1024),  # 2 * (1 + 10) / 2^10
        (3, 3, 1.0),  # balanced -> capped at 1
        (1, 2, 1.0),  # m=3: 2*(1+3)/8 = 1
        (0, 0, 1.0),  # no information, convention
        (0, 1, 1.0),  # m=1: 2*1/2 = 1
        (0, 2, 0.5),  # m=2: 2*1/4
    ],
)
def test_mcnemar_hand_values(n10, n01, expected):
    assert mcnemar_exact_pvalue(n10, n01) == pytest.approx(expected)


@pytest.mark.parametrize("n10,n01", [(0, 5), (4, 11), (10, 10), (30, 12), (2, 40), (150, 190)])
def test_mcnemar_matches_scipy_binomtest(n10, n01):
    m = n10 + n01
    ref = stats.binomtest(min(n10, n01), m, 0.5, alternative="two-sided").pvalue
    assert mcnemar_exact_pvalue(n10, n01) == pytest.approx(ref, rel=1e-9)


def test_mcnemar_symmetric_and_large_counts_do_not_overflow():
    assert mcnemar_exact_pvalue(7, 19) == mcnemar_exact_pvalue(19, 7)
    p = mcnemar_exact_pvalue(2000, 2100)
    assert 0.0 < p <= 1.0


@pytest.mark.parametrize("a,b", [(-1, 2), (1.5, 2), (1, -2)])
def test_mcnemar_invalid_counts(a, b):
    with pytest.raises(ValueError):
        mcnemar_exact_pvalue(a, b)


@pytest.mark.parametrize("alpha,expected", [(0.05, 6), (0.01, 8), (0.5, 3), (0.1, 5)])
def test_min_discordant_hand_values(alpha, expected):
    # smallest m with 2^(1-m) < alpha:  0.05 -> 2/64 = .031 (m=5 gives .0625)
    assert min_discordant_for_significance(alpha) == expected
    assert mcnemar_exact_pvalue(0, expected) < alpha
    assert mcnemar_exact_pvalue(0, expected - 1) >= alpha


@pytest.mark.parametrize("alpha", [0.0, 1.0, -0.1, 1.5])
def test_min_discordant_invalid_alpha(alpha):
    with pytest.raises(ValueError):
        min_discordant_for_significance(alpha)


# ---- paired correctness -----------------------------------------------------------------
A = [1, 1, 0, 0, 1, 0]
B = [1, 0, 1, 0, 1, 1]


def test_paired_table_hand_counts():
    t = paired_binary_table(A, B)
    # idx0,4 both right; idx1 only A; idx2,5 only B; idx3 neither
    assert (t.n11, t.n10, t.n01, t.n00, t.n) == (2, 1, 2, 1, 6)


def test_paired_binary_comparison_hand_values():
    r = paired_binary_comparison(A, B)
    assert r.acc_a == pytest.approx(3 / 6)
    assert r.acc_b == pytest.approx(4 / 6)
    assert r.diff == pytest.approx(1 / 6)
    assert r.n_discordant == 3
    assert r.p_exact == pytest.approx(1.0)


def test_paired_binary_accepts_booleans_and_swap_negates_diff():
    ra = paired_binary_comparison(np.array(A, bool), np.array(B, bool))
    rb = paired_binary_comparison(B, A)
    assert rb.diff == pytest.approx(-ra.diff)
    assert rb.p_exact == pytest.approx(ra.p_exact)


def test_zero_discordant_is_reported_not_hidden():
    r = paired_binary_comparison([1, 0, 1], [1, 0, 1])
    assert r.n_discordant == 0 and r.diff == 0.0 and r.p_exact == 1.0


@pytest.mark.parametrize(
    "a,b",
    [([], []), ([1, 0], [1]), ([1, 2], [1, 0]), ([0.5, 1], [1, 0]), ([[1, 0]], [[1, 0]]), (["a"], ["b"])],
)
def test_paired_binary_invalid(a, b):
    with pytest.raises(ValueError):
        paired_binary_comparison(a, b)


# ---- consistency --------------------------------------------------------------------------
def test_decision_consistency_hand_values():
    r = decision_consistency(["a", "a", "b", "b"], ["a", "b", "b", "a"])
    assert r.n == 4 and r.n_consistent == 2
    assert r.consistency == pytest.approx(0.5) and r.flip_rate == pytest.approx(0.5)
    assert r.transitions == {("a", "b"): 1, ("b", "a"): 1}
    assert consistency_rate(["a", "a", "b", "b"], ["a", "b", "b", "a"]) == pytest.approx(0.5)


def test_consistency_is_not_correctness():
    # Wrong in exactly the same way under both conditions: perfectly consistent.
    assert decision_consistency([0, 0, 0], [0, 0, 0]).flip_rate == 0.0


def test_flip_symmetry_hand_values():
    d0, d1 = [0, 0, 0, 1, 1], [1, 1, 0, 0, 1]
    r = flip_symmetry_test(d0, d1, positive_label=1)
    assert (r.n_up, r.n_down) == (2, 1)
    assert r.net_shift == pytest.approx(1 / 5)
    assert r.p_exact == pytest.approx(1.0)  # m=3


def test_large_flip_rate_can_have_zero_net_shift():
    r = flip_symmetry_test([0, 1], [1, 0], positive_label=1)
    assert decision_consistency([0, 1], [1, 0]).flip_rate == 1.0
    assert r.net_shift == 0.0


def test_flip_symmetry_rejects_non_binary_or_missing_positive():
    with pytest.raises(ValueError):
        flip_symmetry_test([0, 1, 2], [0, 1, 2], positive_label=1)
    with pytest.raises(ValueError):
        flip_symmetry_test([0, 1], [1, 0], positive_label=7)


def test_consistency_invalid():
    with pytest.raises(ValueError):
        decision_consistency([], [])
    with pytest.raises(ValueError):
        decision_consistency([1, 2], [1])


# ---- joint correctness ------------------------------------------------------------------------
Y = [1, 1, 1, 0, 0, 2, 2, 0, 0]
D0 = [1, 1, 0, 0, 1, 2, 0, 1, 1]
D1 = [1, 0, 1, 0, 0, 1, 2, 1, 2]


def test_joint_correctness_hand_partition():
    # idx: 0 both right | 1 harmful | 2 beneficial | 3 both right | 4 beneficial
    #      5 harmful | 6 beneficial | 7 wrong same (1,1) | 8 wrong different (1,2)
    r = joint_correctness(Y, D0, D1)
    assert (r.both_correct, r.harmful_flip, r.beneficial_flip) == (2, 2, 3)
    assert (r.both_wrong_consistent, r.both_wrong_inconsistent) == (1, 1)
    assert (
        r.both_correct + r.harmful_flip + r.beneficial_flip + r.both_wrong_consistent + r.both_wrong_inconsistent
        == r.n == 9
    )
    assert r.joint_correct_rate == pytest.approx(2 / 9)
    assert r.flip_rate == pytest.approx(6 / 9)  # idx 1,2,4,5,6,8 changed
    assert r.correct_rate_diff == pytest.approx(1 / 9)  # (3 - 2) / 9
    assert r.harmful_share_of_flips == pytest.approx(2 / 5)
    assert r.p_exact_flip_balance == pytest.approx(1.0)  # m=5, k=2: 2*16/32
    assert r.undefined == {}


def test_joint_correctness_agrees_with_paired_binary_comparison():
    y, d0, d1 = np.array(Y), np.array(D0), np.array(D1)
    r = joint_correctness(y, d0, d1)
    p = paired_binary_comparison(d0 == y, d1 == y)
    assert r.correct_rate_diff == pytest.approx(p.diff)
    assert r.p_exact_flip_balance == pytest.approx(p.p_exact)


def test_no_correctness_change_marks_share_undefined_transparently():
    r = joint_correctness([1, 0], [1, 0], [1, 0])
    assert math.isnan(r.harmful_share_of_flips)
    assert "harmful_share_of_flips" in r.undefined
    assert r.p_exact_flip_balance == 1.0 and r.joint_correct_rate == 1.0


def test_statistic_forms_match_result_fields():
    y, d0, d1 = np.array(Y), np.array(D0), np.array(D1)
    r = joint_correctness(y, d0, d1)
    assert correct_rate_difference(y, d0, d1) == pytest.approx(r.correct_rate_diff)
    assert joint_correct_rate(y, d0, d1) == pytest.approx(r.joint_correct_rate)
    assert harmful_share_of_flips(y, d0, d1) == pytest.approx(r.harmful_share_of_flips)


def test_harmful_share_statistic_raises_degenerate_when_undefined():
    with pytest.raises(DegenerateInputError):
        harmful_share_of_flips([1, 0], [1, 0], [1, 0])


def test_joint_correctness_invalid():
    with pytest.raises(ValueError):
        joint_correctness([1, 0], [1], [1, 0])
    with pytest.raises(ValueError):
        joint_correctness([], [], [])
