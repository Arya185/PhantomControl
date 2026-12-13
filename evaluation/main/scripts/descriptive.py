"""Representativeness (frozen_protocol.md section 11) and reference-label audit (Workstream E). Aggregates only.
Usage: python descriptive.py OUT_DIR RESULT_DIR"""
import json, os, re, sys
import numpy as np, pandas as pd
OUT, RES = sys.argv[1], sys.argv[2]
full = json.load(open(os.path.join(OUT, "full_table_aggregates.json")))
cs = pd.read_csv(os.path.join(RES, "class_support.csv"))
classes = sorted(cs[cs.eligible].model_label)
SH = pd.read_csv(os.path.join(OUT, "sessions_in_shards.csv")); S = pd.read_csv(os.path.join(OUT, "sessions_eligible.csv"))
E = pd.read_csv(os.path.join(OUT, "entries_first30.csv"))
A = S[S.model_label.isin(classes)]

def dist(series, cats=None):
    v = series.value_counts(normalize=True); return v if cats is None else v.reindex(cats).fillna(0)
def tv(p, q):
    idx = sorted(set(p.index) | set(q.index)); return float(0.5 * np.abs(p.reindex(idx).fillna(0) - q.reindex(idx).fillna(0)).sum())
def fd(d):  # normalise a JSON dict to a Series of shares
    s = pd.Series(d, dtype=float); s.index = s.index.astype(str); return s / s.sum()
def conc(repo):
    n = repo.dropna().value_counts(); s = n / n.sum()
    return dict(n_repos=int(len(n)), top1=float(s.iloc[0]), top5=float(s.head(5).sum()), eff_number=float(1 / (s ** 2).sum()))

rows = []
def add(sample, ref, var, val, n, note=""): rows.append(dict(sample=sample, reference=ref, variable=var, value=round(val, 4), n_sample=n, note=note))
sets = {"shard_sessions (all)": SH, "complete_prefix": SH[SH.complete_prefix], "eligible (labelled, complete)": S, "analysed (class-eligible)": A}
labelled_sets = {"eligible (labelled, complete)", "analysed (class-eligible)"}
for name, d in sets.items():
    lab = name in labelled_sets
    d = d.copy(); d["date_decile"] = d["date_decile"].astype(int).astype(str)
    ref_label = fd(full["label_dist_labelled" if lab else "label_dist"]); ref_dec = fd(full["date_decile_dist_labelled" if lab else "date_decile_dist"])
    ref_ev = fd(full["event_dist"]) if not lab else fd({k: v["size"] * (1 - v["mean"]) for k, v in full["missing_by_event"].items()})
    add(name, "full table" + (" (labelled)" if lab else ""), "TV distance: recorded model label", tv(dist(d.model_label), ref_label), len(d))
    add(name, "full table" + (" (labelled)" if lab else ""), "TV distance: date decile", tv(dist(d.date_decile), ref_dec), len(d))
    add(name, "full table" + (" (labelled)" if lab else ""), "TV distance: trigger type", tv(dist(d.event_type.fillna("NA")), ref_ev), len(d))
    c = conc(d.repo_h); add(name, "", "repositories", c["n_repos"], len(d)); add(name, "", "top-1 repository share", c["top1"], len(d)); add(name, "", "top-5 repository share", c["top5"], len(d)); add(name, "", "effective number of repositories", c["eff_number"], len(d))
    if lab: add(name, "full table (labelled)", "share with recorded scaffold prefix", float(d.has_prefix.mean()), len(d), f"full table {full['prefix_share_labelled']:.4f}")
add("shard_sessions (all)", "full table", "missing-label rate", float(SH.missing.mean()), len(SH), f"full table {full['missing_rate']:.4f}")
add("complete_prefix", "shard_sessions (all)", "TV distance: date decile (selection by prefix completeness)", tv(dist(SH[SH.complete_prefix].date_decile.astype(int).astype(str)), dist(SH.date_decile.astype(int).astype(str))), int(SH.complete_prefix.sum()))
add("complete_prefix", "shard_sessions (all)", "TV distance: trigger type (selection by prefix completeness)", tv(dist(SH[SH.complete_prefix].event_type.fillna("NA")), dist(SH.event_type.fillna("NA"))), int(SH.complete_prefix.sum()))
add("complete_prefix", "shard_sessions (all)", "TV distance: label incl. missing (selection by prefix completeness)", tv(dist(SH[SH.complete_prefix].model_label), dist(SH.model_label)), int(SH.complete_prefix.sum()))
add("complete_prefix", "shard_sessions (all)", "share excluded for incomplete prefix", float((~SH.complete_prefix).mean()), len(SH))
pd.DataFrame(rows).to_csv(os.path.join(RES, "representativeness_metrics.csv"), index=False)
# decile table: sample vs full
dec = pd.DataFrame({"decile": range(10), "full_table_all": fd(full["date_decile_dist"]).reindex([str(i) for i in range(10)]).values,
                    "full_table_labelled": fd(full["date_decile_dist_labelled"]).reindex([str(i) for i in range(10)]).values,
                    "shard_sessions": dist(SH.date_decile.astype(int)).reindex(range(10)).fillna(0).values,
                    "analysed": dist(A.date_decile.astype(int)).reindex(range(10)).fillna(0).values})
dec.round(4).to_csv(os.path.join(RES, "representativeness_deciles.csv"), index=False)

# ---- label audit ----------------------------------------------------------------------------------
norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
lab_n = S.set_index("sid_h").model_label.map(norm)
out = []
for k in (10, 30):
    e = E[(E.ei < k) & E.data_model.notna()].copy(); e["n"] = e.data_model.map(norm)
    named = e[(e.n != "unknown") & (e.n != "")]
    modal = named.groupby("sid_h").n.agg(lambda s: s.value_counts().index[0]); nd = named.groupby("sid_h").n.nunique()
    for scope, d in [("all eligible", S)] + [(c, S[S.model_label == c]) for c in classes]:
        ids = d.sid_h; m = modal.reindex(ids)
        cons = [(isinstance(x, str) and (x == lab_n[s] or x.startswith(lab_n[s]))) for s, x in zip(ids, m)]
        unn = m.isna().values; cons = np.array(cons); conf = ~unn & ~cons
        out.append(dict(k=k, scope=scope, sessions=len(d), share_consistent=round(float(cons.mean()), 4), share_unnamed=round(float(unn.mean()), 4), share_conflicting=round(float(conf.mean()), 4),
                        share_multiple_distinct_named=round(float((nd.reindex(ids).fillna(0) > 1).mean()), 4), share_recorded_scaffold_prefix=round(float(d.has_prefix.mean()), 4)))
pd.DataFrame(out).to_csv(os.path.join(RES, "label_quality_by_class.csv"), index=False)
# missingness tables (full table) and scaffold availability
mb = pd.DataFrame({"date_decile": list(full["missing_by_decile"].keys()), "missing_rate": list(full["missing_by_decile"].values())})
me = pd.DataFrame([{"trigger": k, "sessions": v["size"], "missing_rate": v["mean"]} for k, v in full["missing_by_event"].items()]).sort_values("sessions", ascending=False)
mb.to_csv(os.path.join(RES, "label_missing_by_decile.csv"), index=False); me.head(15).to_csv(os.path.join(RES, "label_missing_by_trigger.csv"), index=False)
sc = S.groupby("prefix_value").agg(sessions=("sid_h", "size"), repos=("repo_h", "nunique")).reset_index()
json.dump({"scaffold_prefix_values_recorded": sc.to_dict("records"), "eligible_without_recorded_scaffold": int((~S.has_prefix).sum()), "eligible": int(len(S)),
           "recorded_label_strings_distinct": int(S.model_recorded.nunique()), "bare_string_share_eligible": round(float((~S.has_prefix).mean()), 4),
           "full_table_missing_rate": full["missing_rate"], "full_table_rows": full["rows"], "full_table_repo_concentration": {k: full[k] for k in ("repo_top1_share", "repo_top5_share", "repo_eff_number", "n_repos")}},
          open(os.path.join(RES, "label_quality_summary.json"), "w"), indent=1, default=str)
print(pd.DataFrame(rows).to_string()); print(pd.DataFrame(out).to_string()); print(mb.to_string()); print(me.head(8).to_string()); print(sc.to_string())
