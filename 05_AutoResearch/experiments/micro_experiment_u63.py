"""U63 — does U62's relation survive matching rural adults on income quintile too? 2024 (slot 2; agenda 64.3).
Registered 2026-10-19 BEFORE running. Subject parent U62 (chain U61 -> U62 -> U63, position 3 of 3, CAPPED).

SET: U62's set (U61 M2 developing economies with country urbanicity internet cells, 88). Halves = U62's halves exactly
(seed 62, same order). X^k = micro internet_use log-odds urbanicity gap in half k; Y^k = R_inc = D - A(PRE + inc_q)
by U61's DFL in half k. r_split = mean(r(X^1,Y^2), r(X^2,Y^1)). KEEP iff r_split_w >= +0.30 AND r_split_u >= +0.30;
2,000-draw economy bootstrap (halves fixed, seed 63) CI lower > 0 both; G6 on r_split_w sign + E4 retention >= 0.5.
OPPOSITE both <= -0.30. PREDICTION: r_split_u(R_inc) >= 0.5 x r_split_u(R_pre) on the same halves.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
CAP = 20.0
BAR = 0.30
rng = np.random.default_rng(62)  # halves: U62's draw sequence
brng = np.random.default_rng(63)
PRE = ["ageb", "educ", "female"]
DOWN = ["inc_q", "emp_in", "internet_use"]

print("=" * 108)
print("U63 — U62's relation with rural adults also matched on income quintile (R_inc), developing economies, 2024")
print("=" * 108)
print("B46 worked cell: A 1.5 logits / R_inc +7pp, B 0.3 / +1, C 0.8 / +3 -> r POSITIVE -> 'even income-matched, the "
      "unmatched rural deficit is largest where rural adults lag most online'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "urbanicity", "internet_use"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
vs = sorted(pd.Series(df["internet_use"].dropna().unique()).tolist())
if vs == [1, 2]:
    AFF = 1
elif vs == [0, 1]:
    AFF = 1
else:
    raise SystemExit(f"ABORT: internet_use value set {vs} not two-valued")
print(f"B30 internet_use scheme {'binary12' if vs == [1, 2] else 'binary01'}; affirmative code {AFF} "
      f"(derived; urbanicity 1 rural / 2 urban as U61)")
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "urbanicity", "ageb", "educ", "female"] + DOWN]
d = d.dropna(subset=["account", "urbanicity", "wgt"])
d["urb"] = (d["urbanicity"] == 2).astype(int)
cc = d.dropna(subset=PRE + DOWN).copy()
cc["net"] = (cc["internet_use"] == AFF).astype(float)
print(f"U61 complete case reproduced: {len(cc):,} respondents")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_rural(g, cols):
    X = design(g, cols)
    y = g["urb"].values
    sw = g["wgt"].values
    rur = y == 0
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = np.minimum(p[rur] / (1 - p[rur]), CAP)
    return float(np.average(g["account"].values[rur], weights=sw[rur] * odds))


def cell_stats(g):
    U, Rr = g[g["urb"] == 1], g[g["urb"] == 0]
    rU, rR = np.average(U["account"], weights=U["wgt"]), np.average(Rr["account"], weights=Rr["wgt"])
    nU, nR = np.average(U["net"], weights=U["wgt"]), np.average(Rr["net"], weights=Rr["wgt"])
    D = (rU - rR) * 100
    A = (rew_rural(g, PRE) - rR) * 100
    Ai = (rew_rural(g, PRE + ["inc_q"]) - rR) * 100
    return {"D": D, "R": D - A, "Ri": D - Ai, "X": float(logit(nU) - logit(nR))}


U61 = pd.read_csv("u61_economies.csv").set_index("economy")
M2 = U61[(U61["nU"] >= 100) & (U61["nR"] >= 100)].copy()
M2["R_FULL"] = M2["D"] - M2["A_FULL"]
print(f"U61 M2 developing set {len(M2)} (R_PRE column reproduced from D - A_PRE: max |diff| "
      f"{(M2['R_PRE'] - (M2['D'] - M2['A_PRE'])).abs().max():.4f})")
c24 = fx.countries[fx.countries["year"] == 2024]
urb = c24[c24["group"] == "urbanicity"].pivot_table(index="codewb", columns="group2", values="internet") * 100
allc = c24[c24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
POP, NET, REG = allc["pop_adult"], allc["internet"] * 100, allc["regionwb24_hi"]
M2 = M2[M2["code"].isin(urb.dropna().index) & M2["code"].map(POP).notna() & M2["code"].map(NET).notna()]
print(f"set with both country urbanicity internet cells, pop and national internet: n {len(M2)}; "
      f"lost {sorted(set(U61[(U61['nU'] >= 100) & (U61['nR'] >= 100)].index) - set(M2.index))}")
if len(M2) < 40:
    raise SystemExit("ABORT: set < 40")
codes = M2["code"]
M2["Xc"] = logit(codes.map(urb["urban"]).values / 100) - logit(codes.map(urb["rural"]).values / 100)
M2["Xpp"] = codes.map(urb["urban"]).values - codes.map(urb["rural"]).values
M2["pop24"] = codes.map(POP).values
M2["Lnet"] = logit(codes.map(NET).values / 100)
M2["reg"] = codes.map(REG).values
W = M2["pop24"]


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(v, Z, w=None):
    Z = np.column_stack([np.ones(len(v))] + [np.asarray(z, float) for z in Z])
    v = np.asarray(v, float)
    sw = np.ones(len(v)) if w is None else np.sqrt(np.asarray(w, float))
    b = np.linalg.lstsq(Z * sw[:, None], v * sw, rcond=None)[0]
    return v - Z @ b


POPALL = fx.pan_dev[fx.pan_dev["year"] == 2024]["pop_adult"]
print(f"Kish neff {kish(W):.2f} of {len(M2)}; parent pan_dev 2024 {kish(POPALL):.2f} of {len(POPALL)} (B25)")
L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "urbanicity") & L["sub"]]["code"]) & set(codes))
print(f"SEC8 B51 sub-100 2024 urbanicity cells in set: {len(SUB)} {SUB}")
print("SEC9 B50 n/a: the country urbanicity frame has one wave (2024); B53 split-half printed instead")

# halves (U62's exact sequence)
def halves(gen):
    out = {}
    for eco in M2.index:
        g = cc[cc["economy"] == eco]
        h = gen.integers(0, 2, len(g))
        out[eco] = [cell_stats(g[h == k]) for k in (0, 1)]
    return out


def series(Hd, key, k):
    return pd.Series({e: Hd[e][k][key] for e in M2.index})


def split_r(idx, w, X1, X2, Y1, Y2):
    a = np.asarray(idx)
    ww = w.loc[a].values
    return (0.5 * (rw(X1.loc[a], Y2.loc[a], ww) + rw(X2.loc[a], Y1.loc[a], ww)),
            0.5 * (ru(X1.loc[a], Y2.loc[a]) + ru(X2.loc[a], Y1.loc[a])))


H = halves(rng)
X1, X2 = series(H, "X", 0), series(H, "X", 1)
P1, P2 = series(H, "R", 0), series(H, "R", 1)
I1, I2 = series(H, "Ri", 0), series(H, "Ri", 1)
U62c = pd.read_csv("u62_economies.csv").set_index("economy")
print(f"U62 halves reproduced: max |X_h1 diff| {(X1 - U62c['X_h1'].reindex(X1.index)).abs().max():.4f}, "
      f"max |R_h1 diff| {(P1 - U62c['R_h1'].reindex(P1.index)).abs().max():.4f}")

print("\n" + "-" * 108)
print("PRIMARY — cross-half r_split(X internet gap, Y R_inc = D - A(PRE + inc_q))")
print("-" * 108)
E = list(M2.index)
sw_, su_ = split_r(E, W, X1, X2, I1, I2)
pw0, pu0 = split_r(E, W, X1, X2, P1, P2)
arr = np.array(E)
bw, bu, bdw, bdu = [], [], [], []
for _ in range(N_BOOT):
    i = arr[brng.integers(0, len(arr), len(arr))]
    a, b = split_r(i, W, X1, X2, I1, I2)
    c, d_ = split_r(i, W, X1, X2, P1, P2)
    bw.append(a); bu.append(b); bdw.append(c - a); bdu.append(d_ - b)
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in E if e not in top5]
sd_w, sd_u = split_r(kp, W, X1, X2, I1, I2)
ret = sd_w / sw_ if sw_ != 0 else float("nan")
g6 = bool(np.sign(sd_w) == np.sign(sw_) and ret >= 0.5)
print(f"r_split_w {sw_:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_split_u {su_:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"  pairings: w {rw(X1, I2, W):+.3f} / {rw(X2, I1, W):+.3f};  u {ru(X1, I2):+.3f} / {ru(X2, I1):+.3f}")
print(f"G6/E4 top-5 ({', '.join(top5)}): r_split_w {sd_w:+.3f}, retention {ret:.2f}, ok {g6}; r_split_u {sd_u:+.3f}")
lw = sw_ >= BAR and ci(bw)[0] > 0 and g6
lu = su_ >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (sw_ <= -0.30 and su_ <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
retp = su_ / pu0 if pu0 != 0 else float("nan")
print(f"PREDICTION: r_split_u(R_inc) {su_:+.3f} vs 0.5 x r_split_u(R_pre) {0.5 * pu0:+.3f} (retention {retp:.2f}) -> "
      f"{'HIT' if su_ >= 0.5 * pu0 else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 U62 reproduced on the same halves: r_split(R_pre) w {pw0:+.3f}  u {pu0:+.3f}")
print(f"SEC2 paired difference r_split(R_pre) - r_split(R_inc): w {pw0 - sw_:+.3f} [{ci(bdw)[0]:+.3f},{ci(bdw)[1]:+.3f}]"
      f"  u {pu0 - su_:+.3f} [{ci(bdu)[0]:+.3f},{ci(bdu)[1]:+.3f}]")
U61 = pd.read_csv("u61_economies.csv").set_index("economy")
M2["R_INC"] = U61.loc[M2.index, "D"] - U61.loc[M2.index, "A_PRE+inc_q"]
x, y = M2["Xc"], M2["R_INC"]
fw, fu = rw(x, y, W), ru(x, y)
print(f"SEC3 NAIVE full-sample form (country X, U61 D - A(PRE+inc_q)): r_w {fw:+.3f}  r_u {fu:+.3f}  "
      f"(R_pre naive: w {rw(x, M2['R_PRE'], W):+.3f} u {ru(x, M2['R_PRE']):+.3f})")
pu = ru(resid(x, [M2["Lnet"]]), resid(y, [M2["Lnet"]]))
pw_ = rw(resid(x, [M2["Lnet"]], W), resid(y, [M2["Lnet"]], W), W)
print(f"SEC4 naive partial | logit national internet 2024: w {pw_:+.3f}  u {pu:+.3f}")
ms = {"pre": [], "inc": []}
for sd in range(630, 640):
    Hs = halves(np.random.default_rng(sd))
    a1, a2 = series(Hs, "X", 0), series(Hs, "X", 1)
    for key, nm in (("R", "pre"), ("Ri", "inc")):
        ms[nm].append(split_r(E, W, a1, a2, series(Hs, key, 0), series(Hs, key, 1)))
for nm in ("pre", "inc"):
    v = np.array(ms[nm])
    print(f"SEC5 ten-split r_split R_{nm}: w mean {v[:, 0].mean():+.3f} [{v[:, 0].min():+.3f},{v[:, 0].max():+.3f}]  "
          f"u mean {v[:, 1].mean():+.3f} [{v[:, 1].min():+.3f},{v[:, 1].max():+.3f}]")
sb = lambda r: 2 * r / (1 + r)
ry = ru(I1, I2)
print(f"SEC6 B53 split-half R_inc (n {len(E)}): r {ry:+.3f} SB {sb(ry):+.3f}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC7 region-demeaned naive r_u {ru(dm(x), dm(y)):+.3f}")
loo_w = {e: rw(x.drop(e), y.drop(e), W.drop(e)) - fw for e in E}
loo_u = {e: ru(x.drop(e), y.drop(e)) - fu for e in E}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC8 B12 largest LOO (naive): w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_}); Kish {kish(W):.2f}")
inc = U61.loc[M2.index, "A_PRE+inc_q"] - U61.loc[M2.index, "A_PRE"]
print(f"SEC9 per-economy A increment of inc_q beyond PRE: median {inc.median():+.2f}pp, share > 0 {(inc > 0).mean():.3f}")
out = M2[["code", "Xc", "R_PRE", "R_INC", "Lnet", "pop24"]].copy()
out["X_h1"], out["X_h2"], out["Ri_h1"], out["Ri_h2"] = X1, X2, I1, I2
out.round(4).to_csv("u63_economies.csv")
print("\nwrote u63_economies.csv")
