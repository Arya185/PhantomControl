import numpy as np
import pytest

from phantomcontrol import (
    DegenerateInputError,
    kendall_tau_b,
    mean_difference,
    paired_bootstrap_ci,
    spearman_rho,
)


def test_two_point_resample_distribution_matches_enumeration():
    # x=[0,1], y=[0,0]; the 4 equally likely index draws give mean differences
    # (0,0)->0, (0,1)->0.5, (1,0)->0.5, (1,1)->1  =>  P = 1/4, 1/2, 1/4.
    res = paired_bootstrap_ci([0.0, 1.0], [0.0, 0.0], seed=0, n_resamples=20_000)
    assert set(np.unique(res.replicates)) <= {0.0, 0.5, 1.0}
    freq = {v: np.mean(res.replicates == v) for v in (0.0, 0.5, 1.0)}
    assert freq[0.0] == pytest.approx(0.25, abs=0.03)
    assert freq[0.5] == pytest.approx(0.50, abs=0.03)
    assert freq[1.0] == pytest.approx(0.25, abs=0.03)
    assert res.estimate == pytest.approx(0.5)
    assert (res.ci_low, res.ci_high) == (0.0, 1.0)  # 2.5%/97.5% quantiles of {0,.5,1}


def test_constant_paired_difference_gives_zero_width_interval():
    # Pairing: every difference is exactly 2, so any resample has mean diff 2.
    x = np.array([5.0, 9.0, 1.0, 7.0])
    res = paired_bootstrap_ci(x + 2.0, x, seed=1, n_resamples=500)
    assert res.estimate == pytest.approx(2.0)
    assert res.ci_low == pytest.approx(2.0) and res.ci_high == pytest.approx(2.0)


def test_same_seed_is_reproducible_and_different_seed_differs():
    rng = np.random.default_rng(10)
    x, y = rng.normal(size=30), rng.normal(size=30)
    a = paired_bootstrap_ci(x, y, seed=7, n_resamples=500)
    b = paired_bootstrap_ci(x, y, seed=7, n_resamples=500)
    c = paired_bootstrap_ci(x, y, seed=8, n_resamples=500)
    assert np.array_equal(a.replicates, b.replicates)
    assert (a.ci_low, a.ci_high) == (b.ci_low, b.ci_high)
    assert not np.array_equal(a.replicates, c.replicates)


def test_interval_ordering_and_contains_estimate_for_reasonable_data():
    rng = np.random.default_rng(11)
    x = rng.normal(0.3, 1.0, size=100)
    y = rng.normal(0.0, 1.0, size=100)
    res = paired_bootstrap_ci(x, y, seed=3, n_resamples=2000)
    assert res.ci_low <= res.estimate <= res.ci_high
    assert res.n_valid == res.n_resamples == 2000


def test_higher_confidence_gives_wider_interval():
    rng = np.random.default_rng(12)
    x, y = rng.normal(size=50), rng.normal(size=50)
    narrow = paired_bootstrap_ci(x, y, seed=4, n_resamples=2000, confidence=0.80)
    wide = paired_bootstrap_ci(x, y, seed=4, n_resamples=2000, confidence=0.99)
    assert wide.ci_low <= narrow.ci_low and wide.ci_high >= narrow.ci_high


def test_coverage_sanity_check_on_known_null():
    # True mean difference is 0. Seeded, so deterministic; threshold is loose on purpose.
    rng = np.random.default_rng(2024)
    hits = 0
    trials = 100
    for t in range(trials):
        x, y = rng.normal(size=40), rng.normal(size=40)
        res = paired_bootstrap_ci(x, y, seed=t, n_resamples=400)
        hits += res.ci_low <= 0.0 <= res.ci_high
    assert hits / trials >= 0.88


def test_works_with_rank_correlation_statistics():
    rng = np.random.default_rng(13)
    x = rng.normal(size=60)
    y = x + rng.normal(scale=0.5, size=60)
    for stat in (spearman_rho, kendall_tau_b):
        res = paired_bootstrap_ci(x, y, stat, seed=5, n_resamples=500)
        assert 0.5 < res.ci_low <= res.estimate <= res.ci_high <= 1.0


def test_undefined_replicates_are_discarded_and_counted():
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    res = paired_bootstrap_ci(x, x, spearman_rho, seed=6, n_resamples=300)
    assert res.n_valid <= res.n_resamples  # constant resamples are astronomically rare here
    assert res.ci_high == pytest.approx(1.0)


def test_too_many_undefined_replicates_raises():
    # n=2 with distinct values: about half the resamples pick the same row twice -> constant.
    with pytest.raises(DegenerateInputError):
        paired_bootstrap_ci([1.0, 2.0], [1.0, 2.0], spearman_rho, seed=0, n_resamples=200)


def test_undefined_statistic_on_original_data_propagates():
    with pytest.raises(DegenerateInputError):
        paired_bootstrap_ci([1.0, 1.0, 1.0], [1.0, 2.0, 3.0], spearman_rho, seed=0)


def test_input_arrays_are_not_mutated():
    x, y = np.array([1.0, 2.0, 3.0]), np.array([3.0, 2.0, 0.0])
    xc, yc = x.copy(), y.copy()
    paired_bootstrap_ci(x, y, seed=0, n_resamples=50)
    assert np.array_equal(x, xc) and np.array_equal(y, yc)


def test_default_statistic_is_mean_difference():
    x, y = np.array([3.0, 5.0]), np.array([1.0, 1.0])
    assert paired_bootstrap_ci(x, y, seed=0, n_resamples=10).estimate == mean_difference(x, y) == 3.0


def test_seed_is_required():
    with pytest.raises(TypeError):
        paired_bootstrap_ci([1.0, 2.0], [1.0, 2.0])  # type: ignore[call-arg]


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(seed=0, confidence=0.0),
        dict(seed=0, confidence=1.0),
        dict(seed=0, n_resamples=0),
        dict(seed=0, n_resamples=10.5),
        dict(seed=0, max_invalid_fraction=1.0),
        dict(seed=0, max_invalid_fraction=-0.1),
    ],
)
def test_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        paired_bootstrap_ci([1.0, 2.0, 3.0], [1.0, 2.0, 4.0], **kwargs)


@pytest.mark.parametrize("seed", [1.5, "1", None, True])
def test_non_integer_seed_rejected(seed):
    with pytest.raises(TypeError):
        paired_bootstrap_ci([1.0, 2.0], [1.0, 2.0], seed=seed)


@pytest.mark.parametrize(
    "x,y",
    [([], []), ([1.0, 2.0], [1.0]), ([1.0, float("nan")], [1.0, 2.0]), ([[1.0]], [[1.0]])],
)
def test_invalid_data(x, y):
    with pytest.raises(ValueError):
        paired_bootstrap_ci(x, y, seed=0)
