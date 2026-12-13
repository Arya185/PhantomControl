"""PhantomControl: generic evaluation utilities. Phase 2A: metrics and statistics.
Phase 2A.1 (additive): matched-pair, group-aware and multiplicity utilities."""

from ._validation import DegenerateInputError
from .bootstrap import BootstrapResult, mean_difference, paired_bootstrap_ci
from .classification import accuracy, brier_score, macro_f1
from .decision import (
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
from .grouped import (
    EffectiveSampleSize,
    GroupBootstrapResult,
    effective_sample_size,
    group_bootstrap_ci,
    intraclass_correlation,
)
from .information import shannon_entropy
from .multiplicity import holm_adjust
from .paired import (
    ConsistencyResult,
    FlipSymmetryResult,
    JointCorrectnessResult,
    PairedBinaryResult,
    PairedBinaryTable,
    consistency_rate,
    correct_rate_difference,
    decision_consistency,
    flip_symmetry_test,
    harmful_share_of_flips,
    joint_correct_rate,
    joint_correctness,
    mcnemar_exact_pvalue,
    min_discordant_for_significance,
    paired_binary_comparison,
    paired_binary_table,
)
from .rank_correlation import kendall_tau_b, spearman_rho

__all__ = [
    "BootstrapResult",
    "ConsistencyResult",
    "DegenerateInputError",
    "EffectiveSampleSize",
    "FlipSymmetryResult",
    "GroupBootstrapResult",
    "JointCorrectnessResult",
    "PairedBinaryResult",
    "PairedBinaryTable",
    "accuracy",
    "bayes_action",
    "belief_given_context",
    "brier_score",
    "build_loss_matrix",
    "consistency_rate",
    "correct_rate_difference",
    "decision_consistency",
    "decision_regret",
    "effective_sample_size",
    "expected_decision_loss",
    "expected_loss_per_action",
    "flip_symmetry_test",
    "group_bootstrap_ci",
    "harmful_share_of_flips",
    "holm_adjust",
    "incident_losses",
    "incident_regrets",
    "intraclass_correlation",
    "joint_correct_rate",
    "joint_correctness",
    "joint_states",
    "kendall_tau_b",
    "macro_f1",
    "mcnemar_exact_pvalue",
    "mean_difference",
    "min_discordant_for_significance",
    "paired_binary_comparison",
    "paired_binary_table",
    "paired_bootstrap_ci",
    "shannon_entropy",
    "spearman_rho",
]
