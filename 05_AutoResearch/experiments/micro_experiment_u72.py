"""U72 — within developing economies with material mobile money (2024 headline mobileaccount_t_d >= 10%), is the age
gap (25+ minus 15-24) in mobile-money account ownership near zero after matching the young to adults' sex x education
x income-band mix, while the matched any-account age gap is clearly positive? Registered 2026-11-02 BEFORE running
(slot 2; micro; agenda 77.2 = v20 item 54; new chain, position 1).

Per economy e (raw wgt within e): G_k = rate(k | 25+) - rate(k | 15-24); G*_k = same with 15-24 re-weighted to the 25+
female x educ x inc band mix (12 cells, common support). PRIMARY on the M2 set (both age cells >= 100; floor 40):
KEEP iff (a) bootstrap CI (2,000, seed 72) of median G*_mob inside (-5, +5); (b) median (G*_any - G*_mob) >= +5 with
CI lower > 0; (c) G*_any > G*_mob in >= 60%; (d) M3 on account_mob / account, headline and age cells, median |dev| <= 1.
OPPOSITE: median G*_mob >= +5 with CI lower > 0. PREDICTION (B56, sep 1.0pp): median G*_mob - median G_mob >= +1 HIT.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 5.0
rng = np.random.default_rng(72)
K = ["account_mob", "account", "account_fin"]

print("=" * 108)
print("U72 — composition-matched age gap on mobile-money vs any account, per economy, developing 2024 micro")
print("=" * 108)
mi = Micro()
fx = Findex()
df = mi.df
for c in ["age", "educ", "female", "inc_q"] + K:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())[:8]}  null {df[c].isna().sum()}")
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
INC, POPC, MOB = CT["incomegroupwb24"], CT["pop_adult"], CT["mobileaccount_t_d"] * 100
devc = set(CT.index[(INC != "High income") & MOB.notna()])
d0 = df[df["economycode"].isin(devc)][["economy", "economycode", "wgt", "age", "educ", "female", "inc_q"] + K].copy()
d0["age"] = pd.to_numeric(d0["age"], errors="coerce")
d = d0.dropna(subset=["age", "educ", "female", "inc_q", "wgt"]).copy()
print(f"developing with a 2024 mobile cell, in micro: {d0['economycode'].nunique()}; complete case {len(d):,} of "
      f"{len(d0):,} ({1 - len(d) / len(d0):.2%} dropped)")
d["young"] = (d["age"] <= 24).astype(int)
d["cell"] = d["female"].astype(int).astype(str) + "_" + d["educ"].astype(int).astype(str) + "_" \
    + (d["inc_q"] >= 3).astype(int).astype(str)
n = d.groupby(["economycode", "young"]).size().unstack().fillna(0)
mat = set(MOB.index[MOB >= 10])
M2 = sorted(e for e in n.index[(n >= 100).all(axis=1)] if e in mat)
SUB = sorted(e for e in n.index[(n >= 100).all(axis=1)] if 5 <= MOB.get(e, 0) < 10)
print(f"M2 set (mobile >= 10%, both age cells >= 100): {len(M2)} (structural registered: 63); sub-floor 5-10%: "
      f"{len(SUB)}")
if len(M2) < 40:
    raise SystemExit("ABORT: M2 set < 40")


def wm(v, w):
    m = v.notna()
    return float(np.average(v[m], weights=w[m])) if m.any() else float("nan")


print("\nM3 (B62) — micro vs country file, 2024, on the M2 set:")
m3ok = []
for mc, cc in (("account_mob", "mobileaccount_t_d"), ("account", "account_t_d")):
    t = d0[d0["economycode"].isin(M2)].groupby("economycode").apply(lambda s: 100 * wm(s[mc], s["wgt"]))
    dv = (t - CT[cc].reindex(t.index) * 100).abs().dropna()
    m3ok.append(dv.median() <= 1.0)
    print(f"   headline {mc:12s} vs {cc:18s}: n {len(dv)}, median |dev| {dv.median():.3f}, max {dv.max():.3f}")
    ag = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "age_cat")]
    for lab, yv in (("ages 15-24", 1), ("age 25+", 0)):
        cv = ag[ag["group2"] == lab].drop_duplicates("codewb").set_index("codewb")[cc] * 100
        sub = d0[d0["economycode"].isin(M2) & ((d0["age"] <= 24) == bool(yv))]
        t = sub.groupby("economycode").apply(lambda s: 100 * wm(s[mc], s["wgt"]))
        dv = (t - cv.reindex(t.index)).abs().dropna()
        m3ok.append(len(dv) > 0 and dv.median() <= 1.0)
        print(f"   {lab:10s} {mc:12s} vs age_cat {cc:18s}: n {len(dv)}, median |dev| {dv.median():.3f}, "
              f"max {dv.max():.3f}")
m3 = all(m3ok)
print(f"   M3 ok {m3}")


def gaps(t):
    a, y = t[t["young"] == 0], t[t["young"] == 1]
    aw = a.groupby("cell")["wgt"].sum()
    yw = y.groupby("cell")["wgt"].sum()
    sup = aw.index.intersection(yw.index)
    lost = 1 - aw.reindex(sup).sum() / aw.sum()
    a2 = a[a["cell"].isin(sup)]
    ratio = (aw.reindex(sup) / aw.reindex(sup).sum()) / (yw.reindex(sup) / yw.reindex(sup).sum())
    y2 = y[y["cell"].isin(sup)].assign(wgt=lambda s: s["wgt"] * ratio.reindex(s["cell"]).values)
    out = {"lost": lost}
    for k in K:
        out[f"G_{k}"] = 100 * (wm(a[k], a["wgt"]) - wm(y[k], y["wgt"]))
        out[f"Gs_{k}"] = 100 * (wm(a2[k], a2["wgt"]) - wm(y2[k], y2["wgt"]))
    return out


grpd = {e: t for e, t in d.groupby("economycode")}
pe = pd.DataFrame({e: gaps(grpd[e]) for e in M2}).T
pe["diff"] = pe["Gs_account"] - pe["Gs_account_mob"]
print(f"\ncommon support: median adult weight dropped {pe['lost'].median():.2%}, max {pe['lost'].max():.2%}")

print("\n" + "-" * 108)
print("B61 — pooled, raw per-economy median, matched per-economy median (PRIMARY = matched median)")
print("-" * 108)
dm = d[d["economycode"].isin(M2)]
pool = gaps(dm.assign(cell=dm["economycode"] + "_" + dm["cell"]))
for k in K:
    print(f"  {k:12s} pooled raw {pool[f'G_{k}']:+6.2f} | pooled matched {pool[f'Gs_{k}']:+6.2f} | per-economy "
          f"median raw {pe[f'G_{k}'].median():+6.2f} | matched {pe[f'Gs_{k}'].median():+6.2f}")


def bmed(v):
    v = np.asarray(v)
    b = [np.median(v[rng.integers(0, len(v), len(v))]) for _ in range(N_BOOT)]
    return np.percentile(b, [2.5, 97.5])


mm = float(pe["Gs_account_mob"].median())
mlo, mhi = bmed(pe["Gs_account_mob"])
dd = float(pe["diff"].median())
dlo, dhi = bmed(pe["diff"])
br = float((pe["diff"] > 0).mean())
print("\nPRIMARY")
print(f"  (a) median G*_mob {mm:+.2f} [{mlo:+.2f}, {mhi:+.2f}]   inside (-5,+5): {mlo > -BAR and mhi < BAR}")
print(f"  (b) median G*_any - G*_mob {dd:+.2f} [{dlo:+.2f}, {dhi:+.2f}]   >= +5 & CI>0: {dd >= BAR and dlo > 0}")
print(f"  (c) breadth G*_any > G*_mob {int((pe['diff'] > 0).sum())} of {len(pe)} ({br:.0%})   >= 60%: {br >= 0.60}")
print(f"  (d) M3 {m3}")
keep = (mlo > -BAR and mhi < BAR) and (dd >= BAR and dlo > 0) and br >= 0.60 and m3
opp = mm >= BAR and mlo > 0
print(f"VERDICT (primary): {'KEEP' if keep else 'DISCARD (OPPOSITE)' if opp else 'DISCARD'}")
sep = mm - float(pe["G_account_mob"].median())
pred = "HIT" if sep >= 1.0 else "MISS" if sep <= -1.0 else "UNINFORMATIVE"
print(f"PREDICTION: median G*_mob {mm:+.2f} - median G_mob {pe['G_account_mob'].median():+.2f} = {sep:+.2f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
g2 = {e: grpd[e].assign(cell=e + "_" + grpd[e]["cell"]) for e in M2}
ecos = np.array(M2)
bs = []
for _ in range(N_BOOT):
    pick = ecos[rng.integers(0, len(ecos), len(ecos))]
    bs.append(gaps(pd.concat([g2[e] for e in pick]))["Gs_account_mob"])
lo_, hi_ = np.percentile(bs, [2.5, 97.5])
print(f"SEC1 pooled matched G*_mob {pool['Gs_account_mob']:+.2f}, economy-cluster CI [{lo_:+.2f}, {hi_:+.2f}]")
w = POPC.reindex(pe.index)
print(f"SEC2 pop-weighted mean G*_mob {np.average(pe['Gs_account_mob'], weights=w):+.2f}; G*_any "
      f"{np.average(pe['Gs_account'], weights=w):+.2f}; Kish neff {w.sum() ** 2 / (w ** 2).sum():.2f} (n {len(w)})")
print(f"SEC3 account_fin: median G {pe['G_account_fin'].median():+.2f}, matched {pe['Gs_account_fin'].median():+.2f}")
print(f"SEC4 |G*_mob| < 5 in {(pe['Gs_account_mob'].abs() < 5).mean():.0%}; G*_mob > 0 in "
      f"{(pe['Gs_account_mob'] > 0).mean():.0%}; IQR {pe['Gs_account_mob'].quantile(.25):+.2f} to "
      f"{pe['Gs_account_mob'].quantile(.75):+.2f}")
top = pe["Gs_account_mob"].abs().sort_values(ascending=False).index[:5]
print("SEC5 largest |G*_mob|: " + ", ".join(f"{e} {pe.loc[e, 'Gs_account_mob']:+.1f} (mobile {MOB[e]:.0f}%)"
                                             for e in top))
hr = np.random.default_rng(7272)
h1, h2 = {}, {}
for e in M2:
    t = g2[e]
    m = hr.random(len(t)) < 0.5
    h1[e], h2[e] = gaps(t[m])["Gs_account_mob"], gaps(t[~m])["Gs_account_mob"]
rh = pd.Series(h1).corr(pd.Series(h2))
print(f"SEC6 split-half reliability of G*_mob across economies r {rh:+.3f}, Spearman-Brown {2 * rh / (1 + rh):+.3f}")
if SUB:
    ps = pd.Series({e: gaps(grpd[e])["Gs_account_mob"] for e in SUB})
    print(f"SEC7 sub-floor (mobile 5-10%, n {len(ps)}): median G*_mob {ps.median():+.2f} (labelled; not a claim)")
print(f"SEC8 correlation of G*_mob with headline mobile level across M2: r_u "
      f"{pe['Gs_account_mob'].corr(MOB.reindex(pe.index)):+.3f}")
pe.round(3).to_csv("u72_economies.csv")
print("\nwrote u72_economies.csv")
