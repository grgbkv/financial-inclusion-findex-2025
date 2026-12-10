"""E116 — does the 2014 AGE gap in emergency funds (fin24aP; 25+ minus 15-24) order the 2024 age gap in ANY saving
(save_any_t_d) beyond the saving gap's own 2014 and 2017 levels? Registered 2026-10-25 BEFORE running (slot 1 / B2:
thinnest country frame `age_cat`; lagged design B5; agenda 70.1). Subject parent E114 (chain E114 -> E115 -> E116,
position 3 of 3). E115 copied exactly except the axis, the seed and the prediction's minimum-separation clause.

FRAME: pan_grp developing panel, group age_cat; G = logit(age 25+) - logit(ages 15-24), clip [.005,.995]; balanced set:
both cells fin24aP 2014, save_any_t_d 2014/2017/2024, 2024 pop_adult; B51 sub-100 dropped.
Structural count printed before registration: 76 balanced -> 70 after B51 (cell availability only).
PRIMARY (sign POSITIVE): partial r(GF2014, GS2024 | GS2017, GS2014). KEEP iff r_w >= +0.30 AND r_u >= +0.30;
2,000-draw bootstrap CI lower > 0 both (seed 116); G6 sign + E4 retention >= 0.5 (weighted). One lens ->
keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION (tests item 69.1, min separation 0.05): two-wave r_u < single-control r_u (| GS2017) by >= 0.05.
"""
import numpy as np
import pandas as pd

from harness import Findex

FUND, SAV, ACC = "fin24aP", "save_any_t_d", "account_t_d"
W4 = [2014, 2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(116)
HI_, LO_ = "age 25+", "ages 15-24"

print("=" * 108)
print("E116 — 2014 age fund gap (fin24aP) vs 2024 age any-saving gap (save_any_t_d) | 2014+2017 saving gaps")
print("=" * 108)
print("B46 worked cell: A GF14 1.0, GS14 0.5, GS17 0.6 -> GS24 1.1; B 0.2, 0.5, 0.6 -> 0.5; C 0.6, 0.4, 0.4 -> 0.5 "
      "-> partial POSITIVE -> 'where the young lagged most on funds in 2014, they sat further "
      "behind on saving in 2024 than their 2014 and 2017 saving gaps ordered'.")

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


g = grp[grp["group"] == "age_cat"]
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
SUB = sorted(set(L[(L["axis"] == "age_cat") & L["sub"]]["economy"]) & set(S0))
print(f"B51: sub-100 2024 age_cat economies in the set: {len(SUB)} {SUB if len(SUB) <= 10 else '(>10, not named)'}")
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
print("PRIMARY — two-wave-control partial r(GF2014, GS2024 | GS2017, GS2014)  [agenda 69.1]")
print("-" * 108)
x, y, z, z0 = GF[2014], GS[2024], GS[2017], GS[2014]
r_w, r_u = pw(x, y, [z, z0], W), pu(x, y, [z, z0])
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(pw(x.loc[i], y.loc[i], [z.loc[i], z0.loc[i]], W.loc[i].values))
    bu.append(pu(x.loc[i], y.loc[i], [z.loc[i], z0.loc[i]]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = pw(x.loc[kp], y.loc[kp], [z.loc[kp], z0.loc[kp]], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"partial r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   partial r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{pu(x.loc[kp], y.loc[kp], [z.loc[kp], z0.loc[kp]]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -0.30 and r_u <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
sw_, su_ = pw(x, y, [z], W), pu(x, y, [z])
nw, nu = pw(x, y, [z0], W), pu(x, y, [z0])
print(f"E114-form single-control split partial (| GS2017, unbarred): w {sw_:+.3f}  u {su_:+.3f}")
print(f"NAIVE twin (| GS2014, unbarred): w {nw:+.3f}  u {nu:+.3f}")
pred = "UNINFORMATIVE" if abs(su_ - r_u) < 0.05 else ("HIT" if r_u < su_ else "MISS")
print(f"PREDICTION (item 69.1, min separation 0.05): two-wave r_u {r_u:+.3f} vs single-control r_u {su_:+.3f} "
      f"(diff {su_ - r_u:+.3f}) -> {pred}  (weighted {r_w:+.3f} vs {sw_:+.3f}, disclosed)")
print(f"B52 saving gap adjacent-wave r (same set) 2014->2017: w {rw(GS[2014], GS[2017], W):+.3f} "
      f"u {ru(GS[2014], GS[2017]):+.3f};  2017->2021 (n {GS[[2017, 2021]].dropna().shape[0]}) u "
      f"{ru(*GS[[2017, 2021]].dropna().T.values):+.3f}")
Sr = [s for s in S if pd.notna(FI.loc[s, 2024]) and pd.notna(FO.loc[s, 2024])
      and pd.notna(FI.loc[s, 2017]) and pd.notna(FO.loc[s, 2017])]
rev_u = pu(GS.loc[Sr, 2014], GF.loc[Sr, 2024], [GF.loc[Sr, 2017]])
print(f"reverse split partial r_u(GS2014, GF2024 | GF2017) (n {len(Sr)}): {rev_u:+.3f}  (printed only)")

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
print(f"SEC3 B13 pp twin partial: w {pw(PF[2014], PS[2024], [PS[2017], PS[2014]], W):+.3f}  u {pu(PF[2014], PS[2024], [PS[2017], PS[2014]]):+.3f}")
sa = [s for s in S if pd.notna(GA.loc[s, 2014])]  # post-run fix: 2014 account-gap cells missing for some economies
print(f"SEC4 partial | GS2017 and age account gap 2014 (n {len(sa)}): "
      f"w {pw(x.loc[sa], y.loc[sa], [z.loc[sa], GA.loc[sa, 2014]], W.loc[sa]):+.3f}  "
      f"u {pu(x.loc[sa], y.loc[sa], [z.loc[sa], GA.loc[sa, 2014]]):+.3f}")
print(f"SEC4b partial | GS2017, GS2014 and 2014 account gap (n {len(sa)}): "
      f"w {pw(x.loc[sa], y.loc[sa], [z.loc[sa], z0.loc[sa], GA.loc[sa, 2014]], W.loc[sa]):+.3f}  "
      f"u {pu(x.loc[sa], y.loc[sa], [z.loc[sa], z0.loc[sa], GA.loc[sa, 2014]]):+.3f}")
for a, b in zip(W4[:-1], W4[1:]):
    ss = [s for s in S if GF.loc[s, [a]].notna().all() and GS.loc[s, [a, b]].notna().all()]
    if len(ss) >= 20:
        print(f"SEC5 adjacent window {a}->{b} naive partial r(GF{a}, GS{b} | GS{a}) n {len(ss)}: "
              f"w {pw(GF.loc[ss, a], GS.loc[ss, b], [GS.loc[ss, a]], W.loc[ss]):+.3f}  "
              f"u {pu(GF.loc[ss, a], GS.loc[ss, b], [GS.loc[ss, a]]):+.3f}  (printed only; B14)")
loo_w = {s: pw(x.drop(s), y.drop(s), [z.drop(s), z0.drop(s)], W.drop(s)) - r_w for s in S}
loo_u = {s: pu(x.drop(s), y.drop(s), [z.drop(s), z0.drop(s)]) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC6 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC7 region-demeaned partial r_u {pu(dm(x), dm(y), [dm(z), dm(z0)]):+.3f}")
print(f"SEC8 Kish neff {kish(W):.2f} of {len(S)} (parent pan_dev 2024 {kish(POP.dropna()):.2f})")
print(f"SEC9 B50 fund gap adjacent-wave r 2014->2017 (n {GF[[2014, 2017]].dropna().shape[0]}): u "
      f"{ru(*GF[[2014, 2017]].dropna().T.values):+.3f}")
# B51 M2-floor sensitivity: primary WITH the sub-100 economies (unbarred)
GFa, GSa = gaps(FI, FO, S0, W4), gaps(SI, SO, S0, W4)
print(f"SEC10 B51 primary with the {len(SUB)} sub-100 economies included (n {len(S0)}): w "
      f"{pw(GFa[2014], GSa[2024], [GSa[2017], GSa[2014]], POP.loc[S0]):+.3f}  u "
      f"{pu(GFa[2014], GSa[2024], [GSa[2017], GSa[2014]]):+.3f}  (2024-only cell sizes; unbarred)")
out = GF.add_prefix("Gfund_").join(GS.add_prefix("Gsav_")).join(GA.add_prefix("Gacc_"))
out["pop"] = W
out.round(4).to_csv("e116_cells.csv")
print("\nwrote e116_cells.csv")
