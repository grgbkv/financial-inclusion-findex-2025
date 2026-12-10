"""U62 — is U61's unmatched rural account deficit larger where rural adults lag most in internet use? 2024 (slot 2).
Registered 2026-10-18 BEFORE running (agenda 63.2). Subject parent U61 (chain U61 -> U62, position 2 of 3).

SET: U61 M2 developing economies (both urbanicity cells >= 100) with both country-file 2024 urbanicity internet cells.
Y = R_pre (U61, pp); X = logit(internet urban) - logit(internet rural), country file 2024. Weights 2024 pop_adult.
VERDICT on the CROSS-HALF form: respondents split at random into halves within economy (seed 62, U61 complete case);
X^k = micro internet_use log-odds urbanicity gap in half k; Y^k = R_pre by U61's DFL (PRE) in half k;
r_split = mean(r(X^1,Y^2), r(X^2,Y^1)). KEEP iff r_split_w >= +0.30 AND r_split_u >= +0.30; 2,000-draw economy
bootstrap (halves fixed) CI lower > 0 both; G6 on r_split_w sign + E4 retention >= 0.5. OPPOSITE both <= -0.30.
PREDICTION: full-sample partial r_u | logit national internet 2024 retains >= 0.5 x raw r_u (MISS if |raw| < 0.10).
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
rng = np.random.default_rng(62)
PRE = ["ageb", "educ", "female"]
DOWN = ["inc_q", "emp_in", "internet_use"]

print("=" * 108)
print("U62 — U61's unmatched rural account deficit vs the rural internet-use gap, developing economies, 2024")
print("=" * 108)
print("B46 worked cell: A 1.5 logits / R +10pp, B 0.3 / +1, C 0.8 / +5 -> r POSITIVE -> 'rural adults lag most online, "
      "largest unmatched rural account deficit'.")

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
    return {"D": D, "R": D - A, "X": float(logit(nU) - logit(nR)), "netU": nU * 100, "netR": nR * 100}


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

# halves
H = {}
for eco in M2.index:
    g = cc[cc["economy"] == eco]
    h = rng.integers(0, 2, len(g))
    H[eco] = [cell_stats(g[h == k]) for k in (0, 1)]
X1 = pd.Series({e: H[e][0]["X"] for e in M2.index}); X2 = pd.Series({e: H[e][1]["X"] for e in M2.index})
Y1 = pd.Series({e: H[e][0]["R"] for e in M2.index}); Y2 = pd.Series({e: H[e][1]["R"] for e in M2.index})


def split_r(idx, w):
    a = np.asarray(idx)
    ww = w.loc[a].values
    return (0.5 * (rw(X1.loc[a], Y2.loc[a], ww) + rw(X2.loc[a], Y1.loc[a], ww)),
            0.5 * (ru(X1.loc[a], Y2.loc[a]) + ru(X2.loc[a], Y1.loc[a])))


print("\n" + "-" * 108)
print("PRIMARY — cross-half r_split(X internet gap, Y R_pre)")
print("-" * 108)
E = list(M2.index)
sw_, su_ = split_r(E, W)
arr = np.array(E)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    a, b = split_r(i, W)
    bw.append(a); bu.append(b)
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in E if e not in top5]
sd_w, sd_u = split_r(kp, W)
ret = sd_w / sw_ if sw_ != 0 else float("nan")
g6 = bool(np.sign(sd_w) == np.sign(sw_) and ret >= 0.5)
print(f"r_split_w {sw_:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_split_u {su_:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"  pairings: w {rw(X1, Y2, W):+.3f} / {rw(X2, Y1, W):+.3f};  u {ru(X1, Y2):+.3f} / {ru(X2, Y1):+.3f}")
print(f"G6/E4 top-5 ({', '.join(top5)}): r_split_w {sd_w:+.3f}, retention {ret:.2f}, ok {g6}; r_split_u {sd_u:+.3f}")
lw = sw_ >= BAR and ci(bw)[0] > 0 and g6
lu = su_ >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (sw_ <= -0.30 and su_ <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
x, y = M2["Xc"], M2["R_PRE"]
fw, fu = rw(x, y, W), ru(x, y)
print(f"NAIVE full-sample form (country X, U61 Y; diagnostic): r_w {fw:+.3f}  r_u {fu:+.3f}")
pu = ru(resid(x, [M2["Lnet"]]), resid(y, [M2["Lnet"]]))
pw_ = rw(resid(x, [M2["Lnet"]], W), resid(y, [M2["Lnet"]], W), W)
retp = pu / fu if fu != 0 else float("nan")
hit = abs(fu) >= 0.10 and retp >= 0.5
print(f"PREDICTION: partial r_u | logit national internet {pu:+.3f} (w {pw_:+.3f}), retention {retp:.2f} -> "
      f"{'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
for nm in ("D", "A_PRE", "R_FULL"):
    print(f"SEC{ {'D': 1, 'A_PRE': 1, 'R_FULL': 2}[nm] } X vs {nm}: w {rw(x, M2[nm], W):+.3f}  u {ru(x, M2[nm]):+.3f}")
print(f"SEC3 B13 pp twin X: w {rw(M2['Xpp'], y, W):+.3f}  u {ru(M2['Xpp'], y):+.3f}; median pp internet gap "
      f"{M2['Xpp'].median():+.2f}, median logit gap {x.median():+.3f}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC4 region-demeaned r_u {ru(dm(x), dm(y)):+.3f}")
loo_w = {e: rw(x.drop(e), y.drop(e), W.drop(e)) - fw for e in E}
loo_u = {e: ru(x.drop(e), y.drop(e)) - fu for e in E}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC5 B12 largest LOO (naive form): w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
sb = lambda r: 2 * r / (1 + r)
rx, ry = ru(X1, X2), ru(Y1, Y2)
print(f"SEC6 B53 split-half (n {len(E)}): X r {rx:+.3f} SB {sb(rx):+.3f};  Y=R_pre r {ry:+.3f} SB {sb(ry):+.3f}")
netU = pd.Series({e: np.average(cc[(cc.economy == e) & (cc.urb == 1)]["net"],
                                weights=cc[(cc.economy == e) & (cc.urb == 1)]["wgt"]) * 100 for e in E})
netR = pd.Series({e: np.average(cc[(cc.economy == e) & (cc.urb == 0)]["net"],
                                weights=cc[(cc.economy == e) & (cc.urb == 0)]["wgt"]) * 100 for e in E})
dev_ = pd.concat([(netU - codes.map(urb["urban"]).values).abs(), (netR - codes.map(urb["rural"]).values).abs()])
print(f"SEC7 M3 micro internet_use (complete case) vs country urbanicity internet cells: median |dev| "
      f"{dev_.median():.2f}pp, max {dev_.max():.2f}pp (complete-case base differs from the full base)")
out = M2[["code", "Xc", "Xpp", "R_PRE", "D", "A_PRE", "R_FULL", "Lnet", "pop24"]].copy()
out["X_h1"], out["X_h2"], out["R_h1"], out["R_h2"] = X1, X2, Y1, Y2
out.round(4).to_csv("u62_economies.csv")
print("\nwrote u62_economies.csv")
