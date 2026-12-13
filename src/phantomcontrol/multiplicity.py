"""Multiple-comparison adjustment."""

from __future__ import annotations

import numpy as np

from ._validation import as_float_array


def holm_adjust(pvalues) -> np.ndarray:
    """Holm-Bonferroni step-down adjusted p-values (controls family-wise error rate).

    Sort ascending ``p_(1) <= ... <= p_(m)``; ``adj_(i) = min(1, max_{j<=i} (m-j+1) p_(j))``;
    returned in the original order. Valid under arbitrary dependence between tests.
    """
    p = as_float_array(pvalues, "pvalues", ndim=1)
    if np.any(p < 0) or np.any(p > 1):
        raise ValueError("pvalues must lie in [0, 1]")
    m = len(p)
    order = np.argsort(p, kind="mergesort")
    scaled = (m - np.arange(m)) * p[order]
    adj_sorted = np.minimum(1.0, np.maximum.accumulate(scaled))
    out = np.empty(m)
    out[order] = adj_sorted
    return out
