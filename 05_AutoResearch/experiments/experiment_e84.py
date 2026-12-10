"""E84 -- is a four-way orientation class a property of the ITEM, or of the WAVE it was measured in?

Registered 2026-09-23 in RESEARCH_LOG.md, BEFORE any correlation in this file was computed.

B41 (adopted 2026-09-23) names four dimensions over which class agreement may be computed --
"across anchors, subpopulations, waves or lenses".  B38 did anchors (agreement 0.170 on E78's
53 con items); E81 did subpopulations; the WAVE dimension has never been run.  It is also the
dimension PAPER_DRAFT_v12 section 8 depends on most: every counter-moving margin in the paper
is a 2024 cross-section, and E64 already forced the drafts to DATE them.

B2 thin cell: `fin` at 22 of 93 columns used = 23.7%, the thinnest module in the country file
(file-wide 205 of 429 = 47.8%); `fin24` at 16 of 35 = 45.7% is the second clause.
"""
import glob
import os
import numpy as np
import pandas as pd
import harness

out = []
P = out.append

WAVES = [2014, 2017, 2021, 2024]
ANCHORS = ["g20_any", "account_t_d"]
FLOOR = 30
RANGE_BAR = 0.30          # median range_wave <= 0.30, registered direction SMALL
SHARE_BAR = 0.50          # cell-level pass share >= 0.50
NBOOT = 2000
RNG = np.random.default_rng(20260923)

f = harness.Findex()
dev = f.pan_dev.copy()

P("=" * 112)
P("E84 -- IS A FOUR-WAY ORIENTATION CLASS A PROPERTY OF THE ITEM, OR OF THE WAVE?")
P("The fourth dimension named by B41 and the only one never run.  pan_dev, group=='all'.")
P(f"Four independent cross-sections {WAVES}; anchors {ANCHORS} (B38, two declared).")
P("B14/B16 NOT engaged -- cross-sectional classes only, no delta and no long difference.")
P("B20 DENOMINATOR clause IS engaged: every cell uses ONE fixed common economy set, held")
P("identical across all four waves (an economy enters only if item and anchor are non-null")
P("for it in ALL FOUR waves).")
P("=" * 112)

# ------------------------------------------------------------------ FAMILY (B34, fixed to the intersection)
P("")
P("-" * 112)
P("FAMILY -- B34, fixed to the INTERSECTION (the first of B34's two permitted options)")
P("-" * 112)

# clause 1: module clause (B2 thin cell)
allcols = [c for c in dev.columns]


def module_of(c):
    if c.startswith("fin24"):
        return "fin24"
    if c.startswith("fin") and not any(c.startswith("fin" + d) for d in
                                       ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]):
        return "fin"
    return None


# `fin` module = fin-prefixed columns that are NOT part of a numbered sub-module family the
# coverage tool breaks out separately.  Reproduce coverage.py's own partition by name.
SUBMODULES = ["fin11", "fin13", "fin14", "fin17", "fin22", "fin24", "fin25", "fin31",
              "fin32", "fin34", "fin43"]


def mod(c):
    if not c.startswith("fin"):
        return None
    for s in sorted(SUBMODULES, key=len, reverse=True):
        if c.startswith(s):
            return s
    return "fin"


cand = [c for c in allcols if mod(c) in ("fin", "fin24")]
cand = [c for c in cand if not c.endswith("_s")]
P(f"   clause 1 (module, B2 thin cell): `fin` + `fin24` level columns             : {len(cand)}")

# clause 3: freshness -- appears as an item/pair/col identifier in NO committed result CSV.
# Only IDENTIFIER columns of the committed artifacts are read; never a value column.
ID_COLS = {"item", "pair", "col", "target", "level", "share", "column", "items"}
seen = set()
files = sorted(glob.glob("e*_*.csv") + glob.glob("u*_*.csv"))
for fp in files:
    try:
        head = pd.read_csv(fp, nrows=0)
    except Exception:
        continue
    for c in head.columns:
        if c.lower() in ID_COLS:
            try:
                vals = pd.read_csv(fp, usecols=[c])[c].dropna().astype(str).unique()
            except Exception:
                continue
            seen.update(vals)
P(f"   committed result artifacts scanned (identifier columns only)              : {len(files)}")
P(f"   distinct item/pair/col identifiers they mention                           : {len(seen)}")

stale = sorted([c for c in cand if c in seen])
fresh = [c for c in cand if c not in seen]
P(f"   clause 3 (freshness): excluded because a committed artifact names them     : {len(stale)}")
P("      " + (", ".join(stale) if stale else "(none)"))
P(f"   surviving clauses 1 + 3                                                    : {len(fresh)}")


# ------------------------------------------------------------------ statistics
def ucorr(x, y):
    if len(x) < 10:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def klass(rw, ru):
    def one(r):
        if pd.isna(r):
            return "na"
        if abs(r) >= 0.80:
            return "restatement"
        if r <= -0.30:
            return "counter-moving"
        if r >= 0.30:
            return "aligned"
        return "independent"
    a, b = one(rw), one(ru)
    return a if a == b else "mixed-lens"


def neff(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def fixed_set(item, anchor):
    """B20: ONE economy set, non-null on item AND anchor in ALL FOUR waves."""
    ok = None
    for y in WAVES:
        d = dev[dev["year"] == y].dropna(subset=[item, anchor, "pop_adult"])
        s = set(d["countrynewwb"])
        ok = s if ok is None else (ok & s)
    return ok or set()


def cell(item, anchor):
    econ = fixed_set(item, anchor)
    if len(econ) < FLOOR:
        return None, f"fixed common set n={len(econ)} < floor {FLOOR}"
    per = {}
    for y in WAVES:
        d = dev[(dev["year"] == y) & (dev["countrynewwb"].isin(econ))]
        d = d.dropna(subset=[item, anchor, "pop_adult"]).set_index("countrynewwb").sort_index()
        rw, n = harness.Findex.weighted_corr(d[item], d[anchor], d["pop_adult"])
        ru = ucorr(d[item].values, d[anchor].values)
        if pd.isna(rw) or pd.isna(ru):
            return None, f"wave {y} returned a nan correlation on n={n}"
        per[y] = {"r_w": float(rw), "r_u": float(ru), "n": int(n),
                  "neff": neff(d["pop_adult"].values), "klass": klass(rw, ru), "d": d}
    return {"item": item, "anchor": anchor, "econ": sorted(econ), "per": per}, None


# ------------------------------------------------------------------ clause 2 + run
P("")
P("   clause 2 (wave): the fixed common set must retain >= 30 economies across all four waves.")
cells, drops = [], []
for c in fresh:
    for a in ANCHORS:
        r, why = cell(c, a)
        if r is None:
            drops.append((c, a, why))   # B30 clause 2: reason COMPUTED per cell
            continue
        cells.append(r)
P(f"   surviving all three clauses: {len(cells)} item x anchor cells "
  f"({len(set(r['item'] for r in cells))} distinct items)")
P(f"   dropped by clause 2        : {len(drops)} cells")
if drops:
    byreason = {}
    for c, a, why in drops:
        byreason.setdefault(why.split(" n=")[0], []).append(f"{c}x{a}")
    for k, v in sorted(byreason.items()):
        P(f"      {k}: {len(v)}")

if not cells:
    P("")
    P("NO CELL SURVIVED THE FAMILY RULE.  The verdict is INCONCLUSIVE as registered.")
    txt = "\n".join(out)
    print(txt)
    open("e84_run.txt", "w").write(txt + "\n")
    raise SystemExit

# ------------------------------------------------------------------ the grid
for r in cells:
    rw = [r["per"][y]["r_w"] for y in WAVES]
    ru = [r["per"][y]["r_u"] for y in WAVES]
    r["range_w"] = max(rw) - min(rw)
    r["range_u"] = max(ru) - min(ru)
    ks = [r["per"][y]["klass"] for y in WAVES]
    r["agree"] = len(set(ks)) == 1
    r["all_mixed"] = r["agree"] and ks[0] == "mixed-lens"
    r["klasses"] = ks
    # monotone check on r_w (B16 spirit: path before span)
    d = np.diff(rw)
    r["monotone"] = bool(np.all(d >= -1e-12) or np.all(d <= 1e-12))

P("")
P("-" * 112)
P("THE GRID -- r_w and r_u per wave on the ONE fixed common set, with the four-way class")
P("-" * 112)
P(f"{'item':<22} {'anchor':<13} {'n':>3} {'neff':>5} "
  + " ".join(f"{'r_w ' + str(y):>10}" for y in WAVES)
  + f" {'range_w':>8} {'range_u':>8}  classes (2014/2017/2021/2024)")
for r in sorted(cells, key=lambda z: -z["range_w"]):
    n0 = r["per"][WAVES[0]]["n"]
    ne = np.mean([r["per"][y]["neff"] for y in WAVES])
    P(f"{r['item']:<22} {r['anchor']:<13} {n0:>3} {ne:>5.2f} "
      + " ".join(f"{r['per'][y]['r_w']:>+10.3f}" for y in WAVES)
      + f" {r['range_w']:>8.3f} {r['range_u']:>8.3f}  "
      + "/".join(k[:4] for k in r["klasses"]))

# ------------------------------------------------------------------ PRIMARY
P("")
P("=" * 112)
P("PRIMARY (B39: the term tested is the WAVE main effect, aggregating over items and anchors)")
P(f"   median range_wave <= {RANGE_BAR:.2f} on BOTH lenses (B9/B11)  AND  cell-level pass share >= {SHARE_BAR:.2f}")
P("   B33: median is the aggregator; mean, max and pass share printed beside it.")
P("=" * 112)
rw_v = np.array([r["range_w"] for r in cells])
ru_v = np.array([r["range_u"] for r in cells])
for lab, v in (("weighted", rw_v), ("unweighted", ru_v)):
    P(f"   {lab:<11} median {np.median(v):.4f}   mean {v.mean():.4f}   max {v.max():.4f}   "
      f"cells <= bar {int((v <= RANGE_BAR).sum())}/{len(v)} = {(v <= RANGE_BAR).mean():.4f}")
med_w, med_u = float(np.median(rw_v)), float(np.median(ru_v))
share_w = float((rw_v <= RANGE_BAR).mean())
share_u = float((ru_v <= RANGE_BAR).mean())
prim_pass = (med_w <= RANGE_BAR) and (med_u <= RANGE_BAR) and (share_w >= SHARE_BAR) and (share_u >= SHARE_BAR)
P("")
P(f"   PRIMARY: median range_wave {med_w:.4f} w / {med_u:.4f} u vs bar {RANGE_BAR:.2f}; "
  f"pass share {share_w:.4f} w / {share_u:.4f} u vs bar {SHARE_BAR:.2f} -> "
  f"{'PASS' if prim_pass else 'FAIL'}")

# bootstrap on the primary median (B6)
boot = []
for _ in range(NBOOT):
    idx = RNG.choice(np.arange(len(cells)), len(cells), replace=True)
    boot.append(np.median(rw_v[idx]))
boot = np.array(boot)
P(f"   B6: {NBOOT}-draw bootstrap over CELLS on the weighted median: "
  f"[{np.percentile(boot, 2.5):.4f}, {np.percentile(boot, 97.5):.4f}], "
  f"share of draws <= bar {np.mean(boot <= RANGE_BAR):.4f}")

# country bootstrap on the widest cell (B6 in the country dimension)
widest = max(cells, key=lambda z: z["range_w"])
cb = []
econ = np.array(widest["econ"])
for _ in range(NBOOT):
    pick = RNG.choice(np.arange(len(econ)), len(econ), replace=True)
    vals = []
    for y in WAVES:
        d = widest["per"][y]["d"].iloc[pick]
        r, _ = harness.Findex.weighted_corr(d[widest["item"]], d[widest["anchor"]], d["pop_adult"])
        if pd.isna(r):
            vals = []
            break
        vals.append(r)
    if vals:
        cb.append(max(vals) - min(vals))
cb = np.array(cb)
P(f"   B6 (country dimension) on the WIDEST cell {widest['item']} x {widest['anchor']}: "
  f"range_w {widest['range_w']:.4f}, 95% CI [{np.percentile(cb, 2.5):.4f}, {np.percentile(cb, 97.5):.4f}]")

# ------------------------------------------------------------------ DERIVED (B31 lossy) + B41
P("")
P("-" * 112)
P("DERIVED SUMMARY, DECLARED LOSSY UNDER B31 -- class agreement across the four waves")
P("REPORTED UNDER B41: the both-`mixed-lens` share and the rate excluding `mixed-lens`")
P("-" * 112)
agree = [r for r in cells if r["agree"]]
allmix = [r for r in agree if r["all_mixed"]]
nonmix = [r for r in cells if not any(k == "mixed-lens" for k in r["klasses"])]
nonmix_agree = [r for r in nonmix if r["agree"]]
P(f"   agree_wave  (class identical in ALL FOUR waves)          : "
  f"{len(agree)} of {len(cells)} = {len(agree)/len(cells):.4f}")
P(f"   B41 (i)  of those agreements, ALL FOUR waves `mixed-lens`: "
  f"{len(allmix)} of {len(agree)} = {(len(allmix)/len(agree) if agree else float('nan')):.4f}"
  f"   ({len(allmix)/len(cells):.4f} of all cells)")
P(f"   B41 (ii) agree_wave with `mixed-lens` cells EXCLUDED     : "
  f"{len(nonmix_agree)} of {len(nonmix)} = "
  f"{(len(nonmix_agree)/len(nonmix) if nonmix else float('nan')):.4f}")
P("   `mixed-lens` is an absorbing class: four waves that all fail lens agreement count as")
P("   agreeing though they share nothing but instability.  In E81 it was 126 of 358 agreements.")

# ------------------------------------------------------------------ SECONDARY 1 (declared peeked in part)
P("")
P("-" * 112)
P("SECONDARY 1 -- WAVE versus ANCHOR.  DECLARED PEEKED IN PART at registration (e79_grid.csv")
P("holds 2024 r_w for 284 items x 3 anchors), REPORTED AS A REFERENCE CONTRAST THAT EARNS")
P("NOTHING.  It may not carry the verdict and no status rests on it.")
P("-" * 112)
ranchor = []
for it in sorted(set(r["item"] for r in cells)):
    sel = {r["anchor"]: r for r in cells if r["item"] == it}
    if len(sel) < 2:
        continue
    for y in WAVES:
        vs = [sel[a]["per"][y]["r_w"] for a in ANCHORS if a in sel]
        ranchor.append(max(vs) - min(vs))
ranchor = np.array(ranchor)
if len(ranchor):
    P(f"   median range_anchor (2 anchors, per item per wave, {len(ranchor)} values): {np.median(ranchor):.4f}")
    P(f"   median range_wave   (4 waves,  per item per anchor, {len(rw_v)} values): {med_w:.4f}")
    P(f"   registered comparison  median range_wave < median range_anchor  -> "
      f"{'HOLDS' if med_w < np.median(ranchor) else 'DOES NOT HOLD'}   (earns nothing)")
    P("   NOTE the asymmetry of the comparison, stated because it matters: range_wave is a max-min")
    P("   over FOUR values and range_anchor over TWO, and a range grows with the number of draws.")
    P("   The contrast is therefore BIASED IN FAVOUR OF THE ANCHOR DIMENSION and against the")
    P("   registered prediction, which is the conservative direction for this leg.")
else:
    P("   no item carries both anchors; the contrast is UNAVAILABLE.")

# ------------------------------------------------------------------ SECONDARY 2 (B16 spirit)
P("")
P("-" * 112)
P("SECONDARY 2 -- PATH BEFORE SPAN.  Every cell above the bar prints its four wave levels in")
P("order, and any NON-MONOTONE path is stated.")
P("-" * 112)
over = [r for r in cells if r["range_w"] > RANGE_BAR]
if not over:
    P("   No cell exceeds the bar on the weighted lens.")
for r in sorted(over, key=lambda z: -z["range_w"]):
    path = " -> ".join(f"{r['per'][y]['r_w']:+.3f}" for y in WAVES)
    P(f"   {r['item']:<22} x {r['anchor']:<13} range {r['range_w']:.3f}   {path}   "
      f"{'monotone' if r['monotone'] else 'NON-MONOTONE'}")
P("")
P(f"   non-monotone paths among ALL {len(cells)} cells: "
  f"{sum(1 for r in cells if not r['monotone'])} "
  f"({sum(1 for r in cells if not r['monotone'])/len(cells):.4f})")

# ------------------------------------------------------------------ gates
P("")
P("-" * 112)
P("GATES")
P("-" * 112)
P(f"   G3: both anchors are registered headline variants ({', '.join(ANCHORS)}).")
P(f"   G4: every surviving cell holds >= {FLOOR} economies in ALL FOUR waves on ONE fixed set.")
ns = [r["per"][WAVES[0]]["n"] for r in cells]
nes = [np.mean([r["per"][y]["neff"] for y in WAVES]) for r in cells]
P(f"       nominal n {min(ns)}-{max(ns)} (median {int(np.median(ns))}); "
  f"Kish neff {min(nes):.2f}-{max(nes):.2f} (median {np.median(nes):.2f}).")
P("       B10: no significance language is attached to the nominal n.  pan_dev is not a child")
P("       frame, so B25 owes no parent figure.")
# G6 / B12 on the widest cells
P("   G6 / B12 on the three widest cells, economies NAMED:")
for r in sorted(cells, key=lambda z: -z["range_w"])[:3]:
    line = []
    for y in WAVES:
        d = r["per"][y]["d"]
        g = f.gate_jackknife(d[r["item"]], d[r["anchor"]], d["pop_adult"])
        line.append(f"{y}:{g['r_droptop']:+.3f}")
    best, bname = 0.0, "-"
    d24 = r["per"][2024]["d"]
    for e in d24.index:
        s = d24.drop(index=e)
        rr, _ = harness.Findex.weighted_corr(s[r["item"]], s[r["anchor"]], s["pop_adult"])
        if pd.notna(rr) and abs(rr - r["per"][2024]["r_w"]) > abs(best):
            best, bname = rr - r["per"][2024]["r_w"], e
    P(f"      {r['item']:<22} x {r['anchor']:<13} droptop5 " + " ".join(line)
      + f"   largest 2024 LOO {bname} {best:+.4f}")

# ------------------------------------------------------------------ verdict
P("")
P("=" * 112)
P("VERDICT (rule fixed at registration)")
P("=" * 112)
P(f"   PRIMARY  median range_wave <= {RANGE_BAR:.2f} both lenses : {med_w:.4f} / {med_u:.4f}   "
  f"{'PASS' if (med_w <= RANGE_BAR and med_u <= RANGE_BAR) else 'FAIL'}")
P(f"   PRIMARY  cell-level pass share >= {SHARE_BAR:.2f}          : {share_w:.4f} / {share_u:.4f}   "
  f"{'PASS' if (share_w >= SHARE_BAR and share_u >= SHARE_BAR) else 'FAIL'}")
P("")
P(f"   -> {'KEEP' if prim_pass else 'DISCARD'} as registered.")
P("   The derived class-agreement summary and its B41 companions are reported in every case and")
P("   decide nothing on their own (B31).  SECONDARY 1 earns nothing (declared peeked in part).")

rows = []
for r in cells:
    for y in WAVES:
        rows.append({"item": r["item"], "anchor": r["anchor"], "wave": y,
                     "n": r["per"][y]["n"], "neff": round(r["per"][y]["neff"], 3),
                     "r_w": r["per"][y]["r_w"], "r_u": r["per"][y]["r_u"],
                     "klass": r["per"][y]["klass"],
                     "range_w": r["range_w"], "range_u": r["range_u"],
                     "agree": r["agree"], "all_mixed": r["all_mixed"],
                     "monotone": r["monotone"]})
pd.DataFrame(rows).to_csv("e84_grid.csv", index=False)
P("")
P("Committed artifact: e84_grid.csv")

txt = "\n".join(out)
print(txt)
open("e84_run.txt", "w").write(txt + "\n")
