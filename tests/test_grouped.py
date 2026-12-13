"""Group-aware statistics. All data are tiny hand-built or seeded arrays, not research data."""

import math

import numpy as np
import pytest
from scipy import stats

from phantomcontrol import (
    DegenerateInputError,
    correct_rate_difference,
    effective_sample_size,
    group_bootstrap_ci,
    harmful_share_of_flips,
    intraclass_correlation,
    mean_difference,
    paired_bootstrap_ci,
)


# ---- ICC ---------------------------------------------------------------------------------
def test_icc_all_variance_between_groups_is_one():
    # cluster means 1,0; SSB=1, SSW=0 -> MSB=1, MSW=0 -> ICC = 1
    assert intraclass_correlation([1, 1, 0, 0], list("aabb")) == pytest.approx(1.0)


def test_icc_no_between_group_difference_is_lower_bound():
    # cluster means equal -> MSB=0; MSW = 1/2 ; k0=2 -> (0-.5)/(0+.5) = -1
    assert intraclass_correlation([1, 0, 1, 0], list("aabb")) == pytest.approx(-1.0)


@pytest.mark.parametrize("seed", range(6))
def test_icc_matches_scipy_anova_identity(seed):
    # ICC(1) = (F - 1) / (F + k0 - 1) with F = MSB/MSW from a one-way ANOVA.
    rng = np.random.default_rng(seed)
    sizes = rng.integers(2, 7, size=8)
    groups = np.repeat(np.arange(8), sizes)
    values = rng.normal(size=len(groups)) + np.repeat(rng.normal(scale=0.8, size=8), sizes)
    F = stats.f_oneway(*[values[groups == g] for g in range(8)]).statistic
    n, g = len(values), 8
    k0 = (n - np.sum(sizes.astype(float) ** 2) / n) / (g - 1)
    assert intraclass_correlation(values, groups) == pytest.approx((F - 1) / (F + k0 - 1), abs=1e-12)


def test_icc_invariant_to_group_label_values_and_row_order():
    rng = np.random.default_rng(7)
    x = rng.normal(size=12)
    g = np.repeat([10, 20, 30], 4)
    perm = rng.permutation(12)
    assert intraclass_correlation(x, g) == pytest.approx(intraclass_correlation(x[perm], g[perm]))
    assert intraclass_correlation(x, g) == pytest.approx(intraclass_correlation(x, np.repeat(list("xyz"), 4)))


@pytest.mark.parametrize(
    "x,g",
    [
        ([1, 2, 3], ["a", "a", "a"]),  # one group
        ([1, 2, 3], ["a", "b", "c"]),  # all singletons
        ([5, 5, 5, 5], ["a", "a", "b", "b"]),  # zero variance
    ],
)
def test_icc_undefined_cases_raise_degenerate(x, g):
    with pytest.raises(DegenerateInputError):
        intraclass_correlation(x, g)


def test_icc_input_validation():
    with pytest.raises(ValueError):
        intraclass_correlation([1, 2, 3], ["a", "b"])  # length mismatch
    with pytest.raises(ValueError):
        intraclass_correlation([1, float("nan"), 3], list("aab"))


# ---- effective sample size -----------------------------------------------------------------
def test_effective_n_fully_clustered():
    r = effective_sample_size([1, 1, 0, 0], list("aabb"))
    assert r.icc_raw == pytest.approx(1.0)
    assert r.design_effect == pytest.approx(2.0)  # 1 + (2-1)*1
    assert r.n_effective == pytest.approx(2.0)  # equals the number of groups
    assert (r.n, r.n_groups, r.mean_cluster_size) == (4, 2, 2.0)
    assert r.undefined_reason is None


def test_effective_n_negative_icc_is_clamped_not_inflated():
    r = effective_sample_size([1, 0, 1, 0], list("aabb"))
    assert r.icc_raw == pytest.approx(-1.0)
    assert r.icc_used == 0.0 and r.design_effect == 1.0 and r.n_effective == 4.0


def test_effective_n_singletons_independent_by_design():
    r = effective_sample_size([1, 2, 3, 4], list("abcd"))
    assert r.n_effective == 4.0 and r.design_effect == 1.0
    assert "independent by design" in r.undefined_reason


def test_effective_n_undefined_is_nan_with_reason_not_assumed_independent():
    r = effective_sample_size([5, 5, 5, 5], list("aabb"))
    assert math.isnan(r.n_effective) and math.isnan(r.design_effect)
    assert "zero total variance" in r.undefined_reason
    r1 = effective_sample_size([1, 2, 3], list("aaa"))
    assert math.isnan(r1.n_effective) and "2 groups" in r1.undefined_reason


def test_effective_n_bounds_with_equal_cluster_sizes():
    rng = np.random.default_rng(3)
    for _ in range(30):
        g = np.repeat(np.arange(10), 5)
        x = rng.normal(size=50) + np.repeat(rng.normal(scale=rng.uniform(0, 2), size=10), 5)
        r = effective_sample_size(x, g)
        assert 10 - 1e-9 <= r.n_effective <= 50 + 1e-9


# ---- group bootstrap -----------------------------------------------------------------------
def test_singleton_groups_reproduce_the_row_bootstrap_exactly():
    rng = np.random.default_rng(1)
    x, y = rng.normal(size=25), rng.normal(size=25)
    row = paired_bootstrap_ci(x, y, mean_difference, seed=11, n_resamples=300)
    grp = group_bootstrap_ci([x, y], np.arange(25), mean_difference, seed=11, n_resamples=300)
    assert np.array_equal(row.replicates, grp.replicates)
    assert (row.ci_low, row.ci_high, row.estimate) == (grp.ci_low, grp.ci_high, grp.estimate)


def test_two_group_resample_distribution_matches_enumeration():
    # groups a={0,0}, b={1,1}; mean of the resample is 0, .5 or 1 with prob 1/4, 1/2, 1/4.
    vals = np.array([0.0, 0.0, 1.0, 1.0])
    res = group_bootstrap_ci([vals], list("aabb"), lambda v: float(np.mean(v)), seed=0, n_resamples=20_000)
    assert set(np.unique(res.replicates)) <= {0.0, 0.5, 1.0}
    assert np.mean(res.replicates == 0.5) == pytest.approx(0.5, abs=0.03)
    assert np.mean(res.replicates == 0.0) == pytest.approx(0.25, abs=0.03)
    assert (res.n_rows, res.n_groups, res.group_size_min, res.group_size_max) == (4, 2, 2, 2)


def test_whole_groups_are_resampled_and_rows_stay_aligned():
    # Row i carries (value, id). Every replicate must contain complete groups only.
    ids = np.array([0, 0, 0, 1, 2, 2])
    vals = ids * 10.0

    def check(v, i):
        assert np.array_equal(v, i * 10.0)  # alignment preserved
        counts = np.bincount(i, minlength=3)
        for g, size in enumerate([3, 1, 2]):
            assert counts[g] % size == 0  # whole groups only
        return float(np.mean(v))

    group_bootstrap_ci([vals, ids], ids, check, seed=2, n_resamples=200)


def test_unequal_group_sizes_are_reported():
    res = group_bootstrap_ci([np.arange(7.0)], [0, 0, 0, 0, 1, 2, 2], lambda v: float(v.mean()), seed=0, n_resamples=50)
    assert (res.n_groups, res.group_size_min, res.group_size_max) == (3, 1, 4)


def test_group_bootstrap_is_reproducible_and_seed_sensitive():
    rng = np.random.default_rng(5)
    x = rng.normal(size=40)
    g = np.repeat(np.arange(8), 5)
    f = lambda v: float(v.mean())
    a = group_bootstrap_ci([x], g, f, seed=3, n_resamples=300)
    b = group_bootstrap_ci([x], g, f, seed=3, n_resamples=300)
    c = group_bootstrap_ci([x], g, f, seed=4, n_resamples=300)
    assert np.array_equal(a.replicates, b.replicates) and not np.array_equal(a.replicates, c.replicates)


def test_clustered_interval_is_wider_than_row_interval_under_cluster_structure():
    rng = np.random.default_rng(8)
    g = np.repeat(np.arange(20), 10)
    x = np.repeat(rng.normal(scale=1.0, size=20), 10) + rng.normal(scale=0.2, size=200)
    f = lambda v: float(v.mean())
    grp = group_bootstrap_ci([x], g, f, seed=1, n_resamples=1000)
    row = group_bootstrap_ci([x], np.arange(200), f, seed=1, n_resamples=1000)
    assert (grp.ci_high - grp.ci_low) > 2.0 * (row.ci_high - row.ci_low)


def test_works_with_label_arrays_and_matched_pair_statistics():
    y = np.array(["p", "p", "q", "q", "p", "q", "p", "q"])
    d0 = np.array(["p", "q", "q", "p", "p", "q", "q", "q"])
    d1 = np.array(["p", "p", "q", "p", "q", "q", "p", "p"])
    g = np.array([0, 0, 1, 1, 2, 2, 3, 3])
    res = group_bootstrap_ci([y, d0, d1], g, correct_rate_difference, seed=0, n_resamples=500)
    assert res.estimate == pytest.approx(correct_rate_difference(y, d0, d1))
    assert res.ci_low <= res.estimate <= res.ci_high


def test_undefined_replicates_are_discarded_counted_and_limited():
    y = np.array([1, 1, 0, 0, 1, 1])
    d0 = np.array([1, 0, 0, 1, 1, 1])
    d1 = np.array([1, 1, 0, 0, 1, 1])
    g = np.array([0, 0, 1, 1, 2, 2])  # group 2 never changes correctness
    res = group_bootstrap_ci([y, d0, d1], g, harmful_share_of_flips, seed=0, n_resamples=2000, max_invalid_fraction=0.5)
    assert res.n_invalid > 0  # resamples drawing only group 2 have no flips
    assert res.n_valid + res.n_invalid == 2000
    assert res.invalid_fraction == pytest.approx(res.n_invalid / 2000)
    with pytest.raises(DegenerateInputError):  # same data, strict limit -> refuse, do not report
        group_bootstrap_ci([y, d0, d1], g, harmful_share_of_flips, seed=0, n_resamples=2000, max_invalid_fraction=0.01)


def test_undefined_statistic_on_original_data_propagates():
    with pytest.raises(DegenerateInputError):
        group_bootstrap_ci([np.array([1, 0]), np.array([1, 0]), np.array([1, 0])], [0, 1], harmful_share_of_flips, seed=0)


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(seed=0, confidence=1.0),
        dict(seed=0, n_resamples=0),
        dict(seed=0, max_invalid_fraction=1.0),
        dict(seed=0, min_groups=5),  # only 4 groups available
    ],
)
def test_group_bootstrap_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        group_bootstrap_ci([np.arange(8.0)], np.repeat(np.arange(4), 2), lambda v: float(v.mean()), **kwargs)


def test_group_bootstrap_requires_integer_seed_and_valid_data():
    f = lambda v: float(v.mean())
    with pytest.raises(TypeError):
        group_bootstrap_ci([np.arange(4.0)], [0, 0, 1, 1], f)  # type: ignore[call-arg]
    for bad in (1.5, "1", None, True):
        with pytest.raises(TypeError):
            group_bootstrap_ci([np.arange(4.0)], [0, 0, 1, 1], f, seed=bad)
    with pytest.raises(ValueError):
        group_bootstrap_ci([], [0, 1], f, seed=0)
    with pytest.raises(ValueError):
        group_bootstrap_ci([np.arange(4.0)], [0, 0, 1], f, seed=0)  # groups length mismatch
    with pytest.raises(ValueError):
        group_bootstrap_ci([np.arange(4.0)], [0, 0, 0, 0], f, seed=0)  # single group
    with pytest.raises(ValueError):
        group_bootstrap_ci([np.array([1.0, np.nan, 2.0, 3.0])], [0, 0, 1, 1], f, seed=0)
    with pytest.raises(ValueError):
        group_bootstrap_ci([np.arange(4.0), np.arange(3.0)], [0, 0, 1, 1], f, seed=0)


def test_inputs_not_mutated():
    x, g = np.arange(6.0), np.array([0, 0, 1, 1, 2, 2])
    xc, gc = x.copy(), g.copy()
    group_bootstrap_ci([x], g, lambda v: float(v.mean()), seed=0, n_resamples=20)
    assert np.array_equal(x, xc) and np.array_equal(g, gc)
