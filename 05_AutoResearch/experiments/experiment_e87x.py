"""E87x -- EXPLORATORY structural mapping pass on the cycle's B2 thin cell: the COUNTRY-file `fin`
catch-all module, 34 of 93 columns used = 36.6% at the B1 gate, the thinnest country module by
used-share that clears 50 reporting economies (`fin13` is thinner at 5 of 30 = 16.7% but reports on
27 developing-panel economies in 2024 and on none in any earlier wave).

EXPLORATORY under the peek rule (2026-07-11): logged BEFORE the cycle's formal pre-registration,
earns nothing, and no correlation between a candidate item and any anchor is computed anywhere in
this file.  What it computes is STRUCTURE only: value sets, wave coverage, reporting sets, the
`_s` conditional-share split, and the block arithmetic of the mode-share families.

CLAUSE 0 (agenda item 40.3, the U47 defect).  The untouched-column detector is PINNED to git
revision 60bc461 -- the cycle's B1 gate revision, before any of this cycle's text was written --
and the set difference against the B1 gate's own recorded list is printed.  `coverage.py` stays
FIXED; the pin lives here, exactly as E85's cell-grain clause and U48's clause 0 did.
"""
import re
import subprocess

import numpy as np
import pandas as pd

import harness
import coverage

PIN = "60bc461"
LEDGER_FILES = ["findings.tsv", "RESEARCH_LOG.md", "results_prediction.tsv"]
MODULE = "fin"
FLOOR_2024 = 40
YEARS = harness.YEARS

# The B1 gate's own list, transcribed from `python3 coverage.py --module fin` run at PIN,
# before any of this cycle's text existed.  Clause 0 checks the detector against it.
GATE_UNTOUCHED = [
    "fin21_s", "fin27a", "fin27a_s", "fin27b", "fin27b_s", "fin28_29_s", "fin28_s", "fin29_s",
    "fin36Aa", "fin36Ab", "fin36b", "fin37_38_39_acc", "fin37_38_39_acc_s", "fin37_38_39a",
    "fin37_38_39a_s", "fin37_38_39b", "fin37_38_39b_s", "fin37_38_39c_s", "fin37_38_39d_s",
    "fin37_39_acc", "fin37_39_acc_s", "fin37_39a", "fin37_39a_s", "fin37_39b", "fin37_39b_s",
    "fin37_39c_s", "fin37_39d_s", "fin38_39_acc", "fin38_39_acc_s", "fin38_39a", "fin38_39a_s",
    "fin38_39b", "fin38_39c_s", "fin40a", "fin40b", "fin42_acc", "fin42_acc_s", "fin45a",
    "fin45b", "fin45c", "fin45d", "fin45e", "fin4_d", "fin5lm", "fin5lm_s", "fin5m_s", "fin5n",
    "fin5n_s", "fin5w", "fin5w_s", "fin6lm", "fin6lm_s", "fin6m_s", "fin6n", "fin6n_s", "fin6w",
    "fin6w_s", "fin9a_s", "fin9b_s",
]

out = []
P = out.append

P("=" * 118)
P("E87x -- EXPLORATORY structural mapping pass, COUNTRY-file `fin` catch-all module")
P("peek rule (2026-07-11): exploratory, earns nothing, logged BEFORE the cycle's registration.")
P("NO item x anchor correlation is computed in this file.  Structure only.")
P("=" * 118)


# ----------------------------------------------------------------- clause 0: the pinned detector
def ledger_text_at(rev):
    parts = []
    for f in LEDGER_FILES:
        try:
            parts.append(subprocess.run(
                ["git", "show", f"{rev}:05_AutoResearch/{f}"],
                capture_output=True, text=True, check=True, cwd="..").stdout)
        except subprocess.CalledProcessError:
            pass
    return "\n".join(parts)


f = harness.Findex()
dev = f.pan_dev.copy()
skip = {"year", "pop_adult", "group", "group2", "countrynewwb", "codewb",
        "regionwb24_hi", "incomegroupwb24"}
allcols = [c for c in f.raw.columns if c not in skip]
fin_cols = sorted([c for c in allcols if coverage._module_of(c) == MODULE])

pinned = ledger_text_at(PIN)
used_pin = coverage._used_columns(pinned, allcols)
untouched_pin = sorted([c for c in fin_cols if c not in used_pin])

live = coverage._used_columns(coverage._ledger_text(), allcols)
untouched_live = sorted([c for c in fin_cols if c not in live])

P("")
P("-" * 118)
P("CLAUSE 0 -- the untouched-column detector, PINNED to the B1 gate revision (item 40.3)")
P("-" * 118)
P(f"   pinned revision                          : {PIN}")
P(f"   ledger corpus at pin (characters)        : {len(pinned):,}")
P(f"   ledger corpus live (characters)          : {len(coverage._ledger_text()):,}")
P(f"   `{MODULE}` catch-all columns              : {len(fin_cols)}")
P(f"   used at pin / untouched at pin           : {len(fin_cols) - len(untouched_pin)} / "
  f"{len(untouched_pin)}  ({(len(fin_cols) - len(untouched_pin)) / len(fin_cols):.1%} used)")
P(f"   untouched LIVE (detector run now)        : {len(untouched_live)}")
missing = sorted(set(GATE_UNTOUCHED) - set(untouched_pin))
extra = sorted(set(untouched_pin) - set(GATE_UNTOUCHED))
P(f"   SET DIFFERENCE against the B1 gate list  : {len(missing)} missing, {len(extra)} extra")
if missing:
    P("      missing : " + ", ".join(missing))
if extra:
    P("      extra   : " + ", ".join(extra))

# ----------------------------------------------------------------- structure of each column
P("")
P("-" * 118)
P("THE 59 UNTOUCHED COLUMNS -- value set, wave coverage on pan_dev, and the `_s` split")
P("-" * 118)
P(f"{'column':<22} {'kind':<11} {'min':>7} {'max':>7} {'nonnull':>8} "
  f"{'2011':>5} {'2014':>5} {'2017':>5} {'2021':>5} {'2024':>5}  share?")
rows = []
for c in untouched_pin:
    v = dev[c].dropna()
    if len(v) == 0:
        rows.append({"col": c, "kind": "EMPTY", "min": np.nan, "max": np.nan, "nonnull": 0,
                     "share": False, **{f"n{y}": 0 for y in YEARS}})
        P(f"{c:<22} {'EMPTY':<11} {'':>7} {'':>7} {0:>8} " + " ".join(f"{0:>5}" for _ in YEARS))
        continue
    share = bool(v.min() >= -0.001 and v.max() <= 1.001)
    wv = {y: int(dev[(dev["year"] == y) & dev[c].notna()]["countrynewwb"].nunique()) for y in YEARS}
    kind = "cond-share" if c.endswith("_s") else "pop-base"
    rows.append({"col": c, "kind": kind, "min": float(v.min()), "max": float(v.max()),
                 "nonnull": int(len(v)), "share": share, **{f"n{y}": wv[y] for y in YEARS}})
    P(f"{c:<22} {kind:<11} {v.min():>7.4f} {v.max():>7.4f} {len(v):>8} "
      + " ".join(f"{wv[y]:>5}" for y in YEARS) + f"  {'yes' if share else 'NO'}")
T = pd.DataFrame(rows)

P("")
P(f"   population-base columns : {(T['kind'] == 'pop-base').sum():>3}")
P(f"   `_s` conditional-share  : {(T['kind'] == 'cond-share').sum():>3}")
P(f"   empty on pan_dev        : {(T['kind'] == 'EMPTY').sum():>3}")
P(f"   share-valued in [0, 1]  : {int(T['share'].sum()):>3} of {len(T)}")

# ----------------------------------------------------------------- the eligible family
P("")
P("-" * 118)
P(f"THE RULE-DEFINED FAMILY the cycle will register on (floor {FLOOR_2024} pan_dev economies, 2024)")
P("-" * 118)
elig = T[(T["share"]) & (T["n2024"] >= FLOOR_2024)].copy()
P(f"   untouched at pin, share-valued, >= {FLOOR_2024} economies in 2024 : {len(elig)}")
P("   " + ", ".join(elig["col"].tolist()))
P("")
P("   wave depth of the eligible family (economies >= 30 on pan_dev):")
for _, r in elig.iterrows():
    depth = sum(1 for y in YEARS if r[f"n{y}"] >= 30)
    P(f"      {r['col']:<22} depth {depth}   "
      + "/".join(str(int(r[f'n{y}'])) for y in YEARS))
mw = [r["col"] for _, r in elig.iterrows() if sum(1 for y in YEARS if r[f"n{y}"] >= 30) >= 2]
P(f"   multi-wave members (depth >= 2): {len(mw)} -- {', '.join(mw)}")

# ----------------------------------------------------------------- block arithmetic
P("")
P("-" * 118)
P("BLOCK ARITHMETIC -- the mode-share families, and whether their members sum to their `_acc` sib")
P("-" * 118)
P("   (structure only: this asks whether a set of columns partitions a base, not how any of them")
P("    correlates with anything.)")
BLOCKS = {
    "fin37_38_39": ["fin37_38_39_acc", "fin37_38_39a", "fin37_38_39b", "fin37_38_39c",
                    "fin37_38_39d"],
    "fin37_39": ["fin37_39_acc", "fin37_39a", "fin37_39b", "fin37_39c", "fin37_39d"],
    "fin38_39": ["fin38_39_acc", "fin38_39a", "fin38_39b", "fin38_39c", "fin38_39d"],
    "fin45": ["fin45a", "fin45b", "fin45c", "fin45d", "fin45e"],
    "fin5": ["fin5lm", "fin5m", "fin5n", "fin5w"],
    "fin6": ["fin6lm", "fin6m", "fin6n", "fin6w"],
    "fin40": ["fin40a", "fin40b"],
}
for name, members in BLOCKS.items():
    have = [m for m in members if m in dev.columns]
    d = dev[(dev["year"] == 2024)].dropna(subset=have)
    if d.empty:
        P(f"   {name:<14} n=0")
        continue
    s = d[have].sum(axis=1)
    P(f"   {name:<14} n={len(d):>3}  members {len(have)}  row-sum median {s.median():.4f}  "
      f"p05 {s.quantile(0.05):.4f}  p95 {s.quantile(0.95):.4f}   "
      f"[{'partitions a base' if 0.97 <= s.median() <= 1.03 else 'does NOT sum to 1'}]")
    P(f"      {' , '.join(have)}")

# ----------------------------------------------------------------- reporting sets (B20)
P("")
P("-" * 118)
P("REPORTING SETS (B20's denominator clause) -- 2024, against the headline set")
P("-" * 118)
head_set = set(dev[(dev["year"] == 2024) & dev["account_t_d"].notna()]["countrynewwb"])
P(f"   headline `account_t_d` 2024 pan_dev set : {len(head_set)} economies")
for _, r in elig.iterrows():
    s = set(dev[(dev["year"] == 2024) & dev[r["col"]].notna()]["countrynewwb"])
    miss = sorted(head_set - s)
    P(f"      {r['col']:<22} n={len(s):>3}  not in item's set: {len(miss):>2}"
      + (f"  ({', '.join(miss[:6])}{' ...' if len(miss) > 6 else ''})" if miss else ""))

elig.to_csv("e87x_family.csv", index=False)
T.to_csv("e87x_map.csv", index=False)
P("")
P("committed artifacts: e87x_family.csv (the rule-defined family), e87x_map.csv (all 59 columns)")
P("=" * 118)
P("EXPLORATORY.  Earns nothing.  The cycle's registration follows this file in RESEARCH_LOG.md.")
P("=" * 118)

txt = "\n".join(out)
print(txt)
open("e87x_run.txt", "w").write(txt + "\n")
