# Dataset Summary (Phase R2)

All numbers below were produced by `scripts/prep.py` and `scripts/evaluate.py` and are stored in `prep_summary.json`, `pilot_summary.json` and `class_support.csv`. No text, tool arguments, code, account names or raw identifiers were retained; repository and session identifiers exist only as salted hashes in the scratch area, not in this repository.

## Source, terms and handling

| Item | Value |
|---|---|
| Dataset | `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f`, release 1.0-20261008 (sessions from 2025-05-11 to 2026-09-29) |
| Retrieved | 2026-12-13, about 12:21–12:25 UTC, public and ungated; about 0.93 GB downloaded (3 `agent_sessions` parts, 1 `agent_tasks` part, 5 log shards) |
| Terms | CC BY 4.0 with `DATA_LICENSE` use restrictions: comply with GitHub terms and with the rights of people in the data. Nothing identifying is kept or published here. Data stay outside the repository |
| Shards | 37, 47, 156, 175, 451 of 505, from `random.Random(20261214).sample(range(505), 5)` |
| Phase R1 sample | Re-derived from the recorded offsets (the recomputed label counts matched the R1 notes, e.g. 45/26/22/12 for the four most common strings); its 120 sessions, 120 tasks and their 33 repositories were excluded. **No session in the selected shards belonged to them**, so the exclusion removed 0 sessions |

## Eligibility cascade (protocol §3)

| Step | Sessions | Excluded |
|---|---:|---:|
| In the selected shards | 5,715 | |
| 1. Entries 0–9 all present | 5,581 | 134 (incomplete prefix, mostly sessions cut by a shard boundary) |
| 2. Recorded model label present | 4,907 | 674 (missing label) |
| 3. Repository known | 4,907 | 0 |
| 4. R1 sample or R1 repositories | 4,907 | 0 |
| 5. At least 10 log entries | 4,907 | 0 |
| **Eligible** | **4,907** in **202** repositories | |
| Class eligibility (≥100 sessions in ≥10 repositories) | **3,767** in **196** repositories, **5 classes** | 21 classes, 1,140 sessions (23.2% of eligible) dropped |

## Label handling

* **Recorded label** = `agent_sessions.model`, used as recorded; not independently verified.
* **Model label** = recorded string with a leading `sweagent-capi:` removed. For example, `sweagent-capi:claude-sonnet-4.6` and bare `claude-sonnet-4.6` share the model label `claude-sonnet-4.6`.
* **Scaffold label.** Only one scaffold value is ever recorded (`sweagent-capi`, 4,152 sessions in 171 repositories). 755 eligible sessions (15.4%) have no recorded scaffold and are **not** assigned one. A scaffold analysis needs two recorded values with enough support, so it is **infeasible**, as the protocol specified.
* **Missing labels.** Whole sessions table: 160,807 of 635,886 (**25.3%**). Within the five shards, among sessions with a complete prefix: 674 of 5,581 (12.1%). The two rates differ, so the shard sample is not representative of the table on this measure.
* **Ambiguous labels.** Strings such as `auto` (26 eligible sessions) do not name a model; they fall below the class threshold and are dropped. 21 low-support strings (the newest models: `claude-sonnet-5`, `claude-opus-5`, `gpt-5.5`, `gpt-5.6-*`, `claude-opus-4.7/4.8`, etc.) are dropped because they appear in fewer than 10 repositories.

## Analysed classes

| Model label | Sessions | Repositories | Share of analysed sessions | Share of sessions with the scaffold prefix* |
|---|---:|---:|---:|---:|
| claude-sonnet-4.6 | 1,689 | 127 | 44.8% | 90.9% |
| gpt-5.3-codex | 965 | 73 | 25.6% | 99.8% |
| claude-sonnet-4.5 | 506 | 71 | 13.4% | **1.8%** |
| gpt-5.4 | 339 | 49 | 9.0% | 100% |
| claude-opus-4.6 | 268 | 22 | 7.1% | 80.6% |

\*Exploratory (`exploratory_prefix_share_by_class.csv`). The recorded scaffold prefix is almost perfectly tied to some model labels (98% of `claude-sonnet-4.5` sessions have no prefix; all `gpt-5.4` sessions have it), so "prefixed or not" would itself predict the model label in these classes. This is another reason not to treat a bare name as a scaffold.

## Repository structure of the analysed set

* 196 repositories; **median 3 sessions per repository**, but the largest repository holds **27.3%** of analysed sessions and the five largest hold **56.1%**.
* Label purity: weighted mean of each repository's majority-label share = **0.695**; **61.2%** of repositories contain a single label.
* Consequence: the nominal 196 repository groups overstate the independent information; a few repositories dominate, and repository-held-out folds are unbalanced.

## Exploratory date structure (`exploratory_class_date_ranges.csv`, days since 2025-05-11)

| Class | n | 10th | median | 90th |
|---|---:|---:|---:|---:|
| claude-sonnet-4.5 | 506 | 215.6 | 257.7 | 277.8 |
| claude-opus-4.6 | 268 | 289.5 | 333.7 | 402.1 |
| claude-sonnet-4.6 | 1,689 | 294.7 | 351.1 | 412.1 |
| gpt-5.4 | 339 | 356.6 | 387.6 | 480.5 |
| gpt-5.3-codex | 965 | 374.5 | 391.2 | 461.5 |

The classes occupy partly overlapping time windows, so creation date carries information about the recorded model.

## Environment

Python 3.12.2 in a scratch virtual environment; pandas 3.1.2, pyarrow 26.0.1, scikit-learn 1.10.0, numpy 2.5.5. The repository's own `src/phantomcontrol` was used unchanged (`macro_f1`, `group_bootstrap_ci`).
