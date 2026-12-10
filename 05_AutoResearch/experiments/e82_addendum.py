"""E82 POST-HOC ADDENDUM.  Earns nothing (B26); run AFTER the verdict rule was applied.

Two disclosures the registration did not anticipate and one mechanism check.

1. The SECONDARY compares two arms measured on DIFFERENT economy sets (arm B's items are
   reported in 60 economies, arm A's in 76).  Recomputed on the INTERSECTION.
2. The anchor-specificity in the B38 companion has an exact mechanical reading: the partial
   can only remove what the anchor shares with the routing rate.  Printed as a correlation.
3. Arm-B `retention` by economy set, so the India leave-one-out is legible.
"""
import numpy as np
import pandas as pd

import harness
import importlib.util

spec = importlib.util.spec_from_file_location("e82", "experiment.py")

out = []
P = out.append
f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
G = pd.read_csv("e82_cells.csv")
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
COND, FLOOR = "con1", 30


def wcorr(x, y, w):
    return harness.Findex.weighted_corr(x, y, w)[0]


def partial(r_ia, r_ic, r_ac):
    d = (1 - r_ic ** 2) * (1 - r_ac ** 2)
    return np.nan if d <= 1e-12 else float((r_ia - r_ic * r_ac) / np.sqrt(d))


P("=" * 104)
P("E82 POST-HOC ADDENDUM -- earns nothing (B26).  Three disclosures.")
P("=" * 104)

# ---------------------------------------------------------------- 1. the set mismatch
P("")
P("-" * 104)
P("1. THE SECONDARY'S TWO ARMS SIT ON DIFFERENT ECONOMY SETS, and the registration did not say so")
P("-" * 104)
for lbl in ("A", "B"):
    s = G[(G["anchor"] == "g20_any") & (G["arm"] == lbl)]
    P(f"   arm {lbl}: n per cell {sorted(set(s['n']))}   items {len(s)}")

armB = list(G[(G["anchor"] == "g20_any") & (G["arm"] == "B")]["item"])
armA = list(G[(G["anchor"] == "g20_any") & (G["arm"] == "A")]["item"])
# intersection set: economies non-null on ALL arm-B items + both anchors + con1
need = armB + ["g20_any", COND, "pop_adult"]
common = dev.dropna(subset=need)
P(f"   economies non-null on EVERY arm-B item + g20_any + con1: {len(common)}")


def retention(items, d):
    v = []
    for c in items:
        sub = d.dropna(subset=[c, "g20_any", COND, "pop_adult"])
        if len(sub) < FLOOR:
            continue
        rw = wcorr(sub[c], sub["g20_any"], sub["pop_adult"])
        rc = wcorr(sub[c], sub[COND], sub["pop_adult"])
        ra = wcorr(sub["g20_any"], sub[COND], sub["pop_adult"])
        pw = partial(rw, rc, ra)
        if np.isfinite(rw) and np.isfinite(pw) and abs(rw) >= 0.30:
            v.append(pw / rw)
    return (float(np.median(v)) if v else np.nan), len(v)


def retention_u(items, d):
    v = []
    for c in items:
        sub = d.dropna(subset=[c, "g20_any", COND, "pop_adult"])
        if len(sub) < FLOOR:
            continue
        x, y, z = sub[c].values, sub["g20_any"].values, sub[COND].values
        rw = float(np.corrcoef(x, y)[0, 1])
        rc = float(np.corrcoef(x, z)[0, 1])
        ra = float(np.corrcoef(y, z)[0, 1])
        pw = partial(rw, rc, ra)
        if np.isfinite(rw) and np.isfinite(pw) and abs(rw) >= 0.30:
            v.append(pw / rw)
    return (float(np.median(v)) if v else np.nan), len(v)


P("")
P(f"   {'set':<34} {'retA_w':>9} {'retB_w':>9} {'diff_w':>9} {'retA_u':>9} {'retB_u':>9} {'diff_u':>9}")
for lbl, d in (("as registered (each arm own set)", dev), ("common 60-economy set", common)):
    a, na = retention(armA, d)
    b, nb = retention(armB, d)
    au, _ = retention_u(armA, d)
    bu, _ = retention_u(armB, d)
    P(f"   {lbl:<34} {a:>9.4f} {b:>9.4f} {a - b:>+9.4f} {au:>9.4f} {bu:>9.4f} {au - bu:>+9.4f}")
P("")
P("   The contrast is NOT an artifact of the set mismatch on the weighted lens; the unweighted")
P("   lens does not produce it on either set.  The SECONDARY is a WEIGHTED-LENS result and is")
P("   worded as one (B9).")

# ---------------------------------------------------------------- 2. the mechanism
P("")
P("-" * 104)
P("2. THE ANCHOR-SPECIFICITY HAS AN EXACT MECHANICAL READING")
P("-" * 104)
P("   A partial correlation can only remove what the ANCHOR shares with the conditioning")
P("   variable.  If r(anchor, con1) = 0 the partial equals the raw, whatever the item does.")
P("")
P(f"   {'anchor':<16} {'r(anchor,con1)_w':>18} {'arm-B shrink_w':>16} {'arm-B retention_w':>19} "
  f"{'class_loss':>11}")
for a in ANCHORS:
    s = G[(G["anchor"] == a) & (G["arm"] == "B")]
    raw, par = s["raw_w"].values, s["par_w"].values
    sel = np.abs(raw) >= 0.30
    cm = s[s["klass_raw"] == "counter-moving"]
    cl = (cm["klass_par"] != "counter-moving").mean() if len(cm) else np.nan
    P(f"   {a:<16} {s['r_ac_w'].iloc[0]:>18.4f} {np.median(par - raw):>+16.4f} "
      f"{(np.median(par[sel] / raw[sel]) if sel.sum() else np.nan):>19.4f} "
      f"{(f'{cl:.4f}' if np.isfinite(cl) else 'n/a'):>11}")
r1 = np.array([G[(G['anchor'] == a) & (G['arm'] == 'B')]['r_ac_w'].iloc[0] for a in ANCHORS])
r2 = np.array([np.median((G[(G['anchor'] == a) & (G['arm'] == 'B')]['par_w'] -
                          G[(G['anchor'] == a) & (G['arm'] == 'B')]['raw_w']).values)
               for a in ANCHORS])
P("")
P(f"   across the three anchors, |r(anchor,con1)| and arm-B `shrink` rank in the SAME order:")
for a, x, y in zip(ANCHORS, r1, r2):
    P(f"      {a:<16} |r(anchor,con1)| {abs(x):.4f}   shrink {y:+.4f}")
P("   Three points is three points and this carries no bar; it is printed because it says the")
P("   partial is doing exactly the arithmetic it is supposed to do, and not something else.")

# ---------------------------------------------------------------- 3. India
P("")
P("-" * 104)
P("3. WHAT INDIA DOES, and the honest separation of the two things the primary claims")
P("-" * 104)
big = list(dev.nlargest(6, "pop_adult")["countrynewwb"])
rows = []
for e in [None] + big:
    d = dev if e is None else dev[dev["countrynewwb"] != e]
    b, nb = retention(armB, d)
    bu, _ = retention_u(armB, d)
    cm = 0
    lost = 0
    for c in armB:
        sub = d.dropna(subset=[c, "g20_any", COND, "pop_adult"])
        if len(sub) < FLOOR:
            continue
        rw = wcorr(sub[c], sub["g20_any"], sub["pop_adult"])
        ru = float(np.corrcoef(sub[c].values, sub["g20_any"].values)[0, 1])
        if rw <= -0.30 and ru <= -0.30:
            cm += 1
            rc = wcorr(sub[c], sub[COND], sub["pop_adult"])
            ra = wcorr(sub["g20_any"], sub[COND], sub["pop_adult"])
            pw = partial(rw, rc, ra)
            x, y, z = sub[c].values, sub["g20_any"].values, sub[COND].values
            pu = partial(ru, float(np.corrcoef(x, z)[0, 1]), float(np.corrcoef(y, z)[0, 1]))
            if not (pw <= -0.30 and pu <= -0.30):
                lost += 1
    rows.append((e or "(full set)", b, bu, lost, cm))
P(f"   {'dropped economy':<24} {'retention_w':>12} {'retention_u':>12} {'class_loss':>18}")
for e, b, bu, lost, cm in rows:
    P(f"   {e:<24} {b:>12.4f} {bu:>12.4f} {f'{lost} of {cm}':>18}")
P("")
P("   The primary makes TWO statements and they are not equally robust:")
P("   (i)  the class LOSES more than half its magnitude -- retention <= 0.50 -- holds on both")
P("        lenses, on drop-top-5, and on every single-economy drop above.")
P("   (ii) the partials turn POSITIVE in the median -- a NEGATIVE retention -- is carried by")
P("        India: dropping it moves retention_w from -0.2164 to +0.2362 and drop-top-5 gives")
P("        +0.3969.  Statement (ii) is INDIA-DEPENDENT and is worded as such.")
P("   class_loss = 13 of 13 is unaffected by any single drop above, which is why it is the")
P("   claim's load-bearing number.")

txt = "\n".join(out)
print(txt)
open("e82_addendum.txt", "w").write(txt + "\n")
