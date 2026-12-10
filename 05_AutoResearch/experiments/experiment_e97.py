"""E97 — agenda 47.2 / v14 s14 item 30: the range bridge matched on mean AND spread.
Registered 2026-10-03 BEFORE running. Chain E92 -> E94 -> E97, position 3 of 3 (CAPPED).

FRAME (as E94; abort if != ): E89's 71-economy developing set; E91's 40-economy high-income set.
Windows 2014->17, 2017->21. Statistic r(d fin37_39_acc, d g20_any), unweighted primary.
Draws of 40 of 71, propensity exp(-0.5((dg - c)/(h sd))^2); c and h calibrated by alternating bisection so the
mean draw-mean ~ mu_H and mean draw-SD ~ T; accept iff |SD-T| <= 0.25 AND |mean-mu_H| <= 1.0. 2,000 accepted,
abort above 400,000 attempts -> window UNREACHABLE -> experiment inconclusive (premise).
M1 = E94 spread-only matched median (recomputed), U = plain 40 median, M2 = mean+SD matched median, H = hi r.
PRIMARY: |M2 - H| <= 0.10 in BOTH windows -> KEEP. Directional leg: M2 - M1 predicted NEGATIVE (reported).
"""
import numpy as np
import pandas as pd

from harness import Findex

ITEM, ANCHOR = "fin37_39_acc", "g20_any"
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021, 2024]
HI_WAVES = [2014, 2017, 2021]
WINDOWS = [(2014, 2017), (2017, 2021)]
N_SUB, N_DRAW, TOL_SD, TOL_MU, MAX_ATT = 40, 2000, 0.25, 1.0, 400_000
rng = np.random.default_rng(97)

print("=" * 108)
print("E97 — range bridge matched on mean AND spread of d g20_any")
print("=" * 108)
print("B46 worked cell: H +0.25, M1 +0.42, M2 +0.30 -> M2-M1 -0.12 (NEGATIVE: re-centring attenuates) and "
      "|M2-H| 0.05 <= 0.10 -> 'matched on centre and spread, dev shows the high-income r'.")

fx = Findex()
print("\nG3:", fx.gate_variant("digital_payment", ANCHOR))


def wide(frame, col, waves):
    return frame[frame["year"].isin(waves)].pivot_table(
        index="countrynewwb", columns="year", values=col).reindex(columns=waves) * 100.0


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def rwv(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def wsd(x, w):
    m = np.average(x, weights=w)
    return float(np.sqrt(np.average((x - m) ** 2, weights=w)))


def thorndike(r, u):
    return r * u / np.sqrt(1 - r ** 2 + r ** 2 * u ** 2)


dev = fx.pan_dev
P = {c: wide(dev, c, WAVES) for c in [ITEM] + ANCHORS}
pop = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
ok = P[ITEM].notna().all(axis=1)
for a in ANCHORS:
    ok &= P[a].reindex(P[ITEM].index).notna().all(axis=1)
ok &= pop.reindex(P[ITEM].index).notna()
S = sorted(P[ITEM].index[ok])
print(f"B20 dev set rebuilt: {len(S)} (expected 71)")
if len(S) != 71:
    raise SystemExit("ABORT: dev set")
W = pop.reindex(S)
print(f"B25 dev Kish neff {kish(W):.2f} (parent 7.22)")

hi = fx.pan_all[fx.pan_all["incomegroupwb24"] == "High income"]
PH = {c: wide(hi, c, HI_WAVES) for c in [ITEM] + ANCHORS}
hpop = hi[hi["year"] == 2024].set_index("countrynewwb")["pop_adult"]
hpop = hpop.fillna(hi[hi["year"] == 2021].set_index("countrynewwb")["pop_adult"])
hok = pd.Series(True, index=PH[ITEM].index)
for c in PH:
    hok &= PH[c].reindex(hok.index).notna().all(axis=1)
hok &= hpop.reindex(hok.index).notna()
HS = sorted(hok.index[hok]); HW = hpop.reindex(HS)
print(f"E91 hi set rebuilt: {len(HS)} (expected 40); hi Kish neff {kish(HW):.2f}")
if len(HS) != 40:
    raise SystemExit("ABORT: hi set")


def probs(dy, c, h):
    z = (dy - c) / (h * np.std(dy))
    p = np.exp(-0.5 * z ** 2)
    if p.sum() <= 0 or np.count_nonzero(p > 1e-300) < N_SUB:
        return None
    return p / p.sum()


def moments(dy, w, lens, p, k=300):
    m, s = [], []
    for _ in range(k):
        ix = rng.choice(len(dy), N_SUB, replace=False, p=p)
        if lens == "u":
            m.append(dy[ix].mean()); s.append(np.std(dy[ix]))
        else:
            m.append(np.average(dy[ix], weights=w[ix])); s.append(wsd(dy[ix], w[ix]))
    return float(np.mean(m)), float(np.mean(s))


def calibrate_both(dy, w, mu_t, sd_t, lens, rounds=6):
    """Alternating bisection: c for the draw mean, h for the draw SD."""
    c, h = float(mu_t), 1.0
    lo_c, hi_c = float(dy.min()) - 3 * np.std(dy), float(dy.max()) + 3 * np.std(dy)
    for _ in range(rounds):
        a, b = lo_c, hi_c
        for _ in range(20):
            mid = 0.5 * (a + b)
            p = probs(dy, mid, h)
            if p is None:
                break
            if moments(dy, w, lens, p, 150)[0] > mu_t:
                b = mid
            else:
                a = mid
        c = 0.5 * (a + b)
        a, b = 0.05, 20.0
        for _ in range(20):
            mid = np.sqrt(a * b)
            p = probs(dy, c, mid)
            if p is None:
                a = mid
                continue
            if moments(dy, w, lens, p, 150)[1] > sd_t:
                b = mid
            else:
                a = mid
        h = np.sqrt(a * b)
    return c, h


def calibrate_sd_only(dy, w, target, lens):
    """E94's construction: centre at the dev median, bandwidth only."""
    c = float(np.median(dy))
    lo, hi_ = 0.05, 20.0
    for _ in range(25):
        mid = np.sqrt(lo * hi_)
        p = probs(dy, c, mid)
        if p is None or moments(dy, w, lens, p)[1] <= target:
            lo = mid
        else:
            hi_ = mid
    return c, np.sqrt(lo * hi_)


def draws(dx, dy, w, p, lens, sd_t, mu_t=None):
    out, att = [], 0
    n = len(dx)
    while len(out) < N_DRAW and att < MAX_ATT:
        att += 1
        ix = rng.choice(n, N_SUB, replace=False, p=p)
        yy, xx, ww = dy[ix], dx[ix], w[ix]
        sd = np.std(yy) if lens == "u" else wsd(yy, ww)
        mu = yy.mean() if lens == "u" else np.average(yy, weights=ww)
        if abs(sd - sd_t) > TOL_SD:
            continue
        if mu_t is not None and abs(mu - mu_t) > TOL_MU:
            continue
        r = float(np.corrcoef(xx, yy)[0, 1]) if lens == "u" else rwv(xx, yy, ww)
        out.append((r, sd, mu, kish(ww)))
    return out, att


rows = []
for t0, t1 in WINDOWS:
    dx = (P[ITEM].loc[S, t1] - P[ITEM].loc[S, t0]).values
    dy = (P[ANCHOR].loc[S, t1] - P[ANCHOR].loc[S, t0]).values
    w = W.values
    hdx = (PH[ITEM].loc[HS, t1] - PH[ITEM].loc[HS, t0]).values
    hdy = (PH[ANCHOR].loc[HS, t1] - PH[ANCHOR].loc[HS, t0]).values
    hw = HW.values
    print("\n" + "=" * 108)
    print(f"WINDOW {t0}->{t1}")
    print("=" * 108)
    rec = {"window": f"{t0}->{t1}"}
    for lens in ("u", "w"):
        H = float(np.corrcoef(hdx, hdy)[0, 1]) if lens == "u" else rwv(hdx, hdy, hw)
        T = float(np.std(hdy)) if lens == "u" else wsd(hdy, hw)
        MU = float(hdy.mean()) if lens == "u" else float(np.average(hdy, weights=hw))
        full = float(np.corrcoef(dx, dy)[0, 1]) if lens == "u" else rwv(dx, dy, w)
        sdf = float(np.std(dy)) if lens == "u" else wsd(dy, w)
        muf = float(dy.mean()) if lens == "u" else float(np.average(dy, weights=w))
        lab = "UNWEIGHTED (primary)" if lens == "u" else "WEIGHTED (secondary, no bar)"
        print(f"-- {lab}: hi target mean {MU:+.2f} SD {T:.2f} | dev full mean {muf:+.2f} SD {sdf:.2f}")
        print(f"   dev d g20 sorted (lowest 15): {np.round(np.sort(dy)[:15], 1).tolist()}")
        # M1: E94 spread-only reference
        c1, h1 = calibrate_sd_only(dy, w, T, lens)
        acc1, att1 = draws(dx, dy, w, probs(dy, c1, h1), lens, T)
        # M2: mean + spread
        c2, h2 = calibrate_both(dy, w, MU, T, lens)
        p2 = probs(dy, c2, h2)
        acc2, att2 = draws(dx, dy, w, p2, lens, T, MU) if p2 is not None else ([], 0)
        plain = []
        for _ in range(N_DRAW):
            ix = rng.choice(len(dx), N_SUB, replace=False)
            plain.append(float(np.corrcoef(dx[ix], dy[ix])[0, 1]) if lens == "u" else rwv(dx[ix], dy[ix], w[ix]))
        U = float(np.median(plain))
        r1 = np.array([a[0] for a in acc1]); M1 = float(np.median(r1)) if len(r1) else np.nan
        r2 = np.array([a[0] for a in acc2]); M2 = float(np.median(r2)) if len(r2) else np.nan
        reach = len(acc2) >= N_DRAW
        print(f"   M1 (SD-only, E94 construction): centre {c1:+.2f} h {h1:.3f} accepted {len(acc1)} of {att1}; "
              f"median {M1:+.3f}; draw mean d g20 {np.mean([a[2] for a in acc1]):+.2f}")
        print(f"   M2 (mean+SD): centre {c2:+.2f} h {h2:.3f} accepted {len(acc2)} of {att2} "
              f"-> {'REACHABLE' if reach else 'UNREACHABLE'}")
        if len(r2):
            print(f"   M2 median {M2:+.3f} [{np.percentile(r2, 2.5):+.3f},{np.percentile(r2, 97.5):+.3f}] | achieved "
                  f"mean {np.mean([a[2] for a in acc2]):+.2f} SD {np.mean([a[1] for a in acc2]):.2f} | "
                  f"median neff {np.median([a[3] for a in acc2]):.2f}")
            print(f"   share M2 draws r <= H {np.mean(r2 <= H) * 100:.1f}%")
        print(f"   H (hi r) {H:+.3f} | dev full r {full:+.3f} | U (plain 40) {U:+.3f} | M1 {M1:+.3f} | M2 {M2:+.3f}")
        print(f"   M2-M1 {M2 - M1:+.3f} (predicted NEGATIVE) | |M2-H| {abs(M2 - H):.3f} | "
              f"Thorndike-corrected H (B47 ref, linear homoscedastic) {thorndike(H, sdf / T):+.3f}")
        rec.update({f"H_{lens}": H, f"T_{lens}": T, f"MU_{lens}": MU, f"full_{lens}": full, f"U_{lens}": U,
                    f"M1_{lens}": M1, f"M2_{lens}": M2, f"acc2_{lens}": len(acc2), f"att2_{lens}": att2,
                    f"reach_{lens}": reach,
                    f"M2_lo_{lens}": np.percentile(r2, 2.5) if len(r2) else np.nan,
                    f"M2_hi_{lens}": np.percentile(r2, 97.5) if len(r2) else np.nan,
                    f"shift_{lens}": M2 - M1, f"absdiff_{lens}": abs(M2 - H)})
    rec["bridge"] = bool(rec["reach_u"] and rec["absdiff_u"] <= 0.10)
    rec["negshift"] = bool(rec["shift_u"] < 0)
    print(f"   PRIMARY (u): reachable {rec['reach_u']}  bridge |M2-H|<=0.10 {rec['bridge']}  "
          f"shift negative {rec['negshift']}")
    rows.append(rec)

R = pd.DataFrame(rows)
R.to_csv("e97_cells.csv", index=False)
print("\n" + "=" * 108)
if not R["reach_u"].all():
    v = "INCONCLUSIVE — premise failed: a mean-and-SD-matched developing sample does not exist in at least one window"
elif R["bridge"].all():
    v = "KEEP"
else:
    v = "DISCARD"
print(f"reachable {R['reach_u'].tolist()}  bridge {R['bridge'].tolist()}  negative shift {R['negshift'].tolist()}")
print(f"VERDICT: {v}")
