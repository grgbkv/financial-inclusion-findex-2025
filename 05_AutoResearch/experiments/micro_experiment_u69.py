"""U69 — is U64's unmatched income account gap (R_pre) largest where unbanked adults most often name COST ("too
expensive", fin11c) as a reason for having no account? 2024 micro (slot 2; agenda 72.1). Registered 2026-10-27 BEFORE
running. Subject parent U64 (chain U64 -> U65 -> U69, position 3 of 3); U65 copied exactly except X.

IDENTIFICATION: micro fin11c / fin11b share coded 1 vs country fin11c / fin11b (all, 2024), two denominators; ABORT if
fin11c does not reproduce country fin11c within 1pp median on one denominator, or reproduces fin11b better.
SET: U64 M2 developing set (both income cells >= 100) with 2024 pop_adult AND >= 100 unbanked answering fin11c
(structural 50). Within economy, random halves. X^k = share citing cost among unbanked answering (pp), half k;
Y^k = R_pre = D - A(PRE) by U64's DFL in half k. r_split = mean(r(X^1,Y^2), r(X^2,Y^1)). B54: MEAN over seeds 690-699.
KEEP iff mean r_split_w >= +0.30 AND mean r_split_u >= +0.30; 2,000-draw economy bootstrap on seed 690 (bootstrap seed
69) CI lower > 0 both; G6 on seed 690 sign + E4 retention >= 0.5. OPPOSITE both means <= -0.30.
PREDICTION (B56): mean r_split_u(cost) - mean r_split_u(distance fin11b) >= +0.05 HIT; <= -0.05 MISS; else UNINFORMATIVE.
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
SEEDS = list(range(690, 700))
brng = np.random.default_rng(69)
PRE = ["ageb", "educ", "female"]
DOWN = ["emp_in", "internet_use"]

print("=" * 108)
print("U69 — U64's residual income account gap (R_pre) vs the unbanked cost barrier (fin11c), cross-half, developing, 2024")
print("=" * 108)
print("B46 worked cell: A cost 40% of unbanked / R_pre +14pp, B 10% / +5, C 25% / +9 -> r POSITIVE -> 'the unmatched "
      "income account gap is widest where the unbanked most often say accounts are too expensive'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "inc_q", "internet_use", "fin11c", "fin11b"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
vs = sorted(pd.Series(df["internet_use"].dropna().unique()).tolist())
if vs not in ([0, 1], [1, 2]):
    raise SystemExit(f"ABORT: internet_use value set {vs} not two-valued")
AFF = 1
print(f"B30 internet_use scheme {'binary12' if vs == [1, 2] else 'binary01'}; affirmative code {AFF}")
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "inc_q", "ageb", "educ", "female", "fin11c", "fin11b"] + DOWN]
d = d.dropna(subset=["account", "inc_q", "wgt"])
d["urb"] = (d["inc_q"] >= 3).astype(int)  # 1 = richest 60%, 0 = poorest 40% (U64 convention)
cc = d.dropna(subset=PRE + DOWN).copy()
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


def brate(g, item):
    """weighted share coded 1 among unbanked respondents answering item, pp (1 = yes; 2/3/4 = not cited)."""
    u = g[(g["account"] == 0) & g[item].notna()]
    return float(np.average((u[item] == 1).astype(float), weights=u["wgt"]) * 100) if len(u) else float("nan")


def cell_stats(g):
    U, Rr = g[g["urb"] == 1], g[g["urb"] == 0]
    rU, rR = np.average(U["account"], weights=U["wgt"]), np.average(Rr["account"], weights=Rr["wgt"])
    D = (rU - rR) * 100
    A = (rew_poor(g, PRE) - rR) * 100
    return {"D": D, "R": D - A, "X": brate(g, "fin11c"), "Xb": brate(g, "fin11b")}


c24 = fx.countries[fx.countries["year"] == 2024]
allc = c24[c24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
POP, REG = allc["pop_adult"], allc["regionwb24_hi"]

print("\n" + "-" * 108)
print("IDENTIFICATION PASS (mapping only; M3 / B40) — micro share coded 1 vs country file, group all 2024")
print("-" * 108)
full = df.dropna(subset=["wgt"])
idrows = {}
for item in ("fin11c", "fin11b"):
    for den in ("unbanked_answering", "all_respondents"):
        rows = []
        for code, g in full.groupby("economycode"):
            if g[item].notna().sum() == 0:
                continue
            gg = g[(g["account"] == 0) & g[item].notna()] if den == "unbanked_answering" else g
            v = float(np.average((gg[item] == 1).astype(float), weights=gg["wgt"]) * 100)
            rows.append((code, v))
        ms = pd.Series(dict(rows))
        for cf in ("fin11c", "fin11b"):
            cv = (allc[cf] * 100).reindex(ms.index)
            dev = (ms - cv).abs().dropna()
            idrows[(item, den, cf)] = dev.median()
            print(f"  micro {item} [{den:18s}] vs country {cf}: n {len(dev)}  median |dev| {dev.median():7.3f}pp  max {dev.max():7.3f}")
best_c = min(idrows[("fin11c", d, "fin11c")] for d in ("unbanked_answering", "all_respondents"))
best_b = min(idrows[("fin11c", d, "fin11b")] for d in ("unbanked_answering", "all_respondents"))
if best_c > 1.0 or best_b <= best_c:
    raise SystemExit("ABORT: fin11c identification failed")
print(f"fin11c identified (best median |dev| {best_c:.3f}pp vs rival fin11b {best_b:.3f}pp)")

U64 = pd.read_csv("u64_economies.csv").set_index("economy")
M2 = U64[(U64["inc"] != "High income") & (U64["nU"] >= 100) & (U64["nR"] >= 100)].copy()
n_before = len(M2)
M2 = M2[M2["code"].map(POP).notna()]
nub = cc[(cc["account"] == 0) & cc["fin11c"].notna()].groupby("economy").size()
nub_full = df[(df["account"] == 0) & df["fin11c"].notna()].groupby("economy").size()
M2["n_ub"] = nub.reindex(M2.index).fillna(0).astype(int)
print(f"U64 M2 developing set {n_before}; with 2024 pop_adult {len(M2)}; asked fin11 {int((M2['n_ub'] > 0).sum())}; "
      f">= 100 unbanked answering fin11c: complete case {int((M2['n_ub'] >= 100).sum())} "
      f"(full file {int((nub_full.reindex(M2.index).fillna(0) >= 100).sum())}, structural count registered 50)")
M2 = M2[M2["n_ub"] >= 100].copy()
if len(M2) < 40:
    raise SystemExit("ABORT: set < 40")
codes = M2["code"]
M2["pop24"] = codes.map(POP).values
M2["reg"] = codes.map(REG).values
M2["Xc"] = (codes.map(allc["fin11c"]) * 100).values
UB = 100 - allc["account_t_d"] * 100
M2["Lub"] = logit(codes.map(UB).values / 100)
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
print(f"SEC9 B51 sub-100 2024 income cells in set: {len(SUB)} {SUB}")
E = list(M2.index)
GRP = {eco: cc[cc["economy"] == eco] for eco in E}
fullstats = {e: cell_stats(GRP[e]) for e in E}
Rfull = pd.Series({e: fullstats[e]["R"] for e in E})
print(f"R_pre reproduction vs u64_economies.csv: max |dev| {(Rfull - M2['R_PRE']).abs().max():.4f}pp")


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
print("PRIMARY — ten-seed mean cross-half r_split(X cost barrier among unbanked, Y R_pre)  [B54]")
print("-" * 108)
per, perb, H0 = [], [], None
for sd in SEEDS:
    Hs = halves(np.random.default_rng(sd))
    if H0 is None:
        H0 = Hs
    per.append(split_r(E, W, series(Hs, "X", 0), series(Hs, "X", 1), series(Hs, "R", 0), series(Hs, "R", 1)))
    perb.append(split_r(E, W, series(Hs, "Xb", 0), series(Hs, "Xb", 1), series(Hs, "R", 0), series(Hs, "R", 1)))
per, perb = np.array(per), np.array(perb)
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
print(f"FIRST SEED (690) r_split_w {s0w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_split_u {s0u:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  (bootstrap on the first registered seed; it does not resample the split)")
print(f"  pairings: w {rw(X1, Y2, W):+.3f} / {rw(X2, Y1, W):+.3f};  u {ru(X1, Y2):+.3f} / {ru(X2, Y1):+.3f}")
print(f"G6/E4 top-5 ({', '.join(top5)}): r_split_w {sd_w:+.3f}, retention {ret:.2f}, ok {g6}; r_split_u {sd_u:+.3f}")
lw = mw >= BAR and ci(bw)[0] > 0 and g6
lu = mu >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (mw <= -0.30 and mu <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
mbw, mbu = perb[:, 0].mean(), perb[:, 1].mean()
dif = mu - mbu
pred = "HIT" if dif >= 0.05 else "MISS" if dif <= -0.05 else "UNINFORMATIVE"
print(f"PREDICTION (B56): cost r_split_u {mu:+.3f} - distance r_split_u {mbu:+.3f} = {dif:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 distance (fin11b) ten-seed cross-half: w {mbw:+.3f} [range {perb[:, 0].min():+.3f},{perb[:, 0].max():+.3f}]  "
      f"u {mbu:+.3f} [range {perb[:, 1].min():+.3f},{perb[:, 1].max():+.3f}]")
Xf = pd.Series({e: fullstats[e]["X"] for e in E})
Xbf = pd.Series({e: fullstats[e]["Xb"] for e in E})
Df = pd.Series({e: fullstats[e]["D"] for e in E})
y = M2["R_PRE"]
fw, fu = rw(Xf, y, W), ru(Xf, y)
okc = M2["Xc"].notna()
print(f"SEC2 NAIVE full-sample (micro X, U64 R_pre): r_w {fw:+.3f}  r_u {fu:+.3f};  country-file fin11c X (n {okc.sum()}): "
      f"r_w {rw(M2.loc[okc, 'Xc'], y[okc], W[okc]):+.3f}  r_u {ru(M2.loc[okc, 'Xc'], y[okc]):+.3f} (unread, B54); "
      f"naive distance r_u {ru(Xbf, y):+.3f}")
p_u = 0.5 * (ru(resid(X1, [D2]), resid(Y2, [D2])) + ru(resid(X2, [D1]), resid(Y1, [D1])))
p_w = 0.5 * (rw(resid(X1, [D2], W), resid(Y2, [D2], W), W) + rw(resid(X2, [D1], W), resid(Y1, [D1], W), W))
rdu = 0.5 * (ru(X1, D2) + ru(X2, D1))
rdw = 0.5 * (rw(X1, D2, W) + rw(X2, D1, W))
print(f"SEC3 cross-half partial | raw gap D (seed 690): w {p_w:+.3f}  u {p_u:+.3f};  cross-half r(X, D) w {rdw:+.3f} u {rdu:+.3f}")
sb = lambda r: 2 * r / (1 + r)
rx, ry = ru(X1, X2), ru(Y1, Y2)
print(f"SEC4 B53 split-half (seed 690): X r {rx:+.3f} SB {sb(rx):+.3f};  R_pre r {ry:+.3f} SB {sb(ry):+.3f}")
poor = {}
for e in E:
    g = GRP[e]
    u = g[(g["urb"] == 0) & (g["account"] == 0) & g["fin11c"].notna()]
    if len(u) >= 100:
        poor[e] = float(np.average((u["fin11c"] == 1).astype(float), weights=u["wgt"]) * 100)
Pp = pd.Series(poor)
print(f"SEC5 poorest-40%-unbanked cost rate (cell >= 100, n {len(Pp)}), naive vs R_pre: w {rw(Pp, y.loc[Pp.index], W.loc[Pp.index]):+.3f}"
      f"  u {ru(Pp, y.loc[Pp.index]):+.3f}")
print(f"SEC6 naive partial | logit national unbanked share 2024: w {rw(resid(Xf, [M2['Lub']], W), resid(y, [M2['Lub']], W), W):+.3f}"
      f"  u {ru(resid(Xf, [M2['Lub']]), resid(y, [M2['Lub']])):+.3f};  r(X, unbanked share) u {ru(Xf, M2['Lub']):+.3f}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC7 region-demeaned naive r_u {ru(dm(Xf), dm(y)):+.3f}")
loo_w = {e: rw(Xf.drop(e), y.drop(e), W.drop(e)) - fw for e in E}
loo_u = {e: ru(Xf.drop(e), y.drop(e)) - fu for e in E}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC8 B12 largest LOO (naive): w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
print(f"SEC9 Kish neff {kish(W):.2f} of {len(E)}; median cost rate {Xf.median():.1f}% of unbanked (IQR "
      f"{Xf.quantile(.25):.1f}-{Xf.quantile(.75):.1f}); median distance {Xbf.median():.1f}%; median R_pre {y.median():+.2f}pp; "
      f"median D {Df.median():+.2f}pp")
out = M2[["code", "D", "R_PRE", "Xc", "Lub", "pop24", "n_ub"]].copy()
out["X_full"], out["Xb_full"], out["X_h1"], out["X_h2"], out["R_h1"], out["R_h2"] = Xf, Xbf, X1, X2, Y1, Y2
out.round(4).to_csv("u69_economies.csv")
print("\nwrote u69_economies.csv")
