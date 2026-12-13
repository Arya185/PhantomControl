"""Main-evaluation data preparation (frozen_protocol.md sections 2, 3, 11).
Adapted copy of the Phase R2 prep.py (pre-existing code, declared); adds aggregate full-table statistics and
the list of all sessions seen in the selected shards. Writes only hashed, text-free tables to OUT_DIR.

Usage: python prep_main.py DATA_DIR OUT_DIR
"""
import hashlib, json, os, re, sys, glob
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import pandas as pd

DATA, OUT = sys.argv[1], sys.argv[2]
SALT = open(os.path.join(OUT, ".salt")).read()  # same salt as the pilot so repository overlap can be computed; scratch only
H = lambda s: hashlib.sha256((SALT + str(s)).encode()).hexdigest()[:12]
KMAX = 30
MODEL_RE = re.compile(r"(claude[\w.\-]*|gpt[\w.\-]*|gemini[\w.\-]*|sonnet[\w.\-]*|opus[\w.\-]*|haiku[\w.\-]*|codex[\w.\-]*|\bo[13]\b)", re.I)

parts = sorted(glob.glob(os.path.join(DATA, "agent_sessions", "*.parquet")))
sess = pd.concat([pq.read_table(p, columns=["id", "session_index", "task", "model", "prompt", "event", "created_at", "completed_at"]).to_pandas() for p in parts], ignore_index=True)
sess["task_id"] = sess["task"].apply(lambda d: (d or {}).get("id"))
sess["event_type"] = sess["event"].apply(lambda d: (d or {}).get("type"))
sess["prompt_chars"] = sess["prompt"].fillna("").str.len()
sess = sess.drop(columns=["task", "event", "prompt"])
tasks = pd.concat([pq.read_table(p, columns=["id", "repository"]).to_pandas() for p in sorted(glob.glob(os.path.join(DATA, "agent_tasks", "*.parquet")))], ignore_index=True)
tasks["repo"] = tasks["repository"].apply(lambda d: (d or {}).get("full_name")); tasks = tasks.drop(columns=["repository"]).rename(columns={"id": "task_id"})

# ---- Phase R1 exclusion (same offsets as the pilot) -----------------------------------
R1_SESS = [21603, 125504, 219545, 360982, 485525, 622275]; R1_TASK = [148757, 149966, 185887, 246398, 275201, 310548]
r1_sess = pd.concat([sess.iloc[o:o + 20] for o in R1_SESS]); r1_task = pd.concat([tasks.iloc[o:o + 20] for o in R1_TASK])
r1_repos = set(r1_task["repo"]) | set(r1_sess.merge(tasks, on="task_id", how="left")["repo"].dropna())
r1_sess_ids, r1_task_ids = set(r1_sess["id"]), set(r1_task["task_id"])

# ---- full-table aggregates (reference for representativeness) -------------------------------
F = sess.merge(tasks, on="task_id", how="left")
F["missing"] = F["model"].isna() | (F["model"].astype(str).str.strip() == "")
F["model_recorded"] = F["model"].astype(str).str.strip()
F["model_label"] = F["model_recorded"].str.replace(r"^sweagent-capi:", "", regex=True).where(~F["missing"], "MISSING")
F["has_prefix"] = F["model_recorded"].str.startswith("sweagent-capi:") & ~F["missing"]
F["day"] = (pd.to_datetime(F["created_at"]) - pd.Timestamp("2025-05-11")).dt.total_seconds() / 86400.0
edges = F["day"].quantile([i / 10 for i in range(1, 10)]).tolist()
F["date_decile"] = pd.cut(F["day"], [-1e9] + edges + [1e9], labels=False)
rep = F["repo"].dropna().map(H)
rs = rep.value_counts()
full = {"rows": int(len(F)), "missing_rate": float(F["missing"].mean()), "date_decile_edges_days": edges,
        "label_dist": F["model_label"].value_counts().to_dict(),
        "label_dist_labelled": F[~F["missing"]]["model_label"].value_counts().to_dict(),
        "event_dist": F["event_type"].fillna("NA").value_counts().to_dict(),
        "prefix_share_labelled": float(F[~F["missing"]]["has_prefix"].mean()),
        "date_decile_dist": F["date_decile"].value_counts().sort_index().to_dict(),
        "date_decile_dist_labelled": F[~F["missing"]]["date_decile"].value_counts().sort_index().to_dict(),
        "missing_by_decile": F.groupby("date_decile")["missing"].mean().round(4).to_dict(),
        "missing_by_event": F.groupby(F["event_type"].fillna("NA"))["missing"].agg(["mean", "size"]).round(4).to_dict("index"),
        "repo_top1_share": float(rs.iloc[0] / rs.sum()), "repo_top5_share": float(rs.head(5).sum() / rs.sum()),
        "repo_eff_number": float(1 / ((rs / rs.sum()) ** 2).sum()), "n_repos": int(len(rs))}
json.dump(full, open(os.path.join(OUT, "full_table_aggregates.json"), "w"), indent=1, default=str)
print("full table:", full["rows"], "missing", round(full["missing_rate"], 4), "repos", full["n_repos"])

# ---- log entries of the selected shards ----------------------------------------------------
shards = sorted(os.path.join(DATA, l.strip()) for l in open(os.path.join(DATA, "shards.txt")) if l.strip())
rows, counts = [], {}
for p in shards:
    pf = pq.ParquetFile(p)
    for batch in pf.iter_batches(batch_size=4000, columns=["session", "entry_index", "data"]):
        sid = pc.struct_field(batch.column("session"), "id"); ei = batch.column("entry_index")
        for s in sid.to_pylist(): counts[s] = counts.get(s, 0) + 1
        sub = pa.table({"sid": sid, "ei": ei, "data": batch.column("data")}).filter(pc.less(ei, KMAX)).to_pylist()
        for r in sub:
            d = r["data"] or {}; ch = d.get("choices") or [{}]; c0 = ch[0] if ch else {}
            delta = c0.get("delta") or {}; msg = c0.get("message") or {}
            tcs = (delta.get("tool_calls") or []) + (msg.get("tool_calls") or [])
            names = [t.get("function_name") for t in tcs if t and t.get("function_name")]
            u = d.get("usage") or {}; pd_ = u.get("prompt_tokens_details") or {}; cd_ = u.get("completion_tokens_details") or {}
            blob = json.dumps(d, default=str)
            rows.append(dict(sid=r["sid"], ei=r["ei"], is_call=bool(d.get("choices")), role=d.get("role"), finish=c0.get("finish_reason"),
                             tools="|".join(names), ptok=u.get("prompt_tokens"), ctok=u.get("completion_tokens"),
                             rtok=cd_.get("reasoning_tokens") if cd_ else u.get("reasoning_tokens"), cached=pd_.get("cached_tokens"),
                             created=d.get("created"), data_model=d.get("model"),
                             id_hits="|".join(sorted(set(m.lower() for m in MODEL_RE.findall(blob))))))
    print("shard done", os.path.basename(p), flush=True)
ent = pd.DataFrame(rows).drop_duplicates(["sid", "ei"])
pref = ent[ent.ei < 10].groupby("sid")["ei"].nunique(); complete = set(pref[pref == 10].index)

# ---- cascade and tables ---------------------------------------------------------------------
log = {}
S0 = F[F["id"].isin(counts)].copy(); S0["entries_seen"] = S0["id"].map(counts)
log["sessions_in_selected_shards"] = len(S0)
S0["complete_prefix"] = S0["id"].isin(complete)
S0["repo_h"] = S0["repo"].map(lambda r: H(r) if isinstance(r, str) else None); S0["sid_h"] = S0["id"].map(H)
S0[["sid_h", "repo_h", "missing", "model_label", "has_prefix", "event_type", "day", "date_decile", "entries_seen", "complete_prefix"]].to_csv(os.path.join(OUT, "sessions_in_shards.csv"), index=False)
S = S0[S0.complete_prefix]; log["step1_incomplete_prefix"] = int((~S0.complete_prefix).sum()); log["after_step1"] = len(S)
log["step2_missing_label"] = int(S["missing"].sum()); S = S[~S["missing"]]
log["step3_unknown_repository"] = int(S["repo"].isna().sum()); S = S[S["repo"].notna()]
excl = S["id"].isin(r1_sess_ids) | S["task_id"].isin(r1_task_ids) | S["repo"].isin(r1_repos)
log["step4_R1"] = int(excl.sum()); S = S[~excl]
log["step5_fewer_than_10_entries"] = int((S["entries_seen"] < 10).sum()); S = S[S["entries_seen"] >= 10]
log["eligible_sessions"] = len(S); log["eligible_repositories"] = int(S["repo"].nunique())
S = S.copy()
S["prefix_value"] = S["model_recorded"].str.extract(r"^([^:]+):")[0]
S["dur_s"] = (pd.to_datetime(S["completed_at"]) - pd.to_datetime(S["created_at"])).dt.total_seconds()
S["prompt_chars"] = S["prompt_chars"]
S[["sid_h", "repo_h", "model_recorded", "model_label", "has_prefix", "prefix_value", "event_type", "session_index", "dur_s", "day", "date_decile", "prompt_chars", "entries_seen"]].to_csv(os.path.join(OUT, "sessions_eligible.csv"), index=False)
ent = ent[ent["sid"].isin(set(S["id"]))].copy(); ent["sid_h"] = ent["sid"].map(H)
ent.drop(columns=["sid"]).to_csv(os.path.join(OUT, "entries_first30.csv"), index=False)
json.dump({"cascade": log, "shards": [os.path.basename(p) for p in shards]}, open(os.path.join(OUT, "prep_summary.json"), "w"), indent=1)
print(json.dumps(log, indent=1))
