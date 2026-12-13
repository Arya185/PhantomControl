# PhantomControl

**Are We Measuring Attribution or Context? An Empirical Validity Audit of Early AI Agent Model Attribution.**

## 1. Title and description

PhantomControl is a research repository containing the code, frozen protocols and aggregate results of a defensive benchmark-validity study. It asks how much of the apparent success of *early model attribution* for AI coding-agent sessions reflects attribution signal, and how much reflects evaluation design, contextual metadata and the quality of the reference labels. It does **not** build an identification system, and it makes no claim about who or what controls an agent.

> **Status:** research freeze. Prepared for organiser safety review in the Apart Research Agent Attribution Sprint (December 2026). Intended to be a **private** repository until that review is complete. Author information and licence are pending confirmation (see below).

## 2. Research question

When a model is "attributed" from the first ten log entries of a coding-agent session, how do (a) the evaluation design (random session split versus held-out repositories versus time-ordered splits), (b) the weighting of repositories, (c) simple contextual metadata (session size, creation date) and (d) missing or inconsistent recorded labels change the conclusion?

## 3. Scientific motivation

Attribution methods are compared by headline scores. If a score depends mostly on how sessions are split, on which repositories dominate the sample, on date and size metadata, or on a label field that is incomplete, then a high score can overstate how well attribution works. Over-trusting such a score is a defensive risk in incident analysis.

## 4. Key empirical findings

All numbers are read from the aggregate artifacts listed in the last column. The pilot (exploratory) and the main sample (independent) are reported separately and are **never pooled**.

| Finding | Result | Source |
|---|---|---|
| Main evaluation scale | **22,222 sessions, 1,759 repositories, 14 recorded-model classes** (pilot: 3,767 sessions, 196 repositories, 5 classes) | `evaluation/main/main_summary.json`, `evaluation/pilot/pilot_summary.json` |
| Session-weighted evaluation-design difference (random split minus held-out repositories, macro-F1) | **+0.086** [0.052, 0.109], Holm-adjusted p = 0.0015 (confirmatory C1) | `evaluation/main/inferential_results.csv` (C1) |
| Replication of the pilot | The **direction replicated; the magnitude did not**: pilot +0.251 [0.105, 0.305] versus main +0.086. The main estimate is about 34% of the pilot's; restricted to the pilot's five classes it is +0.103 | `evaluation/pilot/bootstrap_results.csv` (P1), `evaluation/main/inferential_results.csv` (C1, S8) |
| Repository-balanced difference | **+0.015** [0.004, 0.025] (Holm p = 0.017, secondary S1) | `evaluation/main/inferential_results.csv` (S1) |
| Repository-capped difference (at most 25 sessions per repository) | **+0.033** [0.020, 0.045] (Holm p = 0.0055, S3) | `evaluation/main/inferential_results.csv` (S3) |
| Contextual baselines | Size-and-date metadata reach macro-F1 0.229 against 0.038 for the majority baseline under held-out repositories (C3: +0.191 [0.164, 0.219], Holm p = 0.0015) | `evaluation/main/evaluation_results.csv`, `evaluation/main/inferential_results.csv` (C3) |
| Behaviour versus metadata (primary comparison) | **Inconclusive**: masked behaviour 0.240 minus size-and-date 0.229 = +0.011 [−0.013, 0.038], Holm p = 0.36 (pilot: −0.102 [−0.175, 0.032], also inconclusive). No equivalence is claimed | `evaluation/main/inferential_results.csv` (C2), pilot `evaluation/pilot/bootstrap_results.csv` |
| Temporal evaluation | Every feature set scores low in the time-ordered design (macro-F1 0.016 to 0.089; behaviour 0.058, majority 0.043); 4 of the 11 test classes never occur in training (13.2% of the 6,650 evaluated test sessions). Random minus time-ordered, same sessions: +0.058 [0.027, 0.078] (S11) | `evaluation/main/evaluation_results.csv`, `evaluation/main/t1_class_support.csv` |
| Recorded-label quality | The recorded model is missing for 160,807 of 635,886 sessions (25.3%), in a time- and trigger-structured way; only one scaffold value is ever recorded and 24.3% of eligible sessions are bare model names (scaffold attribution infeasible); comparing the two recorded model fields, 60.8% consistent, 34.9% unnamed, 4.3% conflicting | `evaluation/main/label_quality_report.md`, `evaluation/main/label_quality_by_class.csv` |
| Concentration | Largest repository 8.7% of main sessions; effective number of repositories about 65; effective sample size of the held-out correctness indicator about 4,654 | `evaluation/main/main_summary.json` |

**Interpretation limits.** Repository-balanced and capped estimands change *what is estimated*; they are not shown to remove evaluation leakage, and the explanation that large, label-homogeneous repositories drive the session-weighted gap is an interpretation that was not tested directly. Inconclusive and contradictory results are reported as such in `evaluation/main/statistical_analysis.md` and `evaluation/main/claims_evidence_matrix.md`.

## 5. Dataset and evaluation scope

* **Data:** AgentLogs (RISEN Lab), Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f`, CC BY 4.0 with use restrictions. Public and ungated. **No data are included or downloaded by this repository.**
* **Samples:** a pilot of 5 randomly drawn log shards and a main sample of 24 further shards drawn at random from the remaining 500 (inclusion probability 4.8% per shard). Shards are separately sampled, not disjoint in repositories (one repository occurs in both).
* **Label:** the recorded `model` string (recorded, **not** verified model identity); a second recorded field (the model string inside log entries) is used only to audit consistency.
* **Task:** predict the recorded-model label from generic counts over the first 10 log entries, explicit identifiers masked, with a fixed generic classifier; compared with majority, session-size, date and size-and-date baselines. Designs: random session split, repository-held-out split, two time-ordered splits.
* **Out of scope:** the six official actor categories of the sprint, controller identity, intent, autonomy or supervision. Every session studied is a user-initiated cloud-agent session.

## 6. Distinction from prior research

This study does not claim first-of-kind novelty. Repository-disjoint and chronological evaluation are already reported for coding-agent attribution (AgenTag, arXiv:2608.00966, with macro-F1 reductions of about 0.067 and 0.056), task-composition confounding is noted by Badertdinov and Golubev (arXiv:2611.17440), and label contamination is reported in AgenTag. In the passages reviewed in a **targeted, keyword-located full-text review of five papers** (`evaluation/main/prior_work_comparison.md`), I did not find date-and-size metadata baselines used as controls, a repository-balanced estimand, or an audit of agreement between two recorded model fields on agent session logs. That is not evidence that such work does not exist. The contribution is the combined, protocol-frozen audit in a log-prefix regime, reported with its replication outcome.

## 7. Repository structure

```
README.md                      this file
NOTICE.md, third_party/        dataset attribution and the dataset's licence file (unmodified)
requirements.txt               pinned environment for the library and tests
requirements-analysis.txt      versions used by the AgentLogs analysis scripts
pytest.ini
src/phantomcontrol/            statistical utilities (reused unchanged in the analysis)
tests/                         259 unit tests
evaluation/
  verify_aggregates.py         checks protocol hashes and re-derives adjusted p-values and contrasts from the aggregates
  pilot/                       frozen protocol, scripts, aggregate results, summaries (exploratory pilot)
  main/                        frozen protocol + hash, scripts, aggregate results, analysis documents (independent evaluation)
  figures/                     aggregate figures, plotted values, generator (standard library only)
docs/                          ethics and responsible release, prior-work disclosure, reproducibility, references.bib, export manifest
CHECKSUMS.sha256               checksums of every tracked file
```

## 8. Reproducibility

Details: `docs/reproducibility.md`. In short:

* **From the included files alone (no data access):** verify checksums (`shasum -a 256 -c CHECKSUMS.sha256`); verify the frozen-protocol hash; run `python -m pytest`; run `python evaluation/verify_aggregates.py .`; regenerate the figures with `python evaluation/figures/make_figures.py . OUTDIR` (byte-identical to the included SVGs).
* **Requires separately authorised access to AgentLogs:** re-running preparation and evaluation (`evaluation/*/scripts/`) from the public dataset. Data are **not** bundled and nothing downloads them automatically; hashed intermediate tables, predictions and bootstrap replicates are withheld, so session-level results cannot be re-derived from this repository alone.

## 9. Limitations

One platform and agent family, user-initiated sessions only; recorded labels unverified and missing for 25.3% of the table; labelled sessions come from the later part of the period; a clustered shard sample far more concentrated than the table; a fixed estimator with generic features; no equivalence test, so the behaviour-versus-metadata comparison stays unresolved; pilot and main were not pooled and their difference was not formally tested; temporal designs conflate time, model release and unseen classes. Full list: `evaluation/main/limitations.md`.

## 10. Ethics and responsible release

Public data under CC BY 4.0 and its use restrictions; no gated access; aggregates only; no message text, code, account names, repository names or raw identifiers are included; no trained models, identifying signatures, tuned feature lists or evasion guidance are included. The scripts compute generic structural counts and fit a fixed generic classifier solely to measure evaluation validity; they save no model. See `docs/ethics_and_responsible_release.md`. Keep the repository private until the organisers' infohazard review is complete.

## 11. Prior-work disclosure

The statistical utilities in `src/phantomcontrol/`, their tests and several earlier research directions (none of which produced empirical data) were created earlier on the same day, 2026-12-13, before the empirical work in `evaluation/`; the repository's earliest file timestamp is 16:35 (UTC+5:30). Historical development documents from those earlier phases are **not** part of this repository but are preserved in the original private working repository. Full disclosure, with limits of the provenance: `docs/prior_work_disclosure.md`. Whether any work existed outside the repository before that time is to be stated by the author.

## 12. Author information (subject to confirmation)

Arya Patel [affiliation: to be confirmed]. Intended repository owner: GitHub user `Arya185`. Prepared with substantial assistance from an AI assistant (Anthropic's Claude, via Claude Code), which wrote and ran the code and analysis documents under the author's direction; the author's review and contribution statement are pending.

## 13. Citation

Pending author confirmation. Suggested form: *A. Patel (2026). PhantomControl: Are We Measuring Attribution or Context? An Empirical Validity Audit of Early AI Agent Model Attribution. Research code and aggregate results [repository, private pending review].* Please also cite the dataset (Richards et al., AgentLogs, arXiv:2608.29204; RISEN Lab, `risenlab/agentlogs`, CC BY 4.0). Verified references: `docs/references.bib`.

## Licensing and attribution

**Software licence: not yet selected by the project owner (decision pending).** Until one is chosen, no licence is granted for the code. The dataset is third-party material under CC BY 4.0 with use restrictions and is not covered by any software licence chosen for this repository; its licence text is in `third_party/` and attribution is in `NOTICE.md`.
