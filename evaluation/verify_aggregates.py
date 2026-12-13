"""Consistency checks on the included aggregate artifacts (no data access, no new analysis).
Usage (from the repository root): python evaluation/verify_aggregates.py .
Requires numpy (for src/phantomcontrol.holm_adjust)."""
import csv, hashlib, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(ROOT, "src"))
from phantomcontrol import holm_adjust
rd = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))
ok = True
def check(name, cond, detail=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name + (" :: " + detail if detail else ""))
sh = lambda p: hashlib.sha256(open(os.path.join(ROOT, p), "rb").read()).hexdigest()
main_hash = open(os.path.join(ROOT, "evaluation/main/protocol.sha256")).read().split()[0]
check("main protocol hash matches frozen_protocol.md", sh("evaluation/main/frozen_protocol.md") == main_hash, main_hash[:16])
pilot_hash = sh("evaluation/pilot/protocol.md")
check("pilot protocol hash is c1e5fa1a2c6b52c5...", pilot_hash.startswith("c1e5fa1a2c6b52c5"), pilot_hash[:16])
MP, PP = rd("evaluation/main/evaluation_results.csv"), rd("evaluation/pilot/evaluation_results.csv")
check("main result rows carry the main protocol hash", all(r["protocol_sha256"] == main_hash for r in MP), f"{len(MP)} rows")
check("pilot result rows carry the pilot protocol hash", all(r["protocol_sha256"] == pilot_hash for r in PP), f"{len(PP)} rows")
INF = rd("evaluation/main/inferential_results.csv")
for fam in ("C", "S"):
    rows = [r for r in INF if r["family"] == fam and r["feasible"] == "True" and r["p_boot"]]
    adj = holm_adjust([float(r["p_boot"]) for r in rows])
    bad = [(r["analysis_id"], r["p_holm"], round(float(a), 5)) for r, a in zip(rows, adj) if abs(float(r["p_holm"]) - float(a)) > 1e-5]
    check(f"Holm-adjusted p re-derived for family {fam}", not bad, f"{len(rows)} analyses; mismatches={bad}")
cell = lambda c, f: float([r for r in MP if r["condition"] == c and r["feature_set"] == f and r["seed"] == "11"][0]["macro_f1"])
d = {r["analysis_id"]: float(r["estimate"]) for r in INF if r["analysis_id"] in ("C1", "C2", "C3")}
for aid, exp in (("C1", cell("A_random", "F4_behaviour_k10") - cell("B_repo", "F4_behaviour_k10")), ("C2", cell("B_repo", "F4_behaviour_k10") - cell("B_repo", "F3_size_date")), ("C3", cell("B_repo", "F3_size_date") - cell("B_repo", "F0_majority"))):
    check(f"{aid} estimate equals the difference of stored macro-F1 cells (4-decimal cells, tolerance 2e-4)", abs(d[aid] - exp) < 2e-4, f"stored {d[aid]:.4f}, from cells {exp:.4f}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)
