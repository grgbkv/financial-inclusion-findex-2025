"""U65 — is U64's unmatched income account gap (R_pre) largest where the poorest 40% lag the richest 60% most in
internet use? 2024 micro (slot 2; agenda 67.3). Registered 2026-10-22 BEFORE running. Subject parent U64 (chain
U64 -> U65, position 2 of 3); U62/U63 cross-half as METHOD.

SET: U64 M2 developing set (both income cells >= 100) with 2024 pop_adult. Within economy, random halves. X^k = micro
internet_use log-odds gap (rich - poor) in half k; Y^k = R_pre = D - A(PRE) by U64's DFL in half k.
r_split = mean(r(X^1,Y^2), r(X^2,Y^1)). B54: verdict on the MEAN over seeds 650-659.
KEEP iff mean r_split_w >= +0.30 AND mean r_split_u >= +0.30; 2,000-draw economy bootstrap on seed 650 (bootstrap seed
65) CI lower > 0 both; G6 on seed 650 sign + E4 retention >= 0.5. OPPOSITE both means <= -0.30.
PREDICTION: mean r_split_u < U63 SEC5 ten-split R_pre unweighted mean (+0.338).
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
SEEDS = list(range(650, 660))
brng = np.random.default_rng(65)
PRE = ["ageb", "educ", "female"]
DOWN = ["emp_in", "internet_use"]
U62_REF = 0.338  # u63_run.txt SEC5 ten-split r_split R_pre, u mean

print("=" * 108)
print("U65 — U64's residual income account gap (R_pre) vs the income internet-use gap, cross-half, developing, 2024")
print("=" * 108)
print("B46 worked cell: A 1.5 logits / R_pre +14pp, B 0.3 / +5, C 0.8 / +9 -> r POSITIVE -> 'the unmatched income "
      "account gap is widest where the poorest 40% lag most online'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "inc_q", "internet_use"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
vs = sorted(pd.Series(df["internet_use"].dropna().unique()).tolist())
if vs not in ([0, 1], [1, 2]):
    raise SystemExit(f"ABORT: internet_use value set {vs} not two-valued")
AFF = 1
print(f"B30 internet_use scheme {'binary12' if vs == [1, 2] else 'binary01'}; affirmative code {AFF}")
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "inc_q", "ageb", "educ", "female"] + DOWN]
d = d.dropna(subset=["account", "inc_q", "wgt"])
d["urb"] = (d["inc_q"] >= 3).astype(int)  # 1 = richest 60%, 0 = poorest 40% (U64 convention)
cc = d.dropna(subset=PRE + DOWN).copy()
cc["net"] = (cc["internet_use"] == AFF).astype(float)
print(f"U64 complete case reproduced: {len(cc):,} respondents")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_poor(g, cols):
    X = design(g, cols)
    y = g["urb"].values
    sw = g["wgt"].values
    poor = y == 0
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = np.minimum(p[poor] / (1 - p[poor]), CAP)
    return float(np.average(g["account"].values[poor], weights=sw[poor] * odds))


def cell_stats(g):
    U, Rr = g[g["urb"] == 1], g[g["urb"] == 0]
    rU, rR = np.average(U["account"], weights=U["wgt"]), np.average(Rr["account"], weights=Rr["wgt"])
    nU, nR = np.average(U["net"], weights=U["wgt"]), np.average(Rr["net"], weights=Rr["wgt"])
    D = (rU - rR) * 100
    A = (rew_poor(g, PRE) - rR) * 100
    return {"D": D, "R": D - A, "X": float(logit(nU) - logit(nR))}


U64 = pd.read_csv("u64_economies.csv").set_index("economy")
M2 = U64[(U64["inc"] != "High income") & (U64["nU"] >= 100) & (U64["nR"] >= 100)].copy()
c24 = fx.countries[fx.countries["year"] == 2024]
allc = c24[c24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
POP, NET, REG = allc["pop_adult"], allc["internet"] * 100, allc["regionwb24_hi"]
incn = c24[c24["group"] == "income"].pivot_table(index="codewb", columns="group2", values="internet") * 100
n_before = len(M2)
M2 = M2[M2["code"].map(POP).notna()]
print(f"U64 M2 developing set {n_before}; with 2024 pop_adult n {len(M2)}")
if len(M2) < 40:
    raise SystemExit("ABORT: set < 40")
codes = M2["code"]
M2["pop24"] = codes.map(POP).values
M2["Lnet"] = logit(codes.map(NET).values / 100)
M2["reg"] = codes.map(REG).values
M2["Xc"] = logit(codes.map(incn.get("richest 60%")).values / 100) - logit(codes.map(incn.get("poorest 40%")).values / 100)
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
SUB = sorted(set(L[(L["axis"] == "income") & L["sub"]]["code"]) & set(codes))
print(f"SEC8 B51 sub-100 2024 income cells in set: {len(SUB)} {SUB}")
E = list(M2.index)
GRP = {eco: cc[cc["economy"] == eco] for eco in E}


def halves(gen):
    out = {}
    for eco in E:
        g = GRP[eco]
        h = gen.integers(0, 2, len(g))
        out[eco] = [cell_stats(g[h == k]) for k in (0, 1)]
    return out


def series(Hd, key, k):
    return pd.Series({e: Hd[e][k][key] for e in E})


def split_r(idx, w, X1, X2, Y1, Y2):
    a = np.asarray(idx)
    ww = w.loc[a].values
    return (0.5 * (rw(X1.loc[a], Y2.loc[a], ww) + rw(X2.loc[a], Y1.loc[a], ww)),
            0.5 * (ru(X1.loc[a], Y2.loc[a]) + ru(X2.loc[a], Y1.loc[a])))


print("\n" + "-" * 108)
print("PRIMARY — ten-seed mean cross-half r_split(X income internet gap, Y R_pre)  [B54]")
print("-" * 108)
per, H0 = [], None
for sd in SEEDS:
    Hs = halves(np.random.default_rng(sd))
    if H0 is None:
        H0 = Hs
    per.append(split_r(E, W, series(Hs, "X", 0), series(Hs, "X", 1), series(Hs, "R", 0), series(Hs, "R", 1)))
per = np.array(per)
mw, mu = per[:, 0].mean(), per[:, 1].mean()
print("per-seed r_split w/u: " + "  ".join(f"{s}:{a:+.3f}/{b:+.3f}" for s, (a, b) in zip(SEEDS, per)))
print(f"ten-seed MEAN r_split_w {mw:+.3f} [range {per[:, 0].min():+.3f},{per[:, 0].max():+.3f}]   "
      f"r_split_u {mu:+.3f} [range {per[:, 1].min():+.3f},{per[:, 1].max():+.3f}]")
X1, X2 = series(H0, "X", 0), series(H0, "X", 1)
Y1, Y2 = series(H0, "R", 0), series(H0, "R", 1)
D1, D2 = series(H0, "D", 0), series(H0, "D", 1)
s0w, s0u = split_r(E, W, X1, X2, Y1, Y2)
arr = np.array(E)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[brng.integers(0, len(arr), len(arr))]
    a, b = split_r(i, W, X1, X2, Y1, Y2)
    bw.append(a); bu.append(b)
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in E if e not in top5]
sd_w, sd_u = split_r(kp, W, X1, X2, Y1, Y2)
ret = sd_w / s0w if s0w != 0 else float("nan")
g6 = bool(np.sign(sd_w) == np.sign(s0w) and ret >= 0.5)
print(f"FIRST SEED (650) r_split_w {s0w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_split_u {s0u:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  (bootstrap on the first registered seed; it does not resample the split)")
print(f"  pairings: w {rw(X1, Y2, W):+.3f} / {rw(X2, Y1, W):+.3f};  u {ru(X1, Y2):+.3f} / {ru(X2, Y1):+.3f}")
print(f"G6/E4 top-5 ({', '.join(top5)}): r_split_w {sd_w:+.3f}, retention {ret:.2f}, ok {g6}; r_split_u {sd_u:+.3f}")
lw = mw >= BAR and ci(bw)[0] > 0 and g6
lu = mu >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (mw <= -0.30 and mu <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
print(f"PREDICTION: mean r_split_u {mu:+.3f} vs U62/U63 urbanicity ten-split R_pre u mean {U62_REF:+.3f} -> "
      f"{'HIT' if mu < U62_REF else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
Xf = pd.Series({e: float(logit(np.average(GRP[e].loc[GRP[e]['urb'] == 1, 'net'], weights=GRP[e].loc[GRP[e]['urb'] == 1, 'wgt']))
                         - logit(np.average(GRP[e].loc[GRP[e]['urb'] == 0, 'net'], weights=GRP[e].loc[GRP[e]['urb'] == 0, 'wgt'])))
                for e in E})
y = M2["R_PRE"]
fw, fu = rw(Xf, y, W), ru(Xf, y)
okc = M2["Xc"].notna()
print(f"SEC1 NAIVE full-sample (micro X, U64 R_pre): r_w {fw:+.3f}  r_u {fu:+.3f};  country-file income internet X "
      f"(n {okc.sum()}): r_w {rw(M2.loc[okc, 'Xc'], y[okc], W[okc]):+.3f}  r_u {ru(M2.loc[okc, 'Xc'], y[okc]):+.3f} (unread, B54)")
print(f"SEC2 naive partial | logit national internet 2024: w {rw(resid(Xf, [M2['Lnet']], W), resid(y, [M2['Lnet']], W), W):+.3f}"
      f"  u {ru(resid(Xf, [M2['Lnet']]), resid(y, [M2['Lnet']])):+.3f}")
p_u = 0.5 * (ru(resid(X1, [D2]), resid(Y2, [D2])) + ru(resid(X2, [D1]), resid(Y1, [D1])))
p_w = 0.5 * (rw(resid(X1, [D2], W), resid(Y2, [D2], W), W) + rw(resid(X2, [D1], W), resid(Y1, [D1], W), W))
rdu = 0.5 * (ru(X1, D2) + ru(X2, D1))
print(f"SEC3 cross-half partial | raw gap D (seed 650): w {p_w:+.3f}  u {p_u:+.3f};  cross-half r(X, D) u {rdu:+.3f}")
sb = lambda r: 2 * r / (1 + r)
rx, ry = ru(X1, X2), ru(Y1, Y2)
print(f"SEC4 B53 split-half (seed 650): X r {rx:+.3f} SB {sb(rx):+.3f};  R_pre r {ry:+.3f} SB {sb(ry):+.3f}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC5 region-demeaned naive r_u {ru(dm(Xf), dm(y)):+.3f}")
loo_w = {e: rw(Xf.drop(e), y.drop(e), W.drop(e)) - fw for e in E}
loo_u = {e: ru(Xf.drop(e), y.drop(e)) - fu for e in E}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC6 B12 largest LOO (naive): w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
print(f"SEC7 Kish neff {kish(W):.2f} of {len(E)}; median income internet gap {Xf.median():+.3f} logits, share > 0 "
      f"{(Xf > 0).mean():.3f}")
out = M2[["code", "D", "R_PRE", "Xc", "Lnet", "pop24"]].copy()
out["X_full"], out["X_h1"], out["X_h2"], out["R_h1"], out["R_h2"] = Xf, X1, X2, Y1, Y2
out.round(4).to_csv("u65_economies.csv")
print("\nwrote u65_economies.csv")
