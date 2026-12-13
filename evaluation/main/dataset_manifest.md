# Dataset Manifest (Main Evaluation)

Produced by `scripts/prep_main.py` and recorded in `prep_summary.json`. **No text, tool arguments, code, account names or raw identifiers were kept.** Repository and session identifiers exist only as salted hashes in the scratch area (the salt is not stored in the repository); only aggregates are in the repository.

## Source, terms and handling

| Item | Value |
|---|---|
| Dataset | Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f` (release 1.0-20261008; sessions 2025-05-11 to 2026-09-29) |
| Licence and terms | CC BY 4.0, plus `DATA_LICENSE` use restrictions: comply with GitHub terms and with the rights of people in the data (usernames, messages, code excerpts). Public, ungated. Citation: AgentLogs, RISEN Lab |
| Retrieval | 2026-12-13, log shards 12:39–12:45 UTC; session and task tables reused from the pilot download (same revision) |
| Access | No login, no gated file, no bypass |
| Data minimisation | Only whitelisted structural fields were read from the first 30 log entries (roles, finish reasons, tool-call names, token counts, timestamps, model strings for the audit); no message text, tool arguments or code were stored. Outputs are aggregates |
| Dual-use | The features are generic counts and are not released as a classifier; no identifying signature or evasion method is described; the purpose is to show how evaluation design can overstate attribution |

## Independent sample selection

| Item | Value |
|---|---|
| Procedure | `random.Random(20261216).sample(non_pilot_shards, 24)`; `non_pilot_shards` = 500 shard indices excluding the pilot's {37, 47, 156, 175, 451} |
| Selected shards (indices of 505) | 25, 31, 40, 83, 106, 130, 228, 241, 247, 258, 261, 274, 286, 313, 319, 325, 346, 375, 388, 410, 439, 441, 462, 473 |
| Inclusion probability | 24/500 = 4.8% per shard (equal); sessions within a selected shard have probability 1, subject to the complete-prefix rule |
| Volume | **2.878 GB** of log shards (2,877,538,722 bytes), about 4.9× the pilot's shard volume (0.59 GB); total new download for the main evaluation is about 2.9 GB on top of the pilot's 0.93 GB. This exceeded the ~1 GB approved in the pilot phase and was reported before the download (feasibility check: 24 shards ≈ 2.88 GB; 26 GiB of disk free) |
| Separation from the pilot | Disjoint shards; session and task tables are the same full public tables. The pilot and main samples are reported separately and are never pooled |

## Eligibility cascade

| Step | Sessions | Removed |
|---|---:|---:|
| Sessions in the selected shards | 30,357 | |
| 1. Complete prefix (entries 0–9 present) | 29,634 | 723 (shard-boundary edge cases) |
| 2. Recorded model label present | 22,675 | 6,959 (missing label) |
| 3. Repository known | 22,675 | 0 |
| 4. Not in the Phase R1 sample or its repositories | 22,540 | 135 |
| 5. At least 10 log entries | 22,540 | 0 |
| **Eligible** | **22,540** in **1,778** repositories | |
| Class eligibility (≥100 sessions in ≥10 repositories) | **22,222** in **1,759** repositories, **14 classes** | 318 sessions: 316 in 21 low-support classes, plus 2 sessions whose recorded string is only the scaffold prefix (no model name) |

The Phase R1 exclusion removed 135 sessions from 33 R1 repositories, so unlike the pilot it was not vacuous here.

## Analysed classes (model label = recorded string without the `sweagent-capi:` prefix)

| Class | Sessions | Repositories |
|---|---:|---:|
| claude-sonnet-4.6 | 8,066 | 1,000 |
| claude-sonnet-4.5 | 4,551 | 540 |
| gpt-5.3-codex | 3,195 | 597 |
| claude-opus-4.6 | 1,805 | 196 |
| gpt-5.4 | 1,567 | 311 |
| claude-opus-4.5 | 635 | 129 |
| claude-opus-4.8 | 627 | 26 |
| claude-opus-4.7 | 575 | 35 |
| claude-sonnet-5 | 246 | 41 |
| claude-opus-5 | 235 | 26 |
| gpt-5.6-sol | 222 | 30 |
| gpt-5.5 | 192 | 48 |
| gpt-5.6-terra | 172 | 50 |
| gpt-5.2-codex | 134 | 38 |

Dropped (support rule): 21 classes (316 sessions), and 2 sessions with an empty model name after prefix removal. The dropped classes include `gpt-5.6-luna` (57 sessions, 26 repositories; below 100 sessions), `auto` (47, 15), `gpt-5.1-codex-max`, `claude-haiku-4.5`, several `gemini-*` and `gpt-6-*` strings.

## Labels

Recorded label = `agent_sessions.model` (not verified). Model label strips a leading `sweagent-capi:`. Only one scaffold value is recorded; bare names are scaffold-unrecorded; **scaffold attribution is infeasible**, as in the pilot. The recorded label is missing for 25.3% of the table.

## Environment

Python 3.12.2 scratch virtual environment (pandas 3.1.2, pyarrow 26.0.1, scikit-learn 1.10.0, numpy 2.5.5). Pre-existing code reused unchanged: `src/phantomcontrol/` (`macro_f1`, `group_bootstrap_ci`, `holm_adjust`, `effective_sample_size`). The pilot scripts were copied and adapted (declared pre-existing).
