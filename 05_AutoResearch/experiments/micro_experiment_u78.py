"""U78 — EXPLORATORY measurement audit (agenda 84.2; new chain, parent U77). Registered 2026-11-09 BEFORE running.
Does adding credit-card borrowing (fin7 / fin8) to micro fin22a==1 reproduce country fin22a?

Base for every coding = U77 C1 base (fin22a in {1,2,3,4}); NaN in fin7/fin8/fin22a_1 counts as not-1; raw wgt.
D1 fin22a|fin8; D2 fin22a|fin7; D3 fin22a|(fin8&fin7); D4 fin22a|fin8|fin22a_1; D5 fin22a|fin7|fin22a_1.
Country cols (group all, 2024, x100): fin22a, fin22a_22a1_22g_d. Anchor: micro borrowed vs borrow_any_t_d.
IDENTIFIED iff anchor median |dev| <= 0.5 AND a pair median |dev| <= 0.5 AND p90 <= 2. UNRESOLVED-GENERAL iff anchor
fails. Else UNRESOLVED. B15: every D signed median dev vs fin22a >= C1's; overshoot (> +0.5pp) named.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
print("=" * 108)
print("U78 — credit-card borrowing and the country twin of micro fin22a, 2024, all economies")
print("=" * 108)
mi, fx = Micro(), Findex()
df = mi.df
for c in ["fin22a", "fin22a_1", "fin7", "fin8", "borrowed"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
d = df[["economycode", "wgt", "fin22a", "fin22a_1", "fin7", "fin8", "borrowed"]].copy()


def rate(t, num, base, weighted=True):
    t = t[base(t)]
    if len(t) == 0:
        return np.nan
    v = num(t).astype(float)
    return 100 * (np.average(v, weights=t["wgt"]) if weighted else v.mean())


one = lambda t, c: t[c] == 1
B14 = lambda t: t["fin22a"].isin([1, 2, 3, 4])
COD = {
    "C1 fin22a (U77)": lambda t: one(t, "fin22a"),
    "D1 fin22a|fin8": lambda t: one(t, "fin22a") | one(t, "fin8"),
    "D2 fin22a|fin7": lambda t: one(t, "fin22a") | one(t, "fin7"),
    "D3 fin22a|(fin8&fin7)": lambda t: one(t, "fin22a") | (one(t, "fin8") & one(t, "fin7")),
    "D4 fin22a|fin8|fin22a_1": lambda t: one(t, "fin22a") | one(t, "fin8") | one(t, "fin22a_1"),
    "D5 fin22a|fin7|fin22a_1": lambda t: one(t, "fin22a") | one(t, "fin7") | one(t, "fin22a_1"),
}
g = d.groupby("economycode")
MIC = pd.DataFrame({k: g.apply(lambda t, f=f: rate(t, f, B14)) for k, f in COD.items()})
anc_m = g.apply(lambda t: rate(t, lambda u: u["borrowed"] == 1, lambda u: u["borrowed"].isin([0, 1])))


def devstats(m, c):
    dv = (m - c.reindex(m.index)).dropna()
    a = dv.abs()
    return dv, len(a), (a.median() if len(a) else np.nan), (a.quantile(0.9) if len(a) else np.nan), \
        (a.max() if len(a) else np.nan)


_, n, md, p9, mx = devstats(anc_m, CT["borrow_any_t_d"] * 100)
anchor_ok = bool(md <= 0.5)
print(f"\nANCHOR borrowed vs borrow_any_t_d: n {n}, median |dev| {md:.3f}pp, p90 {p9:.3f}, max {mx:.3f} -> ok {anchor_ok}")
print("\nGRID (n / median |dev| / p90 / max / signed median, pp):")
rows, hits = [], []
for k in COD:
    for c in ["fin22a", "fin22a_22a1_22g_d"]:
        dv, n, md, p9, mx = devstats(MIC[k], CT[c] * 100)
        sm = dv.median()
        rows.append((k, c, n, md, p9, mx, sm))
        flag = k != "C1 fin22a (U77)" and n > 0 and md <= 0.5 and p9 <= 2.0
        if flag:
            hits.append((k, c))
        tag = "<-- PASS" if flag else ("OVERSHOOT" if sm > 0.5 else "")
        print(f"  {k:26s} x {c:18s}: n {n:3d}  med {md:7.3f}  p90 {p9:7.3f}  max {mx:7.3f}  signed {sm:+7.3f}  {tag}")
G = pd.DataFrame(rows, columns=["coding", "country_col", "n", "med", "p90", "max", "signed_med"])
G.round(4).to_csv("u78_grid.csv", index=False)
cls = "UNRESOLVED-GENERAL" if not anchor_ok else (
    "IDENTIFIED: " + "; ".join(f"{a} x {b}" for a, b in hits) if hits else "UNRESOLVED")
print(f"\nCLASSIFICATION: {cls}")
gf = G[G["country_col"] == "fin22a"].set_index("coding")["signed_med"]
c1s = gf["C1 fin22a (U77)"]
print("B15 direction check (signed median vs fin22a >= C1's " f"{c1s:+.3f}): " +
      "; ".join(f"{k} {v:+.3f} {'ok' if v >= c1s - 1e-9 else 'VIOLATED'}" for k, v in gf.items() if k[0] == "D"))
over = [k for k, v in gf.items() if k[0] == "D" and v > 0.5]
print(f"overshooting codings (signed median > +0.5pp): {over if over else 'none'}")

print("\nSECONDARIES (no bars):")
for c in ["fin7", "fin8"]:
    m = g.apply(lambda t, c=c: rate(t, lambda u: u[c] == 1, B14))
    m_all = g.apply(lambda t, c=c: 100 * np.average((t[c] == 1).astype(float), weights=t["wgt"]))
    if c in CT.columns:
        _, n1, md1, p91, _ = devstats(m, CT[c] * 100)
        _, n2, md2, p92, _ = devstats(m_all, CT[c] * 100)
        print(f"  identity {c}==1: borrowing base n {n1} med|dev| {md1:.3f} p90 {p91:.3f}; all-respondent base n {n2} "
              f"med|dev| {md2:.3f} p90 {p92:.3f}; micro median {m_all.median():.2f}% country median "
              f"{100 * CT[c].reindex(m_all.index).median():.2f}%")
best = G[G["country_col"] == "fin22a"].sort_values("med").iloc[0]["coding"]
dv, *_ = devstats(MIC[best], CT["fin22a"] * 100)
gr = CT["incomegroupwb24"].reindex(dv.index)
print(f"  best coding vs fin22a ({best}) signed dev by income: " +
      "; ".join(f"{k} {v.median():+.2f} (n {len(v)})" for k, v in dv.groupby(gr)))
dv1, *_ = devstats(MIC["C1 fin22a (U77)"], CT["fin22a"] * 100)
print(f"  C1 by income: " + "; ".join(f"{k} {v.median():+.2f}" for k, v in dv1.groupby(gr)))
print(f"  best coding: share micro below country {(dv < 0).mean():.0%}; r(micro, country) "
      f"{np.corrcoef(MIC[best].reindex(dv.index), CT['fin22a'].reindex(dv.index))[0, 1]:+.4f}")
out = MIC.join(CT[["fin22a", "fin22a_22a1_22g_d", "borrow_any_t_d", "fin7", "fin8"]].mul(100), how="left")
out["anchor_micro_borrowed"] = anc_m
out.round(4).to_csv("u78_economies.csv")
print("\nwrote u78_grid.csv, u78_economies.csv")
