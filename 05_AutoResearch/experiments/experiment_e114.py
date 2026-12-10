"""E114 — does the 2014 education gap in emergency funds (fin24aP) order the 2024 education gap in ANY saving
(save_any_t_d) beyond the saving gap's own earlier level? Registered 2026-10-23 BEFORE running (slot 1 / B2: thin
country frame `education`; lagged design B5; agenda 68.1 repair of E113's infeasible saving measure). Subject parent
none (E113 produced no finding); E111/E113 question source and METHOD.

FRAME: pan_grp developing panel, group education; G = logit(secondary+) - logit(primary or less), clip [.005,.995];
balanced set: both cells fin24aP 2014, save_any_t_d 2014/2017/2024, 2024 pop_adult; B51 sub-100 economies dropped.
Structural count printed before registration: 76 balanced -> 69 after B51 (cell availability only).
PRIMARY (sign POSITIVE; B49 split baseline): partial r(GF2014, GS2024 | GS2017). KEEP iff r_w >= +0.30 AND
r_u >= +0.30; 2,000-draw bootstrap CI lower > 0 both (seed 114); G6 sign + E4 retention >= 0.5 (weighted). One lens ->
keep-weighted/unweighted. OPPOSITE both <= -0.30. NAIVE twin partial r(GF2014, GS2024 | GS2014) printed, unbarred.
PREDICTION: primary partial r_u > reverse split partial r_u(GS2014, GF2024 | GF2017).
"""
import numpy as np
import pandas as pd

from harness import Findex

FUND, SAV, ACC = "fin24aP", "save_any_t_d", "account_t_d"
W4 = [2014, 2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(114)
HI_, LO_ = "secondary edu or more", "prim edu or less"

print("=" * 108)
print("E114 — 2014 education fund gap (fin24aP) vs 2024 education any-saving gap (save_any_t_d) | 2017 saving gap")
print("=" * 108)
print("B46 worked cell: A GF14 1.2, GS17 0.8 -> GS24 1.4; B 0.3, 0.8 -> 0.6; C 0.7, 0.5 -> 0.6 -> partial POSITIVE -> "
      "'where the less-educated lagged most on funds in 2014, they sat further behind on saving in 2024 than their "
      "2017 saving gap ordered'.")

fx = Findex()
print("\nG3:", fx.gate_variant("resilience", FUND), "(declared reading: 'possible to come up with emergency funds')")
print("G3:", fx.gate_variant("saved_formally", SAV), "(DECLARED: any saving, a concept outside the registry; "
      "not the formal-saving headline)")
dev = fx.pan_dev
for col in (FUND, SAV):
    for y in W4:
        print(f"G4 {col} {y}:", fx.gate_coverage(dev, col, y))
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


def resid(v, Z, w=None):
    Z = np.column_stack([np.ones(len(v))] + [np.asarray(z, float) for z in Z])
    v = np.asarray(v, float)
    sw = np.ones(len(v)) if w is None else np.sqrt(np.asarray(w, float))
    b = np.linalg.lstsq(Z * sw[:, None], v * sw, rcond=None)[0]
    return v - Z @ b


def pw(x, y, Z, w):
    return rw(resid(x, Z, w), resid(y, Z, w), w)


def pu(x, y, Z):
    return ru(resid(x, Z), resid(y, Z))


g = grp[grp["group"] == "education"]
piv = lambda col, k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                     values=col).reindex(columns=W4) * 100
FI, FO = piv(FUND, HI_), piv(FUND, LO_)
SI, SO = piv(SAV, HI_), piv(SAV, LO_)
AI, AO = piv(ACC, HI_), piv(ACC, LO_)
idx = FI.index.union(FO.index).union(SI.index).union(SO.index)
FI, FO, SI, SO, AI, AO = (t.reindex(idx) for t in (FI, FO, SI, SO, AI, AO))
ok = (FI[2014].notna() & FO[2014].notna() & SI[[2014, 2017, 2024]].notna().all(axis=1)
      & SO[[2014, 2017, 2024]].notna().all(axis=1) & POP.reindex(idx).notna())
S0 = sorted(idx[ok])
print(f"\nB20 balanced set (fund 2014, saving 2014/2017/2024 both cells, pop): n {len(S0)} "
      f"(developing panel {dev['countrynewwb'].nunique()})")
miss = sorted(set(dev["countrynewwb"].unique()) - set(S0))
pm = POP.reindex(miss).fillna(0)
print(f"  dropped {len(miss)}, {pm.sum() / POP.sum():.1%} of dev pop; largest {pm.sort_values(ascending=False).index[:3].tolist()}")
L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "education") & L["sub"]]["economy"]) & set(S0))
print(f"B51: sub-100 2024 education economies in the set: {len(SUB)} {SUB if len(SUB) <= 10 else '(>10, not named)'}")
S = [s for s in S0 if s not in SUB]
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")


def gaps(T1, T0, ss, ys, pp=False):
    return pd.DataFrame({y: (T1.loc[ss, y] - T0.loc[ss, y]) if pp else (logit(T1.loc[ss, y]) - logit(T0.loc[ss, y]))
                         for y in ys}, index=ss)


GF = gaps(FI, FO, S, W4)
GS = gaps(SI, SO, S, W4)
GA = gaps(AI, AO, S, [2014])
PF, PS = gaps(FI, FO, S, W4, pp=True), gaps(SI, SO, S, W4, pp=True)
W = POP.loc[S]
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — split-baseline partial r(GF2014, GS2024 | GS2017)  [B49]")
print("-" * 108)
x, y, z = GF[2014], GS[2024], GS[2017]
r_w, r_u = pw(x, y, [z], W), pu(x, y, [z])
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(pw(x.loc[i], y.loc[i], [z.loc[i]], W.loc[i].values)); bu.append(pu(x.loc[i], y.loc[i], [z.loc[i]]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = pw(x.loc[kp], y.loc[kp], [z.loc[kp]], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"partial r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   partial r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{pu(x.loc[kp], y.loc[kp], [z.loc[kp]]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -0.30 and r_u <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
nw, nu = pw(x, y, [GS[2014]], W), pu(x, y, [GS[2014]])
print(f"NAIVE twin (B49 diagnostic, unbarred) partial r(GF2014, GS2024 | GS2014): w {nw:+.3f}  u {nu:+.3f};  "
      f"D = split - naive: w {r_w - nw:+.3f}  u {r_u - nu:+.3f}")
print(f"B52 saving gap adjacent-wave r (same set) 2014->2017: w {rw(GS[2014], GS[2017], W):+.3f} "
      f"u {ru(GS[2014], GS[2017]):+.3f};  2017->2021 (n {GS[[2017, 2021]].dropna().shape[0]}) u "
      f"{ru(*GS[[2017, 2021]].dropna().T.values):+.3f}")
GS0, GF0 = gaps(SI, SO, S0, [2014, 2017, 2024]), gaps(FI, FO, S0, [2014])
print(f"B51 sensitivity (sub-100 kept, unbarred, n {len(S0)}): w {pw(GF0[2014], GS0[2024], [GS0[2017]], POP.loc[S0]):+.3f}"
      f"  u {pu(GF0[2014], GS0[2024], [GS0[2017]]):+.3f}")
Sr = [s for s in S if pd.notna(FI.loc[s, 2024]) and pd.notna(FO.loc[s, 2024])
      and pd.notna(FI.loc[s, 2017]) and pd.notna(FO.loc[s, 2017])]
rev_u = pu(GS.loc[Sr, 2014], GF.loc[Sr, 2024], [GF.loc[Sr, 2017]])
rev_w = pw(GS.loc[Sr, 2014], GF.loc[Sr, 2024], [GF.loc[Sr, 2017]], W.loc[Sr])
print(f"PREDICTION: primary partial r_u {r_u:+.3f} vs reverse split partial r_u(GS2014, GF2024 | GF2017) {rev_u:+.3f} "
      f"(w {rev_w:+.3f}; n {len(Sr)}) -> {'HIT' if r_u > rev_u else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print(f"SEC1 raw r(GF14, GS24) w {rw(x, y, W):+.3f} u {ru(x, y):+.3f} | contemporaneous r(GF14, GS14) w "
      f"{rw(x, GS[2014], W):+.3f} u {ru(x, GS[2014]):+.3f} | r(GF24, GS24) (n {len(Sr)}) w "
      f"{rw(GF.loc[Sr, 2024], GS.loc[Sr, 2024], W.loc[Sr]):+.3f} u {ru(GF.loc[Sr, 2024], GS.loc[Sr, 2024]):+.3f} | "
      f"saving persistence r(GS14, GS24) w {rw(GS[2014], y, W):+.3f} u {ru(GS[2014], y):+.3f}; "
      f"r(GS17, GS24) w {rw(z, y, W):+.3f} u {ru(z, y):+.3f}")
print("SEC2 B16 path (n / median / pop-weighted mean of the log-odds gap; pp median):")
for nm, G, P in (("GS saving", GS, PS), ("GF fund", GF, PF)):
    for t in W4:
        v = G[t].dropna()
        print(f"     {nm} {t}: n {len(v)}  {v.median():+.3f} / {np.average(v, weights=W.loc[v.index]):+.3f}   "
              f"(pp median {P[t].dropna().median():+.2f})" if len(v) else f"     {nm} {t}: n 0")
print(f"SEC3 B13 pp twin partial: w {pw(PF[2014], PS[2024], [PS[2017]], W):+.3f}  u {pu(PF[2014], PS[2024], [PS[2017]]):+.3f}")
sa = [s for s in S if pd.notna(GA.loc[s, 2014])]  # post-run fix: 2014 account-gap cells missing for some economies
print(f"SEC4 partial | GS2017 and education account gap 2014 (n {len(sa)}): "
      f"w {pw(x.loc[sa], y.loc[sa], [z.loc[sa], GA.loc[sa, 2014]], W.loc[sa]):+.3f}  "
      f"u {pu(x.loc[sa], y.loc[sa], [z.loc[sa], GA.loc[sa, 2014]]):+.3f}")
print(f"SEC4b partial | GS2017 and GS2014: w {pw(x, y, [z, GS[2014]], W):+.3f}  u {pu(x, y, [z, GS[2014]]):+.3f}")
for a, b in zip(W4[:-1], W4[1:]):
    ss = [s for s in S if GF.loc[s, [a]].notna().all() and GS.loc[s, [a, b]].notna().all()]
    if len(ss) >= 20:
        print(f"SEC5 adjacent window {a}->{b} naive partial r(GF{a}, GS{b} | GS{a}) n {len(ss)}: "
              f"w {pw(GF.loc[ss, a], GS.loc[ss, b], [GS.loc[ss, a]], W.loc[ss]):+.3f}  "
              f"u {pu(GF.loc[ss, a], GS.loc[ss, b], [GS.loc[ss, a]]):+.3f}  (printed only; B14)")
loo_w = {s: pw(x.drop(s), y.drop(s), [z.drop(s)], W.drop(s)) - r_w for s in S}
loo_u = {s: pu(x.drop(s), y.drop(s), [z.drop(s)]) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC6 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC7 region-demeaned partial r_u {pu(dm(x), dm(y), [dm(z)]):+.3f}")
print(f"SEC8 Kish neff {kish(W):.2f} of {len(S)} (parent pan_dev 2024 {kish(POP.dropna()):.2f})")
print(f"SEC9 B50 fund gap adjacent-wave r 2014->2017 (n {GF[[2014, 2017]].dropna().shape[0]}): u "
      f"{ru(*GF[[2014, 2017]].dropna().T.values):+.3f}")
out = GF.add_prefix("Gfund_").join(GS.add_prefix("Gsav_")).join(GA.add_prefix("Gacc_"))
out["pop"] = W
out.round(4).to_csv("e114_cells.csv")
print("\nwrote e114_cells.csv")
