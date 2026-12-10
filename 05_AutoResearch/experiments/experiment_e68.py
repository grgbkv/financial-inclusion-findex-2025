"""E68 (pre-registered 2026-09-03) — agenda item 20.2: is 2014->2017 a WEAK WINDOW as a property of
the data, on a family the ledger did not choose?

OBJECT MEASURED (B22): CROSS-ECONOMY variation. Every statistic is a cross-economy correlation or a
cross-economy dispersion computed inside one wave transition. No within-country statement is made.

FAMILY, fixed by a rule before any correlation was computed: every country-file column that is
numeric and share-valued (all observed values in [0,1]) and reported by >= 50 developing-panel
economies in EACH of 2014, 2017, 2021 and 2024. 58 columns; the anchor is removed leaving 57. Not
curated afterwards -- near-duplicates stay in, because removing them would be a choice made with the
answers in view.

ANCHOR: account_t_d. Declared risk: E64 SECONDARY 1 showed anchor choice inverts readings in this
repo, so the registered anchor-robustness secondary re-runs the primary against g20_any and
fin17a_17a1_d and the primary keeps only if the ranking holds on ALL THREE anchors.

PRIMARY: per window, mean |r| across the family, each lens separately. |r| and not signed r, because
the hypothesis is about SIGNAL STRENGTH and the family's signs are not aligned.
REGISTERED SIGN (B15): 2014->17 is the LOWEST of the three. 2014->17 highest is the OPPOSITE pattern.
KEEP iff on BOTH lenses: (i) 2014->17 lowest; (ii) gap to next-lowest >= 0.05; (iii) p_perm <= 0.05;
(iv) survives the anchor-robustness secondary on all three anchors. Any failure -> discard.

PERMUTATION NULL: within each column independently shuffle the three window r values, 2000 draws,
seed fixed. T = mean|r|(2017->21 and 2021->24 pooled) - mean|r|(2014->17); p = P(T_perm >= T_obs).

SECONDARY 1 (item 20.1): per-column cross-economy SD of delta by window. Registered sign 2014->17
lowest; bar: lowest AND >= 10% below the next lowest.
SECONDARY 2: the same window means over the ledger's own six rails -- DECLARED SELECTION-CONTAMINATED.
  The 2021->24 column is uninterpretable; the only licensed comparison is 2014->17 vs 2017->21.
SECONDARY 3 (B2 breadth cell): 2011->2014, the thinnest transition (29 ledger mentions), on the
  sub-family that also reports >= 50 economies in 2011 -- 5 columns after the anchor. Declared
  underpowered in advance, no bar, excluded from the primary verdict by construction.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
W11 = (2011, 2014)
FLOOR = 50
NPERM = 2000
GAP_BAR = 0.05
P_BAR = 0.05
SD_BAR = 0.10
RNG = np.random.default_rng(20260903)

ANCHORS = ["account_t_d", "g20_any", "fin17a_17a1_d"]

LEDGER_RAILS = [
    ("E1", "mobileaccount_t_d", "fin17a_17a1_d"),
    ("E10", "fin32_acc", "fin17a_17a1_d"),
    ("E12", "g20_any", "fin17a_17a1_d"),
    ("E11", "fin22a_22a1_22g_d", "fin17a_17a1_d"),
    ("E13", "fiaccount_t_d", "mobileaccount_t_d"),
    ("E14", "mobileaccount_t_d", "g20_any"),
]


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


def family(fx, waves, floor=FLOOR):
    """The rule. Returns the sorted column list."""
    d = fx.pan_dev
    out = []
    for c in d.select_dtypes(include=[np.number]).columns:
        if c in ("year", "pop_adult"):
            continue
        v = d[c].dropna()
        if v.empty or v.min() < 0 or v.max() > 1:
            continue
        if all(int(d.loc[d["year"] == y, c].notna().sum()) >= floor for y in waves):
            out.append(c)
    return sorted(out)


def panels(fx, cols):
    return {c: fx.country_panel(fx.pan_dev, c, YEARS) for c in cols}


def dcell(pa, pb, y0, y1):
    """Balanced pairwise cell (B20); weight = 2024 adult population."""
    econ = [e for e in pa.index
            if e in pb.index
            and pd.notna(pa.at[e, y0]) and pd.notna(pa.at[e, y1])
            and pd.notna(pb.at[e, y0]) and pd.notna(pb.at[e, y1])
            and pd.notna(pa.at[e, "pop"])]
    if len(econ) < 10:
        return None
    dx = pd.Series([pa.at[e, y1] - pa.at[e, y0] for e in econ], index=econ)
    dy = pd.Series([pb.at[e, y1] - pb.at[e, y0] for e in econ], index=econ)
    lx = pd.Series(logodds([pa.at[e, y1] for e in econ]) - logodds([pa.at[e, y0] for e in econ]), index=econ)
    ly = pd.Series(logodds([pb.at[e, y1] for e in econ]) - logodds([pb.at[e, y0] for e in econ]), index=econ)
    w = pd.Series([pa.at[e, "pop"] for e in econ], index=econ)
    return dx, dy, lx, ly, w


def rmatrix(P, cols, anchor, windows, drop_top=0, twin="pp"):
    """r per column per window. Returns (DataFrame r_w, DataFrame r_u, DataFrame n, DataFrame neff)."""
    rw, ru, nn, ne = {}, {}, {}, {}
    pa = P[anchor]
    for c in cols:
        if c == anchor:
            continue
        row_w, row_u, row_n, row_e = {}, {}, {}, {}
        for (y0, y1) in windows:
            got = dcell(pa, P[c], y0, y1)
            if got is None:
                row_w[(y0, y1)] = row_u[(y0, y1)] = np.nan
                row_n[(y0, y1)] = 0
                row_e[(y0, y1)] = np.nan
                continue
            dx, dy, lx, ly, w = got
            if twin == "logodds":
                dx, dy = lx, ly
            if drop_top:
                keep = w.sort_values(ascending=False).index[drop_top:]
                dx, dy, w = dx.reindex(keep), dy.reindex(keep), w.reindex(keep)
            row_w[(y0, y1)] = wcorr(dx, dy, w)
            row_u[(y0, y1)] = ucorr(dx, dy)
            row_n[(y0, y1)] = len(dx)
            row_e[(y0, y1)] = kish(w)
        rw[c], ru[c], nn[c], ne[c] = row_w, row_u, row_n, row_e
    return (pd.DataFrame(rw).T, pd.DataFrame(ru).T, pd.DataFrame(nn).T, pd.DataFrame(ne).T)


def window_means(R, windows):
    return pd.Series({wd: float(np.nanmean(np.abs(R[wd]))) for wd in windows})


def perm_test(R, windows, target=(2014, 2017)):
    """Shuffle window labels within each column; one-sided in the registered direction."""
    M = R[list(windows)].dropna(how="any")
    A = np.abs(M.to_numpy())
    ti = list(windows).index(target)
    others = [i for i in range(len(windows)) if i != ti]
    t_obs = A[:, others].mean() - A[:, ti].mean()
    hits = 0
    for _ in range(NPERM):
        B = np.apply_along_axis(RNG.permutation, 1, A)
        if B[:, others].mean() - B[:, ti].mean() >= t_obs:
            hits += 1
    return float(t_obs), (hits + 1) / (NPERM + 1), len(M)


def show_ranking(title, mw, mu, windows):
    print(f"\n{title}")
    print(f"  {'window':12s} {'mean|r_w|':>10s} {'mean|r_u|':>10s}")
    for wd in windows:
        print(f"  {f'{wd[0]}->{wd[1]}':12s} {mw[wd]:>10.3f} {mu[wd]:>10.3f}")
    lo_w = min(windows, key=lambda k: mw[k])
    lo_u = min(windows, key=lambda k: mu[k])
    print(f"  lowest: weighted {lo_w[0]}->{lo_w[1]} | unweighted {lo_u[0]}->{lo_u[1]}")
    return lo_w, lo_u


def gap_to_next(m, windows, target):
    rest = sorted(m[wd] for wd in windows if wd != target)
    return rest[0] - m[target]


def main():
    fx = Findex()
    print("=" * 100)
    print("E68 — agenda item 20.2: is 2014->2017 a weak window on a RULE-CHOSEN family?")
    print("=" * 100)

    fam = family(fx, [2014, 2017, 2021, 2024])
    print(f"\nFAMILY (rule: share-valued, >= {FLOOR} developing-panel economies in 2014/17/21/24): "
          f"{len(fam)} columns")
    print("  " + ", ".join(fam))

    P = panels(fx, sorted(set(fam) | set(ANCHORS) | {c for _, x, y in LEDGER_RAILS for c in (x, y)}))

    # ------------------------------------------------------------------ PRIMARY
    print("\n" + "=" * 100)
    print("PRIMARY — anchor account_t_d, mean |r| across the family by window")
    print("=" * 100)
    Rw, Ru, Nn, Ne = rmatrix(P, fam, "account_t_d", WINDOWS)
    mw, mu = window_means(Rw, WINDOWS), window_means(Ru, WINDOWS)
    sw = pd.Series({wd: float(np.nanmean(Rw[wd])) for wd in WINDOWS})
    su = pd.Series({wd: float(np.nanmean(Ru[wd])) for wd in WINDOWS})
    lo_w, lo_u = show_ranking("family mean |r| (57 columns against account_t_d)", mw, mu, WINDOWS)
    print(f"  signed means for the record: weighted "
          f"{' / '.join(f'{sw[wd]:+.3f}' for wd in WINDOWS)}  |  unweighted "
          f"{' / '.join(f'{su[wd]:+.3f}' for wd in WINDOWS)}")
    print(f"  nominal n (family median): "
          f"{' / '.join(str(int(Nn[wd].median())) for wd in WINDOWS)}   "
          f"Kish neff (family median): {' / '.join(f'{Ne[wd].median():.2f}' for wd in WINDOWS)}")
    print("  B10: no significance language attaches to nominal n, and none attaches to p_perm either —")
    print("  the permutation p is a statement about window labels, not about independent economies.")

    tw, pw_, kw = perm_test(Rw, WINDOWS)
    tu, pu_, ku = perm_test(Ru, WINDOWS)
    gw = gap_to_next(mw, WINDOWS, (2014, 2017))
    gu = gap_to_next(mu, WINDOWS, (2014, 2017))
    print(f"\n  permutation test (2000 draws, labels shuffled within column):")
    print(f"    weighted   T = {tw:+.4f}   p_perm = {pw_:.4f}   (columns complete in all 3 windows: {kw})")
    print(f"    unweighted T = {tu:+.4f}   p_perm = {pu_:.4f}   (columns: {ku})")
    print(f"  gap from 2014->17 to the next-lowest window: weighted {gw:+.4f}, unweighted {gu:+.4f} "
          f"(bar {GAP_BAR:+.2f})")
    print(f"  B23 tested-cell depth: every one of the {kw} counted columns is testable in ALL THREE")
    print(f"  windows by the family rule — no single-window cell contributes to the verdict.")

    cond_i = (lo_w == (2014, 2017)) and (lo_u == (2014, 2017))
    cond_ii = (gw >= GAP_BAR) and (gu >= GAP_BAR)
    cond_iii = (pw_ <= P_BAR) and (pu_ <= P_BAR)
    print(f"\n  (i) 2014->17 lowest on both lenses : {cond_i}")
    print(f"  (ii) gap >= {GAP_BAR} on both lenses  : {cond_ii}")
    print(f"  (iii) p_perm <= {P_BAR} on both lenses: {cond_iii}")

    # --------------------------------------------------- anchor robustness (iv)
    print("\n" + "=" * 100)
    print("ANCHOR ROBUSTNESS (registered condition iv) — the whole primary on all three anchors")
    print("=" * 100)
    anchor_ok = {}
    for anc in ANCHORS:
        A_w, A_u, A_n, _ = rmatrix(P, fam, anc, WINDOWS)
        m1, m2 = window_means(A_w, WINDOWS), window_means(A_u, WINDOWS)
        t1, p1, k1 = perm_test(A_w, WINDOWS)
        t2, p2, k2 = perm_test(A_u, WINDOWS)
        l1 = min(WINDOWS, key=lambda k: m1[k])
        l2 = min(WINDOWS, key=lambda k: m2[k])
        g1, g2 = gap_to_next(m1, WINDOWS, (2014, 2017)), gap_to_next(m2, WINDOWS, (2014, 2017))
        ok = (l1 == (2014, 2017) and l2 == (2014, 2017) and g1 >= GAP_BAR and g2 >= GAP_BAR
              and p1 <= P_BAR and p2 <= P_BAR)
        anchor_ok[anc] = ok
        print(f"\n  anchor {anc}  (cols {k1})")
        print(f"    mean|r_w| " + " / ".join(f"{m1[wd]:.3f}" for wd in WINDOWS)
              + f"   lowest {l1[0]}->{l1[1]}   gap {g1:+.3f}   T {t1:+.4f}  p {p1:.4f}")
        print(f"    mean|r_u| " + " / ".join(f"{m2[wd]:.3f}" for wd in WINDOWS)
              + f"   lowest {l2[0]}->{l2[1]}   gap {g2:+.3f}   T {t2:+.4f}  p {p2:.4f}")
        print(f"    all four registered conditions on this anchor: {ok}")
    cond_iv = all(anchor_ok.values())
    print(f"\n  (iv) holds on all three anchors: {cond_iv}")

    # --------------------------------------------------- registered robustness twins
    print("\n" + "=" * 100)
    print("REGISTERED ROBUSTNESS TWINS OF THE PRIMARY (drop-top-5 and the B13 log-odds twin)")
    print("=" * 100)
    Dw, Du, _, _ = rmatrix(P, fam, "account_t_d", WINDOWS, drop_top=5)
    dmw, dmu = window_means(Dw, WINDOWS), window_means(Du, WINDOWS)
    show_ranking("drop-top-5 (G6's family-level replacement)", dmw, dmu, WINDOWS)
    Lw, Lu, _, _ = rmatrix(P, fam, "account_t_d", WINDOWS, twin="logodds")
    lmw, lmu = window_means(Lw, WINDOWS), window_means(Lu, WINDOWS)
    llo_w, llo_u = show_ranking("log-odds twin (B13 extension) — if this reverses the ranking the pp "
                                "version is the artifact", lmw, lmu, WINDOWS)
    twin_ok = (llo_w == (2014, 2017)) and (llo_u == (2014, 2017))
    print(f"  log-odds twin preserves the registered ranking: {twin_ok}")

    keep = cond_i and cond_ii and cond_iii and cond_iv and twin_ok
    print("\n" + "-" * 100)
    print(f"PRIMARY VERDICT: {'KEEP' if keep else 'DISCARD'}  "
          f"(i {cond_i} · ii {cond_ii} · iii {cond_iii} · iv {cond_iv} · log-odds twin {twin_ok})")
    print("-" * 100)

    # ------------------------------------------------------------------ SECONDARY 1
    print("\n" + "=" * 100)
    print("SECONDARY 1 (agenda item 20.1) — E28's variance argument on the rule-chosen family")
    print("=" * 100)
    sd = {}
    for c in fam:
        row = {}
        for (y0, y1) in WINDOWS:
            got = dcell(P[c], P["account_t_d"], y0, y1)
            row[(y0, y1)] = float(got[0].std()) if got is not None else np.nan
        sd[c] = row
    SD = pd.DataFrame(sd).T
    msd = pd.Series({wd: float(np.nanmean(SD[wd])) for wd in WINDOWS})
    print(f"  {'window':12s} {'mean cross-economy SD of delta (pp)':>38s}")
    for wd in WINDOWS:
        print(f"  {f'{wd[0]}->{wd[1]}':12s} {msd[wd]:>38.3f}")
    lo_sd = min(WINDOWS, key=lambda k: msd[k])
    nxt = sorted(msd[wd] for wd in WINDOWS if wd != (2014, 2017))[0]
    frac = (nxt - msd[(2014, 2017)]) / nxt if nxt else np.nan
    s1 = (lo_sd == (2014, 2017)) and (frac >= SD_BAR)
    print(f"  lowest: {lo_sd[0]}->{lo_sd[1]};  2014->17 sits {frac * 100:.1f}% below the next lowest "
          f"(bar {SD_BAR * 100:.0f}%)")
    print(f"  SECONDARY 1 VERDICT: {'HOLDS' if s1 else 'FAILS'} — the variance argument is "
          f"{'a property of the window' if s1 else 'NOT established on a family the ledger did not choose'}")
    print(f"  columns with 2014->17 as their own lowest-SD window: "
          f"{int((SD.idxmin(axis=1) == (2014, 2017)).sum())} of {int(SD.notna().all(axis=1).sum())}")

    # ------------------------------------------------------------------ SECONDARY 2
    print("\n" + "=" * 100)
    print("SECONDARY 2 — the ledger's own six rails. DECLARED SELECTION-CONTAMINATED.")
    print("=" * 100)
    lw_, lu_ = {}, {}
    for rid, cx, cy in LEDGER_RAILS:
        rw_, ru_ = {}, {}
        for (y0, y1) in WINDOWS:
            got = dcell(P[cx], P[cy], y0, y1)
            if got is None:
                rw_[(y0, y1)] = ru_[(y0, y1)] = np.nan
                continue
            dx, dy, _lx, _ly, w = got
            rw_[(y0, y1)] = wcorr(dx, dy, w)
            ru_[(y0, y1)] = ucorr(dx, dy)
        lw_[rid], lu_[rid] = rw_, ru_
    LW, LU = pd.DataFrame(lw_).T, pd.DataFrame(lu_).T
    print(f"  {'window':12s} {'mean r_w':>10s} {'mean r_u':>10s}   (signed — the family is sign-aligned here)")
    for wd in WINDOWS:
        print(f"  {f'{wd[0]}->{wd[1]}':12s} {LW[wd].mean():>+10.3f} {LU[wd].mean():>+10.3f}")
    print("  THE 2021->24 COLUMN IS UNINTERPRETABLE: the ledger chose these six cells for being strong")
    print("  there. The only comparison this row licenses is 2014->17 against 2017->21, neither of")
    print("  which was a selection window:")
    print(f"    weighted   {LW[(2014, 2017)].mean():+.3f} -> {LW[(2017, 2021)].mean():+.3f}"
          f"   (difference {LW[(2017, 2021)].mean() - LW[(2014, 2017)].mean():+.3f})")
    print(f"    unweighted {LU[(2014, 2017)].mean():+.3f} -> {LU[(2017, 2021)].mean():+.3f}"
          f"   (difference {LU[(2017, 2021)].mean() - LU[(2014, 2017)].mean():+.3f})")
    print(f"  For comparison, the rule-chosen family's own 2014->17 -> 2017->21 step on mean|r|: "
          f"weighted {mw[(2017, 2021)] - mw[(2014, 2017)]:+.3f}, "
          f"unweighted {mu[(2017, 2021)] - mu[(2014, 2017)]:+.3f}")

    # ------------------------------------------------------------------ SECONDARY 3 (B2 cell)
    print("\n" + "=" * 100)
    print("SECONDARY 3 — THE CYCLE'S B2 BREADTH CELL: 2011->2014, thinnest transition (29 mentions)")
    print("=" * 100)
    fam5 = family(fx, YEARS)
    fam5n = [c for c in fam5 if c != "account_t_d"]
    print(f"  sub-family reporting >= {FLOOR} economies in ALL FIVE waves: {len(fam5)} columns "
          f"({len(fam5n)} after the anchor) — {', '.join(fam5n)}")
    print("  DECLARED UNDERPOWERED IN ADVANCE, no bar, excluded from the primary verdict.")
    W4 = [W11] + WINDOWS
    F_w, F_u, F_n, _ = rmatrix(P, fam5, "account_t_d", W4)
    m4w, m4u = window_means(F_w, W4), window_means(F_u, W4)
    print(f"\n  {'window':12s} {'mean|r_w|':>10s} {'mean|r_u|':>10s} {'median n':>9s}")
    for wd in W4:
        print(f"  {f'{wd[0]}->{wd[1]}':12s} {m4w[wd]:>10.3f} {m4u[wd]:>10.3f} {int(F_n[wd].median()):>9d}")
    print(f"  per-column detail (r_w):")
    print("    " + f"{'column':20s}" + "".join(f"{f'{a}->{b}':>13s}" for a, b in W4))
    for c in fam5n:
        print("    " + f"{c:20s}" + "".join(f"{F_w.at[c, wd]:>+13.3f}" for wd in W4))
    print(f"  B23: {len(fam5n)} of {len(fam5n)} cells testable in all FOUR windows; the 2011->14 column")
    print("  rests on five columns and carries no verdict — it is reported so the transition is on record.")

    print("\n" + "=" * 100)
    print("Declared throughout: contemporaneous delta-on-delta, descriptive cross-economy co-movement,")
    print("never causal. Family members overlap heavily by construction, so the family mean is not a")
    print("mean over 57 independent facts; the permutation null tests window labels with the family's")
    print("internal dependence held fixed, which is the correct null for this question.")
    print("=" * 100)


if __name__ == "__main__":
    main()
