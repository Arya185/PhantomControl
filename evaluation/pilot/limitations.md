# Limitations and Deviations (Phase R2)

## Deviations from the frozen protocol

None to the primary analysis. Additions, all labelled exploratory and made after the frozen analysis had been run: `scripts/audit_extra.py` (label versus in-log identifier table, class date ranges, prefix share by class, normalised identifier audit). The frozen leakage audit used exact lowercase string equality, which **under-counts** leakage because model strings appear in several spellings (for example `claude sonnet 4.5`, `claude-sonnet-4-6`); the exploratory normalised audit corrects this, but the frozen numbers are reported as frozen.

## Data and label limits

* **Recorded labels, not verified identities.** The model string is a platform field. The data show it disagrees with the in-log model string in many sessions (explained in no source I read), so it should not be read as ground truth of which model produced the behaviour.
* **Scaffold ground truth does not exist here.** Only one scaffold value is recorded; bare model names carry no scaffold information; and the prefix is nearly collinear with some model labels. Scaffold attribution could not be evaluated.
* **Missing labels** (25.3% of the table, 12.1% of the sampled shards) are not random across triggers, per the Phase R1 sample. Excluding them may change the trigger and model mix.
* **Dropped classes.** 21 classes, all low-support strings including the newest models (for example `claude-sonnet-5`, `claude-opus-5`, `gpt-5.5`, `gpt-5.6-*`), appear in fewer than 10 repositories and are excluded, so the pilot **cannot say anything about newer or unseen models**, the case the competition most cares about.
* **Population.** Five random log shards out of 505, user-initiated sessions only, one platform's cloud agent. Shard contents may be time-clustered; the date distribution of the sample was not compared with the full table.

## Statistical limits

* **Repository dominance.** The largest repository holds 27.3% of analysed sessions, the top five 56.1%, and the median repository has 3 sessions. The 196 nominal groups overstate independent information; the bootstrap intervals are wide and asymmetric, and held-out folds are unbalanced. Effective independent sample size was not computed.
* **Time confound is not removed.** Held-out repositories do not hold out time. Date alone reaches macro-F1 0.49; behavioural and date effects cannot be separated by this design. A time-ordered split was not part of the protocol.
* **Residual repository, user and task structure.** Label purity 0.695 and 61% single-label repositories show that repositories strongly shape labels; users and task types were not modelled.
* **Single estimator, no tuning.** Results describe one fixed gradient-boosting configuration; other estimators or features might change the numbers. The feature set is simple by design.
* **Multiple comparisons.** Two primary outcomes had intervals; secondary and exploratory intervals are not adjusted and should not be read as confirmatory. Seeds 12 and 13 were repeats of the split, not independent samples.
* **Interval type.** Percentile bootstrap, 2,000 resamples, one seed; heavy-tailed because of dominant repositories.
* **Entry counts near shard edges.** The `entries_seen` size feature can be truncated for sessions crossing a shard boundary (134 sessions with incomplete prefixes were removed, but later-entry truncation was not checked).

## Interpretation limits

* No claim about controller identity, intent, autonomy or the six official actor categories can be drawn from these data; every sampled session is user-initiated.
* The audit does not show that a model can or cannot be fingerprinted in general. It shows how reported performance depends on evaluation design, metadata and label structure in this sample.
* The pilot is exploratory development evidence about a protocol, not a result about the population.

## Safety and data handling

No session text, tool arguments, code, account names or raw identifiers were stored in the repository. Repository and session identifiers were salted-hashed in scratch files. Outputs here are aggregate counts and metrics. No evasion method or operational fingerprint is described.
