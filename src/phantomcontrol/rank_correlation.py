"""Rank correlations, implemented from definitions (cross-checked against SciPy in tests)."""

from __future__ import annotations

import numpy as np

from ._validation import DegenerateInputError, as_float_array, check_same_length


def _average_ranks(x: np.ndarray) -> np.ndarray:
    """1-based ranks; tied values receive the mean of the ranks they span."""
    order = np.argsort(x, kind="mergesort")
    sorted_x = x[order]
    ranks = np.empty(len(x), dtype=np.float64)
    start = 0
    while start < len(x):
        end = start
        while end + 1 < len(x) and sorted_x[end + 1] == sorted_x[start]:
            end += 1
        ranks[order[start : end + 1]] = (start + end) / 2.0 + 1.0
        start = end + 1
    return ranks


def _prepare(x, y):
    xa = as_float_array(x, "x", ndim=1)
    ya = as_float_array(y, "y", ndim=1)
    check_same_length(xa, ya, "x", "y")
    if len(xa) < 2:
        raise ValueError("at least two observations are required")
    return xa, ya


def spearman_rho(x, y) -> float:
    """Spearman rank correlation: Pearson correlation of average ranks (tie-aware).

    Raises :class:`DegenerateInputError` if either input is constant (undefined).
    """
    xa, ya = _prepare(x, y)
    rx, ry = _average_ranks(xa), _average_ranks(ya)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    denom = np.sqrt(np.sum(rx**2) * np.sum(ry**2))
    if denom == 0.0:
        raise DegenerateInputError("Spearman rho is undefined for a constant input")
    return float(np.clip(np.sum(rx * ry) / denom, -1.0, 1.0))


def kendall_tau_b(x, y) -> float:
    """Kendall's tau-b: ``(C - D) / sqrt((n0 - n1)(n0 - n2))``.

    ``C``/``D`` count concordant/discordant pairs, ``n0 = n(n-1)/2``, and ``n1``/``n2``
    count pairs tied in ``x``/``y`` (pairs tied in both are in both). Uses an O(n^2)
    pairwise comparison, intended for the small ``n`` of method-level rankings and
    modest incident counts. Raises :class:`DegenerateInputError` if either input is
    constant (undefined).
    """
    xa, ya = _prepare(x, y)
    n = len(xa)
    iu = np.triu_indices(n, k=1)
    sx = np.sign(xa[:, None] - xa[None, :])[iu]
    sy = np.sign(ya[:, None] - ya[None, :])[iu]
    n0 = n * (n - 1) / 2.0
    n1 = float(np.sum(sx == 0))
    n2 = float(np.sum(sy == 0))
    denom = np.sqrt((n0 - n1) * (n0 - n2))
    if denom == 0.0:
        raise DegenerateInputError("Kendall tau-b is undefined for a constant input")
    return float(np.clip(np.sum(sx * sy) / denom, -1.0, 1.0))
