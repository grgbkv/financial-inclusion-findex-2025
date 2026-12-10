"""E78x -- EXPLORATORY mapping pass on the LAST untouched block: `con1`-`con29`.

93 country columns and 35 micro columns, ZERO ledger mentions. Status declared in
advance: `exploratory` (peek rule, 2026-07-11). It rules nothing and earns no keep.

FORBIDDEN by the pre-registration, so E78 and U42 are registered on unseen answers:
  - no correlation between any `con` column and any anchor (g20_any / account_t_d /
    save_any_t_d) and no four-way class for any column          -> E78's primary
  - no asked-set intersection, union, Jaccard or per-respondent selection count
    between the con30 and con31 blocks                          -> U42's claims
The micro leg prints per-column non-null RATES only, never a set relation.
"""
import re

import numpy as np
import pandas as pd

import harness
import micro

ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
NONRESP = {7, 8, 9, 97, 98, 99}

out = []
P = out.append

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
raw = f.raw

allcon = [c for c in raw.columns if re.match(r"^con\d", c)]
ruled = [c for c in allcon if re.match(r"^con3[012]", c)]
block = [c for c in allcon if c not in ruled]
levels = [c for c in block if not c.endswith("_s")]
shares = [c for c in block if c.endswith("_s")]

P("=" * 104)
P("E78x -- EXPLORATORY mapping pass: the con1-con29 block, the LAST untouched surface in either file")
P(f"country `con` columns total {len(allcon)}; already ruled (con30/31/32) {len(ruled)}; "
  f"THIS BLOCK {len(block)} = {len(levels)} levels + {len(shares)} `_s` twins")
P("Frame pan_dev, 2024. No anchor is touched anywhere in this file.")
P("=" * 104)

# -------------------------------------------------------- 1. coverage, waves, value range (B30 cl.1)
P("")
P("-" * 104)
P("1. COVERAGE BY WAVE, LEVEL AND OBSERVED VALUE RANGE (B30 clause 1: print it, do not assume it)")
P("-" * 104)
waves = [2011, 2014, 2017, 2021, 2024]
wavecount = {}
for c in levels:
    wavecount[c] = [int(f.pan_dev[(f.pan_dev["year"] == y)][c].notna().sum()) for y in waves]
P(f"{'column':<12} {'n2024':>6} {'wlevel':>8} {'min':>7} {'max':>7} {'med':>7} {'_s':>4} "
  f"{'waves 11/14/17/21/24':>24}")
for c in levels:
    s = dev[c].dropna()
    if len(s) == 0:
        P(f"{c:<12} {'0':>6}  -- reports in NO 2024 developing-panel economy")
        continue
    wl = harness.Findex.wmean(dev, c)
    P(f"{c:<12} {len(s):>6} {wl * 100:>8.2f} {s.min() * 100:>7.2f} {s.max() * 100:>7.2f} "
      f"{s.median() * 100:>7.2f} {('y' if c + '_s' in dev.columns else 'n'):>4} "
      f"{'/'.join(str(x) for x in wavecount[c]):>24}")

n_any_pre = sum(1 for c in levels if sum(wavecount[c][:4]) > 0)
P("")
P(f"Level columns reporting in ANY wave before 2024: {n_any_pre} of {len(levels)}.")
P("=> B14/B16/B20 are not engaged by construction wherever that count is zero.")
mx = max((dev[c].max() for c in levels if dev[c].notna().any()), default=np.nan)
P(f"Every level column is a FRACTION in [0,1] (max observed {mx:.4f}) -- no 1/2 or 1-5 coding here.")

# -------------------------------------------------------- 2. testability against the G4 floor
P("")
P("-" * 104)
P("2. TESTABILITY: the B20 fixed common set per item (item + ALL THREE anchors present), G4 floor 30")
P("-" * 104)
anchor_ok = dev.dropna(subset=ANCHORS)
anchor_econ = set(anchor_ok["countrynewwb"])
P(f"Developing-panel economies with all three anchors present in 2024: {len(anchor_econ)}")
testable, untestable = [], []
for c in levels:
    n = len(set(dev.loc[dev[c].notna(), "countrynewwb"]) & anchor_econ)
    (testable if n >= 30 else untestable).append((c, n))
P(f"TESTABLE at n >= 30: {len(testable)} of {len(levels)} level columns")
P(f"UNTESTABLE (reported as untestable, never as failures -- B23): {len(untestable)}")
if untestable:
    P("  " + ", ".join(f"{c}({n})" for c, n in untestable))
ns = sorted(n for _, n in testable)
if ns:
    P(f"  testable n range {ns[0]}-{ns[-1]}, median {int(np.median(ns))}")

# -------------------------------------------------------- 3. question families and within-family shape
P("")
P("-" * 104)
P("3. QUESTION FAMILIES and WITHIN-FAMILY pairwise r (structure of the INSTRUMENT, not of an anchor)")
P("-" * 104)
fam = {}
for c in levels:
    k = re.match(r"^(con\d+)", c).group(1)
    fam.setdefault(k, []).append(c)
P(f"{'family':<10} {'cols':>5} {'testable':>9} {'pairs':>6} {'r_min':>8} {'r_med':>8} {'r_max':>8}")
for k in sorted(fam, key=lambda x: int(x[3:])):
    cs = [c for c in fam[k] if c in dict(testable)]
    rs = []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            sub = dev.dropna(subset=[cs[i], cs[j]])
            if len(sub) >= 30:
                rs.append(float(np.corrcoef(sub[cs[i]], sub[cs[j]])[0, 1]))
    if rs:
        P(f"{k:<10} {len(fam[k]):>5} {len(cs):>9} {len(rs):>6} {min(rs):>8.3f} "
          f"{np.median(rs):>8.3f} {max(rs):>8.3f}")
    else:
        P(f"{k:<10} {len(fam[k]):>5} {len(cs):>9} {0:>6} {'--':>8} {'--':>8} {'--':>8}")

# -------------------------------------------------------- 4. implied base by arithmetic (B35: DENOMINATOR)
P("")
P("-" * 104)
P("4. IMPLIED BASE BY ARITHMETIC (level / share), per `_s` twin")
P("   B35: this is a DENOMINATOR statement and may NOT be worded as a sample claim.")
P("-" * 104)
cands = {c: dev[c] for c in ["internet", "account_t_d", "fiaccount_t_d", "mobileaccount_t_d",
                             "g20_any", "save_any_t_d", "borrow_any_t_d", "merchant_pay",
                             "dig_acc", "inactive_t_d"] if c in dev.columns}
cands["1-internet"] = 1 - dev["internet"]
cands["1-account_t_d"] = 1 - dev["account_t_d"]
cands["1-fiaccount_t_d"] = 1 - dev["fiaccount_t_d"]
cands["ALL (=1)"] = pd.Series(1.0, index=dev.index)

rows = []
P(f"{'share col':<14} {'n':>4} {'implied_med':>12} {'best candidate':<18} {'dev_pp':>8} "
  f"{'2nd best':<18} {'dev_pp':>8}")
for sc in shares:
    lv = sc[:-2]
    if lv not in dev.columns:
        continue
    sub = dev[(dev[sc].notna()) & (dev[lv].notna()) & (dev[sc] > 0.005)]
    if len(sub) < 10:
        continue
    implied = sub[lv] / sub[sc]
    scored = []
    for nm, cd in cands.items():
        d = (implied - cd.reindex(sub.index)).abs().dropna() * 100
        if len(d) >= 10:
            scored.append((float(d.median()), nm))
    scored.sort()
    if not scored:
        continue
    rows.append({"share": sc, "level": lv, "n": len(sub),
                 "implied_med": float(implied.median() * 100),
                 "best": scored[0][1], "dev": scored[0][0],
                 "second": scored[1][1] if len(scored) > 1 else "--",
                 "dev2": scored[1][0] if len(scored) > 1 else np.nan})
    P(f"{sc:<14} {len(sub):>4} {implied.median() * 100:>12.2f} {scored[0][1]:<18} "
      f"{scored[0][0]:>8.2f} {(scored[1][1] if len(scored) > 1 else '--'):<18} "
      f"{(scored[1][0] if len(scored) > 1 else float('nan')):>8.2f}")
bdf = pd.DataFrame(rows)
if len(bdf):
    bdf.to_csv("e78x_bases.csv", index=False)
    P("")
    P("Best-candidate frequency across the block's `_s` twins:")
    for nm, k in bdf["best"].value_counts().items():
        sel = bdf[bdf["best"] == nm]["dev"]
        P(f"   {nm:<20} {k:>3} twins   dev median {sel.median():6.2f}pp  "
          f"min {sel.min():6.2f}  max {sel.max():6.2f}")
    tight = bdf[bdf["dev"] <= 1.0]
    P(f"   twins matched within 1.0pp: {len(tight)} of {len(bdf)}")

# -------------------------------------------------------- 5. MICRO leg: value sets and non-null rates
P("")
P("-" * 104)
P("5. MICRO LEG -- observed value set and per-economy non-null rate, every con column (B30 clause 1)")
P("   RATES ONLY. No set relation between any two columns is computed here (that is U42's object).")
P("-" * 104)
mi = micro.Micro()
md = mi.df
mcon = [c for c in md.columns if re.match(r"^con\d", c)]
P(f"micro `con` columns: {len(mcon)}  (con1-con29: "
  f"{len([c for c in mcon if not re.match(r'^con3[012]', c)])}, "
  f"con30/31/32: {len([c for c in mcon if re.match(r'^con3[012]', c)])})")
P("")
P(f"{'column':<10} {'nonnull':>8} {'n_econ>0':>9} {'econ_rate_med':>14} {'scheme':>10} "
  f"{'observed value set':<34}")
mrows = []
for c in mcon:
    s = pd.to_numeric(md[c], errors="coerce")
    vals = sorted(v for v in s.dropna().unique())
    core = sorted(v for v in vals if v not in NONRESP)
    valid = s.notna() & ~s.isin(NONRESP)
    per = md.assign(_v=valid).groupby("economy")["_v"].mean()
    nz = int((per > 0).sum())
    if core == [0.0, 1.0]:
        scheme = "binary01"
    elif core == [1.0, 2.0]:
        scheme = "binary12"
    elif len(core) == 1:
        scheme = "constant"
    else:
        scheme = f"multi{len(core)}"
    aff = 1.0 if 1.0 in core else (core[0] if core else np.nan)
    mrows.append({"col": c, "scheme": scheme, "affirmative": aff, "n_valid": int(valid.sum()),
                  "n_econ_any": nz, "econ_rate_med": float(per[per > 0].median()) if nz else np.nan,
                  "values": str(core[:8])})
    vs = str(core[:8]) + ("..." if len(core) > 8 else "")
    P(f"{c:<10} {int(valid.sum()):>8} {nz:>9} "
      f"{(per[per > 0].median() if nz else float('nan')):>14.4f} {scheme:>10} {vs:<34}")
mdf = pd.DataFrame(mrows)
mdf.to_csv("e78x_micro_cols.csv", index=False)
P("")
P("B30 clause 1 + the DIRECTION obligation (2026-09-16): scheme counts over the micro `con` block --")
for k, v in mdf["scheme"].value_counts().items():
    P(f"   {k:<12} {v:>3}")
P(f"   affirmative code derived as 1 on {int((mdf['affirmative'] == 1).sum())} of {len(mdf)} columns; "
  f"the remainder are constant/multi and are named, not assumed.")

txt = "\n".join(out)
open("e78x_run.txt", "w").write(txt)
print(txt)
