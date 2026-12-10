"""U38 (pre-registered 2026-09-10) — a ledger-wide CODING and M3 audit of the micro layer.
Pays B17 (a cycle early: 2026-09-11 is a distillation cycle and cannot pay a quota).

WHY NOW. Two of the ledger's own defects are INSTRUMENT defects, not analysis defects, and both
were found by accident: `emp_in` is coded 1/2 not 1/0, so U34's laborforce axis was removed by a
mask matching zero respondents (item 25.2); `fin22a`'s micro/country disagreement is on the record
as UNEXPLAINED (U32). The day before a distillation is the right time to ask, on purpose and at file
scale, how far either defect extends -- because v9 will rest on this layer.

ARM A -- CODING audit of all 199 micro columns. Rule fixed in advance: values read after dropping
  the survey non-response codes {7,8,9,97,98,99}; remaining set exactly {0,1} -> `binary01`,
  exactly {1,2} -> `binary12`, <= 8 integer values -> `categorical`, else `numeric`.
  REGISTERED CLAIM A (B15, sign): `binary12` is the MAJORITY scheme among two-valued micro items.
  BAR >= 50%.  Control (claims nothing): micro.py's ten BINARY_OUTCOMES are all `binary01`.

ARM B -- M3 audit at file scale. Every micro column with an IDENTICALLY-NAMED country column:
  recode by Arm A's scheme, weighted per-economy 2024 aggregate, compared against the country file's
  2024 group=="all" value. Per column: economies compared, median |dev|, max |dev|, share above
  M3's 1.0pp tolerance.
  REGISTERED CLAIM B (B15, sign): the `fin22a` defect is ISOLATED -- FEWER THAN 20% of comparable
  columns carry a median |dev| above 1.0pp. Direction: most columns PASS.

GATES. M1 satisfied (every aggregate weighted). M2 NOT APPLICABLE -- U38 makes no subgroup claim of
any kind, stated in advance so its absence is not read as an omission. B28 not applicable (no
gradient claim). Single-wave 2024 cross-sectional description; no trend language; descriptive only.
"""
import numpy as np
import pandas as pd

from micro import Micro, BINARY_OUTCOMES, COUNTRY_CSV

CODES = {7, 8, 9, 97, 98, 99}
TOL = 1.0                       # M3 tolerance, pp
BAR_A = 0.50
BAR_B = 0.20
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
NOT_ITEMS = {"year", "economy", "economycode", "regionwb", "pop_adult", "wpid_random", "wgt", "age"}


def scheme(s):
    """Mechanical coding detection, rule fixed in the pre-registration."""
    v = pd.to_numeric(s, errors="coerce").dropna()
    if v.empty:
        return "empty", set()
    vals = set(int(x) for x in v.unique() if float(x).is_integer())
    if len(vals) != v.nunique():
        return "numeric", set()
    core = vals - CODES
    if core == {0, 1}:
        return "binary01", core
    if core == {1, 2}:
        return "binary12", core
    if len(core) == 0:
        return "codes-only", core
    if len(core) <= 8:
        return "categorical", core
    return "numeric", core


m = Micro()
df = m.df
print("=" * 92)
print("U38 — ARM A: CODING audit of the micro layer")
print("=" * 92)
rows = []
for c in df.columns:
    sch, core = scheme(df[c])
    rows.append({"col": c, "scheme": sch, "n_nonnull": int(df[c].notna().sum()),
                 "core_values": ",".join(str(x) for x in sorted(core)) if core else ""})
A = pd.DataFrame(rows)
print(f"micro columns: {len(A)}")
print("\n--- scheme counts ---")
for k, v in A["scheme"].value_counts().items():
    print(f"  {k:14s} {v:4d}")

two = A[A["scheme"].isin(["binary01", "binary12"])]
n12 = int((two["scheme"] == "binary12").sum())
n01 = int((two["scheme"] == "binary01").sum())
share12 = n12 / len(two)
print(f"\n--- REGISTERED CLAIM A: `binary12` is the MAJORITY scheme among two-valued items ---")
print(f"  two-valued items : {len(two)}")
print(f"  binary12         : {n12}  ({share12*100:.1f}%)")
print(f"  binary01         : {n01}  ({(1-share12)*100:.1f}%)")
print(f"  registered bar   : >= {BAR_A*100:.0f}%   ->  CLAIM A {'PASS' if share12 >= BAR_A else 'FAIL'}")
PA = bool(share12 >= BAR_A)

ctrl = A[A["col"].isin(BINARY_OUTCOMES)]
ok_ctrl = int((ctrl["scheme"] == "binary01").sum())
print(f"\n--- CONTROL (claims nothing): micro.py's {len(BINARY_OUTCOMES)} declared BINARY_OUTCOMES ---")
print(f"  detected `binary01`: {ok_ctrl} of {len(ctrl)}")
for _, r in ctrl[ctrl["scheme"] != "binary01"].iterrows():
    print(f"    MISMATCH {r['col']:20s} -> {r['scheme']} [{r['core_values']}]")

print(f"\n--- the two known instrument defects, reproduced mechanically ---")
for c in ["emp_in", "fin22a"]:
    r = A[A["col"] == c]
    if len(r):
        r = r.iloc[0]
        print(f"  {c:10s} scheme={r['scheme']:10s} core values [{r['core_values']}]  "
              f"n_nonnull={r['n_nonnull']}")
print("  (`emp_in` is `binary12`; a mask of `== 0` matches zero respondents — item 25.2's defect,")
print("   found by accident on 2026-09-08, is reproduced here by a rule that runs on every column.)")

print("\n--- every `binary12` item (the columns a 0/1 assumption silently loses) ---")
b12 = sorted(A[A["scheme"] == "binary12"]["col"])
for i in range(0, len(b12), 8):
    print("  " + "  ".join(f"{c:16s}" for c in b12[i:i + 8]))

# ====================================================================== ARM B
print("\n" + "=" * 92)
print("U38 — ARM B: M3 audit at file scale")
print("=" * 92)
cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
cf["year"] = cf["year"].replace(2022, 2021)
cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")].set_index("countrynewwb")

common = [c for c in df.columns if c in cf.columns and c not in NOT_ITEMS]
rate_valued = A[A["scheme"].isin(["binary01", "binary12"])]["col"].tolist()
audit_cols = [c for c in common if c in rate_valued]
print(f"identically-named columns in both files : {len(common)}")
print(f"  of which rate-valued (binary01/binary12): {len(audit_cols)}")
print(f"  excluded as not rate-valued             : {len(common) - len(audit_cols)}")

econs = sorted(df["economy"].unique())
res = []
for c in audit_cols:
    sch = A.loc[A["col"] == c, "scheme"].iloc[0]
    v = pd.to_numeric(df[c], errors="coerce")
    v = v.where(~v.isin(CODES))
    if sch == "binary12":
        v = v.map({1: 1.0, 2: 0.0})
    work = pd.DataFrame({"economy": df["economy"], "v": v, "wgt": df["wgt"],
                         "nn": df[c].notna()}).dropna(subset=["v", "wgt"])
    devs, npop = [], []
    for e, g in work.groupby("economy"):
        if len(g) < 30:
            continue
        mv = float(np.average(g["v"], weights=g["wgt"])) * 100.0
        key = NAME_MAP.get(e, e)
        if key not in cf.index:
            continue
        cv = cf.loc[key, c]
        if isinstance(cv, pd.Series):
            cv = cv.iloc[0]
        if pd.isna(cv):
            continue
        devs.append(abs(mv - float(cv) * 100.0))
    if len(devs) < 10:
        continue
    devs = np.array(devs)
    # structural descriptor (computed from the file's shape, not from any outcome):
    # is the micro question asked of EVERYONE, or behind a filter?
    ask = df.groupby("economy")[c].apply(lambda s: s.notna().mean())
    ask = float(ask[ask > 0].median())
    res.append({"col": c, "scheme": sch, "n_econ": len(devs),
                "med_dev": round(float(np.median(devs)), 3),
                "max_dev": round(float(devs.max()), 3),
                "share_gt_tol": round(float((devs > TOL).mean()), 3),
                "ask_rate": round(ask, 3)})
B = pd.DataFrame(res).sort_values("med_dev", ascending=False)
print(f"columns audited (>= 10 comparable economies): {len(B)}")

fail = B[B["med_dev"] > TOL]
shareB = len(fail) / len(B)
print(f"\n--- REGISTERED CLAIM B: the `fin22a` defect is ISOLATED ---")
print(f"  columns with median |dev| > {TOL:.1f}pp : {len(fail)} of {len(B)}  ({shareB*100:.1f}%)")
print(f"  registered bar: FEWER THAN {BAR_B*100:.0f}%  ->  CLAIM B "
      f"{'PASS (isolated)' if shareB < BAR_B else 'FAIL (systemic)'}")
PB = bool(shareB < BAR_B)

print(f"\n--- the worst twenty columns by median |dev| ---")
print(f"{'col':22s} {'scheme':10s} {'n_ec':>5s} {'med|dev|':>9s} {'max|dev|':>9s} "
      f"{'>tol':>6s} {'ask':>6s}")
for _, r in B.head(20).iterrows():
    print(f"{r['col']:22s} {r['scheme']:10s} {r['n_econ']:5d} {r['med_dev']:9.3f} "
          f"{r['max_dev']:9.3f} {r['share_gt_tol']:6.2f} {r['ask_rate']:6.2f}")

print(f"\n--- the ten cleanest columns ---")
for _, r in B.tail(10).iterrows():
    print(f"{r['col']:22s} {r['scheme']:10s} {r['n_econ']:5d} {r['med_dev']:9.3f} "
          f"{r['max_dev']:9.3f} {r['share_gt_tol']:6.2f} {r['ask_rate']:6.2f}")

f22 = B[B["col"] == "fin22a"]
print(f"\n--- U32's `fin22a` defect, located inside the audit ---")
if len(f22):
    r = f22.iloc[0]
    rank = int((B["med_dev"] > r["med_dev"]).sum()) + 1
    print(f"  fin22a  median |dev| {r['med_dev']:.3f}pp, max {r['max_dev']:.3f}pp, "
          f"rank {rank} of {len(B)} by median |dev|")
else:
    print("  fin22a did not enter the audit (see exclusions above)")

# POST-HOC decomposition, LABELLED, earning nothing (not registered)
print(f"\n--- POST-HOC decomposition (NOT registered; earns nothing, reported for the record) ---")
print("  A micro column asked behind a QUESTION FILTER has a different denominator from its")
print("  population-denominator country twin BY CONSTRUCTION, so its deviation is a denominator")
print("  artifact, not an instrument defect. Split on the median per-economy non-null rate (0.90):")
pop = B[B["ask_rate"] >= 0.90]
flt = B[B["ask_rate"] < 0.90]
for nm, g in (("population-asked (ask >= 0.90)", pop), ("filter-asked  (ask < 0.90)", flt)):
    if len(g):
        print(f"  {nm:32s} n={len(g):3d}   median |dev| > {TOL}pp in "
              f"{int((g['med_dev'] > TOL).sum()):3d} = {(g['med_dev'] > TOL).mean()*100:5.1f}%")
print("  This split needs a FRESH REGISTRATION before it can carry a verdict (B15/B26).")

print("\n" + "=" * 92)
print("U38 VERDICT")
print("=" * 92)
print(f"  CLAIM A (`binary12` majority among two-valued items, bar 50%): "
      f"{share12*100:.1f}%  {'PASS' if PA else 'FAIL'}")
print(f"  CLAIM B (fin22a defect isolated, bar < 20% of columns)       : "
      f"{shareB*100:.1f}%  {'PASS' if PB else 'FAIL'}")
print(f"  VERDICT: {'KEEP' if (PA and PB) else 'DISCARD'}  (both registered claims required)")
A.to_csv("u38_coding.csv", index=False)
B.to_csv("u38_m3.csv", index=False)
print("\ntables written to u38_coding.csv and u38_m3.csv")
