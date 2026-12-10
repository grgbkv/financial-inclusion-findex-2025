"""U74 — across developing economies with material mobile money (2024 headline >= 10%), is U72's composition-matched
age gap in mobile-money ownership (G*_mob: 25+ minus 15-24 re-weighted to the 25+ female x educ x income-band mix)
larger where mobile money is more widespread? Registered 2026-11-04 BEFORE running (slot 2; micro; agenda 78.3; chain
U72 position 2). The naive full-sample r_u with the country headline (+0.31, U72 SEC8) is SEEN.

PRIMARY (B54 cross-half, sign POSITIVE): 10 seeds (74-83); within each economy respondents split in halves; X = micro
weighted account_mob rate, Y = G*_mob; r(X_A, Y_B) and r(X_B, Y_A) averaged; mean over seeds on both lenses (u; w =
2024 pop_adult). KEEP iff mean r_u >= +0.30 AND mean r_w >= +0.30, each with a 2,000-draw economy-bootstrap CI lower >
0 on seed 74, and weighted G6 sign + E4 retention >= 0.5 (seed 74). One lens -> keep-unweighted / keep-weighted.
OPPOSITE both <= -0.30. M3 median |dev| <= 1pp or DISCARD.
PREDICTION (B56, sep 0.05): naive full-sample r_u (micro X) - cross-half mean r_u >= +0.05 HIT; <= -0.05 MISS.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 0.30
SEEDS = list(range(74, 84))
brng = np.random.default_rng(74)

print("=" * 108)
print("U74 — matched mobile-money age gap vs mobile-money maturity, cross-half, developing 2024 micro")
print("=" * 108)
print("B46 worked cell: A mobile 15%, G*_mob -2; B 40%, +3; C 70%, +8 -> r POSITIVE -> 'where mobile money is more "
      "widespread, adults stand further ahead of comparable young people in holding it'.")
mi = Micro()
fx = Findex()
df = mi.df
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
INC, POPC, MOB = CT["incomegroupwb24"], CT["pop_adult"], CT["mobileaccount_t_d"] * 100
REG = CT["regionwb24_hi"] if "regionwb24_hi" in CT.columns else None
devc = set(CT.index[(INC != "High income") & MOB.notna()])
d0 = df[df["economycode"].isin(devc)][["economy", "economycode", "wgt", "age", "educ", "female", "inc_q",
                                        "account_mob", "account"]].copy()
d0["age"] = pd.to_numeric(d0["age"], errors="coerce")
d = d0.dropna(subset=["age", "educ", "female", "inc_q", "wgt"]).copy()
print(f"complete case {len(d):,} of {len(d0):,} ({1 - len(d) / len(d0):.2%} dropped)")
d["young"] = (d["age"] <= 24).astype(int)
d["cell"] = d["female"].astype(int).astype(str) + "_" + d["educ"].astype(int).astype(str) + "_" \
    + (d["inc_q"] >= 3).astype(int).astype(str)
n = d.groupby(["economycode", "young"]).size().unstack().fillna(0)
M2 = sorted(e for e in n.index[(n >= 100).all(axis=1)] if MOB.get(e, 0) >= 10)
print(f"M2 set: {len(M2)} (structural registered 63)")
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
        print(f"   {lab:10s} {mc:12s} vs age_cat {cc:18s}: n {len(dv)}, median |dev| {dv.median():.3f}")
m3 = all(m3ok)
print(f"   M3 ok {m3}")


def stats(t):
    """X = weighted account_mob rate; Gs = matched gap (U72 verbatim); G = raw gap."""
    a, y = t[t["young"] == 0], t[t["young"] == 1]
    aw, yw = a.groupby("cell")["wgt"].sum(), y.groupby("cell")["wgt"].sum()
    sup = aw.index.intersection(yw.index)
    a2 = a[a["cell"].isin(sup)]
    ratio = (aw.reindex(sup) / aw.reindex(sup).sum()) / (yw.reindex(sup) / yw.reindex(sup).sum())
    y2 = y[y["cell"].isin(sup)].assign(wgt=lambda s: s["wgt"] * ratio.reindex(s["cell"]).values)
    k = "account_mob"
    return (100 * wm(t[k], t["wgt"]), 100 * (wm(a2[k], a2["wgt"]) - wm(y2[k], y2["wgt"])),
            100 * (wm(a[k], a["wgt"]) - wm(y[k], y["wgt"])))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


grpd = {e: t for e, t in d.groupby("economycode")}
full = pd.DataFrame({e: stats(grpd[e]) for e in M2}, index=["X", "Gs", "G"]).T
W = POPC.reindex(M2).astype(float)
print(f"\nKish neff (pop_adult) {W.sum() ** 2 / (W ** 2).sum():.2f} of {len(W)}")
print(f"median X (micro mobile level) {full['X'].median():.1f}%; median G*_mob {full['Gs'].median():+.2f} "
      f"(U72: +2.41)")

halves = {}
for s in SEEDS:
    hr = np.random.default_rng(s)
    A, B = {}, {}
    for e in M2:
        t = grpd[e]
        m = hr.random(len(t)) < 0.5
        A[e], B[e] = stats(t[m]), stats(t[~m])
    halves[s] = (pd.DataFrame(A, index=["X", "Gs", "G"]).T, pd.DataFrame(B, index=["X", "Gs", "G"]).T)


def cross(hA, hB, idx, w, f, yk="Gs"):
    if w is None:
        return 0.5 * (f(hA.loc[idx, "X"], hB.loc[idx, yk]) + f(hB.loc[idx, "X"], hA.loc[idx, yk]))
    return 0.5 * (f(hA.loc[idx, "X"], hB.loc[idx, yk], w.loc[idx]) + f(hB.loc[idx, "X"], hA.loc[idx, yk], w.loc[idx]))


print("\n" + "-" * 108)
print("PRIMARY — cross-half r(X, G*_mob), mean over 10 seeds")
print("-" * 108)
cu = [cross(*halves[s], M2, None, ru) for s in SEEDS]
cw = [cross(*halves[s], M2, W, rw) for s in SEEDS]
for s, a, b in zip(SEEDS, cu, cw):
    print(f"  seed {s}: r_u {a:+.3f}  r_w {b:+.3f}")
mu, mw = float(np.mean(cu)), float(np.mean(cw))
print(f"MEAN r_u {mu:+.3f} (range {min(cu):+.3f} to {max(cu):+.3f})   MEAN r_w {mw:+.3f} (range {min(cw):+.3f} to "
      f"{max(cw):+.3f})")
hA, hB = halves[74]
arr = np.array(M2)
bu, bw = [], []
for _ in range(N_BOOT):
    i = list(arr[brng.integers(0, len(arr), len(arr))])
    bu.append(cross(hA.reset_index(drop=True).set_axis(M2).loc[i].reset_index(drop=True),
                    hB.loc[i].reset_index(drop=True), list(range(len(i))), None, ru))
    bw.append(cross(hA.loc[i].reset_index(drop=True), hB.loc[i].reset_index(drop=True), list(range(len(i))),
                    W.loc[i].reset_index(drop=True), rw))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
print(f"bootstrap CI (seed 74 split, 2,000 economy draws): r_u [{ci(bu)[0]:+.3f}, {ci(bu)[1]:+.3f}]  r_w "
      f"[{ci(bw)[0]:+.3f}, {ci(bw)[1]:+.3f}]  (seed-74 point: u {cu[0]:+.3f} w {cw[0]:+.3f})")
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in M2 if e not in top5]
r_drop = cross(hA, hB, kp, W, rw)
ret = r_drop / cw[0] if cw[0] != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(cw[0]) and ret >= 0.5)
print(f"G6/E4 (seed 74): top-5 {', '.join(top5)}; r_w without {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u "
      f"without {cross(hA, hB, kp, None, ru):+.3f}")
lu = mu >= BAR and ci(bu)[0] > 0
lw = mw >= BAR and ci(bw)[0] > 0 and g6
print(f"lens passes: u {lu}  w {lw}   M3 {m3}")
verdict = ("DISCARD (M3)" if not m3 else "KEEP" if lu and lw else "KEEP-UNWEIGHTED" if lu else "KEEP-WEIGHTED" if lw
           else "DISCARD (OPPOSITE)" if (mu <= -BAR and mw <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
nu = ru(full["X"], full["Gs"])
sep = nu - mu
pred = "HIT" if sep >= 0.05 else "MISS" if sep <= -0.05 else "UNINFORMATIVE"
print(f"PREDICTION (attenuation, sep 0.05): naive r_u {nu:+.3f} - cross-half mean {mu:+.3f} = {sep:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 naive full-sample: r_u {nu:+.3f}  r_w {rw(full['X'], full['Gs'], W):+.3f}; with country headline "
      f"(SEEN +0.31): r_u {ru(MOB.reindex(M2), full['Gs']):+.3f}")
rl = lambda k: float(np.mean([ru(halves[s][0][k], halves[s][1][k]) for s in SEEDS]))
for k, lab in (("Gs", "G*_mob"), ("X", "X mobile level")):
    r = rl(k)
    print(f"SEC2 B53 split-half reliability of {lab} (mean over seeds) {r:+.3f}, Spearman-Brown {2 * r / (1 + r):+.3f}")
sp = float(np.mean([0.5 * (halves[s][0]["X"].corr(halves[s][1]["Gs"], method="spearman")
                           + halves[s][1]["X"].corr(halves[s][0]["Gs"], method="spearman")) for s in SEEDS]))
print(f"SEC3 Spearman cross-half mean {sp:+.3f}")
if REG is not None:
    rg = REG.reindex(M2)
    dmn = lambda v: v - v.groupby(rg.values).transform("mean")
    rd = float(np.mean([0.5 * (ru(dmn(halves[s][0]["X"]), dmn(halves[s][1]["Gs"]))
                               + ru(dmn(halves[s][1]["X"]), dmn(halves[s][0]["Gs"]))) for s in SEEDS]))
    print(f"SEC4 region-demeaned cross-half r_u mean {rd:+.3f}  (regions {rg.nunique()})")
loo = {e: ru(full["X"].drop(e), full["Gs"].drop(e)) - nu for e in M2}
be = max(loo, key=lambda k: abs(loo[k]))
print(f"SEC5 B12 largest LOO on naive r_u: {loo[be]:+.3f} ({be})")
cr = float(np.mean([cross(*halves[s], M2, None, ru, yk="G") for s in SEEDS]))
print(f"SEC6 raw (unmatched) G_mob cross-half r_u mean {cr:+.3f}")
terc = pd.qcut(full["X"], 3, labels=["low", "mid", "high"])
print("SEC7 G*_mob median by mobile-level tercile: " + ", ".join(
    f"{t} (X {full['X'][terc == t].median():.0f}%) {full['Gs'][terc == t].median():+.2f}" for t in ["low", "mid", "high"]))
full.round(3).to_csv("u74_economies.csv")
print("\nwrote u74_economies.csv")
