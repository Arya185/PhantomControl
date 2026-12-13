# Frozen Protocol — Main Evaluation (written before any main-sample data were downloaded or inspected)

**Title:** *Are We Measuring Attribution or Context? A Validity Audit of Early AI Agent Model Attribution.*
Date: 2026-12-13. Hash: `protocol.sha256` (SHA-256 of this file). Deviations after the freeze are listed in `limitations.md`; nothing here is edited silently.

**Status of knowledge at freeze.** The Phase R2 pilot results are known to the author (macro-F1 0.627 random split, 0.377 held-out repositories, date-only 0.494, size+date 0.479). The pilot is exploratory and is **not** pooled with the main sample. No outcome from the main sample has been seen.

**Scope.** A defensive benchmark-validity study of early *model* attribution on one platform's cloud-agent logs. It is not an identification tool, builds no signature and no evasion method, and makes no claim about controller identity, intent, autonomy, supervision level or the six official actor categories. Scaffold attribution stays infeasible unless independently documented scaffold ground truth appears.

## 1. Primary question and estimands

**Question.** In an independent sample, how much do (a) evaluation design and (b) simple contextual metadata change the apparent success of early model attribution from masked log prefixes?

Confirmatory estimands (family **C**, macro-F1, session-weighted, k = 10 entries, primary seed 11):
* **C1, design effect** Δ_design = macroF1(F4, A random split) − macroF1(F4, B repository-held-out). *Replicated* iff Holm-adjusted p < 0.05 **and** Δ_design ≥ 0.05 (the margin used in the pilot).
* **C2, context effect** Δ_context = macroF1(F4, B) − macroF1(F3 size+date, B). Outcome is three-valued: *behaviour above metadata* (Holm-adjusted p < 0.05, Δ > 0), *metadata above behaviour* (adjusted p < 0.05, Δ < 0), otherwise *inconclusive*. The pilot's result was inconclusive; a different main-sample outcome is reported as it is.
* **C3, metadata above majority** Δ_meta = macroF1(F3, B) − macroF1(F0, B). Supported iff adjusted p < 0.05 and Δ > 0.

Everything not listed here is secondary or exploratory.

## 2. Data

* Source: Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f`; CC BY 4.0 with `DATA_LICENSE` restrictions; public, ungated.
* **Independent shard selection:** `random.Random(20261216).sample(non_pilot_shards, 24)` where `non_pilot_shards` = the 500 shard indices excluding the pilot's {37, 47, 156, 175, 451}. Shard inclusion probability = 24/500 = 4.8% (equal). Within a shard every session is a candidate (session-level inclusion probability 1, subject to the complete-prefix rule). About 2.9 GB of log shards, about 3× the pilot's log download; the session and task tables from the pilot are reused (they are the full public tables).
* **Separation from the pilot:** disjoint shards. Repositories can recur in both samples; the overlap is reported, the primary analysis keeps them, and secondary S7 excludes them.
* No text, tool arguments, code, account names or raw identifiers are retained; repository and session identifiers appear only as salted hashes in scratch files.

## 3. Eligibility cascade (each count reported)

1. Entries `entry_index` 0–9 all present in the selected shards. 2. Recorded model label present (non-null, non-empty). 3. Repository known through `agent_tasks`. 4. Not in the Phase R1 sample (sessions, tasks, or their repositories). 5. At least 10 log entries.
**Class eligibility (primary, same as pilot):** ≥100 sessions in ≥10 repositories. Classes below it are dropped and counted.

## 4. Labels and normalisation

Recorded model string = `agent_sessions.model`, recorded and unverified. Model label = string with a leading `sweagent-capi:` removed. Scaffold label only if the prefix is recorded; bare names have scaffold *unrecorded*; a scaffold analysis needs ≥2 recorded scaffold values with ≥100 sessions in ≥10 repositories, else infeasible. **Normalisation policy** for aggregate label-consistency measures: `norm(s)` = lowercase with every non-alphanumeric character removed; an in-log model string is *consistent* with the label if `norm(log) == norm(label)` or `norm(log)` starts with `norm(label)`; *unnamed* if it is absent or `unknown`; otherwise *conflicting*. Neither field is treated as verified ground truth.

## 5. Features, baselines and estimator (unchanged from the pilot; no new feature engineering)

Baselines F0 majority, F1 size (duration, prompt length, entries seen), F2 date, F3 size+date. F4 masked early behaviour (first *k* entries: role and finish-reason counts, top-20 tool-name counts, token sums, fraction with reasoning tokens, inter-entry gap statistics). Never used: model/resolved-model fields, fingerprints, cost fields, identifiers, text. Exploratory sets F5 (trigger only), F6 (F4+F3). Estimator `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)`, balanced sample weights, no tuning. Primary k = 10; k = 3 and 30 exploratory.

## 6. Evaluation conditions

* **A** stratified 5-fold by session; **B** `StratifiedGroupKFold` 5 folds, groups = repository. Seeds 11 (primary), 12, 13 (robustness, only for F0–F3 and F4 at k = 10). All other feature sets, k values and secondary reruns use seed 11.
* **T1 time-ordered:** sessions sorted by creation time; train = earliest 70%, test = latest 30%. **T2 time-ordered and repository-disjoint:** as T1 with every repository that has any test session removed from the training set. Macro-F1 over classes with ≥20 true test sessions in ≥5 repositories; infeasible if fewer than 3 such classes, or (T2) if the remaining training set has fewer than 30% of the T1 training sessions or fewer than 3 classes with ≥50 sessions.

## 7. Secondary inferential family **S** (Holm-adjusted together)

All differences are paired on the same sessions, F4 at k = 10 unless stated.
S1 Δ_design, **repository-balanced** estimand (each session weighted 1/(sessions in its repository), weighted macro-F1). S2 Δ_design excluding the single largest repository. S3 Δ_design with at most 25 sessions per repository (seeded sample, seed 20261218). S4 Δ_context, repository-balanced. S5 Δ_context under T1. S6 Δ_context under T2. S7 Δ_design on repositories absent from the pilot's analysed set. S8 Δ_design restricted to the pilot's five classes (claude-opus-4.6, claude-sonnet-4.5, claude-sonnet-4.6, gpt-5.3-codex, gpt-5.4). S9 Δ_design with strict class thresholds (≥200 sessions in ≥20 repositories). S10 Δ_design with lenient thresholds (≥50 sessions in ≥5 repositories). S11 design effect against time: macroF1(F4, A) − macroF1(F4, T1) on the same T1 test sessions.
Any member that cannot meet the support rule in §9 is reported as infeasible and removed from the family.

## 8. Uncertainty and multiple comparisons

Repository-clustered percentile bootstrap (`group_bootstrap_ci`, 2,000 resamples, seed 20261217). Bootstrap two-sided p-value p = (1 + 2·min(#{rep ≤ 0}, #{rep ≥ 0})) / (B + 1), capped at 1. **Holm** (`holm_adjust`) separately within family C (3 tests) and family S (feasible members). Intervals are 95% unadjusted and are reported next to adjusted p-values. Assumptions: repositories are independent clusters; sessions within a repository are dependent; a few dominant repositories make percentile intervals unstable, so results are paired with concentration statistics (top-1, top-5 shares, effective number of repositories 1/Σ s², and the effective sample size of the F4 correctness indicator from `effective_sample_size`). Exploratory analyses carry no adjusted claims.

## 9. Minimum evidence and infeasibility

A comparison is **feasible** only with ≥3 classes, each with ≥20 evaluated sessions in ≥5 repositories, and ≥30 repositories overall; otherwise it is reported as infeasible and the protocol is not relaxed. The main analysis requires ≥50 analysed repositories and ≥3 classes.

## 10. Missing data

Sessions with a missing model label are excluded from modelling and compared descriptively with the labelled ones (by date decile, trigger, repository concentration). Missing numeric entries are passed to the estimator unchanged. No imputation.

## 11. Representativeness (descriptive, pre-specified)

Compare the analysed sample, the complete-prefix sessions and the shards' session set with the **full sessions table** on: recorded-label distribution including missing, date decile (deciles of the full table), trigger type, share prefixed, and repository concentration. Distance = total variation distance between categorical distributions. Report whether the complete-prefix requirement shifts these distributions.

## 12. Stopping rules

Stop and report if: the log download exceeds 4.5 GB; preparation exceeds 30 minutes; fewer than 50 repositories or 3 classes qualify; or any step needs raw text or identifiers. No change of primary outcomes, thresholds, features or classes after outcomes are seen.

## 13. Exploratory (no adjusted claims)

k curve; F5, F6; seeds 12 and 13 beyond the sets above; label-quality descriptives; per-class results; missing-versus-labelled comparisons.

## 14. Pre-existing code and ethics

Pre-existing and reused unchanged: `src/phantomcontrol/` (`macro_f1`, `group_bootstrap_ci`, `holm_adjust`, `effective_sample_size`), the Phase R2 scripts (adapted copies are new files under `main/scripts/`). Only aggregates are published; no operational signatures, no raw traces. Dual-use note: the audit lowers, not raises, the risk of over-trusting attribution; the features are generic counts and are not released as a classifier.
