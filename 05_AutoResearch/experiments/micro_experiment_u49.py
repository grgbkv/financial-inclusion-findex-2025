"""U49 — agenda item 40.4. Does `ask_med` separate M3 passes from M3 failures, on the family
U38's own coding rule threw away?  Registered 2026-09-27 BEFORE running. Pays rule B17.

CLAUSE 0 (B30 c1/c3): the `fin` block codes DK/RF as 3/4 and the `con` block as 8/9, so U38's
fixed CODES = {7,8,9,97,98,99} read every `fin` two-valued item as `categorical` and excluded 74
columns as "not rate-valued". Print the observed value set of every column used and DERIVE the
recoding from it, affirmative = 1 (B30 addendum).

PRIMARY (continuous, B31): Spearman rho(ask_med, dev_med) over the FRESH pairs.
   predicted sign NEGATIVE (B15); bar rho <= -0.50 AND the 2,000-draw pair-bootstrap
   percentile interval's UPPER bound <= -0.30.
B33 COMPANION (magnitude-sensitive): group means / min / max of dev_med and the separation margin;
   bar: the group means differ by >= 20pp.
DERIVED SUMMARY, declared LOSSY (B31): the 2x2 of M3 pass x ask split, bar >= 50pp; it cannot
   rescue a failing primary.
"""
import glob
import subprocess

import numpy as np
import pandas as pd

from micro import Micro, COUNTRY_CSV

pd.set_option("display.width", 220)

# ------------------------------------------------------------------ registration constants
BAR_RHO = -0.50
BAR_CI_HI = -0.30
BAR_MEANS_PP = 20.0
BAR_DERIVED_PP = 50.0
ASK_SPLIT = 99.99
TOL = 1.0                     # micro.py's own M3 tolerance
MIN_N_ECON = 30               # clause 3 micro-arm floor
MIN_N_ECON_ROBUST = 100       # the declared M2 robustness floor
MIN_ECONOMIES = 10            # a pair enters with >= 10 comparable economies
N_BOOT = 2000
PIN_TODAY = "2d73561"         # B44
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
NOT_ITEMS = {"year", "pop_adult"}
DKRF = {3, 4}                 # the `fin` block's DK / RF codes, VERIFIED in clause 0
CODES_CON = {7, 8, 9, 97, 98, 99}

print("=" * 112)
print("U49 — `ask_med` as a free pre-test for M3, on the 74 pairs U38's code set discarded")
print("      agenda item 40.4 · pays rule B17 (micro quota, due 2026-09-27)")
print("=" * 112)

print("\nB46 — THE WORKED CELL, printed before anything is computed:")
_a = pd.Series([100.0, 40.0]); _d = pd.Series([0.0, 30.0])
print(f"   ask_med = (100, 40), dev_med = (0.0, 30.0)  ->  Spearman = "
      f"{_a.corr(_d, method='spearman'):+.2f}   <= {BAR_RHO:+.2f} and NEGATIVE  ->  PASS")
print("   The inequality and the English agree.")

mi = Micro()
df = mi.df
cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
cf["year"] = cf["year"].replace(2022, 2021)
cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")].set_index("countrynewwb")

# ================================================================== CLAUSE 1 — candidate family
print("\n" + "=" * 112)
print("CLAUSE 1 — CANDIDATE FAMILY: identically-named micro/country columns, excluding `con*`")
print("=" * 112)
cands = [c for c in df.columns
         if c in cf.columns and c not in NOT_ITEMS and not c.startswith("con")]
n_con = len([c for c in df.columns if c in cf.columns and c.startswith("con")])
print(f"   identically-named columns in both files : "
      f"{len([c for c in df.columns if c in cf.columns and c not in NOT_ITEMS])}")
print(f"   of which `con*` (U38 ruled on those)    : {n_con}")
print(f"   CANDIDATES for this experiment          : {len(cands)}")

# ================================================================== CLAUSE 0 — coding, derived
print("\n" + "=" * 112)
print("CLAUSE 0 (B30 c1 + c3) — OBSERVED VALUE SETS, and why U38's detector discarded all of them")
print("=" * 112)


def observed(col):
    v = pd.to_numeric(df[col], errors="coerce").dropna()
    if v.empty:
        return set()
    return set(int(x) for x in v.unique() if float(x).is_integer())


rows = []
for c in cands:
    vals = observed(c)
    core_con = vals - CODES_CON            # U38's constant
    core_fin = vals - DKRF                 # the `fin` block's actual DK/RF codes
    rows.append({"col": c, "values": "|".join(map(str, sorted(vals))),
                 "u38_scheme": ("binary01" if core_con == {0, 1} else
                                "binary12" if core_con == {1, 2} else
                                "categorical" if 0 < len(core_con) <= 8 else "other"),
                 "derived_scheme": ("binary12" if core_fin == {1, 2} else
                                    "binary01" if core_fin == {0, 1} else "other"),
                 "affirmative": 1})
C0 = pd.DataFrame(rows)
print(C0["u38_scheme"].value_counts().to_string())
print("\n   DERIVED scheme (DK/RF = {3, 4} removed instead of {7,8,9,97,98,99}):")
print(C0["derived_scheme"].value_counts().to_string())
print(f"\n   observed value sets present in the family : "
      f"{sorted(C0['values'].unique())}")
print("   AFFIRMATIVE VALUE = 1 under every scheme present (B30 addendum: a detector that gets")
print("   the scheme right can still get the DIRECTION wrong, and the majority scheme will not")
print("   warn you).  Every column below is recoded 1 -> 1, every other non-null value -> 0.")
two_valued = C0[C0["derived_scheme"] == "binary12"]["col"].tolist()
print(f"\n   columns that are two-valued Yes/No once DK/RF is read correctly : "
      f"{len(two_valued)} of {len(cands)}")
C0.to_csv("u49_coding.csv", index=False)

# ================================================================== CLAUSE 2 — freshness, CELL grain
print("\n" + "=" * 112)
print("CLAUSE 2 (B45) — FRESHNESS AT CELL GRAIN, pinned to " + PIN_TODAY + " (B44)")
print("=" * 112)
print("   A candidate is excluded only where a COMMITTED ARTIFACT COMPUTES THE SAME RELATION on it")
print("   — a micro-versus-country deviation. Being named somewhere excludes nothing.\n")
EXCLUDERS = {}
for art in sorted(glob.glob("*.csv") + glob.glob("*addendum.txt")):
    try:
        txt = open(art, errors="ignore").read()
    except Exception:
        continue
    low = txt.lower().split("\n")[0] if art.endswith(".csv") else txt.lower()
    # does this artifact record a micro-vs-country deviation at all?
    records_dev = any(k in low for k in ("med_dev", "max_dev", "med,mx", "|dev|", "m3"))
    if not records_dev:
        continue
    for c in cands:
        if any(f in txt for f in (f",{c},", f"\n{c},", f"{c} ", f"{c}\t")):
            EXCLUDERS.setdefault(c, []).append(art)
excluded = sorted(EXCLUDERS)
fresh = [c for c in cands if c not in EXCLUDERS]
print(f"{'column':14s} {'excluded by'}")
for c in excluded:
    print(f"{c:14s} {', '.join(sorted(set(EXCLUDERS[c])))}")
print(f"\n   EXCLUDED as peeked on the same relation : {len(excluded)}")
print(f"   FRESH pairs                             : {len(fresh)}")
print(f"   B44 set difference against the registration's declared list of 22 excluders:")
DECLARED = ["fh1", "fh2", "fin3", "fin7", "fin8", "fin11_0", "fin11_1", "fin14c", "fin15",
            "fin16", "fin17a", "fin17c", "fin19", "fin20", "fin21", "fin22a", "fin22b",
            "fin22d", "fin22e", "fin26b", "fin35", "fin41"]
print(f"     missing from the detector's output : {sorted(set(DECLARED) - set(excluded))}")
print(f"     extra in the detector's output     : {sorted(set(excluded) - set(DECLARED))}")
print("   `fin36a` carries its ask_med (the PREDICTOR) in u48x_structure.csv and no deviation")
print("   anywhere, so it stays IN; the primary is reported both with and without it.")

# ================================================================== CLAUSE 3 — per-arm gates
print("\n" + "=" * 112)
print("CLAUSE 3 (B32 addendum) — PER-ARM GATES, with the drop reason COMPUTED per cell (B30 c2)")
print("=" * 112)


def recode(col):
    v = pd.to_numeric(df[col], errors="coerce")
    y = pd.Series(np.nan, index=df.index, dtype=float)
    y[v.notna()] = 0.0
    y[v == 1] = 1.0
    return y


def recode_drop_dkrf(col):
    v = pd.to_numeric(df[col], errors="coerce")
    y = pd.Series(np.nan, index=df.index, dtype=float)
    y[v == 1] = 1.0
    y[v == 2] = 0.0
    return y


def measure(col, recoder, min_n):
    """Return per-pair statistics plus the per-arm drop bookkeeping."""
    raw = df[col]
    y = recoder(col)
    work = pd.DataFrame({"e": df["economy"], "y": y, "w": df["wgt"],
                         "nn": raw.notna()})
    ask = work.groupby("e")["nn"].mean() * 100.0
    ask_med = float(ask[ask > 0].median()) if (ask > 0).any() else np.nan
    devs, drop_micro, drop_country = [], 0, 0
    ok = work.dropna(subset=["y", "w"])
    for e, g in ok.groupby("e"):
        if len(g) < min_n:
            drop_micro += 1
            continue
        key = NAME_MAP.get(e, e)
        if key not in cf.index:
            drop_country += 1
            continue
        cv = cf.loc[key, col]
        if isinstance(cv, pd.Series):
            cv = cv.iloc[0]
        if pd.isna(cv):
            drop_country += 1
            continue
        mv = float(np.average(g["y"], weights=g["w"])) * 100.0
        devs.append(abs(mv - float(cv) * 100.0))
    return ask_med, np.array(devs), drop_micro, drop_country


def build(cols, recoder, min_n):
    out = []
    for c in cols:
        ask_med, devs, dm, dc = measure(c, recoder, min_n)
        out.append({"col": c, "ask_med": ask_med, "n_econ": len(devs),
                    "dev_med": float(np.median(devs)) if len(devs) else np.nan,
                    "dev_max": float(devs.max()) if len(devs) else np.nan,
                    "drop_micro_arm": dm, "drop_country_arm": dc,
                    "entered": bool(len(devs) >= MIN_ECONOMIES)})
    return pd.DataFrame(out)


F = build(fresh, recode, MIN_N_ECON)
F["m3_pass"] = F["dev_med"] <= TOL
F["ask_hi"] = F["ask_med"] >= ASK_SPLIT
IN = F[F["entered"]].copy()
OUTF = F[~F["entered"]]
print(f"   fresh candidates                      : {len(F)}")
print(f"   ENTERED (>= {MIN_ECONOMIES} comparable economies) : {len(IN)}")
print(f"   dropped below the economy floor        : {len(OUTF)}  {sorted(OUTF['col'])}")
print(f"\n   per-arm drop totals across the family (the two are NOT interchangeable, B32 addendum):")
print(f"     economies lost to the MICRO arm   (< {MIN_N_ECON} non-null respondents) : "
      f"{int(F['drop_micro_arm'].sum())}")
print(f"     economies lost to the COUNTRY arm (no 2024 group=='all' value)     : "
      f"{int(F['drop_country_arm'].sum())}")
F.to_csv("u49_pairs.csv", index=False)

print(f"\n{'col':14s} {'ask_med':>8s} {'n_ec':>5s} {'dev_med':>9s} {'dev_max':>9s} "
      f"{'dropA':>6s} {'dropB':>6s} {'M3':>5s}")
for _, r in IN.sort_values("ask_med", ascending=False).iterrows():
    print(f"{r['col']:14s} {r['ask_med']:8.2f} {r['n_econ']:5d} {r['dev_med']:9.3f} "
          f"{r['dev_max']:9.3f} {r['drop_micro_arm']:6d} {r['drop_country_arm']:6d} "
          f"{'PASS' if r['m3_pass'] else 'FAIL':>5s}")

# ================================================================== PRIMARY
print("\n" + "=" * 112)
print("PRIMARY (B31, continuous) — Spearman rho(ask_med, dev_med); predicted sign NEGATIVE (B15)")
print("=" * 112)


def spearman_boot(d, draws=N_BOOT, seed=49):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(d))
    out = []
    for _ in range(draws):
        s = rng.choice(idx, size=len(idx), replace=True)
        g = d.iloc[s]
        if g["ask_med"].nunique() < 3 or g["dev_med"].nunique() < 3:
            continue
        out.append(float(g["ask_med"].corr(g["dev_med"], method="spearman")))
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), len(out))


rho = float(IN["ask_med"].corr(IN["dev_med"], method="spearman"))
lo, hi, nd = spearman_boot(IN)
print(f"   frame (B36): the {len(IN)} FRESH pairs surviving clause 3")
print(f"   rho              = {rho:+.4f}   bar <= {BAR_RHO:+.2f}   -> "
      f"{'PASS' if rho <= BAR_RHO else 'FAIL'}")
print(f"   {nd}-draw pair bootstrap 95% interval = [{lo:+.4f}, {hi:+.4f}]   "
      f"upper bound bar <= {BAR_CI_HI:+.2f}   -> {'PASS' if hi <= BAR_CI_HI else 'FAIL'}")
IN_NO36 = IN[IN["col"] != "fin36a"]
rho2 = float(IN_NO36["ask_med"].corr(IN_NO36["dev_med"], method="spearman"))
print(f"   without `fin36a` (ask_med committed, dev not) : rho = {rho2:+.4f} on {len(IN_NO36)} pairs")
PRIM = bool(rho <= BAR_RHO and hi <= BAR_CI_HI)

# ================================================================== B33 companion
print("\n" + "=" * 112)
print("B33 — THE AGGREGATOR IS NAMED (Spearman, a RANK aggregator) AND CARRIES A MAGNITUDE COMPANION")
print("=" * 112)
hi_g = IN[IN["ask_hi"]]
lo_g = IN[~IN["ask_hi"]]
print(f"{'group':34s} {'n':>4s} {'mean dev':>10s} {'median':>9s} {'min':>9s} {'max':>9s} "
      f"{'M3 pass'}")
for nm, g in ((f"ask_med >= {ASK_SPLIT}", hi_g), (f"ask_med <  {ASK_SPLIT}", lo_g)):
    if len(g):
        print(f"{nm:34s} {len(g):4d} {g['dev_med'].mean():10.3f} {g['dev_med'].median():9.3f} "
              f"{g['dev_med'].min():9.3f} {g['dev_med'].max():9.3f} "
              f"{int(g['m3_pass'].sum())} of {len(g)}")
    else:
        print(f"{nm:34s} {0:4d}  EMPTY")
mean_gap = (lo_g["dev_med"].mean() - hi_g["dev_med"].mean()) if len(hi_g) and len(lo_g) else np.nan
margin = ((lo_g["dev_med"].min() - hi_g["dev_med"].max())
          if len(hi_g) and len(lo_g) else np.nan)
print(f"\n   group-mean difference = {mean_gap:+.3f}pp   bar >= {BAR_MEANS_PP:.0f}pp   -> "
      f"{'PASS' if pd.notna(mean_gap) and mean_gap >= BAR_MEANS_PP else 'FAIL'}")
print(f"   SEPARATION MARGIN  min(dev|low ask) - max(dev|high ask) = {margin:+.3f}pp   "
      f"({'separated' if pd.notna(margin) and margin > 0 else 'OVERLAPPING'})")
COMP = bool(pd.notna(mean_gap) and mean_gap >= BAR_MEANS_PP)

# ================================================================== DERIVED, lossy
print("\n" + "=" * 112)
print("DERIVED SUMMARY, DECLARED LOSSY (B31) — the 2x2 of M3 pass x ask split")
print("=" * 112)
pr_hi = (hi_g["m3_pass"].mean() * 100) if len(hi_g) else np.nan
pr_lo = (lo_g["m3_pass"].mean() * 100) if len(lo_g) else np.nan
print(f"   M3 pass rate, ask_med >= {ASK_SPLIT} : {pr_hi:6.2f}%  ({int(hi_g['m3_pass'].sum())} of {len(hi_g)})")
print(f"   M3 pass rate, ask_med <  {ASK_SPLIT} : {pr_lo:6.2f}%  ({int(lo_g['m3_pass'].sum())} of {len(lo_g)})")
print(f"   difference = {pr_hi - pr_lo:+.2f}pp   bar >= {BAR_DERIVED_PP:.0f}pp   -> "
      f"{'PASS' if pd.notna(pr_hi) and pd.notna(pr_lo) and (pr_hi - pr_lo) >= BAR_DERIVED_PP else 'FAIL'}")
print("   This is a CATEGORISATION of the same effect and cannot rescue a failing primary (B31).")

# ================================================================== exceptions, NAMED
print("\n" + "=" * 112)
print("EXCEPTIONS, NAMED RATHER THAN COUNTED")
print("=" * 112)
ex_hi = hi_g[~hi_g["m3_pass"]]
ex_lo = lo_g[lo_g["m3_pass"]]
print(f"   HIGH-ask FAILS ({len(ex_hi)}):")
for _, r in ex_hi.sort_values("dev_med", ascending=False).iterrows():
    print(f"     {r['col']:14s} ask {r['ask_med']:6.2f}  dev_med {r['dev_med']:8.3f}  "
          f"dev_max {r['dev_max']:8.3f}  economies {r['n_econ']}")
print(f"   LOW-ask PASSES ({len(ex_lo)}):")
for _, r in ex_lo.sort_values("dev_med").iterrows():
    print(f"     {r['col']:14s} ask {r['ask_med']:6.2f}  dev_med {r['dev_med']:8.3f}  "
          f"dev_max {r['dev_max']:8.3f}  economies {r['n_econ']}")

# ================================================================== declared legs
print("\n" + "=" * 112)
print("DECLARED SECONDARY LEGS (registered in advance; they do not decide the primary)")
print("=" * 112)
S = build(fresh, recode_drop_dkrf, MIN_N_ECON)
S["m3_pass"] = S["dev_med"] <= TOL
S_IN = S[S["entered"]]
rho_s = float(S_IN["ask_med"].corr(S_IN["dev_med"], method="spearman"))
print(f"   LEG 1 — DK/RF DROPPED from the denominator: rho = {rho_s:+.4f} on {len(S_IN)} pairs; "
      f"M3 pass {int(S_IN['m3_pass'].sum())} of {len(S_IN)}")
print(f"           (primary treatment, DK/RF -> 0: rho = {rho:+.4f}; M3 pass "
      f"{int(IN['m3_pass'].sum())} of {len(IN)})")
R = build(fresh, recode, MIN_N_ECON_ROBUST)
R["m3_pass"] = R["dev_med"] <= TOL
R_IN = R[R["entered"]]
rho_r = float(R_IN["ask_med"].corr(R_IN["dev_med"], method="spearman"))
print(f"   LEG 2 — the M2 floor of {MIN_N_ECON_ROBUST} respondents per economy: rho = {rho_r:+.4f} on "
      f"{len(R_IN)} pairs (from {len(IN)})")
print(f"           economies lost to the MICRO arm at this floor: {int(R['drop_micro_arm'].sum())} "
      f"against {int(F['drop_micro_arm'].sum())} at {MIN_N_ECON}")
print(f"           pairs lost entirely: {sorted(set(IN['col']) - set(R_IN['col']))}")
print("           The registration named this asymmetry in advance: a stricter floor removes")
print("           economies preferentially from the LOW-ask columns that carry one side of the bar.")
S.to_csv("u49_leg_dropdkrf.csv", index=False)
R.to_csv("u49_leg_m2floor.csv", index=False)

# ================================================================== peeked reference
print("\n" + "=" * 112)
print("PEEKED REFERENCE (E85 precedent) — the 22 excluded pairs. EARNS NOTHING.")
print("=" * 112)
Pk = build(excluded, recode, MIN_N_ECON)
Pk["m3_pass"] = Pk["dev_med"] <= TOL
Pk["ask_hi"] = Pk["ask_med"] >= ASK_SPLIT
Pk_IN = Pk[Pk["entered"]]
if len(Pk_IN) >= 3:
    rho_p = float(Pk_IN["ask_med"].corr(Pk_IN["dev_med"], method="spearman"))
    print(f"   rho on the peeked set = {rho_p:+.4f} on {len(Pk_IN)} pairs   (frame: the 22 excluded, B36)")
    ph, pl = Pk_IN[Pk_IN["ask_hi"]], Pk_IN[~Pk_IN["ask_hi"]]
    print(f"   high ask: {int(ph['m3_pass'].sum())} of {len(ph)} pass; "
          f"low ask: {int(pl['m3_pass'].sum())} of {len(pl)} pass")
    f22 = Pk_IN[Pk_IN["col"] == "fin22a"]
    if len(f22):
        r = f22.iloc[0]
        print(f"   the registration's named counterexample `fin22a`: ask {r['ask_med']:.2f}, "
              f"dev_med {r['dev_med']:.3f}pp, dev_max {r['dev_max']:.3f}pp -> "
              f"{'PASS' if r['m3_pass'] else 'FAIL'}")
Pk.to_csv("u49_peeked_reference.csv", index=False)

# ================================================================== verdict
print("\n" + "=" * 112)
print("VERDICT")
print("=" * 112)
print(f"   PRIMARY  (rho <= {BAR_RHO:+.2f} AND CI upper <= {BAR_CI_HI:+.2f}) : "
      f"{'PASS' if PRIM else 'FAIL'}")
print(f"   B33 COMPANION (group means differ by >= {BAR_MEANS_PP:.0f}pp)  : "
      f"{'PASS' if COMP else 'FAIL'}")
print(f"   REGISTERED STATUS: {'keep' if PRIM and COMP else 'discard'}")
print("\n   B22: this measures CROSS-PAIR variation in a property of the INSTRUMENT. It is not a")
print("   within-country position claim and not a gradient claim, so B28 and B29 are NOT ENGAGED.")
print("   B35: `ask_med` is a DENOMINATOR statistic — the share of respondents carrying a value —")
print("   and is NOT worded as a claim about who the questionnaire asked.")
print("   M3 is the OUTCOME here, not a gate. M1 is enforced by micro.py; M2 is leg 2.")
print("\nwritten: u49_coding.csv, u49_pairs.csv, u49_leg_dropdkrf.csv, u49_leg_m2floor.csv, "
      "u49_peeked_reference.csv")
