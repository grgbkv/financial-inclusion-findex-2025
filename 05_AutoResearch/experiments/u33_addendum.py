"""U33 ADDENDUM — three diagnostics run AFTER the registered verdict and disclosed as such.

(A) belongs to U33x (exploratory mapping): the U25x population-denominator re-run of M3 for the
    three conditional-subsample columns. A mapping choice inside an exploratory pass, not a test.
(B) and (C) are UNREGISTERED, POST-HOC, NO-BAR diagnostics. They carry no verdict weight and are
    logged as such. They exist because the registered legs 1 and 3 disagree in SIGN and the ledger
    should say why rather than leave it.
"""
import numpy as np
import pandas as pd

from micro import Micro
from micro_experiment_u33 import (NAME_MAP, binarise, gap_with_ci, wmean_pp, fmt_gap)

mi = Micro()
df = mi.df
base = df["fin17a"].notna()

print("=" * 104)
print("(A) U33x addendum — M3 on the POPULATION denominator for the conditional columns (U25x's fix)")
print("=" * 104)
c = pd.read_csv("../01_Data/GlobalFindexDatabase2025.csv", low_memory=False)
c = c[(c["year"] == 2024) & (c["group"] == "all")]
print(f"{'col':8s} {'denominator':>24s} {'econ':>5s} {'median|dev|':>12s} {'max|dev|':>10s}")
for mc in ["fin17b", "fin17e", "fin17f"]:
    ctr = c.set_index("countrynewwb")[mc] * 100
    y = binarise(df[mc], False)
    ypop = y.copy()
    ypop[base & y.isna()] = 0.0          # not asked, inside the module base -> 0
    for tag, yy in [("own block", y), ("population (module base)", ypop)]:
        devs = []
        for e in sorted(df.loc[yy.notna(), "economy"].unique()):
            m = (df["economy"] == e) & yy.notna()
            mv, _ = wmean_pp(yy[m], df.loc[m, "wgt"])
            cv = ctr.get(NAME_MAP.get(e, e), np.nan)
            if pd.notna(mv) and pd.notna(cv):
                devs.append(abs(mv - cv))
        if devs:
            print(f"{mc:8s} {tag:>24s} {len(devs):>5d} {np.median(devs):>12.3f} {max(devs):>10.3f}")

d = df[base].copy()
d["w"] = d["wgt"]
d["educ_n"] = pd.to_numeric(d["educ"], errors="coerce")
d["acct"] = pd.to_numeric(d["account"], errors="coerce")
d["saved_n"] = pd.to_numeric(d["saved"], errors="coerce")
d["b"] = binarise(d["fin17c"], False)

print("\n" + "=" * 104)
print("(B) UNREGISTERED, POST-HOC — the pooled/within sign reversal, on both denominators")
print("=" * 104)


def within(mask_extra, lab):
    rows, skip = [], 0
    for e in sorted(d["economy"].unique()):
        s = d[(d["economy"] == e) & mask_extra.reindex(d.index).fillna(False) & d["b"].notna()]
        a, b = s[s["educ_n"] >= 2], s[s["educ_n"] == 1]
        if len(a) < 100 or len(b) < 100:
            skip += 1
            continue
        ra, _ = wmean_pp(a["b"], a["w"])
        rb, _ = wmean_pp(b["b"], b["w"])
        rows.append(ra - rb)
    if not rows:
        print(f"  {lab:34s} no economy clears M2 ({skip} skipped)")
        return
    neg = sum(1 for g in rows if g < 0)
    print(f"  {lab:34s} economies {len(rows):3d} (M2 drops {skip:2d})  negative {neg:3d} = "
          f"{neg/len(rows)*100:5.1f}%  median {np.median(rows):+6.2f}pp  mean {np.mean(rows):+6.2f}pp")


allm = pd.Series(True, index=d.index)
within(allm, "education gap, ALL adults")
within(d["saved_n"] == 1, "education gap, SAVERS only")


def within_acc(mask_extra, lab):
    rows, skip = [], 0
    for e in sorted(d["economy"].unique()):
        s = d[(d["economy"] == e) & mask_extra.reindex(d.index).fillna(False) & d["b"].notna()]
        a, b = s[s["acct"] == 1], s[s["acct"] == 0]
        if len(a) < 100 or len(b) < 100:
            skip += 1
            continue
        ra, _ = wmean_pp(a["b"], a["w"])
        rb, _ = wmean_pp(b["b"], b["w"])
        rows.append(ra - rb)
    neg = sum(1 for g in rows if g < 0)
    print(f"  {lab:34s} economies {len(rows):3d} (M2 drops {skip:2d})  negative {neg:3d} = "
          f"{neg/len(rows)*100:5.1f}%  median {np.median(rows):+6.2f}pp  mean {np.mean(rows):+6.2f}pp")


within_acc(allm, "access gap, ALL adults")
within_acc(d["saved_n"] == 1, "access gap, SAVERS only")

print("\n" + "=" * 104)
print("(C) UNREGISTERED, POST-HOC — the composition term (B22: this one IS cross-economy)")
print("=" * 104)
rows = []
for e in sorted(d["economy"].unique()):
    s = d[(d["economy"] == e) & d["b"].notna()]
    r, _ = wmean_pp(s["b"], s["w"])
    edu, _ = wmean_pp((s["educ_n"] >= 2).astype(float), s["w"])
    acc, _ = wmean_pp(s["acct"], s["w"])
    sv, _ = wmean_pp(s["saved_n"], s["w"])
    rows.append((e, r, edu, acc, sv, float(s["w"].sum())))
t = pd.DataFrame(rows, columns=["economy", "fin17c", "educ2plus", "account", "saved", "w"]).set_index("economy")


def wc(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    sx = np.sqrt(np.average((x - mx) ** 2, weights=w))
    sy = np.sqrt(np.average((y - my) ** 2, weights=w))
    return float(np.average((x - mx) * (y - my), weights=w) / (sx * sy))


for col in ["educ2plus", "account", "saved"]:
    print(f"  across the 98 module economies: r(fin17c rate, {col:9s}) = "
          f"{wc(t['fin17c'], t[col], t['w']):+.3f} weighted / "
          f"{float(np.corrcoef(t['fin17c'], t[col])[0,1]):+.3f} unweighted")
print("\n  Read strictly as a cross-economy statement (B22): economies differing in this way,")
print("  not adults. It is offered only to name the composition term behind the pooled/within split.")
