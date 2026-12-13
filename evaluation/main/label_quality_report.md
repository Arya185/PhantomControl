# Reference-Label Validity Report (Workstream E)

Descriptive audit only. Source: `label_quality_by_class.csv`, `label_quality_summary.json`, `label_missing_by_decile.csv`, `label_missing_by_trigger.csv`, `class_support.csv`. **Neither the recorded model label nor the in-log model string is treated as verified ground truth.** Nothing here infers controller identity, intent, autonomy or supervision level.

## 1. Missing recorded-model labels

* Full sessions table: **160,807 of 635,886 (25.3%)** have no recorded model. In the sampled shards: 23.8% of sessions; 23.5% of complete-prefix sessions (6,959 of 29,634).
* **Missingness is time-structured.** By creation-date decile of the full table: 100%, 97.3%, 55.3%, then 0.0–0.1% for deciles 4–10. The recorded label is effectively absent for the first quarter of the period and present afterwards.
* **Missingness is trigger-structured.** `review-request`: 100% missing (35,727 sessions); `pull_request_review` 32.4%; `pull_request_comment` 31.8%; `agents_panel` 30.3%; `issues_agent_assignment` 17.9%; `pull_request_review_non_copilot_pull_request` 7.2%; `pull_request_comment_non_copilot_pull_request` 3.0%; `api_call_received` 2.1%; `repo_agents` 0.0%.
* Consequence: labelled sessions are not a random subset. They come from the later period and exclude some trigger channels entirely. Because most missing labels occur early, **creation date predicts label availability**.

## 2. Bare names and scaffold availability

* 44 distinct recorded label strings in the eligible sessions. **One** recorded scaffold prefix exists (`sweagent-capi`: 17,057 eligible sessions, 1,484 repositories). 5,483 eligible sessions (24.3%) carry a bare model name with no recorded scaffold.
* The prefix is **not a scaffold label**. Its share varies strongly by model label (`claude-sonnet-4.5` 4.6%, `claude-opus-4.5` 45%, `claude-opus-4.6` 85%, `claude-sonnet-4.6` 95%, `gpt-5.3-codex` 99%, all newest models 100%), so "prefixed or not" largely tracks which model and period a session belongs to.
* **Scaffold attribution remains infeasible**: a scaffold analysis needs at least two recorded scaffold values with enough support, and only one is ever recorded. This finding is retained from the pilot.

## 3. Consistency between the two recorded fields (normalised policy)

Policy (frozen): `norm` = lowercase, alphanumerics only; *consistent* if the modal in-log model string equals or extends the normalised label; *unnamed* if no in-log model string other than absent/`unknown`; *conflicting* otherwise. First 30 entries unless stated.

| Scope | Sessions | Consistent | Unnamed | Conflicting | More than one distinct named string |
|---|---:|---:|---:|---:|---:|
| All eligible, k = 10 | 22,540 | 54.1% | 45.1% | 0.9% | 1.3% |
| All eligible, k = 30 | 22,540 | 60.8% | 34.9% | 4.3% | 4.4% |
| claude-sonnet-4.5 (k = 30) | 4,551 | 94.9% | 2.7% | 2.4% | 2.9% |
| claude-opus-4.5 | 635 | 83.8% | 13.2% | 3.0% | 3.0% |
| claude-opus-4.6 | 1,805 | 74.4% | 7.2% | **18.4%** | 22.3% |
| claude-sonnet-4.6 | 8,066 | 66.3% | 28.8% | 5.0% | 4.1% |
| claude-opus-4.7 | 575 | 52.4% | 45.9% | 1.7% | 0.4% |
| gpt-5.4 | 1,567 | 42.2% | 55.0% | 2.9% | 4.0% |
| gpt-5.3-codex | 3,195 | 32.9% | 66.6% | 0.5% | 0.5% |
| claude-opus-4.8, claude-opus-5, claude-sonnet-5, gpt-5.6-sol, gpt-5.6-terra | 172–627 each | 0–1.3% | 98.7–100% | 0% | 0% |

* **Leakage is model- and period-dependent.** Older Claude models are usually named in their own logs; GPT-family and the newest models mostly are not. The "no identifier in the log" condition is therefore itself a marker of newer models, which interacts with the date confound.
* Where the log names a model it matches the label in most sessions, with exceptions: `claude-opus-4.6` has 18.4% conflicting sessions and 22.3% with more than one distinct named string, consistent with auxiliary or fallback calls but **not established** as such.
* The two fields therefore are not interchangeable and neither is independently verified. Reported disagreement is not an error rate of either field.

## 4. Differences in label availability across recorded categories

Label availability cannot be tabulated by recorded model category (a missing label has no category). Across the observable categories: by date decile and by trigger (Section 1), and by scaffold-prefix presence among labelled sessions (Section 2). Class support after labelling: 14 classes meet the pre-specified support rule (8,066 down to 134 sessions); 21 classes (318 sessions, 1.4%) do not (`class_support.csv`).

## 5. What the audit supports and does not

Supported (descriptively, on this sample): labels are absent for a large, non-random part of the table; the scaffold field cannot serve as ground truth; in-log identifiers are present for some models and absent for others; the two recorded fields often disagree or are uninformative.
Not supported: any statement about which recorded field is correct, about actual model identity, or about controller identity, intent, autonomy or supervision.
