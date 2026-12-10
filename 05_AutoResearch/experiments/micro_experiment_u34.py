"""U34x + U34 + U35 (pre-registered 2026-09-06).

U34x  EXPLORATORY structural mapping pass (peek rule, 2026-07-11). Resolves both families
      by the registered rules. No subgroup gap of any kind is computed here.
U34   REGISTERED audit: is the pooled/within-country sign disagreement U33 found on `fin17c`
      confined to cells with a SMALL pooled gap? (agenda item 22.4)
U35   REGISTERED: does a change of DENOMINATOR flip the sign of a gap only where the
      conditional base is a BEHAVIOUR rather than a STATUS? (agenda item 22.5; the cycle's
      B2 thin DESIGN cell)

OBJECT MEASURED (B22): WITHIN-COUNTRY position, pooled across economies, plus per-economy
sign distributions. The only cross-economy statistics are U34 Secondary 2's composition
terms, labelled as such. Single wave (2024) -- no trend language.

Gates: M1 (weights, enforced by micro.py) - M2 (unweighted cell n >= 100) - M3 (country-file
reproduction, run in U34x and binding on family membership).
Inference: economy-cluster bootstrap (B6), Kish neff beside every nominal n (B10),
log-odds twin beside every pp gap (B13), pass counts written `k of N` (B23).
"""
import numpy as np
import pandas as pd

from micro import Micro

NBOOT_U34 = 500
NBOOT_U35 = 2000
RNG = np.random.default_rng(20260906)
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
COUNTRY_CSV = "../01_Data/GlobalFindexDatabase2025.csv"

# --- candidate family for U34: binary items plausibly on the full 98-economy module base.
# Membership is decided MECHANICALLY in U34x by the non-null rule; this is only the pool.
U34_POOL = ["account", "account_fin", "account_mob", "dig_account", "saved", "borrowed",
            "anydigpayment", "merchantpay_dig", "pay_utilities", "domestic_remittances",
            "fin17a", "fin17c", "fin22a", "fin22b", "fin22d", "fin22e"]
EXCLUDED_ITEM19_4 = ["fin22a"]          # agenda item 19.4: unexplained micro/country defect

# columns that need U33x's residual binarisation (coded 1/2 substantive, 3/4/5 residual)
CODED_1TO5 = ["fin17a", "fin17b", "fin17c", "fin17e", "fin17f",
              "fin22a", "fin22b", "fin22c", "fin22d", "fin22e", "fin22f"]
COUNTRY_TWIN = {"account": "account_t_d", "account_fin": "fiaccount_t_d",
                "account_mob": "mobileaccount_t_d", "saved": "save_any_t_d",
                "borrowed": "borrow_any_t_d", "anydigpayment": "g20_any",
                "dig_account": "dig_acc", "merchantpay_dig": "merchant_pay",
                "fin17a": "fin17a", "fin17c": "fin17c",
                "fin22a": "fin22a", "fin22b": "fin22b", "fin22d": "fin22d", "fin22e": "fin22e"}

# --- U35 arms, fixed in the pre-registration
BEHAVIOUR_ARM = [("fin17a", "saved"), ("fin17c", "saved"),
                 ("fin22b", "borrowed"), ("fin22d", "borrowed"), ("fin22e", "borrowed")]
STATUS_ARM = [("saved", "account"), ("borrowed", "account"), ("anydigpayment", "account"),
              ("merchantpay_dig", "account"), ("pay_utilities", "account"),
              ("domestic_remittances", "account")]
# registered population-denominator signs (B15)
REG_SIGN_POP = {"fin17a": "+", "fin17c": "-", "fin22b": "+", "fin22d": "-", "fin22e": "+",
                "saved": "+", "borrowed": "+", "anydigpayment": "+", "merchantpay_dig": "+",
                "pay_utilities": "+", "domestic_remittances": "+"}

AXES = [
    ("education", "educ", lambda d: pd.to_numeric(d["educ"], errors="coerce") >= 2,
     lambda d: pd.to_numeric(d["educ"], errors="coerce") == 1, "secondary+", "primary or less"),
    ("income", "inc_q", lambda d: pd.to_numeric(d["inc_q"], errors="coerce") >= 3,
     lambda d: pd.to_numeric(d["inc_q"], errors="coerce") <= 2, "richest 60%", "poorest 40%"),
    ("age", "age", lambda d: pd.to_numeric(d["age"], errors="coerce") >= 25,
     lambda d: pd.to_numeric(d["age"], errors="coerce") < 25, "25+", "15-24"),
    ("laborforce", "emp_in", lambda d: pd.to_numeric(d["emp_in"], errors="coerce") == 1,
     lambda d: pd.to_numeric(d["emp_in"], errors="coerce") == 0, "in labour force", "out"),
    ("gender", "female", lambda d: pd.to_numeric(d["female"], errors="coerce") == 1,
     lambda d: pd.to_numeric(d["female"], errors="coerce") == 2, "men", "women"),
    ("urbanicity", "urbanicity", lambda d: pd.to_numeric(d["urbanicity"], errors="coerce") == 2,
     lambda d: pd.to_numeric(d["urbanicity"], errors="coerce") == 1, "urban", "rural"),
]


# --------------------------------------------------------------------- helpers
def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def binarise(s, residual_to_missing):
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
    """Per-economy sufficient statistics (U28's disclosed method): sum(w), sum(w*y)."""
    d = df[mask & df[ycol].notna() & df[wcol].notna()]
    g = d.groupby("economy")
    return pd.DataFrame({"sw": g[wcol].sum(),
                         "swy": g.apply(lambda x: float((x[wcol] * x[ycol]).sum()),
                                        include_groups=False)})


def gap_with_ci(df, ycol, wcol, mA, mB, nboot):
    A = cluster_stats(df, ycol, wcol, mA)
    B = cluster_stats(df, ycol, wcol, mB)
    econ = sorted(set(A.index) | set(B.index))
    A = A.reindex(econ).fillna(0.0)
    B = B.reindex(econ).fillna(0.0)
    rA = A["swy"].sum() / A["sw"].sum() * 100 if A["sw"].sum() > 0 else np.nan
    rB = B["swy"].sum() / B["sw"].sum() * 100 if B["sw"].sum() > 0 else np.nan
    gap = rA - rB
    lo_gap = float(logodds(rA) - logodds(rB))
    nA = int(df[mA & df[ycol].notna()].shape[0])
    nB = int(df[mB & df[ycol].notna()].shape[0])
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
    return dict(rA=rA, rB=rB, gap=gap, lo=lo_gap, ci=ci, lci=lci, nA=nA, nB=nB, k=k)


def fmt_gap(g):
    return (f"{g['rA']:6.2f} vs {g['rB']:6.2f}  gap {g['gap']:+7.2f}pp "
            f"[{g['ci'][0]:+7.2f},{g['ci'][1]:+7.2f}]  log-odds {g['lo']:+6.3f} "
            f"[{g['lci'][0]:+6.3f},{g['lci'][1]:+6.3f}]  n {g['nA']}/{g['nB']}  econ {g['k']}")


def wcorr(x, y, w=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    if w is None:
        w = np.ones_like(x)
    w = np.asarray(w, float)
    m &= np.isfinite(w)
    x, y, w = x[m], y[m], w[m]
    if len(x) < 3:
        return np.nan
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    sx = np.sqrt(np.average((x - mx) ** 2, weights=w))
    sy = np.sqrt(np.average((y - my) ** 2, weights=w))
    return float(cov / (sx * sy)) if sx > 0 and sy > 0 else np.nan


# --------------------------------------------------------------------- U34x
def u34x(mi):
    print("=" * 112)
    print("U34x — EXPLORATORY structural mapping pass (peek rule). No subgroup gap is computed here.")
    print("=" * 112)
    df = mi.df
    base_mask = df["fin17a"].notna()
    base_n = int(base_mask.sum())
    base_econ = sorted(df.loc[base_mask, "economy"].unique())
    print(f"\nFULL MODULE BASE: {base_n:,} respondents, {len(base_econ)} economies "
          f"(the U24/U28/U29/U30/U33 base). Kish neff on its weights: "
          f"{kish(df.loc[base_mask, 'wgt']):,.0f}")

    b = df[base_mask]
    print("\n1) MEMBERSHIP RULE for U34: non-null count on the base == base size")
    print(f"{'col':22s} {'nonnull_on_base':>16s} {'econ':>5s} {'full base?':>11s}  codes")
    members = []
    for c in U34_POOL:
        if c not in df.columns:
            print(f"{c:22s} {'MISSING COLUMN':>16s}")
            continue
        v = pd.to_numeric(b[c], errors="coerce")
        nn = int(v.notna().sum())
        ne = b.loc[v.notna(), "economy"].nunique()
        full = nn == base_n
        codes = sorted(int(x) for x in v.dropna().unique())[:6]
        print(f"{c:22s} {nn:>16,d} {ne:>5d} {('YES' if full else 'no'):>11s}  {codes}")
        if full:
            members.append(c)
    print(f"\n   pool {len(U34_POOL)}; on the full base: {len(members)} -> {members}")
    for c in EXCLUDED_ITEM19_4:
        if c in members:
            members.remove(c)
            print(f"   EXCLUDED under agenda item 19.4 (unexplained micro/country defect): {c}")

    print("\n2) M3 IDENTIFICATION against the country file (2024, group=='all'); "
          "binarisation chosen per column by the smaller median |dev|")
    cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
    cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")]
    coding = {}
    print(f"{'col':22s} {'twin':>18s} {'treatment':>18s} {'econ':>5s} {'median|dev|':>12s} "
          f"{'max|dev|':>10s}  admissible(<=1.00pp)")
    for c in members:
        twin = COUNTRY_TWIN.get(c)
        if twin is None or twin not in cf.columns:
            coding[c] = False
            print(f"{c:22s} {'(no country twin)':>18s} {'residual->0':>18s} "
                  f"{'-':>5s} {'-':>12s} {'-':>10s}  n/a — kept, M3 not applicable")
            continue
        ctr = cf.set_index("countrynewwb")[twin] * 100
        best = None
        for res_missing in ((False, True) if c in CODED_1TO5 else (False,)):
            y = binarise(b[c], res_missing) if c in CODED_1TO5 else pd.to_numeric(b[c], errors="coerce")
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
            tag = "residual->missing" if res_missing else "residual->0"
            print(f"{c:22s} {twin:>18s} {tag:>18s} {len(devs):>5d} {med:>12.3f} {mx:>10.3f}  "
                  f"{'YES' if med <= 1.00 else 'NO'}")
            if best is None or med < best[1]:
                best = (res_missing, med)
        coding[c] = best[0] if best else False

    print("\n3) U35 ARM MEMBERSHIP (registered arms; drops printed and EXECUTED)")
    arms = {"BEHAVIOUR": [], "STATUS": []}
    for label, arm in [("BEHAVIOUR", BEHAVIOUR_ARM), ("STATUS", STATUS_ARM)]:
        for item, cond in arm:
            v = pd.to_numeric(b[item], errors="coerce")
            cv = pd.to_numeric(b[cond], errors="coerce")
            nn, nc = int(v.notna().sum()), int((cv == 1).sum())
            binary = set(int(x) for x in v.dropna().unique()) <= {0, 1} or item in CODED_1TO5
            full = nn == base_n
            if full and binary:
                arms[label].append((item, cond))
                ok = "KEPT (full base, binary)"
            elif not full:
                ok = f"DROPPED — not on full base ({nn:,} of {base_n:,})"
            else:
                ok = "DROPPED — not a binary column on this base"
            print(f"   {label:9s} {item:22s} base={cond:14s} conditional n={nc:>7,d}  {ok}")
    print(f"   surviving arms: BEHAVIOUR {len(arms['BEHAVIOUR'])} of {len(BEHAVIOUR_ARM)} · "
          f"STATUS {len(arms['STATUS'])} of {len(STATUS_ARM)} (B23 form)")

    print("\n4) DENOMINATOR ARITHMETIC on the full base (weighted %, population denominator)")
    for c in ["account", "saved", "borrowed", "anydigpayment"]:
        r, _ = wmean_pp(pd.to_numeric(b[c], errors="coerce"), b["wgt"])
        print(f"   {c:22s} {r:6.2f}%   Kish neff of the conditional base weights: "
              f"{kish(b.loc[pd.to_numeric(b[c], errors='coerce') == 1, 'wgt']):>9,.0f}")
    return members, coding, base_mask, arms


# --------------------------------------------------------------------- U34
def u34(mi, members, coding, base_mask):
    print("\n" + "=" * 112)
    print("U34 — REGISTERED. Is pooled/within sign DISAGREEMENT confined to SMALL pooled gaps?")
    print("=" * 112)
    df = mi.df[base_mask].copy()
    df["w"] = df["wgt"]
    for c in members:
        df["b_" + c] = (binarise(df[c], coding.get(c, False)) if c in CODED_1TO5
                        else pd.to_numeric(df[c], errors="coerce"))

    # cells corresponding to standing micro keeps, flagged for the registered secondary
    STANDING = {("account", "education"): "U7", ("account", "laborforce"): "U13",
                ("fin17a", "education"): "U4", ("anydigpayment", "age"): "U2",
                ("fin22d", "education"): "U29", ("fin22d", "income"): "U29",
                ("saved", "education"): "U30"}

    econs = sorted(df["economy"].unique())
    rows = []
    print(f"\n{'item':16s} {'axis':11s} {'pooled gap':>11s} {'log-odds':>9s} "
          f"{'boot CI':>20s} {'econ':>5s} {'same-sign %':>11s} {'median w/in':>12s} "
          f"{'stratum':>8s} {'DISAGREE':>9s} {'keep':>5s}")
    print("-" * 112)
    for c in members:
        y = "b_" + c
        for axis, dcol, fa, fb, la, lb in AXES:
            mA, mB = fa(df), fb(df)
            nA = int((mA & df[y].notna()).sum())
            nB = int((mB & df[y].notna()).sum())
            if nA < 100 or nB < 100:
                continue
            g = gap_with_ci(df, y, "w", mA, mB, NBOOT_U34)
            # within-country distribution, M2 in both arms per economy
            per = []
            for e in econs:
                d = df[df["economy"] == e]
                a = d[mA.reindex(d.index).fillna(False) & d[y].notna()]
                bb = d[mB.reindex(d.index).fillna(False) & d[y].notna()]
                if len(a) < 100 or len(bb) < 100:
                    continue
                ra, _ = wmean_pp(a[y], a["w"])
                rb, _ = wmean_pp(bb[y], bb["w"])
                per.append(ra - rb)
            if len(per) < 10:
                continue
            per = np.array(per, dtype=float)
            sgn = np.sign(g["gap"])
            same = float((np.sign(per) == sgn).sum()) / len(per) * 100 if sgn != 0 else np.nan
            med = float(np.median(per))
            if sgn == 0:
                stratum, dis = "zero", None
            else:
                stratum = ">=5pp" if abs(g["gap"]) >= 5.0 else "<5pp"
                dis = bool(same < 50.0)
            keep_id = STANDING.get((c, axis), "")
            rows.append(dict(item=c, axis=axis, gap=g["gap"], lo=g["lo"], ci=g["ci"],
                             k=len(per), same=same, med=med, stratum=stratum,
                             dis=dis, keep=keep_id, nA=g["nA"], nB=g["nB"]))
            print(f"{c:16s} {axis:11s} {g['gap']:>+11.2f} {g['lo']:>+9.3f} "
                  f"[{g['ci'][0]:+8.2f},{g['ci'][1]:+8.2f}] {len(per):>5d} "
                  f"{same:>11.1f} {med:>+12.2f} {stratum:>8s} "
                  f"{('YES' if dis else ('-' if dis is None else 'no')):>9s} {keep_id:>5s}")

    R = pd.DataFrame(rows)
    big = R[R["stratum"] == ">=5pp"]
    small = R[R["stratum"] == "<5pp"]
    zero = R[R["stratum"] == "zero"]
    rb = float(big["dis"].mean() * 100) if len(big) else np.nan
    rs = float(small["dis"].mean() * 100) if len(small) else np.nan

    print("\n" + "-" * 112)
    print(f"CELLS TESTED: {len(R)} of a possible {len(members) * len(AXES)} "
          f"({len(members)} items x {len(AXES)} axes); "
          f"{len(members) * len(AXES) - len(R)} dropped on M2 or the 10-economy floor.")
    print(f"  stratum |gap| >= 5pp : {int(big['dis'].sum()) if len(big) else 0} of {len(big)} "
          f"disagree = {rb:.1f}%")
    print(f"  stratum |gap| <  5pp : {int(small['dis'].sum()) if len(small) else 0} of {len(small)} "
          f"disagree = {rs:.1f}%")
    print(f"  exact-zero cells excluded from both strata: {len(zero)}")

    h1 = bool(rb <= 10.0)
    h2 = bool((rs - rb) >= 15.0)
    print(f"\n  H1 bar: >=5pp disagreement rate <= 10%          -> {rb:.1f}%  "
          f"{'PASS' if h1 else 'FAIL'}")
    print(f"  H2 bar: (<5pp rate) - (>=5pp rate) >= +15pp     -> {rs - rb:+.1f}pp  "
          f"{'PASS' if h2 else 'FAIL'}")
    verdict = "KEEP" if (h1 and h2) else "DISCARD"
    print(f"\n  >>> REGISTERED VERDICT: {verdict}  (H1 {int(h1)} / H2 {int(h2)})")
    if not h1:
        print("      H1 FAILED -> the standing micro keeps are at risk; failing cells named below.")

    # cell-level bootstrap on the rate difference (labelled: NOT a country bootstrap)
    if len(big) and len(small):
        bg = big["dis"].to_numpy(dtype=float)
        sm = small["dis"].to_numpy(dtype=float)
        d = []
        for _ in range(2000):
            d.append(sm[RNG.integers(0, len(sm), len(sm))].mean() * 100
                     - bg[RNG.integers(0, len(bg), len(bg))].mean() * 100)
        print(f"      CELL-LEVEL bootstrap on the rate difference (resamples CELLS, not "
              f"economies): {np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f}pp")

    print("\nSECONDARY 1 (registered, no bar) — cells corresponding to STANDING MICRO KEEPS")
    print("-" * 112)
    st = R[R["keep"] != ""]
    for _, r in st.iterrows():
        print(f"  {r['keep']:>4s}  {r['item']:16s} {r['axis']:11s} gap {r['gap']:+7.2f}pp  "
              f"same-sign {r['same']:5.1f}% of {int(r['k'])} economies  median within "
              f"{r['med']:+6.2f}pp  -> {'DISAGREEMENT' if r['dis'] else 'agrees'}")
    ndis = int(st["dis"].sum()) if len(st) else 0
    print(f"  {ndis} of {len(st)} standing-keep cells disagree "
          f"{'— A LIVE CORRECTION' if ndis else '— no correction owed'}.")

    print("\nSECONDARY 2 (registered, no bar) — CROSS-ECONOMY composition term on every "
          "disagreeing cell (B22: a cross-economy statement only)")
    print("-" * 112)
    dis_rows = R[R["dis"] == True]
    if not len(dis_rows):
        print("  no disagreeing cells.")
    for _, r in dis_rows.iterrows():
        y = "b_" + r["item"]
        axis = [a for a in AXES if a[0] == r["axis"]][0]
        rate, share, popw = [], [], []
        for e in econs:
            d = df[df["economy"] == e]
            yy = d[y]
            if yy.notna().sum() < 100:
                continue
            rr, _ = wmean_pp(yy, d["w"])
            adv = axis[2](d)
            dis_ = axis[3](d)
            den = (adv | dis_) & yy.notna()
            if den.sum() < 100:
                continue
            sh, _ = wmean_pp(adv[den].astype(float), d.loc[den, "w"])
            rate.append(rr)
            share.append(sh)
            popw.append(float(d["w"].sum()))
        rw = wcorr(share, rate, popw)
        ru = wcorr(share, rate)
        print(f"  {r['item']:16s} {r['axis']:11s} r(item rate, share {axis[4]}) over "
              f"{len(rate)} economies = {rw:+.3f} weighted / {ru:+.3f} unweighted")

    print("\nGATES AND INFERENCE (U34)")
    print("-" * 112)
    print(f"  M1 weighted throughout (micro.py). M2 enforced pooled AND per economy in both arms.")
    print(f"  M3 run in U34x and binding on family membership.")
    print(f"  B6 economy-cluster bootstrap, {NBOOT_U34} draws, on every pooled gap above.")
    print(f"  B10 Kish neff of the base {kish(df['w']):,.0f} against a nominal {len(df):,} — "
          f"no significance language attaches to either.")
    print(f"  B13 log-odds twin printed beside every pp gap.")
    print(f"  B23 pass counts written `k of N`; every cell here has exactly ONE testable wave "
          f"(2024), so nothing in U34 may be called replicated.")
    return R


# --------------------------------------------------------------------- U35
def u35(mi, coding, base_mask, arms):
    print("\n" + "=" * 112)
    print("U35 — REGISTERED. Does the DENOMINATOR flip a gap's sign only where the base is a "
          "BEHAVIOUR?")
    print("=" * 112)
    df = mi.df[base_mask].copy()
    df["w"] = df["wgt"]
    allitems = sorted({i for i, _ in arms["BEHAVIOUR"] + arms["STATUS"]})
    for c in allitems:
        df["b_" + c] = (binarise(df[c], coding.get(c, False)) if c in CODED_1TO5
                        else pd.to_numeric(df[c], errors="coerce"))
    for c in ["saved", "borrowed", "account"]:
        df["c_" + c] = pd.to_numeric(df[c], errors="coerce")

    mE_hi = pd.to_numeric(df["educ"], errors="coerce") >= 2
    mE_lo = pd.to_numeric(df["educ"], errors="coerce") == 1
    mA_yes = df["c_account"] == 1
    mA_no = df["c_account"] == 0

    results = []
    for label, arm in [("BEHAVIOUR", arms["BEHAVIOUR"]), ("STATUS", arms["STATUS"])]:
        print(f"\n{label} ARM — education gap (secondary+ minus primary or less)")
        print("-" * 112)
        for item, cond in arm:
            y = "b_" + item
            cm = df["c_" + cond] == 1
            gp = gap_with_ci(df, y, "w", mE_hi, mE_lo, NBOOT_U35)
            gc = gap_with_ci(df, y, "w", mE_hi & cm, mE_lo & cm, NBOOT_U35)
            pp_flip = bool(np.sign(gp["gap"]) != np.sign(gc["gap"]))
            lo_flip = bool(np.sign(gp["lo"]) != np.sign(gc["lo"]))
            flip = bool(pp_flip and lo_flip)
            reg = REG_SIGN_POP[item]
            got = "+" if gp["gap"] > 0 else "-"
            m2 = min(gp["nA"], gp["nB"], gc["nA"], gc["nB"])
            print(f"  {item:22s} base={cond:11s}")
            print(f"    population   {fmt_gap(gp)}")
            print(f"    conditional  {fmt_gap(gc)}")
            print(f"    registered pop sign {reg}, observed {got} "
                  f"{'(as registered)' if reg == got else '*** OPPOSITE to registration (B15) ***'}"
                  f";  pp flip {pp_flip}, log-odds flip {lo_flip} -> "
                  f"{'FLIP' if flip else ('pp-only flip: B13 says the pp version is the artifact -> NO FLIP' if pp_flip else 'no flip')}"
                  f";  M2 min cell n {m2:,}")
            print(f"    Kish neff  population {kish(df['w']):,.0f} / conditional "
                  f"{kish(df.loc[cm, 'w']):,.0f}  (B25 applied to a conditional base: the child "
                  f"prints beside the parent)")
            results.append(dict(arm=label, item=item, cond=cond, gap_pop=gp["gap"],
                                gap_cond=gc["gap"], lo_pop=gp["lo"], lo_cond=gc["lo"],
                                pp_flip=pp_flip, lo_flip=lo_flip, flip=flip,
                                reg_ok=(reg == got)))

    R = pd.DataFrame(results)
    beh = R[R["arm"] == "BEHAVIOUR"]
    sta = R[R["arm"] == "STATUS"]
    nb, ns = int(beh["flip"].sum()), int(sta["flip"].sum())
    print("\n" + "-" * 112)
    print(f"FLIP COUNTS (B23 form): BEHAVIOUR {nb} of {len(beh)} · STATUS {ns} of {len(sta)}")
    print(f"  pp-only flips discarded by B13: BEHAVIOUR "
          f"{int((beh['pp_flip'] & ~beh['lo_flip']).sum())} · STATUS "
          f"{int((sta['pp_flip'] & ~sta['lo_flip']).sum())}")
    print(f"  registered population signs correct on {int(R['reg_ok'].sum())} of {len(R)} items "
          f"(B15)")
    c1 = bool(nb >= 3)
    c2 = bool(ns <= 1)
    print(f"\n  bar A: behaviour flips >= 3 (of 5 registered) -> {nb} of {len(beh)}  {'PASS' if c1 else 'FAIL'}")
    print(f"  bar B: status flips    <= 1 (of 6 registered) -> {ns} of {len(sta)}  {'PASS' if c2 else 'FAIL'}")
    verdict = "KEEP" if (c1 and c2) else "DISCARD"
    print(f"\n  >>> REGISTERED VERDICT: {verdict}")
    if not c1 and nb == 0 and ns == 0:
        print("      NEITHER arm flips -> U33's fin17c cell is idiosyncratic (registered branch).")
    if nb and ns and nb <= ns:
        print("      the STATUS arm flips as often as the BEHAVIOUR arm -> the item-type "
              "explanation is REJECTED (registered branch).")

    print("\nSECONDARY (registered, no bar) — the ACCESS gap on the BEHAVIOUR arm only")
    print("-" * 112)
    for item, cond in arms["BEHAVIOUR"]:
        y = "b_" + item
        cm = df["c_" + cond] == 1
        gp = gap_with_ci(df, y, "w", mA_yes, mA_no, NBOOT_U35)
        gc = gap_with_ci(df, y, "w", mA_yes & cm, mA_no & cm, NBOOT_U35)
        f_pp = np.sign(gp["gap"]) != np.sign(gc["gap"])
        f_lo = np.sign(gp["lo"]) != np.sign(gc["lo"])
        print(f"  {item:12s} population {gp['gap']:+7.2f}pp (lo {gp['lo']:+6.3f}) -> "
              f"conditional {gc['gap']:+7.2f}pp (lo {gc['lo']:+6.3f})  "
              f"{'FLIP' if (f_pp and f_lo) else ('pp-only -> no flip' if f_pp else 'no flip')}")

    print("\nGATES AND INFERENCE (U35)")
    print("-" * 112)
    print(f"  M1 weighted throughout. M2 minimum cell n printed per item above.")
    print(f"  M3 binding on membership, run in U34x.")
    print(f"  B6 economy-cluster bootstrap, {NBOOT_U35} draws, on every gap.")
    print(f"  B10/B25 Kish neff printed for the population base and each conditional base.")
    print(f"  B13 log-odds twin decisive: a pp-only sign change is NOT counted as a flip.")
    print(f"  Single wave (2024). Cross-sectional description only — no trend language.")
    return R


if __name__ == "__main__":
    mi = Micro()
    members, coding, base_mask, arms = u34x(mi)
    u34(mi, members, coding, base_mask)
    u35(mi, coding, base_mask, arms)
