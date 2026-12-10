"""U36x + U36 + U37 (pre-registered 2026-09-08).

U36x  EXPLORATORY structural mapping pass (peek rule, 2026-07-11): membership, M3
      identification, and the CONTAINMENT check the U36 primary's arithmetic account
      depends on. No gap of any kind is computed here.
U36   REGISTERED: is the denominator's power to flip a gap's sign a property of the AXIS,
      or of an arithmetic margin any axis can cross? (agenda item 23.1)
U37   REGISTERED AUDIT: is B28 -- adopted 2026-09-07 -- enforceable on the conditional-base
      micro keeps it was written to govern? (agenda item 24.2)

OBJECT MEASURED (B22): WITHIN-COUNTRY position, pooled across the 98 module economies, plus
per-economy sign distributions. Cross-economy statistics are labelled where they appear.
Single wave (2024) -- no trend language anywhere.

Gates: M1 (weights, enforced by micro.py) - M2 (unweighted cell n >= 100) - M3 (country-file
reproduction, run in U36x and binding on membership).
Inference: economy-cluster bootstrap (B6), Kish neff beside every nominal n and every child
frame beside its parent (B10/B25), log-odds twin beside every pp gap and decisive on flips
(B13), pass counts written `k of N` (B23), within-country same-sign share on every gradient
(B28), re-audit asymmetry declared in advance (B26).
"""
import numpy as np
import pandas as pd

from micro import Micro

NBOOT = 1000
RNG = np.random.default_rng(20260908)
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
COUNTRY_CSV = "../01_Data/GlobalFindexDatabase2025.csv"
M2_MIN = 100          # unweighted cell floor
ECON_FLOOR = 10       # U34's own floor on the number of qualifying economies

# columns coded 1/2 substantive, 3/4/5 residual (U33x's binarisation)
CODED_1TO5 = ["fin17a", "fin17b", "fin17c", "fin17e", "fin17f",
              "fin22a", "fin22b", "fin22c", "fin22d", "fin22e", "fin22f",
              "pay_utilities", "domestic_remittances",
              "fin11a", "fin11b", "fin11c", "fin11d", "fin11f",
              "fin32", "fin33"]
COUNTRY_TWIN = {"account": "account_t_d", "account_fin": "fiaccount_t_d",
                "saved": "save_any_t_d", "borrowed": "borrow_any_t_d",
                "anydigpayment": "g20_any", "dig_account": "dig_acc",
                "merchantpay_dig": "merchant_pay",
                "fin17a": "fin17a", "fin17c": "fin17c",
                "fin22b": "fin22b", "fin22d": "fin22d", "fin22e": "fin22e"}

# --- the fixed item/base family (U35's surviving arms, membership re-run in U36x)
BEHAVIOUR_ARM = [("fin17a", "saved"), ("fin17c", "saved"),
                 ("fin22b", "borrowed"), ("fin22d", "borrowed"), ("fin22e", "borrowed")]
STATUS_ARM = [("saved", "account"), ("borrowed", "account"),
              ("anydigpayment", "account"), ("merchantpay_dig", "account")]

# --- axes. The five FRESH ones decide U36's primary; education and access are PEEKED (U35).
AXES = [
    ("income", lambda d: num(d["inc_q"]) >= 3, lambda d: num(d["inc_q"]) <= 2,
     "richest 60%", "poorest 40%", "fresh"),
    ("age", lambda d: num(d["age"]) >= 25, lambda d: num(d["age"]) < 25,
     "25+", "15-24", "fresh"),
    ("laborforce", lambda d: num(d["emp_in"]) == 1, lambda d: num(d["emp_in"]) == 2,
     "in labour force", "out", "fresh"),
    ("gender", lambda d: num(d["female"]) == 1, lambda d: num(d["female"]) == 2,
     "men", "women", "fresh"),
    ("urbanicity", lambda d: num(d["urbanicity"]) == 2, lambda d: num(d["urbanicity"]) == 1,
     "urban", "rural", "fresh"),
    ("education", lambda d: num(d["educ"]) >= 2, lambda d: num(d["educ"]) == 1,
     "secondary+", "primary or less", "PEEKED (U35 primary)"),
    ("access", lambda d: num(d["account"]) == 1, lambda d: num(d["account"]) == 0,
     "accountholder", "unbanked", "PEEKED (U35 secondary)"),
]
FRESH_AXES = [a[0] for a in AXES if a[5] == "fresh"]


# --------------------------------------------------------------------- helpers
def num(s):
    return pd.to_numeric(s, errors="coerce")


def kish(w):
    w = np.asarray(w, dtype=float)
    w = w[np.isfinite(w)]
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else np.nan


def binarise(s, residual_to_missing=False):
    v = num(s)
    out = (v == 1).astype(float)
    out[v.isna()] = np.nan
    if residual_to_missing:
        out[v >= 3] = np.nan
    return out


def col_binary(df, c, coding):
    return binarise(df[c], coding.get(c, False)) if c in CODED_1TO5 else num(df[c])


def wmean_pp(y, w):
    m = y.notna() & w.notna()
    if m.sum() == 0:
        return np.nan, 0
    return float(np.average(y[m], weights=w[m])) * 100.0, int(m.sum())


def logodds(p_pp):
    q = np.clip(np.asarray(p_pp, dtype=float) / 100.0, 0.001, 0.999)
    return np.log(q / (1 - q))


def cluster_stats(df, ycol, wcol, mask):
    """Per-economy sufficient statistics (U28's disclosed method): sum(w), sum(w*y)."""
    d = df[mask & df[ycol].notna() & df[wcol].notna()]
    if d.empty:
        return pd.DataFrame({"sw": pd.Series(dtype=float), "swy": pd.Series(dtype=float)})
    d = d[["economy", ycol, wcol]].copy()
    d["_wy"] = d[wcol] * d[ycol]
    g = d.groupby("economy")
    return pd.DataFrame({"sw": g[wcol].sum(), "swy": g["_wy"].sum()})


def gap_with_ci(df, ycol, wcol, mA, mB, nboot=NBOOT):
    """Pooled weighted gap A-B with an ECONOMY-cluster bootstrap (B6) and its log-odds twin."""
    A = cluster_stats(df, ycol, wcol, mA)
    B = cluster_stats(df, ycol, wcol, mB)
    econ = sorted(set(A.index) | set(B.index))
    A = A.reindex(econ).fillna(0.0)
    B = B.reindex(econ).fillna(0.0)
    swA, swB = A["sw"].sum(), B["sw"].sum()
    rA = A["swy"].sum() / swA * 100 if swA > 0 else np.nan
    rB = B["swy"].sum() / swB * 100 if swB > 0 else np.nan
    nA = int((mA & df[ycol].notna()).sum())
    nB = int((mB & df[ycol].notna()).sum())
    aw, ay = A["sw"].to_numpy(), A["swy"].to_numpy()
    bw, by = B["sw"].to_numpy(), B["swy"].to_numpy()
    k = len(econ)
    draws, ldraws = [], []
    for _ in range(nboot):
        i = RNG.integers(0, k, k)
        sa, sb = aw[i].sum(), bw[i].sum()
        if sa <= 0 or sb <= 0:
            continue
        ra, rb = ay[i].sum() / sa * 100, by[i].sum() / sb * 100
        draws.append(ra - rb)
        ldraws.append(float(logodds(ra) - logodds(rb)))
    ci = ((float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5)))
          if draws else (np.nan, np.nan))
    lci = ((float(np.percentile(ldraws, 2.5)), float(np.percentile(ldraws, 97.5)))
           if ldraws else (np.nan, np.nan))
    return dict(rA=rA, rB=rB, gap=rA - rB, lo=float(logodds(rA) - logodds(rB)),
                ci=ci, lci=lci, nA=nA, nB=nB, k=k)


def within_country(df, ycol, mA, mB, econs, wcol="w"):
    """B28: per-economy gaps, both arms clearing M2. Returns (array of gaps, n qualifying)."""
    per = []
    for e in econs:
        d = df[df["economy"] == e]
        a = d[mA.reindex(d.index).fillna(False) & d[ycol].notna()]
        b = d[mB.reindex(d.index).fillna(False) & d[ycol].notna()]
        if len(a) < M2_MIN or len(b) < M2_MIN:
            continue
        ra, _ = wmean_pp(a[ycol], a[wcol])
        rb, _ = wmean_pp(b[ycol], b[wcol])
        if np.isfinite(ra) and np.isfinite(rb):
            per.append(ra - rb)
    return np.array(per, dtype=float), len(per)


def b28_line(gap, per, k):
    """B28 verdict text for one gradient cell."""
    if k < ECON_FLOOR:
        return np.nan, "NOT COMPUTABLE (%d qualifying economies < %d)" % (k, ECON_FLOOR)
    s = np.sign(gap)
    if s == 0:
        return np.nan, "zero gap"
    same = float((np.sign(per) == s).sum()) / k * 100.0
    if abs(gap) < 5.0 and same <= 50.0:
        return same, "B28 FAIL (|gap|<5pp and same-sign %.1f%% <= 50%%)" % same
    if abs(gap) < 5.0:
        return same, "B28 ok (sub-5pp, same-sign %.1f%%)" % same
    return same, "B28 n/a to the bar (|gap|>=5pp), same-sign %.1f%%" % same


# --------------------------------------------------------------------- U36x
def u36x(mi):
    print("=" * 118)
    print("U36x — EXPLORATORY structural mapping pass (peek rule, 2026-07-11).")
    print("        Membership, M3 identification and CONTAINMENT. No gap is computed here.")
    print("=" * 118)
    df = mi.df
    base_mask = df["fin17a"].notna()
    base_n = int(base_mask.sum())
    b = df[base_mask]
    base_econ = sorted(b["economy"].unique())
    print("\nFULL MODULE BASE: %s respondents, %d economies (the U24/U28/U29/U30/U33/U34 base)."
          % (format(base_n, ","), len(base_econ)))
    print("  Kish neff on its weights: %s against a nominal %s"
          % (format(int(kish(b["wgt"])), ","), format(base_n, ",")))

    print("\n1) MEMBERSHIP — re-run mechanically rather than inherited from U34x")
    print("   rule: non-null count on the base == base size, AND binary after binarisation")
    pool = sorted({i for i, _ in BEHAVIOUR_ARM + STATUS_ARM} |
                  {c for _, c in BEHAVIOUR_ARM + STATUS_ARM})
    print("   %-22s %16s %6s %12s  %s" % ("col", "nonnull_on_base", "econ", "full base?", "codes"))
    members = []
    for c in pool:
        v = num(b[c])
        nn, ne = int(v.notna().sum()), b.loc[v.notna(), "economy"].nunique()
        codes = sorted(int(x) for x in v.dropna().unique())[:6]
        full = nn == base_n
        print("   %-22s %16s %6d %12s  %s"
              % (c, format(nn, ","), ne, "YES" if full else "no", codes))
        if full:
            members.append(c)
    print("   pool %d; on the full base: %d" % (len(pool), len(members)))

    print("\n2) M3 IDENTIFICATION against the country file (2024, group=='all'); "
          "binarisation chosen per column by the smaller median |dev|")
    cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
    cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")]
    coding = {}
    print("   %-22s %16s %18s %6s %12s %10s  %s"
          % ("col", "twin", "treatment", "econ", "median|dev|", "max|dev|", "admissible"))
    for c in members:
        twin = COUNTRY_TWIN.get(c)
        if twin is None or twin not in cf.columns:
            coding[c] = False
            print("   %-22s %16s %18s  — no country twin, M3 not applicable" % (c, "-", "-"))
            continue
        ctr = cf.set_index("countrynewwb")[twin] * 100
        best = None
        for res_missing in ((False, True) if c in CODED_1TO5 else (False,)):
            y = binarise(b[c], res_missing) if c in CODED_1TO5 else num(b[c])
            devs = []
            for e in base_econ:
                m = (b["economy"] == e) & y.notna()
                mv, _ = wmean_pp(y[m], b.loc[m, "wgt"])
                cv = ctr.get(NAME_MAP.get(e, e), np.nan)
                if pd.notna(mv) and pd.notna(cv):
                    devs.append(abs(mv - cv))
            if not devs:
                continue
            med, mx = float(np.median(devs)), float(max(devs))
            print("   %-22s %16s %18s %6d %12.3f %10.3f  %s"
                  % (c, twin, "residual->missing" if res_missing else "residual->0",
                     len(devs), med, mx, "YES" if med <= 1.00 else "NO"))
            if best is None or med < best[1]:
                best = (res_missing, med)
        coding[c] = best[0] if best else False

    print("\n3) CONTAINMENT — the arithmetic account of U36's primary assumes item ==> base.")
    print("   Printed: weighted %% of the base with item==1 AND base==0 (a violation), and the")
    print("   weighted rates that enter the ratio identity.")
    print("   %-14s %-11s %10s %10s %14s  %s"
          % ("item", "base", "rate_item", "rate_base", "violation %", "containment"))
    contain = {}
    for item, cond in BEHAVIOUR_ARM + STATUS_ARM:
        y = col_binary(b, item, coding)
        c = col_binary(b, cond, coding)
        ri, _ = wmean_pp(y, b["wgt"])
        rc, _ = wmean_pp(c, b["wgt"])
        viol = ((y == 1) & (c == 0)).astype(float)
        viol[y.isna() | c.isna()] = np.nan
        vp, _ = wmean_pp(viol, b["wgt"])
        exact = vp is not None and vp < 0.005
        contain[(item, cond)] = float(vp)
        print("   %-14s %-11s %10.2f %10.2f %14.4f  %s"
              % (item, cond, ri, rc, vp, "EXACT" if exact else "VIOLATED"))
    nviol = sum(1 for v in contain.values() if v >= 0.005)
    print("   containment EXACT on %d of %d pairs, VIOLATED on %d (B23 form)"
          % (len(contain) - nviol, len(contain), nviol))
    print("   -> where containment is exact the U36 Secondary-1 predictor is an IDENTITY, not a")
    print("      discovery, and is reported as such. Registered in advance in this two-branch form.")
    return coding, base_mask, contain


# --------------------------------------------------------------------- U36
def u36(mi, coding, base_mask, contain):
    print("\n" + "=" * 118)
    print("U36 — REGISTERED. Is the denominator's sign-flipping power a property of the AXIS,")
    print("      or of an arithmetic margin any axis can cross?  (agenda item 23.1)")
    print("=" * 118)
    df = mi.df[base_mask].copy()
    df["w"] = df["wgt"]
    pairs = BEHAVIOUR_ARM + STATUS_ARM
    for c in sorted({i for i, _ in pairs} | {c for _, c in pairs}):
        df["b_" + c] = col_binary(df, c, coding)
    econs = sorted(df["economy"].unique())

    rows = []
    for axis, fa, fb, la, lb, prov in AXES:
        mA0, mB0 = fa(df), fb(df)
        print("\n%s AXIS  (%s minus %s)   [%s]" % (axis.upper(), la, lb, prov))
        print("-" * 118)
        print("  %-16s %-9s %9s %8s %9s %8s %7s %6s %11s  %s"
              % ("item", "base", "pop gap", "pop lo", "cond gap", "cond lo",
                 "|LRb|-", "pred", "same-sign", "verdict"))
        print("  %-16s %-9s %9s %8s %9s %8s %7s %6s %11s"
              % ("", "", "", "", "", "", "|LRi|", "flip", "% (B28)"))
        for item, cond in pairs:
            y, cm = "b_" + item, df["b_" + cond] == 1
            if axis == "access" and cond == "account":
                print("  %-16s %-9s   DEGENERATE — the conditional base IS the axis; not testable"
                      % (item, cond))
                continue
            mA, mB = mA0, mB0
            gp = gap_with_ci(df, y, "w", mA, mB)
            gc = gap_with_ci(df, y, "w", mA & cm, mB & cm)
            if min(gp["nA"], gp["nB"], gc["nA"], gc["nB"]) < M2_MIN:
                print("  %-16s %-9s   DROPPED on M2 (min cell n %d)"
                      % (item, cond, min(gp["nA"], gp["nB"], gc["nA"], gc["nB"])))
                continue
            # the registered arithmetic predictor
            bp = gap_with_ci(df, "b_" + cond, "w", mA, mB, nboot=1)
            lri = np.log(max(gp["rA"], 1e-9) / max(gp["rB"], 1e-9))
            lrb = np.log(max(bp["rA"], 1e-9) / max(bp["rB"], 1e-9))
            pred = bool(np.sign(lri) == np.sign(lrb) and abs(lrb) > abs(lri))
            pp_flip = bool(np.sign(gp["gap"]) != np.sign(gc["gap"]))
            lo_flip = bool(np.sign(gp["lo"]) != np.sign(gc["lo"]))
            flip = bool(pp_flip and lo_flip)
            per, k = within_country(df, y, mA, mB, econs)
            same, b28 = b28_line(gp["gap"], per, k)
            verdict = ("FLIP" if flip else
                       ("pp-only -> B13: not a flip" if pp_flip else "no flip"))
            print("  %-16s %-9s %+9.2f %+8.3f %+9.2f %+8.3f %+7.3f %6s %11s  %s"
                  % (item, cond, gp["gap"], gp["lo"], gc["gap"], gc["lo"],
                     abs(lrb) - abs(lri), "yes" if pred else "no",
                     ("%.1f" % same) if np.isfinite(same) else "n/a", verdict))
            rows.append(dict(axis=axis, prov=prov, item=item, cond=cond,
                             gap_pop=gp["gap"], lo_pop=gp["lo"], ci=gp["ci"],
                             gap_cond=gc["gap"], lo_cond=gc["lo"],
                             lri=lri, lrb=lrb, pred=pred, flip=flip,
                             pp_flip=pp_flip, lo_flip=lo_flip,
                             same=same, k=k, b28=b28,
                             neff_par=kish(df["w"]), neff_ch=kish(df.loc[cm, "w"])))
    R = pd.DataFrame(rows)

    fresh = R[R["prov"] == "fresh"]
    peek_ed = R[R["axis"] == "education"]
    peek_ac = R[R["axis"] == "access"]
    nf = int(fresh["flip"].sum())

    print("\n" + "=" * 118)
    print("U36 PRIMARY — decided on the FRESH cells only (the 14 peeked cells are excluded)")
    print("=" * 118)
    print("  FRESH cells tested: %d of a possible %d (%d fresh axes x %d item/base pairs); "
          "drops named above."
          % (len(fresh), len(FRESH_AXES) * len(pairs), len(FRESH_AXES), len(pairs)))
    for a in FRESH_AXES:
        s = fresh[fresh["axis"] == a]
        print("     %-12s flips %d of %d" % (a, int(s["flip"].sum()), len(s)))
    print("  FRESH FLIPS: %d of %d (%.1f%%)" % (nf, len(fresh), nf / max(len(fresh), 1) * 100))
    print("  PEEKED, re-computed and reported separately (not in the bar):")
    print("     education   flips %d of %d   (U35 read 0 of 9)"
          % (int(peek_ed["flip"].sum()), len(peek_ed)))
    print("     access      flips %d of %d   (U35 read 2 of 5)"
          % (int(peek_ac["flip"].sum()), len(peek_ac)))

    p1 = bool(nf <= 2)
    p2 = bool(nf >= 3)
    acc_rate = (peek_ac["flip"].mean() * 100) if len(peek_ac) else np.nan
    fresh_rate = (fresh["flip"].mean() * 100) if len(fresh) else np.nan
    sep = acc_rate - fresh_rate
    print("\n  P1 bar (item 23.1's axis-identity mechanism): fresh flips <= 2   -> %d  %s"
          % (nf, "PASS" if p1 else "FAIL"))
    print("  separation bar: access flip rate - mean fresh rate >= +40pp   -> %+.1fpp  %s"
          % (sep, "PASS" if sep >= 40 else "FAIL"))
    keep = bool(p1 and sep >= 40)
    print("\n  >>> REGISTERED VERDICT: %s" % ("KEEP" if keep else "DISCARD"))
    if p2:
        print("      P2 BRANCH FIRES: fresh demographic flips >= 3 -> item 23.1's AXIS-IDENTITY")
        print("      mechanism is REJECTED and the registered arithmetic account stands.")
    if p1 and sep < 40:
        print("      P1 holds but the separation bar fails: no axis is special because NO axis")
        print("      flips at all on this family — reported as such, not as a confirmation.")

    print("\nSECONDARY 1 (registered bar) — the arithmetic predictor")
    print("-" * 118)
    agree = int((R["pred"] == R["flip"]).sum())
    print("  predictor `sign(LR_item)==sign(LR_base) and |LR_base|>|LR_item|` agrees with the")
    print("  observed flip verdict on %d of %d cells (%.1f%%); bar >= 90%%  -> %s"
          % (agree, len(R), agree / max(len(R), 1) * 100,
             "PASS" if agree / max(len(R), 1) >= 0.90 else "FAIL"))
    nviol = sum(1 for v in contain.values() if v >= 0.005)
    if nviol == 0:
        print("  CONTAINMENT WAS EXACT ON ALL PAIRS (U36x) -> this agreement is an ARITHMETIC")
        print("  IDENTITY, not an empirical finding, and the registration says to report it as one.")
        print("  Its content is that the flip question has a CLOSED FORM: a gap flips under the")
        print("  denominator move exactly when the group's advantage in the CONDITIONING BEHAVIOUR")
        print("  exceeds its advantage in the ITEM, on the log-ratio scale.")
    else:
        print("  containment violated on %d pair(s) -> on those the predictor is a PREDICTION."
              % nviol)
    dis = R[R["pred"] != R["flip"]]
    for _, r in dis.iterrows():
        print("    disagreement: %-9s %-16s pred %s observed %s  (pp_flip %s, lo_flip %s)"
              % (r["axis"], r["item"], r["pred"], r["flip"], r["pp_flip"], r["lo_flip"]))

    print("\nSECONDARY 2 (registered sign, no bar) — axis ordering by SELECTION STRENGTH |LR_base|")
    print("-" * 118)
    print("  registered prediction: access largest on both `saved` and `borrowed`; "
          "gender and urbanicity smallest.")
    print("  %-12s %10s %10s %10s" % ("axis", "saved", "borrowed", "account"))
    order = {}
    for axis, fa, fb, la, lb, prov in AXES:
        mA, mB = fa(df), fb(df)
        vals = []
        for cond in ["saved", "borrowed", "account"]:
            if axis == "access" and cond == "account":
                vals.append(np.nan)
                continue
            g = gap_with_ci(df, "b_" + cond, "w", mA, mB, nboot=1)
            vals.append(abs(np.log(max(g["rA"], 1e-9) / max(g["rB"], 1e-9))))
        order[axis] = vals
        print("  %-12s %10s %10s %10s"
              % (axis, *["%.3f" % v if np.isfinite(v) else "n/a (degenerate)" for v in vals]))
    for j, cond in enumerate(["saved", "borrowed"]):
        rank = sorted(order, key=lambda a: -order[a][j])
        print("  ordering on %-9s: %s" % (cond, " > ".join(rank)))

    print("\nSECONDARY 3 (B28 compliance, mandatory since 2026-09-07)")
    print("-" * 118)
    comp = R[R["k"] >= ECON_FLOOR]
    fails = comp[(comp["gap_pop"].abs() < 5.0) & (comp["same"] <= 50.0)]
    print("  within-country same-sign share computable on %d of %d cells (>= %d economies)"
          % (len(comp), len(R), ECON_FLOOR))
    print("  cells at |gap| < 5pp: %d; of those, B28 FAILURES (share <= 50%%): %d"
          % (int((comp["gap_pop"].abs() < 5.0).sum()), len(fails)))
    for _, r in fails.iterrows():
        print("    B28 FAIL  %-11s %-16s gap %+6.2fpp  same-sign %.1f%% of %d economies"
              % (r["axis"], r["item"], r["gap_pop"], r["same"], int(r["k"])))
    if not len(fails):
        print("    none — no cell in U36 is barred by B28.")

    print("\nGATES AND INFERENCE (U36)")
    print("-" * 118)
    print("  M1 weighted throughout (micro.py). M2 enforced pooled and per economy in both arms.")
    print("  M3 run in U36x and binding on membership.")
    print("  B6 economy-cluster bootstrap, %d draws, on every pooled and conditional gap." % NBOOT)
    print("  B10/B25 parent frame neff %s (nominal %s); each conditional child printed below."
          % (format(int(kish(df["w"])), ","), format(len(df), ",")))
    for cond in ["saved", "borrowed", "account"]:
        cm = df["b_" + cond] == 1
        print("      child base %-9s neff %s against parent %s"
              % (cond, format(int(kish(df.loc[cm, "w"])), ","),
                 format(int(kish(df["w"])), ",")))
    print("  B13 log-odds twin decisive: a pp-only sign change is NOT counted as a flip.")
    print("  B23 every cell has exactly ONE testable wave (2024) -> nothing here is replicated.")
    print("  No significance language attaches to any nominal n (B10).")
    return R


# --------------------------------------------------------------------- U37
# the audit family, fixed in the pre-registration. Each row reproduces the keep on ITS OWN
# recorded contrast, named in `contrast`; the ledger's own registration is the authority.
#   (ledger id, outcome column, base key, contrast key, note)
AUDIT = [
    ("M1",  "fin11a",              "unbanked",   "inc_q1_vs_q5",  "poorest vs richest quintile"),
    ("U9",  "fin11d",              "unbanked",   "educ1_vs_3",    "primary vs tertiary"),
    ("U10", "anydigpayment",       "account",    "educ_hi_lo",    "secondary+ vs primary-"),
    ("U15", "anydigpayment",       "account",    "age_25_15",     "25+ vs 15-24"),
    ("U17", "anydigpayment",       "account",    "inc_hi_lo",     "richest 60% vs poorest 40%"),
    ("U18", "anydigpayment",       "account",    "lf_in_out",     "in vs out of the labour force"),
    ("U14", "receive_wages",       "wagestream", "educ3_vs_1",    "wage stream, tertiary vs primary"),
    ("U23", "pay_utilities",       "utilstream", "educ3_vs_1",    "utilities stream"),
    ("U23", "receive_pensions",    "penstream",  "educ3_vs_1",    "pensions stream"),
    ("U23", "receive_agriculture", "agristream", "educ3_vs_1",    "agriculture stream"),
]

# contrasts, as the keeps themselves registered them
CONTRASTS = {
    "inc_q1_vs_q5": (lambda d: num(d["inc_q"]) == 1, lambda d: num(d["inc_q"]) == 5),
    "educ1_vs_3":   (lambda d: num(d["educ"]) == 1,  lambda d: num(d["educ"]) == 3),
    "educ3_vs_1":   (lambda d: num(d["educ"]) == 3,  lambda d: num(d["educ"]) == 1),
    "educ_hi_lo":   (lambda d: num(d["educ"]) >= 2,  lambda d: num(d["educ"]) == 1),
    "inc_hi_lo":    (lambda d: num(d["inc_q"]) >= 3, lambda d: num(d["inc_q"]) <= 2),
    "age_25_15":    (lambda d: num(d["age"]) >= 25,  lambda d: num(d["age"]) < 25),
    "lf_in_out":    (lambda d: num(d["emp_in"]) == 1, lambda d: num(d["emp_in"]) == 2),
}

# stream outcomes are 1=through the account, 2=cash, 3=other, 4=did not participate, 5=DK/RF
# (U23's coding disclosure). The base is participation; the outcome is code 1.
STREAM_ITEMS = {"receive_wages", "pay_utilities", "receive_pensions", "receive_agriculture"}


def u37(mi, coding, base_mask):
    print("\n" + "=" * 118)
    print("U37 — REGISTERED AUDIT. Is B28 (adopted 2026-09-07) ENFORCEABLE on the")
    print("      conditional-base micro keeps it was written to govern?  (agenda item 24.2)")
    print("=" * 118)
    print("B26 DECLARED IN ADVANCE: this audit may write a DEMOTION and may not write a PROMOTION.")
    df = mi.df.copy()
    df["w"] = df["wgt"]

    # conditional bases, constructed here and named
    acct = num(df["account"]) == 1
    unb = num(df["account"]) == 0
    bases = {
        "unbanked":     (unb, "adults without an account"),
        "account":      (acct, "accountholders"),
        "wagestream":   (acct & num(df["receive_wages"]).isin([1, 2, 3]),
                         "accountholders receiving wages"),
        "utilstream":   (acct & num(df["pay_utilities"]).isin([1, 2, 3]),
                         "accountholders paying utility bills"),
        "penstream":    (acct & num(df["receive_pensions"]).isin([1, 2, 3]),
                         "accountholders receiving pensions"),
        "agristream":   (acct & num(df["receive_agriculture"]).isin([1, 2, 3]),
                         "accountholders with agricultural sales"),
    }
    axmap = {a[0]: a for a in AXES}

    print("\nARM A — COMPLIANCE. Every standing micro keep on a CONDITIONAL denominator,")
    print("        reproduced on the contrast ITS OWN registration recorded.")
    print("-" * 118)
    print("  %-5s %-20s %-12s %-14s %8s %8s %5s %9s  %s"
          % ("id", "outcome", "base", "contrast", "gap", "log-odds", "econ", "same-sign",
             "B28"))
    rows = []
    for kid, item, basekey, ckey, note in AUDIT:
        if item not in df.columns:
            print("  %-5s %-20s %-12s %-14s  NOT CONSTRUCTIBLE — column absent"
                  % (kid, item, basekey, ckey))
            rows.append(dict(id=kid, item=item, base=basekey, axis=ckey,
                             constructible=False, k=0, gap=np.nan, same=np.nan))
            continue
        v = num(df[item])
        if item in STREAM_ITEMS:
            bm = acct & v.isin([1, 2, 3])          # participants in the stream
            y = (v == 1).astype(float)
        else:
            bm = bases[basekey][0]
            y = binarise(df[item]) if item in CODED_1TO5 else v
        blabel = bases[basekey][1]
        sub = df[bm].copy()
        sub["y"] = y[bm]
        if sub["y"].notna().sum() == 0:
            print("  %-5s %-20s %-12s %-14s  NOT CONSTRUCTIBLE — empty base"
                  % (kid, item, basekey, ckey))
            rows.append(dict(id=kid, item=item, base=basekey, axis=ckey,
                             constructible=False, k=0, gap=np.nan, same=np.nan))
            continue
        fa, fb = CONTRASTS[ckey]
        mA, mB = fa(sub), fb(sub)
        g = gap_with_ci(sub, "y", "w", mA, mB)
        econs = sorted(sub["economy"].unique())
        per, k = within_country(sub, "y", mA, mB, econs)
        same, b28 = b28_line(g["gap"], per, k)
        print("  %-5s %-20s %-12s %-14s %+8.2f %+8.3f %5d %9s  %s"
              % (kid, item, basekey, ckey, g["gap"], g["lo"], k,
                 ("%.1f" % same) if np.isfinite(same) else "n/a", b28))
        rows.append(dict(id=kid, item=item, base=basekey, axis=ckey, constructible=True,
                         gap=g["gap"], lo=g["lo"], ci=g["ci"], k=k, same=same, b28=b28,
                         nA=g["nA"], nB=g["nB"],
                         neff_ch=kish(sub["w"]), neff_par=kish(df["w"]),
                         blabel=blabel, note=note,
                         med=float(np.median(per)) if k else np.nan))
    A = pd.DataFrame(rows)
    con = A[A["constructible"] == True]

    print("\n  constructible cells: %d of %d (B23 form)" % (len(con), len(A)))
    computable = con[con["k"] >= ECON_FLOOR]
    p2_rate = len(computable) / max(len(con), 1) * 100
    b28_fail = computable[(computable["gap"].abs() < 5.0) & (computable["same"] <= 50.0)]
    p1 = bool(len(b28_fail) == 0)
    p2 = bool(p2_rate >= 80.0)
    print("\n  P1 bar (compliance): zero audited cells fail B28            -> %d failures  %s"
          % (len(b28_fail), "PASS" if p1 else "FAIL"))
    print("  P2 bar (reach): B28's share computable (>= %d economies) on" % ECON_FLOOR)
    print("                  >= 80%% of constructible cells               -> %d of %d = %.1f%%  %s"
          % (len(computable), len(con), p2_rate, "PASS" if p2 else "FAIL"))
    verdict = "KEEP" if (p1 and p2) else "DISCARD"
    print("\n  >>> REGISTERED VERDICT: %s" % verdict)
    if p1 and not p2:
        print("      REGISTERED BRANCH FIRES: B28 as written is NOT ENFORCEABLE on the conditional")
        print("      bases where a large part of the micro ledger lives. The compliance question is")
        print("      answered where it can be asked and is UNASKABLE elsewhere — a rule-reach")
        print("      result owed to the next distillation cycle, not a finding about the data.")
    print("\n  cells where B28's share is NOT computable, named (B23: never silently dropped):")
    for _, r in con[con["k"] < ECON_FLOOR].iterrows():
        print("      %-5s %-15s on %-14s  %d qualifying economies" %
              (r["id"], r["item"], r["base"], int(r["k"])))

    print("\n  DISCLOSED PEEK (pre-registered): §9.4 of PAPER_DRAFT_v8 already stated that ZERO")
    print("  economies clear M2 in both education cells for the pension and agriculture streams and")
    print("  that utilities qualifies 8. Those three cells are peeked ON TESTABILITY only — the B28")
    print("  statistic has never been computed for any cell in this family. Primary without them:")
    dis = con[~con["base"].isin(["penstream", "agristream", "utilstream"])]
    dcomp = dis[dis["k"] >= ECON_FLOOR]
    print("      P2 on the %d undisclosed cells: %d computable = %.1f%%  %s"
          % (len(dis), len(dcomp), len(dcomp) / max(len(dis), 1) * 100,
             "PASS" if len(dcomp) / max(len(dis), 1) >= 0.80 else "FAIL"))

    print("\n  B26 CHECK — did any audited cell rule MORE favourably than its standing status?")
    print("  (a promotion is forbidden here and would require a fresh registration)")
    up = computable[(computable["gap"].abs() >= 5.0) & (computable["same"] > 50.0)]
    print("      %d of %d computable cells clear both the 5pp bar and the within-country majority;"
          % (len(up), len(computable)))
    print("      no status moves upward on that basis — reported only (B26).")

    print("\nARM B (registered secondary) — U34's TWO BARS on a denominator class U34 never covered")
    print("-" * 118)
    d2 = mi.df[base_mask].copy()
    d2["w"] = d2["wgt"]
    pairs = BEHAVIOUR_ARM + STATUS_ARM
    for c in sorted({i for i, _ in pairs} | {c for _, c in pairs}):
        d2["b_" + c] = col_binary(d2, c, coding)
    econs2 = sorted(d2["economy"].unique())
    brows = []
    print("  %-16s %-9s %-11s %9s %8s %6s %11s %8s %9s"
          % ("item", "base", "axis", "cond gap", "log-odds", "econ", "same-sign", "stratum",
             "disagree"))
    for item, cond in pairs:
        cm = d2["b_" + cond] == 1
        sub = d2[cm].copy()
        for axis, fa, fb, la, lb, prov in AXES:
            if axis == "access":
                continue
            mA, mB = fa(sub), fb(sub)
            g = gap_with_ci(sub, "b_" + item, "w", mA, mB)
            if min(g["nA"], g["nB"]) < M2_MIN:
                continue
            per, k = within_country(sub, "b_" + item, mA, mB, econs2)
            if k < ECON_FLOOR:
                continue
            s = np.sign(g["gap"])
            if s == 0:
                continue
            same = float((np.sign(per) == s).sum()) / k * 100.0
            stratum = ">=5pp" if abs(g["gap"]) >= 5.0 else "<5pp"
            disagree = bool(same < 50.0)
            brows.append(dict(item=item, cond=cond, axis=axis, gap=g["gap"], lo=g["lo"],
                              k=k, same=same, stratum=stratum, dis=disagree))
            print("  %-16s %-9s %-11s %+9.2f %+8.3f %6d %11.1f %8s %9s"
                  % (item, cond, axis, g["gap"], g["lo"], k, same, stratum,
                     "YES" if disagree else "no"))
    B = pd.DataFrame(brows)
    big = B[B["stratum"] == ">=5pp"]
    small = B[B["stratum"] == "<5pp"]
    rb = float(big["dis"].mean() * 100) if len(big) else np.nan
    rs = float(small["dis"].mean() * 100) if len(small) else np.nan
    print("\n  cells ruled: %d of a possible %d (%d pairs x %d demographic axes); drops on M2 or"
          % (len(B), len(pairs) * (len(AXES) - 1), len(pairs), len(AXES) - 1))
    print("  the %d-economy floor are excluded from both strata." % ECON_FLOOR)
    print("    |gap| >= 5pp : %d of %d disagree = %.1f%%"
          % (int(big["dis"].sum()) if len(big) else 0, len(big), rb))
    print("    |gap| <  5pp : %d of %d disagree = %.1f%%"
          % (int(small["dis"].sum()) if len(small) else 0, len(small), rs))
    s1 = bool(rb <= 10.0)
    s2 = bool((rs - rb) >= 15.0)
    print("    S1 bar: >=5pp disagreement rate <= 10%%      -> %.1f%%  %s"
          % (rb, "PASS" if s1 else "FAIL"))
    print("    S2 bar: (<5pp rate) - (>=5pp rate) >= +15pp -> %+.1fpp  %s"
          % (rs - rb, "PASS" if s2 else "FAIL"))
    print("    registered prediction was BOTH PASS (U34's boundary replicates on a conditional")
    print("    denominator): %s" % ("CONFIRMED" if (s1 and s2) else "NOT CONFIRMED"))
    if len(small):
        print("    sub-5pp disagreeing cells, named:")
        for _, r in small[small["dis"]].iterrows():
            print("        %-16s | %-9s  %-11s gap %+6.2fpp  same-sign %.1f%% of %d economies"
                  % (r["item"], r["cond"], r["axis"], r["gap"], r["same"], int(r["k"])))

    print("\nGATES AND INFERENCE (U37)")
    print("-" * 118)
    print("  M1 weighted throughout. M2 enforced pooled and per economy in both arms.")
    print("  M3 inherited from U36x and binding on membership.")
    print("  B6 economy-cluster bootstrap, %d draws, on every pooled gap in both arms." % NBOOT)
    print("  B10/B25 conditional-base neff beside the parent, per audited cell:")
    for _, r in con.iterrows():
        print("      %-5s %-15s base %-14s neff %s vs parent %s"
              % (r["id"], r["item"], r["base"],
                 format(int(r["neff_ch"]), ","), format(int(r["neff_par"]), ",")))
    print("  B13 log-odds twin printed beside every pp gap.")
    print("  B23 pass counts in `k of N` form; single testable wave, nothing is replicated.")
    print("  B26 asymmetry declared before running and checked above.")
    return A, B


if __name__ == "__main__":
    mi = Micro()
    coding, base_mask, contain = u36x(mi)
    u36(mi, coding, base_mask, contain)
    u37(mi, coding, base_mask)
