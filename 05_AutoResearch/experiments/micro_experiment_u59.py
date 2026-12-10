"""U59 — does U58's matched residual gender gap line up with the 2024 mobile-money account share? (agenda 59.1)
Registered 2026-10-14 BEFORE running. Subject parent U58 (chain position 2 of 3).

Y = R_PRE (pp) and log-odds twin LR_PRE from the committed u58_economies.csv (developing, 91 economies);
X = country-file 2024 mobileaccount_t_d (group all) x 100; weights 2024 pop_adult.
PRIMARY (sign POSITIVE): KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw economy bootstrap CI lower > 0 on both
(seed 59); G6 drop top-5 retention >= 0.5 same sign; log-odds twin r >= +0.20 both lenses. One-lens pass ->
keep-weighted / keep-unweighted. OPPOSITE: both <= -0.30. PREDICTION: |r_u without SSA| < 0.5 x |r_u full|.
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
rng = np.random.default_rng(59)

print("=" * 108)
print("U59 — U58's matched residual gender gap against the 2024 mobile-money account share, developing economies")
print("=" * 108)
print("B46 worked cell: A 50%/+12, B 10%/+4, C 30%/+8 -> r POSITIVE -> 'more mobile money, larger matched deficit'.")

fx = Findex()
C24 = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
U = pd.read_csv("u58_economies.csv")
E = U[U["inc"] != "High income"].copy().set_index("code")
print(f"u58 developing economies {len(E)} (registered 91)")
E["X"] = C24["mobileaccount_t_d"].reindex(E.index) * 100
E["H"] = C24["account_t_d"].reindex(E.index) * 100
E["popc"] = C24["pop_adult"].reindex(E.index)
E["reg"] = C24["regionwb24_hi"].reindex(E.index)
miss = E[E["X"].isna() | E["popc"].isna()]
print(f"missing X or pop: {len(miss)} " + (f"({', '.join(miss['economy'])})" if len(miss) else ""))
E = E.dropna(subset=["X", "popc"])
print(f"n {len(E)}; Kish neff (pop_adult) {E['popc'].sum() ** 2 / (E['popc'] ** 2).sum():.2f}")
print(f"X range {E['X'].min():.1f}-{E['X'].max():.1f}%, median {E['X'].median():.1f}")


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def partial_u(x, y, z):
    Z = np.column_stack([np.ones(len(z)), np.asarray(z, float)])
    rx = np.asarray(x, float) - Z @ np.linalg.lstsq(Z, np.asarray(x, float), rcond=None)[0]
    ry = np.asarray(y, float) - Z @ np.linalg.lstsq(Z, np.asarray(y, float), rcond=None)[0]
    return ru(rx, ry)


def both(T, ycol="R_PRE"):
    return rw(T["X"], T[ycol], T["popc"]), ru(T["X"], T[ycol])


r_w, r_u = both(E)
lw, lu = both(E, "LR_PRE")
bw, bu = [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    s = both(arr.iloc[rng.integers(0, len(arr), len(arr))])
    bw.append(s[0]); bu.append(s[1])
ci = lambda v: (np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5))
top5 = E["popc"].sort_values(ascending=False).index[:5]
dw, du = both(E.drop(top5))
g6 = np.sign(dw) == np.sign(r_w) and abs(dw) >= 0.5 * abs(r_w)
print("\n" + "-" * 108)
print("PRIMARY")
print("-" * 108)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6 top-5 {', '.join(E.loc[top5, 'economy'])}: r_w without {dw:+.3f} (retention {abs(dw) / abs(r_w):.2f}, ok {g6}); "
      f"r_u without {du:+.3f}")
print(f"B13 log-odds twin r(X, LR_PRE): w {lw:+.3f}  u {lu:+.3f}")
lens = {}
for name, r, c, lt in [("w", r_w, ci(bw), lw), ("u", r_u, ci(bu), lu)]:
    lens[name] = r >= BAR and c[0] > 0 and lt >= 0.20 and (g6 if name == "w" else True)
print("lens passes (a+b+c+d per lens)", lens)
if lens["w"] and lens["u"]:
    verdict = "KEEP"
elif lens["w"]:
    verdict = "KEEP-WEIGHTED"
elif lens["u"]:
    verdict = "KEEP-UNWEIGHTED"
elif r_w <= -BAR and r_u <= -BAR:
    verdict = "DISCARD (OPPOSITE)"
else:
    verdict = "DISCARD"
print(f"VERDICT (primary): {verdict}")
ns = E[E["reg"] != "Sub-Saharan Africa (excluding high income)"]
r_ns = ru(ns["X"], ns["R_PRE"])
hit = abs(r_ns) < 0.5 * abs(r_u)
print(f"PREDICTION (regional): r_u without SSA (n {len(ns)}) {r_ns:+.3f} vs full {r_u:+.3f} -> {'HIT' if hit else 'MISS'}")
print(f"   regions present: {E['reg'].value_counts().to_dict()}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC2 raw D against X: r_w {rw(E['X'], E['D'], E['popc']):+.3f}  r_u {ru(E['X'], E['D']):+.3f}")
print(f"SEC3 partial r_u(X, R_PRE | headline account 2024) {partial_u(E['X'], E['R_PRE'], E['H']):+.3f}; "
      f"r_u(H, R_PRE) {ru(E['H'], E['R_PRE']):+.3f}; r_u(X, H) {ru(E['X'], E['H']):+.3f}")
loo = {c: ru(E.drop(c)["X"], E.drop(c)["R_PRE"]) - r_u for c in E.index}
loow = {c: rw(E.drop(c)["X"], E.drop(c)["R_PRE"], E.drop(c)["popc"]) - r_w for c in E.index}
bu_, bw_ = max(loo, key=lambda k: abs(loo[k])), max(loow, key=lambda k: abs(loow[k]))
print(f"SEC4 B12 largest LOO: u {loo[bu_]:+.3f} ({E.loc[bu_, 'economy']})  w {loow[bw_]:+.3f} ({E.loc[bw_, 'economy']})")
xd = E["X"] - E.groupby("reg")["X"].transform("mean")
yd = E["R_PRE"] - E.groupby("reg")["R_PRE"].transform("mean")
print(f"SEC5 region-demeaned r_u {ru(xd, yd):+.3f}")
for rg, T in E.groupby("reg"):
    if len(T) >= 8:
        print(f"     within {rg[:40]:40s} n {len(T):2d}  r_u {ru(T['X'], T['R_PRE']):+.3f}")
neg = E[(E["R_PRE"] < 0) & (E["nM"] >= 100) & (E["nF"] >= 100)].sort_values("R_PRE")
print(f"SEC6 negative-residual economies ({len(neg)}), X: " + ", ".join(f"{r.economy} {r.X:.0f}%" for _, r in neg.iterrows()))
print(f"     mean X negative-residual {neg['X'].mean():.1f}% vs others {E.drop(neg.index)['X'].mean():.1f}%")

# SEC1 reliability: split-half R_PRE (U58's DFL, PRE spec) -> cross-economy r, Spearman-Brown
mi = Micro()
df = mi.df
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(ageb=pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6]))
d = d[["economycode", "wgt", "account", "female", "ageb", "educ", "inc_q", "emp_in", "internet_use"]]
d = d.dropna().copy()  # U58's complete case (PRE + DOWN)
d = d[d["economycode"].isin(E.index)]
d["man"] = (d["female"] == 2).astype(int)
d["half"] = rng.integers(0, 2, len(d))


def r_pre(g):
    M, F = g[g["man"] == 1], g[g["man"] == 0]
    if len(M) < 20 or len(F) < 20:
        return np.nan
    X = pd.get_dummies(g[["ageb", "educ"]].astype(int).astype(str), drop_first=True).astype(float).values
    y, sw = g["man"].values, g["wgt"].values
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    wom = y == 0
    odds = np.minimum(p[wom] / (1 - p[wom]), CAP)
    rt = np.average(g["account"].values[wom], weights=sw[wom] * odds)
    return (np.average(M["account"], weights=M["wgt"]) - rt) * 100


H = pd.DataFrame({h: d[d["half"] == h].groupby("economycode").apply(r_pre) for h in (0, 1)}).dropna()
rh = ru(H[0], H[1])
sb = 2 * rh / (1 + rh)
print(f"SEC1 reliability: split-half r_u of R_PRE {rh:+.3f} on {len(H)} economies; Spearman-Brown full-sample "
      f"{sb:+.3f}; mobile-money X taken as reliable -> disattenuated r_u {r_u / np.sqrt(sb) if sb > 0 else float('nan'):+.3f} "
      f"(classical-error assumption named, B47)")
E[["economy", "reg", "X", "H", "popc", "D", "R_PRE", "LR_PRE"]].round(4).to_csv("u59_economies.csv")
