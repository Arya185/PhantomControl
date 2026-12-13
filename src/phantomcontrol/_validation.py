"""Shared input validation. Fail loudly: silent coercion hides research errors."""

from __future__ import annotations

import numpy as np

# Absolute tolerance for "sums to one" / "is non-negative" checks on probabilities.
PROB_ATOL = 1e-8


class DegenerateInputError(ValueError):
    """Input is well-formed but the statistic is mathematically undefined for it
    (e.g. rank correlation of a constant vector)."""


def as_float_array(x, name: str, ndim: int | None = None) -> np.ndarray:
    """Convert to a finite float64 array, rejecting NaN/inf and wrong rank."""
    try:
        arr = np.asarray(x, dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if ndim is not None and arr.ndim != ndim:
        raise ValueError(f"{name} must be {ndim}-dimensional, got shape {arr.shape}")
    if arr.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def check_probabilities(p: np.ndarray, name: str, axis: int = -1) -> None:
    """Require entries in [0, 1] and sums of one along ``axis`` (within PROB_ATOL)."""
    if np.any(p < -PROB_ATOL) or np.any(p > 1 + PROB_ATOL):
        raise ValueError(f"{name} entries must lie in [0, 1]")
    sums = p.sum(axis=axis)
    if not np.allclose(sums, 1.0, atol=PROB_ATOL, rtol=0.0):
        raise ValueError(f"{name} must sum to 1 along axis {axis}")


def check_same_length(a, b, name_a: str, name_b: str) -> None:
    if len(a) != len(b):
        raise ValueError(
            f"{name_a} and {name_b} must have equal length ({len(a)} != {len(b)})"
        )


def as_label_array(y, name: str) -> np.ndarray:
    """1-D, non-empty array of hashable labels (any dtype)."""
    arr = np.asarray(y)
    if arr.ndim != 1:
        raise ValueError(f"{name} must be 1-dimensional, got shape {arr.shape}")
    if arr.size == 0:
        raise ValueError(f"{name} must not be empty")
    return arr
