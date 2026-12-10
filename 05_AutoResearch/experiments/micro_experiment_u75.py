"""U75 — does the education absorption of the old-age account deficit (U73's A_e) track the education COMPOSITION gap
between the age cells, or the education GRADIENT in accounts? 2024 micro (slot 2). Registered 2026-11-05 BEFORE running
(agenda 79.3; chain U73 position 2 of 3).

A_e (U73 verbatim): DFL within economy, weighted L2 logistic P(35-54 | educ, female, urbanicity dummies), C=1, on the
union of the 35-54 and 65+ cells; 65+ weights x odds (cap 20); A_e = reweighted 65+ rate - raw 65+ rate (pp).
X = dE_e = weighted share educ >= 2 among 35-54 minus among 65+ (pp).
Z = weighted account rate educ >= 2 minus educ == 1 over both cells (pp; NaN if either educ cell < 30).
PRIMARY (B54; sign POSITIVE): ten-seed (75-84) cross-half mean r(X, A); KEEP iff mean r_u >= +0.30 AND mean r_w >= +0.30
(w = 2024 pop_adult), each with a seed-75 2,000-draw economy-bootstrap CI lower > 0, weighted G6 + E4 retention >= 0.5.
PREDICTION (B56, sep 0.05): cross-half r_u(A, X) - cross-half r_u(A, Z) >= +0.05 HIT; <= -0.05 MISS.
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
SEEDS = list(range(75, 85))
brng = np.random.default_rng(75)
PRE = ["educ", "female", "urbanicity"]

print("=" * 108)
print("U75 — education absorption of the 65+ account deficit vs education composition gap / gradient, cross-half")
print("=" * 108)
print("B46 worked cell: A dE +5pp, A_e +0.5; B +20pp, +3; C +40pp, +6 -> r POSITIVE -> 'where the middle-aged are much "
      "better educated than the old, more of the old-age account deficit lines up with composition'.")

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


def stats(g):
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
    Z = (wm(hi["account"], hi["wgt"]) - wm(lo["account"], lo["wgt"])) * 100 if min(len(hi), len(lo)) >= 30 else np.nan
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
    for e in M2:
        a, b = split(grpd[e], hr)
        A_[e], B_[e] = stats(a), stats(b)
    halves[s] = (pd.DataFrame(A_, index=COLS).T, pd.DataFrame(B_, index=COLS).T)


def cross(hA, hB, idx, w, f, xk="X", yk="A"):
    if w is None:
        return 0.5 * (f(hA.loc[idx, xk], hB.loc[idx, yk]) + f(hB.loc[idx, xk], hA.loc[idx, yk]))
    return 0.5 * (f(hA.loc[idx, xk], hB.loc[idx, yk], w.loc[idx]) + f(hB.loc[idx, xk], hA.loc[idx, yk], w.loc[idx]))


print("\n" + "-" * 108)
print("PRIMARY — cross-half r(dE, A_e), mean over 10 seeds")
print("-" * 108)
cu = [cross(*halves[s], M2, None, ru) for s in SEEDS]
cw = [cross(*halves[s], M2, W, rw) for s in SEEDS]
for s, a, b in zip(SEEDS, cu, cw):
    print(f"  seed {s}: r_u {a:+.3f}  r_w {b:+.3f}")
mu, mw = float(np.mean(cu)), float(np.mean(cw))
print(f"MEAN r_u {mu:+.3f} (range {min(cu):+.3f} to {max(cu):+.3f})   MEAN r_w {mw:+.3f} (range {min(cw):+.3f} to "
      f"{max(cw):+.3f})")
hA, hB = halves[75]
arr = np.array(M2)
bu, bw = [], []
for _ in range(N_BOOT):
    i = list(arr[brng.integers(0, len(arr), len(arr))])
    a_, b_ = hA.loc[i].reset_index(drop=True), hB.loc[i].reset_index(drop=True)
    ii = list(range(len(i)))
    bu.append(cross(a_, b_, ii, None, ru))
    bw.append(cross(a_, b_, ii, W.loc[i].reset_index(drop=True), rw))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
print(f"bootstrap CI (seed 75 split, 2,000 economy draws): r_u [{ci(bu)[0]:+.3f}, {ci(bu)[1]:+.3f}]  r_w "
      f"[{ci(bw)[0]:+.3f}, {ci(bw)[1]:+.3f}]  (seed-75 point: u {cu[0]:+.3f} w {cw[0]:+.3f})")
top5 = W.sort_values(ascending=False).index[:5]
kp = [e for e in M2 if e not in top5]
r_drop = cross(hA, hB, kp, W, rw)
ret = r_drop / cw[0] if cw[0] != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(cw[0]) and ret >= 0.5)
print(f"G6/E4 (seed 75): top-5 {', '.join(top5)}; r_w without {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u "
      f"without {cross(hA, hB, kp, None, ru):+.3f}")
lu = mu >= BAR and ci(bu)[0] > 0
lw = mw >= BAR and ci(bw)[0] > 0 and g6
print(f"lens passes: u {lu}  w {lw}")
verdict = ("KEEP" if lu and lw else "KEEP-UNWEIGHTED" if lu else "KEEP-WEIGHTED" if lw
           else "DISCARD (OPPOSITE)" if (mu <= -BAR and mw <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
cz = [cross(*halves[s], M2, None, ru, xk="Z") for s in SEEDS]
mz = float(np.mean(cz))
sep = mu - mz
pred = "HIT" if sep >= 0.05 else "MISS" if sep <= -0.05 else "UNINFORMATIVE"
print(f"PREDICTION (composition beats gradient, sep 0.05): cross-half r_u(A,dE) {mu:+.3f} - r_u(A,Z) {mz:+.3f} "
      f"(range {min(cz):+.3f} to {max(cz):+.3f}) = {sep:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
nu = ru(full["X"], full["A"])
print(f"SEC1 naive full-sample r(dE, A): u {nu:+.3f}  w {rw(full['X'], full['A'], W):+.3f};  r(Z, A): u "
      f"{ru(full['Z'], full['A']):+.3f}  w {rw(full['Z'], full['A'], W):+.3f};  r(dE, Z) u {ru(full['X'], full['Z']):+.3f}")
for k, lab in (("A", "A_e"), ("X", "dE"), ("Z", "Z gradient")):
    r = float(np.mean([ru(halves[s][0][k], halves[s][1][k]) for s in SEEDS]))
    print(f"SEC2 B53 split-half reliability of {lab} (mean over seeds) {r:+.3f}, Spearman-Brown {2 * r / (1 + r):+.3f}")
sp = float(np.mean([0.5 * (halves[s][0]["X"].corr(halves[s][1]["A"], method="spearman")
                           + halves[s][1]["X"].corr(halves[s][0]["A"], method="spearman")) for s in SEEDS]))
print(f"SEC3 Spearman cross-half mean {sp:+.3f}")
if REG is not None:
    rg = REG.reindex(M2)
    dmn = lambda v: v - v.groupby(rg.values).transform("mean")
    rd = float(np.mean([0.5 * (ru(dmn(halves[s][0]["X"]), dmn(halves[s][1]["A"]))
                               + ru(dmn(halves[s][1]["X"]), dmn(halves[s][0]["A"]))) for s in SEEDS]))
    print(f"SEC4 region-demeaned cross-half r_u mean {rd:+.3f}  (regions {rg.nunique()})")
inc = INC.reindex(M2)
for lab, m in (("developing", inc != "High income"), ("high-income", inc == "High income")):
    ix = [e for e, v in zip(M2, m) if v]
    print(f"SEC5 {lab:<12} n {len(ix)}: naive r_u(dE,A) {ru(full.loc[ix, 'X'], full.loc[ix, 'A']):+.3f}  "
          f"cross-half mean {np.mean([cross(*halves[s], ix, None, ru) for s in SEEDS]):+.3f}")
loo = {e: ru(full["X"].drop(e), full["A"].drop(e)) - nu for e in M2}
be = max(loo, key=lambda k: abs(loo[k]))
print(f"SEC6 B12 largest LOO on naive r_u: {loo[be]:+.3f} ({be})")
terc = pd.qcut(full["X"], 3, labels=["low", "mid", "high"])
print("SEC7 A_e median by dE tercile: " + ", ".join(
    f"{t} (dE {full['X'][terc == t].median():+.0f}pp) {full['A'][terc == t].median():+.2f}" for t in ["low", "mid", "high"]))
print(f"SEC8 Kish neff {W.sum() ** 2 / (W ** 2).sum():.2f} of {len(W)}")
full.join(W.rename("pop")).round(4).to_csv("u75_economies.csv")
print("\nwrote u75_economies.csv")
