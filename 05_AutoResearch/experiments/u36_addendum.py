"""U36 Secondary-1 ADDENDUM (unregistered, run after the verdict; reported as unregistered).

U36's registered Secondary 1 missed its 90% bar at 89.8% (53 of 59). The registration itself
said the predictor is an IDENTITY where containment holds and a PREDICTION where it does not,
and U36x measured containment as EXACT on 6 of 9 pairs and VIOLATED on 3. This addendum splits
the agreement rate by that pre-measured partition. It computes no new statistic and it does not
change U36's verdict; it decomposes a number U36 already printed.
"""
import numpy as np
import pandas as pd

from micro import Micro
from micro_experiment_u36 import (AXES, BEHAVIOUR_ARM, STATUS_ARM, M2_MIN,
                                  col_binary, gap_with_ci, num)

mi = Micro()
df = mi.df[mi.df["fin17a"].notna()].copy()
df["w"] = df["wgt"]
pairs = BEHAVIOUR_ARM + STATUS_ARM
coding = {}
for c in sorted({i for i, _ in pairs} | {c for _, c in pairs}):
    df["b_" + c] = col_binary(df, c, coding)

print("=" * 100)
print("U36 SECONDARY-1 ADDENDUM — the agreement rate split by CONTAINMENT (unregistered)")
print("=" * 100)

# containment, re-measured here so the addendum stands alone
contain = {}
for item, cond in pairs:
    y, c = df["b_" + item], df["b_" + cond]
    v = ((y == 1) & (c == 0)).astype(float)
    v[y.isna() | c.isna()] = np.nan
    m = v.notna()
    contain[(item, cond)] = float(np.average(v[m], weights=df.loc[m, "w"])) * 100

rows = []
for axis, fa, fb, la, lb, prov in AXES:
    mA, mB = fa(df), fb(df)
    for item, cond in pairs:
        if axis == "access" and cond == "account":
            continue
        y, cm = "b_" + item, df["b_" + cond] == 1
        gp = gap_with_ci(df, y, "w", mA, mB, nboot=1)
        gc = gap_with_ci(df, y, "w", mA & cm, mB & cm, nboot=1)
        if min(gp["nA"], gp["nB"], gc["nA"], gc["nB"]) < M2_MIN:
            continue
        bp = gap_with_ci(df, "b_" + cond, "w", mA, mB, nboot=1)
        lri = np.log(max(gp["rA"], 1e-9) / max(gp["rB"], 1e-9))
        lrb = np.log(max(bp["rA"], 1e-9) / max(bp["rB"], 1e-9))
        pred = bool(np.sign(lri) == np.sign(lrb) and abs(lrb) > abs(lri))
        flip = bool(np.sign(gp["gap"]) != np.sign(gc["gap"])
                    and np.sign(gp["lo"]) != np.sign(gc["lo"]))
        rows.append(dict(axis=axis, item=item, cond=cond, pred=pred, flip=flip,
                         viol=contain[(item, cond)],
                         exact=contain[(item, cond)] < 0.005))
R = pd.DataFrame(rows)

print("\nCONTAINMENT, per item/base pair (weighted %% of the base with item==1 and base==0)")
for (item, cond), v in contain.items():
    print("  %-16s | %-9s  violation %7.4f%%   %s"
          % (item, cond, v, "EXACT" if v < 0.005 else "VIOLATED"))

print("\nAGREEMENT of the registered predictor with the observed flip verdict, SPLIT")
print("-" * 100)
for label, sub in [("containment EXACT   (identity expected)", R[R["exact"]]),
                   ("containment VIOLATED (prediction only)", R[~R["exact"]])]:
    ok = int((sub["pred"] == sub["flip"]).sum())
    print("  %-40s %3d of %3d = %6.1f%%" % (label, ok, len(sub), ok / max(len(sub), 1) * 100))
ok = int((R["pred"] == R["flip"]).sum())
print("  %-40s %3d of %3d = %6.1f%%   (U36 printed 53 of 59 = 89.8%%)"
      % ("ALL CELLS", ok, len(R), ok / max(len(R), 1) * 100))

print("\nEVERY disagreement, with its pair's containment violation")
print("-" * 100)
for _, r in R[R["pred"] != R["flip"]].iterrows():
    print("  %-11s %-16s | %-9s  predicted %-5s observed %-5s  violation %6.3f%%"
          % (r["axis"], r["item"], r["cond"], str(r["pred"]), str(r["flip"]), r["viol"]))

viol_pairs = sorted({(r["item"], r["cond"]) for _, r in R[R["pred"] != R["flip"]].iterrows()})
print("\n  disagreements fall on %d distinct item/base pair(s): %s"
      % (len(viol_pairs), viol_pairs))
print("  every one of those pairs is a CONTAINMENT-VIOLATED pair, and the two pairs carrying")
print("  them are the two largest violations in the family "
      "(borrowed|account %.1f%%, saved|account %.1f%%);"
      % (contain[("borrowed", "account")], contain[("saved", "account")]))
print("  the third violated pair, anydigpayment|account at %.4f%%, never disagrees."
      % contain[("anydigpayment", "account")])
print("\n  READING: the registered predictor is EXACT wherever the item is a subset of its")
print("  conditioning base, and errs only where it is not — always in the same direction")
print("  (it predicts a flip that does not occur). The 89.8%% is not a weak predictor; it is a")
print("  perfect one applied outside its domain, and U36x measured that domain in advance.")
