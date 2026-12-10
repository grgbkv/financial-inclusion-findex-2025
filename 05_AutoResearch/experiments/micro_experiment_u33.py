"""U33x + U33 (pre-registered 2026-09-04) — the micro `fin17` saving-modes block.

U33x  EXPLORATORY mapping pass (peek rule, 2026-07-11): block structure, coding decision,
      M3 identification against the country file, denominator arithmetic. Nothing claimable.
U33   REGISTERED: is the informal saving mode `fin17c` a RESOURCE-graded item rather than an
      ACCESS-graded one -- the asset-side mirror of U28's `fin22d` result?

OBJECT MEASURED (B22): WITHIN-COUNTRY position, pooled across economies. No cross-economy
correlation appears anywhere. Single wave (2024) -- no trend language.

Gates: M1 (weights, enforced by micro.py) - M2 (unweighted cell n >= 100) - M3 (country-file
reproduction, run in U33x and binding on U33's primary).
Inference: economy-cluster bootstrap 2,000 draws on every gap (B6), Kish neff beside every
nominal n (B10), log-odds twin beside every pp gap (B13).
"""
import numpy as np
import pandas as pd

from micro import Micro

FIN17 = ["fin17a", "fin17b", "fin17c", "fin17d", "fin17e", "fin17f"]
COUNTRY_TWIN = {"fin17a": "fin17a", "fin17b": "fin17b", "fin17c": "fin17c",
                "fin17e": "fin17e", "fin17f": "fin17f"}
NBOOT = 2000
RNG = np.random.default_rng(20260904)
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}


# --------------------------------------------------------------------- helpers
def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def binarise(s, residual_to_missing):
    """Codes 1/2 substantive, 3/4/5 residual. Binary = (code == 1)."""
    v = pd.to_numeric(s, errors="coerce")
    out = (v == 1).astype(float)
    out[v.isna()] = np.nan
    if residual_to_missing:
        out[v >= 3] = np.nan
    return out


def wmean_pp(y, w):
    m = y.notna() & w.notna()
    if m.sum() == 0:
        return np.nan, 0
    return float(np.average(y[m], weights=w[m])) * 100.0, int(m.sum())


def logodds(p_pp):
    q = np.clip(np.asarray(p_pp, dtype=float) / 100.0, 0.001, 0.999)
    return np.log(q / (1 - q))


def cluster_stats(df, ycol, wcol, mask):
    """Per-economy sufficient statistics (U28's disclosed method): sum(w) and sum(w*y)."""
    d = df[mask & df[ycol].notna() & df[wcol].notna()]
    g = d.groupby("economy")
    return pd.DataFrame({"sw": g[wcol].sum(),
                         "swy": g.apply(lambda x: float((x[wcol] * x[ycol]).sum()),
                                        include_groups=False)})


def gap_with_ci(df, ycol, wcol, mA, mB):
    """Weighted rate(A) - rate(B) in pp, with an economy-cluster bootstrap interval and the
    log-odds twin. Resampling economies over per-economy sufficient statistics is arithmetically
    identical to block-resampling their rows (U28's disclosed patch)."""
    A = cluster_stats(df, ycol, wcol, mA)
    B = cluster_stats(df, ycol, wcol, mB)
    econ = sorted(set(A.index) | set(B.index))
    A = A.reindex(econ).fillna(0.0)
    B = B.reindex(econ).fillna(0.0)
    rA = A["swy"].sum() / A["sw"].sum() * 100 if A["sw"].sum() > 0 else np.nan
    rB = B["swy"].sum() / B["sw"].sum() * 100 if B["sw"].sum() > 0 else np.nan
    gap = rA - rB
    lo_gap = float(logodds(rA) - logodds(rB))
    nA = int((df[mA & df[ycol].notna()]).shape[0])
    nB = int((df[mB & df[ycol].notna()]).shape[0])
    swA, swyA = A["swy"].to_numpy(), A["sw"].to_numpy()  # names swapped below deliberately
    aw, ay = A["sw"].to_numpy(), A["swy"].to_numpy()
    bw, by = B["sw"].to_numpy(), B["swy"].to_numpy()
    k = len(econ)
    draws, ldraws = [], []
    for _ in range(NBOOT):
        i = RNG.integers(0, k, k)
        sa, sb = aw[i].sum(), bw[i].sum()
        if sa <= 0 or sb <= 0:
            continue
        ra, rb = ay[i].sum() / sa * 100, by[i].sum() / sb * 100
        draws.append(ra - rb)
        ldraws.append(float(logodds(ra) - logodds(rb)))
    ci = (float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))) if draws else (np.nan, np.nan)
    lci = (float(np.percentile(ldraws, 2.5)), float(np.percentile(ldraws, 97.5))) if ldraws else (np.nan, np.nan)
    return dict(rA=rA, rB=rB, gap=gap, lo=lo_gap, ci=ci, lci=lci, nA=nA, nB=nB, k=k)


def fmt_gap(g):
    return (f"{g['rA']:6.2f} vs {g['rB']:6.2f}  gap {g['gap']:+7.2f}pp  "
            f"[{g['ci'][0]:+7.2f},{g['ci'][1]:+7.2f}]  log-odds {g['lo']:+6.3f} "
            f"[{g['lci'][0]:+6.3f},{g['lci'][1]:+6.3f}]  n {g['nA']}/{g['nB']}  econ {g['k']}")


# --------------------------------------------------------------------- U33x
def u33x(mi):
    print("=" * 104)
    print("U33x — EXPLORATORY mapping pass on the micro `fin17` saving-modes block (peek rule)")
    print("=" * 104)
    df = mi.df
    base_econ = sorted(df.loc[df["fin17a"].notna(), "economy"].unique())
    base_mask = df["fin17a"].notna()
    print(f"\nFULL MODULE BASE: {int(base_mask.sum())} respondents, {len(base_econ)} economies "
          f"(the set carrying `saved`, `fin17a`, `fin17c` — U24/U28/U29/U30's base)")

    print("\n1) BLOCK STRUCTURE")
    print(f"{'col':8s} {'nonnull':>8s} {'econ':>5s} {'base?':>22s}  code distribution (weighted % of nonnull)")
    for c in FIN17:
        v = pd.to_numeric(df[c], errors="coerce")
        nn = int(v.notna().sum())
        ne = df.loc[v.notna(), "economy"].nunique()
        same = "FULL module base" if nn == int(base_mask.sum()) else "conditional subsample"
        sub = df[v.notna()]
        dist = {}
        for code in sorted(v.dropna().unique()):
            m = sub[c].astype(float) == code
            dist[int(code)] = round(float(sub.loc[m, "wgt"].sum() / sub["wgt"].sum() * 100), 2)
        print(f"{c:8s} {nn:>8d} {ne:>5d} {same:>22s}  {dist}")

    print("\n   filter profile of the conditional columns (weighted rates inside the asked sample)")
    print(f"{'col':8s} {'account':>8s} {'saved':>8s} {'fin17a=1':>9s} {'anydigpay':>10s} {'educ2+':>8s}")
    for c in FIN17:
        v = pd.to_numeric(df[c], errors="coerce")
        if int(v.notna().sum()) == int(base_mask.sum()):
            continue
        sub = df[v.notna()]
        row = []
        for col, tr in [("account", lambda s: pd.to_numeric(s, errors="coerce")),
                        ("saved", lambda s: pd.to_numeric(s, errors="coerce")),
                        ("fin17a", lambda s: (pd.to_numeric(s, errors="coerce") == 1).astype(float)),
                        ("anydigpayment", lambda s: pd.to_numeric(s, errors="coerce")),
                        ("educ", lambda s: (pd.to_numeric(s, errors="coerce") >= 2).astype(float))]:
            y = tr(sub[col])
            r, _ = wmean_pp(y, sub["wgt"])
            row.append(r)
        print(f"{c:8s} " + " ".join(f"{x:8.2f}" for x in row))

    print("\n2) CODING DECISION — residual codes 3/4/5, two treatments, decided by M3 below")
    print("3) M3 IDENTIFICATION against the country file (2024, group=='all')")
    c = pd.read_csv("../01_Data/GlobalFindexDatabase2025.csv", low_memory=False)
    c = c[(c["year"] == 2024) & (c["group"] == "all")]
    print(f"{'col':8s} {'treatment':>18s} {'econ':>5s} {'median|dev|':>12s} {'max|dev|':>10s}  {'admissible (<=1.00pp median)'}")
    admissible = {}
    for mc, cc in COUNTRY_TWIN.items():
        ctr = c.set_index("countrynewwb")[cc] * 100
        for res_missing in (False, True):
            y = binarise(df[mc], res_missing)
            devs = []
            for e in sorted(df.loc[y.notna(), "economy"].unique()):
                m = (df["economy"] == e) & y.notna()
                mv, n = wmean_pp(y[m], df.loc[m, "wgt"])
                cv = ctr.get(NAME_MAP.get(e, e), np.nan)
                if pd.notna(mv) and pd.notna(cv):
                    devs.append(abs(mv - cv))
            if not devs:
                continue
            med, mx = float(np.median(devs)), float(max(devs))
            tag = "residual->missing" if res_missing else "residual->0"
            ok = "YES" if med <= 1.00 else "NO"
            admissible[(mc, res_missing)] = (med, mx, ok)
            print(f"{mc:8s} {tag:>18s} {len(devs):>5d} {med:>12.3f} {mx:>10.3f}  {ok}")

    print("\n4) DENOMINATOR ARITHMETIC on the full module base")
    b = df[base_mask]
    sv, _ = wmean_pp(pd.to_numeric(b["saved"], errors="coerce"), b["wgt"])
    fa, _ = wmean_pp(binarise(b["fin17a"], False), b["wgt"])
    fc, _ = wmean_pp(binarise(b["fin17c"], False), b["wgt"])
    print(f"   saved (any)          {sv:6.2f}%   population denominator")
    print(f"   fin17a (formal)      {fa:6.2f}%   -> {fa/sv*100:5.1f}% of savers")
    print(f"   fin17c (informal)    {fc:6.2f}%   -> {fc/sv*100:5.1f}% of savers")
    print(f"   Kish neff on the base weights: {kish(b['wgt']):,.0f} against a nominal {len(b):,}")
    return admissible


# --------------------------------------------------------------------- U33
def u33(mi, admissible):
    print("\n" + "=" * 104)
    print("U33 — REGISTERED. Is `fin17c` (informal saving mode) RESOURCE-graded rather than ACCESS-graded?")
    print("=" * 104)
    df = mi.df.copy()
    base = df["fin17a"].notna()
    df = df[base].copy()
    df["w"] = df["wgt"]
    df["educ_n"] = pd.to_numeric(df["educ"], errors="coerce")
    df["acct"] = pd.to_numeric(df["account"], errors="coerce")
    df["saved_n"] = pd.to_numeric(df["saved"], errors="coerce")

    res_missing = False  # declared in U33x; overridden below only if M3 says so
    for key in [("fin17c", False), ("fin17c", True)]:
        pass
    medF = admissible.get(("fin17c", False), (99, 99, "NO"))
    medT = admissible.get(("fin17c", True), (99, 99, "NO"))
    if medT[0] < medF[0]:
        res_missing = True
    print(f"\nCoding in force for the primary: residual -> {'missing' if res_missing else '0'} "
          f"(M3 median |dev| {min(medF[0], medT[0]):.3f}pp; the other treatment gives "
          f"{max(medF[0], medT[0]):.3f}pp)")
    if min(medF[0], medT[0]) > 1.00:
        print("  *** fin17c FAILS M3 at the registered 1.00pp bar -> the primary is INADMISSIBLE ***")

    for col in ["fin17a", "fin17b", "fin17c", "fin17e", "fin17f"]:
        df["b_" + col] = binarise(df[col], res_missing)

    mE_hi = df["educ_n"] >= 2
    mE_lo = df["educ_n"] == 1
    mA_yes = df["acct"] == 1
    mA_no = df["acct"] == 0

    print("\nPRIMARY — `fin17c`, POPULATION denominator (all adults in the 98 module economies)")
    print("-" * 104)
    g1 = gap_with_ci(df, "b_fin17c", "w", mE_hi, mE_lo)
    g2 = gap_with_ci(df, "b_fin17c", "w", mA_yes, mA_no)
    print(f"  LEG 1 education (sec+ minus prim-)   {fmt_gap(g1)}")
    print(f"  LEG 2 access    (acct minus unbanked) {fmt_gap(g2)}")
    leg1 = bool(g1["gap"] <= -5.0 and g1["lo"] <= -0.20)
    leg2 = bool(abs(g2["gap"]) < 5.0 and g2["ci"][0] <= 0 <= g2["ci"][1])
    print(f"    leg 1 bar: gap <= -5pp AND log-odds <= -0.20   -> {'PASS' if leg1 else 'FAIL'}")
    print(f"    leg 2 bar: |gap| < 5pp AND CI contains zero    -> {'PASS' if leg2 else 'FAIL'}")

    print("\n  LEG 3 — within-country generality (M2: unweighted n >= 100 in BOTH education cells)")
    rows, skipped = [], []
    for e in sorted(df["economy"].unique()):
        d = df[df["economy"] == e]
        a = d[mE_hi.reindex(d.index).fillna(False) & d["b_fin17c"].notna()]
        b = d[mE_lo.reindex(d.index).fillna(False) & d["b_fin17c"].notna()]
        if len(a) < 100 or len(b) < 100:
            skipped.append((e, len(a), len(b)))
            continue
        ra, _ = wmean_pp(a["b_fin17c"], a["w"])
        rb, _ = wmean_pp(b["b_fin17c"], b["w"])
        rows.append((e, ra - rb))
    neg = sum(1 for _, g in rows if g < 0)
    share = neg / len(rows) * 100 if rows else np.nan
    med = float(np.median([g for _, g in rows])) if rows else np.nan
    leg3 = bool(share >= 75.0)
    print(f"    qualifying economies {len(rows)} of {df['economy'].nunique()} "
          f"({len(skipped)} fail M2); negative in {neg} = {share:.1f}% "
          f"(bar 75%) -> {'PASS' if leg3 else 'FAIL'}; median gap {med:+.2f}pp")

    verdict = "KEEP" if (leg1 and leg2 and leg3) else "DISCARD"
    print(f"\n  >>> REGISTERED VERDICT: {verdict}  (legs {int(leg1)}/{int(leg2)}/{int(leg3)})")
    if leg1 and not leg2 and g2["gap"] <= -5.0:
        print("      leg 2 fails NEGATIVE -> the pattern is SUBSTITUTION, not resource-grading (registered branch)")
    if g1["gap"] > 0:
        print("      B15: the education gap is POSITIVE — the OPPOSITE pattern, reported and not counted")

    print("\nSECONDARY 1 (no bar) — the same two gaps on the SAVER-CONDITIONAL denominator (saved == 1)")
    print("-" * 104)
    sv = df["saved_n"] == 1
    s1 = gap_with_ci(df, "b_fin17c", "w", mE_hi & sv, mE_lo & sv)
    s2 = gap_with_ci(df, "b_fin17c", "w", mA_yes & sv, mA_no & sv)
    print(f"  education  {fmt_gap(s1)}")
    print(f"  access     {fmt_gap(s2)}")
    print(f"  denominator effect: education {g1['gap']:+.2f} -> {s1['gap']:+.2f}pp "
          f"({s1['gap']-g1['gap']:+.2f}); access {g2['gap']:+.2f} -> {s2['gap']:+.2f}pp "
          f"({s2['gap']-g2['gap']:+.2f})")

    print("\nSECONDARY 2 (registered signs) — the internal reference and the rest of the block")
    print("-" * 104)
    print(f"{'col':8s} {'base':>10s} {'educ gap':>34s} {'access gap':>34s}")
    for col in ["fin17a", "fin17b", "fin17c", "fin17e", "fin17f"]:
        y = "b_" + col
        n = int(df[y].notna().sum())
        ge = gap_with_ci(df, y, "w", mE_hi, mE_lo)
        ga = gap_with_ci(df, y, "w", mA_yes, mA_no)
        print(f"{col:8s} {n:>10d} "
              f"{ge['gap']:>+9.2f}pp lo {ge['lo']:>+6.3f} [{ge['ci'][0]:+6.2f},{ge['ci'][1]:+6.2f}] "
              f"{ga['gap']:>+9.2f}pp lo {ga['lo']:>+6.3f} [{ga['ci'][0]:+6.2f},{ga['ci'][1]:+6.2f}]")
    print("  registered: fin17a education POSITIVE and access POSITIVE AND LARGE (the U28-Secondary-3 device)")

    print("\nSECONDARY 3 (no bar) — the absorption line, for continuity only; NOT the primary")
    print("-" * 104)
    ga_cond = gap_with_ci(df, "b_fin17c", "w", mE_hi & mA_yes, mE_lo & mA_yes)
    absn = (1 - ga_cond["gap"] / g1["gap"]) * 100 if g1["gap"] else np.nan
    print(f"  unconditional education gap {g1['gap']:+.2f}pp; account-conditional {ga_cond['gap']:+.2f}pp "
          f"-> absorption {absn:+.1f}%")
    print("  (U24 usage 56.9% - U24 welfare 8.6% - U28 liability -2.0% - U30 saving behaviour)")

    print("\nGATES AND INFERENCE")
    print("-" * 104)
    m2min = min(int((df[m & df['b_fin17c'].notna()]).shape[0])
                for m in [mE_hi, mE_lo, mA_yes, mA_no])
    print(f"  M1 weighted throughout (enforced by micro.py). M2 smallest reported cell n = {m2min:,}.")
    print(f"  B10 Kish neff {kish(df['w']):,.0f} against a nominal {len(df):,} — no significance "
          f"language attaches to either.")
    print(f"  B6 economy-cluster bootstrap, {NBOOT} draws, on every gap above.")
    print("  Single wave (2024). Cross-sectional description only — no trend language.")


if __name__ == "__main__":
    mi = Micro()
    adm = u33x(mi)
    u33(mi, adm)
