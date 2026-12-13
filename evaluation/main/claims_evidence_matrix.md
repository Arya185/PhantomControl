# Claims-to-Evidence Matrix

Status key: **C** = confirmatory (frozen family C), **S** = pre-specified secondary (Holm-adjusted), **D** = descriptive audit (no inferential claim), **X** = exploratory. All results come from the independent main sample (22,222 sessions, 1,759 repositories, 14 recorded-model classes, 24 shards) unless marked pilot. Scope for every claim: one platform's cloud-agent logs, user-initiated sessions, labelled sessions from the later part of the period, recorded (unverified) labels, one fixed estimator and the pre-specified features.

## A. Supported claims

| # | Proposed claim | Supporting result | Uncertainty | Type | Limitations specific to the claim |
|---|---|---|---|---|---|
| 1 | Under a session-weighted metric, a random session split overstates early model-attribution macro-F1 relative to repository-held-out evaluation. | C1: +0.086 (0.326 vs 0.240), Holm p = 0.0015, clearly above the 0.05 margin | 95% interval [+0.052, +0.109]; robust to excluding the largest repository (S2 +0.085), class thresholds (S8–S10: +0.084 to +0.103) | **C** | The magnitude is about one third of the pilot's (+0.251), and the pilot estimate lies outside the main interval. Depends on the estimand (claim 2) |
| 2 | The size of that overstatement depends on how repositories are weighted: it is small when every repository counts equally or is capped. | S1 +0.015 [+0.004, +0.025]; S3 +0.033 [+0.019, +0.045] (Holm 0.017 and 0.0055) | resolution-limited p-values; wide dependence on a few large repositories | **S** | The explanation (large label-homogeneous repositories drive the session-weighted effect) is an interpretation, not tested directly |
| 3 | Simple date-and-size metadata alone substantially exceed the majority baseline under held-out repositories. | C3: +0.191 (0.229 vs 0.038) | [+0.164, +0.219]; Holm 0.0015 | **C** | Says nothing about mechanism; date, model release and repository are entangled |
| 4 | Random splitting also overstates performance relative to a time-ordered split on the same later sessions. | S11: +0.058 | [+0.027, +0.078]; Holm 0.0055 | **S** | Test classes include four that never appear in training (13.2% of test sessions) |
| 5 | Recorded-model labels are absent for a large, non-random part of the data: 25.3% of the table, essentially all of the earliest quarter by date, and 100% of one trigger channel. | Full-table counts (160,807 / 635,886); by decile 100%, 97%, 55%, then ≈0%; `review-request` 100% | counts, no sampling error for the table | **D** | Describes the table, not why labels are missing |
| 6 | Scaffold attribution cannot be evaluated: only one scaffold value is ever recorded, and bare names carry no scaffold. | 17,057 prefixed sessions (one value); 5,483 bare (24.3%) | | **D** | Retained from the pilot |
| 7 | The two recorded model fields (session label and in-log model string) often disagree or are uninformative, and identifier leakage depends on model and period. | Consistent 60.8%, unnamed 34.9%, conflicting 4.3% (k = 30); GPT-family and newest models mostly unnamed; `claude-opus-4.6` 18.4% conflicting | descriptive proportions | **D** | Neither field is verified; "conflicting" is not an error rate |

## B. Inconclusive or contradictory results (reported equally)

| # | Item | Result | Reading |
|---|---|---|---|
| 8 | Does masked early behaviour exceed size+date metadata? | C2: +0.011 [−0.013, +0.038], Holm 0.361 (pilot: −0.102 [−0.175, +0.032]) | **Inconclusive in both samples**; the pilot's negative point estimate did not reappear. No claim of superiority or equivalence (no equivalence test) |
| 9 | Context effect under the temporal designs | S5 −0.013 [−0.035, +0.001], Holm 0.064 (inconclusive); S6 +0.022 [+0.011, +0.036] (significant) | Contradictory in sign across designs; in S6 both feature sets are near the majority baseline, so it is not evidence of useful attribution |
| 10 | Context effect under repository-balanced weights | S4 +0.034 [+0.014, +0.054], Holm 0.0055 | Small positive; differs from C2, so the conclusion about behaviour versus metadata depends on the estimand |
| 11 | Replication of the pilot's effect size | Main C1 0.086 vs pilot 0.251 | **Effect size not replicated**; the direction and significance were |

## C. Exploratory observations (not claims)

* Longer prefixes help: held-out macro-F1 0.115, 0.240, 0.339 for 3, 10, 30 entries; at 30 entries behaviour exceeds size+date as a point estimate.
* Under time-ordered evaluation every feature set is close to the majority baseline (0.043), partly because newer models are absent from training. This is a closed-set limitation of the setup, not a finding about attribution in general.
* Behaviour + size + date (0.310) exceeds either component under held-out repositories; no interval.

## D. Claims the data do **not** support

* That any system can or cannot identify a model or scaffold from early logs in general.
* That metadata explains attribution performance causally, or that behavioural signal is absent (C2 is inconclusive; k = 30 suggests signal with longer prefixes).
* That the pilot's +0.251 design effect or its metadata-above-behaviour ordering hold.
* That the 1,759 repositories are 1,759 independent observations (effective number about 65; effective n about 4,654 sessions).
* Anything about controller identity, intent, autonomy, supervision level, or the six official actor categories.
* That either recorded model field is ground truth.
* Generalisation beyond this platform, period and user-initiated sessions, or to the earliest quarter of the period (unlabelled).
