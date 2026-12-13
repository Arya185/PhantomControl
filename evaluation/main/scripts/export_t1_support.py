"""Exports the per-class train/test session counts of the frozen T1 time-ordered split as an aggregate artifact.
Pure counting on the derived tables used by the frozen analysis (no new analysis). Usage: python export_t1_support.py OUT_DIR(main scratch) DEST_CSV"""
import sys, numpy as np, pandas as pd
out, dest = sys.argv[1:3]
S = pd.read_csv(f"{out}/sessions_eligible.csv", keep_default_na=False)
cs = pd.read_csv(f"{out}/../res/class_support.csv"); D = S[S.model_label.isin(set(cs[cs.eligible].model_label))].reset_index(drop=True)
o = D.iloc[np.argsort(D.day.values, kind="mergesort")]; cut = int(0.7 * len(o)); tr, te = o.iloc[:cut], o.iloc[cut:]
t = pd.DataFrame({"train_sessions": tr.model_label.value_counts(), "test_sessions": te.model_label.value_counts()}).fillna(0).astype(int)
t["test_repositories"] = te.groupby("model_label").repo_h.nunique().reindex(t.index).fillna(0).astype(int)
t.index.name = "model_label"; t.sort_values("test_sessions", ascending=False).to_csv(dest)
print(t.sort_values("test_sessions", ascending=False).to_string())
