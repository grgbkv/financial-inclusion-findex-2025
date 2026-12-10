"""E112 — is the age gap (25+ vs 15-24) in emergency funds (fin24aP) a persistent cross-economy ordering, 2014 -> 2024?
Registered 2026-10-20 BEFORE running (slot 1 / B2: thin country frame `age_cat`; Program 4; agenda 65.2). Subject
parent E111 (chain E110 -> E111 -> E112, position 3 of 3, CAPS it; same measure, third axis). Measurement; descriptive.

FRAME: pan_grp developing panel, group age_cat; G_t = logit(25+) - logit(15-24) on fin24aP, clip [.005,.995];
balanced set with both cells at 2014/2017/2021/2024 + 2024 pop_adult; B51 sub-100 2024 age_cat economies dropped.
PRIMARY (sign POSITIVE): r(G2014, G2024). KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw bootstrap CI lower > 0
both (seed 112); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION: r_u(fund gap 2014, 2024) < r_u(account gap 2014, 2024) on the same set (E110's pattern repeats).
"""
import numpy as np
import pandas as pd

from harness import Findex

FUND, ACC = "fin24aP", "account_t_d"
W4 = [2014, 2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(112)

print("=" * 108)
print("E112 — persistence of the age (25+ - 15-24) log-odds gap in emergency funds (fin24aP), developing panel")
print("=" * 108)
print("B46 worked cell: A 1.2/1.0, B 0.3/0.4, C 0.7/0.6 -> r POSITIVE -> 'lagged most in 2014, lag most in 2024'.")

fx = Findex()
print("\nG3:", fx.gate_variant("resilience", FUND), "(declared reading: 'possible to come up with emergency funds')")
print("G3:", fx.gate_variant("account", ACC))
dev = fx.pan_dev
for y in W4:
    print(f"G4 {FUND} {y}:", fx.gate_coverage(dev, FUND, y))
print("SEC9 structural check (group=='all', developing panel): median fin24aP + fin24aN per wave:",
      {y: round(float((dev[dev.year == y]["fin24aP"] + dev[dev.year == y]["fin24aN"]).median()), 3) for y in W4})
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]
HEADF = dev.pivot_table(index="countrynewwb", columns="year", values=FUND).reindex(columns=W4) * 100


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


g = grp[grp["group"] == "age_cat"]
piv = lambda col, k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                     values=col).reindex(columns=W4) * 100
FI, FO = piv(FUND, "age 25+"), piv(FUND, "ages 15-24")
AI, AO = piv(ACC, "age 25+"), piv(ACC, "ages 15-24")
idx = FI.index.union(FO.index)
FI, FO, AI, AO = (t.reindex(idx) for t in (FI, FO, AI, AO))
ok = (FI.notna().all(axis=1) & FO.notna().all(axis=1) & AI[[2014, 2024]].notna().all(axis=1)
      & AO[[2014, 2024]].notna().all(axis=1) & HEADF.reindex(idx)[[2014, 2024]].notna().all(axis=1)
      & POP.reindex(idx).notna())
S0 = sorted(idx[ok])
print(f"\nB20 balanced set (both cells all four waves, account gap 2014/2024, headline, pop): n {len(S0)} "
      f"(developing panel {dev['countrynewwb'].nunique()})")
miss = sorted(set(dev["countrynewwb"].unique()) - set(S0))
pm = POP.reindex(miss).fillna(0)
print(f"  dropped {len(miss)}, {pm.sum() / POP.sum():.1%} of dev pop; largest {pm.sort_values(ascending=False).index[:3].tolist()}")
if len(S0) < 40:
    raise SystemExit("ABORT: set < 40")
L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "age_cat") & L["sub"]]["economy"]) & set(S0))
print(f"B51: sub-100 2024 age_cat economies in the set: {len(SUB)} "
      f"{SUB if len(SUB) <= 10 else '(>10, not named)'} (2024-only limit: the listing covers 2024 cells)")
S = [s for s in S0 if s not in SUB]
GF = pd.DataFrame({y: logit(FI.loc[S, y]) - logit(FO.loc[S, y]) for y in W4}, index=S)
GA = pd.DataFrame({y: logit(AI.loc[S, y]) - logit(AO.loc[S, y]) for y in (2014, 2024)}, index=S)
PF = pd.DataFrame({y: FI.loc[S, y] - FO.loc[S, y] for y in W4}, index=S)
HL = pd.DataFrame({y: logit(HEADF.loc[S, y]) for y in (2014, 2024)}, index=S)
W = POP.loc[S]
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(G2014, G2024) on fin24aP")
print("-" * 108)
x, y = GF[2014], GF[2024]
r_w, r_u = rw(x, y, W), ru(x, y)
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(rw(GF.loc[i, 2014], GF.loc[i, 2024], W.loc[i].values)); bu.append(ru(GF.loc[i, 2014], GF.loc[i, 2024]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = rw(GF.loc[kp, 2014], GF.loc[kp, 2024], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{ru(GF.loc[kp, 2014], GF.loc[kp, 2024]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -0.30 and r_u <= -0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
if SUB:
    G0 = pd.DataFrame({t: logit(FI.loc[S0, t]) - logit(FO.loc[S0, t]) for t in (2014, 2024)}, index=S0)
    print(f"B51 sensitivity (sub-100 kept, unbarred, n {len(S0)}): w {rw(G0[2014], G0[2024], POP.loc[S0]):+.3f}  "
          f"u {ru(G0[2014], G0[2024]):+.3f}")
ra_u, ra_w = ru(GA[2014], GA[2024]), rw(GA[2014], GA[2024], W)
print(f"PREDICTION: r_u fund {r_u:+.3f} vs r_u account {ra_u:+.3f} (account w {ra_w:+.3f}) -> "
      f"{'HIT' if r_u < ra_u else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 cross-wave matrix r_w / r_u:")
for a in W4:
    print(f"     {a}: " + "  ".join(f"{b} {rw(GF[a], GF[b], W):+.3f}/{ru(GF[a], GF[b]):+.3f}" for b in W4 if b != a))
print("SEC2 B50/B52 adjacent-wave r: " + "  ".join(
    f"{a}->{b} w {rw(GF[a], GF[b], W):+.3f} u {ru(GF[a], GF[b]):+.3f}" for a, b in zip(W4[:-1], W4[1:])))
print("SEC3 B16 path (median / pop-weighted mean / share G>0 [within-country position, B22]):")
for t in W4:
    print(f"     {t}: {GF[t].median():+.3f} / {np.average(GF[t], weights=W):+.3f} / {(GF[t] > 0).mean():.3f}   "
          f"(pp median {PF[t].median():+.2f})")
print(f"SEC4 B13 pp twin r(Gpp2014, Gpp2024): w {rw(PF[2014], PF[2024], W):+.3f}  u {ru(PF[2014], PF[2024]):+.3f}")
pa_u = ru(resid(x, [GA[2014], GA[2024]]), resid(y, [GA[2014], GA[2024]]))
pa_w = rw(resid(x, [GA[2014], GA[2024]], W), resid(y, [GA[2014], GA[2024]], W), W)
ph_u = ru(resid(x, [HL[2014], HL[2024]]), resid(y, [HL[2014], HL[2024]]))
ph_w = rw(resid(x, [HL[2014], HL[2024]], W), resid(y, [HL[2014], HL[2024]], W), W)
print(f"SEC5 partial | account gap 2014, 2024: w {pa_w:+.3f}  u {pa_u:+.3f};  | logit headline fin24aP 2014, 2024: "
      f"w {ph_w:+.3f}  u {ph_u:+.3f}")
loo_w = {s: rw(GF.drop(s)[2014], GF.drop(s)[2024], W.drop(s)) - r_w for s in S}
loo_u = {s: ru(GF.drop(s)[2014], GF.drop(s)[2024]) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC6 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_})")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC7 region-demeaned r_u {ru(dm(x), dm(y)):+.3f}")
print(f"SEC8 Kish neff {kish(W):.2f} of {len(S)} (parent pan_dev 2024 {kish(POP.dropna()):.2f})")
out = GF.add_prefix("Gfund_").join(GA.add_prefix("Gacc_")).join(PF.add_prefix("PPfund_"))
out["pop"] = W
out.round(4).to_csv("e112_cells.csv")
print("\nwrote e112_cells.csv")

E110 = pd.read_csv("e110_cells.csv", index_col=0)
E111 = pd.read_csv("e111_cells.csv", index_col=0)
com = sorted(set(E110.index) & set(E111.index) & set(S))
print(f"SEC10 three-axis comparison on {len(com)} economies common to E110/E111/E112: r_u fund 2014->2024 "
      f"age_cat {ru(GF.loc[com, 2014], GF.loc[com, 2024]):+.3f} | education "
      f"{ru(E111.loc[com, 'Gfund_2014'], E111.loc[com, 'Gfund_2024']):+.3f} | laborforce "
      f"{ru(E110.loc[com, 'Gfund_2014'], E110.loc[com, 'Gfund_2024']):+.3f}")
for nm, T in (("education", E111), ("laborforce", E110)):
    c2 = sorted(set(T.index) & set(S))
    print(f"SEC11 cross-axis 2024 co-variation age_cat vs {nm} fund gap (n {len(c2)}): "
          f"r_u {ru(GF.loc[c2, 2024], T.loc[c2, 'Gfund_2024']):+.3f}  r_w {rw(GF.loc[c2, 2024], T.loc[c2, 'Gfund_2024'], W.loc[c2]):+.3f}")
