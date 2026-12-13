# Limitations and Deviations (Main Evaluation)

## Deviations from the frozen protocol (none changes a primary outcome, threshold, class set or feature)

1. **Speed-only change after the run had started.** The first launch of `evaluate_main.py` cross-checked every bootstrap replicate against scikit-learn, which made each interval take about 4.5 minutes. I stopped it after the confirmatory intervals and restarted with the cross-check kept only on point estimates. Folds, seeds and estimator are deterministic, so results are not affected; the first launch's partial confirmatory output was not used.
2. **Descriptive reference fix after seeing numbers.** The first `descriptive.py` compared trigger distributions of labelled sets against a reference that included missing-label sessions (TV 0.155). I changed it to a labelled-only reference (TV 0.056). Only descriptive output changed; the correction was applied because the first reference was inappropriate, not to improve a result.
3. **Figure layout** was reworked for legibility; no values changed.
4. **Protocol written after the pilot results were known.** The pilot's values were known when the main protocol was frozen. The margin of 0.05 is the pilot's declared, arbitrary margin.

## Design and data limits

* **One platform, one agent family, user-initiated sessions only.** All sessions are started through GitHub's cloud-agent workflow; none is autonomous, hijacked or malicious by construction. Nothing here concerns the six official actor categories.
* **Recorded labels, not verified identities.** The model string disagrees with the in-log model string in many sessions (`label_quality_report.md`). Scaffold attribution is infeasible.
* **Labelled sessions are from the later period.** The label is missing for essentially all sessions in the first quarter by date and for some trigger channels entirely, so results do not describe the earliest quarter.
* **Cluster sample of shards.** 24 of 500 shards; shard contents are clustered by time and repository. The sample is much more concentrated than the table (effective number of repositories 65 versus 451). Representativeness was checked on label, date and trigger only.
* **Class set differs from the pilot's.** 14 classes (pilot: 5), including recent models with few repositories; macro-F1 levels are not comparable across the samples. S8 provides the five-class comparison.
* **Newest models.** Classes with fewer than 100 sessions or 10 repositories (for example `gpt-5.6-luna`) were excluded. Under time ordering, four test classes never appear in training.
* **Single estimator, no tuning, one prefix definition.** Other estimators or richer features could change the levels and possibly the context effect. No new features were developed by design.
* **Pre-specified features are cheap aggregates**; this is deliberate, and means the study cannot say what a stronger classifier would achieve.

## Statistical limits

* **Dependence and dominance.** Effective number of repositories about 65; effective n about 4,654. The largest repository (1,931 sessions, 8.7%) is also the only one shared with the pilot, so S7 equals S2.
* **Estimand sensitivity.** Conclusions about the design effect and about behaviour versus metadata change with the weighting (S1, S3, S4 versus C1, C2).
* **Intervals.** Repository-clustered percentile bootstrap, 2,000 resamples, one seed; out-of-fold predictions are fixed, so refitting variability is not included; coverage not validated by simulation; p-values have a floor of 0.0005. No equivalence test was pre-specified, so no equivalence claim is possible.
* **Multiplicity.** Holm within families C (3) and S (11). Descriptive and exploratory rows are unadjusted and are not claims.
* **Pilot comparison.** Pilot and main were not pooled and the difference between them was not tested; explanations for the smaller main effect were not tested.
* **Temporal design.** T1 and T2 are single splits; they conflate time with model release and with unseen classes.

## Prior-work and novelty limits

The comparison with the five closest papers was a targeted full-text review located by keyword, not a complete read, and no broad search was made (`prior_work_comparison.md`). Repository-disjoint and chronological evaluation have been reported before (AgenTag); this study's differences are the log-prefix regime, metadata-only baselines, the repository-balanced estimand and the reference-field audit. The novelty comparison is incomplete.

## Safety, ethics and dual use

Public CC BY 4.0 data under the dataset's use restrictions; no gated data; no text, tool arguments, code, account names or raw identifiers were retained; only aggregates are published; repository identifiers are salted hashes kept outside the repository. No classifier, signature or evasion method is released; features are generic counts. The study aims at defensive evaluation hygiene: showing how attribution claims can be overstated. Any submission must keep the repository private until the organisers' infohazard review and must declare the pre-existing PhantomControl code (`src/phantomcontrol/`, tests, earlier research files) and the adapted pilot scripts as pre-existing.
