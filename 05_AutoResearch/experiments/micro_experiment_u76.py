"""U76 — net of the education GRADIENT, does the education COMPOSITION gap between the 35-54 and 65+ cells still
order U73's absorption A_e of the old-age account deficit? 2024 micro (slot 2). Registered 2026-11-07 BEFORE running
(agenda 82.1 = v21 Sec14 item 56; chain U73 position 3 of 3; rule B65 separation form).

A_e, dE, Z: U75 verbatim. Set: U75's M2 set with Z defined in the full sample (structural 63). Half-Z needs >= 15 per
educ cell. PRIMARY (B54 + B65; sign POSITIVE): ten-seed (76-85) cross-half partial r(A_e, dE | Z): residualise X_A and
Y_B on Z_A (WLS on the weighted lens), correlate; mirror; average. KEEP iff mean partial r_u >= +0.30 AND r_w >= +0.30,
seed-76 2,000-draw economy-bootstrap CI lower > 0 each, weighted G6 + E4 retention >= 0.5.
PREDICTION (B56, sep 0.05): cross-half r_u(A_e, P=dE*Z/100) - cross-half r_u(A_e, dE) >= +0.05 HIT; <= -0.05 MISS.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 0.30
CAP = 20.0
SEEDS = list(range(76, 86))
brng = np.random.default_rng(76)
PRE = ["educ", "female", "urbanicity"]

print("=" * 108)
print("U76 — partial r(A_e, dE | Z): composition gap vs old-age absorption net of the education gradient, cross-half")
print("=" * 108)
print("B46 worked cell: A dE +5, Z +20, A_e +1; B dE +40, Z +20, A_e +8; C dE +40, Z +5, A_e +2 -> controlling Z, A_e "
      "rises with dE -> partial POSITIVE.")

mi = Micro()
fx = Findex()
df = mi.df
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(agen=age)[["economy", "economycode", "wgt", "account", "agen"] + PRE] \
    .dropna(subset=["account", "agen", "wgt"])
d = d[((d["agen"] >= 35) & (d["agen"] <= 54)) | (d["agen"] >= 65)].copy()
d["ref"] = (d["agen"] <= 54).astype(int)
nb = len(d)
d = d.dropna(subset=PRE).copy()
print(f"35-54 or 65+ with account/age/wgt: {nb:,}; complete case: {len(d):,} ({1 - len(d) / nb:.2%} dropped; U73 68,779)")
d["sec"] = (d["educ"] >= 2).astype(int)

CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
POPC, INC = CT["pop_adult"], CT["incomegroupwb24"]
REG = CT["regionwb24_hi"] if "regionwb24_hi" in CT.columns else None
n = d.groupby(["economycode", "ref"]).size().unstack().fillna(0)
M2 = sorted(e for e in n.index[(n >= 100).all(axis=1)] if pd.notna(POPC.get(e, np.nan)))
print(f"M2 set (both cells >= 100, pop_adult present): {len(M2)} (structural registered 82)")
if len(M2) < 40:
    raise SystemExit("ABORT: M2 < 40")
print("M3 account vs account_t_d:", mi.gate_country_file("account", "account_t_d", sorted(d[d["economycode"].isin(M2)]["economy"].unique())))
print("M3 (B62): educ enters X and Z; no published country rate is the share educ>=2 within an age band, so no M3 is "
      "computable on it — cited record: U73 (educ as covariate; no micro educ divergence documented in v20). Limitation.")


def wm(v, w):
    v, w = np.asarray(v, float), np.asarray(w, float)
    return float(np.average(v, weights=w)) if len(v) and w.sum() > 0 else float("nan")


def design(g):
    return pd.get_dummies(g[PRE].astype(int).astype(str), drop_first=True).astype(float).values


def stats(g, zmin=30):
    """Returns (X dE, A_e, Z gradient)."""
    R, O = g[g["ref"] == 1], g[g["ref"] == 0]
    if len(R) < 5 or len(O) < 5:
        return (np.nan, np.nan, np.nan)
    X = design(g)
    y, sw = g["ref"].values, g["wgt"].values
    old = y == 0
    if X.shape[1] == 0 or len(np.unique(y)) < 2:
        p = np.full(len(g), np.average(y, weights=sw))
    else:
        p = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean()).predict_proba(X)[:, 1]
    odds = np.minimum(p[old] / (1 - p[old]), CAP)
    rO = wm(O["account"], O["wgt"])
    A = (wm(g["account"].values[old], sw[old] * odds) - rO) * 100
    dE = (wm(R["sec"], R["wgt"]) - wm(O["sec"], O["wgt"])) * 100
    hi, lo = g[g["sec"] == 1], g[g["sec"] == 0]
    Z = (wm(hi["account"], hi["wgt"]) - wm(lo["account"], lo["wgt"])) * 100 if min(len(hi), len(lo)) >= zmin else np.nan
    return (dE, A, Z)


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    m = ~(np.isnan(x) | np.isnan(y) | np.isnan(w))
    x, y, w = x[m], y[m], w[m]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y))
    return float(np.corrcoef(x[m], y[m])[0, 1])


grpd = {e: t for e, t in d[d["economycode"].isin(M2)].groupby("economycode")}
COLS = ["X", "A", "Z"]
full = pd.DataFrame({e: stats(grpd[e]) for e in M2}, index=COLS).T
W = POPC.reindex(M2).astype(float)
print(f"\nKish neff (pop_adult) {W.sum() ** 2 / (W ** 2).sum():.2f} of {len(W)}")
print(f"median A_e {full['A'].median():+.2f}pp (U73 M2 median +1.21); median dE {full['X'].median():+.1f}pp; "
      f"median Z {full['Z'].median():+.1f}pp; Z NaN (educ cell < 30) in {int(full['Z'].isna().sum())} economies")


M2Z = [e for e in M2 if pd.notna(full.loc[e, "Z"])]
print(f"U76 set (Z defined in full sample): {len(M2Z)} (structural registered 63)")
if len(M2Z) < 40:
    raise SystemExit("ABORT: set < 40")
full = full.loc[M2Z].copy()
full["P"] = full["X"] * full["Z"] / 100
W = POPC.reindex(M2Z).astype(float)
print(f"Kish neff on U76 set {W.sum() ** 2 / (W ** 2).sum():.2f} of {len(W)}")


def split(t, rng):
    m = np.zeros(len(t), bool)
    for r in (0, 1):
        ix = np.flatnonzero(t["ref"].values == r)
        rng.shuffle(ix)
        m[ix[: len(ix) // 2]] = True
    return t[m], t[~m]


halves = {}
for s in SEEDS:
    hr = np.random.default_rng(s)
    A_, B_ = {}, {}
    for e in M2Z:
        a, b = split(grpd[e], hr)
        A_[e], B_[e] = stats(a, 15), stats(b, 15)
    hA, hB = pd.DataFrame(A_, index=COLS).T, pd.DataFrame(B_, index=COLS).T
    for h in (hA, hB):
        h["P"] = h["X"] * h["Z"] / 100
    halves[s] = (hA, hB)
nz = [int((halves[s][0]["Z"].isna() | halves[s][1]["Z"].isna()).sum()) for s in SEEDS]
print(f"economies dropped per seed for half-Z undefined (educ cell < 15 in a half): {nz}")


def resid(v, z, w):
    v, z, w = (np.asarray(t, float) for t in (v, z, w))
    Xd = np.column_stack([np.ones_like(z), z])
    sw = np.sqrt(w)
    b = np.linalg.lstsq(Xd * sw[:, None], v * sw, rcond=None)[0]
    return v - Xd @ b


def pcorr(x, y, z, w=None):
    x, y, z = (np.asarray(t, float) for t in (x, y, z))
    wv = np.ones_like(x) if w is None else np.asarray(w, float)
    m = ~(np.isnan(x) | np.isnan(y) | np.isnan(z) | np.isnan(wv))
    x, y, z, wv = x[m], y[m], z[m], wv[m]
    rx, ry = resid(x, z, wv), resid(y, z, wv)
    return ru(rx, ry) if w is None else rw(rx, ry, wv)


def xp(hA, hB, idx, w, zk="Z", xk="X"):
    """cross-half partial: X and Z from one half, Y (A_e) from the other; mirrored."""
    ww = None if w is None else w.loc[idx].values
    return 0.5 * (pcorr(hA.loc[idx, xk], hB.loc[idx, "A"], hA.loc[idx, zk], ww)
                  + pcorr(hB.loc[idx, xk], hA.loc[idx, "A"], hB.loc[idx, zk], ww))


def cross(hA, hB, idx, w, f, xk="X", yk="A"):
    a = (hA.loc[idx, xk], hB.loc[idx, yk]); b = (hB.loc[idx, xk], hA.loc[idx, yk])
    if w is None:
        return 0.5 * (f(*a) + f(*b))
    return 0.5 * (f(*a, w.loc[idx]) + f(*b, w.loc[idx]))


print("\n" + "-" * 108)
print("PRIMARY — cross-half partial r(A_e, dE | Z), mean over 10 seeds")
print("-" * 108)
cu = [xp(*halves[s], M2Z, None) for s in SEEDS]
cw = [xp(*halves[s], M2Z, W) for s in SEEDS]
for s, a, b in zip(SEEDS, cu, cw):
    print(f"  seed {s}: partial r_u {a:+.3f}  r_w {b:+.3f}")
mu, mw = float(np.mean(cu)), float(np.mean(cw))
print(f"MEAN partial r_u {mu:+.3f} (range {min(cu):+.3f} to {max(cu):+.3f})   MEAN partial r_w {mw:+.3f} (range "
      f"{min(cw):+.3f} to {max(cw):+.3f})")
hA, hB = halves[76]
arr = np.array(M2Z)
bu, bw = [], []
for _ in range(N_BOOT):
    i = list(arr[brng.integers(0, len(arr), len(arr))])
    a_, b_ = hA.loc[i].reset_index(drop=True), hB.loc[i].reset_index(drop=True)
    ii = list(range(len(i)))
    bu.append(xp(a_, b_, ii, None))
    bw.append(xp(a_, b_, ii, W.loc[i].reset_index(drop=True)))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
print(f"bootstrap CI (seed 76 split, 2,000 economy draws): r_u [{ci(bu)[0]:+.3f}, {ci(bu)[1]:+.3f}]  r_w "
      f"[{ci(bw)[0]:+.3f}, {ci(bw)[1]:+.3f}]  (seed-76 point: u {cu[0]:+.3f} w {cw[0]:+.3f})")
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in M2Z if e not in top5]
r_drop = xp(hA, hB, kp, W)
ret = r_drop / cw[0] if cw[0] != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(cw[0]) and ret >= 0.5)
print(f"G6/E4 (seed 76): top-5 {', '.join(top5)}; partial r_w without {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; "
      f"r_u without {xp(hA, hB, kp, None):+.3f}")
lu = mu >= BAR and ci(bu)[0] > 0
lw = mw >= BAR and ci(bw)[0] > 0 and g6
print(f"lens passes: u {lu}  w {lw}")
verdict = ("KEEP" if lu and lw else "KEEP-UNWEIGHTED" if lu else "KEEP-WEIGHTED" if lw
           else "DISCARD (OPPOSITE)" if (mu <= -BAR and mw <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
cP = [cross(*halves[s], M2Z, None, ru, xk="P") for s in SEEDS]
cX = [cross(*halves[s], M2Z, None, ru, xk="X") for s in SEEDS]
sep = float(np.mean(cP) - np.mean(cX))
pred = "HIT" if sep >= 0.05 else "MISS" if sep <= -0.05 else "UNINFORMATIVE"
print(f"PREDICTION (product beats dE, sep 0.05): cross-half r_u(A,P) {np.mean(cP):+.3f} - r_u(A,dE) {np.mean(cX):+.3f} "
      f"= {sep:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
r1u = float(np.mean([xp(*halves[s], M2Z, None, zk="P") for s in SEEDS]))
r1w = float(np.mean([xp(*halves[s], M2Z, W, zk="P") for s in SEEDS]))
print(f"SEC1 cross-half partial r(A_e, dE | P) (beyond the bivariate product): u {r1u:+.3f}  w {r1w:+.3f}")
big = full[full["Z"].abs() >= 5]
print(f"SEC2 gradient-normalised r(A_e/Z, dE) on |Z| >= 5pp (n {len(big)}): u {ru(big['A'] / big['Z'], big['X']):+.3f}  "
      f"w {rw(big['A'] / big['Z'], big['X'], W.loc[big.index]):+.3f}; median A_e/(dE*Z/100) "
      f"{(big['A'] / (big['X'] * big['Z'] / 100)).median():.2f}")
npu = pcorr(full["X"], full["A"], full["Z"])
print(f"SEC3 naive full-sample partial r(A,dE|Z): u {npu:+.3f}  w {pcorr(full['X'], full['A'], full['Z'], W.values):+.3f}; "
      f"naive r(A,dE) u {ru(full['X'], full['A']):+.3f}; r(A,P) u {ru(full['P'], full['A']):+.3f}; r(dE,Z) u "
      f"{ru(full['X'], full['Z']):+.3f}")
if REG is not None:
    rg = REG.reindex(M2Z)
    dmn = lambda h: h.sub(h.groupby(rg.values).transform("mean"))
    rd = float(np.mean([xp(dmn(halves[s][0][["X", "A", "Z"]]), dmn(halves[s][1][["X", "A", "Z"]]), M2Z, None)
                        for s in SEEDS]))
    print(f"SEC4 region-demeaned cross-half partial r_u mean {rd:+.3f} (regions {rg.nunique()})")
inc = INC.reindex(M2Z)
for lab, m in (("developing", inc != "High income"), ("high-income", inc == "High income")):
    ix = [e for e, v in zip(M2Z, m) if v]
    print(f"SEC5 {lab:<12} n {len(ix)}: cross-half partial r_u {np.mean([xp(*halves[s], ix, None) for s in SEEDS]):+.3f}")
for k, lab in (("A", "A_e"), ("X", "dE"), ("Z", "Z (half >=15)")):
    r = float(np.mean([ru(halves[s][0][k], halves[s][1][k]) for s in SEEDS]))
    print(f"SEC6 B53 split-half reliability of {lab} {r:+.3f}, Spearman-Brown {2 * r / (1 + r):+.3f}")
loo = {e: pcorr(full["X"].drop(e), full["A"].drop(e), full["Z"].drop(e)) - npu for e in M2Z}
be = max(loo, key=lambda k: abs(loo[k]))
print(f"SEC7 B12 largest LOO on naive partial r_u: {loo[be]:+.3f} ({be})")
print(f"SEC8 Kish neff {W.sum() ** 2 / (W ** 2).sum():.2f} of {len(W)}")
full.join(W.rename("pop")).round(4).to_csv("u76_economies.csv")
print("\nwrote u76_economies.csv")
