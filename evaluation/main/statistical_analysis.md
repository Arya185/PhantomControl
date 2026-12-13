# Statistical Analysis (Main Evaluation)

Frozen protocol: `frozen_protocol.md`, SHA-256 `846c4a1f…de601d` (`protocol.sha256`; re-verified unchanged immediately before the preparation and evaluation runs). Numbers below are copied from `evaluation_results.csv` (performance cells), `inferential_results.csv` (comparisons), `main_summary.json` and `repo_structure.json`. The pilot is reported separately and is **never pooled** with the main sample. Pilot figures are the Phase R2 exploratory results.

## 1. Sample sizes and independent groups

| | Pilot (exploratory) | **Main (independent)** |
|---|---:|---:|
| Log shards | 5 | 24 (disjoint from the pilot's) |
| Eligible sessions / repositories | 4,907 / 202 | 22,540 / 1,778 |
| Analysed sessions / repositories / classes | 3,767 / 196 / 5 | **22,222 / 1,759 / 14** |
| Top-1 / top-5 repository share | 27.3% / 56.1% | 8.7% / 21.0% |
| Effective number of repositories (1/Σs²) | not computed | 64.7 |
| Missing-label rate (sampled shards, complete prefix) | 12.1% | 23.5% (table: 25.3%) |
| Repositories shared with the other sample | | **1** (the largest repository in both, 1,931 main sessions) |

Effective sample size of the held-out-repository correctness indicator (F4, k = 10): ICC 0.324, design effect 4.77, **n_eff ≈ 4,654 of 22,222 sessions**. Median repository has 2 sessions; 634 repositories have one; 176 repositories with ≥20 sessions hold 73.9% of sessions. Repository label purity: 0.617 session-weighted, 0.851 repository-balanced; 62.0% of repositories are single-label (22.2% among repositories with ≥5 sessions).

## 2. Confirmatory family C (Holm-adjusted, 3 tests; 95% repository-clustered percentile bootstrap, 2,000 resamples)

| ID | Estimand (session-weighted macro-F1, k = 10) | Estimate [95% interval] | Bootstrap p | Holm p | Outcome by the frozen rule |
|---|---|---:|---:|---:|---|
| **C1** | Design effect: F4 random split − F4 held-out repositories | **+0.086** [+0.052, +0.109] | 0.0005 | 0.0015 | **Replicated** (adjusted p < 0.05 and ≥ 0.05) |
| **C2** | Context effect: F4 − F3 (size + date), both held-out | **+0.011** [−0.013, +0.038] | 0.361 | 0.361 | **Inconclusive** |
| **C3** | Metadata above majority: F3 − F0, both held-out | **+0.191** [+0.164, +0.219] | 0.0005 | 0.0015 | **Supported** |

**Replication assessment.** C1 replicates by the pre-specified criterion (direction and significance), **but the magnitude does not replicate**: the pilot estimate was +0.251 [0.104, 0.304] and the main estimate is +0.086 [0.052, 0.109]; the pilot's point estimate lies outside the main interval and the main point estimate below the pilot's lower bound. With the pilot's five classes (S8) the main estimate is +0.103 [+0.051, +0.143], whose interval overlaps the pilot's lower range. C2 is inconclusive in the main sample, as in the pilot (where it was −0.102 [−0.175, +0.032]); the two point estimates have opposite signs and neither interval supports a direction. The pilot's apparent result that early behaviour did not exceed metadata is **not confirmed**. Possible reasons for the smaller effect (a dominant repository holding 27% of pilot sessions, a different class set, regression of a striking pilot estimate) were **not tested**. No formal test of pilot versus main difference was done.

## 3. Performance cells (seed 11; macro-F1 / balanced accuracy)

| Feature set | A random split | B held-out repositories |
|---|---:|---:|
| F0 majority | 0.038 / 0.071 | 0.038 / 0.071 |
| F1 size | 0.109 / 0.181 | 0.080 / 0.125 |
| F2 date | 0.262 / 0.421 | 0.190 / 0.279 |
| F3 size + date | 0.333 / 0.486 | 0.229 / 0.308 |
| **F4 masked behaviour, k = 10** | **0.326 / 0.416** | **0.240 / 0.301** |
| F4, k = 3 (exploratory) | 0.161 / 0.257 | 0.115 / 0.184 |
| F4, k = 30 (exploratory) | 0.438 / 0.571 | 0.339 / 0.431 |
| F5 trigger only (exploratory) | 0.094 / 0.174 | 0.062 / 0.084 |
| F6 behaviour + size + date (exploratory) | 0.457 / 0.605 | 0.310 / 0.395 |

Descriptive 95% intervals (clustered) for k = 10: B: F0 0.038 [0.033, 0.043]; F1 0.080 [0.068, 0.092]; F2 0.190 [0.161, 0.219]; F3 0.229 [0.205, 0.254]; F4 0.240 [0.207, 0.272]. A: F1 0.109 [0.089, 0.127]; F2 0.262 [0.216, 0.295]; F3 0.333 [0.280, 0.369]; F4 0.326 [0.283, 0.357]. Seeds 12 and 13 (core sets only) agree with seed 11 within 0.007 in every cell of F0–F4 (e.g. F4 B: 0.240, 0.241, 0.238). Descriptive ratio under B: (F3 − F0)/(F4 − F0) = 0.191/0.202 = **0.95** (the pilot's was 1.40). Class support: 14 classes, 134 to 8,066 sessions each (`class_support.csv`, `dataset_manifest.md`).

## 4. Secondary family S (Holm-adjusted jointly; all feasible)

| ID | Analysis | Estimate [95% interval] | Holm p | n sessions / repos |
|---|---|---:|---:|---|
| S1 | Design effect, **repository-balanced** estimand | +0.015 [+0.004, +0.025] | 0.017 | 22,222 / 1,759 |
| S2 | Design effect without the largest repository | +0.085 [+0.046, +0.113] | 0.0055 | 20,291 / 1,758 |
| S3 | Design effect, ≤ 25 sessions per repository | +0.033 [+0.019, +0.045] | 0.0055 | 10,074 / 1,759 |
| S4 | Context effect (F4 − F3), repository-balanced | +0.034 [+0.014, +0.054] | 0.0055 | 22,222 / 1,759 |
| S5 | Context effect under T1 (time-ordered) | −0.013 [−0.035, +0.001] | 0.064 | 6,650 / 702 |
| S6 | Context effect under T2 (time-ordered, repository-disjoint) | +0.022 [+0.011, +0.036] | 0.0055 | 6,650 / 702 |
| S7 | Design effect on repositories absent from the pilot | +0.085 [+0.046, +0.113] | 0.0055 | 20,291 / 1,758 |
| S8 | Design effect, pilot's five classes | +0.103 [+0.051, +0.143] | 0.0055 | 19,184 / 1,696 (5 classes) |
| S9 | Design effect, strict class thresholds | +0.097 [+0.057, +0.127] | 0.0055 | 21,724 / 1,745 (11 classes) |
| S10 | Design effect, lenient class thresholds | +0.084 [+0.048, +0.107] | 0.0055 | 22,279 / 1,763 (15 classes) |
| S11 | F4: random split − time-ordered (T1), same test sessions | +0.058 [+0.027, +0.078] | 0.0055 | 6,650 / 702 (11 classes) |

Notes. **S7 is identical to S2**: the only repository common to the pilot and main samples is also the main sample's largest repository, so the two subsets coincide; they are not independent analyses. The bootstrap p-value floor is 0.0005 (2,000 resamples), so Holm values of 0.0055 are resolution-limited, not exact.

**Reading.** The design effect is robust in sign and rough size (0.08–0.10) to the exclusion of the largest repository and to class thresholds, **but it shrinks sharply when repositories are weighted equally (0.015) or capped (0.033)**. The session-weighted effect is therefore driven by large, label-homogeneous repositories, where a random split lets sessions from the same repository fall on both sides. The context effect flips from inconclusive (C2) to a small positive value under the repository-balanced estimand (S4), and its sign differs across the two temporal designs (S5 inconclusive negative, S6 small positive).

## 5. Temporal designs T1 and T2 (secondary, descriptive performance)

Train/test: T1 15,555 / 6,667 sessions (test 6,650 after class support), 1,373 / 704 repositories, 11 test classes. T2 removes from training every repository present in the test set: 6,899 training sessions. **Four of the 11 test classes (`claude-sonnet-5`, `claude-opus-5`, `gpt-5.6-sol`, `gpt-5.6-terra`) never occur in the T1 training data** (13.2% of the test sessions), and `claude-opus-4.8` has 5 training sessions, so a closed-set classifier cannot predict them.

| Design | F0 majority | F1 size | F2 date | F3 size+date | F4 behaviour k = 10 |
|---|---:|---:|---:|---:|---:|
| T1 time-ordered | 0.043 | 0.089 | 0.016 | 0.071 | 0.058 |
| T2 time-ordered, repository-disjoint | 0.043 | 0.075 | 0.000 | 0.026 | 0.048 |

Every feature set is within about 0.05 of the majority baseline under temporal evaluation. The significant S6 difference (+0.022) compares 0.048 with 0.026, both near or below the 0.043 majority baseline, and should not be read as useful attribution.

## 6. Assumptions behind the intervals

Repositories are treated as independent clusters; sessions within a repository are dependent. The percentile bootstrap resamples repositories with replacement; session-weighted estimands inherit the dominance of large repositories (the interval for C1 is asymmetric), and the nominal 1,759 groups behave like about 65 equally sized ones. Predictions come from 5-fold out-of-fold fits with fixed folds (seed 11), so the bootstrap does not include variation from refitting. Interval coverage for macro-F1 with 14 classes and heavy imbalance was not validated by simulation. P-values are bootstrap-based, two-sided, with the +1 correction.

## 7. Exploratory results and cautions

* *k* curve (B): 0.115 (k = 3), 0.240 (k = 10), 0.339 (k = 30); at k = 30 masked behaviour exceeds size+date (0.229) as a point estimate, with no interval or adjusted test.
* Behaviour + size + date (F6, k = 10) is 0.310 under B, above either component, again exploratory.
* No claim is made that metadata explains a causal mechanism. Date, size and behaviour are correlated with model release, repository and trigger.

## 8. Reproduction

```
python3.12 -m venv venv && venv/bin/pip install pandas pyarrow scikit-learn numpy
# download revision 26d873c4…: agent_sessions/*, agent_tasks/*, log shards listed in dataset_manifest.md
venv/bin/python scripts/prep_main.py DATA_DIR OUT_DIR          # ~6 min
PYTHONPATH=<repo>/src venv/bin/python scripts/evaluate_main.py OUT_DIR RESULT_DIR <protocol_sha256> <pilot sessions_eligible.csv>   # ~38 min
venv/bin/python scripts/descriptive.py OUT_DIR RESULT_DIR      # representativeness and label audit
venv/bin/python scripts/figures.py MAIN_DIR PILOT_DIR FIG_DIR
```

Seeds: shards 20261216; folds 11, 12, 13; cap sample 20261218; bootstrap 20261217 (2,000 resamples). Classifier `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)`, balanced sample weights. Runtime about 38 minutes for evaluation on a laptop after a faster bootstrap implementation (see `limitations.md`), 6 minutes for preparation, 3 minutes for the shard download. Dependencies: Python 3.12.2, pandas 3.1.2, pyarrow 26.0.1, scikit-learn 1.10.0, numpy 2.5.5.
