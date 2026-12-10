"""E76 — agenda item 27.4, and the promotion E64 rejected.

Was E64's all-waves rejection of the counter-moving family a DENOMINATOR
artifact? E64 ran on the published all-adult LEVEL; every item in the family is
a MODE WITHIN a receipt or behaviour, and in 2024 each reads substantially
stronger on its own conditioning base. Nobody has computed the conditional
reading in any earlier wave.

Subject parent E64; position 3 of 3 on the E64 chain -- CAPS it.
Everything below is fixed by the 2026-09-14 pre-registration in RESEARCH_LOG.md.
"""
import numpy as np
import pandas as pd

import harness

RNG = np.random.default_rng(20260914)

ANCHOR = "g20_any"
BAR = -0.30
BOOT = 2000
MIN_BASE = 0.02          # registered: economies with base < 2pp dropped as unstable

# Family (B32): the item/base pairs the LEDGER has declared, with the declaring experiment.
PRIMARY = [
    ("fin34c",        "fin32",           "E47 keep; base declared 2026-08-26",
     [2014, 2017, 2021, 2024], -0.605, -0.696),
    ("fin22d",        "borrow_any_t_d",  "E57 keep; base declared in E57",
     [2014, 2017, 2021, 2024], -0.582, -0.534),
    ("fin32_n33_34c", "fin32_n33",       "E61 keep; base declared in advance in E61",
     [2014, 2017, 2021, 2024], -0.776, -0.735),
]
SECONDARY = [
    ("fing2p_cash",   "fing2p",          "E62 discard (independent on the level)",
     [2017, 2021, 2024], -0.408, -0.481),
]
CONTROLS = [   # registered SIGN POSITIVE -- the falsification leg
    ("fin34a",        "fin32",           [2014, 2017, 2021, 2024]),
    ("fin34b",        "fin32",           [2014, 2017, 2021, 2024]),
    ("fin22a",        "borrow_any_t_d",  [2014, 2017, 2021, 2024]),
    ("fin32_n33_34a", "fin32_n33",       [2014, 2017, 2021, 2024]),
    ("fing2p_acc",    "fing2p",          [2017, 2021, 2024]),
]
EXCLUDED = [
    ("fin31d", "base NOT IDENTIFIED -- the only candidate in the repo is the anchor g20_any "
               "itself (2026-08-26 ruling); the published fin31d_s is a DIFFERENT item "
               "(HARNESS_V2_NOTES item 10), not this concept conditionalised"),
    ("fin43c", "no base identified -- containment against the only candidate fin43a is computed "
               "below and fails"),
]


def wcorr(x, y, w):
    m = pd.notna(x) & pd.notna(y) & pd.notna(w)
    x, y, w = x[m], y[m], w[m]
    if len(x) < 10:
        return np.nan
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    sx = np.sqrt(np.average((x - mx) ** 2, weights=w))
    sy = np.sqrt(np.average((y - my) ** 2, weights=w))
    return np.nan if sx == 0 or sy == 0 else float(cov / (sx * sy))


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    x, y = x[m], y[m]
    if len(x) < 10 or x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def kish(w):
    w = np.asarray(w, dtype=float)
    w = w[np.isfinite(w) & (w > 0)]
    return np.nan if len(w) == 0 else float(w.sum() ** 2 / (w ** 2).sum())


def bh(pvals, q=0.10):
    p = np.asarray(pvals, dtype=float)
    idx = np.where(np.isfinite(p))[0]
    if not len(idx):
        return np.zeros(len(p), dtype=bool), np.nan
    order = idx[np.argsort(p[idx])]
    m, crit, k = len(order), 0.0, 0
    for i, j in enumerate(order, start=1):
        if p[j] <= q * i / m:
            crit, k = q * i / m, i
    rej = np.zeros(len(p), dtype=bool)
    if k:
        rej[order[:k]] = True
    return rej, crit


def klass(r):
    if pd.isna(r):
        return "na"
    if abs(r) >= 0.80:
        return "restatement"
    if r >= 0.30:
        return "aligned"
    if r <= -0.30:
        return "counter-moving"
    return "independent"


def ascent_depth(c, a, w, bar, weighted, cap=10):
    """How many single-economy removals are needed to reach `bar` (greedy)."""
    c, a, w = c.copy(), a.copy(), w.copy()
    names = []
    for step in range(1, cap + 1):
        best, bestc = None, None
        for i in c.index:
            k = c.index != i
            r = (wcorr(c[k], a[k], w[k]) if weighted else ucorr(c[k], a[k]))
            if pd.isna(r):
                continue
            if best is None or r < best:
                best, bestc = r, i
        if bestc is None:
            return None, names
        names.append(bestc)
        c, a, w = c.drop(bestc), a.drop(bestc), w.drop(bestc)
        if best <= bar:
            return step, names
    return None, names


def main():
    f = harness.Findex()
    d = f.pan_dev
    out = []
    P = out.append

    P("=" * 100)
    P("E76 -- was E64's all-waves rejection of the counter-moving family a DENOMINATOR artifact?")
    P("agenda item 27.4. Subject parent E64, position 3 of 3 (CAPS the E64 chain).")
    P("=" * 100)

    P(f"\nG3: anchor `{ANCHOR}` -> {harness.Findex.gate_variant('digital_payment', ANCHOR)}")
    P("    every family member is a narrow variant of no registered concept (declared).")

    # -------------------------------------------- exclusions, reason COMPUTED
    P("\n" + "=" * 100)
    P("NAMED AND EXCLUDED, with the reason COMPUTED rather than assumed (B30 clause 2, B29)")
    P("=" * 100)
    for col, why in EXCLUDED:
        P(f"  {col:16s} {why}")
    P("\n  fin43c containment against its only candidate base fin43a, share of economies with "
      "item <= base:")
    for y in [2014, 2017, 2021, 2024]:
        s = d[d.year == y][["fin43c", "fin43a"]].dropna()
        P(f"    {y}: n={len(s):3d}  within = {float((s.fin43c <= s.fin43a + 1e-9).mean()):.3f}")
    P("  -> fin43a is NOT fin43c's base. Recorded so the hunt is not repeated (item 29.8 precedent).")

    P("\n  CONTAINMENT of every INCLUDED pair, verified before any correlation was computed:")
    for it, b, _, yrs, *_ in PRIMARY + SECONDARY:
        fr = []
        for y in yrs:
            s = d[d.year == y][[it, b]].dropna()
            fr.append(f"{y}:{float((s[it] <= s[b] + 1e-9).mean()):.3f}")
        P(f"    {it:16s} <= {b:16s}  {' '.join(fr)}")
    for it, b, yrs in CONTROLS:
        fr = []
        for y in yrs:
            s = d[d.year == y][[it, b]].dropna()
            fr.append(f"{y}:{float((s[it] <= s[b] + 1e-9).mean()):.3f}")
        P(f"    {it:16s} <= {b:16s}  {' '.join(fr)}   (control)")

    # ------------------------------------------------------ B20 fixed sets
    def fixed_set(it, b, yrs):
        sets = []
        for y in yrs:
            s = d[d.year == y][["countrynewwb", it, b, ANCHOR]].dropna()
            s = s[s[b] >= MIN_BASE]
            sets.append(set(s["countrynewwb"]))
        return set.intersection(*sets)

    def cell(it, b, y, keep):
        s = d[(d.year == y) & (d["countrynewwb"].isin(keep))][
            ["countrynewwb", it, b, ANCHOR, "pop_adult"]].dropna()
        s = s.set_index("countrynewwb")
        c = s[it] / s[b]
        return c, s[ANCHOR], s["pop_adult"], s

    P("\n" + "=" * 100)
    P("B20 -- fixed common set per pair (present in ALL of that pair's waves, base >= %.2f)"
      % MIN_BASE)
    P("=" * 100)
    keeps = {}
    for it, b, _, yrs, *_ in PRIMARY + SECONDARY:
        k = fixed_set(it, b, yrs)
        keeps[it] = k
        anchor24 = set(d[(d.year == 2024)][["countrynewwb", it, b, ANCHOR]].dropna()["countrynewwb"])
        drop = anchor24 - k
        pop = d[d.year == 2024].set_index("countrynewwb")["pop_adult"]
        tot = pop.reindex(list(anchor24)).sum()
        dp = pop.reindex(list(drop)).sum() / tot if tot else 0.0
        big = sorted(drop, key=lambda c: -(pop.get(c, 0) or 0))[:3]
        # per-cell drop reason (B30 clause 2)
        reasons = []
        for y in yrs:
            s = d[d.year == y][["countrynewwb", it, b, ANCHOR]]
            nn = s.dropna()
            n_null = len(s["countrynewwb"].unique()) - nn["countrynewwb"].nunique()
            n_base = int((nn[b] < MIN_BASE).sum())
            reasons.append(f"{y}: null {n_null}, base<{MIN_BASE} {n_base}")
        P(f"  {it:16s} fixed set n={len(k):3d}; {len(drop)} dropped from the 2024 set "
          f"({dp * 100:.1f}% of its 2024 population; largest: {', '.join(big) if big else 'none'})")
        P(f"  {'':16s} per-wave drop reasons -- {' | '.join(reasons)}")
    for it, b, yrs in CONTROLS:
        keeps[it] = fixed_set(it, b, yrs)

    # ------------------------------------------------------------- B16 path
    P("\n" + "=" * 100)
    P("B16 -- level paths on the fixed set (pop-weighted pp): item, base, conditional rate, anchor")
    P("=" * 100)
    for it, b, _, yrs, *_ in PRIMARY + SECONDARY:
        k = keeps[it]
        li, lb, lc = [], [], []
        for y in yrs:
            c, a, w, s = cell(it, b, y, k)
            li.append(np.average(s[it], weights=w) * 100)
            lb.append(np.average(s[b], weights=w) * 100)
            lc.append(np.average(c, weights=w) * 100)
        mono = "MONOTONE" if (all(np.diff(lc) > 0) or all(np.diff(lc) < 0)) else "NON-MONOTONE"
        P(f"  {it:16s} item {' -> '.join(f'{v:5.1f}' for v in li)}")
        P(f"  {'':16s} base {' -> '.join(f'{v:5.1f}' for v in lb)}")
        P(f"  {'':16s} c=i/b {' -> '.join(f'{v:5.1f}' for v in lc)}   [{mono}]")
    k = keeps["fin34c"]
    la = [np.average(d[(d.year == y) & d["countrynewwb"].isin(k)][ANCHOR].dropna(),
                     weights=d[(d.year == y) & d["countrynewwb"].isin(k)].dropna(
                         subset=[ANCHOR])["pop_adult"]) * 100 for y in [2014, 2017, 2021, 2024]]
    P(f"  {ANCHOR:16s} anchor {' -> '.join(f'{v:5.1f}' for v in la)}  (on fin34c's fixed set)")

    # ------------------------------------------------------------- primary
    P("\n" + "=" * 100)
    P("PRIMARY -- the CONDITIONAL reading r(item/base, g20_any). REGISTERED SIGN NEGATIVE,")
    P("bar <= -0.30 on BOTH lenses, in EVERY wave (all-cells rule, B14's admissible form).")
    P("The NINE FRESH cells (3 items x 2014/2017/2021) decide the verdict; 2024 was declared a")
    P("KNOWN PASS before the run and decides nothing (B26 + the peek rule).")
    P("=" * 100)
    P(f"\n{'item':16s} {'wave':5s} {'n':>3s} {'neff':>5s} {'r_w':>7s} {'r_u':>7s} "
      f"{'boot_w 95%':>20s} {'p_b':>6s} {'G6':>7s} {'E4':>5s} {'LOO (named)':>26s}  status")
    rows, pvals = [], []
    for it, b, prov, yrs, pk_w, pk_u in PRIMARY + SECONDARY:
        arm = "PRIMARY" if (it, b) in [(p[0], p[1]) for p in PRIMARY] else "SECONDARY"
        k = keeps[it]
        for y in yrs:
            c, a, w, s = cell(it, b, y, k)
            rw, ru = wcorr(c, a, w), ucorr(c, a)
            bd = []
            ix = np.arange(len(c))
            for _ in range(BOOT):
                j = RNG.choice(ix, len(ix), replace=True)
                v = wcorr(c.iloc[j], a.iloc[j], w.iloc[j])
                if pd.notna(v):
                    bd.append(v)
            bd = np.array(bd)
            lo, hi = np.percentile(bd, [2.5, 97.5])
            p_b = float(min((bd <= 0).mean(), (bd >= 0).mean()) * 2)
            dropn = w.sort_values(ascending=False).index[:5]
            kk = ~c.index.isin(dropn)
            g6 = wcorr(c[kk], a[kk], w[kk])
            e4 = abs(g6) / abs(rw) if rw else np.nan
            loo = sorted(((wcorr(c[c.index != i], a[a.index != i], w[w.index != i]) - rw, i)
                          for i in c.index), key=lambda z: -abs(z[0]))[0]
            fresh = (y != 2024)
            ok = (rw <= BAR) and (ru <= BAR)
            tag = ("FRESH " if fresh else "peeked") + (" PASS" if ok else " FAIL")
            if arm == "SECONDARY":
                tag = "sec " + tag
            P(f"{it:16s} {y:<5d} {len(c):>3d} {kish(w):>5.1f} {rw:>+7.3f} {ru:>+7.3f} "
              f"[{lo:>+7.3f},{hi:>+7.3f}] {p_b:>6.3f} {g6:>+7.3f} {e4:>5.2f} "
              f"{loo[1][:18] + ' ' + format(loo[0], '+.3f'):>26s}  {tag}")
            rows.append({"arm": arm, "item": it, "wave": y, "n": len(c), "r_w": rw, "r_u": ru,
                         "lo": lo, "hi": hi, "p_boot": p_b, "g6": g6, "e4": e4,
                         "fresh": fresh, "pass": ok, "excl0": hi < 0 or lo > 0,
                         "class_w": klass(rw), "class_u": klass(ru)})
            pvals.append(p_b)
        P(f"{'':16s} peeked 2024 reading declared BEFORE the run: r_w {pk_w:+.3f} / r_u {pk_u:+.3f}"
          f"   [{prov}]")
    R = pd.DataFrame(rows)

    # --------------------------------------------------------- E64 contrast
    P("\n" + "=" * 100)
    P("THE CONTRAST -- E64's published ALL-ADULT LEVEL reading, recomputed here on the SAME")
    P("conditional fixed set so the two denominators are compared like for like.")
    P("=" * 100)
    P(f"\n{'item':16s} {'wave':5s} {'r_w LEVEL':>10s} {'r_u LEVEL':>10s} {'r_w COND':>9s} "
      f"{'r_u COND':>9s} {'d_w':>7s} {'d_u':>7s}  base~anchor r_w")
    lev_rows = []
    for it, b, _, yrs, *_ in PRIMARY + SECONDARY:
        k = keeps[it]
        for y in yrs:
            c, a, w, s = cell(it, b, y, k)
            lw, lu = wcorr(s[it], a, w), ucorr(s[it], a)
            cw = float(R[(R["item"] == it) & (R["wave"] == y)].r_w.iloc[0])
            cu = float(R[(R["item"] == it) & (R["wave"] == y)].r_u.iloc[0])
            bw = wcorr(s[b], a, w)
            P(f"{it:16s} {y:<5d} {lw:>+10.3f} {lu:>+10.3f} {cw:>+9.3f} {cu:>+9.3f} "
              f"{cw - lw:>+7.3f} {cu - lu:>+7.3f}  {bw:>+.3f}")
            lev_rows.append({"item": it, "wave": y, "r_lev_w": lw, "r_lev_u": lu,
                             "r_cond_w": cw, "r_cond_u": cu, "r_base_w": bw})
    L = pd.DataFrame(lev_rows)
    Lp = L[L["item"].isin([p[0] for p in PRIMARY])]
    P(f"\n  Over the 12 PRIMARY cells: the conditional reading is MORE negative than the level in "
      f"{int((Lp.r_cond_w < Lp.r_lev_w).sum())} of {len(Lp)} weighted and "
      f"{int((Lp.r_cond_u < Lp.r_lev_u).sum())} of {len(Lp)} unweighted; "
      f"mean shift {float((Lp.r_cond_w - Lp.r_lev_w).mean()):+.3f} / "
      f"{float((Lp.r_cond_u - Lp.r_lev_u).mean()):+.3f}.")
    P(f"  Level cells clearing the -0.30 bar on both lenses: "
      f"{int(((Lp.r_lev_w <= BAR) & (Lp.r_lev_u <= BAR)).sum())} of {len(Lp)} "
      f"(E64's own count was 5 of 12 on its own fixed set). "
      f"Conditional cells clearing it: {int(((Lp.r_cond_w <= BAR) & (Lp.r_cond_u <= BAR)).sum())} "
      f"of {len(Lp)}.")

    # ------------------------------------------------- controls (falsification)
    P("\n" + "=" * 100)
    P("REGISTERED ALIGNED CONTROLS (sign POSITIVE) -- the falsification leg. If these also move")
    P("toward the counter-moving band on the conditional denominator, the division is")
    P("MANUFACTURING the sign and the primary is void.")
    P("=" * 100)
    P(f"\n{'control':16s} {'wave':5s} {'r_w LEVEL':>10s} {'r_w COND':>9s} {'r_u COND':>9s}  class (cond, weighted)")
    ctrl_bad = 0
    ctrl_n = 0
    for it, b, yrs in CONTROLS:
        k = keeps[it]
        for y in yrs:
            c, a, w, s = cell(it, b, y, k)
            lw = wcorr(s[it], a, w)
            cw, cu = wcorr(c, a, w), ucorr(c, a)
            kl = klass(cw)
            ctrl_n += 1
            if cw <= BAR and cu <= BAR:
                ctrl_bad += 1
            P(f"{it:16s} {y:<5d} {lw:>+10.3f} {cw:>+9.3f} {cu:>+9.3f}  {kl}")
    P(f"\n  Controls entering the counter-moving band on BOTH lenses: {ctrl_bad} of {ctrl_n}. "
      f"{'FALSIFICATION LEG FIRES -- primary void.' if ctrl_bad else 'Falsification leg clean.'}")

    # ----------------------------------------------------------------- BH
    rej, crit = bh(pvals, q=0.10)
    P(f"\nB7 -- Benjamini-Hochberg at q=0.10 over the {len(pvals)}-cell family: rejects "
      f"{int(rej.sum())} of {len(pvals)}, critical p {crit:.4f}.")

    # ------------------------------------------------- B21 ascent, lens splits
    split = R[(R.arm == "PRIMARY") & (((R.r_w <= BAR) & (R.r_u > BAR)) |
                                      ((R.r_w > BAR) & (R.r_u <= BAR)))]
    P("\n" + "=" * 100)
    P("B21 -- ascent depth wherever the two lenses straddle the bar")
    P("=" * 100)
    if not len(split):
        P("  No PRIMARY cell has the lenses straddling the -0.30 bar.")
    for _, r in split.iterrows():
        it = r["item"]
        b = [p[1] for p in PRIMARY + SECONDARY if p[0] == it][0]
        c, a, w, s = cell(it, b, int(r["wave"]), keeps[it])
        weighted = r["r_u"] <= BAR          # the failing lens is the weighted one
        dep, names = ascent_depth(c, a, w, BAR, weighted)
        P(f"  {it} @ {int(r['wave'])}: failing lens = {'weighted' if weighted else 'unweighted'}; "
          f"ascent depth {dep if dep else '>10'}; economies {', '.join(names[:4])}")

    # ------------------------------------------------------------- verdict
    F = R[(R.arm == "PRIMARY") & (R.fresh)]
    P("\n" + "=" * 100)
    P("REGISTERED KEEP CONDITIONS")
    P("=" * 100)
    c1 = bool(F["pass"].all())
    c2 = ctrl_bad == 0
    c3 = bool(F["excl0"].all())
    c4 = bool((F["e4"] >= 0.5).all()) and bool((np.sign(F["g6"]) == np.sign(F["r_w"])).all())
    P(f"  1. all NINE fresh cells at r <= -0.30 on BOTH lenses ........... "
      f"{'PASS' if c1 else 'FAIL'}  ({int(F['pass'].sum())}/{len(F)})")
    P(f"  2. aligned controls stay out of the counter-moving band ........ "
      f"{'PASS' if c2 else 'FAIL'}  ({ctrl_n - ctrl_bad}/{ctrl_n})")
    P(f"  3. economy bootstrap excludes zero in every fresh cell ......... "
      f"{'PASS' if c3 else 'FAIL'}  ({int(F['excl0'].sum())}/{len(F)})")
    P(f"  4. G6 sign retained AND E4 retention >= 0.5 in every fresh cell  "
      f"{'PASS' if c4 else 'FAIL'}")
    P(f"\n  B23 tested-cell depth: {len(F)} fresh PRIMARY cells of {len(F)} registered; "
      f"{len(R[(R.arm == 'PRIMARY') & (~R.fresh)])} peeked 2024 cells reported and deciding nothing; "
      f"{len(R[R.arm == 'SECONDARY'])} SECONDARY cells reported separately.")
    per_item = {it: int(F[F["item"] == it]["pass"].sum()) for it in [p[0] for p in PRIMARY]}
    P(f"  DERIVED SUMMARY (declared LOSSY, B31): {int(F['pass'].sum())} of 9 fresh cells pass; "
      f"per item -- " + ", ".join(
          f"{it} {int(per_item[it])}/3" for it in [p[0] for p in PRIMARY]))
    P(f"\n  VERDICT: {'KEEP' if (c1 and c2 and c3 and c4) else 'DISCARD'} as registered.")
    P("\n  B22: cross-economy variation in four SEPARATE years. Not a delta design, not a")
    P("  trajectory; no trend language is admissible.")
    P("  Item 29.4 (from U40): every denominator here is a PUBLISHED-AGGREGATE denominator.")
    P("  `fin32` is known NOT to be `fin34c`'s asked set (U40 leak_in 0.5934). Nothing in this")
    P("  file is a statement about who was asked.")

    txt = "\n".join(out)
    print(txt)
    with open("e76_run.txt", "w") as fh:
        fh.write(txt + "\n")
    R.to_csv("e76_cells.csv", index=False)
    L.to_csv("e76_level_vs_cond.csv", index=False)


if __name__ == "__main__":
    main()
