"""Aggregate figures, generated only from the frozen result artifacts (no new analysis).
Writes SVG figures and figure_values.csv (every plotted value with its source) for the audit.
Palette: Okabe-Ito (colour-vision-safe). Usage: python make_figures.py REPO_ROOT [OUTPUT_DIR]"""
import csv, json, os, sys
from decimal import Decimal, ROUND_HALF_UP
ROOT = sys.argv[1]
MAIN, PIL = os.path.join(ROOT, "evaluation/main"), os.path.join(ROOT, "evaluation/pilot")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "evaluation/figures"); os.makedirs(OUT, exist_ok=True)
BLUE, ORANGE, VERM, GREY, DARK, LIGHT = "#0072B2", "#E69F00", "#D55E00", "#9A9A9A", "#222222", "#E6E6E6"
rd = lambda p: list(csv.DictReader(open(p)))
INF = {r["analysis_id"]: r for r in rd(f"{MAIN}/inferential_results.csv")}
PERF = rd(f"{MAIN}/evaluation_results.csv"); PPERF = rd(f"{PIL}/evaluation_results.csv"); PB = {r["quantity"]: r for r in rd(f"{PIL}/bootstrap_results.csv")}
r3 = lambda x: str(Decimal(str(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
FV = []
def fv(fig, item, value, source): FV.append(dict(figure=fig, item=item, value=value, source=source))
def cell(rows, cond, fs, seed="11"): return float([r for r in rows if r["condition"] == cond and r["feature_set"] == fs and r["seed"] == seed][0]["macro_f1"])

class Svg:
    def __init__(s, w, h): s.w, s.h, s.o = w, h, [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Helvetica,Arial,sans-serif" font-size="13">', f'<rect width="{w}" height="{h}" fill="white"/>']
    def t(s, x, y, txt, size=13, anchor="start", color=DARK, bold=False, italic=False):
        txt = txt.replace("&", "&amp;")
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{" font-weight=\"bold\"" if bold else ""}{" font-style=\"italic\"" if italic else ""}>{txt}</text>')
    def line(s, x1, y1, x2, y2, c="#bbb", w=1, dash=""): s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    def rect(s, x, y, w, h, fill, stroke=None, sw=1.5): s.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0):.1f}" height="{max(h,0):.1f}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "") + "/>")
    def dot(s, x, y, c, r=5.5, hollow=False): s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{"white" if hollow else c}" stroke="{c}" stroke-width="2.2"/>')
    def save(s, name): open(os.path.join(OUT, name), "w").write("\n".join(s.o + ["</svg>"]))

def ci_row(sv, sx, y, est, lo, hi, col, hollow=False, r=5.5):
    sv.line(sx(lo), y, sx(hi), y, col, 2.4); sv.line(sx(lo), y - 4, sx(lo), y + 4, col, 2.4); sv.line(sx(hi), y - 4, sx(hi), y + 4, col, 2.4); sv.dot(sx(est), y, col, r, hollow)

# ---------------- Figure 1: replication --------------------------------------------------------------
sv = Svg(800, 320)
pA, pB = cell(PPERF, "A_random", "F4_behaviour_k10"), cell(PPERF, "B_repo", "F4_behaviour_k10")
mA, mB = cell(PERF, "A_random", "F4_behaviour_k10"), cell(PERF, "B_repo", "F4_behaviour_k10")
for it, v, src in (("pilot F4 A", pA, "pilot/evaluation_results.csv"), ("pilot F4 B", pB, "pilot/evaluation_results.csv"), ("main F4 A", mA, "main/evaluation_results.csv"), ("main F4 B", mB, "main/evaluation_results.csv")): fv(1, it, v, src)
sv.t(20, 22, "a  Macro-F1, masked first 10 log entries", 14, bold=True)
base, top = 255, 55; sc = lambda v: (base - top) * v / 0.7
for k, (lab, v, col, hollow, x) in enumerate((("random", pA, ORANGE, True, 40), ("held-out", pB, ORANGE, False, 110), ("random", mA, BLUE, True, 220), ("held-out", mB, BLUE, False, 290))):
    h = sc(v); sv.rect(x, base - h, 58, h, "white" if hollow else col, col, 2.4); sv.t(x + 29, base - h - 6, r3(v), 13, "middle"); sv.t(x + 29, base + 16, lab, 12, "middle", "#555")
sv.line(30, base, 370, base, "#888"); sv.t(98, base + 38, "Pilot (5 classes)", 13, "middle", ORANGE, True); sv.t(278, base + 38, "Main (14 classes)", 13, "middle", BLUE, True); sv.t(98, base + 56, "3,767 sessions", 12, "middle", "#555"); sv.t(278, base + 56, "22,222 sessions", 12, "middle", "#555")
sv.t(430, 22, "b  Design effect = random split − held-out repositories", 14, bold=True)
lo, hi = -0.02, 0.34; X0, X1 = 520, 770; sx = lambda v: X0 + (v - lo) / (hi - lo) * (X1 - X0)
for tk in (0, 0.1, 0.2, 0.3): sv.line(sx(tk), 50, sx(tk), 215, "#eee"); sv.t(sx(tk), 232, f"{tk:.1f}", 12, "middle", "#555")
sv.line(sx(0), 50, sx(0), 215, "#666", 1.6); sv.line(sx(0.05), 50, sx(0.05), 215, BLUE, 1.2, "4 3"); sv.t(sx(0.05) + 3, 46, "0.05 margin", 11, "start", BLUE)
pe, pl, ph = [float(PB["P1 macro_f1 F4_k10: A_random minus B_repo"][k]) for k in ("estimate", "ci_low", "ci_high")]
rows = [("Pilot, 5 classes", pe, pl, ph, ORANGE, "pilot/bootstrap_results.csv P1"), ("Main, 14 classes", float(INF["C1"]["estimate"]), float(INF["C1"]["ci_low"]), float(INF["C1"]["ci_high"]), BLUE, "main/inferential_results.csv C1"), ("Main, pilot's 5 classes", float(INF["S8"]["estimate"]), float(INF["S8"]["ci_low"]), float(INF["S8"]["ci_high"]), BLUE, "main/inferential_results.csv S8")]
for i, (lab, e, l, h, c, src) in enumerate(rows):
    y = 85 + i * 56; sv.t(X0 - 10, y + 4, lab, 12, "end"); ci_row(sv, sx, y, e, l, h, c, hollow=(i == 2)); sv.t(sx(l), y + 22, f"{r3(e)} [{r3(l)}, {r3(h)}]", 12, "start" if i < 2 else "start", "#333") if i < 2 else sv.t(sx(h) + 10, y + 4, f"{r3(e)} [{r3(l)}, {r3(h)}]", 12, "start", "#333")
    fv(1, lab + " estimate", e, src); fv(1, lab + " ci_low", l, src); fv(1, lab + " ci_high", h, src)
sv.save("fig1_replication.svg")

# ---------------- Figure 2: estimands ---------------------------------------------------------------------------------
sv = Svg(800, 400)
sv.t(20, 22, "Design effect (random split − held-out repositories) under different estimands and subsets", 14, bold=True)
groups = [("Session-weighted (main sample)", [("C1", "All 14 classes"), ("S2", "Without largest repository"), ("S8", "Pilot's 5 classes"), ("S9", "Strict class thresholds"), ("S10", "Lenient class thresholds")]),
          ("Repository-weighted or capped", [("S1", "Repository-balanced weights"), ("S3", "At most 25 sessions per repository")])]
lo, hi = -0.01, 0.17; X0, X1 = 330, 640; sx = lambda v: X0 + (v - lo) / (hi - lo) * (X1 - X0)
y = 62; rowsY = []
for gname, items in groups:
    sv.t(20, y, gname, 13, bold=True, color="#444"); y += 24
    for aid, lab in items:
        r = INF[aid]; e, l, h = float(r["estimate"]), float(r["ci_low"]), float(r["ci_high"]); col = VERM if aid in ("S1", "S3") else BLUE
        sv.t(X0 - 12, y + 4, lab, 12, "end"); ci_row(sv, sx, y, e, l, h, col); sv.t(X1 + 14, y + 4, f"{r3(e)} [{r3(l)}, {r3(h)}]", 12, "start", "#333")
        for k, v in (("estimate", e), ("ci_low", l), ("ci_high", h)): fv(2, f"{aid} {k}", v, f"main/inferential_results.csv {aid}")
        rowsY.append(y); y += 28
    y += 12
for tk in (0, 0.05, 0.1, 0.15): sv.line(sx(tk), 52, sx(tk), y - 16, "#eee"); sv.t(sx(tk), y - 2, f"{tk:.2f}", 12, "middle", "#555")
sv.line(sx(0), 52, sx(0), y - 16, "#666", 1.6)
sv.t(20, y + 26, "Intervals: repository-clustered 95% bootstrap. S2 and S7 coincide (the only repository shared with the pilot is the largest in the main sample).", 11, color="#555")
sv.t(20, y + 44, "Pilot (not drawn on this scale): 0.251 [0.105, 0.305] with 5 classes and one repository holding 27.3% of sessions.", 11, color=ORANGE)
sv.save("fig2_estimands.svg")
fv(2, "pilot design effect (annotation)", pe, "pilot/bootstrap_results.csv P1")

# ---------------- Figure 3: contextual baselines --------------------------------------------------------------------------------
sv = Svg(800, 360)
sv.t(20, 22, "Macro-F1 of contextual baselines and masked early behaviour (k = 10)", 14, bold=True)
sets = [("F0_majority", "Majority"), ("F1_size", "Session size"), ("F2_date", "Date"), ("F3_size_date", "Size + date"), ("F4_behaviour_k10", "Masked behaviour")]
lo, hi = 0.0, 0.8; X0, X1 = 170, 560; sx = lambda v: X0 + (v - lo) / (hi - lo) * (X1 - X0)
for tk in (0, 0.2, 0.4, 0.6, 0.8): sv.line(sx(tk), 40, sx(tk), 318, "#eee"); sv.t(sx(tk), 336, f"{tk:.1f}", 12, "middle", "#555")
def mrow(aid): r = INF[aid]; return float(r["estimate"]), float(r["ci_low"]), float(r["ci_high"])
for i, (fs, lab) in enumerate(sets):
    yc = 70 + i * 56; sv.t(X0 - 12, yc + 4, lab, 12.5, "end")
    if i: sv.line(20, yc - 28, X1 + 10, yc - 28, "#f3f3f3")
    specs = (("main held-out", "D_B_repo_" + fs, BLUE, False, -20), ("main random", "D_A_random_" + fs, BLUE, True, -7), ("pilot held-out", None, ORANGE, False, 7), ("pilot random", None, ORANGE, True, 20))
    for tag, rid, col, hollow, off in specs:
        if rid:
            e, l, h = mrow(rid); src = f"main/inferential_results.csv {rid}"
        else:
            cond = "B_repo" if "held-out" in tag else "A_random"; q = PB[f"P2 macro_f1 {fs} ({cond})"]; e, l, h = float(q["estimate"]), float(q["ci_low"]), float(q["ci_high"]); src = f"pilot/bootstrap_results.csv P2 {fs} ({cond})"
        ci_row(sv, sx, yc + off, e, l, h, col, hollow, 4.2)
        for k, v in (("estimate", e), ("ci_low", l), ("ci_high", h)): fv(3, f"{tag} {fs} {k}", v, src)
lx = 590
for j, (col, hollow, txt) in enumerate(((BLUE, False, "Main, held-out repositories"), (BLUE, True, "Main, random session split"), (ORANGE, False, "Pilot, held-out repositories"), (ORANGE, True, "Pilot, random session split"))):
    sv.dot(lx, 64 + j * 24, col, 5, hollow); sv.t(lx + 14, 69 + j * 24, txt, 12)
c2, c3 = INF["C2"], INF["C3"]; p3 = lambda x: str(Decimal(str(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
sv.t(lx - 8, 190, "Primary contrasts (main, held-out):", 12, bold=True)
sv.t(lx - 8, 212, f"C2 behaviour − size+date: {r3(c2['estimate'])}", 12); sv.t(lx - 8, 228, f"[{r3(c2['ci_low'])}, {r3(c2['ci_high'])}]; Holm p = {p3(c2['p_holm'])}", 12, color="#555"); sv.t(lx - 8, 244, "inconclusive", 12, color="#555", italic=True)
sv.t(lx - 8, 270, f"C3 size+date − majority: {r3(c3['estimate'])}", 12); sv.t(lx - 8, 286, f"[{r3(c3['ci_low'])}, {r3(c3['ci_high'])}]; Holm p = {c3['p_holm']}", 12, color="#555")
sv.t(20, 354, "Class sets differ (main 14, pilot 5): compare within a sample, not levels across samples.", 11, color="#555")
sv.save("fig3_contextual_baselines.svg")

# ---------------- Figure 4: label quality ------------------------------------------------------------------------------------------------
sv = Svg(800, 470)
sv.t(20, 22, "a  Label missing by date decile (full table)", 14, bold=True)
MB = rd(f"{MAIN}/label_missing_by_decile.csv")
base, hmax = 235, 170
for i, r in enumerate(MB):
    v = float(r["missing_rate"]); h = hmax * v; x = 32 + i * 33
    sv.rect(x, base - h, 26, h, BLUE); sv.t(x + 13, base - h - 5, f"{v*100:.0f}", 11, "middle"); sv.t(x + 13, base + 16, str(i + 1), 11, "middle", "#555")
    fv(4, f"missing rate decile {i+1}", v, "main/label_missing_by_decile.csv")
sv.t(14, 44, "% of sessions with no recorded model", 11, color="#555"); sv.line(26, base, 366, base, "#888"); sv.t(196, base + 36, "creation-date decile (1 = earliest)", 12, "middle", "#555")
sv.t(20, 285, "Whole table: 25.3% missing; trigger review-request: 100%.", 12, color="#444")
sv.t(20, 304, "One scaffold value recorded; 24.3% of eligible sessions bare.", 12, color="#444")
sv.t(420, 22, "b  Recorded label vs in-log model string (k = 30)", 14, bold=True)
LQ = [r for r in rd(f"{MAIN}/label_quality_by_class.csv") if r["k"] == "30"]
all_ = [r for r in LQ if r["scope"] == "all eligible"][0]; cls = sorted([r for r in LQ if r["scope"] != "all eligible"], key=lambda r: -int(r["sessions"]))
cols = (("share_consistent", BLUE, "consistent"), ("share_unnamed", "#BBBBBB", "unnamed"), ("share_conflicting", VERM, "conflicting"))
for i, r in enumerate([all_] + cls):
    y = 38 + i * 24; lab = "All eligible" if r["scope"] == "all eligible" else r["scope"]
    sv.t(548, y + 14, f"{lab} ({int(r['sessions']):,})", 11, "end"); x = 556
    for key, c, nm in cols:
        w = 220 * float(r[key]); sv.rect(x, y, w, 18, c)
        if w > 26: sv.t(x + w / 2, y + 13, f"{float(r[key])*100:.0f}", 10.5, "middle", "white" if key != "share_unnamed" else "#222")
        x += w; fv(4, f"{lab} {nm}", float(r[key]), "main/label_quality_by_class.csv k=30")
for j, (key, c, nm) in enumerate(cols): sv.rect(556 + j * 80, 440, 12, 12, c); sv.t(572 + j * 80, 451, nm, 11)
sv.save("fig4_label_quality.svg")

with open(os.path.join(OUT, "figure_values.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["figure", "item", "value", "source"]); w.writeheader(); [w.writerow(r) for r in FV]
print("figures:", sorted(os.listdir(OUT)), "values:", len(FV))
