"""Attribution-performance metrics: accuracy, macro F1, multiclass Brier score."""

from __future__ import annotations

import numpy as np

from ._validation import (
    as_float_array,
    as_label_array,
    check_probabilities,
    check_same_length,
)


def accuracy(y_true, y_pred) -> float:
    """Fraction of exact label matches, ``mean(1[y_true_i == y_pred_i])``."""
    t = as_label_array(y_true, "y_true")
    p = as_label_array(y_pred, "y_pred")
    check_same_length(t, p, "y_true", "y_pred")
    return float(np.mean(t == p))


def macro_f1(y_true, y_pred, labels=None, zero_division: float = 0.0) -> float:
    """Unweighted mean of per-class F1, ``F1_k = 2 TP_k / (2 TP_k + FP_k + FN_k)``.

    ``labels`` defaults to the union of labels in ``y_true`` and ``y_pred`` (so a class
    that is only ever *predicted* still counts, with F1 = 0). When ``labels`` is given
    explicitly, a class with no true and no predicted instances has an undefined F1
    (0/0); it is assigned ``zero_division`` (default 0.0, matching common practice)
    and still counts in the mean. Predictions outside ``labels`` count as errors for
    the true class but are not themselves scored.
    """
    t = as_label_array(y_true, "y_true")
    p = as_label_array(y_pred, "y_pred")
    check_same_length(t, p, "y_true", "y_pred")
    if labels is None:
        label_list = list(np.unique(np.concatenate([t, p])))
    else:
        label_list = list(labels)
        if len(label_list) == 0:
            raise ValueError("labels must not be empty")
        if len(set(label_list)) != len(label_list):
            raise ValueError("labels must be unique")
    if not 0.0 <= zero_division <= 1.0:
        raise ValueError("zero_division must lie in [0, 1]")

    scores = []
    for k in label_list:
        tp = int(np.sum((t == k) & (p == k)))
        fp = int(np.sum((t != k) & (p == k)))
        fn = int(np.sum((t == k) & (p != k)))
        denom = 2 * tp + fp + fn
        scores.append(zero_division if denom == 0 else 2 * tp / denom)
    return float(np.mean(scores))


def brier_score(probs, y_true) -> float:
    """Multiclass Brier score ``(1/N) sum_i sum_k (p_ik - 1[y_i = k])^2``.

    ``probs`` is ``(N, K)`` with rows summing to 1; ``y_true`` holds integer class
    indices in ``[0, K)``. Range ``[0, 2]``; 0 is perfect. This is the original
    (Brier 1950) multiclass form, *not* the 1/K-normalised variant.
    """
    p = as_float_array(probs, "probs", ndim=2)
    check_probabilities(p, "probs", axis=1)
    y = np.asarray(y_true)
    if y.ndim != 1 or y.size == 0:
        raise ValueError("y_true must be a non-empty 1-dimensional array")
    if not np.issubdtype(y.dtype, np.integer):
        raise ValueError("y_true must contain integer class indices")
    check_same_length(p, y, "probs", "y_true")
    if y.min() < 0 or y.max() >= p.shape[1]:
        raise ValueError(f"y_true indices must lie in [0, {p.shape[1]})")
    onehot = np.zeros_like(p)
    onehot[np.arange(len(y)), y] = 1.0
    return float(np.mean(np.sum((p - onehot) ** 2, axis=1)))
