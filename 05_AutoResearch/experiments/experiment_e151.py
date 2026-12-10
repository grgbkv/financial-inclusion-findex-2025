"""E151 — net of each wave's own AGE ACCOUNT gap (25+ minus 15-24), does the age gap in receiving wage payments (fin32)
keep its cross-economy ordering 2014 -> 2024?  Registered 2026-12-02 BEFORE running (parent E139, chain E139 -> E151,
position 2 of 3; E150 design VERBATIM as METHOD with axis and outcome swapped; family 'account-net partial persistence',
cell 5: E136/E147/E149/E150/E151).

DESIGN: E139's set (62) restricted to economies with age_cat account cells 2014 and 2024. e_t = residual of G_t on
GA_t (OLS with intercept; weighted lens: pop-weighted WLS + weighted r). PRIMARY (sign POSITIVE): r(e2014, e2024).
KEEP iff partial r_w >= +0.30 AND r_u >= +0.30, 2,000-draw bootstrap (residuals re-fitted per draw; seed 151) CI lower
> 0 both; G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION (B56): partial r_u >= +0.35 HIT (NOT a restatement); < +0.25 MISS; else UNINFORMATIVE.
SCALE LEG (B68, registered): pp-twin partial r_u >= +0.20 -> 'scale-robust', else 'scale-dependent' (label, not a status change).
"""
import numpy as np
import pandas as pd

from harness import Findex

EID, COL, SEED = "E151", "fin32", 151
W4 = [2014, 2017, 2021, 2024]
BAR, N_BOOT = 0.30, 2000
rng = np.random.default_rng(SEED)
HI_, LO_, AX = "age 25+", "ages 15-24", "age_cat"

print("=" * 108)
print(f"{EID} — age (25+ minus 15-24) gap in {COL}, 2014 -> 2024 persistence NET of each wave's age account gap (partial r)")
print("=" * 108)
print("B46 worked cell: G = GA + u; if u14, u24 independent the partial ~ 0 although r(G14, G24) is high.")

fx = Findex()
dev = fx.pan_dev
for y in (2014, 2024):
    print(f"G4 {COL} {y}:", fx.gate_coverage(dev, COL, y))
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]


def kish(w):
    w = np.asarray(w, float); return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995); return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(y, x, w=None):
    y, x = np.asarray(y, float), np.asarray(x, float)
    w = np.ones_like(y) if w is None else np.asarray(w, float)
    X = np.column_stack([np.ones_like(x), x])
    sw = np.sqrt(w)
    b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return y - X @ b


def partial(G14, G24, A14, A24, w=None):
    e1, e2 = resid(G14, A14, w), resid(G24, A24, w)
    return rw(e1, e2, w) if w is not None else ru(e1, e2)


g = grp[grp["group"] == AX]
piv = lambda col, k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                     values=col).reindex(columns=W4) * 100
TI, TO = piv(COL, HI_), piv(COL, LO_)
idx = TI.index.union(TO.index)
TI, TO = TI.reindex(idx), TO.reindex(idx)
ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
S0 = sorted(idx[ok])
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == AX) & L["sub"]]["economy"])
S1 = [s for s in S0 if s not in subc]
AI, AO = piv("account_t_d", HI_).reindex(S1), piv("account_t_d", LO_).reindex(S1)
okA = AI[[2014, 2024]].notna().all(axis=1) & AO[[2014, 2024]].notna().all(axis=1)
S = [s for s in S1 if okA[s]]
print(f"E139 set {len(S1)}; with age_cat account cells 2014 and 2024: {len(S)}; dropped {sorted(set(S1) - set(S))}")
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")

G = pd.DataFrame({y: logit(TI.loc[S, y]) - logit(TO.loc[S, y]) for y in W4}, index=S)
GA = pd.DataFrame({y: logit(AI.loc[S, y]) - logit(AO.loc[S, y]) for y in (2014, 2024)}, index=S)
P = pd.DataFrame({y: TI.loc[S, y] - TO.loc[S, y] for y in (2014, 2024)}, index=S)
PA = pd.DataFrame({y: AI.loc[S, y] - AO.loc[S, y] for y in (2014, 2024)}, index=S)
W = POP.loc[S]

C = pd.read_csv("e139_cells.csv", index_col=0)
cm = [s for s in S if s in C.index]
print(f"E139 set reproduced: {len(S1)} vs e139_cells.csv {len(C)}; common {len(set(S1) & set(C.index))}")
dev_ = max(float((G.loc[cm, y] - C.loc[cm, f"G_{y}"]).abs().max()) for y in W4)
print(f"Consistency vs e139_cells.csv on {len(cm)} common economies: max |dev| {dev_:.5f}")
if dev_ > 1e-3:
    raise SystemExit("ABORT: consistency check failed")
devA = max(float((GA.loc[cm, y] - C.loc[cm, f"Gacc_{y}"]).abs().max()) for y in (2014, 2024))
print(f"Consistency of account gaps vs e139_cells.csv Gacc: max |dev| {devA:.5f}")

print("\nB16 path (medians, log-odds): " + "; ".join(f"{y} G {G[y].median():+.3f}" for y in W4) +
      f" | GA 2014 {GA[2014].median():+.3f}, 2024 {GA[2024].median():+.3f}")
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — partial r(e2014, e2024), e_t = G_t residualised on GA_t")
print("-" * 108)
x1, x2, a1, a2 = G[2014], G[2024], GA[2014], GA[2024]
p_w, p_u = partial(x1, x2, a1, a2, W), partial(x1, x2, a1, a2)
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(partial(x1.loc[i], x2.loc[i], a1.loc[i], a2.loc[i], W.loc[i].values))
    bu.append(partial(x1.loc[i], x2.loc[i], a1.loc[i], a2.loc[i]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
p_drop = partial(x1.loc[kp], x2.loc[kp], a1.loc[kp], a2.loc[kp], W.loc[kp])
ret = p_drop / p_w if p_w != 0 else float("nan")
g6 = bool(np.sign(p_drop) == np.sign(p_w) and ret >= 0.5)
print(f"partial r_w {p_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   partial r_u {p_u:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: partial r_w without top-5 {p_drop:+.3f}, retention {ret:.2f}, ok {g6}; partial r_u without top-5 "
      f"{partial(x1.loc[kp], x2.loc[kp], a1.loc[kp], a2.loc[kp]):+.3f}")
lw = p_w >= BAR and ci(bw)[0] > 0 and g6
lu = p_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (p_w <= -BAR and p_u <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
pred = "HIT" if p_u >= 0.35 else ("MISS" if p_u < 0.25 else "UNINFORMATIVE")
print(f"PREDICTION (NOT restatement-dominated): partial r_u {p_u:+.3f} -> {pred}")
pp_u = partial(P[2014], P[2024], PA[2014], PA[2024])
print(f"SCALE LEG (B68): pp-twin partial r_u {pp_u:+.3f} vs +0.20 -> {'scale-robust' if pp_u >= 0.20 else 'scale-dependent'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 raw r(G14, G24) on this set: w {rw(x1, x2, W):+.3f} u {ru(x1, x2):+.3f}; account r(GA14, GA24): "
      f"w {rw(a1, a2, W):+.3f} u {ru(a1, a2):+.3f}")
print(f"SEC2 within-wave R^2 of G on GA (u): 2014 {ru(x1, a1) ** 2:.3f}, 2024 {ru(x2, a2) ** 2:.3f}; "
      f"(w): 2014 {rw(x1, a1, W) ** 2:.3f}, 2024 {rw(x2, a2, W) ** 2:.3f}")
print(f"SEC3 pp-twin partial: w {partial(P[2014], P[2024], PA[2014], PA[2024], W):+.3f}  "
      f"u {partial(P[2014], P[2024], PA[2014], PA[2024]):+.3f}")
loo = {s: partial(x1.drop(s), x2.drop(s), a1.drop(s), a2.drop(s)) for s in S}
loow = {s: partial(x1.drop(s), x2.drop(s), a1.drop(s), a2.drop(s), W.drop(s)) - p_w for s in S}
bw_ = max(loow, key=lambda k: abs(loow[k]))
print(f"SEC4 LOO partial u range [{min(loo.values()):+.3f}, {max(loo.values()):+.3f}]; largest weighted LOO "
      f"{loow[bw_]:+.3f} ({bw_})")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC5 region-demeaned partial u {partial(dm(x1), dm(x2), dm(a1), dm(a2)):+.3f}")
e24 = resid(x2, a2)
print(f"SEC6 cross-lag r(G14, e2024) u {ru(x1, e24):+.3f}; r(e2014, G24) u {ru(resid(x1, a1), x2):+.3f}")
out = pd.DataFrame({"G_2014": x1, "G_2024": x2, "Gacc_2014": a1, "Gacc_2024": a2,
                    "e_2014_u": resid(x1, a1), "e_2024_u": resid(x2, a2), "pop": W})
out.round(4).to_csv("e151_cells.csv")
print("\nwrote e151_cells.csv")
