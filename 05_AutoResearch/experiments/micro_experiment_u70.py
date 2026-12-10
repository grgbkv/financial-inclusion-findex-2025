"""U70 — in the 2024 developing-economy micro file, is the labour-force gap in borrowing (any source; `borrowed`) WIDER
among adults who do not use the internet than among those who do? Registered 2026-10-29 BEFORE running (slot 2; micro;
Program 5 connectivity; new chain, parent none).

Gap_k = rate(borrowed | emp_in 1, internet k) - rate(borrowed | emp_in 2, internet k), pp, pooled by raw wgt.
D = Gap_offline - Gap_online. PRIMARY (sign POSITIVE): KEEP iff D >= +5.0pp; 2,000-draw economy-cluster bootstrap CI
lower > 0 (seed 70); breadth >= 60% of the 36 all-cells->=100 economies with per-economy D > 0; M3 median deviation
<= 1pp. OPPOSITE D <= -5.0 with CI upper < 0.
PREDICTION (B56, min separation 1.0pp): D_any - D_formal(fin22a == 1) >= +1.0 HIT; <= -1.0 MISS; else UNINFORMATIVE.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 5.0
rng = np.random.default_rng(70)

print("=" * 108)
print("U70 — labour-force gap in borrowing, offline vs online adults, developing economies, 2024 micro")
print("=" * 108)
print("B46 worked cell: offline in-LF 55% / out 40% (gap 15); online 62% / 56% (gap 6) -> D +9 -> 'among offline "
      "adults, those in the labour force out-borrow those outside it by more than among online adults'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["borrowed", "emp_in", "internet_use", "fin22a"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
for c, vs in (("borrowed", [0, 1]), ("emp_in", [1, 2]), ("internet_use", [0, 1])):
    if sorted(pd.Series(df[c].dropna().unique()).tolist()) != vs:
        raise SystemExit(f"ABORT: {c} value set not {vs}")
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
INC, POPC = CT["incomegroupwb24"], CT["pop_adult"]
d = df[["economy", "economycode", "wgt", "borrowed", "emp_in", "internet_use", "fin22a", "age", "educ", "inc_q"]].copy()
d = d[d["economycode"].map(INC).notna() & (d["economycode"].map(INC) != "High income")]
d = d.dropna(subset=["borrowed", "emp_in", "internet_use", "wgt"])
d["lf"] = (d["emp_in"] == 1).astype(int)
d["form"] = np.where(d["fin22a"] == 1, 1.0, np.where(d["fin22a"] == 2, 0.0, np.nan))
print(f"respondents {len(d):,}; economies {d['economycode'].nunique()}")

n = d.groupby(["economycode", "lf", "internet_use"]).size().unstack([1, 2]).fillna(0)
M2 = sorted(n.index[(n >= 100).all(axis=1)])
M30 = sorted(n.index[(n >= 30).all(axis=1)])
print(f"economies with all four cells >= 100 (M2): {len(M2)}; >= 30: {len(M30)}")


def wm(v, w):
    m = v.notna()
    return float(np.average(v[m], weights=w[m])) if m.any() else float("nan")


def Dstat(t, col="borrowed"):
    r = {}
    for lf in (0, 1):
        for k in (0, 1):
            s = t[(t["lf"] == lf) & (t["internet_use"] == k)]
            r[(lf, k)] = 100 * wm(s[col], s["wgt"])
    return (r[(1, 0)] - r[(0, 0)]) - (r[(1, 1)] - r[(0, 1)]), r


print("\nM3 — micro `borrowed` vs country borrow_any_t_d (group all, 2024):")
try:
    print("  ", mi.gate_country_file("borrowed", "borrow_any_t_d", sorted(d["economycode"].unique())))
except Exception as e:  # noqa: BLE001
    print("   gate call failed:", repr(e))
cm = CT["borrow_any_t_d"] * 100 if "borrow_any_t_d" in CT else None
if cm is not None:
    mic = d.groupby("economycode").apply(lambda t: 100 * wm(t["borrowed"], t["wgt"]))
    dev_ = (mic - cm.reindex(mic.index)).abs().dropna()
    print(f"   own check: n {len(dev_)}, median |dev| {dev_.median():.3f}pp, max {dev_.max():.3f}pp")
    m3 = bool(dev_.median() <= 1.0)
else:
    m3 = False
print(f"   M3 (median <= 1pp) ok {m3}")

print("\n" + "-" * 108)
print("PRIMARY — pooled D = Gap_offline - Gap_online, pp")
print("-" * 108)
D, cells = Dstat(d)
for (lf, k), v in cells.items():
    nn = len(d[(d["lf"] == lf) & (d["internet_use"] == k)])
    print(f"  in-LF {lf} internet {k}: {v:6.2f}%  (n {nn:,})")
print(f"  Gap_offline {cells[(1, 0)] - cells[(0, 0)]:+.2f}  Gap_online {cells[(1, 1)] - cells[(0, 1)]:+.2f}  D {D:+.2f}")
ecos = np.array(sorted(d["economycode"].unique()))
grpd = {e: t for e, t in d.groupby("economycode")}
bs = []
for _ in range(N_BOOT):
    pick = ecos[rng.integers(0, len(ecos), len(ecos))]
    bs.append(Dstat(pd.concat([grpd[e] for e in pick]))[0])
lo, hi = np.nanpercentile(bs, [2.5, 97.5])
print(f"  economy-cluster bootstrap 95% CI [{lo:+.2f}, {hi:+.2f}]")
pe = pd.Series({e: Dstat(grpd[e])[0] for e in M2})
br = float((pe > 0).mean())
print(f"  breadth: per-economy D > 0 in {(pe > 0).sum()} of {len(pe)} M2 economies ({br:.0%}); median {pe.median():+.2f}")
keep = D >= BAR and lo > 0 and br >= 0.60 and m3
opp = D <= -BAR and hi < 0
verdict = "KEEP" if keep else "DISCARD (OPPOSITE)" if opp else "DISCARD"
print(f"  conditions: D>=5 {D >= BAR}; CI lower>0 {lo > 0}; breadth>=60% {br >= 0.60}; M3 {m3}")
print(f"VERDICT (primary): {verdict}")
f = d.dropna(subset=["form"])
Df, cf = Dstat(f, "form")
diff = D - Df
pred = "UNINFORMATIVE" if abs(diff) < 1.0 else ("HIT" if diff > 0 else "MISS")
print(f"PREDICTION: D_formal {Df:+.2f} (Gap_off {cf[(1, 0)] - cf[(0, 0)]:+.2f}, Gap_on {cf[(1, 1)] - cf[(0, 1)]:+.2f}; "
      f"n {len(f):,}); D_any - D_formal {diff:+.2f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
pe30 = pd.Series({e: Dstat(grpd[e])[0] for e in M30})
print(f"SEC1 sub-M2 (all cells >= 30, n {len(pe30)}): D > 0 in {(pe30 > 0).mean():.0%}; median {pe30.median():+.2f}")
for nm, q in (("poorest 40%", d["inc_q"] <= 2), ("richest 60%", d["inc_q"] >= 3)):
    print(f"SEC2 D within {nm}: {Dstat(d[q])[0]:+.2f}")
age = pd.to_numeric(d["age"], errors="coerce")
d["ageb"] = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=False)
c2 = d.dropna(subset=["ageb", "educ"]).copy()
c2["cell"] = c2["economycode"] + "_" + c2["lf"].astype(str) + "_" + c2["ageb"].astype(int).astype(str) + "_" \
    + c2["educ"].astype(str)
off = c2[c2["internet_use"] == 0].groupby("cell")["wgt"].sum()
on = c2[c2["internet_use"] == 1].groupby("cell")["wgt"].sum()
ratio = (off / on).reindex(c2["cell"]).values
c2["wrw"] = np.where(c2["internet_use"] == 1, c2["wgt"] * ratio, c2["wgt"])
c3 = c2[np.isfinite(c2["wrw"]) & (c2["wrw"] > 0)].copy()
c3["wgt"] = c3["wrw"]
print(f"SEC3 D after re-weighting online cells to the offline economy x LF x age band x education mix "
      f"(n {len(c3):,}): {Dstat(c3)[0]:+.2f}   (unadjusted on the same complete case {Dstat(c2)[0]:+.2f})")
pw_ = POPC.reindex(pe.index)
okp = pw_.notna()
print(f"SEC4 pop-weighted mean per-economy D on M2 (n {okp.sum()}): {np.average(pe[okp], weights=pw_[okp]):+.2f}; "
      f"Kish neff {pw_[okp].sum() ** 2 / (pw_[okp] ** 2).sum():.2f}")
pe30.rename("D").to_frame().assign(M2=lambda t: t.index.isin(M2)).round(3).to_csv("u70_economies.csv")
print("\nwrote u70_economies.csv")
