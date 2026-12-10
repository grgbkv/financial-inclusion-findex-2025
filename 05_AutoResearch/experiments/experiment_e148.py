"""E148 — does the 2014 -> 2024 cross-economy ordering of the within-country GENDER gap (men minus women, log-odds) in
digital payments persist in BOTH directions: MAKING (g20_made) and RECEIVING (g20_received)? Registered 2026-11-28
BEFORE running (new chain, position 1; question source E134). Run: python3 experiment.py.

PRIMARY (sign POSITIVE on both): r(G2014, G2024) per column; a column PERSISTS iff r_w >= +0.30 AND r_u >= +0.30, both
2,000-draw country-bootstrap CI lower > 0 (seed 148), G6 sign + E4 retention >= 0.5 without top-5 (weighted).
KEEP iff both persist; KEEP-PARTIAL (direction named) iff one; DISCARD iff neither. Single-lens passes on both columns
on the same lens -> keep-weighted / keep-unweighted. OPPOSITE reported if any column has both r <= -0.30.
PREDICTION: both r_u >= +0.30 -> HIT, else MISS.
"""
import numpy as np
import pandas as pd

from harness import Findex

EID, AX, HI_, LO_ = "E148", "gender", "men", "women"
COLS = ["g20_made", "g20_received"]
W4 = [2014, 2017, 2021, 2024]
BAR, N_BOOT = 0.30, 2000
rng = np.random.default_rng(148)

print("=" * 108)
print(f"{EID} — GENDER gap persistence 2014 -> 2024 by digital-payment DIRECTION ({', '.join(COLS)})")
print("=" * 108)
print("B46 worked cell (made-up): made r_u +0.55 [+0.30,+0.72], received r_u +0.20 [-0.10,+0.45] -> KEEP-PARTIAL (MADE-ONLY).")

fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]
for c in COLS:
    for y in W4:
        print(f"G4 {c} {y}:", fx.gate_coverage(dev, c, y))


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


def resid(y, Z, w=None):
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y))] + [np.asarray(z, float) for z in Z])
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    sw = np.sqrt(w)
    b, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return y - X @ b


def partial(x, y, Z, w=None):
    ex, ey = resid(x, Z, w), resid(y, Z, w)
    return rw(ex, ey, w) if w is not None else ru(ex, ey)


g = grp[grp["group"] == AX]
allidx = sorted(g["countrynewwb"].unique())


def cells(col, idx):
    pv = g.pivot_table(index=["countrynewwb", "group2"], columns="year", values=col).reindex(columns=W4) * 100
    I = pv.xs(HI_, level="group2").reindex(idx)
    O = pv.xs(LO_, level="group2").reindex(idx)
    return I, O, pd.DataFrame({t: logit(I[t]) - logit(O[t]) for t in W4}, index=idx)


ok = POP.reindex(allidx).notna()
for c in COLS:
    I, O, _ = cells(c, allidx)
    ok &= I.notna().all(axis=1) & O.notna().all(axis=1)
S0 = sorted(ok.index[ok])
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == AX) & L["sub"]]["economy"])
S = [s for s in S0 if s not in subc]
dropped = sorted(set(allidx) - set(S))
devpop = POP.reindex(allidx).sum()
print(f"B20 balanced set: {len(S0)}; B51 sub-100 removed {len(S0) - len(S)} -> PRIMARY n {len(S)}")
print(f"dropped {len(dropped)} ({POP.reindex(dropped).sum() / devpop:.1%} of dev pop); largest: "
      f"{', '.join(POP.reindex(dropped).sort_values(ascending=False).index[:5])}")
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")
W = POP.loc[S]
print(f"B6/B25 Kish neff {kish(W):.2f} of {len(S)}")

GG, II, OO = {}, {}, {}
for c in COLS:
    II[c], OO[c], GG[c] = (v.loc[S] for v in cells(c, S))
    print(f"\nB16 paths {c} (median): men / women / gap pp / log-odds gap")
    for t in W4:
        print(f"  {t}: {II[c][t].median():5.1f} {OO[c][t].median():5.1f}  {(II[c][t] - OO[c][t]).median():+.2f}  "
              f"{GG[c][t].median():+.3f}")
    print(f"  4x4 wave matrix r_u / r_w ({c}):")
    for a in W4:
        print("   " + "  ".join(f"{ru(GG[c][a], GG[c][b]):+.2f}/{rw(GG[c][a], GG[c][b], W):+.2f}" for b in W4))

arr = np.array(S)
top5 = W.sort_values(ascending=False).index[:5]
kp = [s for s in S if s not in top5]
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
boot = {c: ([], []) for c in COLS}
bdiff = []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    us = {}
    for c in COLS:
        x, y = GG[c].loc[i, 2014], GG[c].loc[i, 2024]
        boot[c][0].append(rw(x, y, W.loc[i]))
        us[c] = ru(x, y)
        boot[c][1].append(us[c])
    bdiff.append(us["g20_made"] - us["g20_received"])

print("-" * 108)
res = {}
for c in COLS:
    x, y = GG[c][2014], GG[c][2024]
    r_w_, r_u_ = rw(x, y, W), ru(x, y)
    cw, cu = ci(boot[c][0]), ci(boot[c][1])
    dw = rw(x.loc[kp], y.loc[kp], W.loc[kp])
    ret = dw / r_w_ if r_w_ != 0 else float("nan")
    g6 = bool(np.sign(dw) == np.sign(r_w_) and ret >= 0.5)
    lw = r_w_ >= BAR and cw[0] > 0 and g6
    lu = r_u_ >= BAR and cu[0] > 0
    res[c] = dict(r_w=r_w_, r_u=r_u_, lw=lw, lu=lu, opp=(r_w_ <= -BAR and r_u_ <= -BAR))
    print(f"PRIMARY {c}: r_w {r_w_:+.3f} [{cw[0]:+.3f},{cw[1]:+.3f}]  r_u {r_u_:+.3f} [{cu[0]:+.3f},{cu[1]:+.3f}]  "
          f"top-5 ({', '.join(top5)}) r_w without {dw:+.3f} retention {ret:.2f} G6 {g6}; r_u without "
          f"{ru(x.loc[kp], y.loc[kp]):+.3f}  -> lens w {lw} u {lu}")
both = [c for c in COLS if res[c]["lw"] and res[c]["lu"]]
if len(both) == 2:
    verdict = "KEEP (BOTH-DIRECTIONS)"
elif len(both) == 1:
    verdict = f"KEEP-PARTIAL ({'MADE' if both[0] == 'g20_made' else 'RECEIVED'}-ONLY)"
elif all(res[c]["lw"] for c in COLS):
    verdict = "KEEP-WEIGHTED"
elif all(res[c]["lu"] for c in COLS):
    verdict = "KEEP-UNWEIGHTED"
else:
    verdict = "DISCARD"
if any(res[c]["opp"] for c in COLS):
    verdict += " [OPPOSITE on " + ", ".join(c for c in COLS if res[c]["opp"]) + "]"
print(f"VERDICT (primary): {verdict}")
hit = all(res[c]["r_u"] >= BAR for c in COLS)
print(f"PREDICTION both r_u >= +0.30 -> {'HIT' if hit else 'MISS'}")

print("\nSECONDARIES (no bars)")
print("  SEC1 within-wave r(G_made, G_received) u/w: " + "  ".join(
    f"{t} {ru(GG['g20_made'][t], GG['g20_received'][t]):+.2f}/{rw(GG['g20_made'][t], GG['g20_received'][t], W):+.2f}"
    for t in W4))
for c, o in (("g20_made", "g20_received"), ("g20_received", "g20_made")):
    x, y = GG[c][2014], GG[c][2024]
    Z = [GG[o][2014], GG[o][2024]]
    print(f"  SEC2 partial persistence of {c} net of {o} (2014, 2024): u {partial(x, y, Z):+.3f} "
          f"w {partial(x, y, Z, W.values):+.3f}")
d0 = res["g20_made"]["r_u"] - res["g20_received"]["r_u"]
print(f"  SEC3 r_u(made) - r_u(received) {d0:+.3f} [{ci(bdiff)[0]:+.3f},{ci(bdiff)[1]:+.3f}]")
for c in COLS:
    x, y = GG[c][2014], GG[c][2024]
    loo = [ru(x.drop(s), y.drop(s)) for s in S]
    rd = REG.loc[S]
    dm = lambda v: v - v.groupby(rd).transform("mean")
    print(f"  SEC4 {c}: LOO r_u range [{min(loo):+.3f}, {max(loo):+.3f}]; region-demeaned r_u {ru(dm(x), dm(y)):+.3f}")
G_any = cells("g20_any", S)[2]
okA = G_any.notna().all(axis=1)
print(f"  SEC5 g20_any (E134 column) on this set (n {int(okA.sum())}): r_u {ru(G_any.loc[okA, 2014], G_any.loc[okA, 2024]):+.3f} "
      f"r_w {rw(G_any.loc[okA, 2014], G_any.loc[okA, 2024], W[okA]):+.3f}")
out = pd.DataFrame({f"{c}_{t}": GG[c][t] for c in COLS for t in W4})
out["pop"] = W
out.round(4).to_csv("e148_cells.csv")
print("\nwrote e148_cells.csv")
