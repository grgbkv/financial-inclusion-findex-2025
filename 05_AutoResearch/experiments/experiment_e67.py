"""E67 (pre-registered 2026-09-03) — agenda item 19.1: the six `keep-general` rails re-audited at the
standard now in force, on E28's and E30's ORIGINAL economy sets.

OBJECT MEASURED (B22): CROSS-ECONOMY variation. Every number is a correlation across developing panel
economies of one economy's delta with another's delta. Nothing here describes within-country position.

CONSTRUCTION (B24 clause 2 — the promotion's own sets, not a later experiment's):
  frame pan_dev / group=="all"; per rail and window the economies reporting BOTH columns at BOTH wave
  ends and carrying a 2024 adult-population weight; WEIGHT = 2024 adult population in EVERY window.

PRIMARY (B14 all-windows). A window passes iff r_w >= +0.30 AND r_u >= +0.30.
REGISTERED SIGN (B15): POSITIVE. A window at |r| >= 0.30 on the negative side is OPPOSING, never
partial support.
  every tested window passes                          -> keep-general (retained)
  some but not all, no window opposing at magnitude   -> keep-partial (B24)
  a tested window opposing at magnitude               -> keep-window (demotion), window named
  no window passes                                    -> discard
  lenses disagreeing on the rail as a whole           -> B9/B11 lens-named status

EXPECTED LANDING ZONES, registered by the 2026-09-02 agenda addendum a cycle in advance:
  E14 keep-general; E1/E10/E11/E12 keep-partial; E13 demoted.

CONSTRUCTION CHECK declared in advance: the recomputed r_w must reproduce E28's and E30's published
weighted table to +-0.01 in all eighteen cells, else the construction is wrong and that is the output.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
BAR = 0.30
NBOOT = 2000
RNG = np.random.default_rng(20260903)

RAILS = [
    ("E1", "mobileaccount_t_d", "fin17a_17a1_d", "E28"),
    ("E10", "fin32_acc", "fin17a_17a1_d", "E28"),
    ("E12", "g20_any", "fin17a_17a1_d", "E28"),
    ("E11", "fin22a_22a1_22g_d", "fin17a_17a1_d", "E30"),
    ("E13", "fiaccount_t_d", "mobileaccount_t_d", "E30"),
    ("E14", "mobileaccount_t_d", "g20_any", "E30"),
]

# E28's and E30's PUBLISHED weighted table (RESEARCH_LOG.md 2026-08-02 / 2026-08-03), used only as
# the declared construction check.
PUBLISHED = {
    ("E1", (2014, 2017)): (-0.048, 54), ("E1", (2017, 2021)): (+0.454, 57), ("E1", (2021, 2024)): (+0.719, 58),
    ("E10", (2014, 2017)): (+0.155, 77), ("E10", (2017, 2021)): (+0.678, 77), ("E10", (2021, 2024)): (+0.791, 71),
    ("E12", (2014, 2017)): (-0.248, 77), ("E12", (2017, 2021)): (+0.685, 77), ("E12", (2021, 2024)): (+0.370, 76),
    ("E11", (2014, 2017)): (-0.181, 77), ("E11", (2017, 2021)): (+0.616, 77), ("E11", (2021, 2024)): (+0.403, 76),
    ("E13", (2014, 2017)): (-0.393, 54), ("E13", (2017, 2021)): (+0.509, 57), ("E13", (2021, 2024)): (+0.435, 59),
    ("E14", (2014, 2017)): (+0.520, 54), ("E14", (2017, 2021)): (+0.871, 57), ("E14", (2021, 2024)): (+0.600, 58),
}


# ------------------------------------------------------------------ statistics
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
    """B12: the single largest leave-one-economy-out effect on r_w, economy named."""
    r0 = wcorr(x, y, w)
    best, bd = None, 0.0
    for e in x.index:
        k = [i for i in x.index if i != e]
        r1 = wcorr(x.reindex(k), y.reindex(k), w.reindex(k))
        if pd.notna(r1) and abs(r1 - r0) > abs(bd):
            best, bd = e, r1 - r0
    return best, bd


def greedy_depth(x, y, w, lens, direction, maxd=6):
    """B21. direction='down': fewest greedy removals of LARGE economies driving r_w below the bar
    (fragility). direction='up': fewest greedy removals (any economy) driving r_u above the bar
    (ascent). Returns (depth, [names]) or (None, [names_tried])."""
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


# ------------------------------------------------------------------ the cell
def build(fx, ca, cb):
    """Wide tables on E28/E30's construction: pp values, weight = 2024 adult population."""
    a = fx.country_panel(fx.pan_dev, ca, YEARS)
    b = fx.country_panel(fx.pan_dev, cb, YEARS)
    return a, b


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
    return dict(econ=econ, dx=dx, dy=dy, lx=lx, ly=ly, w=w)


# ------------------------------------------------------------------ run
def main():
    fx = Findex()
    print("=" * 100)
    print("E67 — agenda item 19.1: the six keep-general rails at the standard now in force,")
    print("      on E28's and E30's ORIGINAL economy sets (weight = 2024 adult population, all windows)")
    print("=" * 100)

    # ---- 2011 availability, printed rather than silently omitted (B2 note in the registration)
    print("\n2011 AVAILABILITY — why the audit tests three windows and not four")
    print("-" * 100)
    cols = sorted({c for _, x, y, _ in RAILS for c in (x, y)})
    hdr = "  ".join(f"{y:>6}" for y in YEARS)
    print(f"{'column':26s}  {hdr}")
    for c in cols:
        n = [int(fx.pan_dev.loc[fx.pan_dev['year'] == y, c].notna().sum()) for y in YEARS]
        print(f"{c:26s}  " + "  ".join(f"{v:6d}" for v in n))
    print("\n  Four of the six rails' x-columns report ZERO developing-panel economies in 2011, so no")
    print("  2011->2014 delta can be formed for E1, E10, E12, E11, E13 or E14. The thinnest transition")
    print("  in the repo is UNREACHABLE for the ledger's spine. Windows tested: 2014->17, 2017->21, 2021->24.")

    # ---- construction check
    print("\n" + "=" * 100)
    print("CONSTRUCTION CHECK (declared in advance): recomputed r_w vs E28/E30's published table")
    print("=" * 100)
    print(f"{'rail':5s} {'window':12s} {'published':>10s} {'n_pub':>6s} {'recomputed':>11s} {'n':>5s} {'|dev|':>7s}  ok")
    cells, maxdev, alln = {}, 0.0, True
    for rid, cx, cy, _src in RAILS:
        a, b = build(fx, cx, cy)
        for (y0, y1) in WINDOWS:
            c = cell(a, b, y0, y1)
            cells[(rid, (y0, y1))] = c
            if c is None:
                print(f"{rid:5s} {f'{y0}->{y1}':12s} {'':>10s} {'':>6s} {'NO CELL':>11s}")
                alln = False
                continue
            rw = wcorr(c["dx"], c["dy"], c["w"])
            pub, npub = PUBLISHED[(rid, (y0, y1))]
            dev = abs(rw - pub)
            maxdev = max(maxdev, dev)
            ok = "OK" if dev <= 0.01 and len(c["econ"]) == npub else ("r-ok/n-differs" if dev <= 0.01 else "**MISMATCH**")
            if dev > 0.01 or len(c["econ"]) != npub:
                alln = False
            print(f"{rid:5s} {f'{y0}->{y1}':12s} {pub:>+10.3f} {npub:>6d} {rw:>+11.3f} {len(c['econ']):>5d} {dev:>7.3f}  {ok}")
    print(f"\n  max |deviation| from the published weighted table: {maxdev:.4f}  "
          f"(declared tolerance 0.010) -> {'CONSTRUCTION REPRODUCED' if maxdev <= 0.01 else 'CONSTRUCTION FAILS'}")
    if not alln:
        print("  (n differences, where present, are printed above and carried into the verdict discussion)")

    # ---- the audit proper
    print("\n" + "=" * 100)
    print("THE AUDIT — both lenses, every tested window, with the standing inference obligations")
    print("=" * 100)
    rows = []
    for rid, cx, cy, src in RAILS:
        print(f"\n### {rid}  (promoted by {src})   d {cx}  ~  d {cy}")
        print(f"{'window':11s} {'r_w':>7s} {'r_u':>7s} {'n':>4s} {'neff':>6s} "
              f"{'CI_w':>18s} {'CI_u':>18s} {'droptop5':>9s} {'ret':>5s} {'LOO (B12)':>26s} {'lo_w':>7s} {'lo_u':>7s} pass")
        per = {}
        for (y0, y1) in WINDOWS:
            c = cells[(rid, (y0, y1))]
            if c is None:
                per[(y0, y1)] = None
                print(f"{f'{y0}->{y1}':11s}  NOT TESTED (no cell)")
                continue
            rw = wcorr(c["dx"], c["dy"], c["w"])
            ru = ucorr(c["dx"], c["dy"])
            lw = wcorr(c["lx"], c["ly"], c["w"])
            lu = ucorr(c["lx"], c["ly"])
            nef = kish(c["w"])
            ciw = boot_ci(c["dx"], c["dy"], c["w"], "w")
            ciu = boot_ci(c["dx"], c["dy"], c["w"], "u")
            g6 = fx.gate_jackknife(c["dx"], c["dy"], c["w"])
            ret = (g6["r_droptop"] / rw) if (g6.get("r_droptop") is not None and rw) else np.nan
            loo_e, loo_d = loo_named(c["dx"], c["dy"], c["w"])
            ok = bool(rw >= BAR and ru >= BAR)
            opp = bool((rw <= -BAR) or (ru <= -BAR))
            per[(y0, y1)] = dict(rw=rw, ru=ru, lw=lw, lu=lu, n=len(c["econ"]), neff=nef,
                                 ciw=ciw, ciu=ciu, dt=g6.get("r_droptop"), ret=ret,
                                 loo=(loo_e, loo_d), pas=ok, opp=opp)
            print(f"{f'{y0}->{y1}':11s} {rw:>+7.3f} {ru:>+7.3f} {len(c['econ']):>4d} {nef:>6.2f} "
                  f"[{ciw[0]:>+6.3f},{ciw[1]:>+6.3f}] [{ciu[0]:>+6.3f},{ciu[1]:>+6.3f}] "
                  f"{g6['r_droptop']:>+9.3f} {ret:>5.2f} {loo_e[:18]+' '+format(loo_d,'+.3f'):>26s} "
                  f"{lw:>+7.3f} {lu:>+7.3f} {'PASS' if ok else ('OPPOSE' if opp else 'fail')}")

        # B21 depths on lens-split cells; B13 twin reversals
        for (y0, y1), v in per.items():
            if v is None:
                continue
            split = (v["rw"] >= BAR) != (v["ru"] >= BAR)
            if split:
                c = cells[(rid, (y0, y1))]
                df_, fn = greedy_depth(c["dx"], c["dy"], c["w"], "w", "down")
                du, un = greedy_depth(c["dx"], c["dy"], c["w"], "u", "up")
                print(f"   B21 {y0}->{y1}: fragility depth (r_w below bar) = {df_} {fn} ; "
                      f"ascent depth (r_u above bar) = {du} {un}")
            if np.sign(v["lw"]) != np.sign(v["rw"]) or np.sign(v["lu"]) != np.sign(v["ru"]):
                print(f"   B13-ext {y0}->{y1}: LOG-ODDS TWIN REVERSES SIGN "
                      f"(pp {v['rw']:+.3f}/{v['ru']:+.3f} vs log-odds {v['lw']:+.3f}/{v['lu']:+.3f}) "
                      f"-> the pp version is the artifact")

        tested = [k for k, v in per.items() if v is not None]
        passes = [k for k in tested if per[k]["pas"]]
        opposing = [k for k in tested if per[k]["opp"]]
        # lens-only verdicts, for the B9/B11 branch
        pw = [k for k in tested if per[k]["rw"] >= BAR]
        pu = [k for k in tested if per[k]["ru"] >= BAR]

        if opposing:
            status = "keep-window"
            why = ("a tested window OPPOSES at magnitude: "
                   + ", ".join(f"{a}->{b} (r_w {per[(a,b)]['rw']:+.3f} / r_u {per[(a,b)]['ru']:+.3f})"
                               for a, b in opposing))
        elif len(passes) == len(tested) and tested:
            status = "keep-general"
            why = "every tested window passes on both lenses"
        elif passes:
            status = "keep-partial"
            why = ("carried by " + ", ".join(f"{a}->{b}" for a, b in passes)
                   + "; fails (without opposing) in "
                   + ", ".join(f"{a}->{b}" for a, b in tested if (a, b) not in passes))
        else:
            # nothing passes on both lenses -> is it a single-lens keep? (B9/B11)
            if len(pw) == len(tested) and tested:
                status, why = "keep-general-weighted", "every tested window passes WEIGHTED only"
            elif len(pu) == len(tested) and tested:
                status, why = "keep-general-unweighted", "every tested window passes UNWEIGHTED only"
            elif pw and not pu:
                status, why = "keep-weighted", "weighted lens only, in " + ", ".join(f"{a}->{b}" for a, b in pw)
            elif pu and not pw:
                status, why = "keep-unweighted", "unweighted lens only, in " + ", ".join(f"{a}->{b}" for a, b in pu)
            elif pw or pu:
                status, why = "discard-weighted", ("the lenses disagree and no window passes both: weighted "
                                                   + ",".join(f"{a}->{b}" for a, b in pw) + " / unweighted "
                                                   + ",".join(f"{a}->{b}" for a, b in pu))
            else:
                status, why = "discard", "no tested window passes on either lens"
        multi = len(tested)
        rows.append((rid, status, len(passes), len(tested), multi, why))
        print(f"   B23 pass count: {len(passes)} of {len(tested)} tested windows "
              f"(of which {multi} rails-windows testable; this rail is multi-window: {multi > 1})")
        print(f"   >>> STATUS: {status}   [{why}]")

    # ---- verdict table against the registered landing zones
    print("\n" + "=" * 100)
    print("VERDICT vs the landing zones registered by the 2026-09-02 agenda addendum")
    print("=" * 100)
    expect = {"E14": "keep-general", "E1": "keep-partial", "E10": "keep-partial",
              "E11": "keep-partial", "E12": "keep-partial", "E13": "DEMOTED"}
    print(f"{'rail':5s} {'expected':16s} {'audited':26s} {'passes':>8s}  match")
    for rid, status, np_, nt, _m, _w in rows:
        exp = expect[rid]
        match = (status == exp) or (exp == "DEMOTED" and status in
                                    ("keep-window", "discard", "discard-weighted",
                                     "keep-weighted", "keep-unweighted"))
        print(f"{rid:5s} {exp:16s} {status:26s} {f'{np_}/{nt}':>8s}  {'YES' if match else 'NO — DEPARTURE'}")

    print("\n2014->17's role, as the item requires: it is counted as TESTED wherever the columns support")
    print("it. E28's dispersion argument is reported by E68 on a family the ledger did not choose; under")
    print("B24 clause 4 it explains a failure and does not license a promotion.")
    print("\nB24 clause 4: this is a correction to the LEDGER, not to the world. No number E28 or E30")
    print("printed is contradicted; what changes is which sentence the ledger is entitled to write.")


if __name__ == "__main__":
    main()
