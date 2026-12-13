"""Dependence-aware statistics: group (cluster) bootstrap, intraclass correlation,
design effect and effective independent sample size.

Why: row-level resampling treats every row as independent. If rows share a cluster
(e.g. several matched pairs built from the same base scenario) the real amount of
independent information is smaller, and row-level intervals are too narrow. The
**resampling unit must be the highest-level independent unit** and must be fixed before
looking at outcomes. Crossed or multi-level dependence (e.g. scenario x model) is not
modelled here: pick the clustering unit that makes the clusters independent, or analyse
the crossing factor separately.

Undefined statistics are never coerced: a bootstrap replicate on which the statistic is
undefined is discarded *and counted*; the interval is refused if too many are lost; ICC
and effective sample size return ``nan`` plus a reason.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from ._validation import DegenerateInputError, as_float_array, check_same_length


# ---- groups ---------------------------------------------------------------------------
def _group_codes(groups, n_rows: int) -> tuple[np.ndarray, int]:
    g = np.asarray(groups)
    if g.ndim != 1 or g.size == 0:
        raise ValueError("groups must be a non-empty 1-dimensional array")
    if len(g) != n_rows:
        raise ValueError(f"groups has length {len(g)} but the data have {n_rows} rows")
    _, codes = np.unique(g, return_inverse=True)
    return codes, int(codes.max()) + 1


# ---- intraclass correlation / effective sample size ---------------------------------------
@dataclass(frozen=True)
class EffectiveSampleSize:
    n: int
    n_groups: int
    mean_cluster_size: float
    icc_raw: float  # one-way ANOVA ICC(1); may be negative; nan if undefined
    icc_used: float  # clamped to [0, 1]; nan if undefined
    design_effect: float  # 1 + (mean_cluster_size - 1) * icc_used
    n_effective: float  # n / design_effect
    undefined_reason: str | None = None


def intraclass_correlation(values, groups) -> float:
    """One-way ANOVA estimator ``ICC(1) = (MSB - MSW) / (MSB + (k0 - 1) MSW)`` with
    ``k0 = (N - sum(n_g^2)/N) / (G - 1)`` (adjusts for unequal cluster sizes).

    Intended for per-unit outcomes such as the matched-pair difference. Applied to
    binary outcomes it is the usual ANOVA approximation. Raises
    :class:`DegenerateInputError` when undefined (fewer than 2 groups, every group of
    size 1, or zero total variance).
    """
    x = as_float_array(values, "values", ndim=1)
    codes, g = _group_codes(groups, len(x))
    n = len(x)
    if g < 2:
        raise DegenerateInputError("ICC needs at least 2 groups")
    if g == n:
        raise DegenerateInputError("ICC is undefined when every group has size 1")
    sizes = np.bincount(codes, minlength=g).astype(float)
    sums = np.bincount(codes, weights=x, minlength=g)
    means = sums / sizes
    grand = x.mean()
    ssb = float(np.sum(sizes * (means - grand) ** 2))
    ssw = float(np.sum((x - means[codes]) ** 2))
    msb, msw = ssb / (g - 1), ssw / (n - g)
    k0 = (n - np.sum(sizes**2) / n) / (g - 1)
    denom = msb + (k0 - 1) * msw
    if denom == 0.0:
        raise DegenerateInputError("ICC is undefined for zero total variance")
    return float((msb - msw) / denom)


def effective_sample_size(values, groups) -> EffectiveSampleSize:
    """Kish effective sample size ``n / (1 + (m - 1) rho)`` with ``m`` the mean cluster
    size and ``rho = clamp(ICC, 0, 1)``.

    Reported next to the raw row count so a reader can see how many *independent*
    observations a result rests on. Bounds: ``G <= n_eff <= n`` for equal cluster sizes.
    If every group has size 1 the rows are independent by construction (``n_eff = n``).
    If the ICC is undefined for another reason, ``n_effective`` is ``nan`` with the
    reason, rather than assuming independence.
    """
    x = as_float_array(values, "values", ndim=1)
    codes, g = _group_codes(groups, len(x))
    n = len(x)
    m = n / g
    if g == n:
        return EffectiveSampleSize(n, g, 1.0, float("nan"), 0.0, 1.0, float(n),
                                   "every group has size 1: independent by design")
    try:
        icc = intraclass_correlation(x, groups)
    except DegenerateInputError as exc:
        nan = float("nan")
        return EffectiveSampleSize(n, g, m, nan, nan, nan, nan, str(exc))
    used = min(1.0, max(0.0, icc))
    deff = 1.0 + (m - 1.0) * used
    return EffectiveSampleSize(n, g, m, icc, used, deff, n / deff)


# ---- group bootstrap -----------------------------------------------------------------
@dataclass(frozen=True)
class GroupBootstrapResult:
    estimate: float
    ci_low: float
    ci_high: float
    confidence: float
    n_resamples: int
    n_valid: int
    n_invalid: int  # replicates where the statistic was undefined (discarded)
    invalid_fraction: float
    seed: int
    n_rows: int
    n_groups: int
    group_size_min: int
    group_size_max: int
    replicates: np.ndarray


def group_bootstrap_ci(
    arrays: Sequence,
    groups,
    statistic: Callable[..., float],
    *,
    seed: int,
    n_resamples: int = 10_000,
    confidence: float = 0.95,
    max_invalid_fraction: float = 0.1,
    min_groups: int = 2,
) -> GroupBootstrapResult:
    """Percentile CI for ``statistic(*arrays)`` resampling whole *groups* with replacement.

    ``arrays`` are equal-length, row-aligned arrays (any dtype, so labels work);
    ``statistic`` receives the resampled arrays with the sampled groups' rows
    concatenated, preserving row alignment and within-group dependence. Each draw
    takes ``G`` groups with replacement, so group sizes vary between replicates.

    ``seed`` is required. ``min_groups`` guards against hopelessly few clusters; the
    value at which percentile intervals become unreliable is a design decision to be
    frozen, not hard-coded here. Replicates on which ``statistic`` raises
    :class:`DegenerateInputError` are discarded and counted; the call fails if more than
    ``max_invalid_fraction`` are lost.
    """
    arrs = [np.asarray(a) for a in arrays]
    if not arrs:
        raise ValueError("at least one array is required")
    n = len(arrs[0])
    for a in arrs:
        if a.ndim != 1 or a.size == 0:
            raise ValueError("arrays must be non-empty and 1-dimensional")
        check_same_length(arrs[0], a, "arrays[0]", "array")
        if np.issubdtype(a.dtype, np.number) and not np.all(np.isfinite(a)):
            raise ValueError("numeric arrays must contain only finite values")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)):
        raise TypeError("seed must be an int")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must lie in (0, 1)")
    if n_resamples < 1 or int(n_resamples) != n_resamples:
        raise ValueError("n_resamples must be a positive integer")
    if not 0.0 <= max_invalid_fraction < 1.0:
        raise ValueError("max_invalid_fraction must lie in [0, 1)")
    codes, g = _group_codes(groups, n)
    if g < max(2, int(min_groups)):
        raise ValueError(f"need at least {max(2, int(min_groups))} groups, got {g}")

    order = np.argsort(codes, kind="stable")
    sizes = np.bincount(codes, minlength=g)
    bounds = np.concatenate([[0], np.cumsum(sizes)])
    members = [order[bounds[k] : bounds[k + 1]] for k in range(g)]

    estimate = float(statistic(*arrs))  # may raise DegenerateInputError on the original data
    rng = np.random.default_rng(int(seed))
    reps = []
    for _ in range(int(n_resamples)):
        drawn = rng.integers(0, g, size=g)
        idx = np.concatenate([members[k] for k in drawn])
        try:
            reps.append(float(statistic(*(a[idx] for a in arrs))))
        except DegenerateInputError:
            continue
    n_invalid = int(n_resamples) - len(reps)
    if n_invalid > max_invalid_fraction * n_resamples:
        raise DegenerateInputError(
            f"{n_invalid}/{n_resamples} bootstrap replicates were undefined "
            f"(limit {max_invalid_fraction:.0%}); too few groups or too little variation"
        )
    reps_arr = np.asarray(reps)
    alpha = (1.0 - confidence) / 2.0
    lo, hi = np.quantile(reps_arr, [alpha, 1.0 - alpha])
    return GroupBootstrapResult(
        estimate=estimate,
        ci_low=float(lo),
        ci_high=float(hi),
        confidence=confidence,
        n_resamples=int(n_resamples),
        n_valid=len(reps),
        n_invalid=n_invalid,
        invalid_fraction=n_invalid / int(n_resamples),
        seed=int(seed),
        n_rows=n,
        n_groups=g,
        group_size_min=int(sizes.min()),
        group_size_max=int(sizes.max()),
        replicates=reps_arr,
    )
