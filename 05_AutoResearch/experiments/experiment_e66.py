"""E66 (pre-registered 2026-09-01) — the ledger's six best-supported keeps, taken into the three
THINNEST country frames.

Six rails carry `keep-general` and every one was measured on `group=="all"`. Nothing in the ledger
says whether they are properties of the population or of its composition. This is the cycle's B2
experiment: `pan_grp` with group in {education, age_cat, laborforce} — 4, 3 and 3 ledger mentions,
the three thinnest rows of coverage.py's frame table.

OBJECT MEASURED (B22): CROSS-ECONOMY variation, within a demographic subpopulation. The unit is the
economy; the subpopulation only selects which adults the economy's two numbers describe. No
within-country statement is made or admissible.

PRIMARY (B14 all-windows): a rail HOLDS in a subgroup iff r_w >= +0.30 AND r_u >= +0.30 in EVERY
tested window. SUBPOPULATION-INVARIANT in a slice iff it holds in both subgroups. The registered
claim keeps only if all six rails are invariant in all three slices.
REGISTERED SIGN (B15): POSITIVE for all six rails.
Coverage floor declared in advance: a cell with a balanced set below 30 economies is NOT TESTED.
"""
import numpy as np
import pandas as pd

from harness import Findex

WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
SLICES = {
    "education": ("prim edu or less", "secondary edu or more"),
    "age_cat": ("ages 15-24", "age 25+"),
    "laborforce": ("out of laborforce", "in laborforce"),
}
RAILS = [
    ("E1", "mobileaccount_t_d", "fin17a_17a1_d"),
    ("E10", "fin32_acc", "fin17a_17a1_d"),
    ("E12", "g20_any", "fin17a_17a1_d"),
    ("E11", "fin22a_22a1_22g_d", "fin17a_17a1_d"),
    ("E13", "fiaccount_t_d", "mobileaccount_t_d"),
    ("E14", "mobileaccount_t_d", "g20_any"),
]
BAR = 0.30
MIN_ECON = 30
NBOOT = 1000
RNG = np.random.default_rng(20260901)


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def logodds(p):
    """B13's scale-free twin. p in pp; clipped away from the boundary."""
    q = np.clip(np.asarray(p, dtype=float) / 100.0, 0.001, 0.999)
    return np.log(q / (1 - q))


def cell(frame, ca, cb, y0, y1):
    """Balanced Delta->Delta cell: economies reporting both columns at both wave ends."""
    a0 = frame[frame["year"] == y0].set_index("countrynewwb")
    a1 = frame[frame["year"] == y1].set_index("countrynewwb")
    econ = sorted(set(a0.dropna(subset=[ca, cb]).index) & set(a1.dropna(subset=[ca, cb]).index))
    if not econ:
        return None
    a0, a1 = a0.reindex(econ), a1.reindex(econ)
    dx = (a1[ca] - a0[ca]) * 100
    dy = (a1[cb] - a0[cb]) * 100
    lx = pd.Series(logodds(a1[ca] * 100) - logodds(a0[ca] * 100), index=econ)
    ly = pd.Series(logodds(a1[cb] * 100) - logodds(a0[cb] * 100), index=econ)
    w = a1["pop_adult"].fillna(a0["pop_adult"])
    return dict(econ=econ, dx=dx, dy=dy, lx=lx, ly=ly, w=w)


def boot_r(dx, dy, w, lens):
    xx, yy, ww = dx.to_numpy(), dy.to_numpy(), w.to_numpy()
    n = len(xx)
    out = []
    for _ in range(NBOOT):
        i = RNG.integers(0, n, n)
        xs, ys, ws = xx[i], yy[i], ww[i]
        if lens == "w":
            mx, my = np.average(xs, weights=ws), np.average(ys, weights=ws)
            sx = np.sqrt(np.average((xs - mx) ** 2, weights=ws))
            sy = np.sqrt(np.average((ys - my) ** 2, weights=ws))
            if sx <= 0 or sy <= 0:
                continue
            out.append(np.average((xs - mx) * (ys - my), weights=ws) / (sx * sy))
        else:
            if xs.std() <= 0 or ys.std() <= 0:
                continue
            out.append(np.corrcoef(xs, ys)[0, 1])
    if not out:
        return np.nan, np.nan
    lo, hi = np.percentile(out, [2.5, 97.5])
    return float(lo), float(hi)


def loo_named(x, y, w):
    r0 = wcorr(x, y, w)
    best, bd = None, 0.0
    for e in x.index:
        k = [i for i in x.index if i != e]
        r1 = wcorr(x.reindex(k), y.reindex(k), w.reindex(k))
        if pd.notna(r1) and abs(r1 - r0) > abs(bd):
            best, bd = e, r1 - r0
    return best, bd


def ascent_depth(x, y, maxd=6):
    idx = list(x.index)
    cur = list(idx)
    for d in range(maxd + 1):
        r = ucorr(x.reindex(cur), y.reindex(cur))
        if pd.notna(r) and abs(r) >= BAR:
            return d, [e for e in idx if e not in cur]
        best, br = None, -np.inf
        for e in cur:
            t = [c for c in cur if c != e]
            rr = ucorr(x.reindex(t), y.reindex(t))
            if pd.notna(rr) and abs(rr) > br:
                best, br = e, abs(rr)
        if best is None:
            break
        cur.remove(best)
    return None, []


def main():
    fx = Findex()
    grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
    allf = fx.pan_dev

    print("=" * 122)
    print("E66 — the six E28/E30 rails inside the three THINNEST country frames")
    print("=" * 122)
    print("B2 thin-cell statistic: `education` 4 ledger mentions, `age_cat` 3, `laborforce` 3 "
          "(coverage.py frame table) against `income` 38 and `all` as the ledger's default.")
    print("Coverage floor DECLARED IN ADVANCE: a (rail x slice x subgroup x window) cell with a "
          "balanced set below %d economies is NOT TESTED." % MIN_ECON)

    # -------------------------------------------------- SECONDARY 1: the group=="all" reference row
    print("\n" + "=" * 122)
    print("SECONDARY 1 (no bar) — the `group==\"all\"` reference row, same balanced-set construction")
    print("=" * 122)
    print("  %-6s %-38s %-12s %6s %7s %8s %8s" % ("rail", "pair", "window", "n", "neff", "r_w", "r_u"))
    for eid, ca, cb in RAILS:
        for y0, y1 in WINDOWS:
            c = cell(allf, ca, cb, y0, y1)
            if c is None or len(c["econ"]) < MIN_ECON:
                print("  %-6s %-38s %-12s %6s  NOT TESTED (n=%s < %d)"
                      % (eid, "%s ~ %s" % (ca, cb), "%d->%d" % (y0, y1),
                         "-", 0 if c is None else len(c["econ"]), MIN_ECON))
                continue
            print("  %-6s %-38s %-12s %6d %7.1f %+8.3f %+8.3f"
                  % (eid, "%s ~ %s" % (ca, cb), "%d->%d" % (y0, y1), len(c["econ"]),
                     kish(c["w"]), wcorr(c["dx"], c["dy"], c["w"]), ucorr(c["dx"], c["dy"])))

    # -------------------------------------------------- PRIMARY
    results = {}
    for slice_name, subs in SLICES.items():
        print("\n" + "=" * 122)
        print("PRIMARY — slice `%s`   subgroups: %s  |  %s" % (slice_name, subs[0], subs[1]))
        print("=" * 122)
        sl = grp[grp["group"] == slice_name]
        for eid, ca, cb in RAILS:
            print("\n  rail %s   %s ~ %s   (registered sign POSITIVE)" % (eid, ca, cb))
            for sub in subs:
                sf = sl[sl["group2"] == sub]
                windows_ok, tested = [], []
                for y0, y1 in WINDOWS:
                    c = cell(sf, ca, cb, y0, y1)
                    n = 0 if c is None else len(c["econ"])
                    if n < MIN_ECON:
                        print("      %-22s %-12s NOT TESTED (n=%d < %d) — coverage exclusion"
                              % (sub, "%d->%d" % (y0, y1), n, MIN_ECON))
                        continue
                    rw, ru = wcorr(c["dx"], c["dy"], c["w"]), ucorr(c["dx"], c["dy"])
                    lo_w, hi_w = boot_r(c["dx"], c["dy"], c["w"], "w")
                    ok = (rw >= BAR) and (ru >= BAR)
                    tested.append((y0, y1))
                    windows_ok.append(ok)
                    g6 = fx.gate_jackknife(c["dx"], c["dy"], c["w"])["r_droptop"]
                    lw, lu = wcorr(c["lx"], c["ly"], c["w"]), ucorr(c["lx"], c["ly"])
                    line = ("      %-22s %-12s n=%3d neff=%5.1f  r_w %+.3f  r_u %+.3f  "
                            "boot_w [%+.3f,%+.3f]  G6 %+.3f  logodds %+.3f/%+.3f  %s"
                            % (sub, "%d->%d" % (y0, y1), n, kish(c["w"]), rw, ru, lo_w, hi_w,
                               g6, lw, lu, "PASS" if ok else "FAIL"))
                    print(line)
                    if ok:
                        nm, d = loo_named(c["dx"], c["dy"], c["w"])
                        print("      %-22s %-12s   B12 largest LOO: %s %+.3f" % ("", "", nm, d))
                    if (rw >= BAR) != (ru >= BAR):
                        dep, names = ascent_depth(c["dx"], c["dy"])
                        print("      %-22s %-12s   B21 ascent depth %s  %s"
                              % ("", "", "%d" % dep if dep is not None else ">6",
                                 ", ".join(names) if names else "-"))
                holds = bool(tested) and all(windows_ok)
                results[(slice_name, eid, sub)] = dict(holds=holds, tested=tested)
                print("      %-22s ==> %s in EVERY tested window (%d tested): %s"
                      % (sub, "HOLDS" if holds else "FAILS", len(tested),
                         ", ".join("%d->%d" % w for w in tested) or "none"))

    # -------------------------------------------------- SECONDARY 2: level paths
    print("\n" + "=" * 122)
    print("SECONDARY 2 (no bar, B16) — weighted level path of each rail column in each subgroup")
    print("=" * 122)
    cols = sorted({c for _, a, b in RAILS for c in (a, b)})
    for slice_name, subs in SLICES.items():
        sl = grp[grp["group"] == slice_name]
        print("\n  slice `%s`" % slice_name)
        for sub in subs:
            sf = sl[sl["group2"] == sub]
            print("    %s" % sub)
            for c in cols:
                vals = []
                for y in [2014, 2017, 2021, 2024]:
                    v = Findex.wmean(sf[sf["year"] == y], c)
                    vals.append("%d:%s" % (y, "  n/a " if pd.isna(v) else "%6.2f" % (v * 100)))
                print("      %-22s %s" % (c, "  ".join(vals)))

    # -------------------------------------------------- REGISTERED VERDICT
    print("\n" + "=" * 122)
    print("REGISTERED VERDICT — all six rails SUBPOPULATION-INVARIANT (holding in BOTH subgroups, "
          "in EVERY tested window) in ALL THREE slices")
    print("=" * 122)
    invariant_cells, total_cells, asym = 0, 0, []
    print("  %-6s %-12s %-30s %-30s %s" % ("rail", "slice", "disadvantaged", "advantaged", "invariant"))
    for eid, ca, cb in RAILS:
        for slice_name, subs in SLICES.items():
            a = results[(slice_name, eid, subs[0])]
            b = results[(slice_name, eid, subs[1])]
            inv = a["holds"] and b["holds"]
            total_cells += 1
            invariant_cells += int(inv)
            if b["holds"] and not a["holds"]:
                asym.append((eid, slice_name, subs[0]))
            print("  %-6s %-12s %-30s %-30s %s"
                  % (eid, slice_name,
                     "%s %s" % (subs[0], "HOLDS" if a["holds"] else "fails"),
                     "%s %s" % (subs[1], "HOLDS" if b["holds"] else "fails"),
                     "YES" if inv else "no"))
    keep = invariant_cells == total_cells
    print("\n  invariant cells: %d of %d (rails x slices)" % (invariant_cells, total_cells))
    print("  ==> REGISTERED CLAIM: %s" % ("KEPT" if keep else "REJECTED — this is a DISCARD"))
    if asym:
        print("\n  THE ASYMMETRIC FAILURES the registration asked to be named — rail holds in the "
              "ADVANTAGED subgroup and fails in the DISADVANTAGED one:")
        for eid, s, sub in asym:
            print("     rail %-4s slice %-12s fails in: %s" % (eid, s, sub))
    else:
        print("\n  No rail holds in the advantaged subgroup while failing in the disadvantaged one.")
    print("\n  WORDING (B22): every number above is a CROSS-ECONOMY correlation computed inside a "
          "demographic subpopulation. Nothing here describes an individual's position within a country.")


if __name__ == "__main__":
    main()
