"""E70x / E70 (pre-registered 2026-09-09) — the thin `fin25` emergency-fund detail module.

B2 THIN CELL, thinness statistic named: `fin25` is 2 of 14 country columns used (14.3%), the
thinnest interpretable module in the country file. Passed over by E63x on 2026-08-31 for reporting
in two waves only — a reason to defer a delta design, not a 2024 cross-section screen.

E70x  EXPLORATORY (peek rule): mapping pass. Weighted developing-panel level by wave, economy counts,
      the B20 balance of the one available transition, and the module's ARITHMETIC STRUCTURE (which
      columns sum to which), so the internal partition is identified without a questionnaire.
      Computes NO anchor correlation of any kind.

E70   REGISTERED PRIMARY: the four-way orientation screen on the eligible `fin25` family against
      `g20_any`, 2024 developing-panel cross-section, B20 fixed common set.
          restatement |r|>=0.80 | aligned +0.30<=r<0.80 | counter-moving r<=-0.30 | independent |r|<0.30
          both lenses must agree, else `mixed-lens`.
      OBJECT MEASURED (B22): CROSS-ECONOMY variation in one year.
      REGISTERED SIGN (B15): NEGATIVE on `fin25e3lm` (the slowest time-to-raise bucket, the only item
      that can produce the keep); POSITIVE on `fin25e3w` (the fastest); NONE on anything else.
      KEEP: counter-moving on both lenses AND on the LOG-ODDS TWIN (registered tightening under
      B13's extension; a pp/twin sign disagreement kills the keep), G6 sign + E4 retention >=0.5,
      2,000-draw bootstrap interval excluding zero, and BH at q=0.10 over the module's own family.
      REGISTERED ALTERNATIVE: the counter-moving family does not generalise past transaction and
      liability items.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

ANCHOR = "g20_any"
ANCHOR2 = "account_t_d"
PREFIX = "fin25"
MIN_ECON_2024 = 60
NDRAW = 2000
Q = 0.10
BAR = 0.30
E4_RETENTION = 0.5
CLAMP = 0.0005                      # log-odds continuity clamp, declared: 0.05pp
RNG = np.random.default_rng(20260909)

PREDICTED_NEGATIVE = ["fin25e3lm"]
PREDICTED_POSITIVE = ["fin25e3w"]


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def logit(pp):
    """pp is in percentage points; returns log-odds with a declared continuity clamp."""
    p = np.clip(pp / 100.0, CLAMP, 1 - CLAMP)
    return np.log(p / (1 - p))


def classify(rw, ru):
    def one(r):
        if pd.isna(r):
            return "na"
        if abs(r) >= 0.80:
            return "restatement"
        if r >= BAR:
            return "aligned"
        if r <= -BAR:
            return "counter-moving"
        return "independent"
    a, b = one(rw), one(ru)
    return a if a == b else "mixed-lens(%s/%s)" % (a, b)


def boot(x, y, w, ndraw=NDRAW):
    m = pd.notna(x) & pd.notna(y) & pd.notna(w)
    xx, yy, ww = x[m].to_numpy(), y[m].to_numpy(), w[m].to_numpy()
    n = len(xx)
    out = []
    for _ in range(ndraw):
        idx = RNG.integers(0, n, n)
        xs, ys, ws = xx[idx], yy[idx], ww[idx]
        if np.average(ws) <= 0:
            continue
        mx, my = np.average(xs, weights=ws), np.average(ys, weights=ws)
        sx = np.sqrt(np.average((xs - mx) ** 2, weights=ws))
        sy = np.sqrt(np.average((ys - my) ** 2, weights=ws))
        if sx <= 0 or sy <= 0:
            continue
        out.append(np.average((xs - mx) * (ys - my), weights=ws) / (sx * sy))
    out = np.array(out)
    lo, hi = np.percentile(out, [2.5, 97.5])
    p = 2 * min((out <= 0).mean(), (out >= 0).mean())
    return float(lo), float(hi), float(min(p, 1.0))


def loo_named(x, y, w):
    r0 = wcorr(x, y, w)
    best_name, best_d = None, 0.0
    for e in x.dropna().index:
        keep = [i for i in x.index if i != e]
        r1 = wcorr(x.reindex(keep), y.reindex(keep), w.reindex(keep))
        if pd.notna(r1) and abs(r1 - r0) > abs(best_d):
            best_name, best_d = e, r1 - r0
    return best_name, best_d


def ascent_depth(x, y, w, bar=BAR, maxd=6):
    idx = list(x.dropna().index)
    cur = list(idx)
    for d in range(maxd + 1):
        r = ucorr(x.reindex(cur), y.reindex(cur))
        if pd.notna(r) and abs(r) >= bar:
            return d, [e for e in idx if e not in cur]
        best, best_r = None, -np.inf
        for e in cur:
            trial = [c for c in cur if c != e]
            rr = ucorr(x.reindex(trial), y.reindex(trial))
            if pd.notna(rr) and abs(rr) > best_r:
                best, best_r = e, abs(rr)
        if best is None:
            break
        cur.remove(best)
    return None, []


def bh(pvals, q=Q):
    order = np.argsort(pvals)
    m = len(pvals)
    rejected, kmax = set(), -1
    for rank, i in enumerate(order, start=1):
        if pvals[i] <= q * rank / m:
            kmax = rank
    if kmax > 0:
        rejected = set(order[:kmax])
    return rejected, [(i, pvals[i], q * (list(order).index(i) + 1) / m) for i in order]


def screen(dd, w, fx, family, anchor, tag, twin=False):
    a = dd[anchor] * 100
    if twin:
        a = pd.Series(logit(a.to_numpy()), index=a.index)
    rows, pv = [], []
    for c in family:
        x = dd[c] * 100
        if twin:
            x = pd.Series(logit(x.to_numpy()), index=x.index)
        rw, ru = wcorr(x, a, w), ucorr(x, a)
        g6 = fx.gate_jackknife(x, a, w)
        lo, hi, p = boot(x, a, w)
        nm, delta = loo_named(x, a, w)
        rows.append(dict(col=c, rw=rw, ru=ru, cls=classify(rw, ru), g6=g6["r_droptop"],
                         lo=lo, hi=hi, p=p, loo="%s %+.3f" % (nm, delta)))
        pv.append(p)
    rej, table = bh(np.array(pv))
    rejected_cols = {rows[i]["col"] for i in rej}

    print("\n" + "=" * 118)
    print("E70 — four-way orientation screen | %s" % tag)
    print("=" * 118)
    print("%-16s %8s %8s  %-30s %10s  %-19s %8s"
          % ("item", "r_w", "r_u", "class", "G6 droptop", "boot [2.5,97.5]", "p_boot"))
    for r in rows:
        print("%-16s %+8.3f %+8.3f  %-30s %+10.3f  [%+.3f,%+.3f] %8.4f"
              % (r["col"], r["rw"], r["ru"], r["cls"], r["g6"], r["lo"], r["hi"], r["p"]))
        print("%-16s     largest LOO (B12): %s" % ("", r["loo"]))
    print("\nBH at q=%.2f over this module's own %d-test family: rejects %d of %d -> %s"
          % (Q, len(pv), len(rej), len(pv), ", ".join(sorted(rejected_cols)) or "none"))
    for i, p, crit in table:
        print("   %-16s p_boot %.4f  vs critical %.4f  %s"
              % (rows[i]["col"], p, crit, "REJECT" if i in rej else "-"))

    mixed = [r for r in rows if r["cls"].startswith("mixed-lens")]
    if mixed:
        print("\nB21 — ascent depth (fewest greedy removals lifting |r_u| over %.2f), lens-split:" % BAR)
        for r in mixed:
            x = dd[r["col"]] * 100
            if twin:
                x = pd.Series(logit(x.to_numpy()), index=x.index)
            d, names = ascent_depth(x, a, w)
            top5 = list(w.sort_values(ascending=False).head(5).index)
            print("   %-16s ascent depth %s  %s | G6 fragility view: droptop5 %+.3f (%s, ...)"
                  % (r["col"], "%d" % d if d is not None else ">6",
                     ", ".join(names) if names else "-", r["g6"], ", ".join(top5[:2])))
    return rows, rejected_cols


def main():
    fx = Findex()
    dev = fx.pan_dev
    cols = sorted([c for c in dev.columns if c.startswith(PREFIX)])

    # ------------------------------------------------------------------ E70x exploratory mapping
    print("=" * 118)
    print("E70x — EXPLORATORY mapping pass: the thin `fin25` emergency-fund detail module (dev panel)")
    print("=" * 118)
    print("%-22s %s" % ("column", "  ".join("%13s" % y for y in YEARS)))
    cover, lev = {}, {}
    for c in cols:
        s = fx.series(dev, c, YEARS)
        lev[c] = s
        counts = {y: int(dev[(dev["year"] == y) & dev[c].notna()]["countrynewwb"].nunique())
                  for y in YEARS}
        cover[c] = counts
        cells = ["%6s/%3d" % ("%.1f" % s[y] if y in s.index else "--", counts[y]) for y in YEARS]
        print("%-22s %s" % (c, "  ".join("%13s" % v for v in cells)))
    print("\n(cell = weighted developing-panel level pp / number of economies reporting)")

    print("\n" + "-" * 118)
    print("E70x — ARITHMETIC STRUCTURE: which columns sum to which (2024, weighted dev-panel level)")
    print("-" * 118)
    groups = {"fin25e3*  (w+m+lm)": ["fin25e3w", "fin25e3m", "fin25e3lm"],
              "fin25e4*  (a..e)": ["fin25e4a", "fin25e4b", "fin25e4c", "fin25e4d", "fin25e4e"]}
    for tag, members in groups.items():
        tot = sum(lev[c].get(2024, np.nan) for c in members)
        print("  %-22s sum(2024) = %6.2f  |  members %s"
              % (tag, tot, ", ".join("%s %.2f" % (c, lev[c].get(2024, np.nan)) for c in members)))
        for cand in ["fin25e2", "fin25e2b", "fin25e1"]:
            v = lev[cand].get(2024, np.nan)
            print("        vs %-10s %6.2f   deviation %+7.2f pp" % (cand, v, tot - v))
    print("\n  per-economy check of the e3 ladder against fin25e2 (2024, |dev| in pp):")
    d24all = dev[dev["year"] == 2024].set_index("countrynewwb")
    lad = (d24all[["fin25e3w", "fin25e3m", "fin25e3lm"]].sum(axis=1, min_count=3) * 100)
    ref = d24all["fin25e2"] * 100
    dv = (lad - ref).dropna().abs()
    print("     n=%d economies  median %.4f  p90 %.4f  max %.4f"
          % (len(dv), dv.median(), dv.quantile(0.90), dv.max()))
    lad4 = (d24all[["fin25e4a", "fin25e4b", "fin25e4c", "fin25e4d", "fin25e4e"]]
            .sum(axis=1, min_count=5) * 100)
    for ref_col in ["fin25e2", "fin25e1"]:
        dv4 = (lad4 - d24all[ref_col] * 100).dropna().abs()
        print("     e4 block vs %-9s n=%d  median %.4f  max %.4f"
              % (ref_col, len(dv4), dv4.median(), dv4.max()))

    print("\n" + "-" * 118)
    print("E70x — B20 balance of the ONE available transition (2021->2024), two-wave columns only")
    print("-" * 118)
    for c in cols:
        if cover[c][2021] >= 30 and cover[c][2024] >= 30:
            a = set(dev[(dev["year"] == 2021) & dev[c].notna()]["countrynewwb"])
            b = set(dev[(dev["year"] == 2024) & dev[c].notna()]["countrynewwb"])
            pop = dev[dev["year"] == 2021].set_index("countrynewwb")["pop_adult"]
            drop = sorted(a - b, key=lambda e: -pop.get(e, 0))
            sh = pop.reindex(drop).sum() / pop.reindex(sorted(a)).sum() if drop else 0.0
            print("  %-12s n2021 %3d  n2024 %3d  balanced %3d  drop %2d (%.1f%% of 2021 pop)  "
                  "largest dropper: %s" % (c, len(a), len(b), len(a & b), len(drop), 100 * sh,
                                           drop[0] if drop else "-"))

    family = [c for c in cols if cover[c][2024] >= MIN_ECON_2024 and not c.endswith("_s")]
    print("\nSCREEN FAMILY (2024 coverage >=%d economies; the three `_s` conditional-share variants "
          "excluded): %d items" % (MIN_ECON_2024, len(family)))
    print("   %s" % ", ".join(family))
    print("   REGISTERED SIGN: NEGATIVE on %s; POSITIVE on %s; none on the rest."
          % (", ".join(PREDICTED_NEGATIVE), ", ".join(PREDICTED_POSITIVE)))

    # ------------------------------------------------------------------ B20 fixed common set
    d24 = dev[dev["year"] == 2024].set_index("countrynewwb")
    need = family + [ANCHOR, ANCHOR2, "pop_adult"]
    common = d24.dropna(subset=need).index
    anchor_only = d24.dropna(subset=[ANCHOR]).index
    dropped = [e for e in anchor_only if e not in common]
    pop_all = d24["pop_adult"].sum()
    print("\n" + "=" * 118)
    print("B20 DENOMINATOR — fixed common set")
    print("=" * 118)
    print("  fixed common set: %d economies (all %d screened items + both anchors)"
          % (len(common), len(family)))
    print("  anchor-only set : %d economies; %d drop" % (len(anchor_only), len(dropped)))
    if dropped:
        sh = d24.loc[dropped, "pop_adult"].sum() / pop_all
        big = d24.loc[dropped, "pop_adult"].sort_values(ascending=False)
        print("  dropped economies (%.1f%% of 2024 developing-panel adult population): %s"
              % (100 * sh, ", ".join("%s (%.1f%%)" % (e, 100 * big[e] / pop_all)
                                     for e in big.index)))
    dd = d24.loc[common]
    w = dd["pop_adult"]
    print("  Kish neff of the fixed set = %.1f against nominal n = %d (B10: no significance "
          "language attaches to the nominal n)" % (kish(w), len(common)))

    # ------------------------------------------------------------------ the screens
    rows_p, rej_p = screen(dd, w, fx, family, ANCHOR,
                           "PRIMARY: all-adult denominator, vs %s, 2024 (pp scale)" % ANCHOR)
    rows_t, rej_t = screen(dd, w, fx, family, ANCHOR,
                           "PRIMARY TWIN (registered keep condition 2): LOG-ODDS scale, vs %s, 2024"
                           % ANCHOR, twin=True)
    screen(dd, w, fx, family, ANCHOR2,
           "SECONDARY 1 (no bar): all-adult denominator, anchor %s" % ANCHOR2)

    # ------------------------------------------------------------------ registered verdict
    by = {r["col"]: r for r in rows_p}
    tw = {r["col"]: r for r in rows_t}

    def gates_ok(r):
        t = tw[r["col"]]
        return (r["cls"] == "counter-moving"
                and t["cls"] == "counter-moving"
                and np.sign(r["g6"]) == np.sign(r["rw"])
                and abs(r["g6"]) >= E4_RETENTION * abs(r["rw"])
                and r["hi"] < 0
                and r["col"] in rej_p)

    print("\n" + "=" * 118)
    print("REGISTERED PRIMARY VERDICT (B15: only the item named in advance can produce the keep)")
    print("=" * 118)
    print("  counter-moving on BOTH lenses, pp scale   : %s"
          % ([r["col"] for r in rows_p if r["cls"] == "counter-moving"] or "NONE"))
    print("  counter-moving on BOTH lenses, LOG-ODDS   : %s"
          % ([r["col"] for r in rows_t if r["cls"] == "counter-moving"] or "NONE"))
    print("  ... and G6 sign + E4 retention + interval excluding zero + BH: %s"
          % ([r["col"] for r in rows_p if gates_ok(r)] or "NONE"))

    print("\n  pp vs LOG-ODDS TWIN, item by item (B13 extension; a SIGN disagreement means the pp "
          "version is the artifact):")
    for c in family:
        r, t = by[c], tw[c]
        flag = "SIGN DISAGREEMENT" if (pd.notna(r["rw"]) and pd.notna(t["rw"])
                                       and np.sign(r["rw"]) != np.sign(t["rw"])) else ""
        print("     %-12s pp %+.3f/%+.3f  %-28s | twin %+.3f/%+.3f  %-28s %s"
              % (c, r["rw"], r["ru"], r["cls"], t["rw"], t["ru"], t["cls"], flag))

    print("\n  REGISTERED PREDICTIONS, item by item:")
    for c in family:
        r = by[c]
        pred = ("NEGATIVE" if c in PREDICTED_NEGATIVE
                else "POSITIVE" if c in PREDICTED_POSITIVE else "none")
        hit = ("--" if pred == "none"
               else "HIT" if ((pred == "NEGATIVE" and r["cls"] == "counter-moving")
                              or (pred == "POSITIVE" and r["cls"] in ("aligned", "restatement")))
               else "MISS")
        print("     %-12s predicted %-8s  r_w %+.3f  r_u %+.3f  -> %-30s %s"
              % (c, pred, r["rw"], r["ru"], r["cls"], hit))

    target = by[PREDICTED_NEGATIVE[0]]
    keep = gates_ok(target)
    print("\n  ==> %s" % (
        "KEEP — `%s` is a FIFTH counter-moving margin and the FIRST on the welfare side: across "
        "developing-panel economies in 2024, where digital payment is higher this margin is lower"
        % target["col"] if keep else
        "DISCARD as registered — `%s` does not clear every registered gate; under the registered "
        "alternative the counter-moving family does NOT generalise beyond transaction and liability "
        "items, and with E63's asset-side discard the four standing margins are a property of "
        "PAYMENT and LIABILITY instruments" % target["col"]))
    t = tw[PREDICTED_NEGATIVE[0]]
    print("     (pp: class %s, r_w %+.3f, r_u %+.3f, G6 %+.3f, boot [%+.3f,%+.3f], p_boot %.4f, "
          "BH %s)" % (target["cls"], target["rw"], target["ru"], target["g6"], target["lo"],
                      target["hi"], target["p"], "REJECT" if target["col"] in rej_p else "no"))
    print("     (twin: class %s, r_w %+.3f, r_u %+.3f, G6 %+.3f, boot [%+.3f,%+.3f], p_boot %.4f)"
          % (t["cls"], t["rw"], t["ru"], t["g6"], t["lo"], t["hi"], t["p"]))

    print("\n" + "=" * 118)
    print("SECONDARY 3 (no bar, B16) — weighted developing-panel wave path of every screened column")
    print("=" * 118)
    for c in [ANCHOR, ANCHOR2] + family:
        s = fx.series(dev, c, YEARS)
        print("  %-22s %s" % (c, "  ".join("%s:%6.2f" % (y, s[y]) for y in YEARS if y in s.index)))


if __name__ == "__main__":
    main()
