import numpy as np
import pytest

from phantomcontrol import accuracy, brier_score, macro_f1


# ---- accuracy -------------------------------------------------------------------------
def test_accuracy_hand_value():
    assert accuracy([0, 1, 2, 2], [0, 1, 1, 2]) == pytest.approx(0.75)


def test_accuracy_string_labels():
    assert accuracy(["a", "b"], ["a", "c"]) == pytest.approx(0.5)


def test_accuracy_extremes():
    assert accuracy([1, 2], [1, 2]) == 1.0
    assert accuracy([1, 2], [2, 1]) == 0.0


@pytest.mark.parametrize("t,p", [([], []), ([1, 2], [1]), ([[1, 2]], [[1, 2]])])
def test_accuracy_invalid(t, p):
    with pytest.raises(ValueError):
        accuracy(t, p)


# ---- macro F1 -------------------------------------------------------------------------
def test_macro_f1_hand_value():
    # y_true=[0,0,1,1,2,2], y_pred=[0,1,1,1,2,0]
    # class0: TP1 FP1 FN1 -> 2/4 = 1/2 ; class1: TP2 FP1 FN0 -> 4/5 ; class2: TP1 FP0 FN1 -> 2/3
    # macro = (1/2 + 4/5 + 2/3)/3 = 59/90
    got = macro_f1([0, 0, 1, 1, 2, 2], [0, 1, 1, 1, 2, 0])
    assert got == pytest.approx(59 / 90)


def test_macro_f1_perfect_and_worst():
    assert macro_f1([0, 1, 2], [0, 1, 2]) == 1.0
    assert macro_f1([0, 1], [1, 0]) == 0.0


def test_macro_f1_differs_from_accuracy_under_imbalance():
    y_true = [0] * 9 + [1]
    y_pred = [0] * 10  # never predicts the rare class
    assert accuracy(y_true, y_pred) == pytest.approx(0.9)
    # class0: TP9 FP1 FN0 -> 18/19 ; class1: TP0 FP0 FN1 -> 0
    assert macro_f1(y_true, y_pred) == pytest.approx((18 / 19) / 2)


def test_macro_f1_predicted_only_class_counts_as_zero():
    # union labels {0,1}; class 1 is only predicted, F1 = 0
    assert macro_f1([0, 0], [0, 1]) == pytest.approx((2 / 3 + 0.0) / 2)


def test_macro_f1_explicit_labels_absent_class_uses_zero_division():
    assert macro_f1([0, 1], [0, 1], labels=[0, 1, 2]) == pytest.approx(2 / 3)
    assert macro_f1([0, 1], [0, 1], labels=[0, 1, 2], zero_division=1.0) == pytest.approx(1.0)


def test_macro_f1_label_order_irrelevant():
    a = macro_f1([0, 1, 2, 2], [0, 2, 2, 1], labels=[0, 1, 2])
    b = macro_f1([0, 1, 2, 2], [0, 2, 2, 1], labels=[2, 0, 1])
    assert a == b


def test_macro_f1_string_labels_match_int_labels():
    ints = macro_f1([0, 0, 1, 1, 2, 2], [0, 1, 1, 1, 2, 0])
    strs = macro_f1(list("aabbcc"), list("abbbca"))
    assert ints == pytest.approx(strs)


@pytest.mark.parametrize(
    "kwargs",
    [dict(labels=[]), dict(labels=[0, 0]), dict(zero_division=2.0), dict(zero_division=-0.1)],
)
def test_macro_f1_invalid_args(kwargs):
    with pytest.raises(ValueError):
        macro_f1([0, 1], [0, 1], **kwargs)


def test_macro_f1_invalid_inputs():
    with pytest.raises(ValueError):
        macro_f1([], [])
    with pytest.raises(ValueError):
        macro_f1([0, 1], [0])


# ---- Brier ----------------------------------------------------------------------------
def test_brier_perfect_is_zero():
    assert brier_score([[1.0, 0.0], [0.0, 1.0]], [0, 1]) == 0.0


def test_brier_maximally_wrong_binary_is_two():
    assert brier_score([[0.0, 1.0]], [0]) == pytest.approx(2.0)


def test_brier_uninformative_uniform_binary():
    # each row: 0.5^2 + 0.5^2 = 0.5
    assert brier_score([[0.5, 0.5], [0.5, 0.5]], [0, 1]) == pytest.approx(0.5)


def test_brier_hand_value_three_class():
    # (0.7-1)^2 + 0.2^2 + 0.1^2 = 0.09 + 0.04 + 0.01 = 0.14
    assert brier_score([[0.7, 0.2, 0.1]], [0]) == pytest.approx(0.14)


def test_brier_hand_value_mean_over_rows():
    # row1 = 0 ; row2 = 0.25 + 0.25 = 0.5 ; mean = 0.25
    assert brier_score([[1.0, 0.0], [0.5, 0.5]], [0, 1]) == pytest.approx(0.25)


def test_brier_within_range_on_random_inputs():
    rng = np.random.default_rng(1)
    p = rng.dirichlet(np.ones(4), size=300)
    y = rng.integers(0, 4, size=300)
    assert 0.0 <= brier_score(p, y) <= 2.0


@pytest.mark.parametrize(
    "probs,y",
    [
        ([[0.5, 0.6]], [0]),  # rows do not sum to 1
        ([[1.2, -0.2]], [0]),  # outside [0, 1]
        ([[0.5, 0.5]], [2]),  # label out of range
        ([[0.5, 0.5]], [-1]),
        ([[0.5, 0.5]], [0.0]),  # non-integer label
        ([[0.5, 0.5]], [0, 1]),  # length mismatch
        ([0.5, 0.5], [0]),  # not 2-D
        ([[float("nan"), 1.0]], [0]),
        ([], []),
    ],
)
def test_brier_invalid(probs, y):
    with pytest.raises(ValueError):
        brier_score(probs, y)
