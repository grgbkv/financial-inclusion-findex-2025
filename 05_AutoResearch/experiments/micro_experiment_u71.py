"""U71 — within developing economies in the 2024 micro file, is the labour-force gap in FORMAL borrowing (fin22a == 1)
WIDER among internet users than among non-users? Registered 2026-10-30 BEFORE running (slot 2; micro; agenda 75.2;
chain U70 -> U71, position 2 of 3).

Per economy e: Gap_k = rate(formal | emp_in 1, internet k) - rate(formal | emp_in 2, internet k), pp, raw wgt within e.
D_e = Gap_online - Gap_offline. PRIMARY (sign POSITIVE) on the 35 M2 economies (all four cells >= 100; floor 30):
KEEP iff median D_e >= +5.0pp; 2,000-draw bootstrap CI of the median lower > 0 (seed 71); breadth >= 60%;
composition twin (online re-weighted to offline economy x LF x age band x education mix, pooled) >= +2.5pp with
economy-cluster CI lower > 0; M3 median |dev| <= 1pp. OPPOSITE median <= -5.0 with CI upper < 0.
PREDICTION (B56, min separation 1.0pp): median D_e <= pooled D - 1.0 HIT; >= pooled + 1.0 MISS; else UNINFORMATIVE.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 5.0
rng = np.random.default_rng(71)

print("=" * 108)
print("U71 — labour-force gap in FORMAL borrowing, online vs offline adults, per economy, developing 2024 micro")
print("=" * 108)
print("B46 worked cell: offline in-LF 8% / out 6% (gap 2); online 22% / 13% (gap 9) -> D_e +7 -> 'among internet "
      "users the labour-force gap in formal borrowing is wider than among non-users'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["fin22a", "emp_in", "internet_use", "borrowed"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
for c, vs in (("emp_in", [1, 2]), ("internet_use", [0, 1])):
    if sorted(pd.Series(df[c].dropna().unique()).tolist()) != vs:
        raise SystemExit(f"ABORT: {c} value set not {vs}")
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
INC, POPC = CT["incomegroupwb24"], CT["pop_adult"]
d0 = df[["economy", "economycode", "wgt", "borrowed", "emp_in", "internet_use", "fin22a", "age", "educ", "inc_q"]].copy()
d0 = d0[d0["economycode"].map(INC).notna() & (d0["economycode"].map(INC) != "High income")]

print("\nM3 — micro share fin22a == 1 (base fin22a in {1,2,3,4}) vs country fin22a (group all, 2024):")
m3b = d0[d0["fin22a"].isin([1, 2, 3, 4])]
mic = m3b.groupby("economycode").apply(lambda t: 100 * np.average(t["fin22a"] == 1, weights=t["wgt"]))
cm = CT["fin22a"] * 100
dev_ = (mic - cm.reindex(mic.index)).abs().dropna()
m3 = bool(len(dev_) and dev_.median() <= 1.0)
print(f"   n {len(dev_)}, median |dev| {dev_.median():.3f}pp, max {dev_.max():.3f}pp -> M3 ok {m3}")

d = d0.dropna(subset=["emp_in", "internet_use", "wgt"])
d = d[d["fin22a"].isin([1, 2])].copy()
d["lf"] = (d["emp_in"] == 1).astype(int)
d["form"] = (d["fin22a"] == 1).astype(float)
print(f"respondents {len(d):,}; economies {d['economycode'].nunique()}")
n = d.groupby(["economycode", "lf", "internet_use"]).size().unstack([1, 2]).fillna(0)
M2 = sorted(n.index[(n >= 100).all(axis=1)])
M30 = sorted(n.index[(n >= 30).all(axis=1)])
print(f"economies with all four cells >= 100 (M2): {len(M2)}; >= 30: {len(M30)}")
if len(M2) < 30:
    raise SystemExit("ABORT: M2 set < 30")


def wm(v, w):
    m = v.notna()
    return float(np.average(v[m], weights=w[m])) if m.any() else float("nan")


def Dstat(t, col="form"):
    r = {}
    for lf in (0, 1):
        for k in (0, 1):
            s = t[(t["lf"] == lf) & (t["internet_use"] == k)]
            r[(lf, k)] = 100 * wm(s[col], s["wgt"])
    return (r[(1, 1)] - r[(0, 1)]) - (r[(1, 0)] - r[(0, 0)]), r


def lo_(p):
    p = np.clip(p / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


grpd = {e: t for e, t in d.groupby("economycode")}
Dp, cells = Dstat(d)
print("\nPOOLED cells (SEEN in U70; earns nothing):")
for (lf, k), v in cells.items():
    print(f"  in-LF {lf} internet {k}: {v:6.2f}%  (n {len(d[(d['lf'] == lf) & (d['internet_use'] == k)]):,})")
print(f"  pooled D (online - offline) {Dp:+.2f}")

print("\n" + "-" * 108)
print("PRIMARY — per-economy D_e on the M2 economies")
print("-" * 108)
pe = pd.Series({e: Dstat(grpd[e])[0] for e in M2})
med = float(pe.median())
bm = [float(np.median(pe.values[rng.integers(0, len(pe), len(pe))])) for _ in range(N_BOOT)]
mlo, mhi = np.percentile(bm, [2.5, 97.5])
br = float((pe > 0).mean())
print(f"  median D_e {med:+.2f} [{mlo:+.2f}, {mhi:+.2f}]   mean {pe.mean():+.2f}   breadth D_e > 0 in {(pe > 0).sum()} "
      f"of {len(pe)} ({br:.0%})   IQR {pe.quantile(.25):+.2f} to {pe.quantile(.75):+.2f}")
age = pd.to_numeric(d["age"], errors="coerce")
d["ageb"] = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=False)
c2 = d.dropna(subset=["ageb", "educ"]).copy()
c2["cell"] = c2["economycode"] + "_" + c2["lf"].astype(str) + "_" + c2["ageb"].astype(int).astype(str) + "_" \
    + c2["educ"].astype(str)


def reweight(t):
    off = t[t["internet_use"] == 0].groupby("cell")["wgt"].sum()
    on = t[t["internet_use"] == 1].groupby("cell")["wgt"].sum()
    ratio = (off / on).reindex(t["cell"]).values
    t = t.assign(wgt=np.where(t["internet_use"] == 1, t["wgt"] * ratio, t["wgt"]))
    return t[np.isfinite(t["wgt"]) & (t["wgt"] > 0)]


c3 = reweight(c2)
Drw = Dstat(c3)[0]
g2 = {e: t for e, t in c3.groupby("economycode")}
ecos = np.array(sorted(g2))
bs = []
for _ in range(N_BOOT):
    pick = ecos[rng.integers(0, len(ecos), len(ecos))]
    bs.append(Dstat(pd.concat([g2[e] for e in pick]))[0])
rlo, rhi = np.nanpercentile(bs, [2.5, 97.5])
print(f"  composition twin: re-weighted pooled D {Drw:+.2f} [{rlo:+.2f}, {rhi:+.2f}] (n {len(c3):,}, {len(ecos)} "
      f"economies; unadjusted on the same complete case {Dstat(c2)[0]:+.2f})")
conds = {"median>=5": med >= BAR, "CI lower>0": mlo > 0, "breadth>=60%": br >= 0.60,
         "twin>=2.5 & CI>0": Drw >= 2.5 and rlo > 0, "M3": m3}
print("  conditions: " + "; ".join(f"{k} {v}" for k, v in conds.items()))
keep = all(conds.values())
opp = med <= -BAR and mhi < 0
verdict = "KEEP" if keep else "DISCARD (OPPOSITE)" if opp else "DISCARD"
print(f"VERDICT (primary): {verdict}")
dd = med - Dp
pred = "HIT" if dd <= -1.0 else "MISS" if dd >= 1.0 else "UNINFORMATIVE"
print(f"PREDICTION: median D_e {med:+.2f} - pooled {Dp:+.2f} = {dd:+.2f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
pe30 = pd.Series({e: Dstat(grpd[e])[0] for e in M30})
print(f"SEC1 sub-M2 (all cells >= 30, n {len(pe30)}): median {pe30.median():+.2f}; D_e > 0 in {(pe30 > 0).mean():.0%}")
pw_ = POPC.reindex(pe.index)
okp = pw_.notna()
print(f"SEC2 pop-weighted mean D_e on M2 (n {okp.sum()}): {np.average(pe[okp], weights=pw_[okp]):+.2f}; Kish neff "
      f"{pw_[okp].sum() ** 2 / (pw_[okp] ** 2).sum():.2f}")


def Dlog(t):
    _, r = Dstat(t)
    return (lo_(r[(1, 1)]) - lo_(r[(0, 1)])) - (lo_(r[(1, 0)]) - lo_(r[(0, 0)]))


pl = pd.Series({e: Dlog(grpd[e]) for e in M2})
print(f"SEC3 ratio scale: median log-odds D_e {pl.median():+.3f}; > 0 in {(pl > 0).mean():.0%}")
for nm, q in (("poorest 40%", d["inc_q"] <= 2), ("richest 60%", d["inc_q"] >= 3)):
    print(f"SEC4 pooled D within {nm}: {Dstat(d[q])[0]:+.2f}")
pb = pd.Series({e: -Dstat(grpd[e], "borrowed")[0] for e in M2})
print(f"SEC5 same per-economy contrast on `borrowed` (U70 sign convention offline - online), M2 here: median "
      f"{pb.median():+.2f}")
print("SEC6 per-economy cell rates on M2 (median %): " + ", ".join(
    f"LF{lf}/net{k} {pd.Series({e: Dstat(grpd[e])[1][(lf, k)] for e in M2}).median():.1f}"
    for lf in (0, 1) for k in (0, 1)))
pe30.rename("D_e").to_frame().assign(M2=lambda t: t.index.isin(M2)).round(3).to_csv("u71_economies.csv")
print("\nwrote u71_economies.csv")
