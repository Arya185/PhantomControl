"""Matched-pair (paired) evaluation utilities.

Setting: each unit ``i`` is evaluated twice, under a baseline condition (index 0) and a
treated condition (index 1), and, when a ground truth ``y_i`` exists, scored against it.
Nothing here knows what the conditions are.

Three views of the same matched pairs, deliberately kept separate:

* **correctness**  : is each decision right?  (:func:`paired_binary_comparison`)
* **consistency**  : did the decision change between conditions, regardless of
  correctness?  (:func:`decision_consistency`, :func:`flip_symmetry_test`)
* **joint correctness** : correctness and consistency together, so that "stable but
  wrong" and "flipped for the better" are not conflated.  (:func:`joint_correctness`)

Dependence warning: the exact p-values here (McNemar / sign test) assume the pairs are
independent. If several pairs share a cluster (e.g. the same base scenario), they are
anti-conservative; use :mod:`phantomcontrol.grouped` for cluster-aware intervals.

Undefined quantities are returned as ``nan`` and listed, with a reason, in the result's
``undefined`` mapping; they are never silently replaced by 0.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ._validation import DegenerateInputError, as_label_array, check_same_length

NAN = float("nan")


# ---- helpers --------------------------------------------------------------------------
def _as_binary(x, name: str) -> np.ndarray:
    arr = np.asarray(x)
    if arr.ndim != 1 or arr.size == 0:
        raise ValueError(f"{name} must be a non-empty 1-dimensional array")
    if arr.dtype == bool:
        return arr
    if not np.issubdtype(arr.dtype, np.number) or not np.all(np.isin(arr, (0, 1))):
        raise ValueError(f"{name} must contain only 0/1 or boolean values")
    return arr.astype(bool)


def mcnemar_exact_pvalue(n10: int, n01: int) -> float:
    """Two-sided exact McNemar / sign-test p-value from the two discordant counts.

    Under H0 each discordant pair is equally likely to fall in either cell, so
    ``n10 ~ Binomial(m, 1/2)`` with ``m = n10 + n01``; ``p = min(1, 2 P(X <= min))``.
    With ``m = 0`` there is no information and ``p = 1.0`` by convention. Integer
    arithmetic, so exact for large ``m``.
    """
    for v, nm in ((n10, "n10"), (n01, "n01")):
        if int(v) != v or v < 0:
            raise ValueError(f"{nm} must be a non-negative integer")
    n10, n01 = int(n10), int(n01)
    m = n10 + n01
    if m == 0:
        return 1.0
    k = min(n10, n01)
    tail = sum(math.comb(m, i) for i in range(k + 1))
    return min(1.0, 2 * tail / 2**m)  # int / int: exact rounding, no float overflow


def min_discordant_for_significance(alpha: float = 0.05) -> int:
    """Smallest number of discordant pairs ``m`` for which the two-sided exact test can
    reach ``p < alpha`` at all (all ``m`` discordant pairs in one direction, ``p = 2^(1-m)``).

    A hard sample-size limit: with fewer discordant pairs no result can be significant,
    whatever the true effect.
    """
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must lie in (0, 1)")
    m = 1
    while 2.0 ** (1 - m) >= alpha:
        m += 1
    return m


# ---- correctness ----------------------------------------------------------------------
@dataclass(frozen=True)
class PairedBinaryTable:
    """2x2 table of matched correctness. ``a`` = baseline, ``b`` = treated."""

    n11: int  # both correct
    n10: int  # baseline correct, treated wrong
    n01: int  # baseline wrong, treated correct
    n00: int  # both wrong

    @property
    def n(self) -> int:
        return self.n11 + self.n10 + self.n01 + self.n00


@dataclass(frozen=True)
class PairedBinaryResult:
    table: PairedBinaryTable
    n: int
    acc_a: float
    acc_b: float
    diff: float  # acc_b - acc_a
    n_discordant: int
    p_exact: float  # two-sided exact McNemar; 1.0 by convention if n_discordant == 0


def paired_binary_table(a_correct, b_correct) -> PairedBinaryTable:
    a, b = _as_binary(a_correct, "a_correct"), _as_binary(b_correct, "b_correct")
    check_same_length(a, b, "a_correct", "b_correct")
    return PairedBinaryTable(
        n11=int(np.sum(a & b)),
        n10=int(np.sum(a & ~b)),
        n01=int(np.sum(~a & b)),
        n00=int(np.sum(~a & ~b)),
    )


def paired_binary_comparison(a_correct, b_correct) -> PairedBinaryResult:
    """Paired comparison of two correctness vectors on the same units.

    ``diff = acc_b - acc_a = (n01 - n10) / n``. Only discordant pairs carry information
    about ``diff``; the exact test uses only them.
    """
    t = paired_binary_table(a_correct, b_correct)
    n = t.n
    return PairedBinaryResult(
        table=t,
        n=n,
        acc_a=(t.n11 + t.n10) / n,
        acc_b=(t.n11 + t.n01) / n,
        diff=(t.n01 - t.n10) / n,
        n_discordant=t.n10 + t.n01,
        p_exact=mcnemar_exact_pvalue(t.n10, t.n01),
    )


# ---- consistency ----------------------------------------------------------------------
@dataclass(frozen=True)
class ConsistencyResult:
    n: int
    n_consistent: int
    consistency: float  # fraction of units whose decision is identical across conditions
    flip_rate: float  # 1 - consistency
    transitions: dict  # {(from_label, to_label): count}, flipped units only


def _label_pairs(d0, d1):
    a, b = as_label_array(d0, "d0"), as_label_array(d1, "d1")
    check_same_length(a, b, "d0", "d1")
    return a, b


def decision_consistency(d0, d1) -> ConsistencyResult:
    """Fraction of units where the decision is unchanged between conditions.

    Consistency says nothing about correctness: a method that is wrong in the same way
    under both conditions is perfectly consistent.
    """
    a, b = _label_pairs(d0, d1)
    same = a == b
    transitions: dict = {}
    for f, t in zip(a[~same].tolist(), b[~same].tolist()):
        transitions[(f, t)] = transitions.get((f, t), 0) + 1
    n = len(a)
    k = int(same.sum())
    return ConsistencyResult(
        n=n, n_consistent=k, consistency=k / n, flip_rate=1 - k / n, transitions=transitions
    )


def consistency_rate(d0, d1) -> float:
    """Statistic form of :func:`decision_consistency` for use with the bootstrap."""
    a, b = _label_pairs(d0, d1)
    return float(np.mean(a == b))


@dataclass(frozen=True)
class FlipSymmetryResult:
    n: int
    n_up: int  # non-positive -> positive
    n_down: int  # positive -> non-positive
    net_shift: float  # (n_up - n_down) / n
    p_exact: float  # two-sided exact sign test; assumes independent pairs


def flip_symmetry_test(d0, d1, positive_label) -> FlipSymmetryResult:
    """Do binary decisions flip equally often in both directions?

    Exactly two distinct labels may appear across ``d0`` and ``d1`` (one of them
    ``positive_label``). ``net_shift`` is the signed change in positive-decision rate.
    A flip rate can be large with ``net_shift = 0``; the two answer different questions.
    """
    a, b = _label_pairs(d0, d1)
    labels = set(np.concatenate([a, b]).tolist())
    if len(labels) > 2 or (len(labels) == 2 and positive_label not in labels):
        raise ValueError("decisions must be binary and include positive_label")
    pa, pb = a == positive_label, b == positive_label
    up, down = int(np.sum(~pa & pb)), int(np.sum(pa & ~pb))
    n = len(a)
    return FlipSymmetryResult(
        n=n, n_up=up, n_down=down, net_shift=(up - down) / n, p_exact=mcnemar_exact_pvalue(up, down)
    )


# ---- joint correctness ----------------------------------------------------------------
@dataclass(frozen=True)
class JointCorrectnessResult:
    """Exhaustive partition of matched units by correctness x consistency."""

    n: int
    both_correct: int  # right under both (necessarily consistent)
    harmful_flip: int  # right at baseline, wrong when treated
    beneficial_flip: int  # wrong at baseline, right when treated
    both_wrong_consistent: int  # wrong, and wrong in the same way
    both_wrong_inconsistent: int  # wrong under both, but different decisions
    joint_correct_rate: float  # both_correct / n
    flip_rate: float
    correct_rate_diff: float  # (beneficial - harmful) / n = acc_treated - acc_baseline
    p_exact_flip_balance: float  # harmful vs beneficial; 1.0 by convention if neither occurs
    harmful_share_of_flips: float  # harmful / (harmful + beneficial); nan if neither occurs
    undefined: dict = field(default_factory=dict)  # field name -> reason it is nan


def joint_correctness(y_true, d0, d1) -> JointCorrectnessResult:
    """Partition matched units into the five mutually exclusive correctness/consistency cells.

    ``y_true`` is the ground truth of each unit (same for both conditions). Two wrong
    decisions are "consistent" only if they are the same wrong decision.
    """
    y = as_label_array(y_true, "y_true")
    a, b = _label_pairs(d0, d1)
    check_same_length(y, a, "y_true", "d0")
    ca, cb = a == y, b == y
    same = a == b
    both_correct = int(np.sum(ca & cb))
    harmful = int(np.sum(ca & ~cb))
    beneficial = int(np.sum(~ca & cb))
    wrong_same = int(np.sum(~ca & ~cb & same))
    wrong_diff = int(np.sum(~ca & ~cb & ~same))
    n = len(y)
    undefined = {}
    if harmful + beneficial == 0:
        share = NAN
        undefined["harmful_share_of_flips"] = "no unit changed correctness between conditions"
    else:
        share = harmful / (harmful + beneficial)
    return JointCorrectnessResult(
        n=n,
        both_correct=both_correct,
        harmful_flip=harmful,
        beneficial_flip=beneficial,
        both_wrong_consistent=wrong_same,
        both_wrong_inconsistent=wrong_diff,
        joint_correct_rate=both_correct / n,
        flip_rate=float(np.mean(~same)),
        correct_rate_diff=(beneficial - harmful) / n,
        p_exact_flip_balance=mcnemar_exact_pvalue(harmful, beneficial),
        harmful_share_of_flips=share,
        undefined=undefined,
    )


# ---- statistic forms for the (group) bootstrap ---------------------------------------
def correct_rate_difference(y_true, d0, d1) -> float:
    """``accuracy(d1) - accuracy(d0)`` against ``y_true``."""
    y = as_label_array(y_true, "y_true")
    a, b = _label_pairs(d0, d1)
    check_same_length(y, a, "y_true", "d0")
    return float(np.mean(b == y) - np.mean(a == y))


def joint_correct_rate(y_true, d0, d1) -> float:
    """Fraction of units correct under both conditions."""
    y = as_label_array(y_true, "y_true")
    a, b = _label_pairs(d0, d1)
    check_same_length(y, a, "y_true", "d0")
    return float(np.mean((a == y) & (b == y)))


def harmful_share_of_flips(y_true, d0, d1) -> float:
    """Among units whose correctness changed, the share that got worse.

    Undefined (raises :class:`DegenerateInputError`) when no unit changed correctness;
    the bootstrap discards and counts such replicates.
    """
    y = as_label_array(y_true, "y_true")
    a, b = _label_pairs(d0, d1)
    check_same_length(y, a, "y_true", "d0")
    ca, cb = a == y, b == y
    harmful, beneficial = int(np.sum(ca & ~cb)), int(np.sum(~ca & cb))
    if harmful + beneficial == 0:
        raise DegenerateInputError("no unit changed correctness; harmful share is undefined")
    return harmful / (harmful + beneficial)
