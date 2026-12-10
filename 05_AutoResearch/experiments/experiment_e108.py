"""E108 — is the cross-economy ordering of the GENDER gap in account ownership persistent over 13 years?
Registered 2026-10-15 BEFORE running (agenda 60.1; slot 1 / B2 thin frame `gender`). Subject parent E107
(position 2 of 3); design ancestor E96 (METHOD).

FRAME: pan_grp developing panel, account_t_d; G = logit(men) - logit(women), clip [.005,.995]; B20 balanced set over
all five waves (abort if < 50); B51 sub-100 2024 gender economies dropped from PRIMARY. Weights 2024 pop_adult.
PRIMARY (sign POSITIVE): r(G2011, G2024). KEEP iff r_w >= +0.50 AND r_u >= +0.50; 2,000-draw bootstrap CI lower > 0 both
(seed 108); G6 sign-stable drop top-5 and E4 retention >= 0.5 (weighted). One-lens -> keep-weighted/unweighted.
OPPOSITE: both <= -0.30. PREDICTION: r_u(G2011, G2024) > +0.304 (E96's largest axis).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

COL = "account_t_d"
BAR = 0.50
N_BOOT = 2000
rng = np.random.default_rng(108)

print("=" * 108)
print("E108 — 2011 -> 2024 persistence of the gender log-odds gap in account ownership, developing panel")
print("=" * 108)
print("B46 worked cell: A 0.9/0.8, B 0.1/0.2, C 0.5/0.4 -> ranking kept -> r POSITIVE -> 'wider in 2011, wider in 2024'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", COL))
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev, COL, y))
HEAD = dev.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(v, Z):
    Z = np.column_stack([np.ones(len(v))] + [np.asarray(z, float) for z in Z])
    v = np.asarray(v, float)
    return v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]


g = grp[grp["group"] == "gender"]
A = g[g["group2"] == "men"].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
D = g[g["group2"] == "women"].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
    & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
SF = sorted(HEAD.index[ok])
print(f"\nbalanced gender set n {len(SF)} (E107 printed 66)")
if len(SF) < 50:
    raise SystemExit("ABORT: balanced set < 50")
L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "gender") & L["sub"]]["economy"]) & set(SF))
print(f"B51: sub-100 2024 gender economies in the set: {len(SUB)} {SUB}")
S = [s for s in SF if s not in SUB]
G = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
GPP = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)
HL = pd.DataFrame({y: logit(HEAD.loc[S, y]) for y in YEARS}, index=S)
W = POP.loc[S]
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(G2011, G2024)")
print("-" * 108)
x, y = G[2011], G[2024]
r_w, r_u = rw(x, y, W), ru(x, y)
arr = np.array(S)
bw, bu, bdec_w, bdec_u = [], [], [], []
LAG1 = [(2011, 2014), (2014, 2017), (2017, 2021), (2021, 2024)]
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    Gi, Wi = G.loc[i], W.loc[i].values
    bw.append(rw(Gi[2011], Gi[2024], Wi)); bu.append(ru(Gi[2011], Gi[2024]))
    bdec_w.append(np.mean([rw(Gi[a], Gi[b], Wi) for a, b in LAG1]) - bw[-1])
    bdec_u.append(np.mean([ru(Gi[a], Gi[b]) for a, b in LAG1]) - bu[-1])
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
keep_idx = [s for s in S if s not in top5]
r_drop = rw(G.loc[keep_idx, 2011], G.loc[keep_idx, 2024], W.loc[keep_idx])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = np.sign(r_drop) == np.sign(r_w) and ret >= 0.5
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{ru(G.loc[keep_idx, 2011], G.loc[keep_idx, 2024]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
if lw and lu:
    verdict = "KEEP"
elif lw:
    verdict = "KEEP-WEIGHTED"
elif lu:
    verdict = "KEEP-UNWEIGHTED"
elif r_w <= -0.30 and r_u <= -0.30:
    verdict = "DISCARD (OPPOSITE)"
else:
    verdict = "DISCARD"
print(f"VERDICT (primary): {verdict}")
print(f"PREDICTION: r_u {r_u:+.3f} > +0.304 -> {'HIT' if r_u > 0.304 else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 5x5 cross-wave matrix (upper w, lower u):")
print("        " + "".join(f"{t:>9d}" for t in YEARS))
for a in YEARS:
    row = []
    for b in YEARS:
        if a == b:
            row.append("      ---")
        elif YEARS.index(a) < YEARS.index(b):
            row.append(f"{rw(G[a], G[b], W):+9.3f}")
        else:
            row.append(f"{ru(G[a], G[b]):+9.3f}")
    print(f"{a:>8d}" + "".join(row))
for lag in (1, 2, 3, 4):
    pairs = [(YEARS[k], YEARS[k + lag]) for k in range(len(YEARS) - lag)]
    print(f"     lag-{lag} mean r_w {np.mean([rw(G[a], G[b], W) for a, b in pairs]):+.3f}  "
          f"r_u {np.mean([ru(G[a], G[b]) for a, b in pairs]):+.3f}  ({len(pairs)} pairs)")
dw = np.mean([rw(G[a], G[b], W) for a, b in LAG1]) - r_w
du = np.mean([ru(G[a], G[b]) for a, b in LAG1]) - r_u
for nm, d0, bd in (("w", dw, bdec_w), ("u", du, bdec_u)):
    c = ci(bd)
    print(f"     decay lag-1 minus lag-4 ({nm}) {d0:+.3f} [{c[0]:+.3f},{c[1]:+.3f}] -> "
          f"{'drifting' if c[0] > 0 else 'consistent with a stable trait plus wave noise'}")
print("SEC2 B16 path: median G " + " / ".join(f"{G[t].median():+.3f}" for t in YEARS)
      + "; pop-weighted mean G " + " / ".join(f"{np.average(G[t], weights=W):+.3f}" for t in YEARS))
print("     median pp gap " + " / ".join(f"{GPP[t].median():+.2f}" for t in YEARS))
print(f"SEC3 B13 pp twin r(Gpp2011, Gpp2024): w {rw(GPP[2011], GPP[2024], W):+.3f}  u {ru(GPP[2011], GPP[2024]):+.3f}")
loo_w = {s: rw(G.drop(s)[2011], G.drop(s)[2024], W.drop(s)) - r_w for s in S}
loo_u = {s: ru(G.drop(s)[2011], G.drop(s)[2024]) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC4 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_})  u {loo_u[bu_]:+.3f} ({bu_})")
print(f"SEC5 Kish neff {kish(W):.2f} (above)")
R = REG.reindex(S)
xd = G[2011] - G[2011].groupby(R).transform("mean")
yd = G[2024] - G[2024].groupby(R).transform("mean")
print(f"SEC6 region-demeaned r_u(G2011, G2024) {ru(xd, yd):+.3f}; regions {R.value_counts().to_dict()}")
for rg in R.unique():
    T = G[R == rg]
    if len(T) >= 8:
        print(f"     within {rg[:40]:40s} n {len(T):2d}  r_u {ru(T[2011], T[2024]):+.3f}")
pr = ru(resid(G[2011], [HL[2011], HL[2024]]), resid(G[2024], [HL[2011], HL[2024]]))
print(f"SEC7 partial r_u(G2011, G2024 | logit headline 2011, 2024) {pr:+.3f}")
out = G.copy()
out.columns = [f"G{t}" for t in YEARS]
out["region"] = R
out["pop2024"] = W
out.round(4).to_csv("e108_cells.csv")
print("\nwrote e108_cells.csv")
