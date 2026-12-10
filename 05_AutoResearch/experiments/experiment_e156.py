"""E156 — is the cross-economy ordering of the within-country AGE gap (adults 25+ minus ages 15-24, log-odds) in
RECEIVING ANY GOVERNMENT PAYMENT (fing2p) persistent over 2017 -> 2024 (three waves; fing2p is not fielded in 2014)?
Registered 2026-12-08 BEFORE running (B2: age_cat frame -- thinnest named frame, 20 mentions -- x fing2p module, never on
this axis; 2017->2021 / 2021->2024 / 2017->2024 cells). Parent E146 (gender twin; E146 -> E147 -> E156, position 3 of 3,
CAPS the E146 lineage). E146 code VERBATIM with AX/HI_/LO_ swapped; SEC9 g20_received restatement kept.
Run: python3 experiment.py.

FRAME: pan_grp developing panel, group age_cat; G = logit(25+) - logit(15-24), clip [.005,.995]; balanced set: both
cells 2017/2021/2024 + 2024 pop_adult, minus B51 sub-100 age_cat economies (structural count 45, B57); abort < 40.
PRIMARY (sign POSITIVE): r(G2017, G2024). KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw bootstrap CI lower > 0
both (seed 156); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION (B56, min separation 0.05): r_u(fing2p) - r_u(age account gap, same set, 2017->2024) <= -0.05 HIT (less
persistent); >= +0.05 MISS; else UNINFORMATIVE.
SEC8 restatement vs the age account gap; SEC9 vs the age g20_received gap.
"""
import numpy as np
import pandas as pd

from harness import Findex

import sys
EID = "E156"
COL = "fing2p"
SEED = int(EID[1:])
W4 = [2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(SEED)
HI_, LO_ = "age 25+", "ages 15-24"
AX = "age_cat"

print("=" * 108)
print(f"{EID} — AGE gap (25+ minus 15-24) in {COL}, level persistence 2017 -> 2024, developing panel")
print("=" * 108)
print("B46 worked cell (made-up): A G17 +0.4 / G24 +0.3; B -0.2 / -0.1; C +0.1 / +0.2 -> r POSITIVE -> 'economies where "
      "adults 25+ out-received the young in government payments most in 2017 are broadly the same in 2024'.")

fx = Findex()
print(f"\nG3: DECLARED outside the registry ({COL}; as E112/E125)")
dev = fx.pan_dev
for y in W4:
    print(f"G4 {COL} {y}:", fx.gate_coverage(dev, COL, y))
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


g = grp[grp["group"] == AX]
piv = lambda k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                values=COL).reindex(columns=W4) * 100
TI, TO = piv(HI_), piv(LO_)
idx = TI.index.union(TO.index)
TI, TO = TI.reindex(idx), TO.reindex(idx)
ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
S0 = sorted(idx[ok])
print(f"\nB20 balanced set (both cells 2017/2021/2024, pop): n {len(S0)} (developing panel "
      f"{dev['countrynewwb'].nunique()})")
miss = sorted(set(dev["countrynewwb"].unique()) - set(S0))
pm = POP.reindex(miss).fillna(0)
print(f"  dropped {len(miss)}, {pm.sum() / POP.sum():.1%} of dev pop; largest {pm.sort_values(ascending=False).index[:3].tolist()}")
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == AX) & L["sub"]]["economy"])
SUB = sorted(s for s in S0 if s in subc)
print(f"B51: sub-100 2024 age_cat economies in the set: {len(SUB)} {SUB}")
S = [s for s in S0 if s not in SUB]
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")

print("\nB16 / 74.2 — HEADLINE level path first (group all, same set, %; 2014 not fielded):")
lev = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(S) * 100
print("  median " + " ".join(f"{y} {lev[y].median():.1f}" for y in W4) + " | share up 2017->2021 "
      f"{(lev[2021] > lev[2017]).mean():.0%}; up 2021->2024 {(lev[2024] > lev[2021]).mean():.0%}")
for k, T in (("25+", TI), ("15-24", TO)):
    print(f"  {k} cell median " + " ".join(f"{y} {T.loc[S, y].median():.1f}" for y in W4))

G = pd.DataFrame({y: logit(TI.loc[S, y]) - logit(TO.loc[S, y]) for y in W4}, index=S)
P = pd.DataFrame({y: TI.loc[S, y] - TO.loc[S, y] for y in W4}, index=S)
W = POP.loc[S]
print("gap path (log-odds median / pop-weighted mean; pp median; share 25+ ahead):")
for y in W4:
    print(f"  {y}: {G[y].median():+.3f} / {np.average(G[y], weights=W):+.3f}   pp {P[y].median():+.2f}   "
          f"ahead {(G[y] > 0).mean():.0%}")
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(G2017, G2024)")
print("-" * 108)
x, y = G[2017], G[2024]
r_w, r_u = rw(x, y, W), ru(x, y)
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(rw(x.loc[i], y.loc[i], W.loc[i].values))
    bu.append(ru(x.loc[i], y.loc[i]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in S if s not in top5]
r_drop = rw(x.loc[kp], y.loc[kp], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 "
      f"{ru(x.loc[kp], y.loc[kp]):+.3f}")
lw = r_w >= BAR and ci(bw)[0] > 0 and g6
lu = r_u >= BAR and ci(bu)[0] > 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w <= -BAR and r_u <= -BAR) else "DISCARD")
print(f"VERDICT (primary): {verdict}")
adj = [ru(G[a], G[b]) for a, b in zip(W4[:-1], W4[1:])]
dec = float(np.mean(adj)) - r_u
gacc0 = g.pivot_table(index=["countrynewwb", "group2"], columns="year", values="account_t_d").reindex(columns=W4) * 100
_AI = gacc0.xs(HI_, level="group2").reindex(S); _AO = gacc0.xs(LO_, level="group2").reindex(S)
_GA = pd.DataFrame({t: logit(_AI[t]) - logit(_AO[t]) for t in W4}, index=S)
_ok = _GA.notna().all(axis=1)
r_acc = ru(_GA[2017][_ok], _GA[2024][_ok])
cmp_ = r_u - r_acc
pred = "UNINFORMATIVE" if abs(cmp_) < 0.05 else ("HIT" if cmp_ < 0 else "MISS")
print(f"PREDICTION (LESS persistent than the age account gap on this set, r_u {r_acc:+.3f}, n {int(_ok.sum())}, min "
      f"separation 0.05): r_u {r_u:+.3f} -> diff {cmp_:+.3f} -> {pred}")
print(f"  (secondary decay check) adjacent r_u {', '.join(f'{a:+.3f}' for a in adj)} mean "
      f"{np.mean(adj):+.3f} vs 7-year {r_u:+.3f} -> diff {dec:+.3f}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 cross-wave matrix (upper w / lower u):")
for a in W4:
    row = []
    for b in W4:
        row.append("   .   " if a == b else f"{(rw(G[a], G[b], W) if b > a else ru(G[a], G[b])):+.3f} ")
    print(f"  {a}: " + " ".join(row))
print(f"SEC2 B13 pp twin r(P17, P24): w {rw(P[2017], P[2024], W):+.3f}  u {ru(P[2017], P[2024]):+.3f}")
m = lambda a, b: float((G[b] - G[a]).median())
wb, wc = m(2017, 2021), m(2021, 2024)
print(f"SEC3 move medians (log-odds gap): 17->21 {wb:+.3f}, 21->24 {wc:+.3f}")
loo_w = {s: rw(x.drop(s), y.drop(s), W.drop(s)) - r_w for s in S}
loo_u = {s: ru(x.drop(s), y.drop(s)) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC4 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_}); LOO u range "
      f"[{r_u + min(loo_u.values()):+.3f}, {r_u + max(loo_u.values()):+.3f}]")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC5 region-demeaned r_u {ru(dm(x), dm(y)):+.3f}")
Ga = pd.DataFrame({t: logit(TI.loc[S0, t]) - logit(TO.loc[S0, t]) for t in W4}, index=S0)
print(f"SEC6 B51 with the {len(SUB)} sub-100 economies (n {len(S0)}): w {rw(Ga[2017], Ga[2024], POP.loc[S0]):+.3f}  "
      f"u {ru(Ga[2017], Ga[2024]):+.3f}")
print(f"SEC7 Kish neff {kish(W):.2f} of {len(S)}")
out = G.add_prefix("G_").join(P.add_prefix("pp_"))
out["pop"] = W

# restatement check against the age account gap, same set, per wave
gacc = g.pivot_table(index=["countrynewwb", "group2"], columns="year", values="account_t_d").reindex(columns=W4) * 100
AI = gacc.xs(HI_, level="group2").reindex(S); AO = gacc.xs(LO_, level="group2").reindex(S)
GA = pd.DataFrame({t: logit(AI[t]) - logit(AO[t]) for t in W4}, index=S)
okA = GA.notna().all(axis=1)
print(f"SEC8 restatement r(G_item, G_account) per wave (u / w), n {int(okA.sum())} with account cells: " + "; ".join(
    f"{t} {ru(G[t][okA], GA[t][okA]):+.3f} / {rw(G[t][okA], GA[t][okA], W[okA]):+.3f}" for t in W4))
print(f"     missing account cells: {sorted(GA.index[~okA])}")
print(f"     account-gap persistence on this set r(GA17, GA24): u {ru(GA[2017][okA], GA[2024][okA]):+.3f} w "
      f"{rw(GA[2017][okA], GA[2024][okA], W[okA]):+.3f}")
out["Gacc_2017"], out["Gacc_2024"] = GA[2017], GA[2024]
# SEC9 restatement against the age g20_received gap, same set, per wave (economies with the cells)
gb = g.pivot_table(index=["countrynewwb", "group2"], columns="year", values="g20_received").reindex(columns=W4) * 100
BI = gb.xs(HI_, level="group2").reindex(S); BO = gb.xs(LO_, level="group2").reindex(S)
GB = pd.DataFrame({t: logit(BI[t]) - logit(BO[t]) for t in W4}, index=S)
okB = GB.notna().all(axis=1)
print(f"SEC9 restatement r(G_item, G_g20_received) per wave (u / w), n {int(okB.sum())}: " + "; ".join(
    f"{t} {ru(G[t][okB], GB[t][okB]):+.3f} / {rw(G[t][okB], GB[t][okB], W[okB]):+.3f}" for t in W4))
print(f"     g20_received-gap persistence on this set r(GB17, GB24): u {ru(GB[2017][okB], GB[2024][okB]):+.3f} w "
      f"{rw(GB[2017][okB], GB[2024][okB], W[okB]):+.3f}")
out["Grec_2017"], out["Grec_2024"] = GB[2017], GB[2024]
fn = f"{EID.lower()}_cells.csv"
out.round(4).to_csv(fn)
print(f"\nwrote {fn}")
