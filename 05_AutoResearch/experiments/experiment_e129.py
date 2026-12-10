"""E129 — is the cross-economy ordering of the within-country EDUCATION gap in fin22b (borrowing source b; family or
friends under the standard Findex numbering -- label NOT verified from a codebook in this repo, G3 declared) persistent
over 2014 -> 2024? Registered 2026-11-10 BEFORE running (slot 1 / B2: education frame x fin22b, an item x frame cell the
ledger has never computed; new chain, METHOD ancestors E127/E128).

FRAME: pan_grp developing panel, group education; G = logit(sec+) - logit(prim-), clip [.005,.995]; balanced set: both
cells 2014/2017/2021/2024 + 2024 pop_adult, minus B51 sub-100 education economies; abort < 40.
PRIMARY (sign POSITIVE): r(G2014, G2024). KEEP iff r_w >= +0.30 AND r_u >= +0.30; 2,000-draw bootstrap CI lower > 0
both (seed 129); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted. OPPOSITE both <= -0.30.
PREDICTION (B56, min separation 0.05): mean adjacent-wave r_u - r_u(G2014, G2024) >= +0.05 HIT; <= -0.05 MISS.
"""
import numpy as np
import pandas as pd

from harness import Findex

COL = "fin22b"
W4 = [2014, 2017, 2021, 2024]
BAR = 0.30
N_BOOT = 2000
rng = np.random.default_rng(129)
HI_, LO_ = "secondary edu or more", "prim edu or less"

print("=" * 108)
print("E129 — education gap (sec+ vs prim-) in fin22b borrowing, level persistence 2014 -> 2024, developing panel")
print("=" * 108)
print("B46 worked cell: A G14 +1.2 / G24 +1.0; B +0.3 / +0.4; C +0.7 / +0.8 -> r POSITIVE -> 'economies where the "
      "more-educated led the less-educated most on fin22b borrowing in 2014 are broadly the same ones in 2024'.")

fx = Findex()
print("\nG3: DECLARED outside the registry (fin22b = borrowing-source item b; family/friends under standard numbering, unverified)")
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


g = grp[grp["group"] == "education"]
piv = lambda k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                values=COL).reindex(columns=W4) * 100
TI, TO = piv(HI_), piv(LO_)
idx = TI.index.union(TO.index)
TI, TO = TI.reindex(idx), TO.reindex(idx)
ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
S0 = sorted(idx[ok])
print(f"\nB20 balanced set (both cells 2014/2017/2021/2024, pop): n {len(S0)} (developing panel "
      f"{dev['countrynewwb'].nunique()})")
miss = sorted(set(dev["countrynewwb"].unique()) - set(S0))
pm = POP.reindex(miss).fillna(0)
print(f"  dropped {len(miss)}, {pm.sum() / POP.sum():.1%} of dev pop; largest {pm.sort_values(ascending=False).index[:3].tolist()}")
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == "education") & L["sub"]]["economy"])
SUB = sorted(s for s in S0 if s in subc)
print(f"B51: sub-100 2024 education economies in the set: {len(SUB)} {SUB}")
S = [s for s in S0 if s not in SUB]
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")

print("\nB16 / 74.2 — HEADLINE level path first (group all, same set, %):")
lev = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(S) * 100
print("  median " + " ".join(f"{y} {lev[y].median():.1f}" for y in W4) + " | share up 2017->2021 "
      f"{(lev[2021] > lev[2017]).mean():.0%}; up 2014->2017 {(lev[2017] > lev[2014]).mean():.0%}; up 2021->2024 {(lev[2024] > lev[2021]).mean():.0%}")

G = pd.DataFrame({y: logit(TI.loc[S, y]) - logit(TO.loc[S, y]) for y in W4}, index=S)
P = pd.DataFrame({y: TI.loc[S, y] - TO.loc[S, y] for y in W4}, index=S)
W = POP.loc[S]
print("gap path (log-odds median / pop-weighted mean; pp median; share sec+ ahead):")
for y in W4:
    print(f"  {y}: {G[y].median():+.3f} / {np.average(G[y], weights=W):+.3f}   pp {P[y].median():+.2f}   "
          f"sec+ ahead {(G[y] > 0).mean():.0%}")
print(f"PRIMARY set n {len(S)}; B25 Kish neff {kish(W):.2f} of {len(S)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} "
      f"of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")

print("\n" + "-" * 108)
print("PRIMARY — r(G2014, G2024)")
print("-" * 108)
x, y = G[2014], G[2024]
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
pred = "UNINFORMATIVE" if abs(dec) < 0.05 else ("HIT" if dec > 0 else "MISS")
print(f"PREDICTION (decay, min separation 0.05): adjacent r_u {', '.join(f'{a:+.3f}' for a in adj)} mean "
      f"{np.mean(adj):+.3f} vs 10-year {r_u:+.3f} -> diff {dec:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 cross-wave matrix (upper w / lower u):")
for a in W4:
    row = []
    for b in W4:
        row.append("   .   " if a == b else f"{(rw(G[a], G[b], W) if b > a else ru(G[a], G[b])):+.3f} ")
    print(f"  {a}: " + " ".join(row))
print(f"SEC2 B13 pp twin r(P14, P24): w {rw(P[2014], P[2024], W):+.3f}  u {ru(P[2014], P[2024]):+.3f}")
m = lambda a, b: float((G[b] - G[a]).median())
wa, wb, wc = m(2014, 2017), m(2017, 2021), m(2021, 2024)
print(f"SEC3 step check (log-odds gap medians of moves): 14->17 {wa:+.3f}, 17->21 {wb:+.3f}, 21->24 {wc:+.3f}; "
      f"step {wb - 0.5 * (wa + wc):+.3f}")
loo_w = {s: rw(x.drop(s), y.drop(s), W.drop(s)) - r_w for s in S}
loo_u = {s: ru(x.drop(s), y.drop(s)) - r_u for s in S}
bw_, bu_ = max(loo_w, key=lambda k: abs(loo_w[k])), max(loo_u, key=lambda k: abs(loo_u[k]))
print(f"SEC4 B12 largest LOO: w {loo_w[bw_]:+.3f} ({bw_}); u {loo_u[bu_]:+.3f} ({bu_}); LOO u range "
      f"[{r_u + min(loo_u.values()):+.3f}, {r_u + max(loo_u.values()):+.3f}]")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"SEC5 region-demeaned r_u {ru(dm(x), dm(y)):+.3f}")
Ga = pd.DataFrame({t: logit(TI.loc[S0, t]) - logit(TO.loc[S0, t]) for t in W4}, index=S0)
print(f"SEC6 B51 with the {len(SUB)} sub-100 economies (n {len(S0)}): w {rw(Ga[2014], Ga[2024], POP.loc[S0]):+.3f}  "
      f"u {ru(Ga[2014], Ga[2024]):+.3f}")
try:
    e127 = pd.read_csv("e127_cells.csv", index_col=0)
    cm = [s for s in S if s in e127.index]
    print(f"SEC8 cross-item r_u(G_fin22b, G_borrow_any [E127 cells]) per wave (n {len(cm)}): " +
          ", ".join(f"{t} {ru(G.loc[cm, t], e127.loc[cm, f'G_{t}']):+.3f}" for t in W4))
except FileNotFoundError:
    print("SEC8 e127_cells.csv not found")
print(f"SEC7 Kish neff {kish(W):.2f} of {len(S)}")
out = G.add_prefix("G_").join(P.add_prefix("pp_"))
out["pop"] = W
out.round(4).to_csv("e129_cells.csv")
print("\nwrote e129_cells.csv")
