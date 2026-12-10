"""E105 — is E98's negative education x age cross-axis sign present in each earlier same-wave cross-section?
Registered 2026-10-12 BEFORE running (agenda 57.1 = v16 item 39). Subject parent none; design ancestor E98.

FRAME: pan_grp developing panel, account_t_d, education x age_cat log-odds gaps; E98 pair set (65, abort if
different) minus the ten rule-B51 economies -> 55, fixed in every wave. Weights 2024 adult population.
PRIMARY (sign NEGATIVE): per fresh wave t in 2011/2014/2017/2021, r_w and r_u of (G_edu,t, G_age,t).
KEEP iff >= 3 of 4 waves with both lenses <= -0.30; four-wave mean r_u and r_w each with 2,000-draw shared
economy-bootstrap CI upper < 0 (seed 105); every counted wave passes G6 / E4. OPPOSITE: >= 3 waves both >= +0.30.
PREDICTION: confined to 2011-2017 (mean r_u 2011-17 <= -0.30 AND r_u 2021 > -0.30).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less"), "age_cat": ("age 25+", "ages 15-24")}
COL = "account_t_d"
SUBM2 = ["Albania", "Armenia", "Bulgaria", "Georgia", "Kazakhstan", "Moldova", "North Macedonia",
         "Russian Federation", "Serbia", "Ukraine"]
FRESH = [2011, 2014, 2017, 2021]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(105)

print("=" * 108)
print("E105 — per-wave same-wave r(education gap, age gap) in account ownership, developing panel")
print("=" * 108)
print("B46 worked cell: A 1.8/0.2, B 1.0/0.6, C 0.6/0.9 -> r NEGATIVE -> 'wider education gap, narrower age gap'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", COL))
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev, COL, y))
HEAD = dev.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]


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

S65 = sorted(SETS["education"] & SETS["age_cat"])
print(f"\nE98 pair set n {len(S65)} (registered 65)")
if len(S65) != 65:
    raise SystemExit("ABORT: pair set differs from E98's")
missing = [s for s in SUBM2 if s not in S65]
S55 = [s for s in S65 if s not in SUBM2]
print(f"B51 economies named {len(SUBM2)}, in set {len(SUBM2) - len(missing)}; fixed set n {len(S55)} (registered 55)")
if len(S55) != 55:
    raise SystemExit("ABORT: fixed set differs from 55")
dropped_share = POP.loc[SUBM2].sum() / POP.loc[S65].sum()
print(f"B20: dropped 10 of 65, {dropped_share:.1%} of the pair set's 2024 population; largest "
      f"{POP.loc[SUBM2].idxmax()}")
print(f"B25: Kish neff fixed set {kish(POP.loc[S55]):.2f} of {len(S55)}; parent pan_dev 2024 "
      f"{kish(POP.dropna()):.2f} of {POP.notna().sum()}")

Ge, Ga = GAP["education"], GAP["age_cat"]
W55 = POP.loc[S55]
top5 = W55.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")


def wave_r(S, t):
    return rw(Ge.loc[S, t], Ga.loc[S, t], POP.loc[S]), ru(Ge.loc[S, t], Ga.loc[S, t])


print("\n" + "-" * 108)
print("PRIMARY — per fresh wave, fixed 55")
print("-" * 108)
res = {}
for t in FRESH:
    r_w, r_u = wave_r(S55, t)
    keep_idx = [s for s in S55 if s not in top5]
    r_drop = rw(Ge.loc[keep_idx, t], Ga.loc[keep_idx, t], POP.loc[keep_idx])
    g6 = np.sign(r_drop) == np.sign(r_w) and abs(r_drop) >= 0.5 * abs(r_w)
    loo_w = {s: rw(Ge.loc[[x for x in S55 if x != s], t], Ga.loc[[x for x in S55 if x != s], t],
                   POP.loc[[x for x in S55 if x != s]]) - r_w for s in S55}
    loo_u = {s: ru(Ge.loc[[x for x in S55 if x != s], t], Ga.loc[[x for x in S55 if x != s], t]) - r_u for s in S55}
    bw, bu = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
    ppw = rw(GPP["education"].loc[S55, t], GPP["age_cat"].loc[S55, t], W55)
    ppu = ru(GPP["education"].loc[S55, t], GPP["age_cat"].loc[S55, t])
    passes = r_w <= -BAR and r_u <= -BAR
    opp = r_w >= BAR and r_u >= BAR
    res[t] = dict(r_w=r_w, r_u=r_u, r_drop=r_drop, g6=g6, passes=passes, opp=opp)
    print(f"{t}: r_w {r_w:+.3f}  r_u {r_u:+.3f}  | both<=-0.30 {passes}  | G6 r_drop {r_drop:+.3f} "
          f"retention {abs(r_drop) / abs(r_w):.2f} ok {g6}")
    print(f"      B12 LOO largest w {loo_w[bw]:+.3f} ({bw})  u {loo_u[bu]:+.3f} ({bu})  | B13 pp twin w {ppw:+.3f} u {ppu:+.3f}")

# shared-draw bootstrap of the four-wave means
arr = np.array(S55)
bmw, bmu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    ws, us = [], []
    for t in FRESH:
        x, y, w = Ge.loc[i, t].values, Ga.loc[i, t].values, POP.loc[i].values
        ws.append(rw(x, y, w)); us.append(ru(x, y))
    bmw.append(np.mean(ws)); bmu.append(np.mean(us))
mw = float(np.mean([res[t]["r_w"] for t in FRESH]))
mu = float(np.mean([res[t]["r_u"] for t in FRESH]))
ciw = (np.nanpercentile(bmw, 2.5), np.nanpercentile(bmw, 97.5))
ciu = (np.nanpercentile(bmu, 2.5), np.nanpercentile(bmu, 97.5))
n_pass = sum(res[t]["passes"] for t in FRESH)
n_opp = sum(res[t]["opp"] for t in FRESH)
g6_ok = all(res[t]["g6"] for t in FRESH if res[t]["passes"])
print(f"\nfour-wave mean r_w {mw:+.3f} [{ciw[0]:+.3f},{ciw[1]:+.3f}]   mean r_u {mu:+.3f} [{ciu[0]:+.3f},{ciu[1]:+.3f}]")
legs = {"a >=3 of 4 waves both<=-0.30": n_pass >= 3, "b mean CIs upper<0 both": ciw[1] < 0 and ciu[1] < 0,
        "c G6/E4 on counted waves": g6_ok and n_pass > 0}
print(f"waves passing {n_pass} of 4; opposite waves {n_opp}")
print("legs", legs)
verdict = "KEEP" if all(legs.values()) else ("DISCARD (OPPOSITE)" if n_opp >= 3 else "DISCARD")
print(f"VERDICT (primary): {verdict}")
early = float(np.mean([res[t]["r_u"] for t in [2011, 2014, 2017]]))
hit = early <= -BAR and res[2021]["r_u"] > -BAR
print(f"PREDICTION (confined to 2011-17): mean r_u 2011-17 {early:+.3f}, r_u 2021 {res[2021]['r_u']:+.3f} -> "
      f"{'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
r24 = wave_r(S55, 2024)
print(f"SEC1 PEEKED 2024 on the 55: r_w {r24[0]:+.3f} r_u {r24[1]:+.3f}  (audit: -0.421 / -0.272)")
print("SEC2 full 65 (with the ten B51 economies), per wave:")
for t in YEARS:
    a, b = wave_r(S65, t)
    _, d_ = wave_r(SUBM2, t)
    print(f"   {t}: 65 r_w {a:+.3f} r_u {b:+.3f}   | the ten alone r_u {d_:+.3f}")
print("SEC3 B50/B52 reliability on the 55 (adjacent-wave cross-economy r_u):")
rel = {}
for ax, G in [("education", Ge), ("age_cat", Ga)]:
    rs = [ru(G.loc[S55, a], G.loc[S55, b]) for a, b in zip(YEARS[:-1], YEARS[1:])]
    rel[ax] = float(np.mean(rs))
    print(f"   {ax:10s} " + "  ".join(f"{a}->{b} {r:+.3f}" for (a, b), r in zip(zip(YEARS[:-1], YEARS[1:]), rs))
          + f"  mean {rel[ax]:+.3f}")
ceil = np.sqrt(max(rel["education"], 0) * max(rel["age_cat"], 0))
print(f"   attenuation ceiling sqrt(rel_edu*rel_age) = {ceil:.3f}; mean fresh r_u / ceiling = {mu / ceil:+.3f} "
      f"(classical-error assumption named, B47)")
print("SEC4 mean gaps on the 55 (median / pop-weighted mean, log-odds):")
for ax, G in [("education", Ge), ("age_cat", Ga)]:
    print(f"   {ax:10s} " + "  ".join(f"{t} {G.loc[S55, t].median():+.3f}/{np.average(G.loc[S55, t], weights=W55):+.3f}"
                                      for t in YEARS))
pd.DataFrame({f"Gedu_{t}": Ge.loc[S65, t] for t in YEARS} | {f"Gage_{t}": Ga.loc[S65, t] for t in YEARS}
             | {"pop": POP.loc[S65], "B51": [s in SUBM2 for s in S65]}).round(4).to_csv("e105_cells.csv")
