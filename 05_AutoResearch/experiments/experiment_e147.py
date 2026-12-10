"""E147 — does the cross-economy ordering of the within-country GENDER gap (men minus women, log-odds) in receiving any
government payment (fing2p) persist 2017 -> 2024 NET OF the gender account gap (2017 and 2024)?  Registered 2026-11-27
BEFORE running (agenda 102.1; chain E146 -> E147 position 2; E146 set and cells verbatim). Run: python3 experiment.py.

PRIMARY (sign POSITIVE): partial r = r(e17, e24), e = residual of G_fing2p on [1, GA17, GA24] (OLS u-lens, pop WLS
w-lens). KEEP iff partial r_w >= +0.30 AND r_u >= +0.30, both 2,000-draw bootstrap CI lower > 0 (residualisation inside
each draw; seed 147), G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted / keep-unweighted. OPPOSITE both
<= -0.30. Else DISCARD. PREDICTION: partial r_u < +0.30 HIT (restatement), else MISS.
"""
import numpy as np
import pandas as pd

from harness import Findex

EID, COL, AX, HI_, LO_ = "E147", "fing2p", "gender", "men", "women"
W4 = [2017, 2021, 2024]
BAR, N_BOOT = 0.30, 2000
rng = np.random.default_rng(147)

print("=" * 108)
print(f"{EID} — GENDER gap in {COL}, partial persistence 2017 -> 2024 net of the gender account gap (GA17, GA24)")
print("=" * 108)
print("B46 worked cell (made-up): raw r +0.64, residual r +0.15 -> DISCARD -> 'the persistence is the account gap's'.")

fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]
for y in W4:
    print(f"G4 {COL} {y}:", fx.gate_coverage(dev, COL, y))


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


def gap(col, idx):
    pv = g.pivot_table(index=["countrynewwb", "group2"], columns="year", values=col).reindex(columns=W4) * 100
    I = pv.xs(HI_, level="group2").reindex(idx)
    O = pv.xs(LO_, level="group2").reindex(idx)
    return I, O, pd.DataFrame({t: logit(I[t]) - logit(O[t]) for t in W4}, index=idx)


allidx = sorted(g["countrynewwb"].unique())
TI, TO, _ = gap(COL, allidx)
ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(allidx).notna()
S0 = sorted(TI.index[ok])
L = pd.read_csv("e99_cells_listing.csv")
subc = set(L[(L["axis"] == AX) & L["sub"]]["economy"])
S1 = [s for s in S0 if s not in subc]
print(f"E146 set reproduced: n {len(S1)} (expected 50; sub-100 dropped {len(S0) - len(S1)})")
TI, TO, G = gap(COL, S1)
_, _, GA = gap("account_t_d", S1)
_, _, GB = gap("g20_received", S1)
okA = GA.notna().all(axis=1)
S = [s for s in S1 if okA[s]]
print(f"economies missing an account cell (dropped): {sorted(set(S1) - set(S))}; PRIMARY n {len(S)}")
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")
G, GA, GB, W = G.loc[S], GA.loc[S], GB.loc[S], POP.loc[S]
print(f"B25 Kish neff {kish(W):.2f} of {len(S)}")

print("\nB16 paths (same set): gap median pp / log-odds; account gap log-odds median")
for t in W4:
    print(f"  {t}: fing2p men {TI.loc[S, t].median():.1f} women {TO.loc[S, t].median():.1f}  pp "
          f"{(TI.loc[S, t] - TO.loc[S, t]).median():+.2f}  G {G[t].median():+.3f}  GA {GA[t].median():+.3f}")

x, y = G[2017], G[2024]
Z = [GA[2017], GA[2024]]
raw_w, raw_u = rw(x, y, W), ru(x, y)
p_w, p_u = partial(x, y, Z, W.values), partial(x, y, Z)
print(f"\nraw (E146 reproduction) r_w {raw_w:+.3f} r_u {raw_u:+.3f}")
arr = np.array(S)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    Zi = [GA.loc[i, 2017], GA.loc[i, 2024]]
    try:
        bw.append(partial(x.loc[i], y.loc[i], Zi, W.loc[i].values))
        bu.append(partial(x.loc[i], y.loc[i], Zi))
    except Exception:
        pass
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
top5 = W.sort_values(ascending=False).index[:5]
kp = [s for s in S if s not in top5]
pd_w = partial(x.loc[kp], y.loc[kp], [GA.loc[kp, 2017], GA.loc[kp, 2024]], W.loc[kp].values)
pd_u = partial(x.loc[kp], y.loc[kp], [GA.loc[kp, 2017], GA.loc[kp, 2024]])
ret = pd_w / p_w if p_w != 0 else float("nan")
g6 = bool(np.sign(pd_w) == np.sign(p_w) and ret >= 0.5)
print("-" * 108)
print(f"PRIMARY partial r_w {p_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   partial r_u {p_u:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  (draws ok {len(bw)}/{N_BOOT})")
print(f"G6/E4 top-5 ({', '.join(top5)}): partial r_w without {pd_w:+.3f}, retention {ret:.2f}, ok {g6}; r_u without {pd_u:+.3f}")
lw = p_w >= BAR and ci(bw)[0] > 0 and g6
lu = p_u >= BAR and ci(bu)[0] > 0
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (p_w <= -BAR and p_u <= -BAR) else "DISCARD")
print(f"lens passes: w {lw}  u {lu}  -> VERDICT (primary): {verdict}")
print(f"PREDICTION partial r_u {p_u:+.3f} vs +0.30 -> {'HIT' if p_u < BAR else 'MISS'}")

print("\nSECONDARIES (no bars)")
print(f"  SEC1 share of raw retained: u {p_u / raw_u:.2f}  w {p_w / raw_w:.2f}")
print(f"  SEC2 partial on GA17 only: u {partial(x, y, [GA[2017]]):+.3f} w {partial(x, y, [GA[2017]], W.values):+.3f}; "
      f"GA24 only: u {partial(x, y, [GA[2024]]):+.3f} w {partial(x, y, [GA[2024]], W.values):+.3f}")
okB = GB.notna().all(axis=1)
xb, yb = x[okB], y[okB]
print(f"  SEC3 control g20_received gap (n {int(okB.sum())}): u {partial(xb, yb, [GB.loc[okB, 2017], GB.loc[okB, 2024]]):+.3f} "
      f"w {partial(xb, yb, [GB.loc[okB, 2017], GB.loc[okB, 2024]], W[okB].values):+.3f}")
loo = [partial(x.drop(s), y.drop(s), [GA[2017].drop(s), GA[2024].drop(s)]) for s in S]
print(f"  SEC4 LOO partial r_u range [{min(loo):+.3f}, {max(loo):+.3f}]")
rd = REG.loc[S]
dm = lambda v: v - v.groupby(rd).transform("mean")
print(f"  SEC5 region-demeaned partial r_u {partial(dm(x), dm(y), [dm(GA[2017]), dm(GA[2024])]):+.3f}")
print(f"  SEC6 account-gap persistence r(GA17, GA24) u {ru(GA[2017], GA[2024]):+.3f} w {rw(GA[2017], GA[2024], W):+.3f}")
out = pd.DataFrame({"G17": x, "G24": y, "GA17": GA[2017], "GA24": GA[2024], "e17_u": resid(x, Z), "e24_u": resid(y, Z),
                    "pop": W})
out.round(4).to_csv("e147_cells.csv")
print("\nwrote e147_cells.csv")
