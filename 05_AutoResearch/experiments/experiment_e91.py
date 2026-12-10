"""E91 — does E89's keep cell (fin37_39_acc x g20_any) replicate on the HIGH-INCOME panel economies?
Registered 2026-09-28 BEFORE running.

FRAME: pan_all, incomegroupwb24 == 'High income', group 'all' (40 panel economies); ONE fixed balanced
set carrying fin37_39_acc, g20_any, account_t_d, save_any_t_d in 2014, 2017, 2021 (B20).
INCONCLUSIVE if the balanced set < 30 (G4).
PRIMARY (all-windows, B14): r(d fin37_39_acc, d g20_any) >= +0.30 on BOTH lenses in 2014->17 AND
2017->21. Predicted sign POSITIVE (B15).
SECONDARY 1: long difference 2014->2021 with the wave path (B16).
SECONDARY 2: log-odds twin; a SIGN disagreement on either primary cell forces `discard`.
SECONDARY 3: account_t_d and save_any_t_d anchors, reported (no bar).
Gates: G3, G4, G6, E4 retention, B12 named LOO, B6 bootstrap (2,000) + Kish neff, B21 on splits.
"""
import numpy as np
import pandas as pd

from harness import Findex

ITEM = "fin37_39_acc"
ANCHOR = "g20_any"
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021]
WINDOWS = [(2014, 2017), (2017, 2021)]
SPAN = (2014, 2021)
BAR = 0.30
N_BOOT = 2000
CAP = 10

print("=" * 108)
print("E91 — E89's keep cell on the HIGH-INCOME panel frame")
print("=" * 108)
_x = np.array([2.0, 0.0, -1.0]); _y = np.array([4.0, 1.0, -1.0])
print(f"\nB46 worked cell: d_item (+2,0,-1), d_anchor (+4,+1,-1) -> r = {np.corrcoef(_x,_y)[0,1]:+.2f}"
      " >= +0.30, POSITIVE. English and inequality agree.")

fx = Findex()
print("\nG3:", fx.gate_variant("digital_payment", ANCHOR))
hi = fx.pan_all[fx.pan_all["incomegroupwb24"] == "High income"].copy()
print(f"high-income panel economies: {hi['countrynewwb'].nunique()}")


def wide(col):
    return hi[hi["year"].isin(WAVES)].pivot_table(index="countrynewwb", columns="year",
                                                values=col).reindex(columns=WAVES) * 100.0


P = {c: wide(c) for c in [ITEM] + ANCHORS}
pop = hi[hi["year"] == 2024].set_index("countrynewwb")["pop_adult"]
if pop.isna().sum():
    pop = pop.fillna(hi[hi["year"] == 2021].set_index("countrynewwb")["pop_adult"])
ok = pd.Series(True, index=P[ITEM].index)
for c in P:
    ok &= P[c].reindex(ok.index).notna().all(axis=1)
ok &= pop.reindex(ok.index).notna()
S = sorted(ok.index[ok])
allhi = sorted(hi["countrynewwb"].unique())
dropped = [e for e in allhi if e not in S]
dsh = pop.reindex(dropped).sum() / pop.reindex(allhi).sum() if dropped else 0.0
big = pop.reindex(dropped).idxmax() if dropped else "-"
print(f"\nB20 balanced set: {len(S)} of {len(allhi)}; dropped {len(dropped)} ({dsh:.3f} of pop), "
      f"largest dropped: {big}; dropped = {dropped}")
w = pop.reindex(S)
neff_frame = float(pop.sum() ** 2 / (pop ** 2).sum())
neff = float(w.sum() ** 2 / (w ** 2).sum())
print(f"B25: Kish neff {neff:.2f} on n {len(S)}; parent high-income frame neff {neff_frame:.2f} "
      f"on n {len(pop)}")
cov = fx.gate_coverage(hi, ITEM, 2021)
print("G4 (2021):", cov)
if len(S) < 30:
    print("\nVERDICT: INCONCLUSIVE — balanced set below 30 (G4)")
    raise SystemExit

print("\nB16 — wave path (weighted, pp) on the balanced set:")
PATH = {}
for c in [ITEM] + ANCHORS:
    lv = [float(np.average(P[c].loc[S, y], weights=w)) for y in WAVES]
    PATH[c] = lv
    mono = bool(np.all(np.diff(lv) >= 0) or np.all(np.diff(lv) <= 0))
    print(f"   {c:14s} " + "  ".join(f"{y}: {v:6.2f}" for y, v in zip(WAVES, lv))
          + f"   {'monotone' if mono else 'NON-MONOTONE'}")


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rpair(dx, dy, ww):
    rw, _ = Findex.weighted_corr(dx, dy, ww)
    return rw, float(np.corrcoef(dx, dy)[0, 1])


def boot(dx, dy, ww, seed=91):
    rng = np.random.default_rng(seed)
    n = len(dx); bw, bu = [], []
    for _ in range(N_BOOT):
        s = rng.integers(0, n, n)
        x, y, z = dx.iloc[s].reset_index(drop=True), dy.iloc[s].reset_index(drop=True), ww.iloc[s].reset_index(drop=True)
        if x.nunique() < 3 or y.nunique() < 3:
            continue
        r1, _ = Findex.weighted_corr(x, y, z)
        if pd.notna(r1):
            bw.append(r1)
        bu.append(float(np.corrcoef(x, y)[0, 1]))
    q = lambda a: (np.percentile(a, 2.5), np.percentile(a, 97.5))
    return q(bw), q(bu)


def loo(dx, dy, ww):
    r0, _ = Findex.weighted_corr(dx, dy, ww)
    best, who = 0.0, "-"
    for e in dx.index:
        k = dx.index.drop(e)
        r1, _ = Findex.weighted_corr(dx[k], dy[k], ww[k])
        if abs(r1 - r0) > abs(best):
            best, who = r1 - r0, e
    return best, who


def greedy(dx, dy, ww, lens, direction):
    f = (lambda a, b, c: Findex.weighted_corr(a, b, c)[0]) if lens == "w" else \
        (lambda a, b, c: float(np.corrcoef(a, b)[0, 1]))
    idx = list(dx.index); rm = []
    r = f(dx, dy, ww)
    done = r >= BAR if direction == "up" else r < BAR
    while not done and len(rm) < CAP:
        cand = []
        for e in idx:
            k = [i for i in idx if i != e]
            cand.append((f(dx[k], dy[k], ww[k]), e))
        r, e = max(cand) if direction == "up" else min(cand)
        idx.remove(e); rm.append(e)
        done = r >= BAR if direction == "up" else r < BAR
    return (len(rm) if done else CAP + 1), rm


def cell(anchor, t0, t1):
    dx = P[ITEM].loc[S, t1] - P[ITEM].loc[S, t0]
    dy = P[anchor].loc[S, t1] - P[anchor].loc[S, t0]
    rw, ru = rpair(dx, dy, w)
    tx = pd.Series(logit(P[ITEM].loc[S, t1]) - logit(P[ITEM].loc[S, t0]), index=S)
    ty = pd.Series(logit(P[anchor].loc[S, t1]) - logit(P[anchor].loc[S, t0]), index=S)
    tw, tu = rpair(tx, ty, w)
    (bwl, bwh), (bul, buh) = boot(dx, dy, w)
    gj = fx.gate_jackknife(dx, dy, w, drop_top=5)
    lv, lw = loo(dx, dy, w)
    out = {"anchor": anchor, "window": f"{t0}->{t1}", "n": len(S), "neff": neff,
           "r_w": rw, "r_u": ru, "twin_w": tw, "twin_u": tu,
           "ci_w": f"[{bwl:+.3f},{bwh:+.3f}]", "ci_u": f"[{bul:+.3f},{buh:+.3f}]",
           "r_droptop": gj["r_droptop"], "g6_ok": gj["ok"],
           "retention": abs(gj["r_droptop"]) / abs(rw) if rw else np.nan,
           "loo_delta": lv, "loo_who": lw,
           "twin_sign_disagree": bool(np.sign(tw) != np.sign(rw) or np.sign(tu) != np.sign(ru)),
           "pass_w": rw >= BAR, "pass_u": ru >= BAR,
           "mean_d_item": float(np.average(dx, weights=w)), "mean_d_anchor": float(np.average(dy, weights=w)),
           "sd_d_anchor": float(dy.std())}
    if out["pass_w"] != out["pass_u"]:
        fl, pl = ("u", "w") if out["pass_w"] else ("w", "u")
        out["ascent"] = greedy(dx, dy, w, fl, "up")
        out["fragility"] = greedy(dx, dy, w, pl, "down")
    return out


rows = [cell(a, t0, t1) for a in ANCHORS for (t0, t1) in WINDOWS]
rows.append(dict(cell(ANCHOR, *SPAN), window="2014->2021 (LD)"))
R = pd.DataFrame(rows)
R.drop(columns=[c for c in ("ascent", "fragility") if c in R], errors="ignore").to_csv("e91_cells.csv", index=False)

print("\n" + "=" * 108)
print(f"{'anchor':13s} {'window':16s} {'r_w':>7s} {'r_u':>7s} {'twin_w':>7s} {'twin_u':>7s} "
      f"{'CI_w':>17s} {'CI_u':>17s} {'droptop':>8s} {'ret':>5s} {'largest LOO':>30s}")
for r in rows:
    print(f"{r['anchor']:13s} {r['window']:16s} {r['r_w']:+7.3f} {r['r_u']:+7.3f} {r['twin_w']:+7.3f} "
          f"{r['twin_u']:+7.3f} {r['ci_w']:>17s} {r['ci_u']:>17s} {r['r_droptop']:+8.3f} "
          f"{r['retention']:5.2f} {r['loo_who'] + ' ' + format(r['loo_delta'], '+.3f'):>30s}"
          + ("  *TWIN SIGN" if r["twin_sign_disagree"] else ""))
    if "ascent" in r and isinstance(r.get("ascent"), tuple):
        print(f"      B21 lens split: ascent depth {r['ascent'][0]} {r['ascent'][1]}; "
              f"fragility depth {r['fragility'][0]} {r['fragility'][1]}")
print("\n   anchor-change scale (weighted mean d, unweighted sd of d), primary anchor:")
for r in rows:
    if r["anchor"] == ANCHOR:
        print(f"     {r['window']:16s} mean d item {r['mean_d_item']:+6.2f}  mean d anchor "
              f"{r['mean_d_anchor']:+6.2f}  sd d anchor {r['sd_d_anchor']:5.2f}")

prim = [r for r in rows if r["anchor"] == ANCHOR and "LD" not in r["window"]]
pw = all(r["pass_w"] for r in prim)
pu = all(r["pass_u"] for r in prim)
twin_bad = any(r["twin_sign_disagree"] for r in prim)
g6 = all(r["g6_ok"] for r in prim)
e4 = all(r["retention"] >= 0.5 for r in prim)
print("\n" + "=" * 108)
print("PRIMARY (all-windows): both lenses >= +0.30 in 2014->17 AND 2017->21")
for r in prim:
    print(f"   {r['window']}: r_w {r['r_w']:+.3f} ({'pass' if r['pass_w'] else 'FAIL'})  "
          f"r_u {r['r_u']:+.3f} ({'pass' if r['pass_u'] else 'FAIL'})  G6 {'ok' if r['g6_ok'] else 'FAIL'}  "
          f"E4 retention {r['retention']:.2f}")
print(f"   weighted all-windows {pw} · unweighted all-windows {pu} · twin sign disagreement {twin_bad} "
      f"· G6 {g6} · E4 {e4}")
if twin_bad:
    V = "discard (B13 twin sign disagreement)"
elif pw and pu and g6 and e4:
    V = "keep-general"
elif pw and not pu and g6 and e4:
    V = "keep-weighted"
elif pu and not pw:
    V = "keep-unweighted"
elif pw != pu or any(r["pass_w"] != r["pass_u"] for r in prim):
    V = "discard-weighted"
else:
    V = "discard"
ld = rows[-1]
print(f"\nSECONDARY 1 (2014->2021 long difference): r_w {ld['r_w']:+.3f} r_u {ld['r_u']:+.3f} "
      f"CI_w {ld['ci_w']} -> {'pass' if ld['pass_w'] and ld['pass_u'] else 'fail'}")
print(f"\nVERDICT: {V}")
print("B22: cross-economy object. B10: no significance on nominal n. fin37_39* semantics (untested).")
print("written: e91_cells.csv")
