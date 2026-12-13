"""EXPLORATORY descriptive audits added after the frozen analysis (not in protocol.md; declared as exploratory).
Aggregates only. Usage: python audit_extra.py OUT_DIR RESULT_DIR"""
import os, sys
import pandas as pd
OUT, RES = sys.argv[1], sys.argv[2]
S = pd.read_csv(os.path.join(OUT, "sessions_eligible.csv"))
E = pd.read_csv(os.path.join(OUT, "entries_first30.csv"))
classes = ["claude-opus-4.6", "claude-sonnet-4.5", "claude-sonnet-4.6", "gpt-5.3-codex", "gpt-5.4"]
D = S[S.model_label.isin(classes)]
# (1) recorded model label vs in-log model identifier (first 30 entries), model-name strings only
e = E[(E.ei < 30) & E.data_model.notna()].copy(); e["data_model"] = e.data_model.astype(str).str.lower()
modal = e.groupby("sid_h").data_model.agg(lambda s: s.value_counts().index[0])
nuniq = e.groupby("sid_h").data_model.nunique()
S2 = S.set_index("sid_h"); S2["modal_in_log"] = modal; S2["n_distinct_in_log"] = nuniq
rows = []
for c in classes:
    d = S2[S2.model_label == c]
    vc = d.modal_in_log.fillna("(none in first 30 entries)").value_counts()
    rows.append(dict(recorded_label=c, sessions=len(d), share_modal_equals_label=round(float((d.modal_in_log == c).mean()), 4),
                     share_no_model_field=round(float(d.modal_in_log.isna().mean()), 4),
                     share_more_than_one_distinct_in_log=round(float((d.n_distinct_in_log > 1).mean()), 4),
                     top_modal_values="; ".join(f"{k}:{v}" for k, v in vc.head(4).items())))
pd.DataFrame(rows).to_csv(os.path.join(RES, "exploratory_label_vs_log_identifier.csv"), index=False)
# (2) date range per class (days since 2025-05-11) and trigger mix
g = D.groupby("model_label").day.describe(percentiles=[.1, .5, .9])[["count", "10%", "50%", "90%"]].round(1)
g.to_csv(os.path.join(RES, "exploratory_class_date_ranges.csv"))
# (3) share of eligible sessions per label by prefix presence
D.groupby("model_label").has_prefix.mean().round(3).to_csv(os.path.join(RES, "exploratory_prefix_share_by_class.csv"))
print(pd.read_csv(os.path.join(RES, "exploratory_label_vs_log_identifier.csv")).to_string())
print(g.to_string())
print(D.groupby("model_label").has_prefix.mean().round(3).to_string())

# (4) EXPLORATORY normalised identifier audit: the frozen audit used exact lowercase equality, which misses format variants
import re, numpy as np
from phantomcontrol import macro_f1
norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
out = []
for k in (10, 30):
    ek = E[(E.ei < k) & E.data_model.notna()].copy()
    ek["n"] = ek.data_model.map(norm)
    ek = ek[ek.n != "unknown"]
    m = ek.groupby("sid_h").n.agg(lambda s: s.value_counts().index[0])
    lab = S.set_index("sid_h").model_label.map(norm)
    hit = pd.Series({s: (m[s] == lab[s]) or m[s].startswith(lab[s]) for s in m.index})
    cov = len(m) / len(S)
    pred = S.sid_h.map(m).fillna("NONE")
    exact_pred = [(lab[s] if (s in m.index and ((m[s] == lab[s]) or m[s].startswith(lab[s]))) else (m[s] if s in m.index else "NONE")) for s in S.sid_h]
    Dn = S[S.model_label.isin(classes)]
    y = Dn.model_label.map(norm).values
    p = pd.Series(exact_pred, index=S.sid_h).reindex(Dn.sid_h).values
    out.append(dict(k=k, share_sessions_with_named_in_log_model=round(cov, 4), share_named_equals_or_extends_recorded=round(float(hit.mean()), 4),
                    normalised_unmasked_reader_macro_f1_LEAKAGE_CEILING=round(float(macro_f1(y, p, labels=[norm(c) for c in classes])), 4)))
pd.DataFrame(out).to_csv(os.path.join(RES, "exploratory_normalised_identifier_audit.csv"), index=False)
print(pd.DataFrame(out).to_string())
