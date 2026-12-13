# Ethics, Privacy and Responsible Release

Written for organiser safety review. It documents licence and access, data minimisation, privacy, dual-use considerations and the limits of the study.

## 1. Purpose and scope

The study evaluates the **validity of benchmark measurements** of early model attribution for coding-agent sessions. It does **not** evaluate individuals, malicious intent, autonomy, supervision level or actual controller identity, and it does **not** solve the sprint's six-category actor-attribution task. In the six official types the "actor" is a control relation (for example a malicious human closely steering an agent, or a third party hijacking one). Every session studied here is a user-initiated run of GitHub's cloud agent, and the label studied is the recorded model string. Findings therefore concern how scores against recorded model labels depend on evaluation design, context metadata and label quality, and say nothing about which of the six types any session belongs to.

## 2. Dataset, licence and authorised access

* **Dataset:** AgentLogs (RISEN Lab), Hugging Face `risenlab/agentlogs`, revision `26d873c4774c19038b3bfe53acf5931bf5d5798f`, release 1.0-20261008. Public and ungated.
* **Licence and terms:** CC BY 4.0 with the dataset's `DATA_LICENSE` use restrictions: comply with GitHub's terms of service and acceptable-use policies, and take responsibility for the rights of the people whose data appear (usernames, message content, code excerpts). Attribution: "AgentLogs dataset by RISEN Lab, licensed under CC BY 4.0."
* **Access:** public file download and the public dataset-viewer API; no login, no gated file, no access control bypassed. SWE-chat, which is gated, was not used.
* **Volume:** pilot about 0.9 GB (session and task tables plus 5 log shards); main about 2.9 GB (24 further log shards). The increase over the pilot was reported before download.
* **Other sources:** the sprint brief and arXiv, ACL, Crossref and similar public pages for literature checks. No model API was called.

## 3. Data minimisation and privacy

* Only whitelisted structural fields were read from the first 30 log entries: roles, finish reasons, tool-call names, token counts, timestamps, and model strings (for the label audit). No message text, tool arguments, code or account names were retained.
* Repository and session identifiers existed only as salted hashes in a scratch area outside the repository; the salt is not stored. The repository contains **aggregates only**: counts, rates, estimates and intervals.
* The sprint requires pseudonymising human accounts and keeping operational detail out of public write-ups; neither accounts nor operational detail appear in any deliverable.

## 4. Reference-label limitations

The recorded-model label is a platform field, **not verified model identity**. It is missing for 25.3% of the full table in a time- and trigger-structured way; only one scaffold value is ever recorded, so scaffold attribution is infeasible; and the second recorded field (the model string inside log entries) is often unnamed or in conflict. Every performance figure is a score against a recorded label.

## 5. Potential dual-use concerns and mitigations

* **Over-trust and misattribution.** Attribution scores can lead responders to trust or blame the wrong thing. This study aims to reduce that risk by showing how scores can be overstated; its recommendations are about reporting, not about new identification capability.
* **Identification and evasion.** The features are generic counts and a fixed generic classifier. No classifier, identifying signature, feature list tuned for identification, or evasion guidance is released. Discussion of how platform or agent changes could affect the audit's conclusions is conceptual only.
* **Individuals.** No attempt was made to identify, profile or contact any developer, account or repository maintainer; no repository-level results are reported.
* **Infohazard review.** This repository is not published; it is to stay private until the organisers' review is complete, as the sprint rules require.

## 6. Limitations (summary; full list in `evaluation/main/limitations.md`)

One platform, one agent family, user-initiated sessions; unverified recorded labels; labelled sessions from the later period only; a clustered shard sample (effective number of repositories about 65); a fixed estimator with generic features; no equivalence test; pilot and main not pooled and their difference not tested; temporal designs conflate time, model release and unseen classes; targeted, incomplete prior-work review.

## 7. Limits of the six-category taxonomy in relation to this study

The six types combine supervision degree, operator intent and third-party control, and the sprint page gives no thresholds, precedence rule or "unknown" option. The data here carry none of those attributes: no session has a control-relation label, and the platform records who started a session and through which channel, not who controlled it afterwards. We therefore make no use of the six types and claim nothing about them.

## 8. Protocol deviations disclosed

(i) A per-replicate cross-check inside the bootstrap was removed for speed after the evaluation had started; results are unchanged. (ii) A descriptive trigger-distribution reference was corrected to use labelled sessions only. (iii) Figure layout was revised. (iv) The main protocol was written after the pilot results were known.
