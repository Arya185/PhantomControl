"""Main evaluation implementing frozen_protocol.md. Adapted from the Phase R2 evaluate.py (pre-existing code, declared).
No new features, estimators or tuning. Aggregate outputs only.

Usage: PYTHONPATH=<repo>/src python evaluate_main.py OUT_DIR RESULT_DIR PROTOCOL_SHA256 PILOT_ELIGIBLE_CSV
"""
import json, os, sys, time, warnings
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.utils.class_weight import compute_sample_weight
from phantomcontrol import macro_f1, group_bootstrap_ci, holm_adjust, effective_sample_size

warnings.filterwarnings("ignore")
OUT, RES, PSHA, PILOT = sys.argv[1:5]
os.makedirs(RES, exist_ok=True)
MIN_SESS, MIN_REPOS, G_MIN, NBOOT, BSEED, CAP, CAPSEED = 100, 10, 30, 2000, 20261217, 25, 20261218
SEEDS, PSEED, KS = (11, 12, 13), 11, (3, 10, 30)
PILOT_CLASSES = ["claude-opus-4.6", "claude-sonnet-4.5", "claude-sonnet-4.6", "gpt-5.3-codex", "gpt-5.4"]
t0 = time.time()
S = pd.read_csv(os.path.join(OUT, "sessions_eligible.csv"))
E = pd.read_csv(os.path.join(OUT, "entries_first30.csv"))
E["created"] = pd.to_datetime(E["created"], errors="coerce", utc=True)
P = pd.read_csv(PILOT); pilot_repos = set(P[P.model_label.isin(PILOT_CLASSES)].repo_h)
summary = {"protocol_sha256": PSHA, "eligible_sessions": int(len(S)), "eligible_repos": int(S.repo_h.nunique())}

def class_table(df):
    t = df.groupby("model_label").agg(sessions=("sid_h", "size"), repos=("repo_h", "nunique")).reset_index(); return t
def classes_by(df, ms, mr): t = class_table(df); return sorted(t[(t.sessions >= ms) & (t.repos >= mr)].model_label)
ct = class_table(S); ct["eligible"] = (ct.sessions >= MIN_SESS) & (ct.repos >= MIN_REPOS)
ct.sort_values("sessions", ascending=False).to_csv(os.path.join(RES, "class_support.csv"), index=False)
classes = classes_by(S, MIN_SESS, MIN_REPOS)
summary.update(n_classes=len(classes), classes=classes, dropped_classes=int((~ct.eligible).sum()), dropped_sessions=int(ct[~ct.eligible].sessions.sum()))
if len(classes) < 3 or S[S.model_label.isin(classes)].repo_h.nunique() < 50:
    json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1); sys.exit("BLOCKER: stopping rule (classes/repositories)")

# ---- features (all eligible sessions; unchanged from the pilot) ----------------------------
tools_all = E["tools"].fillna("").str.split("|").explode()
VOCAB = list(tools_all[tools_all != ""].value_counts().head(20).index)
def behaviour(k):
    e = E[E.ei < k]; rows = {}
    for sid, d in e.groupby("sid_h"):
        r = {"n_call": int(d.is_call.sum()), "n_tool": int((d.role == "tool").sum()), "n_other": int(((~d.is_call) & (d.role != "tool")).sum())}
        for f in ("stop", "tool_calls", "length"): r["fin_" + f] = int((d.finish == f).sum())
        r["fin_other"] = int(d.finish.notna().sum() - r["fin_stop"] - r["fin_tool_calls"] - r["fin_length"])
        tl = d.tools.fillna("").str.split("|").explode(); tl = tl[tl != ""]; vc = tl.value_counts()
        for t in VOCAB: r["tool_" + t] = int(vc.get(t, 0))
        r["tool_other"] = int(vc[~vc.index.isin(VOCAB)].sum())
        for c in ("ptok", "ctok", "rtok", "cached"): r["sum_" + c] = float(d[c].fillna(0).sum())
        calls = d[d.is_call]; r["frac_reasoning"] = float((calls.rtok.fillna(0) > 0).mean()) if len(calls) else 0.0
        gaps = d.sort_values("ei").created.dropna().diff().dt.total_seconds().dropna().values
        r["gap_mean"] = float(gaps.mean()) if len(gaps) else np.nan; r["gap_max"] = float(gaps.max()) if len(gaps) else np.nan
        r["gap_std"] = float(gaps.std()) if len(gaps) > 1 else np.nan
        rows[sid] = r
    return pd.DataFrame.from_dict(rows, orient="index").reindex(S.sid_h).values
X = {"F0_majority": np.zeros((len(S), 1)), "F1_size": S[["dur_s", "prompt_chars", "entries_seen"]].values, "F2_date": S[["day"]].values,
     "F3_size_date": S[["dur_s", "prompt_chars", "entries_seen", "day"]].values, "F5_trigger": pd.get_dummies(S.event_type.fillna("NA")).values.astype(float)}
for k in KS: X[f"F4_behaviour_k{k}"] = behaviour(k)
X["F6_behaviour_size_date_k10"] = np.hstack([X["F4_behaviour_k10"], X["F3_size_date"]])
print("features built", round(time.time() - t0), "s", flush=True)
Y = S.model_label.values; G = S.repo_h.values; DAY = S.day.values

def fit_predict(Xm, y, tr, te, name):
    if name == "F0_majority": return DummyClassifier(strategy="most_frequent").fit(Xm[tr], y[tr]).predict(Xm[te])
    clf = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)
    clf.fit(Xm[tr], y[tr], sample_weight=compute_sample_weight("balanced", y[tr])); return clf.predict(Xm[te])
def cv_pred(name, ix, cond, seed):
    Xm, y, g = X[name][ix], Y[ix], G[ix]; pred = np.empty(len(ix), dtype=object)
    sp = StratifiedKFold(5, shuffle=True, random_state=seed).split(Xm, y) if cond == "A_random" else StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(Xm, y, g)
    for tr, te in sp: pred[te] = fit_predict(Xm, y, tr, te, name)
    return pred.astype(str)
def mf(y, p, labels, w=None, check=False):
    if w is None:
        v = macro_f1(y, p, labels=labels)
        if check: assert abs(v - f1_score(y, p, labels=labels, average="macro", zero_division=0)) < 1e-9  # cross-check on point estimates only
        return v
    return f1_score(y, p, labels=labels, average="macro", zero_division=0, sample_weight=w)
def supported(ix, ms=20, mr=5):
    d = pd.DataFrame({"m": Y[ix], "r": G[ix]}).groupby("m").agg(n=("r", "size"), r=("r", "nunique"))
    return sorted(d[(d.n >= ms) & (d.r >= mr)].index)
def concentration(ix):
    n = pd.Series(G[ix]).value_counts(); s = n / n.sum()
    return dict(repos=int(len(n)), top1_share=float(s.iloc[0]), top5_share=float(s.head(5).sum()), eff_number_repos=float(1 / (s ** 2).sum()), repos_over_10pct=int((s > .10).sum()))

D_ix = np.where(S.model_label.isin(classes))[0]
perf, inf = [], []
def add_perf(cond, name, seed, ix, pred, labels, note=""):
    y = Y[ix]; keep = np.isin(y, labels); yk, pk = y[keep], pred[keep]
    perf.append(dict(protocol_sha256=PSHA, condition=cond, feature_set=name, k=int(name.split("_k")[-1]) if "_k" in name else "", seed=seed,
                     n_sessions=int(keep.sum()), n_repos=int(pd.Series(G[ix][keep]).nunique()), n_classes=len(labels),
                     macro_f1=round(mf(yk, pk, labels, check=True), 4), balanced_accuracy=round(balanced_accuracy_score(yk, pk), 4), note=note))

# ---- primary grid ------------------------------------------------------------------------
PRED = {}
full_sets = ["F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k3", "F4_behaviour_k10", "F4_behaviour_k30", "F5_trigger", "F6_behaviour_size_date_k10"]
core_sets = ["F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k10"]
for seed in SEEDS:
    for cond in ("A_random", "B_repo"):
        for name in (full_sets if seed == PSEED else core_sets):
            pr = cv_pred(name, D_ix, cond, seed); PRED[(seed, cond, name)] = pr; add_perf(cond, name, seed, D_ix, pr, classes)
    print("grid seed", seed, round(time.time() - t0), "s", flush=True)
pd.DataFrame(perf).to_csv(os.path.join(RES, "evaluation_results.csv"), index=False)

# ---- inference helpers ------------------------------------------------------------------------
def pboot(r): B = len(r); return min(1.0, (1 + 2 * min(int((r <= 0).sum()), int((r >= 0).sum()))) / (B + 1))
def compare(aid, family, desc, estimand, ix, p1, p2, labels, w=None, note="", single=None):
    """Paired difference mf(p1) - mf(p2) over sessions ix (or a single macro-F1 if p2 is None)."""
    y, g = Y[ix], G[ix]; keep = np.isin(y, labels); y, g, p1k = y[keep], g[keep], p1[keep]
    wk = None if w is None else w[keep]; nrep = int(pd.Series(g).nunique())
    row = dict(analysis_id=aid, family=family, description=desc, estimand=estimand, n_sessions=int(len(y)), n_repos=nrep, n_classes=len(labels), note=note)
    if nrep < G_MIN or len(labels) < 3:
        row.update(feasible=False, note=note + f" INFEASIBLE: {nrep} repositories, {len(labels)} classes"); inf.append(row); return row
    arrs = [y, p1k] + ([] if p2 is None else [p2[keep]]) + ([] if wk is None else [wk])
    def stat(*a):
        a = list(a); yy, a1 = a[0], a[1]; a2 = a[2] if p2 is not None else None; ww = a[-1] if wk is not None else None
        return mf(yy, a1, labels, ww) - (mf(yy, a2, labels, ww) if a2 is not None else 0.0)
    r = group_bootstrap_ci(arrs, g, stat, seed=BSEED, n_resamples=NBOOT)
    row.update(feasible=True, estimate=round(r.estimate, 4), ci_low=round(r.ci_low, 4), ci_high=round(r.ci_high, 4), p_boot=round(pboot(r.replicates), 5), valid_resamples=r.n_valid)
    inf.append(row); return row
def rerun_design(ix, labels, name="F4_behaviour_k10"):
    ix = ix[np.isin(Y[ix], labels)]
    return ix, cv_pred(name, ix, "A_random", PSEED), cv_pred(name, ix, "B_repo", PSEED)

# ---- confirmatory family C --------------------------------------------------------------------
pA, pB = PRED[(PSEED, "A_random", "F4_behaviour_k10")], PRED[(PSEED, "B_repo", "F4_behaviour_k10")]
p3, p0 = PRED[(PSEED, "B_repo", "F3_size_date")], PRED[(PSEED, "B_repo", "F0_majority")]
compare("C1", "C", "design effect: F4 macro-F1, A random minus B repository-held-out", "session-weighted", D_ix, pA, pB, classes)
compare("C2", "C", "context effect: F4 minus F3 size+date, both B repository-held-out", "session-weighted", D_ix, pB, p3, classes)
compare("C3", "C", "metadata above majority: F3 minus F0, both B", "session-weighted", D_ix, p3, p0, classes)
print("C done", round(time.time() - t0), "s", flush=True)

# ---- secondary family S -------------------------------------------------------------------------
rep_n = pd.Series(G[D_ix]).map(pd.Series(G[D_ix]).value_counts()).values; W = 1.0 / rep_n
compare("S1", "S", "design effect, repository-balanced weights", "repository-balanced", D_ix, pA, pB, classes, w=W)
compare("S4", "S", "context effect (F4 minus F3, B), repository-balanced", "repository-balanced", D_ix, pB, p3, classes, w=W)
top = pd.Series(G[D_ix]).value_counts().index[0]
ix2, a2, b2 = rerun_design(D_ix[G[D_ix] != top], supported(D_ix[G[D_ix] != top]))
compare("S2", "S", "design effect excluding the single largest repository", "session-weighted", ix2, a2, b2, supported(ix2), note="largest repository excluded by rule")
rng = np.random.RandomState(CAPSEED)
cap_ix = np.concatenate([rng.permutation(np.where(G == r)[0][np.isin(np.where(G == r)[0], D_ix)])[:CAP] for r in pd.unique(G[D_ix])])
ix3, a3, b3 = rerun_design(np.sort(cap_ix), supported(cap_ix))
compare("S3", "S", f"design effect with at most {CAP} sessions per repository", "session-weighted", ix3, a3, b3, supported(ix3))
nonpilot = D_ix[~np.isin(G[D_ix], list(pilot_repos))]
lab7 = supported(nonpilot); ix7, a7, b7 = rerun_design(nonpilot, lab7) if len(lab7) >= 3 else (nonpilot, None, None)
if a7 is None: inf.append(dict(analysis_id="S7", family="S", description="design effect on repositories absent from the pilot", feasible=False, note="INFEASIBLE: fewer than 3 supported classes"))
else: compare("S7", "S", "design effect on repositories absent from the pilot analysed set", "session-weighted", ix7, a7, b7, supported(ix7))
lab8 = [c for c in PILOT_CLASSES if c in classes]; ix8, a8, b8 = rerun_design(D_ix, lab8)
compare("S8", "S", "design effect restricted to the pilot's five classes", "session-weighted", ix8, a8, b8, lab8)
for aid, ms, mr, d in (("S9", 200, 20, "strict class thresholds (>=200 sessions in >=20 repositories)"), ("S10", 50, 5, "lenient class thresholds (>=50 sessions in >=5 repositories)")):
    lab = classes_by(S, ms, mr); ixs = np.where(S.model_label.isin(lab))[0]
    if len(lab) < 3: inf.append(dict(analysis_id=aid, family="S", description=d, feasible=False, note="INFEASIBLE: fewer than 3 classes")); continue
    ixs, a, b = rerun_design(ixs, lab); compare(aid, "S", "design effect with " + d, "session-weighted", ixs, a, b, lab, note=f"{len(lab)} classes")
print("S (A/B reruns) done", round(time.time() - t0), "s", flush=True)

# ---- temporal designs T1 / T2 --------------------------------------------------------------------
order = D_ix[np.argsort(DAY[D_ix], kind="mergesort")]; cut = int(0.7 * len(order)); tr1, te = order[:cut], order[cut:]
labT = supported(te, 20, 5); te_repos = set(G[te])
tr2 = tr1[~np.isin(G[tr1], list(te_repos))]
temporal = {}
for tag, tr in (("T1", tr1), ("T2", tr2)):
    ok = len(labT) >= 3 and (tag == "T1" or (len(tr) >= 0.3 * len(tr1) and len(supported(tr, 50, 1)) >= 3))
    if not ok: inf.append(dict(analysis_id=tag, family="S", description=f"{tag} temporal design", feasible=False, note=f"INFEASIBLE: {len(labT)} test classes; {len(tr)} training sessions")); continue
    for name in core_sets:
        pr = fit_predict(X[name], Y, tr, te, name) if name != "F0_majority" else DummyClassifier(strategy="most_frequent").fit(X[name][tr], Y[tr]).predict(X[name][te])
        temporal[(tag, name)] = np.asarray(pr).astype(str); add_perf(tag + "_time_ordered" + ("_repo_disjoint" if tag == "T2" else ""), name, PSEED, te, temporal[(tag, name)], labT, note=f"train {len(tr)}, test {len(te)}")
    summary[tag] = dict(train_sessions=int(len(tr)), test_sessions=int(len(te)), test_classes=labT, train_repos=int(pd.Series(G[tr]).nunique()), test_repos=int(len(te_repos)))
for tag, aid in (("T1", "S5"), ("T2", "S6")):
    if (tag, "F4_behaviour_k10") in temporal:
        compare(aid, "S", f"context effect (F4 minus F3) under {tag}", "session-weighted", te, temporal[(tag, "F4_behaviour_k10")], temporal[(tag, "F3_size_date")], labT)
if ("T1", "F4_behaviour_k10") in temporal:
    posA = pd.Series(pA, index=D_ix).reindex(te).values
    compare("S11", "S", "F4 macro-F1: A random minus T1 time-ordered, same test sessions", "session-weighted", te, posA, temporal[("T1", "F4_behaviour_k10")], labT)
pd.DataFrame(perf).to_csv(os.path.join(RES, "evaluation_results.csv"), index=False)

# ---- descriptive intervals for primary-grid cells (seed 11) -----------------------------------------
for cond in ("A_random", "B_repo"):
    for name in core_sets:
        compare(f"D_{cond}_{name}", "descriptive", f"macro-F1 {name} ({cond})", "session-weighted", D_ix, PRED[(PSEED, cond, name)], None, classes)

# ---- multiple-comparison policy (Holm within C and within feasible S) --------------------------------
I = pd.DataFrame(inf)
for fam in ("C", "S"):
    m = (I.family == fam) & (I.feasible == True) & I.p_boot.notna()
    if m.sum(): I.loc[m, "p_holm"] = holm_adjust(I.loc[m, "p_boot"].values).round(5)
def decision(r):
    if r.analysis_id == "C1": return "REPLICATED" if (r.p_holm < .05 and r.estimate >= .05) else "NOT REPLICATED"
    if r.analysis_id == "C2": return "behaviour above metadata" if (r.p_holm < .05 and r.estimate > 0) else ("metadata above behaviour" if (r.p_holm < .05 and r.estimate < 0) else "inconclusive")
    if r.analysis_id == "C3": return "supported" if (r.p_holm < .05 and r.estimate > 0) else "not supported"
    return ""
I["decision"] = [decision(r) if (r.feasible == True and r.family == "C") else "" for r in I.itertuples()]
I.to_csv(os.path.join(RES, "inferential_results.csv"), index=False)

# ---- concentration and effective sample size -------------------------------------------------------------
summary["concentration_analysed"] = concentration(D_ix)
corr = (pB == Y[D_ix]).astype(float); es = effective_sample_size(corr, G[D_ix])
summary["effective_sample_size_F4_B_correctness"] = dict(n=es.n, n_groups=es.n_groups, icc_raw=es.icc_raw, design_effect=es.design_effect, n_effective=es.n_effective)
summary["pilot_repo_overlap"] = dict(repos_in_main=int(pd.Series(G[D_ix]).nunique()), repos_also_in_pilot=int(len(set(G[D_ix]) & pilot_repos)),
                                     sessions_in_overlap_repos=int(np.isin(G[D_ix], list(pilot_repos)).sum()))
summary.update(analysed_sessions=int(len(D_ix)), runtime_s=round(time.time() - t0))
json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1, default=str)
print(I[["analysis_id", "estimate", "ci_low", "ci_high", "p_boot", "p_holm", "n_sessions", "n_repos", "feasible", "decision"]].to_string())
print(json.dumps(summary, indent=1, default=str))
