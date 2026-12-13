# Reproducibility

Scope: aggregate results and the scripts that produced them. **No raw data, message text, account names, repository names or hashed identifiers are in this repository.**

## Tier 0: from the included files only (no data access)

| Step | Command (from the repository root) | What it shows |
|---|---|---|
| Checksums | `shasum -a 256 -c CHECKSUMS.sha256` | No tracked file changed since export |
| Frozen-protocol hash | `cd evaluation/main && shasum -a 256 -c protocol.sha256` | Main protocol unchanged (`846c4a1fa68f437943c970b6c89d94f29c4419fe5d32b4a3ef372c2d20de601d`); the pilot protocol hash (`c1e5fa1a2c6b52c5e16b97dd6a2795f59c48b0983fc2d6ddabaa94b261c1bf1a`) is checked by the next step |
| Aggregate consistency | `python evaluation/verify_aggregates.py .` (needs numpy; uses `src/`) | Protocol hashes in the result tables; Holm-adjusted p-values re-derived from the stored bootstrap p-values; contrasts C1–C3 re-derived from the stored macro-F1 cells |
| Unit tests | `python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && python -m pytest` | 259 tests of the statistical utilities |
| Figures | `python evaluation/figures/make_figures.py . OUTDIR` (standard library only) | Regenerates the four figures and `evaluation/figures/figure_values.csv` byte-identically from the aggregates |

## Tier 1: requires separately authorised access to AgentLogs

The analysis scripts re-create every result from the public dataset. **Nothing here downloads data automatically.** You must obtain AgentLogs yourself, under its licence and use restrictions (`third_party/AgentLogs_DATA_LICENSE.txt`).

1. Dataset: Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f`: `agent_sessions/*`, `agent_tasks/*` and the log shards listed in `evaluation/main/dataset_manifest.md` (main) and `evaluation/pilot/protocol.md` (pilot: shards 37, 47, 156, 175, 451).
2. Environment: `requirements-analysis.txt` (Python 3.12.2).
3. Pilot: `evaluation/pilot/scripts/prep.py DATA OUT`, then `evaluate.py OUT RESULTS <protocol_sha256>`, then `audit_extra.py OUT RESULTS`.
4. Main: `evaluation/main/scripts/prep_main.py DATA OUT` (about 6 minutes; the salt file `OUT/.salt` must be the same as the pilot's so that repository overlap can be computed), then `PYTHONPATH=src python evaluation/main/scripts/evaluate_main.py OUT RESULTS <protocol_sha256> <pilot sessions_eligible.csv>` (about 38 minutes), `descriptive.py OUT RESULTS`, and `export_t1_support.py OUT DEST.csv`.

Seeds are fixed inside the scripts and recorded in the protocols (shard selection: pilot `random.Random(20261214)`, main `random.Random(20261216)` over the 500 non-pilot shards; folds 11, 12, 13; bootstrap 20261217 with 2,000 resamples; cap sample 20261218). Hashed identifiers depend on a local random salt: hash values change on re-running, aggregates do not.

## Intentionally withheld (privacy and safety)

Raw and downloaded data; hashed per-session and per-repository tables (`sessions_eligible.csv`, `entries_first30.csv`, and similar); the salt; out-of-fold predictions and bootstrap replicates; any trained or fitted model (the scripts do not save one). **Consequence:** session-level results, and anything not stored in the aggregate tables, cannot be re-derived from this repository without running Tier 1.

## What the included aggregates support

Every number reported in `README.md` and the analysis documents is in a stored table; Tier 0 re-derives the adjusted p-values and the primary contrasts from them. Re-deriving the clustered bootstrap intervals, the repository concentration statistics or the label-consistency tables requires the withheld session-level tables.

## Known limits

Dataset revision is pinned, but the live dataset viewer, package versions and the competition page may change. Evaluation took about 38 minutes on a laptop CPU; no GPU and no external model API are used.
