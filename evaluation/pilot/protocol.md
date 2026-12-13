# Pilot Protocol (FROZEN before any data download or performance result)

Phase R2, 2026-12-13. Written before downloading shards and before any model was fitted. The file's SHA-256 is recorded in the results table (`evaluation_results.csv`, column `protocol_sha256`). Changes after this point would be listed in `limitations.md` as deviations.

**What this is.** An evaluation audit: how far evaluation design, label completeness and simple metadata change the apparent success of early model attribution on AgentLogs. **What it is not:** an operational fingerprinting tool, or evidence about controller identity, intent, autonomy or the six official actor categories.

## 1. Data and terms

* Source: Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f` (release 1.0-20261008), public and ungated, CC BY 4.0 with `DATA_LICENSE` restrictions (comply with GitHub terms; responsibility for the rights of people in the data). Retrieval date is recorded in `dataset_summary.md`.
* Download only: `agent_sessions/*` (3 parts), `agent_tasks/*` (1 part), and **5 `agent_session_logs` shards** chosen with `random.Random(20261214).sample(range(505), 5)`. About 0.9 GB. No other table.
* Data are kept outside the repository (scratch area). Nothing from message text, tool arguments, code or account names is read into any output. Repository names and session identifiers are replaced by salted hashes in any saved intermediate; only aggregates are written to the repository.

## 2. Labels

* **Recorded model string** = `agent_sessions.model`, taken as a *recorded label, not an independently verified identity*.
* **Model label** = the recorded string with a leading `sweagent-capi:` removed, if present.
* **Scaffold label** = `sweagent-capi` only when the recorded string carries that explicit prefix. A bare model name is **not** assigned a scaffold; it is "scaffold unrecorded". A scaffold analysis is run only if at least two distinct *recorded* scaffold values each have at least the minimum support below; otherwise it is reported as infeasible. "Prefixed vs unprefixed" is **not** treated as a scaffold classification.
* **Missing label** = null or empty `model`. Reported, excluded from modelling.

## 3. Eligible sessions and exclusions (applied in this order, each count reported)

1. Session present in the selected log shards with entries `entry_index` 0–9 all present (complete prefix).
2. Recorded label non-missing.
3. Repository known via `agent_tasks` (task id → repository); sessions without it are excluded.
4. **R1 exclusion:** every session and task inspected in Phase R1 (rows at the seeded offsets listed in `research/restart/exploratory_observations.md`, re-derived from the same files) is removed, **together with all sessions from the repositories they belong to**.
5. At least 10 log entries (so that the primary prefix is complete).

Class eligibility (fixed a priori): a model class is analysed only if it has **at least 100 eligible sessions in at least 10 distinct repositories**. Other classes are dropped and counted. If fewer than 3 classes qualify, the pilot stops and reports the blocker; thresholds are **not** relaxed.

## 4. Features (all session-level; whitelist, nothing else is read)

From the first *k* log entries only (primary *k* = 10; exploratory *k* = 3 and 30):
* **Behaviour (masked):** counts of entry roles; counts of tool-call function names (vocabulary = names observed in eligible sessions, top 20, others pooled); counts of `finish_reason` values; sums of prompt, completion, reasoning and cached token counts; fraction of entries with reasoning tokens; mean, maximum and spread of gaps between `created` timestamps where present.
* **Never used as features:** `model`, `resolved_model`, `system_fingerprint`, any `properties.*model*` field, cost or billing fields (`copilot_usage` cost, `total_nano_aiu`, `usage` credit fields in the sessions table), identifiers, free text, tool arguments or results.

Baseline feature sets:
* **F0** majority class. **F1 size:** session duration (seconds), prompt length (characters), number of log entries seen for the session in the selected shards. **F2 date:** creation time as days since 2025-05-11. **F3 size + date.**
* **F4 behaviour (masked, k).** **F5 trigger channel only** (exploratory). **F6 behaviour + size + date** (exploratory).

## 5. Estimator and evaluation conditions

* One estimator for all non-trivial feature sets: `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)`, with balanced sample weights computed on each training fold. No tuning of any kind. F0 uses `DummyClassifier(most_frequent)`.
* **Condition A, conventional:** stratified 5-fold cross-validation by session, shuffled.
* **Condition B, repository-independent:** `StratifiedGroupKFold`, 5 folds, groups = repository, shuffled. No repository appears in both training and test folds.
* Out-of-fold predictions are pooled. Primary seed 11; seeds 12 and 13 repeated as a robustness range. If B cannot form 5 non-empty folds, report that.

## 6. Leakage audit (descriptive; reported separately from attribution)

On the first 10 and 30 entries, over eligible sessions: the share of sessions with any non-null `data.model`; the share whose normalised `data.model` equals the recorded model label; the share whose serialised entries contain the recorded model name or a model-family string (`claude`, `gpt`, `gemini`, `o1`, `o3`). An **unmasked identifier reader** (predicts the label from `data.model`) is evaluated only as the leakage ceiling and is **not** reported as attribution performance.

## 7. Metrics and uncertainty

Macro-F1 (the repository's `macro_f1` over the eligible classes; cross-checked against scikit-learn in the script), balanced accuracy, class support, missing-label rate (whole sessions table and eligible set), repository-group counts, differences between conditions. **Repository-clustered 95% bootstrap intervals** (`group_bootstrap_ci`, 2,000 resamples, seed 20261215) only if the evaluated set has **at least 30 repositories**; otherwise descriptive only.

## 8. Primary outcomes (confirmatory within this pilot) and the only pre-specified margin

* **P1, evaluation-design effect:** macro-F1(F4, Condition A) − macro-F1(F4, Condition B), primary seed, *k* = 10. Called *material* only if the interval excludes 0 **and** the point estimate is at least **0.05** (a declared, arbitrary margin, not tuned).
* **P2, metadata baselines:** macro-F1 of F0, F1, F2, F3 and F4 under Condition B, and the descriptive ratio (F3 − F0) / (F4 − F0) when F4 − F0 > 0.
* **P3, leakage prevalence** (§6).

Everything else, including *k* curves, F5, F6, seed repeats and per-class results, is **exploratory**. No threshold, subset, class set or outcome is changed after seeing results; any deviation is recorded.

## 9. Interpretation limits (declared in advance)

Results describe one platform's cloud agent on user-initiated sessions, five random log shards, and recorded (unverified) labels. They do not estimate the population quantity precisely, and they say nothing about controller identity, intent, autonomy or the six actor types.

## 10. Reproducibility

Scratch virtual environment (Python 3.12.2): pandas, pyarrow, scikit-learn, numpy, versions recorded in `dataset_summary.md`. Scripts in `scripts/`. Commands and seeds recorded in `statistical_summary.md`. The pre-existing PhantomControl code `src/phantomcontrol/` (metrics and `group_bootstrap_ci`) is reused unchanged and must be declared as pre-existing in any submission.
