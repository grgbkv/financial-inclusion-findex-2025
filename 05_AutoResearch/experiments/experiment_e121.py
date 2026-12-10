"""E121 — across developing economies, did the within-country AGE gap in account ownership (25+ minus 15-24, log-odds)
narrow more over 2014 -> 2024 where mobile-money account ownership expanded more? Registered 2026-10-30 BEFORE running
(slot 1 / B2: age_cat x mobileaccount_t_d, a cross never cut; new chain; E93 METHOD ancestor and SEEN comparator).

FRAME: pan_grp developing panel, age_cat; G = logit(25+) - logit(15-24), clip [.005,.995]; N = G2014 - G2024;
X = dM = mobileaccount_t_d (group all) 2024 - 2014, pp. Set: both age cells 2014/17/21/24 + mobile 2014 & 2024 + pop
(structural 53). PRIMARY (sign POSITIVE): r(dM, N). KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw bootstrap CI
lower > 0 both (seed 121); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted.
PREDICTION (B56, min separation 0.05): r_u(dM, N) - r_u(dA, N) >= +0.05 HIT; <= -0.05 MISS.
"""
import numpy as np
import pandas as pd

from harness import Findex

W4 = [2014, 2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(121)
OLD, YNG = "age 25+", "ages 15-24"

print("=" * 108)
print("E121 — age gap in account ownership, 2014 -> 2024 narrowing vs mobile-money expansion, developing panel")
print("=" * 108)
print("B46 worked cell: A dM +40, N +0.5; B dM +2, N 0; C dM +15, N +0.2 -> r POSITIVE -> 'where mobile money spread "
      "most, the young closed more of their account gap with adults 25+'.")

fx = Findex()
dev = fx.pan_dev
print("\nG3: registry headline columns account_t_d, mobileaccount_t_d")
for c in ("account_t_d", "mobileaccount_t_d"):
    for y in (2014, 2024):
        print(f"G4 {c} {y}:", fx.gate_coverage(dev, c, y))
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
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


def resid(v, z, w=None):
    v, z = np.asarray(v, float), np.asarray(z, float)
    w = np.ones_like(v) if w is None else np.asarray(w, float)
    Z = np.column_stack([np.ones_like(z), z])
    b = np.linalg.lstsq(Z * np.sqrt(w)[:, None], v * np.sqrt(w), rcond=None)[0]
    return v - Z @ b


g = grp[grp["group"] == "age_cat"]
piv = lambda col, k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                     values=col).reindex(columns=W4) * 100
TO, TY = piv("account_t_d", OLD), piv("account_t_d", YNG)
MO, MY = piv("mobileaccount_t_d", OLD), piv("mobileaccount_t_d", YNG)
H = lambda col: dev.pivot_table(index="countrynewwb", columns="year", values=col).reindex(columns=W4) * 100
HM, HA = H("mobileaccount_t_d"), H("account_t_d")
idx = TO.index.union(TY.index)
TO, TY = TO.reindex(idx), TY.reindex(idx)
ok = (TO.notna().all(axis=1) & TY.notna().all(axis=1) & POP.reindex(idx).notna()
      & HM.reindex(idx)[[2014, 2024]].notna().all(axis=1) & HA.reindex(idx)[[2014, 2024]].notna().all(axis=1))
S0 = sorted(idx[ok])
print(f"\nB20 set (age cells 2014/17/21/24, mobile 2014 & 2024, pop): n {len(S0)} (developing panel "
      f"{dev['countrynewwb'].nunique()})")
miss = sorted(set(dev["countrynewwb"].unique()) - set(S0))
pm = POP.reindex(miss).fillna(0)
print(f"  dropped {len(miss)}, {pm.sum() / POP.sum():.1%} of dev pop; largest {pm.sort_values(ascending=False).index[:4].tolist()}")
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == "age_cat") & L["sub"]]["economy"])
SUB = sorted(s for s in S0 if s in subc)
print(f"B51: sub-100 2024 age_cat cells in the listing {len(subc)}; in the set {len(SUB)} {SUB} (2024-only listing)")
S = [s for s in S0 if s not in SUB]
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")

G = pd.DataFrame({y: logit(TO.loc[S, y]) - logit(TY.loc[S, y]) for y in W4}, index=S)
P = pd.DataFrame({y: TO.loc[S, y] - TY.loc[S, y] for y in W4}, index=S)
W = POP.loc[S]
print("\nB16 — HEADLINE level paths first (group all, same set, median %; mobile n non-null):")
for nm, T in (("mobileaccount_t_d", HM), ("account_t_d", HA)):
    T = T.loc[S]
    print(f"  {nm}: " + "  ".join(f"{y} {T[y].median():.1f} (n {T[y].notna().sum()})" for y in W4))
print("age gap path, account_t_d (log-odds median / pop-weighted mean; pp median; share 25+ ahead):")
for y in W4:
    print(f"  {y}: {G[y].median():+.3f} / {np.average(G[y], weights=W):+.3f}   pp {P[y].median():+.2f}   "
          f"ahead {(G[y] > 0).mean():.0%}")
X = HM.loc[S, 2024] - HM.loc[S, 2014]
dA = HA.loc[S, 2024] - HA.loc[S, 2014]
Y = G[2014] - G[2024]
print(f"X = dM median {X.median():+.1f}pp (IQR {X.quantile(.25):+.1f} to {X.quantile(.75):+.1f}); dA median "
      f"{dA.median():+.1f}; N median {Y.median():+.3f}, share narrowed {(Y > 0).mean():.0%}")
print(f"PRIMARY set n {len(S)}; B6 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(dM, N)")
print("-" * 108)
r_w, r_u = rw(X, Y, W), ru(X, Y)
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(rw(X.loc[i], Y.loc[i], W.loc[i].values))
    bu.append(ru(X.loc[i], Y.loc[i]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = rw(X.loc[kp], Y.loc[kp], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{ru(X.loc[kp], Y.loc[kp]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -BAR and r_u <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
rA_u, rA_w = ru(dA, Y), rw(dA, Y, W)
diff = r_u - rA_u
pred = "UNINFORMATIVE" if abs(diff) < 0.05 else ("HIT" if diff > 0 else "MISS")
print(f"PREDICTION: r_u(dM,N) {r_u:+.3f} - r_u(dA,N) {rA_u:+.3f} = {diff:+.3f} -> {pred}   (r_w(dA,N) {rA_w:+.3f})")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
pu = ru(resid(X, dA), resid(Y, dA))
pw = rw(resid(X, dA, W), resid(Y, dA, W), W)
print(f"SEC1 partial r(dM, N | dA): w {pw:+.3f}  u {pu:+.3f}   (r(dM, dA): w {rw(X, dA, W):+.3f} u {ru(X, dA):+.3f})")
Ypp = P[2014] - P[2024]
print(f"SEC2 pp twin r(dM, N_pp): w {rw(X, Ypp, W):+.3f}  u {ru(X, Ypp):+.3f}")
MG = (MO.reindex(S) - MY.reindex(S))
print("SEC3 age gap ON mobile money itself (25+ minus 15-24, pp; median, n, share 25+ ahead):")
for y in W4:
    v = MG[y].dropna()
    print(f"  {y}: " + (f"{v.median():+.2f} (n {len(v)}, ahead {(v > 0).mean():.0%})" if len(v) else "no cells"))
s21 = HM.loc[S, 2021].notna()
X21 = HM.loc[S, 2021] - HM.loc[S, 2014]
Y21 = G[2014] - G[2021]
print(f"SEC4 sub-span 2014->2021 r(dM, N) (n {s21.sum()}): w {rw(X21[s21], Y21[s21], W[s21]):+.3f}  "
      f"u {ru(X21[s21], Y21[s21]):+.3f}")
loo_u = {s: ru(X.drop(s), Y.drop(s)) for s in S}
loo_w = {s: rw(X.drop(s), Y.drop(s), W.drop(s)) for s in S}
print(f"SEC5 LOO range u [{min(loo_u.values()):+.3f}, {max(loo_u.values()):+.3f}]  w [{min(loo_w.values()):+.3f}, "
      f"{max(loo_w.values()):+.3f}] (largest-w-move {max(loo_w, key=lambda k: abs(loo_w[k] - r_w))})")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC6 region-demeaned r_u {ru(dm(X), dm(Y)):+.3f}")
X14 = HM.loc[S, 2014]
print(f"SEC7 2014 mobile LEVEL -> N: w {rw(X14, Y, W):+.3f}  u {ru(X14, Y):+.3f}")
adj = [ru(G[a], G[b]) for a, b in zip(W4[:-1], W4[1:])]
print(f"SEC8 B52 adjacent-wave r_u of G: {', '.join(f'{a:+.3f}' for a in adj)}; 10-year {ru(G[2014], G[2024]):+.3f}")
print(f"SEC9 Kish neff {kish(W):.2f} of {len(S)}")
out = G.add_prefix("G_").join(P.add_prefix("pp_"))
out["dM"], out["dA"], out["N"], out["pop"] = X, dA, Y, W
out.round(4).to_csv("e121_cells.csv")
print("\nwrote e121_cells.csv")
