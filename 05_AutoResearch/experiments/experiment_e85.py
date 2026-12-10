"""E85 -- is a four-way orientation class a property of the ITEM, or of the WAVE it was measured in?
The REPAIRED design.  Registered 2026-09-23 in RESEARCH_LOG.md after E84's family rule returned
EMPTY and BEFORE any correlation in this file was computed.

Two changes from E84, both declared in advance:
  1. the freshness clause moves from COLUMN grain to CELL grain -- an artifact excludes a column
     only if it carries BOTH an anchor/r_w column AND a wave column holding one of this design's
     primary waves.  Reporting-set and denominator audits name columns without computing a class.
  2. the primary moves to the THREE FRESH waves 2014/2017/2021.  e79_grid.csv holds 2024 r_w for
     284 items, so a four-wave range is partly peeked; 2024 is printed as a REFERENCE that earns
     nothing and enters no statistic (SECONDARY 3).
"""
import glob
import numpy as np
import pandas as pd
import harness

out = []
P = out.append

PRIMARY_WAVES = [2014, 2017, 2021]
REF_WAVE = 2024
ALL_WAVES = PRIMARY_WAVES + [REF_WAVE]
ANCHORS = ["g20_any", "account_t_d"]
FLOOR = 30
RANGE_BAR = 0.30
SHARE_BAR = 0.50
NBOOT = 2000
RNG = np.random.default_rng(20260923)

f = harness.Findex()
dev = f.pan_dev.copy()

P("=" * 116)
P("E85 -- IS A FOUR-WAY ORIENTATION CLASS A PROPERTY OF THE ITEM, OR OF THE WAVE?  (repaired design)")
P("B41's fourth dimension and the only one never run.  pan_dev, group=='all'.")
P(f"PRIMARY waves {PRIMARY_WAVES} (all fresh).  {REF_WAVE} printed as a PEEKED REFERENCE that earns nothing.")
P(f"Anchors {ANCHORS} (B38, two declared; both present in all four waves).")
P("B14/B16 NOT engaged -- cross-sectional classes only, no delta, no long difference.")
P("B20 DENOMINATOR clause IS engaged: ONE fixed common economy set per cell, held identical across")
P("the three primary waves AND 2024, so the reference row is comparable to the rows it sits beside.")
P("=" * 116)

# ------------------------------------------------------------------ FAMILY (B34)
P("")
P("-" * 116)
P("FAMILY -- B34, fixed to the INTERSECTION")
P("-" * 116)
SUBMODULES = ["fin11", "fin13", "fin14", "fin17", "fin22", "fin24", "fin25", "fin31",
              "fin32", "fin34", "fin43"]


def mod(c):
    if not c.startswith("fin"):
        return None
    for s in sorted(SUBMODULES, key=len, reverse=True):
        if c.startswith(s):
            return s
    return "fin"


cand = [c for c in dev.columns if mod(c) in ("fin", "fin24") and not c.endswith("_s")]
P(f"   clause 1 (module, B2 thin cell): `fin` + `fin24` level columns          : {len(cand)}")
P("      `fin` 22 of 93 columns used = 23.7%, the thinnest module in the country file")
P("      (file-wide 205 of 429 = 47.8%); `fin24` 16 of 35 = 45.7%.")

# clause 3, REPAIRED: cell grain.  An artifact excludes only if it carries BOTH an anchor/r_w
# column AND a wave column holding one of the PRIMARY waves.  Identifier columns only are read.
ID_COLS = {"item", "pair", "col", "target", "level", "share", "column"}
ANCHOR_COLS = {"anchor", "r_w", "rw", "r_lev_w", "r_w_"}
WAVE_COLS = {"wave", "year", "win", "window"}
files = sorted(glob.glob("e*_*.csv") + glob.glob("u*_*.csv"))
excluders, scanned = [], 0
seen = set()
for fp in files:
    try:
        head = pd.read_csv(fp, nrows=0)
    except Exception:
        continue
    scanned += 1
    cols = {c.lower() for c in head.columns}
    has_anchor = bool(cols & ANCHOR_COLS) or any(c.startswith("r_") and c.endswith("_w") for c in cols)
    wcol = next((c for c in head.columns if c.lower() in WAVE_COLS), None)
    if not (has_anchor and wcol):
        continue
    try:
        wv = pd.read_csv(fp, usecols=[wcol])[wcol].astype(str)
    except Exception:
        continue
    if not any(wv.str.contains(str(y)).any() for y in PRIMARY_WAVES):
        continue
    idc = [c for c in head.columns if c.lower() in ID_COLS]
    if not idc:
        continue
    got = set()
    for c in idc:
        try:
            got.update(pd.read_csv(fp, usecols=[c])[c].dropna().astype(str).unique())
        except Exception:
            pass
    excluders.append((fp, len(got)))
    seen |= got
P(f"   committed artifacts scanned (identifier columns only)                   : {scanned}")
P(f"   of those, EXCLUDERS (carry an anchor/r_w column AND a primary-wave column):")
for fp, k in excluders:
    P(f"      {fp:<34} names {k} identifiers")
if not excluders:
    P("      (none)")
P(f"   distinct identifiers the excluders name                                 : {len(seen)}")
stale = sorted([c for c in cand if c in seen])
fresh = [c for c in cand if c not in seen]
P(f"   clause 3 (freshness, CELL grain): excluded                              : {len(stale)}")
P("      " + (", ".join(stale) if stale else "(none)"))
P(f"   surviving clauses 1 + 3                                                 : {len(fresh)}")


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


def cell(item, anchor):
    """B20: ONE economy set, non-null on item AND anchor in ALL FOUR waves (2024 included so the
    reference row sits on the same set)."""
    ok = None
    for y in ALL_WAVES:
        d = dev[dev["year"] == y].dropna(subset=[item, anchor, "pop_adult"])
        s = set(d["countrynewwb"])
        ok = s if ok is None else (ok & s)
    ok = ok or set()
    if len(ok) < FLOOR:
        return None, f"fixed common set n={len(ok)} < floor {FLOOR}"
    per = {}
    for y in ALL_WAVES:
        d = dev[(dev["year"] == y) & (dev["countrynewwb"].isin(ok))]
        d = d.dropna(subset=[item, anchor, "pop_adult"]).set_index("countrynewwb").sort_index()
        rw, n = harness.Findex.weighted_corr(d[item], d[anchor], d["pop_adult"])
        ru = ucorr(d[item].values, d[anchor].values)
        if pd.isna(rw) or pd.isna(ru):
            return None, f"wave {y} returned a nan correlation on n={n}"
        per[y] = {"r_w": float(rw), "r_u": float(ru), "n": int(n),
                  "neff": neff(d["pop_adult"].values), "klass": klass(rw, ru), "d": d}
    return {"item": item, "anchor": anchor, "econ": sorted(ok), "per": per}, None


P("")
P(f"   clause 2 (wave): the fixed common set must retain >= {FLOOR} economies in all four waves.")
cells, drops = [], []
for c in fresh:
    for a in ANCHORS:
        r, why = cell(c, a)
        if r is None:
            drops.append((c, a, why))     # B30 clause 2: reason COMPUTED per cell
            continue
        cells.append(r)
P(f"   SURVIVING ALL THREE CLAUSES: {len(cells)} item x anchor cells "
  f"({len(set(r['item'] for r in cells))} distinct items)")
P(f"   dropped by clause 2        : {len(drops)} cells")
if drops:
    small = [d for d in drops if "fixed common set" in d[2]]
    P(f"      fixed common set below the {FLOOR}-economy floor: {len(small)}")
    P(f"      nan correlation in some wave                  : {len(drops)-len(small)}")

if not cells:
    P("")
    P("NO CELL SURVIVED.  INCONCLUSIVE as registered.")
    txt = "\n".join(out)
    print(txt)
    open("e85_run.txt", "w").write(txt + "\n")
    raise SystemExit

for r in cells:
    rw = [r["per"][y]["r_w"] for y in PRIMARY_WAVES]
    ru = [r["per"][y]["r_u"] for y in PRIMARY_WAVES]
    r["range_w"] = max(rw) - min(rw)
    r["range_u"] = max(ru) - min(ru)
    ks = [r["per"][y]["klass"] for y in PRIMARY_WAVES]
    r["klasses"] = ks
    r["agree"] = len(set(ks)) == 1
    r["all_mixed"] = r["agree"] and ks[0] == "mixed-lens"
    d = np.diff(rw)
    r["monotone"] = bool(np.all(d >= -1e-12) or np.all(d <= 1e-12))

# ------------------------------------------------------------------ grid
P("")
P("-" * 116)
P("THE GRID -- r_w per wave on the ONE fixed common set.  2024 is a PEEKED REFERENCE (SECONDARY 3).")
P("-" * 116)
P(f"{'item':<20} {'anchor':<13} {'n':>3} {'neff':>5} "
  + " ".join(f"{'r_w ' + str(y):>10}" for y in PRIMARY_WAVES)
  + f" {'range_w':>8} {'range_u':>8} | {'[2024]':>9}  classes 14/17/21 | [24]")
for r in sorted(cells, key=lambda z: -z["range_w"]):
    n0 = r["per"][PRIMARY_WAVES[0]]["n"]
    ne = np.mean([r["per"][y]["neff"] for y in PRIMARY_WAVES])
    P(f"{r['item']:<20} {r['anchor']:<13} {n0:>3} {ne:>5.2f} "
      + " ".join(f"{r['per'][y]['r_w']:>+10.3f}" for y in PRIMARY_WAVES)
      + f" {r['range_w']:>8.3f} {r['range_u']:>8.3f} | {r['per'][REF_WAVE]['r_w']:>+9.3f}  "
      + "/".join(k[:4] for k in r["klasses"]) + f" | [{r['per'][REF_WAVE]['klass'][:4]}]")

# ------------------------------------------------------------------ PRIMARY
P("")
P("=" * 116)
P("PRIMARY (B39: the term tested is the WAVE main effect, aggregating over items and anchors)")
P(f"   median range_wave over {PRIMARY_WAVES} <= {RANGE_BAR:.2f} on BOTH lenses")
P(f"   AND cell-level pass share >= {SHARE_BAR:.2f} on BOTH lenses.   B33: median is the aggregator.")
P("=" * 116)
rw_v = np.array([r["range_w"] for r in cells])
ru_v = np.array([r["range_u"] for r in cells])
for lab, v in (("weighted", rw_v), ("unweighted", ru_v)):
    P(f"   {lab:<11} median {np.median(v):.4f}   mean {v.mean():.4f}   max {v.max():.4f}   "
      f"cells <= bar {int((v <= RANGE_BAR).sum())}/{len(v)} = {(v <= RANGE_BAR).mean():.4f}")
med_w, med_u = float(np.median(rw_v)), float(np.median(ru_v))
share_w, share_u = float((rw_v <= RANGE_BAR).mean()), float((ru_v <= RANGE_BAR).mean())
med_ok = med_w <= RANGE_BAR and med_u <= RANGE_BAR
sh_ok = share_w >= SHARE_BAR and share_u >= SHARE_BAR
prim_pass = med_ok and sh_ok
P("")
P(f"   PRIMARY: median {med_w:.4f} / {med_u:.4f} vs {RANGE_BAR:.2f} -> {'PASS' if med_ok else 'FAIL'};"
  f"  pass share {share_w:.4f} / {share_u:.4f} vs {SHARE_BAR:.2f} -> {'PASS' if sh_ok else 'FAIL'}")

boot = np.array([np.median(rw_v[RNG.choice(np.arange(len(cells)), len(cells), replace=True)])
                 for _ in range(NBOOT)])
P(f"   B6 (cell dimension): {NBOOT}-draw bootstrap on the weighted median "
  f"[{np.percentile(boot, 2.5):.4f}, {np.percentile(boot, 97.5):.4f}], "
  f"share of draws <= bar {np.mean(boot <= RANGE_BAR):.4f}")

widest = max(cells, key=lambda z: z["range_w"])
cb = []
econ = np.array(widest["econ"])
for _ in range(NBOOT):
    pick = RNG.choice(np.arange(len(econ)), len(econ), replace=True)
    vals = []
    for y in PRIMARY_WAVES:
        d = widest["per"][y]["d"].iloc[pick]
        rr, _ = harness.Findex.weighted_corr(d[widest["item"]], d[widest["anchor"]], d["pop_adult"])
        if pd.isna(rr):
            vals = []
            break
        vals.append(rr)
    if vals:
        cb.append(max(vals) - min(vals))
cb = np.array(cb)
P(f"   B6 (country dimension) on the WIDEST cell {widest['item']} x {widest['anchor']}: "
  f"range_w {widest['range_w']:.4f}, 95% CI [{np.percentile(cb, 2.5):.4f}, {np.percentile(cb, 97.5):.4f}]")

# ------------------------------------------------------------------ DERIVED + B41
P("")
P("-" * 116)
P("DERIVED SUMMARY, DECLARED LOSSY UNDER B31 -- class agreement across the three fresh waves")
P("REPORTED UNDER B41: the all-`mixed-lens` share and the rate excluding `mixed-lens`")
P("-" * 116)
agree = [r for r in cells if r["agree"]]
allmix = [r for r in agree if r["all_mixed"]]
nonmix = [r for r in cells if not any(k == "mixed-lens" for k in r["klasses"])]
nonmix_agree = [r for r in nonmix if r["agree"]]
P(f"   agree_wave (class identical in all three fresh waves)     : "
  f"{len(agree)} of {len(cells)} = {len(agree)/len(cells):.4f}")
P(f"   B41 (i)  of those agreements, ALL THREE waves `mixed-lens`: "
  f"{len(allmix)} of {len(agree)} = {(len(allmix)/len(agree) if agree else float('nan')):.4f}"
  f"   ({len(allmix)/len(cells):.4f} of all cells)")
P(f"   B41 (ii) agree_wave with `mixed-lens` cells EXCLUDED      : "
  f"{len(nonmix_agree)} of {len(nonmix)} = "
  f"{(len(nonmix_agree)/len(nonmix) if nonmix else float('nan')):.4f}")
P("   `mixed-lens` is an ABSORBING class: waves that all fail lens agreement count as agreeing")
P("   though they share nothing but instability.  In E81 it was 126 of 358 agreements.")
from collections import Counter
cnt = Counter(tuple(r["klasses"]) for r in cells)
P("")
P("   the class paths themselves, most common first (B16's spirit applied to classes):")
for k, v in cnt.most_common(12):
    P(f"      {v:>3}  " + " -> ".join(k))

# ------------------------------------------------------------------ SECONDARY 1
P("")
P("-" * 116)
P("SECONDARY 1 -- WAVE versus ANCHOR.  REPORTED AND EARNING NOTHING (declared at registration).")
P("-" * 116)
ranch = []
for it in sorted(set(r["item"] for r in cells)):
    sel = {r["anchor"]: r for r in cells if r["item"] == it}
    if len(sel) < 2:
        continue
    for y in PRIMARY_WAVES:
        vs = [sel[a]["per"][y]["r_w"] for a in ANCHORS]
        ranch.append(max(vs) - min(vs))
ranch = np.array(ranch)
if len(ranch):
    P(f"   median range_anchor (2 anchors, per item per wave, n={len(ranch)}) : {np.median(ranch):.4f}")
    P(f"   median range_wave   (3 waves,  per item per anchor, n={len(rw_v)}) : {med_w:.4f}")
    P(f"   registered comparison  median range_wave < median range_anchor -> "
      f"{'HOLDS' if med_w < np.median(ranch) else 'DOES NOT HOLD'}   (earns nothing)")
    P("   The comparison is ARITHMETICALLY BIASED TOWARD THE ANCHOR DIMENSION -- a max-min over three")
    P("   draws exceeds one over two in expectation -- so it is biased AGAINST the registered")
    P("   direction, which is the conservative side for a leg that earns nothing anyway.")
else:
    P("   no item carries both anchors; UNAVAILABLE.")

# ------------------------------------------------------------------ SECONDARY 2
P("")
P("-" * 116)
P("SECONDARY 2 -- PATH BEFORE SPAN.  Cells above the bar print their wave levels in order.")
P("-" * 116)
over = sorted([r for r in cells if r["range_w"] > RANGE_BAR], key=lambda z: -z["range_w"])
if not over:
    P("   No cell exceeds the bar on the weighted lens.")
for r in over[:25]:
    path = " -> ".join(f"{r['per'][y]['r_w']:+.3f}" for y in PRIMARY_WAVES)
    P(f"   {r['item']:<20} x {r['anchor']:<13} range {r['range_w']:.3f}   {path}   "
      f"{'monotone' if r['monotone'] else 'NON-MONOTONE'}")
if len(over) > 25:
    P(f"   ... and {len(over)-25} more above the bar")
nm = sum(1 for r in cells if not r["monotone"])
P("")
P(f"   non-monotone paths among ALL {len(cells)} cells: {nm} ({nm/len(cells):.4f})")
nm_over = sum(1 for r in over if not r["monotone"])
P(f"   non-monotone among the {len(over)} cells ABOVE the bar: {nm_over}"
  f" ({(nm_over/len(over) if over else float('nan')):.4f})")

# ------------------------------------------------------------------ SECONDARY 3
P("")
P("-" * 116)
P("SECONDARY 3 -- THE 2024 REFERENCE ROW.  PEEKED (e79_grid.csv); earns nothing, enters no statistic.")
P("-" * 116)
chg = [r for r in cells if r["per"][2021]["klass"] != r["per"][REF_WAVE]["klass"]]
P(f"   cells whose class CHANGES between 2021 and 2024: {len(chg)} of {len(cells)} = "
  f"{len(chg)/len(cells):.4f}")
r24 = np.array([abs(r["per"][REF_WAVE]["r_w"] - r["per"][2021]["r_w"]) for r in cells])
P(f"   |r_w(2024) - r_w(2021)|: median {np.median(r24):.4f}, mean {r24.mean():.4f}, max {r24.max():.4f}")
P("   For comparison, the same statistic inside the primary window (|r_w(2021) - r_w(2017)|):")
r21 = np.array([abs(r["per"][2021]["r_w"] - r["per"][2017]["r_w"]) for r in cells])
P(f"      median {np.median(r21):.4f}, mean {r21.mean():.4f}, max {r21.max():.4f}")

# ------------------------------------------------------------------ gates
P("")
P("-" * 116)
P("GATES")
P("-" * 116)
ns = [r["per"][PRIMARY_WAVES[0]]["n"] for r in cells]
nes = [np.mean([r["per"][y]["neff"] for y in PRIMARY_WAVES]) for r in cells]
P(f"   G3: both anchors are registered headline variants ({', '.join(ANCHORS)}).")
P(f"   G4: every cell holds >= {FLOOR} economies in all four waves on ONE fixed set. "
  f"nominal n {min(ns)}-{max(ns)} (median {int(np.median(ns))});")
P(f"       Kish neff {min(nes):.2f}-{max(nes):.2f} (median {np.median(nes):.2f}).  B10: no significance")
P("       language attaches to the nominal n.  pan_dev is not a child frame, so B25 owes no parent.")
P("   G6 / B12 on the three widest cells, economies NAMED:")
for r in over[:3] if over else sorted(cells, key=lambda z: -z["range_w"])[:3]:
    line = []
    for y in PRIMARY_WAVES:
        d = r["per"][y]["d"]
        g = f.gate_jackknife(d[r["item"]], d[r["anchor"]], d["pop_adult"])
        line.append(f"{y}:{g['r_droptop']:+.3f}")
    best, bname = 0.0, "-"
    d21 = r["per"][2021]["d"]
    for e in d21.index:
        s = d21.drop(index=e)
        rr, _ = harness.Findex.weighted_corr(s[r["item"]], s[r["anchor"]], s["pop_adult"])
        if pd.notna(rr) and abs(rr - r["per"][2021]["r_w"]) > abs(best):
            best, bname = rr - r["per"][2021]["r_w"], e
    P(f"      {r['item']:<20} x {r['anchor']:<13} droptop5 " + " ".join(line)
      + f"   largest 2021 LOO {bname} {best:+.4f}")

# ------------------------------------------------------------------ verdict
P("")
P("=" * 116)
P("VERDICT (rule fixed at registration)")
P("=" * 116)
P(f"   PRIMARY median range_wave <= {RANGE_BAR:.2f} both lenses : {med_w:.4f} / {med_u:.4f}   "
  f"{'PASS' if med_ok else 'FAIL'}")
P(f"   PRIMARY cell-level pass share >= {SHARE_BAR:.2f}          : {share_w:.4f} / {share_u:.4f}   "
  f"{'PASS' if sh_ok else 'FAIL'}")
P("")
P(f"   -> {'KEEP' if prim_pass else 'DISCARD'} as registered.")
P("   The derived class-agreement summary and its B41 companions decide nothing on their own (B31).")
P("   SECONDARY 1 and SECONDARY 3 earn nothing, as declared at registration.")

rows = []
for r in cells:
    for y in ALL_WAVES:
        rows.append({"item": r["item"], "anchor": r["anchor"], "wave": y,
                     "peeked": y == REF_WAVE,
                     "n": r["per"][y]["n"], "neff": round(r["per"][y]["neff"], 3),
                     "r_w": r["per"][y]["r_w"], "r_u": r["per"][y]["r_u"],
                     "klass": r["per"][y]["klass"],
                     "range_w": r["range_w"], "range_u": r["range_u"],
                     "agree": r["agree"], "all_mixed": r["all_mixed"],
                     "monotone": r["monotone"]})
pd.DataFrame(rows).to_csv("e85_grid.csv", index=False)
P("")
P("Committed artifact: e85_grid.csv")

txt = "\n".join(out)
print(txt)
open("e85_run.txt", "w").write(txt + "\n")
