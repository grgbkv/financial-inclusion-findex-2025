"""U77 — EXPLORATORY measurement audit (agenda 77.1 = v21 Sec14 item 53; parent U71). Registered 2026-11-08 BEFORE
running. Which micro coding x country column pair reproduces country fin22a (borrowed from a formal FI)?

Codings (per economy, raw wgt): C1 fin22a==1 / base {1,2,3,4}; C2 fin22a==1 / base {1,2}; C3 (fin22a==1 OR
fin22a_1==1) / base fin22a in {1..4}; C4 fin22a==1 / base borrowed==1; C5 = C1 unweighted.
Country columns (group all, 2024, x100): fin22a, fin22a_1, fin22a_22a1_22g_d. Anchor: micro borrowed vs borrow_any_t_d.
IDENTIFIED iff anchor median |dev| <= 0.5 AND a pair median |dev| <= 0.5 AND p90 <= 2. UNRESOLVED-GENERAL iff anchor
fails. Else UNRESOLVED (+ C1 x fin22a diagnostics: >2pp economies, signed dev by region / income, median ratio).
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
print("=" * 108)
print("U77 — identify the country twin of micro fin22a (formal borrowing), 2024, all economies")
print("=" * 108)
mi, fx = Micro(), Findex()
df = mi.df
for c in ["fin22a", "fin22a_1", "borrowed"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
d = df[["economycode", "wgt", "fin22a", "fin22a_1", "borrowed"]].copy()


def rate(t, num, base, weighted=True):
    t = t[base(t)]
    if len(t) == 0:
        return np.nan
    v = num(t).astype(float)
    return 100 * (np.average(v, weights=t["wgt"]) if weighted else v.mean())


F1 = lambda t: t["fin22a"] == 1
B14 = lambda t: t["fin22a"].isin([1, 2, 3, 4])
COD = {
    "C1 fin22a==1 | base 1-4": (F1, B14, True),
    "C2 fin22a==1 | base 1-2": (F1, lambda t: t["fin22a"].isin([1, 2]), True),
    "C3 fin22a|fin22a_1 | base 1-4": (lambda t: (t["fin22a"] == 1) | (t["fin22a_1"] == 1), B14, True),
    "C4 fin22a==1 | borrowers": (F1, lambda t: t["borrowed"] == 1, True),
    "C5 C1 unweighted": (F1, B14, False),
}
g = d.groupby("economycode")
MIC = pd.DataFrame({k: g.apply(lambda t, f=f: rate(t, f[0], f[1], f[2])) for k, f in COD.items()})
anc_m = g.apply(lambda t: rate(t, lambda u: u["borrowed"] == 1, lambda u: u["borrowed"].isin([0, 1])))


def devstats(m, c):
    dv = (m - c.reindex(m.index)).dropna()
    a = dv.abs()
    return dv, len(a), (a.median() if len(a) else np.nan), (a.quantile(0.9) if len(a) else np.nan), \
        (a.max() if len(a) else np.nan)


_, n, md, p9, mx = devstats(anc_m, CT["borrow_any_t_d"] * 100)
anchor_ok = bool(md <= 0.5)
print(f"\nANCHOR borrowed vs borrow_any_t_d: n {n}, median |dev| {md:.3f}pp, p90 {p9:.3f}, max {mx:.3f} -> ok {anchor_ok}")
print("\nGRID (n / median |dev| / p90 / max, pp):")
rows, hits = [], []
for k in COD:
    for c in ["fin22a", "fin22a_1", "fin22a_22a1_22g_d"]:
        _, n, md, p9, mx = devstats(MIC[k], CT[c] * 100)
        rows.append((k, c, n, md, p9, mx))
        flag = n > 0 and md <= 0.5 and p9 <= 2.0
        if flag:
            hits.append((k, c))
        print(f"  {k:32s} x {c:20s}: n {n:3d}  med {md:7.3f}  p90 {p9:7.3f}  max {mx:7.3f}  {'<-- PASS' if flag else ''}")
pd.DataFrame(rows, columns=["coding", "country_col", "n", "med", "p90", "max"]).round(4).to_csv("u77_grid.csv", index=False)
if not anchor_ok:
    cls = "UNRESOLVED-GENERAL"
elif hits:
    cls = "IDENTIFIED: " + "; ".join(f"{a} x {b}" for a, b in hits)
else:
    cls = "UNRESOLVED"
print(f"\nCLASSIFICATION: {cls}")

print("\nDIAGNOSTICS (C1 x fin22a; printed in every case, earn nothing):")
dv, n, md, p9, mx = devstats(MIC["C1 fin22a==1 | base 1-4"], CT["fin22a"] * 100)
c1 = CT["fin22a"].reindex(dv.index) * 100
ratio = (MIC["C1 fin22a==1 | base 1-4"].reindex(dv.index) / c1).replace([np.inf, -np.inf], np.nan)
print(f"  signed dev median {dv.median():+.3f}pp; share micro > country {(dv > 0).mean():.0%}; "
      f"median ratio micro/country {ratio.median():.3f} (IQR {ratio.quantile(.25):.3f}-{ratio.quantile(.75):.3f})")
for lab, col in (("region", "regionwb24_hi"), ("income", "incomegroupwb24")):
    gr = CT[col].reindex(dv.index)
    print(f"  by {lab}: " + "; ".join(f"{k} {v.median():+.2f} (n {len(v)})" for k, v in dv.groupby(gr)))
big = dv[dv.abs() > 2].sort_values()
print(f"  economies |dev| > 2pp: {len(big)} of {n}")
for e, v in big.items():
    print(f"    {e}: micro {MIC.loc[e, 'C1 fin22a==1 | base 1-4']:.2f} country {c1[e]:.2f} dev {v:+.2f} "
          f"| C3 {MIC.loc[e, 'C3 fin22a|fin22a_1 | base 1-4']:.2f} country fin22a_1 {100 * CT.loc[e, 'fin22a_1']:.2f}")
r = np.corrcoef(MIC["C1 fin22a==1 | base 1-4"].reindex(dv.index), c1)[0, 1]
print(f"  r(micro C1, country fin22a) across economies {r:+.4f}")
out = MIC.join(CT[["fin22a", "fin22a_1", "fin22a_22a1_22g_d", "borrow_any_t_d"]].mul(100), how="left")
out["anchor_micro_borrowed"] = anc_m
out.round(4).to_csv("u77_economies.csv")
print("\nwrote u77_grid.csv, u77_economies.csv")
