# Statistical Summary (Phase R2)

Pilot-level results on 3,767 sessions, 196 repositories, 5 model classes, as specified in the frozen `protocol.md` (SHA-256 `c1e5fa1a…c1bf1a`, verified unchanged immediately before the run). Confirmatory-within-pilot outcomes are P1, P2 and P3; everything else is **exploratory**. All figures are copied from `evaluation_results.csv`, `bootstrap_results.csv`, `leakage_audit.csv` and the exploratory CSVs. Macro-F1 values were cross-checked against scikit-learn inside the script.

## 1. Primary outcome P1: evaluation-design effect (k = 10, masked behaviour features)

| Condition | Macro-F1 | Balanced accuracy |
|---|---:|---:|
| A: random session split | **0.627** | 0.688 |
| B: held-out repositories | **0.377** | 0.443 |
| **A − B** | **0.251** (95% repository-clustered bootstrap interval 0.105 to 0.305) | |

By the frozen rule (interval excludes 0 and point estimate ≥ 0.05) the evaluation-design effect is **material**. Across the three split seeds: A 0.619–0.627; B 0.365–0.382. The interval is asymmetric and wide because a few repositories dominate (protocol limits in `limitations.md`).

## 2. Primary outcome P2: metadata baselines under repository-held-out evaluation (Condition B, seed 11)

| Feature set | Macro-F1 [95% interval] | Balanced accuracy |
|---|---:|---:|
| F0 majority class | 0.124 [0.097, 0.151] | 0.200 |
| F1 session size | 0.197 [0.156, 0.248] | 0.230 |
| F2 date only | **0.494** [0.389, 0.547] | 0.532 |
| F3 size + date | **0.479** [0.407, 0.515] | 0.502 |
| F4 masked behaviour, k = 10 | **0.377** [0.284, 0.502] | 0.443 |

* F3 − F0 = **+0.355** [0.261, 0.404]: simple metadata is far above the majority baseline.
* F4 − F3 = **−0.102** [−0.175, +0.032]: masked early behaviour does **not** exceed size+date; the interval includes 0, so the result is **inconclusive** (point estimate negative).
* Descriptive ratio (F3 − F0) / (F4 − F0) = 0.355 / 0.253 = **1.40**: metadata alone reaches about 140% of the gain of the behavioural model over the majority baseline.
* Under Condition A (random split) the same comparison looks different: F3 0.621, F4 0.627 (difference +0.006, no interval computed), i.e. no gap between behaviour and metadata. Under repository-held-out evaluation the gap is −0.10. The conclusion about whether behaviour beats metadata thus depends on the evaluation design; the difference between those two differences (about 0.11) was **not** tested.

## 3. Primary outcome P3: direct label leakage (descriptive, not attribution performance)

| Quantity (first k entries, all 4,907 eligible sessions) | k = 10 | k = 30 |
|---|---:|---:|
| Share with a `model` field in some entry (frozen audit; the value `unknown` counts as present) | 61.3% | 99.7% |
| Share whose modal in-log model string equals the recorded label (exact, lowercase) | 47.1% | 30.8% |
| Share whose entry text contains the recorded model string | 32.6% | 37.1% |
| Share whose entry text contains any model-family string | 45.9% | 76.7% |
| Unmasked identifier reader, macro-F1 (exact match; **leakage ceiling, not attribution**) | 0.440 | 0.434 |

Exploratory, with formatting normalised (`exploratory_normalised_identifier_audit.csv`): the log names a model (not `unknown`) in 42.6% of sessions at k = 10 and 46.4% at k = 30; where it does, it equals or extends the recorded label in **96.0%** and **93.2%**. The unmasked reader's macro-F1 rises to 0.636.

Exploratory label-versus-log table (`exploratory_label_vs_log_identifier.csv`, k = 30): for `gpt-5.3-codex` the in-log model is `unknown` in 845 of 965 sessions (88%), for `gpt-5.4` in 232 of 339 (68%); for Claude classes the log usually names a model, in several spellings (for example `claude sonnet 4.5`, `claude-sonnet-4-6`, a dated string). In `claude-sonnet-4.6` sessions the dominant log string equals the label exactly in 58%; in the rest it is `unknown` (520 sessions, 31%), a differently formatted spelling (101 sessions), or a different model (for example 47 sessions whose log string names `claude-sonnet-4-5-…`). 18.7% of `claude-opus-4.6` sessions show more than one distinct model string. **Leakage is therefore family-dependent** (present for Claude-family sessions, largely absent for the GPT-family sessions in this sample), and the two recorded fields (session label, in-log model) disagree in a substantial share of sessions for reasons the data do not explain (possible aliasing, auxiliary calls or fallback; not established).

## 4. Exploratory results (not confirmatory)

| Feature set | k | A random: macro-F1 | B repository-held-out: macro-F1 |
|---|---:|---:|---:|
| F4 masked behaviour | 3 | 0.474 | 0.320 |
| F4 masked behaviour | 10 | 0.627 | 0.377 |
| F4 masked behaviour | 30 | 0.727 | **0.607** |
| F5 trigger channel only | | 0.266 | 0.192 |
| F6 behaviour (k = 10) + size + date | | 0.694 | 0.530 |

* At k = 30, masked behaviour under repository-held-out evaluation (0.607) is above size+date (0.479), point estimates only, no interval. The early-prefix limitation is therefore sharp: with 10 entries the behavioural model does not beat date and size; with 30 it does.
* Seed repeats (12, 13) agree with seed 11 to within about 0.02 in most cells; the largest spread is 0.045 (F4, k = 30, held-out repositories: 0.607, 0.573, 0.562). See `evaluation_results.csv`.
* An exploratory interval for A − B on size only: +0.132 [0.034, 0.155], on date only: +0.095 [0.031, 0.142]: random splitting also inflates metadata-only baselines, consistent with repository-level structure (label purity 0.695).

## 5. Class support, missing labels and groups

See `dataset_summary.md`. Analysed: 3,767 sessions, 196 repositories (class repositories 22 to 127); missing-label rate 25.3% (table) and 12.1% (shards, complete prefix); scaffold analysis infeasible.

## 6. Reproduction

```
python3.12 -m venv venv && venv/bin/pip install pandas pyarrow scikit-learn numpy
# download revision 26d873c4… : agent_sessions/*, agent_tasks/*, log shards 37, 47, 156, 175, 451
venv/bin/python scripts/prep.py DATA_DIR OUT_DIR
PYTHONPATH=<repo>/src venv/bin/python scripts/evaluate.py OUT_DIR RESULT_DIR <protocol_sha256>
PYTHONPATH=<repo>/src venv/bin/python scripts/audit_extra.py OUT_DIR RESULT_DIR   # exploratory
```

Seeds: shard selection 20261214; fold seeds 11 (primary), 12, 13; bootstrap 20261215 with 2,000 resamples; classifier `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)` with balanced sample weights. Runtime on a laptop: preparation about 70 s, evaluation about 220 s, exploratory audit a few seconds, download about 3 minutes.
