"""E77x -- EXPLORATORY mapping pass on the untouched `con31` / `con32` country blocks.

Status declared in advance: `exploratory` (peek rule, 2026-07-11). This pass looks at the
data before a hypothesis exists and can never earn a keep.

FORBIDDEN by the pre-registration, so E77 is registered on an unseen answer:
  - no correlation between any con31/con32 column and any anchor
  - no four-way class for any column
Both are E77's object.
"""
import numpy as np
import pandas as pd

import harness

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
raw = f.raw

LETTERS = list("abcdefgh")
BLOCKS = ["con30", "con31", "con32"]
COLS = {b: [f"{b}{L}" for L in LETTERS] for b in BLOCKS}

out = []
P = out.append

P("=" * 96)
P("E77x -- EXPLORATORY mapping pass: the con31 / con32 country blocks (24 columns, 0 ledger mentions)")
P("Frame pan_dev, 2024. con30a-h carried as a REFERENCE row only (already ruled by E73).")
P("=" * 96)

# ---------------------------------------------------------------- 1. coverage + levels + B30 clause 1
P("")
P("-" * 96)
P("1. COVERAGE, LEVEL AND OBSERVED VALUE SET (B30 clause 1: print the value set, do not assume it)")
P("-" * 96)
P(f"{'column':<12} {'n_econ':>6} {'wlevel_pp':>10} {'min':>8} {'max':>8} {'median':>8} "
  f"{'_s twin':>8} {'_s n':>5}")
for b in BLOCKS:
    for c in COLS[b]:
        s = dev[c].dropna()
        cs = c + "_s"
        has_s = cs in dev.columns
        ns = int(dev[cs].notna().sum()) if has_s else 0
        wl = harness.Findex.wmean(dev, c)
        P(f"{c:<12} {len(s):>6} {wl * 100:>10.2f} {s.min() * 100:>8.2f} {s.max() * 100:>8.2f} "
          f"{s.median() * 100:>8.2f} {('yes' if has_s else 'no'):>8} {ns:>5}")
    P("")

P("ALL 24 con31/con32 level columns and all 8 con30 level columns report on the SAME economy count.")
common = None
for b in BLOCKS:
    for c in COLS[b]:
        s = set(dev.loc[dev[c].notna(), "countrynewwb"])
        common = s if common is None else (common & s)
P(f"Common set across all 24 con31/con32 columns + 8 con30 columns: {len(common)} economies.")
anch = set(dev.loc[dev['g20_any'].notna(), 'countrynewwb'])
inet = set(dev.loc[dev['internet'].notna(), 'countrynewwb'])
P(f"With anchor g20_any present: {len(common & anch)}.  With `internet` present: {len(common & inet)}.")
P(f"Values are FRACTIONS in [0,1] on every column (max observed "
  f"{max(dev[c].max() for b in BLOCKS for c in COLS[b]):.4f}) -- no 1/2 or 1-5 coding at country level.")

# ---------------------------------------------------------------- 2. multi-select diagnostic
P("")
P("-" * 96)
P("2. THE MULTI-SELECT DIAGNOSTIC: per-economy SUM ACROSS LETTERS, by block")
P("   (E73x identified con30 as a multi-select battery by a per-economy share sum with median 459.26)")
P("-" * 96)
P(f"{'block':<8} {'n_econ':>6} {'sum_min':>9} {'sum_p25':>9} {'sum_med':>9} {'sum_p75':>9} {'sum_max':>9}")
sums = {}
for b in BLOCKS:
    sub = dev.dropna(subset=COLS[b])
    s = sub[COLS[b]].sum(axis=1) * 100
    sums[b] = pd.Series(s.values, index=sub["countrynewwb"].values)
    P(f"{b:<8} {len(s):>6} {s.min():>9.2f} {s.quantile(.25):>9.2f} {s.median():>9.2f} "
      f"{s.quantile(.75):>9.2f} {s.max():>9.2f}")

P("")
P("Per-economy sum of con30 + con31 across all 16 letters, and against `internet` / 1:")
sub = dev.dropna(subset=COLS["con30"] + COLS["con31"] + ["internet"])
tot = (sub[COLS["con30"]].sum(axis=1) + sub[COLS["con31"]].sum(axis=1)) * 100
P(f"   n={len(tot)}  min {tot.min():.2f}  median {tot.median():.2f}  max {tot.max():.2f}")

# ---------------------------------------------------------------- 3. base identification by arithmetic
P("")
P("-" * 96)
P("3. IMPLIED BASE BY ARITHMETIC (level / share), against every candidate denominator in the file")
P("   NOTE: this is a DENOMINATOR statement, never a SAMPLE statement (item 29.4, adopted from U40).")
P("-" * 96)
cands = {
    "internet": dev.set_index("countrynewwb")["internet"],
    "1-internet": 1 - dev.set_index("countrynewwb")["internet"],
    "account_t_d": dev.set_index("countrynewwb")["account_t_d"],
    "1-account_t_d": 1 - dev.set_index("countrynewwb")["account_t_d"],
    "g20_any": dev.set_index("countrynewwb")["g20_any"],
    "1-g20_any": 1 - dev.set_index("countrynewwb")["g20_any"],
    "one (population)": pd.Series(1.0, index=dev["countrynewwb"].values),
}
P(f"{'column':<12} {'n_s':>4} | " + " ".join(f"{k:>16}" for k in cands))
for b in BLOCKS:
    for c in COLS[b]:
        cs = c + "_s"
        if cs not in dev.columns:
            continue
        d = dev.dropna(subset=[c, cs])
        d = d[d[cs] > 0]
        if len(d) < 5:
            P(f"{c:<12} {len(d):>4} | (fewer than 5 economies with a positive share -- not evaluated)")
            continue
        implied = pd.Series((d[c] / d[cs]).values, index=d["countrynewwb"].values)
        row = []
        for k, v in cands.items():
            dd = (implied - v.reindex(implied.index)).abs() * 100
            row.append(f"{dd.median():>16.3f}")
        P(f"{c:<12} {len(d):>4} | " + " ".join(row))
P("(cells are the MEDIAN absolute deviation in pp between level/share and the candidate; smaller is better)")

# ---------------------------------------------------------------- 4. block-to-block arithmetic
P("")
P("-" * 96)
P("4. BLOCK-TO-BLOCK ARITHMETIC AT THE LEVEL OF EACH LETTER")
P("   Do con30x and con31x partition one quantity? Test con30x + con31x against con32x and against")
P("   the letter-wise total, per economy, in pp.")
P("-" * 96)
P(f"{'letter':<8} {'med con30':>10} {'med con31':>10} {'med con32':>10} "
  f"{'med 30+31':>10} {'|30+31-32| med':>15} {'|30+31-32| max':>15}")
for L in LETTERS:
    c30, c31, c32 = f"con30{L}", f"con31{L}", f"con32{L}"
    d = dev.dropna(subset=[c30, c31, c32])
    s30, s31, s32 = d[c30] * 100, d[c31] * 100, d[c32] * 100
    dd = (s30 + s31 - s32).abs()
    P(f"{L:<8} {s30.median():>10.2f} {s31.median():>10.2f} {s32.median():>10.2f} "
      f"{(s30 + s31).median():>10.2f} {dd.median():>15.2f} {dd.max():>15.2f}")

P("")
P("Same test against the ONLINE/OFFLINE split of the population: is con30x <= internet and")
P("con31x <= 1-internet in every economy (the containment shape a filtered battery must have)?")
P(f"{'letter':<8} {'con30<=inet':>12} {'con31<=1-inet':>14} {'con32<=1':>10} {'n':>5}")
for L in LETTERS:
    c30, c31, c32 = f"con30{L}", f"con31{L}", f"con32{L}"
    d = dev.dropna(subset=[c30, c31, c32, "internet"])
    a = (d[c30] <= d["internet"] + 1e-9).mean() * 100
    b_ = (d[c31] <= (1 - d["internet"]) + 1e-9).mean() * 100
    c_ = (d[c32] <= 1 + 1e-9).mean() * 100
    P(f"{L:<8} {a:>11.1f}% {b_:>13.1f}% {c_:>9.1f}% {len(d):>5}")

# ---------------------------------------------------------------- 5. wave availability
P("")
P("-" * 96)
P("5. WAVE AVAILABILITY (B14/B16 engagement check)")
P("-" * 96)
for b in BLOCKS:
    counts = []
    for y in harness.YEARS:
        dy = f.pan_dev[f.pan_dev["year"] == y]
        counts.append(int(dy[COLS[b][0]].notna().sum()) if COLS[b][0] in dy.columns else 0)
    P(f"{b}a economies reporting in 2011/2014/2017/2021/2024: {'/'.join(map(str, counts))}")
P("=> 2024-only. No delta is constructible; B14 and B16 are not engaged for this block.")

# ---------------------------------------------------------------- 6. correlation structure WITHIN the block
P("")
P("-" * 96)
P("6. WITHIN-BLOCK CORRELATION STRUCTURE (letters against each other, INSIDE one block only).")
P("   This is a structural map of the instrument. It touches NO anchor and produces NO four-way")
P("   class, so it does not consume E77's registered answer.")
P("-" * 96)
for b in BLOCKS:
    d = dev.dropna(subset=COLS[b])
    M = d[COLS[b]].corr(method="pearson").values
    off = M[np.triu_indices_from(M, k=1)]
    P(f"{b}: n={len(d)}  within-block pairwise r  min {off.min():+.3f}  median {np.median(off):+.3f}  "
      f"max {off.max():+.3f}  mean {off.mean():+.3f}")

P("")
P("Cross-block, SAME LETTER only (does the offline arm track the online arm item by item?).")
P("This IS a structural question about whether the two arms are one instrument, and it is recorded")
P("here so E77 can be registered on it. E77's registered object is the ANCHOR screen, which is not")
P("computed anywhere in this file.")
P(f"{'letter':<8} {'r(con30,con31)':>16} {'r(con30,con32)':>16} {'r(con31,con32)':>16} {'n':>5}")
for L in LETTERS:
    c30, c31, c32 = f"con30{L}", f"con31{L}", f"con32{L}"
    d = dev.dropna(subset=[c30, c31, c32])
    P(f"{L:<8} {d[c30].corr(d[c31]):>16.3f} {d[c30].corr(d[c32]):>16.3f} "
      f"{d[c31].corr(d[c32]):>16.3f} {len(d):>5}")

# ---------------------------------------------------------------- 7. the con32_s puzzle
P("")
P("-" * 96)
P("7. THE `_s` TWINS: which letters have them, and on how many economies")
P("-" * 96)
for b in BLOCKS:
    have = [(L, int(dev[f'{b}{L}_s'].notna().sum())) for L in LETTERS if f"{b}{L}_s" in dev.columns]
    miss = [L for L in LETTERS if f"{b}{L}_s" not in dev.columns]
    P(f"{b}: _s present for {[h[0] for h in have]} at n {[h[1] for h in have]}; absent for {miss}")
P("")
P("E77's registered floor is 30 economies. Every con31/con32 `_s` twin except con31a (40) and")
P("con31b (30) falls below it, and the `_s` base is the CAPPED base-identification subject in any")
P("case, so E77 reads LEVELS ONLY, on the population denominator.")

txt = "\n".join(out)
open("e77x_run.txt", "w").write(txt + "\n")
print(txt)
