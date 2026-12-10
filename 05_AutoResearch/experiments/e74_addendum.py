"""E74 ADDENDUM — POST-HOC, earns nothing (B31). Written AFTER the registered verdict
(DISCARD; registered alternative (ii), mutual exclusion, occurred) to ask WHY.

Hypothesis for a LATER registration, not a result of this one: the exclusion is the
CONTAINMENT mechanism (PAPER_DRAFT_v9 s8.10) seen for the first time on gap TRAJECTORIES —
digital payment is largely contained in account ownership, so the two gap changes move
together and 'narrow access' / 'widen usage' cannot both happen.
"""
import numpy as np
import pandas as pd

AXES = ["gender", "income", "education", "age_cat", "laborforce"]

print("=" * 92)
print("E74 ADDENDUM (POST-HOC — earns nothing under B31; a hypothesis for a later registration)")
print("=" * 92)

print("\n-- 1. Conditional reading of the primary: what the exclusion looks like as a probability --")
print(f"  {'axis':<11} {'P(widen use)':>13} {'P(widen use | narrow acc)':>26} "
      f"{'P(widen use | NOT narrow)':>26} {'ratio':>7}")
rows = []
for ax in AXES:
    d = pd.read_csv(f"e74_{ax}.csv")
    na = d["acc_dL"] < 0
    wu = d["use_dL"] > 0
    p = wu.mean()
    p1 = wu[na].mean()
    p0 = wu[~na].mean()
    rows.append((ax, p, p1, p0))
    print(f"  {ax:<11} {100*p:>12.1f}% {100*p1:>25.1f}% {100*p0:>25.1f}% "
          f"{(p1/p0 if p0 else np.nan):>7.2f}")

print("\n-- 2. The arithmetic candidate: do the two gap CHANGES co-move across economies? --")
print("   (a positive correlation forces the exclusion: narrow-access economies narrow usage too)")
print(f"  {'axis':<11} {'r_u(dL_acc, dL_use)':>21} {'r_w':>8} {'same-sign share':>17}")
for ax in AXES:
    d = pd.read_csv(f"e74_{ax}.csv")
    x, y, w = d["acc_dL"].to_numpy(), d["use_dL"].to_numpy(), d["pop"].to_numpy()
    ru = float(np.corrcoef(x, y)[0, 1])
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    rw = float(cov / (np.sqrt(np.average((x - mx) ** 2, weights=w))
                      * np.sqrt(np.average((y - my) ** 2, weights=w))))
    ss = float((np.sign(x) == np.sign(y)).mean())
    print(f"  {ax:<11} {ru:>+21.3f} {rw:>+8.3f} {100*ss:>16.1f}%")

print("\n-- 3. Containment check: is the usage margin contained in the access margin? --")
print("   fraction of economies where the USAGE level is below the ACCESS level, per wave,")
print("   in BOTH subgroups (containment is exact where this is 1.000)")
import harness
f = harness.Findex()
g = f.pan_grp
g = g[g["incomegroupwb24"] != "High income"]
for ax in AXES:
    d = pd.read_csv(f"e74_{ax}.csv")
    ecs = set(d["economy"])
    sub = g[(g["group"] == ax) & (g["countrynewwb"].isin(ecs))]
    out = []
    for y in (2014, 2017, 2021, 2024):
        s = sub[(sub["year"] == y)].dropna(subset=["account_t_d", "g20_any"])
        out.append((s["g20_any"] <= s["account_t_d"]).mean())
    print(f"  {ax:<11} " + "  ".join(f"{y}:{v:.3f}" for y, v in zip((2014, 2017, 2021, 2024), out)))

print("\n-- 4. The one lens disagreement, named (age_cat) --")
d = pd.read_csv("e74_age_cat.csv")
d = d.sort_values("pop", ascending=False)
print("  five largest economies in the age_cat cell, with their two gap changes:")
for _, r in d.head(5).iterrows():
    print(f"    {r['economy']:<22} dL_acc {r['acc_dL']:+.3f}  dL_use {r['use_dL']:+.3f}  "
          f"pop share {100*r['pop']/d['pop'].sum():5.1f}%  "
          f"{'JOINT PATTERN' if (r['acc_dL'] < 0 and r['use_dL'] > 0) else ''}")
print("=" * 92)
