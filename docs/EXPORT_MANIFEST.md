# Export Manifest

Records exactly what this clean export contains, what it intentionally leaves out and why. The export was made from the private working repository by copying a fixed inclusion list; the original repository (history, historical decisions, all artifacts) was **not modified**. No `.git` directory was copied.

## 1. Inclusion manifest: files copied from the working repository

73 files. 'identical' = byte-identical to the original (SHA-256 prefixes shown for both). Historical manifests were not modified; the export's own checksums are in `CHECKSUMS.sha256`.

| Original path (private repo) | Export path | SHA-256 (orig, 16) | SHA-256 (export, 16) | Status |
|---|---|---|---|---|
| `src/phantomcontrol/__init__.py` | `src/phantomcontrol/__init__.py` | e5a44b9552212a84 | e5a44b9552212a84 | identical |
| `src/phantomcontrol/_validation.py` | `src/phantomcontrol/_validation.py` | ba5076ce70478f28 | ba5076ce70478f28 | identical |
| `src/phantomcontrol/bootstrap.py` | `src/phantomcontrol/bootstrap.py` | e64d1e8d324cb0cd | e64d1e8d324cb0cd | identical |
| `src/phantomcontrol/classification.py` | `src/phantomcontrol/classification.py` | 862ecf4429092290 | 862ecf4429092290 | identical |
| `src/phantomcontrol/decision.py` | `src/phantomcontrol/decision.py` | a7f38df2959ed19b | a7f38df2959ed19b | identical |
| `src/phantomcontrol/grouped.py` | `src/phantomcontrol/grouped.py` | a98cbbe6fb5ef86c | a98cbbe6fb5ef86c | identical |
| `src/phantomcontrol/information.py` | `src/phantomcontrol/information.py` | 475d5b33ed855fff | 475d5b33ed855fff | identical |
| `src/phantomcontrol/multiplicity.py` | `src/phantomcontrol/multiplicity.py` | d62a2fc1ca0d1064 | d62a2fc1ca0d1064 | identical |
| `src/phantomcontrol/paired.py` | `src/phantomcontrol/paired.py` | e8b716343ed7d0ee | e8b716343ed7d0ee | identical |
| `src/phantomcontrol/rank_correlation.py` | `src/phantomcontrol/rank_correlation.py` | 4e604afd8469c648 | 4e604afd8469c648 | identical |
| `tests/test_bootstrap.py` | `tests/test_bootstrap.py` | f0c69a23014e9ef9 | f0c69a23014e9ef9 | identical |
| `tests/test_classification.py` | `tests/test_classification.py` | 307b97478d4fb9ce | 307b97478d4fb9ce | identical |
| `tests/test_decision.py` | `tests/test_decision.py` | 4183d3fb459df30e | 4183d3fb459df30e | identical |
| `tests/test_grouped.py` | `tests/test_grouped.py` | 2e355106f2c25743 | 2e355106f2c25743 | identical |
| `tests/test_information.py` | `tests/test_information.py` | 70409323738d46be | 70409323738d46be | identical |
| `tests/test_multiplicity.py` | `tests/test_multiplicity.py` | cb9db26e4682efc3 | cb9db26e4682efc3 | identical |
| `tests/test_paired.py` | `tests/test_paired.py` | 642bd8f6299d4d22 | 642bd8f6299d4d22 | identical |
| `tests/test_rank_correlation.py` | `tests/test_rank_correlation.py` | 0e17debc382ffe47 | 0e17debc382ffe47 | identical |
| `tests/test_statistical_controls.py` | `tests/test_statistical_controls.py` | d2ba9a094e50b6ba | d2ba9a094e50b6ba | identical |
| `pytest.ini` | `pytest.ini` | bb7828f3bdc24bf5 | bb7828f3bdc24bf5 | identical |
| `requirements.txt` | `requirements.txt` | 384f32fbe51f1c12 | 384f32fbe51f1c12 | identical |
| `research/restart/main/frozen_protocol.md` | `evaluation/main/frozen_protocol.md` | 846c4a1fa68f4379 | 846c4a1fa68f4379 | identical |
| `research/restart/main/protocol.sha256` | `evaluation/main/protocol.sha256` | 656f1016d09cb0e3 | 656f1016d09cb0e3 | identical |
| `research/restart/pilot/protocol.md` | `evaluation/pilot/protocol.md` | c1e5fa1a2c6b52c5 | c1e5fa1a2c6b52c5 | identical |
| `research/restart/main/statistical_analysis.md` | `evaluation/main/statistical_analysis.md` | e029c5912107e010 | e029c5912107e010 | identical |
| `research/restart/main/dataset_manifest.md` | `evaluation/main/dataset_manifest.md` | aed702b5c904441d | aed702b5c904441d | identical |
| `research/restart/main/representativeness_report.md` | `evaluation/main/representativeness_report.md` | 3ca49680ee20375d | 3ca49680ee20375d | identical |
| `research/restart/main/label_quality_report.md` | `evaluation/main/label_quality_report.md` | 238273c38a5cc45a | 238273c38a5cc45a | identical |
| `research/restart/main/claims_evidence_matrix.md` | `evaluation/main/claims_evidence_matrix.md` | 0b3820af71e1541b | 0b3820af71e1541b | identical |
| `research/restart/main/limitations.md` | `evaluation/main/limitations.md` | 0b4ccc7f576ea77e | 0b4ccc7f576ea77e | identical |
| `research/restart/main/prior_work_comparison.md` | `evaluation/main/prior_work_comparison.md` | cec62893c7e21aa6 | cec62893c7e21aa6 | identical |
| `research/restart/main/evaluation_results.csv` | `evaluation/main/evaluation_results.csv` | 73897a43fcec614a | 73897a43fcec614a | identical |
| `research/restart/main/inferential_results.csv` | `evaluation/main/inferential_results.csv` | 7a44eb1c90f75349 | 7a44eb1c90f75349 | identical |
| `research/restart/main/class_support.csv` | `evaluation/main/class_support.csv` | 68c79a8c28d2b57c | 68c79a8c28d2b57c | identical |
| `research/restart/main/representativeness_metrics.csv` | `evaluation/main/representativeness_metrics.csv` | d77616f610fcb124 | d77616f610fcb124 | identical |
| `research/restart/main/representativeness_deciles.csv` | `evaluation/main/representativeness_deciles.csv` | c2cd10bf7ee2b6ac | c2cd10bf7ee2b6ac | identical |
| `research/restart/main/label_quality_by_class.csv` | `evaluation/main/label_quality_by_class.csv` | 5b0939bc13b57dc9 | 5b0939bc13b57dc9 | identical |
| `research/restart/main/label_quality_summary.json` | `evaluation/main/label_quality_summary.json` | 49c718861f1a5d23 | 49c718861f1a5d23 | identical |
| `research/restart/main/label_missing_by_decile.csv` | `evaluation/main/label_missing_by_decile.csv` | f05a7749225a1dac | f05a7749225a1dac | identical |
| `research/restart/main/label_missing_by_trigger.csv` | `evaluation/main/label_missing_by_trigger.csv` | c945efdf7250dff0 | c945efdf7250dff0 | identical |
| `research/restart/main/repo_structure.json` | `evaluation/main/repo_structure.json` | 13e6c3bf35d822f5 | 13e6c3bf35d822f5 | identical |
| `research/restart/main/main_summary.json` | `evaluation/main/main_summary.json` | d96b614e71ccc71a | d96b614e71ccc71a | identical |
| `research/restart/main/prep_summary.json` | `evaluation/main/prep_summary.json` | 67ad36a7bf6e3d52 | 67ad36a7bf6e3d52 | identical |
| `research/restart/main/full_table_aggregates.json` | `evaluation/main/full_table_aggregates.json` | 18a3d2d10a279478 | 18a3d2d10a279478 | identical |
| `research/restart/main/t1_class_support.csv` | `evaluation/main/t1_class_support.csv` | 2b1eeb3f2e483967 | 2b1eeb3f2e483967 | identical |
| `research/restart/main/scripts/prep_main.py` | `evaluation/main/scripts/prep_main.py` | 37b6ae84073478ec | 37b6ae84073478ec | identical |
| `research/restart/main/scripts/evaluate_main.py` | `evaluation/main/scripts/evaluate_main.py` | ffb8c6b59ba172ec | ffb8c6b59ba172ec | identical |
| `research/restart/main/scripts/descriptive.py` | `evaluation/main/scripts/descriptive.py` | 5d0c33fe430bed79 | 5d0c33fe430bed79 | identical |
| `research/restart/submission/scripts/export_t1_support.py` | `evaluation/main/scripts/export_t1_support.py` | 2b3277f0008084bc | 2b3277f0008084bc | identical |
| `research/restart/pilot/dataset_summary.md` | `evaluation/pilot/dataset_summary.md` | bd33b1b2692d0ba3 | bd33b1b2692d0ba3 | identical |
| `research/restart/pilot/statistical_summary.md` | `evaluation/pilot/statistical_summary.md` | f8ccba5ecb785e9e | f8ccba5ecb785e9e | identical |
| `research/restart/pilot/limitations.md` | `evaluation/pilot/limitations.md` | 66451c08c53d8f68 | 66451c08c53d8f68 | identical |
| `research/restart/pilot/evaluation_results.csv` | `evaluation/pilot/evaluation_results.csv` | b9ab1f5d157cb1e7 | b9ab1f5d157cb1e7 | identical |
| `research/restart/pilot/bootstrap_results.csv` | `evaluation/pilot/bootstrap_results.csv` | 43d6ac9fdb2884a9 | 43d6ac9fdb2884a9 | identical |
| `research/restart/pilot/class_support.csv` | `evaluation/pilot/class_support.csv` | 3d58c3342e07bba6 | 3d58c3342e07bba6 | identical |
| `research/restart/pilot/leakage_audit.csv` | `evaluation/pilot/leakage_audit.csv` | bacd9b32f1531c33 | bacd9b32f1531c33 | identical |
| `research/restart/pilot/exploratory_class_date_ranges.csv` | `evaluation/pilot/exploratory_class_date_ranges.csv` | 791cf9e31cbc956a | 791cf9e31cbc956a | identical |
| `research/restart/pilot/exploratory_label_vs_log_identifier.csv` | `evaluation/pilot/exploratory_label_vs_log_identifier.csv` | 7c93fb52b95fcef5 | 7c93fb52b95fcef5 | identical |
| `research/restart/pilot/exploratory_normalised_identifier_audit.csv` | `evaluation/pilot/exploratory_normalised_identifier_audit.csv` | 27d767c3f49329b3 | 27d767c3f49329b3 | identical |
| `research/restart/pilot/exploratory_prefix_share_by_class.csv` | `evaluation/pilot/exploratory_prefix_share_by_class.csv` | a5eaa987c41281bf | a5eaa987c41281bf | identical |
| `research/restart/pilot/pilot_summary.json` | `evaluation/pilot/pilot_summary.json` | 0e519d7d9f053710 | 0e519d7d9f053710 | identical |
| `research/restart/pilot/prep_summary.json` | `evaluation/pilot/prep_summary.json` | 4bb98196538dc8e4 | 4bb98196538dc8e4 | identical |
| `research/restart/pilot/figure_macro_f1.svg` | `evaluation/pilot/figure_macro_f1.svg` | fbb76425e0d750c7 | fbb76425e0d750c7 | identical |
| `research/restart/pilot/scripts/prep.py` | `evaluation/pilot/scripts/prep.py` | 74172b2c60a04b05 | 74172b2c60a04b05 | identical |
| `research/restart/pilot/scripts/evaluate.py` | `evaluation/pilot/scripts/evaluate.py` | f06e4b4540ca8061 | f06e4b4540ca8061 | identical |
| `research/restart/pilot/scripts/audit_extra.py` | `evaluation/pilot/scripts/audit_extra.py` | d62edee7e5af0af9 | d62edee7e5af0af9 | identical |
| `research/restart/submission/figures/fig1_replication.svg` | `evaluation/figures/fig1_replication.svg` | 402e329be1dbf5ae | 402e329be1dbf5ae | identical |
| `research/restart/submission/figures/fig2_estimands.svg` | `evaluation/figures/fig2_estimands.svg` | cebdbe76005f6565 | cebdbe76005f6565 | identical |
| `research/restart/submission/figures/fig3_contextual_baselines.svg` | `evaluation/figures/fig3_contextual_baselines.svg` | 92cc159af82d95f8 | 92cc159af82d95f8 | identical |
| `research/restart/submission/figures/fig4_label_quality.svg` | `evaluation/figures/fig4_label_quality.svg` | fe6934b52fab2703 | fe6934b52fab2703 | identical |
| `research/restart/submission/figures/figure_values.csv` | `evaluation/figures/figure_values.csv` | b41dd87a9204170b | aa1b0d1fb38d0a43 | EDITED |
| `research/restart/submission/scripts/make_figures.py` | `evaluation/figures/make_figures.py` | 3a81209c0524a578 | 72d7c10cf9040885 | EDITED |
| `research/restart/submission/references.bib` | `docs/references.bib` | bb2b1ab5ba8ddc42 | bb2b1ab5ba8ddc42 | identical |

### Edited files (the only copies that differ from the original)

* `evaluation/figures/figure_values.csv`: regenerated by the included generator; the four 'card' rows (4 values of a one-page visual that is not exported) are absent: 150 values instead of 154
* `evaluation/figures/make_figures.py`: paths changed to the export layout; optional output-directory argument added; plotting code unchanged; card visual removed

### Files written for the export (no original counterpart, or adapted from a document that mentioned excluded files)

* `README.md`
* `NOTICE.md`
* `.gitignore`
* `requirements-analysis.txt`
* `third_party/AgentLogs_DATA_LICENSE.txt`
* `docs/ethics_and_responsible_release.md`
* `docs/prior_work_disclosure.md`
* `docs/reproducibility.md`
* `evaluation/verify_aggregates.py`
* `docs/EXPORT_MANIFEST.md`
* `CHECKSUMS.sha256`

`docs/ethics_and_responsible_release.md` and `docs/prior_work_disclosure.md` are adapted from submission-package documents of the same names: references to the excluded report, card and submission steps were removed and paths updated; substantive statements and the provenance limits are kept. `docs/reproducibility.md` is new text based on the package's reproducibility notes.

## 2. Exclusion manifest: files intentionally not exported

| Category | Examples | Reason |
|---|---|---|
| Manuscript files | report PDF, Markdown, HTML, report template | Not part of this repository by the owner's instruction |
| Research-card files | card PDF, HTML, card template, card visual | Same |
| Report and submission-build tooling | scripts that build the report/card/ledger/audit; the report's claims ledger; submission checklist, submission README, final submission audit and its JSON; submission-form content | Same (report-derived or submission-process material) |
| Historical research documents | protocol, hypotheses, novelty and literature audits, research-selection, taxonomy analysis, final decision, postmortem, reusable-components, amendments log, closeout inventory | Abandoned or superseded directions; development history. Preserved in the private working repository; summarised in `docs/prior_work_disclosure.md` |
| Historical checksum manifests | baseline, foundation and closeout manifests; submission checksum files | Must stay unmodified in the original repository; this export has its own `CHECKSUMS.sha256` |
| Restart-phase working documents | R1 restart record, requirement review, dataset-accessibility notes, exploratory observations, candidate experiments, pilot proposal, pilot and main decision documents | Development history; see the dangling reference note below |
| Older figure build | earlier figure generator and figure outputs of the main stage | Superseded by `evaluation/figures/` |
| Raw and derived data | AgentLogs downloads, shards, parquet, jsonl, hashed per-session and per-repository tables, out-of-fold predictions, bootstrap replicates, the identifier salt | Raw data and sensitive intermediates; also barred by the dataset's terms for redistribution of personal content |
| Trained or fitted models and signatures | none were ever saved | Not produced; none exist to export |
| Credentials and environment | `.env` files, API keys, virtual environments, caches, `__pycache__`, `.DS_Store`, scratch directories | Never exported; `.gitignore` blocks them |
| Placeholder directories and examples | empty placeholder directories, example environment file | No content |
| Original `.git` | commit history of the working repository | Not copied by instruction; the export starts a fresh history |
| AI conversation transcripts and prompts | none are stored in the repository | Not exported |

## 3. Withheld for privacy or safety, and the consequence for reproducibility

* Raw logs and shards, text content, account and repository names, hashed identifier tables, the identifier salt, predictions, bootstrap replicates: **not exported**. Consequence: the preparation and evaluation scripts cannot be run from this repository alone; they need separately authorised AgentLogs access (`docs/reproducibility.md`). Aggregate-level checks need no data.
* No analysis script saves a model. The scripts are included for transparency and are flagged for owner and organiser safety review (they compute generic structural counts and fit a fixed generic classifier to measure evaluation validity). If the organisers consider any script operationally sensitive, remove it and note the reproducibility loss here.
* Files that mix aggregates with sensitive content: none were found among the exported aggregates (checked in the pre-commit audit). Any such file would have been excluded.

## 4. Known documentation limitations

* `evaluation/pilot/protocol.md` (frozen; its hash `c1e5fa1a…c1bf1a` must not change) refers to `research/restart/exploratory_observations.md`, a Phase R1 working document that is **not** in this export. The reference is intentionally left unedited and is dangling in this repository. That file listed row offsets inspected during R1 and is preserved in the private working repository.
* The docstring of `src/phantomcontrol/decision.py` refers to `research/evaluation_assumptions.md`, a historical document that is not exported. The source file is left byte-identical.
* `evaluation/main/limitations.md` names `evaluate_main.py` and `descriptive.py` without a directory; they are in `evaluation/main/scripts/`. The frozen document is left unedited.
* Frozen analysis documents use their original wording; where they cite 'the manuscript' or earlier phases there is none (checked), so no document needs the excluded files to be understood.

## 5. Licence and attribution status

* Software licence for the project's own code: **not selected; decision pending with the owner.** No licence has been applied.
* Dataset: AgentLogs, CC BY 4.0 with the dataset's use restrictions; licence text reproduced verbatim in `third_party/`, attribution in `NOTICE.md`.
* Third-party libraries are used through `requirements*.txt` and are not redistributed.
