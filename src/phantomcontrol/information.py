"""Information-theoretic utilities."""

from __future__ import annotations

import numpy as np

from ._validation import as_float_array, check_probabilities


def shannon_entropy(p, base: float = 2.0, axis: int = -1):
    """Shannon entropy ``H(p) = -sum_i p_i log_base p_i`` with ``0 log 0 := 0``.

    ``p`` must be a probability vector (or an array of them along ``axis``).
    Returns a float for 1-D input, otherwise an array. Units: bits for base 2.
    Range: ``0 <= H <= log_base(K)`` with equality at a point mass / uniform.
    """
    if not (np.isfinite(base) and base > 0 and base != 1):
        raise ValueError("base must be positive, finite and not equal to 1")
    arr = as_float_array(p, "p")
    check_probabilities(arr, "p", axis=axis)
    arr = np.clip(arr, 0.0, 1.0)  # absorb sub-tolerance negatives / overshoot
    # Mask zeros so log(0) is never evaluated; their contribution is 0 by convention.
    safe = np.where(arr > 0.0, arr, 1.0)
    h = -np.sum(np.where(arr > 0.0, arr * np.log(safe), 0.0), axis=axis) / np.log(base)
    h = h + 0.0  # turn -0.0 into +0.0
    return float(h) if np.ndim(h) == 0 else h
