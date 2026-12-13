"""Decision loss / regret tests.

All loss values below are arbitrary toy numbers chosen so results can be checked by
hand. They are NOT research assumptions and carry no scientific meaning.
"""

import numpy as np
import pytest

from phantomcontrol import (
    bayes_action,
    belief_given_context,
    build_loss_matrix,
    decision_regret,
    expected_decision_loss,
    expected_loss_per_action,
    incident_losses,
    incident_regrets,
    joint_states,
)

# Rows = actions (0=wait, 1=act); columns = states (0=x, 1=y).
L = np.array([[0.0, 10.0], [3.0, 3.0]])


# ---- realised loss and regret -----------------------------------------------------------
def test_incident_losses_hand_values():
    got = incident_losses(L, actions=[0, 1, 0], true_states=[0, 0, 1])
    assert got == pytest.approx([0.0, 3.0, 10.0])


def test_incident_regrets_hand_values():
    # oracle loss per state = [0, 3]; regrets: 0-0, 3-0, 10-3
    got = incident_regrets(L, actions=[0, 1, 0], true_states=[0, 0, 1])
    assert got == pytest.approx([0.0, 3.0, 7.0])


def test_aggregates_are_means():
    assert expected_decision_loss(L, [0, 1, 0], [0, 0, 1]) == pytest.approx(13 / 3)
    assert decision_regret(L, [0, 1, 0], [0, 0, 1]) == pytest.approx(10 / 3)


def test_probabilistic_ground_truth():
    truth = [[0.5, 0.5]]
    assert expected_decision_loss(L, [0], truth) == pytest.approx(5.0)  # 0.5*0 + 0.5*10
    assert decision_regret(L, [0], truth) == pytest.approx(3.5)  # 0.5*0 + 0.5*(10-3)


def test_one_hot_and_index_inputs_agree():
    idx = [0, 1, 1, 0]
    onehot = np.eye(2)[idx]
    acts = [0, 1, 0, 1]
    assert decision_regret(L, acts, idx) == decision_regret(L, acts, onehot)


def test_regret_zero_iff_oracle_action_taken():
    # oracle action: state x -> wait(0), state y -> act(1)
    assert decision_regret(L, [0, 1], [0, 1]) == 0.0


def test_regret_is_never_negative_even_with_negative_losses():
    rng = np.random.default_rng(2)
    for _ in range(50):
        loss = rng.normal(size=(4, 5))  # arbitrary signs
        n = 30
        acts = rng.integers(0, 4, size=n)
        truth = rng.dirichlet(np.ones(5), size=n)
        assert np.all(incident_regrets(loss, acts, truth) >= -1e-12)


def test_regret_equals_loss_minus_oracle_loss():
    rng = np.random.default_rng(3)
    loss = rng.uniform(0, 5, size=(3, 4))
    acts = rng.integers(0, 3, size=20)
    states = rng.integers(0, 4, size=20)
    expected = loss[acts, states] - loss.min(axis=0)[states]
    assert incident_regrets(loss, acts, states) == pytest.approx(expected)


def test_loss_shift_leaves_regret_unchanged():
    # Regret is invariant to adding a constant to all losses; raw loss is not.
    acts, states = [0, 1, 0], [0, 0, 1]
    assert decision_regret(L + 7.0, acts, states) == pytest.approx(decision_regret(L, acts, states))
    assert expected_decision_loss(L + 7.0, acts, states) == pytest.approx(
        expected_decision_loss(L, acts, states) + 7.0
    )


# ---- Bayes action ---------------------------------------------------------------------
def test_expected_loss_per_action_hand_values():
    # q = (0.8, 0.2): wait = 0.2*10 = 2.0 ; act = 3.0
    assert expected_loss_per_action(L, [0.8, 0.2]) == pytest.approx([2.0, 3.0])


def test_bayes_action_switches_at_threshold():
    # wait costs 10*q_y, act costs 3 -> indifferent at q_y = 0.3
    assert bayes_action(L, [0.8, 0.2]) == 0
    assert bayes_action(L, [0.6, 0.4]) == 1


def test_bayes_action_tie_breaks_to_lowest_index():
    assert bayes_action(L, [0.7, 0.3]) == 0  # exactly indifferent: 3.0 vs 3.0


def test_bayes_action_batched():
    got = bayes_action(L, [[0.8, 0.2], [0.6, 0.4]])
    assert list(got) == [0, 1]


def test_bayes_action_minimises_expected_loss_and_regret():
    rng = np.random.default_rng(4)
    loss = rng.uniform(0, 10, size=(5, 4))
    for _ in range(100):
        q = rng.dirichlet(np.ones(4))
        risks = expected_loss_per_action(loss, q)
        best = bayes_action(loss, q)
        assert risks[best] <= risks.min() + 1e-12
        # Same ordering for expected regret (regret = loss - state-wise constant).
        regret_risks = expected_loss_per_action(loss - loss.min(axis=0), q)
        assert int(np.argmin(regret_risks)) == int(np.argmin(risks))


def test_perfect_beliefs_give_zero_regret():
    rng = np.random.default_rng(5)
    loss = rng.uniform(0, 10, size=(4, 6))
    truth = rng.integers(0, 6, size=40)
    acts = bayes_action(loss, np.eye(6)[truth])
    assert decision_regret(loss, acts, truth) == pytest.approx(0.0)


# ---- contextual state: loss depends on more than the actor ----------------------------
def _contextual_setup():
    actors = ["x", "y"]
    contexts = ["lo", "hi"]
    states = joint_states(actors, contexts)
    actions = ["wait", "act"]

    def loss_fn(action, state):
        actor, ctx = state
        if action == "act":
            return 3.0
        if actor == "x":
            return 0.0
        return 10.0 if ctx == "hi" else 2.0

    return states, actions, build_loss_matrix(actions, states, loss_fn)


def test_joint_states_order_is_deterministic():
    assert joint_states(["x", "y"], ["lo", "hi"]) == [
        ("x", "lo"),
        ("x", "hi"),
        ("y", "lo"),
        ("y", "hi"),
    ]


def test_same_actor_belief_different_action_in_different_context():
    states, actions, loss = _contextual_setup()
    actor_probs = {"x": 0.5, "y": 0.5}
    q_lo = belief_given_context(states, actor_probs, ("lo",))
    q_hi = belief_given_context(states, actor_probs, ("hi",))
    # lo: wait = 0.5*0 + 0.5*2 = 1 < 3 -> wait ; hi: wait = 0.5*0 + 0.5*10 = 5 > 3 -> act
    assert expected_loss_per_action(loss, q_lo) == pytest.approx([1.0, 3.0])
    assert expected_loss_per_action(loss, q_hi) == pytest.approx([5.0, 3.0])
    assert actions[bayes_action(loss, q_lo)] == "wait"
    assert actions[bayes_action(loss, q_hi)] == "act"


def test_actor_only_loss_cannot_express_context_dependence():
    # Collapsing context (loss identical across contexts) removes the effect.
    states = joint_states(["x", "y"], ["lo", "hi"])
    loss = build_loss_matrix(
        ["wait", "act"], states, lambda a, s: 3.0 if a == "act" else (0.0 if s[0] == "x" else 8.0)
    )
    q_lo = belief_given_context(states, {"x": 0.5, "y": 0.5}, ("lo",))
    q_hi = belief_given_context(states, {"x": 0.5, "y": 0.5}, ("hi",))
    assert bayes_action(loss, q_lo) == bayes_action(loss, q_hi)


def test_belief_given_context_validation():
    states = joint_states(["x", "y"], ["lo", "hi"])
    with pytest.raises(ValueError):
        belief_given_context(states, {"x": 0.5, "y": 0.5}, ("mid",))  # unknown context
    with pytest.raises(ValueError):
        belief_given_context(states, {"x": 0.5, "y": 0.4}, ("lo",))  # does not sum to 1
    with pytest.raises(ValueError):
        belief_given_context(states, {"z": 1.0}, ("lo",))  # unknown actor


def test_build_loss_matrix_and_joint_states_validation():
    with pytest.raises(ValueError):
        joint_states()
    with pytest.raises(ValueError):
        joint_states(["a", "a"])
    with pytest.raises(ValueError):
        joint_states([])
    with pytest.raises(ValueError):
        build_loss_matrix(["a", "a"], ["s"], lambda a, s: 0.0)
    with pytest.raises(ValueError):
        build_loss_matrix(["a"], [], lambda a, s: 0.0)
    with pytest.raises(ValueError):
        build_loss_matrix(["a"], ["s"], lambda a, s: float("nan"))


# ---- invalid inputs -------------------------------------------------------------------
@pytest.mark.parametrize(
    "acts,truth",
    [
        ([2], [0]),  # action out of range
        ([-1], [0]),
        ([0.0], [0]),  # non-integer action
        ([0], [2]),  # state out of range
        ([0], [0.0]),  # non-integer state indices
        ([0, 1], [0]),  # length mismatch
        ([0], [[0.5, 0.6]]),  # distribution not normalised
        ([0], [[1.0, 0.0, 0.0]]),  # wrong number of states
        ([], []),
    ],
)
def test_invalid_decision_inputs(acts, truth):
    with pytest.raises(ValueError):
        incident_losses(L, acts, truth)
    with pytest.raises(ValueError):
        incident_regrets(L, acts, truth)


@pytest.mark.parametrize(
    "bad_loss", [[0.0, 1.0], [[float("nan"), 0.0]], [[float("inf"), 0.0]], [[]]]
)
def test_invalid_loss_matrix(bad_loss):
    with pytest.raises(ValueError):
        expected_loss_per_action(bad_loss, [0.5, 0.5])


def test_invalid_beliefs_and_tie_tolerance():
    with pytest.raises(ValueError):
        bayes_action(L, [0.5, 0.6])
    with pytest.raises(ValueError):
        bayes_action(L, [1.0, 0.0, 0.0])
    with pytest.raises(ValueError):
        bayes_action(L, [0.5, 0.5], tie_atol=-1.0)
