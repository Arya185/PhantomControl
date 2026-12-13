"""Mathematical negative/positive controls for the statistical pipeline.

These simulate Bernoulli arrays with a KNOWN effect to check that the code (a) does not
find an effect when there is none and (b) recovers one when it is injected. They are
checks of the arithmetic and error rates of the estimators. They are NOT scenarios,
model outputs, or research observations, and say nothing about any hypothesis.

Seeded, hence deterministic. Tolerances are Monte-Carlo margins around the nominal
level (4 standard errors), set from theory before running, not tuned to pass.
"""

import numpy as np
import pytest

from phantomcontrol import (
    correct_rate_difference,
    decision_consistency,
    group_bootstrap_ci,
    harmful_share_of_flips,
    joint_correctness,
    paired_binary_comparison,
)

ALPHA = 0.05


def _mc_upper(trials: int, level: float = ALPHA) -> float:
    return level + 4.0 * np.sqrt(level * (1 - level) / trials)


# ---- negative controls: no effect exists -----------------------------------------------------
def test_identical_conditions_show_no_effect_anywhere():
    y = np.array([1, 0, 1, 1, 0, 0, 1, 0])
    d = np.array([1, 0, 0, 1, 0, 1, 1, 0])
    assert decision_consistency(d, d).flip_rate == 0.0
    j = joint_correctness(y, d, d)
    assert j.harmful_flip == j.beneficial_flip == 0 and j.p_exact_flip_balance == 1.0
    res = group_bootstrap_ci([y, d, d], np.repeat(np.arange(4), 2), correct_rate_difference, seed=0, n_resamples=200)
    assert (res.ci_low, res.ci_high, res.estimate) == (0.0, 0.0, 0.0)


def test_condition_swap_negates_effect_and_keeps_p_value():
    rng = np.random.default_rng(0)
    a, b = rng.uniform(size=60) < 0.5, rng.uniform(size=60) < 0.6
    ab, ba = paired_binary_comparison(a, b), paired_binary_comparison(b, a)
    assert ab.diff == pytest.approx(-ba.diff) and ab.p_exact == pytest.approx(ba.p_exact)


def test_exact_test_type_one_error_under_independent_rows_is_not_inflated():
    rng = np.random.default_rng(1)
    trials, rejections = 300, 0
    for _ in range(trials):
        a, b = rng.uniform(size=200) < 0.7, rng.uniform(size=200) < 0.7  # same rate: H0 true
        rejections += paired_binary_comparison(a, b).p_exact < ALPHA
    assert rejections / trials <= _mc_upper(trials)


def test_group_bootstrap_ci_excludes_zero_at_about_nominal_rate_under_null():
    rng = np.random.default_rng(2)
    trials, misses = 150, 0
    g = np.repeat(np.arange(25), 8)
    for t in range(trials):
        a, b = rng.uniform(size=200) < 0.6, rng.uniform(size=200) < 0.6
        res = group_bootstrap_ci(
            [a.astype(int), b.astype(int)], g, lambda x, y: float(np.mean(y) - np.mean(x)), seed=t, n_resamples=300
        )
        misses += not (res.ci_low <= 0.0 <= res.ci_high)
    assert misses / trials <= _mc_upper(trials)


# ---- positive controls: a known effect exists ----------------------------------------------
def test_exact_test_detects_a_large_injected_shift():
    rng = np.random.default_rng(3)
    trials, hits = 100, 0
    for _ in range(trials):
        a, b = rng.uniform(size=300) < 0.55, rng.uniform(size=300) < 0.75  # true diff +0.20
        r = paired_binary_comparison(a, b)
        hits += r.p_exact < ALPHA
        assert r.diff > 0
    assert hits / trials >= 0.95


def test_group_bootstrap_detects_and_covers_injected_effect_size():
    # One interval misses the truth ~5% of the time, so coverage is judged over many trials.
    rng = np.random.default_rng(4)
    G, m, trials = 40, 10, 150
    g = np.repeat(np.arange(G), m)
    detected = covered = 0
    for t in range(trials):
        a = (rng.uniform(size=G * m) < 0.50).astype(int)
        b = (rng.uniform(size=G * m) < 0.70).astype(int)  # true diff = +0.20
        res = group_bootstrap_ci([a, b], g, lambda x, y: float(np.mean(y) - np.mean(x)), seed=t, n_resamples=300)
        detected += res.ci_low > 0.0
        covered += res.ci_low <= 0.20 <= res.ci_high
    assert detected / trials >= 0.95
    assert covered / trials >= 0.95 - 4.0 * np.sqrt(0.95 * 0.05 / trials)


def test_harmful_direction_is_recovered_with_correct_sign():
    rng = np.random.default_rng(5)
    y = np.ones(400, dtype=int)
    d0 = (rng.uniform(size=400) < 0.9).astype(int)  # baseline: 90% correct
    d1 = (rng.uniform(size=400) < 0.7).astype(int)  # treated: 70% correct (harm)
    j = joint_correctness(y, d0, d1)
    assert j.correct_rate_diff < 0 and j.harmful_share_of_flips > 0.5
    assert j.p_exact_flip_balance < ALPHA


# ---- dependence control: cluster-level heterogeneity of the effect ----------------------------
def test_ignoring_clusters_inflates_false_positives_and_group_bootstrap_does_not():
    """Each cluster has its own mean-zero shift in the treated success rate, so the true
    average effect is exactly 0, but rows in a cluster are not independent. A row-level
    exact test should over-reject; the group bootstrap should stay near nominal."""
    rng = np.random.default_rng(6)
    G, m, trials = 30, 10, 150
    g = np.repeat(np.arange(G), m)
    naive = cluster = 0
    for t in range(trials):
        shift = rng.uniform(-0.5, 0.5, size=G)[g]  # mean zero across clusters
        a = (rng.uniform(size=G * m) < 0.5).astype(int)
        b = (rng.uniform(size=G * m) < np.clip(0.5 + shift, 0, 1)).astype(int)
        naive += paired_binary_comparison(a, b).p_exact < ALPHA
        res = group_bootstrap_ci([a, b], g, lambda x, y: float(np.mean(y) - np.mean(x)), seed=t, n_resamples=300)
        cluster += not (res.ci_low <= 0.0 <= res.ci_high)
    assert naive / trials > _mc_upper(trials)  # inflated beyond Monte-Carlo noise
    assert cluster / trials <= _mc_upper(trials)  # controlled


def test_undefined_replicates_do_not_silently_bias_the_interval():
    # Few flips => many replicates have no flips => statistic undefined => refuse, don't report.
    y = np.ones(40, dtype=int)
    d0 = np.ones(40, dtype=int)
    d1 = d0.copy()
    d1[0] = 0  # a single harmful flip in group 0
    g = np.repeat(np.arange(20), 2)
    with pytest.raises(Exception) as exc:
        group_bootstrap_ci([y, d0, d1], g, harmful_share_of_flips, seed=0, n_resamples=500)
    assert "undefined" in str(exc.value)
