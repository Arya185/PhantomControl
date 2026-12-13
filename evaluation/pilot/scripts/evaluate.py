"""Phase R2 evaluation, implementing ../protocol.md exactly. Reads the derived, hashed tables written
by prep.py; writes only aggregate outputs. No thresholds, subsets or outcomes are tuned.

Usage: PYTHONPATH=<repo>/src python evaluate.py OUT_DIR RESULT_DIR PROTOCOL_SHA256
"""
import hashlib, json, os, sys, warnings
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.utils.class_weight import compute_sample_weight
from phantomcontrol import macro_f1, group_bootstrap_ci  # pre-existing PhantomControl code, unchanged

warnings.filterwarnings("ignore")
OUT, RES, PSHA = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(RES, exist_ok=True)
MIN_SESS, MIN_REPOS, G_MIN, NBOOT, BSEED = 100, 10, 30, 2000, 20261215
SEEDS, PRIMARY_SEED, K_PRIMARY, KS = (11, 12, 13), 11, 10, (3, 10, 30)

S = pd.read_csv(os.path.join(OUT, "sessions_eligible.csv"))
E = pd.read_csv(os.path.join(OUT, "entries_first30.csv"))
E["created"] = pd.to_datetime(E["created"], errors="coerce", utc=True)
summary = {"protocol_sha256": PSHA, "eligible_sessions": int(len(S)), "eligible_repos": int(S.repo_h.nunique())}

# ---- class eligibility (fixed a priori) ------------------------------------------------
sup = S.groupby("model_label").agg(sessions=("sid_h", "size"), repos=("repo_h", "nunique")).reset_index()
sup["eligible"] = (sup.sessions >= MIN_SESS) & (sup.repos >= MIN_REPOS)
sup.sort_values("sessions", ascending=False).to_csv(os.path.join(RES, "class_support.csv"), index=False)
classes = sorted(sup[sup.eligible].model_label)
summary.update(n_classes=len(classes), classes=classes, dropped_classes=int((~sup.eligible).sum()),
               dropped_sessions=int(sup[~sup.eligible].sessions.sum()))
if len(classes) < 3:
    json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1); sys.exit("BLOCKER: fewer than 3 eligible classes")
D = S[S.model_label.isin(classes)].reset_index(drop=True)
summary.update(analysed_sessions=int(len(D)), analysed_repos=int(D.repo_h.nunique()))

# scaffold analysis feasibility (protocol section 2)
pref = S[S.has_prefix].groupby("prefix_value").agg(sessions=("sid_h", "size"), repos=("repo_h", "nunique"))
summary["recorded_scaffold_prefixes"] = pref.reset_index().to_dict("records")
summary["scaffold_analysis_feasible"] = bool(((pref.sessions >= MIN_SESS) & (pref.repos >= MIN_REPOS)).sum() >= 2)
summary["sessions_without_recorded_scaffold"] = int((~S.has_prefix).sum())

# ---- label purity of repositories (why random splits can inflate) -----------------------
g = D.groupby("repo_h").model_label.agg(lambda s: s.value_counts().iloc[0] / len(s))
n = D.groupby("repo_h").size()
summary["repo_label_purity_weighted"] = float((g * n).sum() / n.sum())
summary["repos_single_label_share"] = float((D.groupby("repo_h").model_label.nunique() == 1).mean())
summary["top5_repo_session_share"] = float(n.sort_values(ascending=False).head(5).sum() / n.sum())
summary["max_repo_session_share"] = float(n.max() / n.sum())
summary["sessions_per_repo_median"] = float(n.median())

# ---- features -------------------------------------------------------------------------
tools_all = E["tools"].fillna("").str.split("|").explode()
VOCAB = [t for t in tools_all[tools_all != ""].value_counts().head(20).index]
def behaviour(k):
    e = E[(E.ei < k) & E.sid_h.isin(set(D.sid_h))]
    rows = {}
    for sid, d in e.groupby("sid_h"):
        r = {"n_call": int(d.is_call.sum()), "n_tool": int((d.role == "tool").sum()),
             "n_other": int(((~d.is_call) & (d.role != "tool")).sum())}
        for f in ("stop", "tool_calls", "length"): r["fin_" + f] = int((d.finish == f).sum())
        r["fin_other"] = int(d.finish.notna().sum() - r["fin_stop"] - r["fin_tool_calls"] - r["fin_length"])
        tl = d.tools.fillna("").str.split("|").explode(); tl = tl[tl != ""]
        vc = tl.value_counts()
        for t in VOCAB: r["tool_" + t] = int(vc.get(t, 0))
        r["tool_other"] = int(vc[~vc.index.isin(VOCAB)].sum())
        for c in ("ptok", "ctok", "rtok", "cached"): r["sum_" + c] = float(d[c].fillna(0).sum())
        calls = d[d.is_call]
        r["frac_reasoning"] = float((calls.rtok.fillna(0) > 0).mean()) if len(calls) else 0.0
        ts = d.sort_values("ei").created.dropna()
        gaps = ts.diff().dt.total_seconds().dropna().values
        r["gap_mean"] = float(gaps.mean()) if len(gaps) else np.nan
        r["gap_max"] = float(gaps.max()) if len(gaps) else np.nan
        r["gap_std"] = float(gaps.std()) if len(gaps) > 1 else np.nan
        rows[sid] = r
    return pd.DataFrame.from_dict(rows, orient="index").reindex(D.sid_h)
B = {k: behaviour(k).values for k in KS}
X = {
    "F1_size": D[["dur_s", "prompt_chars", "entries_seen"]].values,
    "F2_date": D[["day"]].values,
    "F3_size_date": D[["dur_s", "prompt_chars", "entries_seen", "day"]].values,
    "F5_trigger": pd.get_dummies(D.event_type.fillna("NA")).values.astype(float),
}
for k in KS: X[f"F4_behaviour_k{k}"] = B[k]
X["F6_behaviour_size_date_k10"] = np.hstack([B[10], X["F3_size_date"]])
X["F0_majority"] = np.zeros((len(D), 1))
y = D.model_label.values; grp = D.repo_h.values

def fit_predict(Xm, tr, te, name):
    if name == "F0_majority":
        return DummyClassifier(strategy="most_frequent").fit(Xm[tr], y[tr]).predict(Xm[te])
    clf = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=3, early_stopping=False, random_state=0)
    clf.fit(Xm[tr], y[tr], sample_weight=compute_sample_weight("balanced", y[tr]))
    return clf.predict(Xm[te])

def oof(name, cond, seed):
    Xm = X[name]; pred = np.empty(len(D), dtype=object)
    if cond == "A_random": sp = StratifiedKFold(5, shuffle=True, random_state=seed).split(Xm, y)
    else: sp = StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(Xm, y, grp)
    for tr, te in sp: pred[te] = fit_predict(Xm, tr, te, name)
    return pred.astype(str)

def metrics(pred):
    mf = macro_f1(y, pred, labels=classes)
    assert abs(mf - f1_score(y, pred, labels=classes, average="macro", zero_division=0)) < 1e-9  # cross-check
    return mf, balanced_accuracy_score(y, pred)

order = ["F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k3", "F4_behaviour_k10", "F4_behaviour_k30",
         "F5_trigger", "F6_behaviour_size_date_k10"]
rows, P = [], {}
for seed in SEEDS:
    for cond in ("A_random", "B_repo"):
        for name in order:
            pred = oof(name, cond, seed); P[(seed, cond, name)] = pred
            mf, ba = metrics(pred)
            rows.append(dict(protocol_sha256=PSHA, seed=seed, condition=cond, feature_set=name,
                             k=int(name.split("_k")[-1]) if "_k" in name else "", n_sessions=len(D), n_repos=int(D.repo_h.nunique()),
                             n_classes=len(classes), macro_f1=round(mf, 4), balanced_accuracy=round(ba, 4),
                             confirmatory=("P1/P2" if name in ("F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k10") and seed == PRIMARY_SEED else "exploratory")))
        print("done", seed, cond, flush=True)
pd.DataFrame(rows).to_csv(os.path.join(RES, "evaluation_results.csv"), index=False)

# ---- clustered uncertainty (primary seed), only with enough repositories ------------------
bs = []
nrep = int(D.repo_h.nunique())
def boot(label, arrays, stat):
    if nrep < G_MIN:
        bs.append(dict(quantity=label, estimate=stat(*arrays), ci_low="", ci_high="", note=f"descriptive only: {nrep} repositories < {G_MIN}")); return
    r = group_bootstrap_ci(arrays, grp, stat, seed=BSEED, n_resamples=NBOOT)
    bs.append(dict(quantity=label, estimate=round(r.estimate, 4), ci_low=round(r.ci_low, 4), ci_high=round(r.ci_high, 4),
                   note=f"{r.n_groups} repository groups, {r.n_valid} valid resamples"))
mf = lambda yy, pp: macro_f1(yy, pp, labels=classes)
pA = P[(PRIMARY_SEED, "A_random", "F4_behaviour_k10")]; pB = P[(PRIMARY_SEED, "B_repo", "F4_behaviour_k10")]
boot("P1 macro_f1 F4_k10: A_random minus B_repo", [y, pA, pB], lambda yy, a, b: mf(yy, a) - mf(yy, b))
for name in ("F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k10"):
    boot(f"P2 macro_f1 {name} (B_repo)", [y, P[(PRIMARY_SEED, 'B_repo', name)]], mf)
    boot(f"P2 macro_f1 {name} (A_random)", [y, P[(PRIMARY_SEED, 'A_random', name)]], mf)
f3 = P[(PRIMARY_SEED, "B_repo", "F3_size_date")]; f4 = pB; f0 = P[(PRIMARY_SEED, "B_repo", "F0_majority")]
boot("P2 macro_f1 F4_k10 minus F3 (B_repo)", [y, f4, f3], lambda yy, a, b: mf(yy, a) - mf(yy, b))
boot("P2 macro_f1 F3 minus F0 (B_repo)", [y, f3, f0], lambda yy, a, b: mf(yy, a) - mf(yy, b))
for nm in ("F1_size", "F2_date"):
    boot(f"exploratory: macro_f1 {nm} (A_random) minus (B_repo)", [y, P[(PRIMARY_SEED, 'A_random', nm)], P[(PRIMARY_SEED, 'B_repo', nm)]], lambda yy, a, b: mf(yy, a) - mf(yy, b))
pd.DataFrame(bs).to_csv(os.path.join(RES, "bootstrap_results.csv"), index=False)

# ---- leakage audit (descriptive; the unmasked reader is a leakage ceiling, NOT attribution) ----
aud = []
Eall = E[E.sid_h.isin(set(S.sid_h))]
lab = S.set_index("sid_h").model_label.str.lower()
for k in (10, 30):
    e = Eall[Eall.ei < k]
    dm = e.dropna(subset=["data_model"]).copy(); dm["data_model"] = dm.data_model.astype(str).str.lower()
    has_dm = set(dm.sid_h)
    mode = dm.groupby("sid_h").data_model.agg(lambda s: s.value_counts().index[0])
    agree = (mode == lab.reindex(mode.index)).mean()
    hits = e.dropna(subset=["id_hits"]).groupby("sid_h").id_hits.agg(lambda s: "|".join(s))
    own = [lab[s] in hits.get(s, "") for s in S.sid_h]
    anyfam = [len(hits.get(s, "")) > 0 for s in S.sid_h]
    pred = pd.Series(S.sid_h.map(mode).fillna("NONE").values, index=S.sid_h)
    inD = D.sid_h.values
    ceiling = macro_f1(D.model_label.str.lower().values, pred.reindex(inD).values, labels=[c.lower() for c in classes])
    aud.append(dict(k=k, sessions=len(S), share_any_data_model_field=round(len(has_dm) / len(S), 4),
                    agreement_of_modal_data_model_with_recorded_label=round(float(agree), 4),
                    share_recorded_model_string_in_entry_text=round(float(np.mean(own)), 4),
                    share_any_model_family_string_in_entry_text=round(float(np.mean(anyfam)), 4),
                    unmasked_reader_macro_f1_LEAKAGE_CEILING=round(float(ceiling), 4)))
pd.DataFrame(aud).to_csv(os.path.join(RES, "leakage_audit.csv"), index=False)

# ---- small SVG figure (no plotting dependency) ----------------------------------------------
tab = pd.DataFrame(rows); tab = tab[tab.seed == PRIMARY_SEED]
sets = ["F0_majority", "F1_size", "F2_date", "F3_size_date", "F4_behaviour_k10", "F6_behaviour_size_date_k10"]
W, H_, m = 760, 330, 50; bw = 28
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" font-family="sans-serif" font-size="11">',
       f'<text x="{m}" y="18" font-size="13" font-weight="bold">Macro-F1 by feature set and evaluation design (seed {PRIMARY_SEED}, {len(D)} sessions, {nrep} repos)</text>']
ymax = max(0.05, float(tab.macro_f1.max()) * 1.1)
for i, nm in enumerate(sets):
    x0 = m + i * 115
    for j, (cond, col) in enumerate((("A_random", "#c0392b"), ("B_repo", "#2c6fbb"))):
        v = float(tab[(tab.feature_set == nm) & (tab.condition == cond)].macro_f1.iloc[0])
        h = (H_ - 90) * v / ymax
        svg.append(f'<rect x="{x0 + j * (bw + 4)}" y="{H_ - 50 - h:.1f}" width="{bw}" height="{h:.1f}" fill="{col}"/>')
        svg.append(f'<text x="{x0 + j * (bw + 4)}" y="{H_ - 54 - h:.1f}">{v:.2f}</text>')
    svg.append(f'<text x="{x0}" y="{H_ - 30}" transform="rotate(25 {x0} {H_ - 30})">{nm.replace("_behaviour", "_behav")}</text>')
svg += [f'<rect x="{W - 190}" y="30" width="12" height="12" fill="#c0392b"/><text x="{W - 172}" y="40">random session split</text>',
        f'<rect x="{W - 190}" y="48" width="12" height="12" fill="#2c6fbb"/><text x="{W - 172}" y="58">held-out repositories</text></svg>']
open(os.path.join(RES, "figure_macro_f1.svg"), "w").write("\n".join(svg))
json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1, default=str)
print(json.dumps(summary, indent=1, default=str))
