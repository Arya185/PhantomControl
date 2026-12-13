"""Phase R2 data preparation (see ../protocol.md). Reads the downloaded AgentLogs shards and writes
only derived, hashed, text-free tables to the scratch directory. Never writes message text,
tool arguments, code, account names or raw identifiers.

Usage: python prep.py DATA_DIR OUT_DIR
"""
import hashlib, json, os, re, sys, glob, secrets
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pandas as pd

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SALT_FILE = os.path.join(OUT, ".salt")  # scratch only, never copied to the repository
if not os.path.exists(SALT_FILE):
    open(SALT_FILE, "w").write(secrets.token_hex(16))
SALT = open(SALT_FILE).read()
H = lambda s: hashlib.sha256((SALT + str(s)).encode()).hexdigest()[:12]
KMAX = 30
MODEL_RE = re.compile(r"(claude[\w.\-]*|gpt[\w.\-]*|gemini[\w.\-]*|sonnet[\w.\-]*|opus[\w.\-]*|haiku[\w.\-]*|codex[\w.\-]*|\bo[13]\b)", re.I)

# ---- sessions and tasks -------------------------------------------------------------
parts = sorted(glob.glob(os.path.join(DATA, "agent_sessions", "*.parquet")))
sess = pd.concat([pq.read_table(p, columns=["id", "session_index", "task", "model", "prompt", "event", "created_at", "completed_at"]).to_pandas() for p in parts], ignore_index=True)
sess["task_id"] = sess["task"].apply(lambda d: (d or {}).get("id"))
sess["event_type"] = sess["event"].apply(lambda d: (d or {}).get("type"))
sess["prompt_chars"] = sess["prompt"].fillna("").str.len()
sess = sess.drop(columns=["task", "event", "prompt"])
tparts = sorted(glob.glob(os.path.join(DATA, "agent_tasks", "*.parquet")))
tasks = pd.concat([pq.read_table(p, columns=["id", "repository"]).to_pandas() for p in tparts], ignore_index=True)
tasks["repo"] = tasks["repository"].apply(lambda d: (d or {}).get("full_name"))
tasks = tasks.drop(columns=["repository"]).rename(columns={"id": "task_id"})
print("sessions table rows", len(sess), "tasks table rows", len(tasks))

# ---- reproduce the Phase R1 exploratory sample (offsets recorded in exploratory_observations.md) ----
R1_SESS = [21603, 125504, 219545, 360982, 485525, 622275]
R1_TASK = [148757, 149966, 185887, 246398, 275201, 310548]
r1_sess = pd.concat([sess.iloc[o:o + 20] for o in R1_SESS])
r1_task = pd.concat([tasks.iloc[o:o + 20] for o in R1_TASK])
chk = r1_sess["model"].fillna("None").value_counts().to_dict()
print("R1 reproduction check, model counts of the 120 re-derived R1 sessions:", chk)
r1_repos = set(r1_task["repo"]) | set(r1_sess.merge(tasks, on="task_id", how="left")["repo"].dropna())
r1_sess_ids = set(r1_sess["id"]); r1_task_ids = set(r1_task["task_id"])
print("R1 exclusion: sessions", len(r1_sess_ids), "tasks", len(r1_task_ids), "repositories", len(r1_repos))

# ---- log entries from the selected shards --------------------------------------------
shards = [p for p in sorted(glob.glob(os.path.join(DATA, "agent_session_logs", "*.parquet")))]
rows, counts = [], {}
for p in shards:
    pf = pq.ParquetFile(p)
    for batch in pf.iter_batches(batch_size=4000, columns=["session", "entry_index", "data"]):
        sid = pc.struct_field(batch.column("session"), "id")
        ei = batch.column("entry_index")
        for s in sid.to_pylist():
            counts[s] = counts.get(s, 0) + 1
        mask = pc.less(ei, KMAX)
        sub = pa.table({"sid": sid, "ei": ei, "data": batch.column("data")}).filter(mask).to_pylist()
        for r in sub:
            d = r["data"] or {}
            ch = (d.get("choices") or [{}])
            c0 = ch[0] if ch else {}
            delta = c0.get("delta") or {}; msg = c0.get("message") or {}
            tcs = (delta.get("tool_calls") or []) + (msg.get("tool_calls") or [])
            names = [t.get("function_name") for t in tcs if t and t.get("function_name")]
            u = d.get("usage") or {}
            pd_ = u.get("prompt_tokens_details") or {}
            cd_ = u.get("completion_tokens_details") or {}
            blob = json.dumps(d, default=str)
            rows.append(dict(
                sid=r["sid"], ei=r["ei"], is_call=bool(d.get("choices")), role=d.get("role"),
                finish=c0.get("finish_reason"), tools="|".join(names),
                ptok=u.get("prompt_tokens"), ctok=u.get("completion_tokens"),
                rtok=cd_.get("reasoning_tokens") if cd_ else u.get("reasoning_tokens"),
                cached=pd_.get("cached_tokens"), created=d.get("created"),
                data_model=d.get("model"), id_hits="|".join(sorted(set(m.lower() for m in MODEL_RE.findall(blob)))),
            ))
ent = pd.DataFrame(rows)
print("log entries kept (entry_index<%d):" % KMAX, len(ent), "sessions seen in shards:", len(counts))
ent = ent.drop_duplicates(["sid", "ei"])
# complete prefix 0..9
pref = ent[ent.ei < 10].groupby("sid")["ei"].nunique()
complete = set(pref[pref == 10].index)

# ---- eligibility cascade with counts -------------------------------------------------
log = {}
S = sess.merge(tasks, on="task_id", how="left")
S["entries_seen"] = S["id"].map(counts)
log["sessions_in_selected_shards"] = int(S["entries_seen"].notna().sum())
S = S[S["entries_seen"].notna()].copy()
S["complete_prefix"] = S["id"].isin(complete)
log["step1_missing_or_incomplete_prefix"] = int((~S["complete_prefix"]).sum())
S = S[S["complete_prefix"]]
log["after_step1_complete_prefix"] = len(S)
miss = S["model"].isna() | (S["model"].astype(str).str.strip() == "")
log["step2_missing_label"] = int(miss.sum()); S = S[~miss]
log["step3_unknown_repository"] = int(S["repo"].isna().sum()); S = S[S["repo"].notna()]
excl = S["id"].isin(r1_sess_ids) | S["task_id"].isin(r1_task_ids) | S["repo"].isin(r1_repos)
log["step4_R1_sample_or_R1_repositories"] = int(excl.sum()); S = S[~excl]
log["step5_fewer_than_10_entries"] = int((S["entries_seen"] < 10).sum()); S = S[S["entries_seen"] >= 10]
log["eligible_sessions"] = len(S); log["eligible_repositories"] = int(S["repo"].nunique())
print(json.dumps(log, indent=1))

# missing-label rate over the whole sessions table (descriptive)
whole = {"rows": int(len(sess)), "missing_model": int((sess["model"].isna() | (sess["model"].astype(str).str.strip() == "")).sum())}
S["model_recorded"] = S["model"].astype(str).str.strip()
S["has_prefix"] = S["model_recorded"].str.startswith("sweagent-capi:")
S["model_label"] = S["model_recorded"].str.replace(r"^sweagent-capi:", "", regex=True)
S["prefix_value"] = S["model_recorded"].str.extract(r"^([^:]+):")[0]
S["dur_s"] = (pd.to_datetime(S["completed_at"]) - pd.to_datetime(S["created_at"])).dt.total_seconds()
S["day"] = (pd.to_datetime(S["created_at"]) - pd.Timestamp("2025-05-11")).dt.total_seconds() / 86400.0
S["sid_h"] = S["id"].map(H); S["repo_h"] = S["repo"].map(H)
keep = S[["sid_h", "repo_h", "model_recorded", "model_label", "has_prefix", "prefix_value", "event_type", "session_index", "dur_s", "day", "prompt_chars", "entries_seen"]]
keep.to_csv(os.path.join(OUT, "sessions_eligible.csv"), index=False)
ent = ent[ent["sid"].isin(set(S["id"]))].copy(); ent["sid_h"] = ent["sid"].map(H)
ent.drop(columns=["sid"]).to_csv(os.path.join(OUT, "entries_first30.csv"), index=False)
json.dump({"cascade": log, "whole_table": whole, "shards": [os.path.basename(p) for p in shards]}, open(os.path.join(OUT, "prep_summary.json"), "w"), indent=1)
print("whole-table missing-label rate:", whole["missing_model"], "/", whole["rows"])
print("recorded label counts (eligible):", keep["model_recorded"].value_counts().to_dict())
