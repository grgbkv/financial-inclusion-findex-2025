"""E73x / E73 (pre-registered 2026-09-12) — the `con` consumer-protection module, Agenda Program 7.

B2 THIN CELL: `con` is 14 of 133 country columns used (10.5%) and 1 of 52 micro columns (1.9%) --
the largest block in the country file and the thinnest by ratio. Blocked as "semantically opaque"
since 2026-08-23; unblocked 2026-09-10 when E72x identified its conditioning base as `internet`.
This is the registered opening that agenda item 27.2 specifies.

E73x  EXPLORATORY (peek rule): mapping pass over the `con30a`-`con30h` block and its `_s` twins --
      wave coverage, weighted developing-panel levels, arithmetic structure (partition / multi-select
      / ladder), the implied base re-derived independently of E72x, and the parallel con31*/con32*
      blocks inventoried for CONTEXT ONLY. Computes NO anchor correlation of any kind.

E73   REGISTERED. Does the counter-moving family reach a module that is neither a payment instrument,
      a liability instrument, an asset nor a welfare outcome? v9 s8.1 / s8.9 Boundary 4 says no.
      PRIMARY is CONTINUOUS (B31, first registration written under it):
        P1  block mean r_w and r_u of con30*_s vs g20_any      REGISTERED SIGN: POSITIVE both lenses
        P2  block minimum r_w                                   REGISTERED: > -0.30 (no counter-mover)
      The four-way class table is a DECLARED LOSSY DERIVED SUMMARY and decides nothing on its own.
      SECONDARY 1 (containment, out-of-sample test of v9 s8.10, continuous, bar 0.20):
        mean_i |r_w(share, internet)| < mean_i |r_w(level, internet)|   REGISTERED: share SMALLER
      SECONDARY 2 (no bar): the same screen on the LEVEL columns, both anchors.
      A counter-moving item clearing every gate makes v9 s8.1 WRONG and opens a correction.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

ANCHOR = "g20_any"          # PRIMARY anchor: digital payment
ANCHOR2 = "internet"        # SECONDARY 1 anchor: the block's own conditioning base
BLOCK = ["con30%s" % c for c in "abcdefgh"]
MIN_ECON = 30               # G4 country floor; the registered family rule
MIN_COMMON = 30             # registered fallback trigger for the fixed common set
NDRAW = 2000
Q = 0.10
BAR = 0.30
E4_RETENTION = 0.5
CONTAINMENT_BAR = 0.20      # registered magnitude bar on SECONDARY 1
CLAMP = 0.0005              # log-odds continuity clamp, declared: 0.05pp
RNG = np.random.default_rng(20260912)


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def logit(pp):
    p = np.clip(np.asarray(pp, dtype=float) / 100.0, CLAMP, 1 - CLAMP)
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
    if n < 10:
        return np.nan, np.nan, np.nan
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
    pvals = np.asarray(pvals, dtype=float)
    ok = ~np.isnan(pvals)
    order = [i for i in np.argsort(np.where(ok, pvals, np.inf)) if ok[i]]
    m = len(order)
    kmax = 0
    for rank, i in enumerate(order, start=1):
        if pvals[i] <= q * rank / m:
            kmax = rank
    rejected = set(order[:kmax])
    table = [(i, pvals[i], q * (r + 1) / m) for r, i in enumerate(order)]
    return rejected, table


# ------------------------------------------------------------------------------------- E73x
def e73x(fx, dev):
    allcon = sorted([c for c in dev.columns if c.startswith("con")])
    print("=" * 120)
    print("E73x — EXPLORATORY mapping pass: the `con30*` consumer-protection block (developing panel)")
    print("=" * 120)
    print("`con` columns in the country file: %d (%d level, %d `_s` conditional share)"
          % (len(allcon), sum(not c.endswith("_s") for c in allcon),
             sum(c.endswith("_s") for c in allcon)))

    print("\n1. WAVE COVERAGE AND LEVEL — con30 block, level and share")
    print("%-14s %s" % ("column", "  ".join("%14s" % y for y in YEARS)))
    lev, cover = {}, {}
    for c in BLOCK + [c + "_s" for c in BLOCK] + [ANCHOR, ANCHOR2]:
        s = fx.series(dev, c, YEARS)
        lev[c] = s
        counts = {y: int(dev[(dev["year"] == y) & dev[c].notna()]["countrynewwb"].nunique())
                  for y in YEARS}
        cover[c] = counts
        cells = ["%7s/%3d" % ("%.1f" % s[y] if y in s.index else "--", counts[y]) for y in YEARS]
        print("%-14s %s" % (c, "  ".join("%14s" % v for v in cells)))
    print("(cell = weighted developing-panel level pp / number of economies reporting)")
    print("B20/B14/B16 NOT ENGAGED: the block reports in 2024 only, so there is no path, no long "
          "difference and no delta anywhere in this experiment.")

    d24 = dev[dev["year"] == 2024].set_index("countrynewwb")
    print("\n2. ARITHMETIC STRUCTURE — is the block a PARTITION, a MULTI-SELECT battery, or a LADDER?")
    sh = d24[[c + "_s" for c in BLOCK]] * 100
    tot_s = sh.sum(axis=1, min_count=8).dropna()
    lv = d24[BLOCK] * 100
    tot_l = lv.sum(axis=1, min_count=8).dropna()
    print("   sum of the eight SHARES per economy (n=%d complete): median %.2f  min %.2f  max %.2f"
          % (len(tot_s), tot_s.median(), tot_s.min(), tot_s.max()))
    print("   sum of the eight LEVELS per economy (n=%d complete): median %.2f  min %.2f  max %.2f"
          % (len(tot_l), tot_l.median(), tot_l.min(), tot_l.max()))
    print("   reading: ~100 => partition (mutually exclusive) · >>100 => multi-select battery "
          "· <<100 => an incomplete set")

    print("\n3. IMPLIED BASE, re-derived independently of E72x (base = level / share, per economy)")
    print("%-10s %5s %12s %12s %12s   %10s %10s"
          % ("item", "n", "implied base", "internet", "med|dev|pp", "p90|dev|", "max|dev|"))
    for c in BLOCK:
        pair = pd.DataFrame({"l": d24[c] * 100, "s": d24[c + "_s"] * 100,
                             "i": d24[ANCHOR2] * 100}).dropna()
        pair = pair[pair["s"] > 0]
        if pair.empty:
            print("%-10s %5s  (no economy with both level and share)" % (c, 0))
            continue
        base = 100 * pair["l"] / pair["s"]
        dv = (base - pair["i"]).abs()
        print("%-10s %5d %12.2f %12.2f %12.4f   %10.4f %10.4f"
              % (c, len(pair), base.median(), pair["i"].median(), dv.median(),
                 dv.quantile(0.90), dv.max()))

    print("\n4. PARALLEL BLOCKS — con31* / con32*, inventoried for CONTEXT ONLY and EXCLUDED from E73")
    print("   (E72x put their implied base near `1 - internet`, a DIFFERENT denominator; mixing "
          "denominators in one screen is exactly what B20 forbids)")
    for pref in ["con31", "con32"]:
        mem = [c for c in allcon if c.startswith(pref) and not c.endswith("_s")]
        ns = [cover.get(c, {}).get(2024) or
              int(dev[(dev["year"] == 2024) & dev[c].notna()]["countrynewwb"].nunique())
              for c in mem]
        print("   %-8s %d level columns, 2024 developing-panel economy counts %s"
              % (pref, len(mem), ", ".join("%s:%d" % (c, n) for c, n in zip(mem, ns))))

    family = [c for c in BLOCK if cover[c + "_s"][2024] >= MIN_ECON]
    print("\n5. REGISTERED FAMILY RULE — `_s` share reported by >= %d developing-panel economies in "
          "2024 (the G4 floor)" % MIN_ECON)
    for c in BLOCK:
        print("   %-10s share n2024 = %3d   %s"
              % (c, cover[c + "_s"][2024], "IN" if c in family else "OUT (below the G4 floor)"))
    print("   family: %d of 8 items -> %s" % (len(family), ", ".join(family)))
    return family, cover


# ------------------------------------------------------------------------------------- E73
def screen(dd, w, fx, family, anchor, tag, twin=False, suffix="_s", do_boot=True):
    a = dd[anchor] * 100
    if twin:
        a = pd.Series(logit(a.to_numpy()), index=a.index)
    rows, pv = [], []
    for c in family:
        col = c + suffix
        x = dd[col] * 100
        if twin:
            x = pd.Series(logit(x.to_numpy()), index=x.index)
        rw, ru = wcorr(x, a, w), ucorr(x, a)
        g6 = fx.gate_jackknife(x, a, w)["r_droptop"]
        lo, hi, p = boot(x, a, w) if do_boot else (np.nan, np.nan, np.nan)
        nm, delta = loo_named(x, a, w)
        rows.append(dict(col=col, item=c, rw=rw, ru=ru, cls=classify(rw, ru), g6=g6,
                         lo=lo, hi=hi, p=p, loo="%s %+.3f" % (nm, delta)))
        pv.append(p)
    rej, table = bh(pv) if do_boot else (set(), [])
    rejected_cols = {rows[i]["col"] for i in rej}

    print("\n" + "=" * 120)
    print("E73 — screen | %s" % tag)
    print("=" * 120)
    print("%-14s %8s %8s  %-30s %11s  %-19s %8s"
          % ("item", "r_w", "r_u", "class (LOSSY SUMMARY)", "G6 droptop", "boot [2.5,97.5]", "p_boot"))
    for r in rows:
        print("%-14s %+8.3f %+8.3f  %-30s %+11.3f  [%+.3f,%+.3f] %8.4f"
              % (r["col"], r["rw"], r["ru"], r["cls"], r["g6"], r["lo"], r["hi"], r["p"]))
        print("%-14s     largest LOO (B12): %s" % ("", r["loo"]))
    rws = np.array([r["rw"] for r in rows], dtype=float)
    rus = np.array([r["ru"] for r in rows], dtype=float)
    print("\n  CONTINUOUS SUMMARY (the registered object, B31): mean r_w %+0.3f | mean r_u %+0.3f | "
          "min r_w %+0.3f (%s) | max r_w %+0.3f (%s)"
          % (np.nanmean(rws), np.nanmean(rus), np.nanmin(rws), rows[int(np.nanargmin(rws))]["col"],
             np.nanmax(rws), rows[int(np.nanargmax(rws))]["col"]))
    if do_boot:
        print("  BH at q=%.2f over this block's own %d-test family: rejects %d of %d -> %s"
              % (Q, len(pv), len(rej), len(pv), ", ".join(sorted(rejected_cols)) or "none"))
        for i, p, crit in table:
            print("     %-14s p_boot %.4f  vs critical %.4f  %s"
                  % (rows[i]["col"], p, crit, "REJECT" if i in rej else "-"))
    mixed = [r for r in rows if r["cls"].startswith("mixed-lens")]
    if mixed:
        print("\n  B21 — ascent depth (fewest greedy removals lifting |r_u| over %.2f) beside the G6 "
              "fragility view:" % BAR)
        for r in mixed:
            x = dd[r["col"]] * 100
            if twin:
                x = pd.Series(logit(x.to_numpy()), index=x.index)
            d, names = ascent_depth(x, a, w)
            print("     %-14s ascent depth %s  %s | G6 droptop5 %+.3f"
                  % (r["col"], "%d" % d if d is not None else ">6",
                     ", ".join(names) if names else "-", r["g6"]))
    return rows, rejected_cols


def main():
    fx = Findex()
    dev = fx.pan_dev
    family, cover = e73x(fx, dev)

    d24 = dev[dev["year"] == 2024].set_index("countrynewwb")
    need = [c + "_s" for c in family] + family + [ANCHOR, ANCHOR2, "pop_adult"]
    common = d24.dropna(subset=need).index
    anchor_only = d24.dropna(subset=[ANCHOR]).index
    dropped = [e for e in anchor_only if e not in common]
    pop_all = d24["pop_adult"].sum()

    print("\n" + "=" * 120)
    print("E73 — DENOMINATOR: the fixed common set, and the registered fallback")
    print("=" * 120)
    print("  fixed common set (all %d family shares + all %d levels + both anchors): %d economies"
          % (len(family), len(family), len(common)))
    print("  anchor-only set: %d economies; %d drop (%.1f%% of 2024 developing-panel adult pop)"
          % (len(anchor_only), len(dropped),
             100 * d24.loc[dropped, "pop_adult"].sum() / pop_all if dropped else 0.0))
    if dropped:
        big = d24.loc[dropped, "pop_adult"].sort_values(ascending=False).head(6)
        print("     largest droppers: %s"
              % ", ".join("%s (%.1f%%)" % (e, 100 * big[e] / pop_all) for e in big.index))

    use_fixed = len(common) >= MIN_COMMON
    print("  REGISTERED FALLBACK RULE: fixed common set is used iff it holds >= %d economies. "
          "It holds %d -> %s" % (MIN_COMMON, len(common),
                                 "FIXED COMMON SET USED" if use_fixed
                                 else "FALLBACK: PER-ITEM COMMON SETS, declared"))
    if use_fixed:
        dd = d24.loc[common]
    else:
        dd = d24
    w = dd["pop_adult"]
    print("  n = %d, Kish n_eff = %.1f (B10: no significance language attaches to the nominal n)"
          % (len(dd.dropna(subset=[ANCHOR])), kish(dd.dropna(subset=[ANCHOR])["pop_adult"])))

    if not use_fixed:
        print("\n  PER-ITEM SET SIZES (fallback declared):")
        for c in family:
            sub = d24.dropna(subset=[c + "_s", ANCHOR, ANCHOR2, "pop_adult"])
            print("     %-10s n = %3d  Kish n_eff = %5.1f" % (c, len(sub), kish(sub["pop_adult"])))

    # ------------------------------------------------------------------ PRIMARY
    rows_p, rej_p = screen(dd, w, fx, family, ANCHOR,
                           "PRIMARY — con30*_s CONDITIONAL SHARE vs %s, 2024 dev panel (pp scale)"
                           % ANCHOR)
    rows_t, rej_t = screen(dd, w, fx, family, ANCHOR,
                           "PRIMARY TWIN (B13 extension) — con30*_s vs %s, LOG-ODDS scale" % ANCHOR,
                           twin=True)
    # ------------------------------------------------------------------ SECONDARY 1 (containment)
    rows_s1s, _ = screen(dd, w, fx, family, ANCHOR2,
                         "SECONDARY 1a — con30*_s SHARE vs %s (the block's own base)" % ANCHOR2,
                         do_boot=False)
    rows_s1l, _ = screen(dd, w, fx, family, ANCHOR2,
                         "SECONDARY 1b — con30* LEVEL vs %s (containment comparison)" % ANCHOR2,
                         suffix="", do_boot=False)
    # ------------------------------------------------------------------ SECONDARY 2
    rows_s2, _ = screen(dd, w, fx, family, ANCHOR,
                        "SECONDARY 2 (no bar) — con30* LEVEL vs %s" % ANCHOR,
                        suffix="", do_boot=False)

    # ------------------------------------------------------------------ registered verdicts
    by = {r["item"]: r for r in rows_p}
    tw = {r["item"]: r for r in rows_t}
    rw = np.array([by[c]["rw"] for c in family], dtype=float)
    ru = np.array([by[c]["ru"] for c in family], dtype=float)

    print("\n" + "=" * 120)
    print("E73 — REGISTERED VERDICT. The CONTINUOUS statistics decide; the class table is a "
          "declared LOSSY summary (B31)")
    print("=" * 120)
    p1w, p1u = float(np.nanmean(rw)), float(np.nanmean(ru))
    p1_ok = p1w > 0 and p1u > 0
    print("  P1  block mean   REGISTERED SIGN POSITIVE both lenses")
    print("      mean r_w %+0.3f | mean r_u %+0.3f   -> %s"
          % (p1w, p1u, "HIT" if p1_ok else "MISS"))
    p1_bar = abs(p1w) >= BAR and abs(p1u) >= BAR
    print("      and against the standing association bar |r| >= %.2f on both lenses: %s"
          % (BAR, "PASS" if p1_bar else "FAIL"))

    imin = int(np.nanargmin(rw))
    cmin = family[imin]
    p2_ok = float(np.nanmin(rw)) > -BAR
    print("\n  P2  block minimum   REGISTERED PREDICTION min_i r_w > %+0.2f (no counter-mover)" % -BAR)
    print("      min r_w %+0.3f on %s (r_u %+0.3f, class %s)   -> %s"
          % (np.nanmin(rw), cmin + "_s", by[cmin]["ru"], by[cmin]["cls"],
             "HIT" if p2_ok else "MISS"))

    def full_counter(c):
        r, t = by[c], tw[c]
        return (r["cls"] == "counter-moving" and t["cls"] == "counter-moving"
                and pd.notna(r["g6"]) and np.sign(r["g6"]) == np.sign(r["rw"])
                and abs(r["g6"]) >= E4_RETENTION * abs(r["rw"])
                and pd.notna(r["hi"]) and r["hi"] < 0
                and r["col"] in rej_p)
    movers = [c for c in family if full_counter(c)]
    print("\n  FULL COUNTER-MOVING TEST (both lenses + log-odds twin + G6 sign + E4 retention "
          ">= %.1f + bootstrap excluding zero + BH q=%.2f): %s"
          % (E4_RETENTION, Q, ", ".join(movers) if movers else "NONE"))

    print("\n  pp vs LOG-ODDS TWIN, item by item (a SIGN disagreement means the pp reading is the "
          "artifact):")
    for c in family:
        r, t = by[c], tw[c]
        flag = ("SIGN DISAGREEMENT" if (pd.notna(r["rw"]) and pd.notna(t["rw"])
                                        and np.sign(r["rw"]) != np.sign(t["rw"])) else "")
        print("     %-12s pp %+.3f/%+.3f  %-28s | twin %+.3f/%+.3f  %-28s %s"
              % (c, r["rw"], r["ru"], r["cls"], t["rw"], t["ru"], t["cls"], flag))

    # SECONDARY 1 — containment
    s1s = np.array([r["rw"] for r in rows_s1s], dtype=float)
    s1l = np.array([r["rw"] for r in rows_s1l], dtype=float)
    ms, ml = float(np.nanmean(np.abs(s1s))), float(np.nanmean(np.abs(s1l)))
    s1_ok = (ml - ms) >= CONTAINMENT_BAR
    print("\n" + "-" * 120)
    print("  SECONDARY 1 — CONTAINMENT (out-of-sample test of v9 s8.10 on a module that did not "
          "build it)")
    print("  REGISTERED: mean_i |r_w(share, %s)| < mean_i |r_w(level, %s)|, bar %.2f on the "
          "difference" % (ANCHOR2, ANCHOR2, CONTAINMENT_BAR))
    print("      mean |r_w| LEVEL vs %-10s %+0.3f" % (ANCHOR2, ml))
    print("      mean |r_w| SHARE vs %-10s %+0.3f" % (ANCHOR2, ms))
    print("      difference %+0.3f against bar %.2f   -> %s"
          % (ml - ms, CONTAINMENT_BAR, "HIT" if s1_ok else "MISS"))
    print("      item by item (level -> share, both vs %s):" % ANCHOR2)
    for a, b in zip(rows_s1l, rows_s1s):
        print("         %-12s level r_w %+0.3f  ->  share r_w %+0.3f   d %+0.3f"
              % (a["item"], a["rw"], b["rw"], b["rw"] - a["rw"]))

    print("\n" + "=" * 120)
    print("E73 — VERDICT AS REGISTERED")
    print("=" * 120)
    if movers:
        print("  PREDICTION FAILS. A FIFTH counter-moving margin exists OUTSIDE payment and "
              "liability instruments: %s" % ", ".join(movers))
        print("  => PAPER_DRAFT_v9.md s8.1 and s8.9 Boundary 4 are WRONG and a correction is owed.")
    else:
        print("  PREDICTION HOLDS on P2: no `con30` item is counter-moving under the full gate set.")
        print("  => v9 s8.1's PAYMENT-AND-LIABILITY boundary survives its FIRST test on a module "
              "outside all four previously tested classes (payments, balance sheet, assets, welfare).")
        print("  P1 (the association bar that decides whether this earns a STATUS): mean r_w %+0.3f "
              "/ mean r_u %+0.3f vs bar %.2f -> %s"
              % (p1w, p1u, BAR, "KEEP-eligible" if p1_bar else
                 "DISCARD on the association bar; the boundary confirmation is a secondary that "
                 "earns no status"))

    # per-item CSV for the record
    out = []
    for tag, rs in [("primary_share_vs_g20any", rows_p), ("twin_share_vs_g20any", rows_t),
                    ("share_vs_internet", rows_s1s), ("level_vs_internet", rows_s1l),
                    ("level_vs_g20any", rows_s2)]:
        for r in rs:
            out.append(dict(screen=tag, **{k: r[k] for k in
                                           ("col", "item", "rw", "ru", "cls", "g6", "lo", "hi", "p")}))
    pd.DataFrame(out).to_csv("e73_items.csv", index=False)
    print("\n  per-item table written to e73_items.csv")


if __name__ == "__main__":
    main()
