"""E109 — does the 2011 gender gap in account ownership line up with the 2024 gender gap in formal saving?
Registered 2026-10-17 BEFORE running (agenda 62.1; slot 1 / B2 thin frame `gender`). Subject parent E108
(chain E107 -> E108 -> E109, position 3 of 3, CAPPED). B5 level -> level lagged design; descriptive only.

FRAME: pan_grp developing panel; X = logit(men) - logit(women) on account_t_d 2011; Y = same on fin17a_17a1_d 2024;
clip [.005,.995]; B51 sub-100 2024 gender economies dropped from PRIMARY. Weights 2024 pop_adult.
PRIMARY (sign POSITIVE): r(Gacc2011, Gsav2024). KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw bootstrap CI lower > 0
both (seed 109); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION: partial r_u(Gacc2011, Gsav2024 | Gacc2024) retains < 0.5 x raw r_u (MISS if |raw r_u| < 0.10).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

ACC, SAV = "account_t_d", "fin17a_17a1_d"
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(109)

print("=" * 108)
print("E109 — 2011 gender account gap vs 2024 gender formal-saving gap (log-odds), developing panel")
print("=" * 108)
print("B46 worked cell: A 0.8/0.6, B 0.1/0.0, C 0.4/0.3 -> r POSITIVE -> 'widest account gap 2011, widest saving gap 2024'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", ACC))
print("G3:", fx.gate_variant("saved_formally", SAV))
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in (2011, 2024):
    print(f"G4 {ACC} {y}:", fx.gate_coverage(dev, ACC, y))
print(f"G4 {SAV} 2024:", fx.gate_coverage(dev, SAV, 2024))
HEAD = dev.pivot_table(index="countrynewwb", columns="year", values=ACC).reindex(columns=YEARS) * 100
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


def resid(v, Z, w=None):
    Z = np.column_stack([np.ones(len(v))] + [np.asarray(z, float) for z in Z])
    v = np.asarray(v, float)
    sw = np.ones(len(v)) if w is None else np.sqrt(np.asarray(w, float))
    b = np.linalg.lstsq(Z * sw[:, None], v * sw, rcond=None)[0]
    return v - Z @ b


g = grp[grp["group"] == "gender"]
piv = lambda col, sex: g[g["group2"] == sex].pivot_table(index="countrynewwb", columns="year",
                                                         values=col).reindex(columns=YEARS) * 100
AM, AF, SM, SF_ = piv(ACC, "men"), piv(ACC, "women"), piv(SAV, "men"), piv(SAV, "women")
idx = HEAD.index
ok = (HEAD[[2011, 2024]].notna().all(axis=1) & AM.reindex(idx)[[2011, 2024]].notna().all(axis=1)
      & AF.reindex(idx)[[2011, 2024]].notna().all(axis=1) & SM.reindex(idx)[2024].notna()
      & SF_.reindex(idx)[2024].notna() & POP.reindex(idx).notna())
S0 = sorted(idx[ok])
print(f"\nset with X, Y, headline, pop: n {len(S0)}")
if len(S0) < 40:
    raise SystemExit("ABORT: set < 40")
L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "gender") & L["sub"]]["economy"]) & set(S0))
print(f"B51: sub-100 2024 gender economies in the set: {len(SUB)} {SUB} (2024-only limit: the listing covers 2024 cells)")
S = [s for s in S0 if s not in SUB]
GA = pd.DataFrame({y: logit(AM.loc[S, y]) - logit(AF.loc[S, y]) for y in YEARS}, index=S)
GS = pd.DataFrame({y: logit(SM.loc[S, y]) - logit(SF_.loc[S, y]) for y in YEARS}, index=S)
PA = pd.DataFrame({y: AM.loc[S, y] - AF.loc[S, y] for y in YEARS}, index=S)
PS = pd.DataFrame({y: SM.loc[S, y] - SF_.loc[S, y] for y in YEARS}, index=S)
HL = pd.DataFrame({y: logit(HEAD.loc[S, y]) for y in YEARS}, index=S)
W = POP.loc[S]
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(Gacc2011, Gsav2024)")
print("-" * 108)
x, y = GA[2011], GS[2024]
r_w, r_u = rw(x, y, W), ru(x, y)
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(rw(GA.loc[i, 2011], GS.loc[i, 2024], W.loc[i].values)); bu.append(ru(GA.loc[i, 2011], GS.loc[i, 2024]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = rw(GA.loc[kp, 2011], GS.loc[kp, 2024], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{ru(GA.loc[kp, 2011], GS.loc[kp, 2024]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -0.30 and r_u <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
pu = ru(resid(x, [GA[2024]]), resid(y, [GA[2024]]))
pw_ = rw(resid(x, [GA[2024]], W), resid(y, [GA[2024]], W), W)
retp = pu / r_u if r_u != 0 else float("nan")
hit = abs(r_u) >= 0.10 and retp < 0.5
print(f"PREDICTION: partial r_u | Gacc2024 {pu:+.3f}, retention {retp:.2f} -> {'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 same-wave r(Gacc2024, Gsav2024): w {rw(GA[2024], GS[2024], W):+.3f}  u {ru(GA[2024], GS[2024]):+.3f}")
print(f"     r(Gacc2011, Gacc2024) on this set: w {rw(GA[2011], GA[2024], W):+.3f}  u {ru(GA[2011], GA[2024]):+.3f}")
print(f"SEC2 partial | Gacc2024: w {pw_:+.3f}  u {pu:+.3f}")
ph_u = ru(resid(x, [HL[2011], HL[2024]]), resid(y, [HL[2011], HL[2024]]))
ph_w = rw(resid(x, [HL[2011], HL[2024]], W), resid(y, [HL[2011], HL[2024]], W), W)
print(f"SEC3 partial | logit headline 2011, 2024: w {ph_w:+.3f}  u {ph_u:+.3f}")
m21 = GA[2021].notna() & GS[2021].notna()
T = [s for s in S if m21[s]]
print(f"SEC4 B50 adjacent-wave r 2021->2024 on {len(T)} with 2021 cells: Gacc w {rw(GA.loc[T, 2021], GA.loc[T, 2024], W[T]):+.3f} "
      f"u {ru(GA.loc[T, 2021], GA.loc[T, 2024]):+.3f};  Gsav w {rw(GS.loc[T, 2021], GS.loc[T, 2024], W[T]):+.3f} "
      f"u {ru(GS.loc[T, 2021], GS.loc[T, 2024]):+.3f}")
path = []
for t in YEARS:
    a = GA[t].dropna()
    s_ = GS[t].dropna()
    pa = f"Gacc {a.median():+.3f}/{np.average(a, weights=W[a.index]):+.3f} (n{len(a)})"
    ps = (f"Gsav {s_.median():+.3f}/{np.average(s_, weights=W[s_.index]):+.3f} (n{len(s_)})" if len(s_) >= 30
          else f"Gsav n{len(s_)} < 30")
    path.append(f"     {t}: {pa}   {ps}")
print("SEC5 B16 path (median / pop-weighted mean):\n" + "\n".join(path))
print(f"SEC6 B13 pp twin r(Gpp_acc2011, Gpp_sav2024): w {rw(PA[2011], PS[2024], W):+.3f}  u {ru(PA[2011], PS[2024]):+.3f}"
      f"; median pp saving gap 2024 {PS[2024].median():+.2f}")
loo_w = {s: rw(GA.drop(s)[2011], GS.drop(s)[2024], W.drop(s)) - r_w for s in S}
loo_u = {s: ru(GA.drop(s)[2011], GS.drop(s)[2024]) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC7 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_})  u {loo_u[bu_]:+.3f} ({bu_})")
R = REG.reindex(S)
xd = x - x.groupby(R).transform("mean")
yd = y - y.groupby(R).transform("mean")
print(f"SEC8 region-demeaned r_u {ru(xd, yd):+.3f}; regions {R.value_counts().to_dict()}")
print(f"SEC9 Kish neff {kish(W):.2f} (above)")
m14 = GS[2014].notna()
T14 = [s for s in S if m14[s]]
if len(T14) >= 30:
    print(f"SEC10 reverse-order r(Gsav2014, Gacc2024) on {len(T14)}: w {rw(GS.loc[T14, 2014], GA.loc[T14, 2024], W[T14]):+.3f} "
          f"u {ru(GS.loc[T14, 2014], GA.loc[T14, 2024]):+.3f}; forward r(Gacc2014, Gsav2024) same set: "
          f"w {rw(GA.loc[T14, 2014], GS.loc[T14, 2024], W[T14]):+.3f} u {ru(GA.loc[T14, 2014], GS.loc[T14, 2024]):+.3f}")
else:
    print(f"SEC10 reverse-order: only {len(T14)} economies with 2014 saving cells (< 30) -> not computed")
out = pd.DataFrame({"Gacc2011": GA[2011], "Gacc2021": GA[2021], "Gacc2024": GA[2024], "Gsav2014": GS[2014],
                    "Gsav2021": GS[2021], "Gsav2024": GS[2024], "pp_sav2024": PS[2024], "region": R, "pop2024": W})
out.round(4).to_csv("e109_cells.csv")
print("\nwrote e109_cells.csv")
