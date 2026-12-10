"""E107 — does the gender gap in account ownership share a cross-axis structure with the education gap?
Registered 2026-10-14 BEFORE running (agenda 59.2; slot 1 / B2 thin frame `gender`). Subject parent none;
design ancestors E98 / E105.

FRAME: pan_grp developing panel, account_t_d; G_gen = logit(men) - logit(women), G_edu = logit(sec+) - logit(prim-),
clip [.005,.995]. Balanced over all five waves (abort if < 50); B51 economies (any 2024 gender/education cell < 100)
dropped from the PRIMARY set, fixed in every wave. Weights 2024 pop_adult.
PRIMARY (sign POSITIVE): per wave r_w, r_u of (G_gen,t, G_edu,t). KEEP iff >= 4 of 5 waves both >= +0.30; five-wave
mean r_w and r_u 2,000-draw shared economy-bootstrap CI lower > 0 (seed 107); counted waves pass G6/E4.
OPPOSITE: >= 4 waves both <= -0.30. PREDICTION: mean partial r_u | logit headline retains >= 0.5 x raw mean r_u.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"gender": ("men", "women"), "education": ("secondary edu or more", "prim edu or less")}
COL = "account_t_d"
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(107)

print("=" * 108)
print("E107 — per-wave same-wave r(gender gap, education gap) in account ownership, developing panel")
print("=" * 108)
print("B46 worked cell: A 0.6/1.5, B 0.1/0.5, C 0.3/1.0 -> r POSITIVE -> 'wider gender gap, wider education gap'.")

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


def partial_u(x, y, z):
    Z = np.column_stack([np.ones(len(z)), np.asarray(z, float)])
    rx = np.asarray(x, float) - Z @ np.linalg.lstsq(Z, np.asarray(x, float), rcond=None)[0]
    ry = np.asarray(y, float) - Z @ np.linalg.lstsq(Z, np.asarray(y, float), rcond=None)[0]
    return ru(rx, ry)


GAP, GPP, SETS = {}, {}, {}
for axis, (adv, dis) in AXES.items():
    g = grp[grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    SETS[axis] = set(S)
    GAP[axis] = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
    GPP[axis] = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)

SF = sorted(SETS["gender"] & SETS["education"])
print(f"\nbalanced pair set n {len(SF)} (gender {len(SETS['gender'])}, education {len(SETS['education'])})")
if len(SF) < 50:
    raise SystemExit("ABORT: balanced pair set < 50")
L = pd.read_csv("e99_cells_listing.csv")
L = L[L["axis"].isin(["gender", "education"]) & L["sub"]]
SUB = sorted(set(L["economy"]) & set(SF))
print(f"B51: economies in the pair set with a 2024 gender or education cell < 100: {len(SUB)}"
      + (f" ({', '.join(SUB)})" if len(SUB) <= 10 else ""))
print(f"     sub-100 by axis: gender {sorted(set(L[L.axis == 'gender'].economy) & set(SF))}; "
      f"education n {len(set(L[L.axis == 'education'].economy) & set(SF))}")
SC = [s for s in SF if s not in SUB]
print(f"PRIMARY clean set n {len(SC)}; dropped {len(SUB)} = {POP.loc[SUB].sum() / POP.loc[SF].sum():.1%} of the pair "
      f"set's 2024 population" + (f", largest {POP.loc[SUB].idxmax()}" if SUB else ""))
if len(SC) < 40:
    raise SystemExit("ABORT: clean set < 40")
print(f"B25: Kish neff clean set {kish(POP.loc[SC]):.2f} of {len(SC)}; parent pan_dev 2024 "
      f"{kish(POP.dropna()):.2f} of {POP.notna().sum()}")

Gg, Ge = GAP["gender"], GAP["education"]
WC = POP.loc[SC]
top5 = WC.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")
HL = pd.DataFrame({t: logit(HEAD.loc[SF, t]) for t in YEARS}, index=SF)


def wave_r(S, t):
    return rw(Gg.loc[S, t], Ge.loc[S, t], POP.loc[S]), ru(Gg.loc[S, t], Ge.loc[S, t])


print("\n" + "-" * 108)
print("PRIMARY — per wave, clean set")
print("-" * 108)
res = {}
for t in YEARS:
    r_w, r_u = wave_r(SC, t)
    keep_idx = [s for s in SC if s not in top5]
    r_drop = rw(Gg.loc[keep_idx, t], Ge.loc[keep_idx, t], POP.loc[keep_idx])
    g6 = np.sign(r_drop) == np.sign(r_w) and abs(r_drop) >= 0.5 * abs(r_w)
    loo_w = {s: rw(Gg.loc[[x for x in SC if x != s], t], Ge.loc[[x for x in SC if x != s], t],
                   POP.loc[[x for x in SC if x != s]]) - r_w for s in SC}
    loo_u = {s: ru(Gg.loc[[x for x in SC if x != s], t], Ge.loc[[x for x in SC if x != s], t]) - r_u for s in SC}
    bw, bu = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
    ppw = rw(GPP["gender"].loc[SC, t], GPP["education"].loc[SC, t], WC)
    ppu = ru(GPP["gender"].loc[SC, t], GPP["education"].loc[SC, t])
    pu = partial_u(Gg.loc[SC, t], Ge.loc[SC, t], HL.loc[SC, t])
    passes = r_w >= BAR and r_u >= BAR
    opp = r_w <= -BAR and r_u <= -BAR
    res[t] = dict(r_w=r_w, r_u=r_u, r_drop=r_drop, g6=g6, passes=passes, opp=opp, pu=pu)
    print(f"{t}: r_w {r_w:+.3f}  r_u {r_u:+.3f}  | both>=+0.30 {passes}  | G6 r_drop {r_drop:+.3f} "
          f"retention {abs(r_drop) / abs(r_w):.2f} ok {g6}")
    print(f"      B12 LOO largest w {loo_w[bw]:+.3f} ({bw})  u {loo_u[bu]:+.3f} ({bu})  | B13 pp twin w {ppw:+.3f} "
          f"u {ppu:+.3f}  | partial r_u | headline {pu:+.3f}")

arr = np.array(SC)
bmw, bmu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    ws, us = [], []
    for t in YEARS:
        x, y, w = Gg.loc[i, t].values, Ge.loc[i, t].values, POP.loc[i].values
        ws.append(rw(x, y, w)); us.append(ru(x, y))
    bmw.append(np.mean(ws)); bmu.append(np.mean(us))
mw = float(np.mean([res[t]["r_w"] for t in YEARS]))
mu = float(np.mean([res[t]["r_u"] for t in YEARS]))
ciw = (np.nanpercentile(bmw, 2.5), np.nanpercentile(bmw, 97.5))
ciu = (np.nanpercentile(bmu, 2.5), np.nanpercentile(bmu, 97.5))
n_pass = sum(res[t]["passes"] for t in YEARS)
n_opp = sum(res[t]["opp"] for t in YEARS)
g6_ok = all(res[t]["g6"] for t in YEARS if res[t]["passes"])
print(f"\nfive-wave mean r_w {mw:+.3f} [{ciw[0]:+.3f},{ciw[1]:+.3f}]   mean r_u {mu:+.3f} [{ciu[0]:+.3f},{ciu[1]:+.3f}]")
legs = {"a >=4 of 5 waves both>=+0.30": n_pass >= 4, "b mean CIs lower>0 both": ciw[0] > 0 and ciu[0] > 0,
        "c G6/E4 on counted waves": g6_ok and n_pass > 0}
print(f"waves passing {n_pass} of 5; opposite waves {n_opp}")
print("legs", legs)
verdict = "KEEP" if all(legs.values()) else ("DISCARD (OPPOSITE)" if n_opp >= 4 else "DISCARD")
print(f"VERDICT (primary): {verdict}")
mpu = float(np.mean([res[t]["pu"] for t in YEARS]))
hit = np.sign(mpu) == np.sign(mu) and abs(mpu) >= 0.5 * abs(mu)
print(f"PREDICTION (not a level story): mean partial r_u {mpu:+.3f} vs raw mean r_u {mu:+.3f} -> "
      f"retention {mpu / mu if mu else float('nan'):+.2f} -> {'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 B16 path, clean set (unweighted mean / median, log-odds):")
for ax, G in [("gender", Gg), ("education", Ge)]:
    print(f"   {ax:10s} " + "  ".join(f"{t} {G.loc[SC, t].mean():+.3f}/{G.loc[SC, t].median():+.3f}" for t in YEARS))
print("SEC2 B50 adjacent-wave cross-economy r_u, clean set:")
rel = {}
for ax, G in [("gender", Gg), ("education", Ge)]:
    rs = [ru(G.loc[SC, a], G.loc[SC, b]) for a, b in zip(YEARS[:-1], YEARS[1:])]
    rel[ax] = float(np.mean(rs))
    print(f"   {ax:10s} " + "  ".join(f"{a}->{b} {r:+.3f}" for (a, b), r in zip(zip(YEARS[:-1], YEARS[1:]), rs))
          + f"  mean {rel[ax]:+.3f}")
ceil = np.sqrt(max(rel["gender"], 0) * max(rel["education"], 0))
print(f"   attenuation ceiling sqrt(rel_gen*rel_edu) = {ceil:.3f} (classical-error assumption named, B47)")
print(f"SEC3 B51 full pair set n {len(SF)} (with the {len(SUB)} sub-100 economies), per wave:")
for t in YEARS:
    a, b = wave_r(SF, t)
    print(f"   {t}: r_w {a:+.3f} r_u {b:+.3f}")
print("SEC4 region-demeaned r_u, clean set:")
rr = REG.loc[SC]
for t in YEARS:
    x = Gg.loc[SC, t] - Gg.loc[SC, t].groupby(rr).transform("mean")
    y = Ge.loc[SC, t] - Ge.loc[SC, t].groupby(rr).transform("mean")
    print(f"   {t}: {ru(x, y):+.3f}", end="")
print(f"\n   regions in clean set: {rr.value_counts().to_dict()}")
pd.DataFrame({f"Ggen_{t}": Gg.loc[SF, t] for t in YEARS} | {f"Gedu_{t}": Ge.loc[SF, t] for t in YEARS}
             | {"pop": POP.loc[SF], "region": REG.loc[SF], "B51": [s in SUB for s in SF]}).round(4).to_csv("e107_cells.csv")
