"""Paired bootstrap confidence intervals (percentile method)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from ._validation import DegenerateInputError, as_float_array, check_same_length


@dataclass(frozen=True)
class BootstrapResult:
    estimate: float  # statistic on the original (un-resampled) data
    ci_low: float
    ci_high: float
    confidence: float
    n_resamples: int
    n_valid: int  # replicates where the statistic was defined
    seed: int
    replicates: np.ndarray  # valid replicate values, in draw order


def mean_difference(x: np.ndarray, y: np.ndarray) -> float:
    """``mean(x) - mean(y)``; with paired per-incident scores, the mean paired difference."""
    return float(np.mean(x) - np.mean(y))


def paired_bootstrap_ci(
    x,
    y,
    statistic: Callable[[np.ndarray, np.ndarray], float] = mean_difference,
    *,
    seed: int,
    n_resamples: int = 10_000,
    confidence: float = 0.95,
    max_invalid_fraction: float = 0.1,
) -> BootstrapResult:
    """Percentile CI for ``statistic(x, y)`` resampling *pairs* ``(x_i, y_i)`` jointly.

    Pairing preserves the dependence between ``x_i`` and ``y_i`` (e.g. two methods
    scored on the same incident). Resampling unit = the row index, so rows are
    assumed exchangeable and independent; clustered rows (e.g. incidents sharing a
    template) violate this and make the interval too narrow.

    ``seed`` is required (no default) so no analysis can run unseeded. Replicates on
    which ``statistic`` raises :class:`DegenerateInputError` are discarded and
    counted; if more than ``max_invalid_fraction`` are discarded the call fails
    instead of reporting an interval from a biased subset.

    The interval is ``[q_{(1-c)/2}, q_{1-(1-c)/2}]`` of the replicates, using
    ``numpy.quantile`` with linear interpolation. No bias correction (not BCa).
    """
    xa = as_float_array(x, "x", ndim=1)
    ya = as_float_array(y, "y", ndim=1)
    check_same_length(xa, ya, "x", "y")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)):
        raise TypeError("seed must be an int")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must lie in (0, 1)")
    if n_resamples < 1 or int(n_resamples) != n_resamples:
        raise ValueError("n_resamples must be a positive integer")
    if not 0.0 <= max_invalid_fraction < 1.0:
        raise ValueError("max_invalid_fraction must lie in [0, 1)")

    estimate = float(statistic(xa, ya))  # may raise DegenerateInputError on the original data
    rng = np.random.default_rng(int(seed))
    n = len(xa)
    reps = []
    for _ in range(int(n_resamples)):
        idx = rng.integers(0, n, size=n)
        try:
            reps.append(float(statistic(xa[idx], ya[idx])))
        except DegenerateInputError:
            continue
    n_invalid = int(n_resamples) - len(reps)
    if n_invalid > max_invalid_fraction * n_resamples:
        raise DegenerateInputError(
            f"{n_invalid}/{n_resamples} bootstrap replicates were undefined "
            f"(limit {max_invalid_fraction:.0%}); sample too small or too tied"
        )
    reps_arr = np.asarray(reps)
    alpha = (1.0 - confidence) / 2.0
    lo, hi = np.quantile(reps_arr, [alpha, 1.0 - alpha])
    return BootstrapResult(
        estimate=estimate,
        ci_low=float(lo),
        ci_high=float(hi),
        confidence=confidence,
        n_resamples=int(n_resamples),
        n_valid=len(reps),
        seed=int(seed),
        replicates=reps_arr,
    )
