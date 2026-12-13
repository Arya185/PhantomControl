"""Decision-theoretic evaluation: expected decision loss and decision regret.

Formulation (generic; nothing here knows what an "actor" or "context" is)
-------------------------------------------------------------------------
* ``S``: finite set of *world states*. A state may be any hashable joint object, e.g.
  ``(actor, asset_criticality, privilege_level)``, so loss can depend on context
  beyond the actor category. Callers enumerate states; see :func:`joint_states`.
* ``D``: finite set of *actions*.
* ``L[d, s]``: loss of taking action ``d`` when the world is in state ``s``. Any
  finite real numbers (negative = gain). Supplied by the caller; this module imposes
  no loss values.

For an incident ``i`` with chosen action ``a_i`` and a distribution ``P_i`` over
states (one-hot when ground truth is a single state):

    loss_i   = sum_s P_i(s) L[a_i, s]
    regret_i = sum_s P_i(s) (L[a_i, s] - min_d L[d, s])      (>= 0)

``regret`` is measured against an oracle that knows the true state. It is *not* the
regret against the best action under the method's own belief. Aggregates are plain
means over incidents.

Independence note: ``true_states`` here is the *decision-evaluation* state. It must
be produced independently of the attribution label being scored (see
research/evaluation_assumptions.md); this module cannot enforce that.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence

import numpy as np

from ._validation import as_float_array, check_probabilities, check_same_length

# Two expected losses within this absolute distance are treated as tied (lowest index wins).
TIE_ATOL = 1e-12


def joint_states(*factors: Iterable[Hashable]) -> list[tuple]:
    """Cartesian product of state factors, e.g. ``joint_states(actors, criticality)``.

    Order is deterministic (first factor varies slowest), so column ``j`` of a loss
    matrix always refers to the same state across runs.
    """
    if not factors:
        raise ValueError("at least one factor is required")
    materialised = [list(f) for f in factors]
    for f in materialised:
        if not f:
            raise ValueError("factors must be non-empty")
        if len(set(f)) != len(f):
            raise ValueError("factor values must be unique")
    return list(itertools.product(*materialised))


def build_loss_matrix(
    actions: Sequence[Hashable],
    states: Sequence[Hashable],
    loss_fn: Callable[[Hashable, Hashable], float],
) -> np.ndarray:
    """Tabulate ``loss_fn(action, state)`` into an ``(n_actions, n_states)`` matrix."""
    if len(actions) == 0 or len(states) == 0:
        raise ValueError("actions and states must be non-empty")
    if len(set(actions)) != len(actions) or len(set(states)) != len(states):
        raise ValueError("actions and states must be unique")
    mat = np.array([[loss_fn(a, s) for s in states] for a in actions], dtype=np.float64)
    return _check_loss_matrix(mat)


def belief_given_context(
    states: Sequence[tuple],
    actor_probs: Mapping[Hashable, float],
    context: tuple,
) -> np.ndarray:
    """Belief over joint states ``(actor, *context)`` when the context is observed.

    Places ``actor_probs`` on the states whose context equals ``context`` and zero
    elsewhere. Every actor in ``actor_probs`` must have exactly one matching state.
    """
    belief = np.zeros(len(states))
    for actor, prob in actor_probs.items():
        matches = [j for j, s in enumerate(states) if s[0] == actor and tuple(s[1:]) == tuple(context)]
        if len(matches) != 1:
            raise ValueError(f"no unique state for actor={actor!r}, context={context!r}")
        belief[matches[0]] = prob
    check_probabilities(belief, "belief")
    return belief


def _check_loss_matrix(loss) -> np.ndarray:
    return as_float_array(loss, "loss", ndim=2)


def _as_state_probs(states, n_states: int, name: str) -> np.ndarray:
    """Accept state indices ``(N,)`` (-> one-hot) or distributions ``(N, S)``."""
    arr = np.asarray(states)
    if arr.size == 0:
        raise ValueError(f"{name} must not be empty")
    if arr.ndim == 1:
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError(f"{name} 1-D input must hold integer state indices")
        if arr.min() < 0 or arr.max() >= n_states:
            raise ValueError(f"{name} indices must lie in [0, {n_states})")
        probs = np.zeros((len(arr), n_states))
        probs[np.arange(len(arr)), arr] = 1.0
        return probs
    probs = as_float_array(arr, name, ndim=2)
    if probs.shape[1] != n_states:
        raise ValueError(f"{name} must have {n_states} columns, got {probs.shape[1]}")
    check_probabilities(probs, name, axis=1)
    return probs


def _as_action_indices(actions, n_actions: int) -> np.ndarray:
    a = np.asarray(actions)
    if a.ndim != 1 or a.size == 0:
        raise ValueError("actions must be a non-empty 1-dimensional array")
    if not np.issubdtype(a.dtype, np.integer):
        raise ValueError("actions must be integer action indices")
    if a.min() < 0 or a.max() >= n_actions:
        raise ValueError(f"action indices must lie in [0, {n_actions})")
    return a


def expected_loss_per_action(loss, belief) -> np.ndarray:
    """``R(d | q) = sum_s q(s) L[d, s]`` for every action.

    ``belief`` is ``(S,)`` -> returns ``(D,)``; or ``(N, S)`` -> returns ``(N, D)``.
    """
    L = _check_loss_matrix(loss)
    b = as_float_array(belief, "belief")
    if b.ndim not in (1, 2):
        raise ValueError("belief must be 1-D or 2-D")
    if b.shape[-1] != L.shape[1]:
        raise ValueError(f"belief has {b.shape[-1]} states but loss has {L.shape[1]}")
    check_probabilities(b, "belief", axis=-1)
    return b @ L.T


def bayes_action(loss, belief, tie_atol: float = TIE_ATOL):
    """Index of the action minimising expected loss under ``belief``.

    Ties (within ``tie_atol``) resolve to the lowest action index, so results are
    deterministic. ``belief`` of shape ``(S,)`` returns an int; ``(N, S)`` an int array.
    """
    if tie_atol < 0:
        raise ValueError("tie_atol must be non-negative")
    risks = expected_loss_per_action(loss, belief)
    near_min = risks <= risks.min(axis=-1, keepdims=True) + tie_atol
    idx = np.argmax(near_min, axis=-1)  # first True along the action axis
    return int(idx) if np.ndim(idx) == 0 else idx


def incident_losses(loss, actions, true_states) -> np.ndarray:
    """Per-incident ``sum_s P_i(s) L[a_i, s]``. ``true_states``: indices ``(N,)`` or ``(N, S)``."""
    L = _check_loss_matrix(loss)
    P = _as_state_probs(true_states, L.shape[1], "true_states")
    a = _as_action_indices(actions, L.shape[0])
    check_same_length(a, P, "actions", "true_states")
    return np.sum(P * L[a, :], axis=1)


def incident_regrets(loss, actions, true_states) -> np.ndarray:
    """Per-incident regret versus an oracle that knows the true state (always >= 0)."""
    L = _check_loss_matrix(loss)
    P = _as_state_probs(true_states, L.shape[1], "true_states")
    a = _as_action_indices(actions, L.shape[0])
    check_same_length(a, P, "actions", "true_states")
    oracle = L.min(axis=0)  # best achievable loss in each state
    return np.sum(P * (L[a, :] - oracle), axis=1)


def expected_decision_loss(loss, actions, true_states) -> float:
    """Mean over incidents of the expected loss of the chosen action."""
    return float(np.mean(incident_losses(loss, actions, true_states)))


def decision_regret(loss, actions, true_states) -> float:
    """Mean over incidents of regret versus the state-aware oracle."""
    return float(np.mean(incident_regrets(loss, actions, true_states)))
