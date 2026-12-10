"""E75 — agenda item 26.1 / PAPER_DRAFT_v9.md s14 item 1.

The containment / base-inheritance mechanism, re-registered on the CONTINUOUS
statistic (B31) across a 3-anchor x 4-wave grid. Subject parent E72; position 3
of 3 on the E70/E72 chain -- CAPS it.

Everything below is fixed by the 2026-09-14 pre-registration in RESEARCH_LOG.md.
No data was consulted between the registration and this file except the
structural pair counts recorded IN the registration.
"""
import numpy as np
import pandas as pd

import harness

RNG = np.random.default_rng(20260914)

ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021, 2024]
MIN_ECON = 30          # G4 floor, per pair
MIN_PAIRS = 10         # a cell enters the primary only at >= 10 eligible pairs
PEEKED_CELL = ("g20_any", 2024)

BAR_MECH = 0.30        # registered: rho_mech >= +0.30, POSITIVE
BAR_DR = -0.10         # registered: mean d_r <= -0.10, NEGATIVE
BAR_ANCHOR_SPREAD = 0.35
BOOT = 2000


def wcorr(x, y, w):
    m = pd.notna(x) & pd.notna(y) & pd.notna(w)
    x, y, w = x[m], y[m], w[m]
    if len(x) < 10:
        return np.nan
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    sx = np.sqrt(np.average((x - mx) ** 2, weights=w))
    sy = np.sqrt(np.average((y - my) ** 2, weights=w))
    if sx == 0 or sy == 0:
        return np.nan
    return float(cov / (sx * sy))


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    x, y = x[m], y[m]
    if len(x) < 10 or x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def kish(w):
    w = np.asarray(w, dtype=float)
    w = w[np.isfinite(w) & (w > 0)]
    if len(w) == 0:
        return np.nan
    return float(w.sum() ** 2 / (w ** 2).sum())


def bh(pvals, q=0.10):
    """Benjamini-Hochberg; returns boolean rejections and the critical p."""
    p = np.asarray(pvals, dtype=float)
    ok = np.isfinite(p)
    idx = np.where(ok)[0]
    if len(idx) == 0:
        return np.zeros(len(p), dtype=bool), np.nan
    order = idx[np.argsort(p[idx])]
    m = len(order)
    crit = 0.0
    k = 0
    for i, j in enumerate(order, start=1):
        thr = q * i / m
        if p[j] <= thr:
            crit, k = thr, i
    rej = np.zeros(len(p), dtype=bool)
    if k:
        rej[order[:k]] = True
    return rej, crit


def main():
    f = harness.Findex()
    d = f.pan_dev
    out = []
    P = out.append

    P("=" * 96)
    P("E75 -- the containment / base-inheritance mechanism on the CONTINUOUS statistic (B31)")
    P("agenda item 26.1 / PAPER_DRAFT_v9.md s14 item 1. Subject parent E72, position 3 of 3 (CAPS).")
    P("=" * 96)

    # ---------------------------------------------------------------- family
    share_cols = [c for c in d.columns if c.endswith("_s") and c[:-2] in d.columns]
    P(f"\nFAMILY (B32, E72x's own): {len(share_cols)} `_s` columns having a same-named level twin.")
    P("Implied base per economy = level / share (E70x/E72x arithmetic). Under item 29.4 this is a")
    P("DENOMINATOR claim; nothing here asserts who was asked.")

    # G3
    P("\nG3 -- anchors declared:")
    for a in ANCHORS:
        concept = {"g20_any": "digital_payment", "account_t_d": "account",
                   "save_any_t_d": None}[a]
        if concept:
            P(f"  {a:16s} {harness.Findex.gate_variant(concept, a)}")
        else:
            P(f"  {a:16s} {{'gate': 'G3_variant', 'concept': 'saving (any)', "
              f"'role': 'headline-by-convention, no INDICATORS entry'}}")

    # ------------------------------------------------------- per-cell compute
    cells = {}
    for wave in WAVES:
        sub = d[d.year == wave]
        for anchor in ANCHORS:
            rows = []
            for sc in share_cols:
                lv = sc[:-2]
                s = sub[[sc, lv, anchor, "pop_adult", "countrynewwb"]].dropna()
                s = s[(s[sc] > 0) & (s[lv] >= 0)]
                if s["countrynewwb"].nunique() < MIN_ECON:
                    continue
                base = s[lv] / s[sc]
                bad = (~np.isfinite(base)) | (base <= 0) | (base > 1.2)
                if bad.any():
                    s = s[~bad]
                    base = base[~bad]
                    if s["countrynewwb"].nunique() < MIN_ECON:
                        continue
                w = s["pop_adult"]
                r = {
                    "pair": lv,
                    "n": int(s["countrynewwb"].nunique()),
                    "r_lev_w": wcorr(s[lv], s[anchor], w),
                    "r_shr_w": wcorr(s[sc], s[anchor], w),
                    "r_base_w": wcorr(base, s[anchor], w),
                    "r_lev_u": ucorr(s[lv], s[anchor]),
                    "r_shr_u": ucorr(s[sc], s[anchor]),
                    "r_base_u": ucorr(base, s[anchor]),
                }
                if any(pd.isna(v) for k, v in r.items() if k.startswith("r_")):
                    continue
                r["d_r_w"] = r["r_shr_w"] - r["r_lev_w"]
                r["d_r_u"] = r["r_shr_u"] - r["r_lev_u"]
                rows.append(r)
            cells[(anchor, wave)] = pd.DataFrame(rows)

    # ------------------------------------------------------------- the table
    def cell_stats(t):
        if len(t) < 3:
            return None
        res = {}
        for lens in ("w", "u"):
            dr = t[f"d_r_{lens}"]
            rb = t[f"r_base_{lens}"]
            gap = t[f"r_lev_{lens}"] - t[f"r_shr_{lens}"]
            res[f"rho_mech_{lens}"] = float(np.corrcoef(rb, gap)[0, 1]) if len(t) >= 3 else np.nan
            al = t[t[f"r_lev_{lens}"] >= 0.30]
            res[f"n_aligned_{lens}"] = len(al)
            if len(al):
                a = al[f"d_r_{lens}"]
                res[f"dr_mean_{lens}"] = float(a.mean())
                res[f"dr_med_{lens}"] = float(a.median())
                res[f"dr_min_{lens}"] = float(a.min())
                res[f"dr_max_{lens}"] = float(a.max())
                res[f"dr_pass_{lens}"] = float((a <= BAR_DR).mean())
            else:
                for k in ("mean", "med", "min", "max", "pass"):
                    res[f"dr_{k}_{lens}"] = np.nan
            res[f"dr_all_mean_{lens}"] = float(dr.mean())
        return res

    P("\n" + "=" * 96)
    P("PER-CELL TABLE. `PEEKED` = E72's own cell, excluded from the primary by construction.")
    P("`below floor` = fewer than %d eligible pairs; NAMED, not silently passed (B29)." % MIN_PAIRS)
    P("=" * 96)
    P(f"\n{'anchor':14s} {'wave':5s} {'pairs':>5s} {'rho_mech_w':>10s} {'rho_mech_u':>10s} "
      f"{'dr_mean_w':>9s} {'dr_med_w':>8s} {'dr_min_w':>8s} {'dr_max_w':>8s} {'pass_w':>6s} "
      f"{'dr_mean_u':>9s} {'n_al':>4s}  status")
    stats = {}
    for wave in WAVES:
        for anchor in ANCHORS:
            t = cells[(anchor, wave)]
            st = cell_stats(t)
            stats[(anchor, wave)] = st
            npairs = len(t)
            if (anchor, wave) == PEEKED_CELL:
                status = "PEEKED (reproduction check only)"
            elif npairs < MIN_PAIRS:
                status = f"below floor -- NOT TESTABLE ({npairs} pairs)"
            else:
                status = "FRESH -- enters the primary"
            if st is None:
                P(f"{anchor:14s} {wave:<5d} {npairs:>5d} {'':>10s} {'':>10s} "
                  f"{'':>9s} {'':>8s} {'':>8s} {'':>8s} {'':>6s} {'':>9s} {'':>4s}  {status}")
                continue
            P(f"{anchor:14s} {wave:<5d} {npairs:>5d} {st['rho_mech_w']:>+10.3f} "
              f"{st['rho_mech_u']:>+10.3f} {st['dr_mean_w']:>+9.3f} {st['dr_med_w']:>+8.3f} "
              f"{st['dr_min_w']:>+8.3f} {st['dr_max_w']:>+8.3f} {st['dr_pass_w']:>6.2f} "
              f"{st['dr_mean_u']:>+9.3f} {st['n_aligned_w']:>4d}  {status}")

    fresh = [(a, y) for y in WAVES for a in ANCHORS
             if (a, y) != PEEKED_CELL and len(cells[(a, y)]) >= MIN_PAIRS]
    P(f"\nFRESH CELLS ENTERING THE PRIMARY: {len(fresh)} -- " +
      ", ".join(f"{a}@{y}" for a, y in fresh))

    # ------------------------------------------------------- primary verdict
    P("\n" + "=" * 96)
    P("PRIMARY (continuous, B31): rho_mech = corr over pairs of r(base,anchor) with")
    P("  [ r(level,anchor) - r(share,anchor) ].  REGISTERED SIGN POSITIVE. Bar +0.30, BOTH lenses,")
    P("  in EVERY fresh cell (all-cells rule, not a majority).")
    P("=" * 96)
    P(f"\n{'cell':22s} {'rho_w':>7s} {'rho_u':>7s} {'boot_w 95%':>22s} {'p_boot_w':>9s} "
      f"{'neff':>6s} {'G6 rho_w':>9s}  verdict")
    prim_rows = []
    for a, y in fresh:
        t = cells[(a, y)]
        st = stats[(a, y)]
        # bootstrap over PAIRS
        n = len(t)
        rbw = t["r_base_w"].values
        gapw = (t["r_lev_w"] - t["r_shr_w"]).values
        draws = []
        for _ in range(BOOT):
            ix = RNG.integers(0, n, n)
            xb, yb = rbw[ix], gapw[ix]
            if np.std(xb) == 0 or np.std(yb) == 0:
                continue
            draws.append(np.corrcoef(xb, yb)[0, 1])
        draws = np.array(draws)
        lo, hi = np.percentile(draws, [2.5, 97.5])
        p_boot = float(min((draws <= 0).mean(), (draws >= 0).mean()) * 2)
        # G6: drop top-5 population economies, recompute every per-pair r
        sub = d[d.year == y]
        pop = sub.groupby("countrynewwb")["pop_adult"].max().sort_values(ascending=False)
        drop = set(pop.index[:5])
        g6_rows = []
        for sc in [p + "_s" for p in t["pair"]]:
            lv = sc[:-2]
            s = sub[~sub["countrynewwb"].isin(drop)][[sc, lv, a, "pop_adult"]].dropna()
            s = s[s[sc] > 0]
            if len(s) < MIN_ECON:
                continue
            base = s[lv] / s[sc]
            m = np.isfinite(base) & (base > 0) & (base <= 1.2)
            s, base = s[m], base[m]
            if len(s) < MIN_ECON:
                continue
            w = s["pop_adult"]
            g6_rows.append((wcorr(base, s[a], w),
                            wcorr(s[lv], s[a], w) - wcorr(s[sc], s[a], w)))
        g6 = np.nan
        if len(g6_rows) >= 3:
            g6a = np.array(g6_rows, dtype=float)
            g6a = g6a[np.isfinite(g6a).all(axis=1)]
            if len(g6a) >= 3:
                g6 = float(np.corrcoef(g6a[:, 0], g6a[:, 1])[0, 1])
        neff = kish(sub.groupby("countrynewwb")["pop_adult"].max())
        okw = st["rho_mech_w"] >= BAR_MECH
        oku = st["rho_mech_u"] >= BAR_MECH
        verdict = "PASS both" if (okw and oku) else (
            "weighted only" if okw else ("unweighted only" if oku else "FAIL both"))
        P(f"{a + '@' + str(y):22s} {st['rho_mech_w']:>+7.3f} {st['rho_mech_u']:>+7.3f} "
          f"[{lo:>+8.3f},{hi:>+8.3f}] {p_boot:>9.4f} {neff:>6.1f} {g6:>+9.3f}  {verdict}")
        prim_rows.append({"cell": f"{a}@{y}", "rho_w": st["rho_mech_w"],
                          "rho_u": st["rho_mech_u"], "lo": lo, "hi": hi,
                          "p_boot": p_boot, "g6": g6, "pass": okw and oku,
                          "excl0": lo > 0 or hi < 0})
    pr = pd.DataFrame(prim_rows)
    P(f"\nB23 tested-cell depth: {len(pr)} fresh cells tested of "
      f"{len(ANCHORS) * len(WAVES)} in the grid; "
      f"{sum(1 for y in WAVES for a in ANCHORS if len(cells[(a, y)]) < MIN_PAIRS)} below the pair "
      f"floor and NAMED, 1 PEEKED.")
    P(f"DERIVED SUMMARY (declared LOSSY, B31): primary passes {int(pr['pass'].sum())} of {len(pr)} "
      f"fresh cells on both lenses; bootstrap excludes zero in {int(pr['excl0'].sum())} of {len(pr)}.")

    # BH over the full 12-cell family
    allcells = [(a, y) for y in WAVES for a in ANCHORS]
    pv, lbl = [], []
    for a, y in allcells:
        st = stats[(a, y)]
        t = cells[(a, y)]
        if st is None or len(t) < 3:
            pv.append(np.nan)
            lbl.append(f"{a}@{y}")
            continue
        n = len(t)
        rbw = t["r_base_w"].values
        gapw = (t["r_lev_w"] - t["r_shr_w"]).values
        dr = []
        for _ in range(BOOT):
            ix = RNG.integers(0, n, n)
            if np.std(rbw[ix]) == 0 or np.std(gapw[ix]) == 0:
                continue
            dr.append(np.corrcoef(rbw[ix], gapw[ix])[0, 1])
        dr = np.array(dr)
        pv.append(float(min((dr <= 0).mean(), (dr >= 0).mean()) * 2))
        lbl.append(f"{a}@{y}")
    rej, crit = bh(pv, q=0.10)
    P(f"\nB7 -- Benjamini-Hochberg at q=0.10 over the {len(allcells)}-cell family: rejects "
      f"{int(rej.sum())} of {int(np.isfinite(pv).sum())} testable, critical p {crit:.4f}.")
    P("     " + "  ".join(f"{l}{'*' if r else ''}" for l, r in zip(lbl, rej)))

    # ------------------------------------------------ secondary 1 and B33
    P("\n" + "=" * 96)
    P("SECONDARY 1 (continuous): mean d_r over pairs whose LEVEL is aligned/restatement")
    P("  (r_level >= +0.30). REGISTERED SIGN NEGATIVE, bar <= -0.10, both lenses, every fresh cell.")
    P("B33 COMPANIONS (candidate rule 29.7, adopted voluntarily): mean / median / min / max / share.")
    P("=" * 96)
    P(f"\n{'cell':22s} {'n_al':>4s} {'mean_w':>7s} {'med_w':>7s} {'min_w':>7s} {'max_w':>7s} "
      f"{'pass_w':>6s} {'mean_u':>7s} {'med_u':>7s} {'min_u':>7s} {'max_u':>7s} {'pass_u':>6s}  verdict")
    s1 = []
    for a, y in fresh:
        st = stats[(a, y)]
        okw = pd.notna(st["dr_mean_w"]) and st["dr_mean_w"] <= BAR_DR
        oku = pd.notna(st["dr_mean_u"]) and st["dr_mean_u"] <= BAR_DR
        v = "PASS both" if (okw and oku) else (
            "weighted only" if okw else ("unweighted only" if oku else "FAIL both"))
        P(f"{a + '@' + str(y):22s} {st['n_aligned_w']:>4d} {st['dr_mean_w']:>+7.3f} "
          f"{st['dr_med_w']:>+7.3f} {st['dr_min_w']:>+7.3f} {st['dr_max_w']:>+7.3f} "
          f"{st['dr_pass_w']:>6.2f} {st['dr_mean_u']:>+7.3f} {st['dr_med_u']:>+7.3f} "
          f"{st['dr_min_u']:>+7.3f} {st['dr_max_u']:>+7.3f} {st['dr_pass_u']:>6.2f}  {v}")
        s1.append(okw and oku)
    P(f"\nDERIVED SUMMARY (LOSSY): SECONDARY 1 passes {sum(s1)} of {len(s1)} fresh cells on both lenses.")

    # ------------------------------------------------ secondary 2: anchor spread
    P("\n" + "=" * 96)
    P("SECONDARY 2 (anchor invariance): max-minus-min rho_mech across the three anchors, per wave.")
    P("  Registered bar: spread <= 0.35 in each wave holding >= %d pairs." % MIN_PAIRS)
    P("=" * 96)
    P(f"\n{'wave':6s} {'pairs':>5s} " + " ".join(f"{a:>14s}" for a in ANCHORS) +
      f" {'spread_w':>9s} {'spread_u':>9s}  verdict")
    s2 = []
    for y in WAVES:
        npairs = len(cells[(ANCHORS[0], y)])
        vals_w = [stats[(a, y)]["rho_mech_w"] if stats[(a, y)] else np.nan for a in ANCHORS]
        vals_u = [stats[(a, y)]["rho_mech_u"] if stats[(a, y)] else np.nan for a in ANCHORS]
        if npairs < MIN_PAIRS or any(pd.isna(v) for v in vals_w):
            P(f"{y:<6d} {npairs:>5d} " + " ".join(f"{'--':>14s}" for _ in ANCHORS) +
              f" {'--':>9s} {'--':>9s}  below floor -- NOT TESTABLE")
            continue
        sw = max(vals_w) - min(vals_w)
        su = max(vals_u) - min(vals_u)
        ok = sw <= BAR_ANCHOR_SPREAD and su <= BAR_ANCHOR_SPREAD
        s2.append(ok)
        P(f"{y:<6d} {npairs:>5d} " + " ".join(f"{v:>+14.3f}" for v in vals_w) +
          f" {sw:>9.3f} {su:>9.3f}  {'PASS' if ok else 'FAIL'}")

    # ------------------------------------- E72 comparability: class crossings
    P("\n" + "=" * 96)
    P("E72's OWN (superseded) CLASS-CROSSING STATISTIC, recomputed on each cell for comparability.")
    P("Reported under B31 as the declared LOSSY summary of the continuous primary; earns nothing.")
    P("=" * 96)

    def klass(r):
        if abs(r) >= 0.80:
            return 4
        if r >= 0.30:
            return 3
        if r <= -0.30:
            return 1
        return 2

    P(f"\n{'cell':22s} {'eligible':>8s} {'moved DOWN':>11s} {'share':>7s}   (E72 read 35.9% at g20_any@2024)")
    for y in WAVES:
        for a in ANCHORS:
            t = cells[(a, y)]
            if len(t) < MIN_PAIRS and (a, y) != PEEKED_CELL:
                continue
            el = t[t["r_lev_w"].map(klass) >= 3]
            if not len(el):
                continue
            down = (el["r_shr_w"].map(klass) < el["r_lev_w"].map(klass)).mean()
            tag = "  <- PEEKED" if (a, y) == PEEKED_CELL else ""
            P(f"{a + '@' + str(y):22s} {len(el):>8d} {int(down * len(el)):>11d} {down:>7.3f}{tag}")

    # -------------------------------------------- headline pair, B6/B10/B12
    P("\n" + "=" * 96)
    P("B6 / B10 / B12 -- the single largest-|d_r| pair in the largest fresh cell, on ECONOMIES.")
    P("=" * 96)
    big = max(fresh, key=lambda c: len(cells[c]))
    t = cells[big]
    row = t.loc[t["d_r_w"].abs().idxmax()]
    a, y = big
    lv = row["pair"]
    sc = lv + "_s"
    sub = d[d.year == y][[sc, lv, a, "pop_adult", "countrynewwb"]].dropna()
    sub = sub[sub[sc] > 0]
    base = sub[lv] / sub[sc]
    m = np.isfinite(base) & (base > 0) & (base <= 1.2)
    sub, base = sub[m], base[m]
    w = sub["pop_adult"]
    r_full = wcorr(sub[sc], sub[a], w)
    idx = np.arange(len(sub))
    bd = []
    for _ in range(BOOT):
        ix = RNG.choice(idx, len(idx), replace=True)
        bd.append(wcorr(sub[sc].iloc[ix], sub[a].iloc[ix], w.iloc[ix]))
    bd = np.array([v for v in bd if pd.notna(v)])
    lo, hi = np.percentile(bd, [2.5, 97.5])
    loo = []
    for c in sub["countrynewwb"]:
        k = sub["countrynewwb"] != c
        loo.append((wcorr(sub[sc][k], sub[a][k], w[k]) - r_full, c))
    loo.sort(key=lambda z: -abs(z[0]))
    P(f"\nCell {a}@{y}; headline pair `{lv}` (largest |d_r_w| = {row['d_r_w']:+.3f}).")
    P(f"  r_level_w {row['r_lev_w']:+.3f} -> r_share_w {row['r_shr_w']:+.3f}; "
      f"base~anchor r_w {row['r_base_w']:+.3f}")
    P(f"  economies n = {sub['countrynewwb'].nunique()}, Kish neff = {kish(w):.1f} "
      f"(pan_dev parent frame neff in {y} = "
      f"{kish(d[d.year == y].groupby('countrynewwb')['pop_adult'].max()):.1f}) -- B25")
    P(f"  2,000-draw ECONOMY bootstrap on r(share, anchor): [{lo:+.3f}, {hi:+.3f}]")
    P(f"  B12 largest single leave-one-out: {loo[0][1]} {loo[0][0]:+.3f}")
    P("  B10: no significance language attaches to the nominal economy count anywhere in this file.")

    # ------------------------------------------------------------- B16 path
    P("\n" + "=" * 96)
    P("B16 -- the WAVE PATH of each cell statistic (no long difference is claimed; printed anyway)")
    P("=" * 96)
    for a in ANCHORS:
        row_w = " ".join(
            (f"{stats[(a, y)]['rho_mech_w']:+.3f}" if stats[(a, y)] and
             len(cells[(a, y)]) >= MIN_PAIRS else "  --  ") for y in WAVES)
        row_d = " ".join(
            (f"{stats[(a, y)]['dr_mean_w']:+.3f}" if stats[(a, y)] and
             len(cells[(a, y)]) >= MIN_PAIRS else "  --  ") for y in WAVES)
        P(f"  {a:16s} rho_mech_w  2014/2017/2021/2024 = {row_w}")
        P(f"  {'':16s} mean d_r_w  2014/2017/2021/2024 = {row_d}")

    # ------------------------------------------------------------- verdict
    P("\n" + "=" * 96)
    P("REGISTERED KEEP CONDITIONS")
    P("=" * 96)
    c1 = bool(pr["pass"].all()) and len(pr) > 0
    c2 = all(s1) and len(s1) > 0
    c3 = bool(pr["excl0"].all())
    c4 = all(s2) and len(s2) > 0
    P(f"  1. rho_mech >= +0.30 on BOTH lenses in EVERY fresh cell ......... {'PASS' if c1 else 'FAIL'}"
      f"  ({int(pr['pass'].sum())}/{len(pr)})")
    P(f"  2. SECONDARY 1 mean d_r <= -0.10 both lenses, every fresh cell .. {'PASS' if c2 else 'FAIL'}"
      f"  ({sum(s1)}/{len(s1)})")
    P(f"  3. pair bootstrap excludes zero in every fresh cell ............. {'PASS' if c3 else 'FAIL'}"
      f"  ({int(pr['excl0'].sum())}/{len(pr)})")
    P(f"  4. SECONDARY 2 anchor spread <= 0.35 in every testable wave ..... {'PASS' if c4 else 'FAIL'}"
      f"  ({sum(s2)}/{len(s2)})")
    P(f"\n  VERDICT: {'KEEP' if (c1 and c2 and c3 and c4) else 'DISCARD'} as registered.")
    P("\n  B22: every number above measures CROSS-ECONOMY variation within a single year.")
    P("  No within-country or temporal reading is admissible.")

    txt = "\n".join(out)
    print(txt)
    with open("e75_run.txt", "w") as fh:
        fh.write(txt + "\n")
    rows = []
    for y in WAVES:
        for a in ANCHORS:
            t = cells[(a, y)].copy()
            t["anchor"] = a
            t["wave"] = y
            rows.append(t)
    pd.concat(rows).to_csv("e75_pairs.csv", index=False)


if __name__ == "__main__":
    main()
