"""U60 — does U58's matched residual gender gap line up with the 2024 gender gap in wage receipt? (agenda 60.3)
Registered 2026-10-15 BEFORE running. Subject parent U58 (chain U58 -> U59 -> U60, position 3 of 3, CAPPED).

Y = R_PRE (pp) and log-odds twin LR_PRE from the committed u58_economies.csv (developing, 91 economies);
X = country-file 2024 gender frame fin32 (received wage payments) men - women, pp; weights 2024 pop_adult.
PRIMARY (sign POSITIVE): KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw economy bootstrap CI lower > 0 on both
(seed 60); G6 drop top-5 retention >= 0.5 same sign; log-odds twin r(logit-gap of fin32, LR_PRE) >= +0.20 both.
One-lens pass -> keep-weighted / keep-unweighted. OPPOSITE: both <= -0.30.
PREDICTION: partial r_u(X, R_PRE | headline 2024) same sign and >= 0.5 x raw r_u (MISS if |raw r_u| < 0.10).
"""
import numpy as np
import pandas as pd

from harness import Findex

N_BOOT = 2000
BAR = 0.30
rng = np.random.default_rng(60)

print("=" * 108)
print("U60 — U58's matched residual gender gap against the 2024 men-minus-women wage-receipt gap (fin32)")
print("=" * 108)
print("B46 worked cell: A +15pp/+12, B +2pp/+3, C +8pp/+7 -> r POSITIVE -> 'larger wage gap, larger matched deficit'.")

fx = Findex()
C = fx.countries[fx.countries["year"] == 2024]
C24 = C[C["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
GM = C[(C["group"] == "gender") & (C["group2"] == "men")].drop_duplicates("codewb").set_index("codewb")
GW = C[(C["group"] == "gender") & (C["group2"] == "women")].drop_duplicates("codewb").set_index("codewb")
print(f"B30: fin32 men range {GM['fin32'].min():.3f}-{GM['fin32'].max():.3f} (a 0-1 share; x100 below)")
U = pd.read_csv("u58_economies.csv")
E = U[U["inc"] != "High income"].copy().set_index("code")
print(f"u58 developing economies {len(E)} (registered 91)")
E["fm"] = GM["fin32"].reindex(E.index) * 100
E["fw"] = GW["fin32"].reindex(E.index) * 100
E["X"] = E["fm"] - E["fw"]
E["H"] = C24["account_t_d"].reindex(E.index) * 100
E["popc"] = C24["pop_adult"].reindex(E.index)
E["reg"] = C24["regionwb24_hi"].reindex(E.index)
miss = E[E["X"].isna() | E["popc"].isna()]
print(f"missing X or pop: {len(miss)} " + (f"({', '.join(miss['economy'])})" if len(miss) else ""))
E = E.dropna(subset=["X", "popc"])
if len(E) < 50:
    raise SystemExit("ABORT: n < 50")
print(f"n {len(E)}; Kish neff (pop_adult) {E['popc'].sum() ** 2 / (E['popc'] ** 2).sum():.2f}")
print(f"X range {E['X'].min():+.1f} to {E['X'].max():+.1f}pp, median {E['X'].median():+.1f}; "
      f"economies with women ahead (X<0): {(E['X'] < 0).sum()}")


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


E["XL"] = logit(E["fm"]) - logit(E["fw"])
E["XS"] = E["fw"] / (E["fw"] + E["fm"])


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


def both(T, xcol="X", ycol="R_PRE"):
    return rw(T[xcol], T[ycol], T["popc"]), ru(T[xcol], T[ycol])


r_w, r_u = both(E)
lw, lu = both(E, "XL", "LR_PRE")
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
print(f"B13 log-odds twin r(logit fin32 gap, LR_PRE): w {lw:+.3f}  u {lu:+.3f}")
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
pu = partial_u(E["X"], E["R_PRE"], E["H"])
hit = abs(r_u) >= 0.10 and np.sign(pu) == np.sign(r_u) and abs(pu) >= 0.5 * abs(r_u)
print(f"PREDICTION: partial r_u | headline {pu:+.3f} vs raw {r_u:+.3f} -> {'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
sw, su = both(E, "XS")
print(f"SEC1 women's share among wage receivers (equal-sex-size approx.) vs R_PRE: r_w {sw:+.3f}  r_u {su:+.3f} "
      f"(expected sign negative); range {E['XS'].min():.2f}-{E['XS'].max():.2f}")
print(f"SEC2 raw D against X: r_w {rw(E['X'], E['D'], E['popc']):+.3f}  r_u {ru(E['X'], E['D']):+.3f}")
xd = E["X"] - E.groupby("reg")["X"].transform("mean")
yd = E["R_PRE"] - E.groupby("reg")["R_PRE"].transform("mean")
print(f"SEC3 region-demeaned r_u {ru(xd, yd):+.3f}")
for rg, T in E.groupby("reg"):
    if len(T) >= 8:
        print(f"     within {rg[:40]:40s} n {len(T):2d}  r_u {ru(T['X'], T['R_PRE']):+.3f}")
loo = {c: ru(E.drop(c)["X"], E.drop(c)["R_PRE"]) - r_u for c in E.index}
loow = {c: rw(E.drop(c)["X"], E.drop(c)["R_PRE"], E.drop(c)["popc"]) - r_w for c in E.index}
bu_, bw_ = max(loo, key=lambda k: abs(loo[k])), max(loow, key=lambda k: abs(loow[k]))
print(f"SEC4 B12 largest LOO: u {loo[bu_]:+.3f} ({E.loc[bu_, 'economy']})  w {loow[bw_]:+.3f} ({E.loc[bw_, 'economy']})")
E["INC_EMP"] = E["A_PRE+emp_in"] - E["A_PRE"]
print(f"SEC5 X vs emp_in absorption increment (A_PRE+emp_in - A_PRE): r_w {rw(E['X'], E['INC_EMP'], E['popc']):+.3f}  "
      f"r_u {ru(E['X'], E['INC_EMP']):+.3f}")
sb = 0.83
print(f"SEC6 reliability (cited, U59 SEC1): split-half +0.70, Spearman-Brown +{sb:.2f}; X taken as reliable -> "
      f"disattenuated r_u {r_u / np.sqrt(sb):+.3f} (classical-error assumption named, B47)")
print(f"     partial r_u(X, R_PRE | headline) {pu:+.3f}; r_u(X, H) {ru(E['X'], E['H']):+.3f}")
E[["economy", "reg", "fm", "fw", "X", "XL", "XS", "H", "popc", "D", "R_PRE", "LR_PRE", "INC_EMP"]].round(4) \
    .to_csv("u60_economies.csv")
print("\nwrote u60_economies.csv")
