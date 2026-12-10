"""E78 -- the four-way orientation screen on the con1-con29 block, run on THREE anchors.

Registered 2026-09-17, BEFORE any anchor correlation was computed (E78x is forbidden
from computing one).

PRIMARY   : does the last untouched block contain a FIFTH counter-moving margin?
            keep iff >=1 item is `counter-moving` on BOTH lenses against >=1 anchor
            and is not a `restatement` of any anchor.
            REGISTERED PREDICTION (B15): FAIL.
SECONDARY : is a four-way CLASS anchor-invariant?  share of items testable against all
            three anchors whose class is identical under all three.  Bar >= 60%.
            REGISTERED PREDICTION (B15): PASS.
Frame     : pan_dev, group=='all', 2024 only.  Per-item B20 fixed common set (item +
            all three anchors present), G4 floor 30.  B14/B16/B20-path not engaged --
            E78x established the block reports in 0 of 54 columns before 2024.
"""
import re

import numpy as np
import pandas as pd

import harness

ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
FLOOR = 30
NBOOT = 2000
rng = np.random.default_rng(20260917)

out = []
P = out.append

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
raw = f.raw
allcon = [c for c in raw.columns if re.match(r"^con\d", c)]
levels = [c for c in allcon
          if not c.endswith("_s") and not re.match(r"^con3[012]", c)]


def klass(rw, ru):
    """Four-way screen, Documentation obligation 2 (2026-08-15c). Both lenses must agree."""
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


P("=" * 104)
P("E78 -- four-way orientation screen on the con1-con29 block against THREE anchors")
P(f"{len(levels)} level columns; anchors {ANCHORS}; pan_dev 2024; G4 floor {FLOOR} economies")
P("=" * 104)

rows = []
for c in levels:
    sub0 = dev.dropna(subset=[c] + ANCHORS + ["pop_adult"])
    n = len(sub0)
    for a in ANCHORS:
        if n < FLOOR:
            rows.append({"item": c, "anchor": a, "n": n, "testable": False,
                         "r_w": np.nan, "r_u": np.nan, "klass": "untestable"})
            continue
        rw, _ = harness.Findex.weighted_corr(sub0[c], sub0[a], sub0["pop_adult"])
        ru = float(np.corrcoef(sub0[c], sub0[a])[0, 1])
        rows.append({"item": c, "anchor": a, "n": n, "testable": True,
                     "r_w": rw, "r_u": ru, "klass": klass(rw, ru)})
df = pd.DataFrame(rows)
df.to_csv("e78_screen.csv", index=False)

# ------------------------------------------------------------------ PRIMARY
P("")
P("-" * 104)
P("PRIMARY -- the four-way class of every item against every anchor")
P("-" * 104)
P(f"{'item':<10} " + " ".join(f"{a:>34}" for a in ANCHORS))
P(f"{'':<10} " + " ".join(f"{'r_w':>9}{'r_u':>9} {'class':>14}" for _ in ANCHORS))
for c in levels:
    line = f"{c:<10} "
    for a in ANCHORS:
        r = df[(df["item"] == c) & (df["anchor"] == a)].iloc[0]
        if not r["testable"]:
            line += f"{'--':>9}{'--':>9} {'untestable':>14} "
        else:
            line += f"{r['r_w']:>9.3f}{r['r_u']:>9.3f} {r['klass']:>14} "
    P(line)

t = df[df["testable"]]
P("")
P(f"Tested cells: {len(t)} of {len(df)} item x anchor cells "
  f"({df['item'][~df['testable']].nunique()} items untestable at the G4 floor -- reported as "
  f"UNTESTABLE, never as failures, B23).")
P("")
P("Class counts by anchor:")
P(f"{'anchor':<16} " + " ".join(f"{k:>16}" for k in
                                ["restatement", "aligned", "independent", "counter-moving",
                                 "mixed-lens"]))
for a in ANCHORS:
    s = t[t["anchor"] == a]["klass"].value_counts()
    P(f"{a:<16} " + " ".join(f"{int(s.get(k, 0)):>16}" for k in
                             ["restatement", "aligned", "independent", "counter-moving",
                              "mixed-lens"]))

# B33 -- the primary is a COUNT; print the magnitude companions beside it
P("")
P("B33 -- the aggregator is a COUNT over items; magnitude companions printed beside it:")
P(f"{'anchor':<16} {'mean r_w':>9} {'mean r_u':>9} {'min r_w':>9} {'min r_u':>9} "
  f"{'max r_w':>9} {'max r_u':>9} {'share r_w<=-.30':>16}")
for a in ANCHORS:
    s = t[t["anchor"] == a]
    P(f"{a:<16} {s['r_w'].mean():>9.3f} {s['r_u'].mean():>9.3f} {s['r_w'].min():>9.3f} "
      f"{s['r_u'].min():>9.3f} {s['r_w'].max():>9.3f} {s['r_u'].max():>9.3f} "
      f"{(s['r_w'] <= -0.30).mean():>16.3f}")

cm = t[t["klass"] == "counter-moving"]
restate_items = set(t[t["klass"] == "restatement"]["item"])
cm_ok = cm[~cm["item"].isin(restate_items)]
P("")
P(f"COUNTER-MOVING cells on BOTH lenses: {len(cm)}   "
  f"(after excluding items that are a `restatement` of ANY anchor: {len(cm_ok)})")
P(f"Distinct items meeting the keep condition: {cm_ok['item'].nunique()}")
primary_pass = cm_ok["item"].nunique() >= 1

# ------------------------------------------------------------------ B6 inference on any survivor
if primary_pass:
    P("")
    P("-" * 104)
    P("B6 / G6 / B12 / BH inference layer on every cell meeting the keep condition")
    P("-" * 104)
    P(f"{'item':<10} {'anchor':<14} {'n':>4} {'neff':>6} {'r_w':>8} {'r_u':>8} "
      f"{'boot_lo':>8} {'boot_hi':>8} {'p_boot':>7} {'droptop5':>9} {'E4ret':>7} "
      f"{'largest LOO':>22}")
    pvals = []
    for _, r in cm_ok.iterrows():
        c, a = r["item"], r["anchor"]
        sub = dev.dropna(subset=[c, a, "pop_adult"]).set_index("countrynewwb")
        w = sub["pop_adult"]
        neff = float(w.sum() ** 2 / (w ** 2).sum())
        boots = []
        idx = np.arange(len(sub))
        for _ in range(NBOOT):
            pick = rng.choice(idx, size=len(idx), replace=True)
            rb, _n = harness.Findex.weighted_corr(
                sub[c].iloc[pick].reset_index(drop=True),
                sub[a].iloc[pick].reset_index(drop=True),
                w.iloc[pick].reset_index(drop=True))
            if pd.notna(rb):
                boots.append(rb)
        lo, hi = np.percentile(boots, [2.5, 97.5])
        p_boot = float(np.mean(np.array(boots) >= 0))
        g6 = f.gate_jackknife(sub[c], sub[a], w)
        ret = abs(g6["r_droptop"]) / abs(g6["r_full"]) if g6["r_droptop"] else np.nan
        loo = []
        for e in sub.index:
            k = sub.drop(index=e)
            rl, _n = harness.Findex.weighted_corr(k[c], k[a], k["pop_adult"])
            loo.append((abs(rl - r["r_w"]), e, rl))
        loo.sort(reverse=True)
        pvals.append((c, a, p_boot))
        P(f"{c:<10} {a:<14} {len(sub):>4} {neff:>6.2f} {r['r_w']:>8.3f} {r['r_u']:>8.3f} "
          f"{lo:>8.3f} {hi:>8.3f} {p_boot:>7.4f} {g6['r_droptop']:>9.3f} {ret:>7.2f} "
          f"{loo[0][1][:14] + ' ' + format(loo[0][2], '.3f'):>22}")
    P("")
    P("BH at q = 0.10 over the SCREENED FAMILY (all tested cells, two-sided bootstrap p):")
    allp = []
    for _, r in t.iterrows():
        allp.append((r["item"], r["anchor"]))
    P(f"   family size {len(t)} cells; BH applied to the {len(pvals)} keep-condition cells' "
      f"p_boot within that family size.")
    m = len(t)
    srt = sorted(pvals, key=lambda z: z[2])
    for i, (c, a, p) in enumerate(srt, start=1):
        crit = 0.10 * i / m
        P(f"   {c:<10} {a:<14} p_boot {p:.4f}  BH crit {crit:.5f}  "
          f"{'REJECT' if p <= crit else 'no'}")

# ------------------------------------------------------------------ SECONDARY
P("")
P("-" * 104)
P("SECONDARY -- is a four-way CLASS anchor-invariant?  (B23: N counts ONLY items testable")
P("             against all three anchors; the rest are UNTESTED, never passes)")
P("-" * 104)
full = [c for c in levels if df[(df["item"] == c) & (df["testable"])].shape[0] == 3]
P(f"Items testable against ALL THREE anchors: {len(full)} of {len(levels)} "
  f"(computable/non-computable split, B29's shape: {len(full)} / {len(levels) - len(full)})")
same, diff = [], []
for c in full:
    ks = [df[(df["item"] == c) & (df["anchor"] == a)].iloc[0]["klass"] for a in ANCHORS]
    (same if len(set(ks)) == 1 else diff).append((c, ks))
share = len(same) / len(full) if full else np.nan
P(f"IDENTICAL class under all three anchors: {len(same)} of {len(full)} = {share:.3f}")
P(f"Registered bar >= 0.60  ->  {'PASS' if share >= 0.60 else 'FAIL'}")
P("")
P("B33 companions on the secondary (the aggregator is a SHARE over items):")
P(f"   per-anchor-pair agreement, which the three-way share cannot show --")
for i in range(3):
    for j in range(i + 1, 3):
        a, b = ANCHORS[i], ANCHORS[j]
        agree = sum(1 for c in full
                    if df[(df["item"] == c) & (df["anchor"] == a)].iloc[0]["klass"] ==
                       df[(df["item"] == c) & (df["anchor"] == b)].iloc[0]["klass"])
        P(f"   {a:<14} vs {b:<14} {agree:>3} of {len(full)} = {agree / len(full):.3f}")
P("")
P("Items whose class DIFFERS across anchors (the object of the correction the bar would open):")
for c, ks in diff:
    P(f"   {c:<10} " + " | ".join(f"{a}={k}" for a, k in zip(ANCHORS, ks)))

# ------------------------------------------------------------------ VERDICT
P("")
P("=" * 104)
P("VERDICT (registered rule)")
P("=" * 104)
P(f"PRIMARY   keep condition (>=1 counter-moving item on both lenses, not a restatement): "
  f"{'MET' if primary_pass else 'NOT MET'}   "
  f"[registered prediction was FAIL -> {'MISSED' if primary_pass else 'HIT'}]")
P(f"SECONDARY anchor-invariance {share:.3f} against a bar of 0.60: "
  f"{'PASS' if share >= 0.60 else 'FAIL'}   "
  f"[registered prediction was PASS -> {'HIT' if share >= 0.60 else 'MISSED'}]")

txt = "\n".join(out)
open("e78_run.txt", "w").write(txt)
print(txt)
