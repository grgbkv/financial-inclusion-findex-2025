"""E69 (pre-registered 2026-09-04) — agenda item 21.2: the six rails re-ruled with the LOG-ODDS
TWIN as the primary statistic, under E67's verdict rule.

OBJECT MEASURED (B22): CROSS-ECONOMY variation. Every number is a correlation across developing
panel economies of one economy's change with another's. Nothing describes within-country position.

CONSTRUCTION: E67's exactly (B24 clause 2) — frame pan_dev / group=="all"; per rail and window the
economies reporting BOTH columns at BOTH wave ends and carrying a 2024 adult-population weight;
WEIGHT = 2024 adult population in EVERY window. Declared construction check: the recomputed pp r_w
must reproduce E28's/E30's published weighted table to +-0.01 in all eighteen cells AND reproduce
E67's n in every cell.

PRIMARY (B14 all-windows): the statistic is the LOG-ODDS CHANGE logit(p_t1) - logit(p_t0), p clipped
to [0.1%, 99.9%]. A window passes iff r_w >= +0.30 AND r_u >= +0.30 on that statistic.
REGISTERED SIGN (B15): POSITIVE. |r| >= 0.30 on the negative side is OPPOSING, never partial support.

STATUS RULE (E67's, with one registered tightening):
  every tested window passes                        -> keep-general
  EXACTLY ONE tested window passes, none opposing   -> keep-window     <-- the tightening (B24)
  >1 but not all pass, none opposing                -> keep-partial
  a tested window opposes at magnitude              -> keep-window, window named
  none passes both lenses                           -> B9/B11 single-lens branch, else discard

ASYMMETRY CLAUSE (registered, and the part that is not peeked): where the twin ruling is STRICTER
than E67's pp ruling it is written into findings.tsv (B13 makes the pp statistic the artifact);
where it is MORE GENEROUS the row keeps its current stricter status and the discrepancy is reported
and not acted on.

B13 TRIGGER CONDITION, tested rather than assumed: for each cell the population-weighted mean level
of both columns at both wave ends on that cell's own economy set. The trigger is met where BOTH ends
of AT LEAST ONE column sit below 25pp or above 75pp. Cells where it is not met are ruled on anyway
and flagged.

PEEK DISCLOSED: E67 printed lw/lu for all eighteen cells in e67_run.txt. This experiment is a RULING
under a stated rule, not a discovery, and lands as `keep-exploratory` if it matches its registered
landing zones (E1 -> keep-window; E13's demotion hardens).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
BAR = 0.30
NBOOT = 2000
RNG = np.random.default_rng(20260904)

RAILS = [
    ("E1", "mobileaccount_t_d", "fin17a_17a1_d", "E28", "keep-partial"),
    ("E10", "fin32_acc", "fin17a_17a1_d", "E28", "keep-partial"),
    ("E12", "g20_any", "fin17a_17a1_d", "E28", "keep-partial"),
    ("E11", "fin22a_22a1_22g_d", "fin17a_17a1_d", "E30", "keep-partial"),
    ("E13", "fiaccount_t_d", "mobileaccount_t_d", "E30", "keep-window"),
    ("E14", "mobileaccount_t_d", "g20_any", "E30", "keep-general"),
]

PUBLISHED = {
    ("E1", (2014, 2017)): (-0.048, 54), ("E1", (2017, 2021)): (+0.454, 57), ("E1", (2021, 2024)): (+0.719, 58),
    ("E10", (2014, 2017)): (+0.155, 77), ("E10", (2017, 2021)): (+0.678, 77), ("E10", (2021, 2024)): (+0.791, 71),
    ("E12", (2014, 2017)): (-0.248, 77), ("E12", (2017, 2021)): (+0.685, 77), ("E12", (2021, 2024)): (+0.370, 76),
    ("E11", (2014, 2017)): (-0.181, 77), ("E11", (2017, 2021)): (+0.616, 77), ("E11", (2021, 2024)): (+0.403, 76),
    ("E13", (2014, 2017)): (-0.393, 54), ("E13", (2017, 2021)): (+0.509, 57), ("E13", (2021, 2024)): (+0.435, 59),
    ("E14", (2014, 2017)): (+0.520, 54), ("E14", (2017, 2021)): (+0.871, 57), ("E14", (2021, 2024)): (+0.600, 58),
}

# E67's pp ruling, from e67_run.txt — the comparison ruling, not a bar.
E67_PP = {"E1": "keep-partial", "E10": "keep-partial", "E12": "keep-partial",
          "E11": "keep-partial", "E13": "keep-window", "E14": "keep-general"}
STRICTNESS = {"keep-general": 4, "keep-partial": 3, "keep-window": 2,
              "keep-weighted": 1, "keep-unweighted": 1, "keep-general-weighted": 1,
              "keep-general-unweighted": 1, "discard-weighted": 0, "discard": 0}


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    if m.sum() < 10:
        return np.nan
    a, b = x[m], y[m]
    if a.std() == 0 or b.std() == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def logodds(p_pp):
    q = np.clip(np.asarray(p_pp, dtype=float) / 100.0, 0.001, 0.999)
    return np.log(q / (1 - q))


def boot_ci(x, y, w, lens):
    xx, yy, ww = x.to_numpy(), y.to_numpy(), w.to_numpy()
    n = len(xx)
    out = []
    for _ in range(NBOOT):
        i = RNG.integers(0, n, n)
        xs, ys, ws = xx[i], yy[i], ww[i]
        if lens == "w":
            if ws.sum() <= 0:
                continue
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


def greedy_depth(x, y, w, lens, direction, maxd=6):
    cur = list(x.index)
    removed = []
    for d in range(maxd + 1):
        r = wcorr(x.reindex(cur), y.reindex(cur), w.reindex(cur)) if lens == "w" \
            else ucorr(x.reindex(cur), y.reindex(cur))
        if pd.isna(r):
            return None, removed
        if direction == "down" and r < BAR:
            return d, removed
        if direction == "up" and r >= BAR:
            return d, removed
        if d == maxd:
            return None, removed
        pool = (sorted(cur, key=lambda e: -w[e])[:10] if direction == "down" else cur)
        best_e, best_r = None, None
        for e in pool:
            k = [i for i in cur if i != e]
            r1 = wcorr(x.reindex(k), y.reindex(k), w.reindex(k)) if lens == "w" \
                else ucorr(x.reindex(k), y.reindex(k))
            if pd.isna(r1):
                continue
            if best_r is None or (direction == "down" and r1 < best_r) or \
               (direction == "up" and r1 > best_r):
                best_e, best_r = e, r1
        if best_e is None:
            return None, removed
        cur.remove(best_e)
        removed.append(best_e)
    return None, removed


def cell(a, b, y0, y1):
    econ = [e for e in a.index
            if e in b.index
            and pd.notna(a.at[e, y0]) and pd.notna(a.at[e, y1])
            and pd.notna(b.at[e, y0]) and pd.notna(b.at[e, y1])
            and pd.notna(a.at[e, "pop"])]
    if len(econ) < 10:
        return None
    dx = pd.Series([a.at[e, y1] - a.at[e, y0] for e in econ], index=econ)
    dy = pd.Series([b.at[e, y1] - b.at[e, y0] for e in econ], index=econ)
    lx = pd.Series(logodds([a.at[e, y1] for e in econ]) - logodds([a.at[e, y0] for e in econ]), index=econ)
    ly = pd.Series(logodds([b.at[e, y1] for e in econ]) - logodds([b.at[e, y0] for e in econ]), index=econ)
    w = pd.Series([a.at[e, "pop"] for e in econ], index=econ)
    lv = {}
    for nm, tb in (("x", a), ("y", b)):
        for yy in (y0, y1):
            v = np.array([tb.at[e, yy] for e in econ], dtype=float)
            lv[(nm, yy)] = float(np.average(v, weights=w.to_numpy()))
    return dict(econ=econ, dx=dx, dy=dy, lx=lx, ly=ly, w=w, lv=lv)


def main():
    fx = Findex()
    print("=" * 108)
    print("E69 — agenda item 21.2: the six rails re-ruled with the LOG-ODDS TWIN as the primary")
    print("      statistic, on E28's and E30's ORIGINAL economy sets (E67's construction exactly)")
    print("=" * 108)

    print("\nCONSTRUCTION CHECK (declared in advance): recomputed pp r_w vs E28/E30's published table")
    print("-" * 108)
    print(f"{'rail':5s} {'window':12s} {'published':>10s} {'n_pub':>6s} {'recomputed':>11s} {'n':>5s} {'|dev|':>7s}  ok")
    cells, maxdev, nok = {}, 0.0, True
    for rid, cx, cy, _s, _st in RAILS:
        a = fx.country_panel(fx.pan_dev, cx, YEARS)
        b = fx.country_panel(fx.pan_dev, cy, YEARS)
        for (y0, y1) in WINDOWS:
            c = cell(a, b, y0, y1)
            cells[(rid, (y0, y1))] = c
            if c is None:
                print(f"{rid:5s} {f'{y0}->{y1}':12s} {'NO CELL':>11s}")
                nok = False
                continue
            rw = wcorr(c["dx"], c["dy"], c["w"])
            pub, npub = PUBLISHED[(rid, (y0, y1))]
            dev = abs(rw - pub)
            maxdev = max(maxdev, dev)
            same_n = len(c["econ"]) == npub
            nok = nok and same_n and dev <= 0.01
            print(f"{rid:5s} {f'{y0}->{y1}':12s} {pub:>+10.3f} {npub:>6d} {rw:>+11.3f} "
                  f"{len(c['econ']):>5d} {dev:>7.3f}  {'OK' if (dev<=0.01 and same_n) else '**MISMATCH**'}")
    print(f"\n  max |deviation| {maxdev:.4f} (tolerance 0.010), every n identical: {nok} -> "
          f"{'CONSTRUCTION REPRODUCED' if nok else 'CONSTRUCTION FAILS'}")

    print("\n" + "=" * 108)
    print("B13 TRIGGER DIAGNOSTIC — population-weighted wave-end LEVELS on each cell's own set (B16)")
    print("  trigger met where BOTH ends of AT LEAST ONE column sit below 25pp or above 75pp")
    print("=" * 108)
    print(f"{'rail':5s} {'window':12s} {'x col':22s} {'x t0':>7s} {'x t1':>7s} "
          f"{'y col':22s} {'y t0':>7s} {'y t1':>7s}  trigger")
    trig = {}
    for rid, cx, cy, _s, _st in RAILS:
        for (y0, y1) in WINDOWS:
            c = cells[(rid, (y0, y1))]
            if c is None:
                continue
            x0, x1 = c["lv"][("x", y0)], c["lv"][("x", y1)]
            yy0, yy1 = c["lv"][("y", y0)], c["lv"][("y", y1)]
            def far(p, q):
                return (p < 25 and q < 25) or (p > 75 and q > 75)
            t = far(x0, x1) or far(yy0, yy1)
            trig[(rid, (y0, y1))] = t
            print(f"{rid:5s} {f'{y0}->{y1}':12s} {cx:22s} {x0:>7.1f} {x1:>7.1f} "
                  f"{cy:22s} {yy0:>7.1f} {yy1:>7.1f}  {'MET' if t else 'not met'}")

    print("\n" + "=" * 108)
    print("THE RULING — log-odds twin as the primary, pp printed beside it")
    print("=" * 108)
    rows = []
    for rid, cx, cy, src, cur in RAILS:
        print(f"\n### {rid}  (promoted by {src}; status today {cur})   d {cx}  ~  d {cy}")
        print(f"{'window':11s} {'TWIN r_w':>9s} {'TWIN r_u':>9s} {'pp r_w':>8s} {'pp r_u':>8s} "
              f"{'n':>4s} {'neff':>6s} {'CI_w(twin)':>18s} {'CI_u(twin)':>18s} {'dtop5':>7s} "
              f"{'LOO (B12)':>24s} {'B13':>7s} pass")
        per = {}
        for (y0, y1) in WINDOWS:
            c = cells[(rid, (y0, y1))]
            if c is None:
                per[(y0, y1)] = None
                print(f"{f'{y0}->{y1}':11s}  NOT TESTED (no cell)")
                continue
            lw, lu = wcorr(c["lx"], c["ly"], c["w"]), ucorr(c["lx"], c["ly"])
            rw, ru = wcorr(c["dx"], c["dy"], c["w"]), ucorr(c["dx"], c["dy"])
            nef = kish(c["w"])
            ciw, ciu = boot_ci(c["lx"], c["ly"], c["w"], "w"), boot_ci(c["lx"], c["ly"], c["w"], "u")
            g6 = fx.gate_jackknife(c["lx"], c["ly"], c["w"])
            le, ld = loo_named(c["lx"], c["ly"], c["w"])
            ok = bool(lw >= BAR and lu >= BAR)
            opp = bool(lw <= -BAR or lu <= -BAR)
            per[(y0, y1)] = dict(lw=lw, lu=lu, rw=rw, ru=ru, n=len(c["econ"]), neff=nef,
                                 dt=g6.get("r_droptop"), pas=ok, opp=opp)
            print(f"{f'{y0}->{y1}':11s} {lw:>+9.3f} {lu:>+9.3f} {rw:>+8.3f} {ru:>+8.3f} "
                  f"{len(c['econ']):>4d} {nef:>6.2f} [{ciw[0]:>+6.3f},{ciw[1]:>+6.3f}] "
                  f"[{ciu[0]:>+6.3f},{ciu[1]:>+6.3f}] {g6['r_droptop']:>+7.3f} "
                  f"{le[:16]+' '+format(ld,'+.3f'):>24s} "
                  f"{'MET' if trig[(rid,(y0,y1))] else 'no':>7s} "
                  f"{'PASS' if ok else ('OPPOSE' if opp else 'fail')}")
        for k, v in per.items():
            if v is None:
                continue
            if (v["lw"] >= BAR) != (v["lu"] >= BAR):
                c = cells[(rid, k)]
                df_, fn = greedy_depth(c["lx"], c["ly"], c["w"], "w", "down")
                du, un = greedy_depth(c["lx"], c["ly"], c["w"], "u", "up")
                print(f"   B21 {k[0]}->{k[1]}: fragility depth {df_} {fn} ; ascent depth {du} {un}")
            if np.sign(v["lw"]) != np.sign(v["rw"]) or np.sign(v["lu"]) != np.sign(v["ru"]):
                print(f"   B13 {k[0]}->{k[1]}: TWIN AND pp DISAGREE IN SIGN "
                      f"(pp {v['rw']:+.3f}/{v['ru']:+.3f} vs twin {v['lw']:+.3f}/{v['lu']:+.3f})"
                      f" -> the pp version is the artifact"
                      f"{'' if trig[(rid,k)] else '  [NOTE: B13 trigger NOT met on this cell]'}")

        tested = [k for k, v in per.items() if v is not None]
        passes = [k for k in tested if per[k]["pas"]]
        opposing = [k for k in tested if per[k]["opp"]]
        pw = [k for k in tested if per[k]["lw"] >= BAR]
        pu = [k for k in tested if per[k]["lu"] >= BAR]
        if opposing:
            status = "keep-window"
            why = "a tested window OPPOSES at magnitude: " + ", ".join(
                f"{a}->{b} (r_w {per[(a,b)]['lw']:+.3f} / r_u {per[(a,b)]['lu']:+.3f})" for a, b in opposing)
        elif len(passes) == len(tested) and tested:
            status, why = "keep-general", "every tested window passes on both lenses"
        elif len(passes) == 1:
            status = "keep-window"
            why = ("exactly ONE tested window passes (" + f"{passes[0][0]}->{passes[0][1]}"
                   + "), none opposing — the registered tightening of E67's rule")
        elif passes:
            status = "keep-partial"
            why = ("carried by " + ", ".join(f"{a}->{b}" for a, b in passes) + "; fails without opposing in "
                   + ", ".join(f"{a}->{b}" for a, b in tested if (a, b) not in passes))
        else:
            if len(pw) == len(tested) and tested:
                status, why = "keep-general-weighted", "every tested window passes WEIGHTED only"
            elif len(pu) == len(tested) and tested:
                status, why = "keep-general-unweighted", "every tested window passes UNWEIGHTED only"
            elif pw and not pu:
                status, why = "keep-weighted", "weighted lens only, in " + ", ".join(f"{a}->{b}" for a, b in pw)
            elif pu and not pw:
                status, why = "keep-unweighted", "unweighted lens only, in " + ", ".join(f"{a}->{b}" for a, b in pu)
            elif pw or pu:
                status, why = "discard-weighted", "the lenses disagree and no window passes both"
            else:
                status, why = "discard", "no tested window passes on either lens"
        print(f"   B23 pass count: {len(passes)} of {len(tested)} tested windows "
              f"(of which {len(tested)} multi-window: {len(tested) > 1})")
        print(f"   >>> TWIN RULING: {status}   [{why}]")
        rows.append((rid, status, len(passes), len(tested), why))

    print("\n" + "=" * 108)
    print("THE ASYMMETRY CLAUSE — what is written into findings.tsv, and what is only reported")
    print("=" * 108)
    print(f"{'rail':5s} {'E67 pp ruling':16s} {'twin ruling':24s} {'direction':12s}  action")
    actions = {}
    for rid, status, np_, nt, _w in rows:
        old, new = E67_PP[rid], status
        so, sn = STRICTNESS.get(old, 0), STRICTNESS.get(new, 0)
        if sn < so:
            direc, act = "STRICTER", f"WRITTEN: {old} -> {new}"
        elif sn > so:
            direc, act = "more generous", f"reported only; row stays {old}"
        else:
            direc, act = "same", f"no change ({old})"
        actions[rid] = act
        print(f"{rid:5s} {old:16s} {new:24s} {direc:12s}  {act}")

    print("\n" + "=" * 108)
    print("VERDICT vs the landing zones registered by the 2026-09-03 addendum (item 21.2)")
    print("=" * 108)
    expect = {"E1": "keep-window", "E13": "harden"}
    for rid, status, _n, _t, _w in rows:
        if rid in expect:
            if rid == "E1":
                m = status == "keep-window"
            else:
                m = STRICTNESS.get(status, 0) <= STRICTNESS.get("keep-window", 2)
            print(f"  {rid}: expected {expect[rid]:12s} -> ruled {status:22s} "
                  f"{'MATCH' if m else 'DEPARTURE'}")
        else:
            print(f"  {rid}: no landing zone registered -> ruled {status}")
    print("\nPEEK DISCLOSED: e67_run.txt already printed lw/lu for all eighteen cells. This is a")
    print("RULING under a stated rule, not a discovery; verdict class keep-exploratory if it lands.")


if __name__ == "__main__":
    main()
