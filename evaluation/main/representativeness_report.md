# Representativeness Report (Workstream B; protocol §11)

Source numbers: `representativeness_metrics.csv`, `representativeness_deciles.csv`, `label_quality_summary.json`. All comparisons are aggregate. Distance = total variation (TV) distance between categorical distributions (0 = identical, 1 = disjoint). The pilot sample is **not** pooled here.

## Design of the sample

A **cluster sample of shards**: 24 of the 500 non-pilot log shards, chosen at random (seed 20261216), inclusion probability 4.8% per shard. Every session lying in a selected shard is a candidate (session-level probability 1 within a shard), subject to the complete-prefix rule. The sample therefore is a probability sample of shards but inherits the within-shard clustering of sessions by time and repository. The 24 shards held 30,357 sessions (4.8% of the 635,886 in the table).

## Representativeness against the full sessions table

| Sample | Sessions | TV: recorded label | TV: date decile | TV: trigger | Notes |
|---|---:|---:|---:|---:|---|
| All sessions in selected shards | 30,357 | 0.060 | 0.075 | 0.047 | label distribution includes the missing-label category; missing-label rate 23.8% vs 25.3% in the table |
| Complete-prefix sessions | 29,634 | 0.062 | 0.075 | 0.047 | |
| Eligible (labelled, complete) | 22,540 | 0.071 | 0.084 | 0.057 | references use labelled-only table distributions; scaffold-prefix share 75.7% vs 71.0% in the table |
| **Analysed (class-eligible)** | **22,222** | **0.078** | **0.085** | **0.056** | 14 classes; 318 sessions (1.4% of eligible) dropped: 316 in 21 low-support classes, 2 with an empty model name |

Reading: label, date and trigger distributions of the shard sample are within about 0.05–0.09 TV of the table. There is no sign of large distributional distortion on these three variables, but the TV scale has no external benchmark, and a 0.08 distance can still hide class-level differences.

## Does the complete-session requirement introduce selection bias?

2.4% of the sessions in the shards (723) were excluded because their first ten entries were not all in the shards, which is a positional edge effect of shard boundaries. Comparing complete-prefix sessions with all shard sessions: TV 0.005 (label, including missing), 0.007 (date decile), 0.008 (trigger). **On the measured variables, the requirement introduces negligible selection.** The requirement of at least 10 log entries excluded no further sessions. Not measured: whether sessions that straddle shard boundaries differ in length or behaviour (they are by construction longer than average within a shard).

## Date coverage and time-structured label availability

| Date decile (of the full table) | Full table | Shard sessions | Analysed |
|---:|---:|---:|---:|
| 1 (earliest) | 10.0% | 7.9% | 0.0% |
| 2 | 10.0% | 10.8% | 0.3% |
| 3 | 10.0% | 8.9% | 4.1% |
| 4–10 | 10.0% each | 7.9–14.5% | 10.5–19.4% |

The analysed set contains almost no sessions from the earliest quarter of the period, **because the recorded model label is missing for essentially all sessions from that period** (see `label_quality_report.md`). Any estimate from labelled sessions describes the later part of the period only.

## Repository concentration (the main difference from the population)

| Set | Repositories | Top-1 share | Top-5 share | Effective number of repositories (1/Σs²) |
|---|---:|---:|---:|---:|
| Full table (sessions with a task) | 40,252 | 3.9% | 6.5% | 451 |
| All shard sessions | 2,221 | 6.5% | 18.2% | 89 |
| Eligible | 1,778 | 8.6% | 21.0% | 65 |
| Analysed | 1,759 | 8.7% | 21.0% | 65 |
| *(pilot analysed, for reference)* | *196* | *27.3%* | *56.1%* | *(not computed)* |

The shard-cluster sample is **markedly more concentrated** than the population (effective repository number 65 versus 451), as expected from sampling contiguous blocks, but far less dominated by single repositories than the pilot (top-1 8.7% against 27.3%). The nominal 1,759 groups behave like roughly 65 equally-sized ones in terms of concentration.

## Summary of limits

* A cluster sample of 24 shards; shard contents are time- and repository-clustered; the estimates carry design-effect uncertainty not captured by simple session counts (the repository-clustered bootstrap partly addresses it).
* Representativeness holds, at the level reported, for label, date and trigger; not shown for session length, behaviour or repository type.
* The sample describes **labelled sessions from the later part of the period**; it cannot support statements about the earliest sessions.
