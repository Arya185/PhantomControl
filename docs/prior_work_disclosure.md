# Prior-Work Disclosure

The sprint states that only the weekend's work is judged and that pre-existing work must be disclosed. This repository is a **clean export** of a larger working repository. Historical development files were left out of the export; this document discloses what they were and what in this export predates the empirical work. Nothing is concealed: the original private working repository, with its full Git history, is preserved unchanged.

## Provenance and its limits

* **Evidence:** file-system creation times in the original project directory (UTC+5:30, as recorded by the machine) and one commit in the original repository (`24953a4`, "research: preserve Phase 2A foundation and novelty audits", 2026-12-13 17:10:22 +05:30, author Arya Patel).
* **Not used:** elapsed-time statements in historical documents. The working environment's clock was unreliable in earlier phases, so no development timeline is reconstructed from them.
* **Earliest timestamp:** the original project directory was created **2026-12-13 16:35:19 +05:30** (11:05 UTC). The sprint ran 11–13 December 2026, so by these timestamps all content was created during the sprint weekend, on its last day. The timestamps cannot show whether code, notes or analysis existed **elsewhere** earlier; **the author must state this**. Nothing is asserted either way.
* **How the work was produced:** the code, analyses and documents were produced by an AI assistant (Claude, via Claude Code) under the author's direction.

## What in this export predates the empirical work (pre-existing infrastructure)

Created on 2026-12-13 before the restart that led to the empirical evaluation. Times are file creation times (UTC+5:30).

| Component (export path) | Creation times | Notes |
|---|---|---|
| `src/phantomcontrol/` (`_validation`, `information`, `classification`, `decision`, `rank_correlation`, `bootstrap`) | 16:38–16:39 | Entropy, accuracy, macro-F1, Brier score, expected decision loss and regret, Spearman and Kendall correlation, paired percentile bootstrap |
| `src/phantomcontrol/` (`paired`, `grouped`, `multiplicity`) | 16:53–16:54 | Exact McNemar and related paired utilities, **repository (group) bootstrap**, intraclass correlation and effective sample size, **Holm adjustment** |
| `tests/` (9 files, 259 tests) | 16:40–16:41 and 16:54–16:55 | Hand-verifiable examples, SciPy cross-checks, mutation checks |
| Research-integrity practice | as above | Frozen protocols and hashes, claims-to-evidence discipline, append-only change log (not exported) |

Functions reused **unchanged** in the empirical analysis: `macro_f1`, `group_bootstrap_ci`, `holm_adjust`, `effective_sample_size`. The remaining utilities (decision loss and regret, rank correlations, paired and McNemar tests) were written for earlier directions and are not used in the empirical analysis; they are kept because the package imports them and their tests pass.

## Earlier research directions (not in this export; none produced empirical data)

1. Decoupling of attribution performance and defensive decision quality (hypotheses H1–H6): never tested.
2. "Attribution-induced decision bias": rejected after a prior-art audit (closely related published work exists).
3. Four candidate directions in a research-selection phase, and a taxonomy-validity study of the sprint's six official actor categories: assessed and not pursued (NO-GO).

The corresponding historical documents (research protocol, hypotheses, novelty and literature audits, selection and taxonomy analyses, final decision and postmortem, change log, baseline checksum manifests) are **not exported**; they remain in the original working repository.

## Empirical work (new, after the restart; in `evaluation/`)

| Component | Creation times (2026-12-13, UTC+5:30) | Notes |
|---|---|---|
| Pilot: frozen protocol, scripts, results | 17:52–18:04 | 5 log shards, exploratory |
| Main frozen protocol and hash | 18:09 | Written before any main shard was downloaded |
| Main preparation, evaluation, descriptive audits, targeted prior-work comparison, figures | 18:10–19:26 | 24 independent shards; confirmatory and secondary analyses |

The pilot scripts were adapted into the main scripts. A separate written report for the sprint exists and is not part of this repository.

## Statement

All code in `src/` and `tests/` was created before the empirical work, on the same day, for earlier research directions without empirical data. The empirical evaluation, its frozen protocols and the targeted prior-work comparison were done after the restart. The author should add any work that predates 16:35 (UTC+5:30) on 13 December 2026 if it exists.
