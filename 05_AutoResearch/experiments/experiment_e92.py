"""E92 — agenda item 44.1. Is the E89/E91 magnitude gap a RESTRICTION-OF-RANGE effect?
Registered 2026-09-29 BEFORE running.

FRAME: pan_dev, group 'all', E89's fixed balanced 71-economy set for fin37_39_acc (item + g20_any,
account_t_d, save_any_t_d in all of 2014/2017/2021/2024). Abort if the rebuilt set is not 71.
SPLIT: per window, unweighted median of g20_any at t0 -> HIGH (>= median) / LOW (< median).
PREMISE: SD(d g20_any) smaller in HIGH than LOW (unweighted) in >= 2 of 3 windows, else INCONCLUSIVE.
PRIMARY (all-windows, B14): D = r(HIGH) - r(LOW) < 0 on BOTH lenses in ALL THREE windows AND the
across-window mean D <= -0.15 on both lenses. Predicted sign NEGATIVE (B15).
SECONDARY 1: Thorndike Case-2 correction of r(HIGH). SECONDARY 2: the same correction on E91's
high-income cells. SECONDARY 3: log-odds twin of D. B16 wave levels per half.
B6: 2,000-draw stratified bootstrap of mean D, Kish neff per half. G3, G4, B12 named LOO on D.
"""
import numpy as np
import pandas as pd

from harness import Findex

ITEM = "fin37_39_acc"
ANCHOR = "g20_any"
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021, 2024]
WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
HI_WAVES = [2014, 2017, 2021]
HI_WINDOWS = [(2014, 2017), (2017, 2021)]
BAR_MEAN_D = -0.15
N_BOOT = 2000
EXPECTED_N = 71

print("=" * 108)
print("E92 — restriction of range: is r(d fin37_39_acc, d g20_any) weaker where g20_any starts high?")
print("=" * 108)
print("\nB46 worked cell: r(HIGH) +0.20, r(LOW) +0.60 -> D = -0.40 <= -0.15, NEGATIVE. "
      "English and inequality agree.")

fx = Findex()
print("\nG3:", fx.gate_variant("digital_payment", ANCHOR))
dev = fx.pan_dev


def wide(frame, col, waves):
    return frame[frame["year"].isin(waves)].pivot_table(
        index="countrynewwb", columns="year", values=col).reindex(columns=waves) * 100.0


P = {c: wide(dev, c, WAVES) for c in [ITEM] + ANCHORS}
pop = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
ok = P[ITEM].notna().all(axis=1)
for a in ANCHORS:
    ok &= P[a].reindex(P[ITEM].index).notna().all(axis=1)
ok &= pop.reindex(P[ITEM].index).notna()
S = sorted(P[ITEM].index[ok])
print(f"\nB20: E89's balanced set rebuilt -> {len(S)} economies (expected {EXPECTED_N})")
if len(S) != EXPECTED_N:
    print("ABORT: balanced set does not reproduce E89's 71")
    raise SystemExit
W = pop.reindex(S)


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


print(f"B25: Kish neff full set {kish(W):.2f} on n {len(S)} (parent pan_dev 2024 frame: 7.22)")
print("G4 (2024):", fx.gate_coverage(dev, ITEM, 2024))


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ru(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def wsd(x, w):
    m = np.average(x, weights=w)
    return float(np.sqrt(np.average((x - m) ** 2, weights=w)))


def thorndike(r, u):
    return r * u / np.sqrt(1 - r ** 2 + r ** 2 * u ** 2)


rows = []
halves = {}
print("\n" + "=" * 108)
print("PER-WINDOW SPLIT, B16 LEVELS, CORRELATIONS")
print("=" * 108)
for t0, t1 in WINDOWS:
    lvl = P[ANCHOR].loc[S, t0]
    med = float(np.median(lvl))
    HIGH = [e for e in S if lvl[e] >= med]
    LOW = [e for e in S if lvl[e] < med]
    dx = P[ITEM].loc[S, t1] - P[ITEM].loc[S, t0]
    dy = P[ANCHOR].loc[S, t1] - P[ANCHOR].loc[S, t0]
    lx = pd.Series(logit(P[ITEM].loc[S, t1]) - logit(P[ITEM].loc[S, t0]), index=S)
    ly = pd.Series(logit(P[ANCHOR].loc[S, t1]) - logit(P[ANCHOR].loc[S, t0]), index=S)
    halves[(t0, t1)] = (HIGH, LOW, dx, dy, lx, ly)
    full_w, full_u = rw(dx, dy, W), ru(dx, dy)
    print(f"\n--- {t0}->{t1}   median g20_any at {t0} = {med:.2f}pp   HIGH n {len(HIGH)} / LOW n {len(LOW)}"
          f"   full r_w {full_w:+.3f} r_u {full_u:+.3f}")
    rec = {"window": f"{t0}->{t1}", "median_t0": med, "full_rw": full_w, "full_ru": full_u}
    for name, H in [("HIGH", HIGH), ("LOW", LOW)]:
        w = W[H]
        lv_i = [float(np.average(P[ITEM].loc[H, y], weights=w)) for y in (t0, t1)]
        lv_a = [float(np.average(P[ANCHOR].loc[H, y], weights=w)) for y in (t0, t1)]
        r1, r2 = rw(dx[H], dy[H], w), ru(dx[H], dy[H])
        sdu, sdw = float(np.std(dy[H], ddof=0)), wsd(dy[H], w)
        tw, tu = rw(lx[H], ly[H], w), ru(lx[H], ly[H])
        print(f"   {name:4s} n {len(H):2d} neff {kish(w):5.2f} | levels item {lv_i[0]:6.2f}->{lv_i[1]:6.2f}"
              f"  anchor {lv_a[0]:6.2f}->{lv_a[1]:6.2f} | SD(d anchor) u {sdu:5.2f} w {sdw:5.2f}"
              f" | r_w {r1:+.3f} r_u {r2:+.3f} | twin r_w {tw:+.3f} r_u {tu:+.3f}"
              f"{'   G4 FLAG: half < 30' if len(H) < 30 else ''}")
        rec.update({f"{name}_n": len(H), f"{name}_neff": kish(w), f"{name}_rw": r1, f"{name}_ru": r2,
                    f"{name}_sdu": sdu, f"{name}_sdw": sdw, f"{name}_twin_rw": tw, f"{name}_twin_ru": tu})
    rec["D_w"] = rec["HIGH_rw"] - rec["LOW_rw"]
    rec["D_u"] = rec["HIGH_ru"] - rec["LOW_ru"]
    rec["Dtwin_w"] = rec["HIGH_twin_rw"] - rec["LOW_twin_rw"]
    rec["Dtwin_u"] = rec["HIGH_twin_ru"] - rec["LOW_twin_ru"]
    # Thorndike Case 2 on HIGH, u = SD_full / SD_HIGH
    uu = float(np.std(dy, ddof=0)) / rec["HIGH_sdu"]
    uw = wsd(dy, W) / rec["HIGH_sdw"]
    rec["HIGH_rc_u"] = thorndike(rec["HIGH_ru"], uu)
    rec["HIGH_rc_w"] = thorndike(rec["HIGH_rw"], uw)
    rec["u_ratio_u"], rec["u_ratio_w"] = uu, uw
    # B12: largest named LOO effect on D (unweighted and weighted)
    for lens in ("w", "u"):
        best, who = 0.0, "-"
        for e in S:
            Hh = [x for x in HIGH if x != e]
            Ll = [x for x in LOW if x != e]
            if lens == "w":
                d1 = rw(dx[Hh], dy[Hh], W[Hh]) - rw(dx[Ll], dy[Ll], W[Ll])
            else:
                d1 = ru(dx[Hh], dy[Hh]) - ru(dx[Ll], dy[Ll])
            if abs(d1 - rec[f"D_{lens}"]) > abs(best):
                best, who = d1 - rec[f"D_{lens}"], e
        rec[f"loo_{lens}"], rec[f"loo_{lens}_who"] = best, who
    print(f"   D_w {rec['D_w']:+.3f}  D_u {rec['D_u']:+.3f} | twin D_w {rec['Dtwin_w']:+.3f}"
          f" D_u {rec['Dtwin_u']:+.3f} | B12 LOO w {rec['loo_w']:+.3f} ({rec['loo_w_who']})"
          f"  u {rec['loo_u']:+.3f} ({rec['loo_u_who']})")
    print(f"   SECONDARY 1 Thorndike: u-ratio {uu:.2f}/{uw:.2f} -> r_c(HIGH) u {rec['HIGH_rc_u']:+.3f}"
          f"  w {rec['HIGH_rc_w']:+.3f}   vs full r_u {full_u:+.3f} r_w {full_w:+.3f}")
    rows.append(rec)

R = pd.DataFrame(rows)
R.to_csv("e92_cells.csv", index=False)

# ------------------------------------------------------------------ B6 bootstrap of mean D
rng = np.random.default_rng(92)
bd_w, bd_u = [], []
for _ in range(N_BOOT):
    dws, dus = [], []
    for key in halves:
        HIGH, LOW, dx, dy, _, _ = halves[key]
        h = list(rng.choice(HIGH, len(HIGH), replace=True))
        l = list(rng.choice(LOW, len(LOW), replace=True))
        def r_of(ix, lens):
            x = dx[ix].reset_index(drop=True); y = dy[ix].reset_index(drop=True)
            if lens == "w":
                return rw(x, y, W[ix].reset_index(drop=True))
            return ru(x, y)
        dws.append(r_of(h, "w") - r_of(l, "w"))
        dus.append(r_of(h, "u") - r_of(l, "u"))
    if np.all(np.isfinite(dws)):
        bd_w.append(np.mean(dws))
    if np.all(np.isfinite(dus)):
        bd_u.append(np.mean(dus))
ci_w = (np.percentile(bd_w, 2.5), np.percentile(bd_w, 97.5))
ci_u = (np.percentile(bd_u, 2.5), np.percentile(bd_u, 97.5))

# ------------------------------------------------------------------ verdict
print("\n" + "=" * 108)
print("PREMISE, PRIMARY, VERDICT")
print("=" * 108)
prem = int((R["HIGH_sdu"] < R["LOW_sdu"]).sum())
print(f"PREMISE: SD(d anchor) HIGH < LOW (unweighted) in {prem} of 3 windows "
      f"({' '.join(f'{a:.2f}<{b:.2f}' for a, b in zip(R['HIGH_sdu'], R['LOW_sdu']))})")
mean_w, mean_u = float(R["D_w"].mean()), float(R["D_u"].mean())
neg_w, neg_u = int((R["D_w"] < 0).sum()), int((R["D_u"] < 0).sum())
print(f"PRIMARY: D_w by window {list(np.round(R['D_w'], 3))}  negative in {neg_w}/3, mean {mean_w:+.3f}"
      f"  95% CI [{ci_w[0]:+.3f}, {ci_w[1]:+.3f}] ({len(bd_w)} draws)")
print(f"         D_u by window {list(np.round(R['D_u'], 3))}  negative in {neg_u}/3, mean {mean_u:+.3f}"
      f"  95% CI [{ci_u[0]:+.3f}, {ci_u[1]:+.3f}] ({len(bd_u)} draws)")
tw_agree = int((np.sign(R["Dtwin_w"]) == np.sign(R["D_w"])).sum())
tu_agree = int((np.sign(R["Dtwin_u"]) == np.sign(R["D_u"])).sum())
print(f"SECONDARY 3 twin sign agreement: weighted {tw_agree}/3, unweighted {tu_agree}/3")
pass_w = neg_w == 3 and mean_w <= BAR_MEAN_D
pass_u = neg_u == 3 and mean_u <= BAR_MEAN_D
if prem < 2:
    verdict = "INCONCLUSIVE — premise failed"
elif pass_w and pass_u:
    verdict = "KEEP"
elif (R["D_w"] > 0).all() and (R["D_u"] > 0).all():
    verdict = "DISCARD — OPPOSITE PATTERN"
else:
    verdict = "DISCARD" + (f" (passing lens: {'weighted' if pass_w else 'unweighted'})"
                           if pass_w != pass_u else "")
print(f"\nVERDICT: {verdict}")

# ------------------------------------------------------------------ SECONDARY 2: bridge to E91
print("\n" + "=" * 108)
print("SECONDARY 2 — Thorndike correction of E91's high-income cells (no bar)")
print("=" * 108)
hi = fx.pan_all[fx.pan_all["incomegroupwb24"] == "High income"]
PH = {c: wide(hi, c, HI_WAVES) for c in [ITEM] + ANCHORS}
hpop = hi[hi["year"] == 2024].set_index("countrynewwb")["pop_adult"]
hpop = hpop.fillna(hi[hi["year"] == 2021].set_index("countrynewwb")["pop_adult"])
hok = pd.Series(True, index=PH[ITEM].index)
for c in PH:
    hok &= PH[c].reindex(hok.index).notna().all(axis=1)
hok &= hpop.reindex(hok.index).notna()
HS = sorted(hok.index[hok]); HW = hpop.reindex(HS)
print(f"E91 balanced set rebuilt: {len(HS)} economies")
for t0, t1 in HI_WINDOWS:
    hdx = PH[ITEM].loc[HS, t1] - PH[ITEM].loc[HS, t0]
    hdy = PH[ANCHOR].loc[HS, t1] - PH[ANCHOR].loc[HS, t0]
    ddy = P[ANCHOR].loc[S, t1] - P[ANCHOR].loc[S, t0]
    ddx = P[ITEM].loc[S, t1] - P[ITEM].loc[S, t0]
    r1, r2 = rw(hdx, hdy, HW), ru(hdx, hdy)
    uu = float(np.std(ddy, ddof=0)) / float(np.std(hdy, ddof=0))
    uw = wsd(ddy, W) / wsd(hdy, HW)
    print(f"   {t0}->{t1}: hi r_w {r1:+.3f} r_u {r2:+.3f} | SD(d g20) hi u {np.std(hdy):.2f} w {wsd(hdy, HW):.2f}"
          f"  dev u {np.std(ddy):.2f} w {wsd(ddy, W):.2f} | u-ratio {uu:.2f}/{uw:.2f}"
          f" -> corrected r_u {thorndike(r2, uu):+.3f} r_w {thorndike(r1, uw):+.3f}"
          f"  vs dev r_u {ru(ddx, ddy):+.3f} r_w {rw(ddx, ddy, W):+.3f}")
