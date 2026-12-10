"""E71 (pre-registered 2026-09-09) — agenda item 24.2's first candidate audit.

Is the ledger's COLUMN CHOICE a selection with respect to B20 reporting-set instability?

E55 (2026-08-21) ran the B20 sweep over the columns the ledger had TOUCHED and rejected its own
"localized" claim at branch 3. The audited population was chosen by the ledger's own history, and the
ledger chose columns partly FOR COVERAGE. Rule B27 says a selected family licenses no general
statement. E71 re-runs E55's design, statistic and bars over ALL 429 country columns, split into
USED and UNTOUCHED, and asks whether the untouched region is more exposed.

OBJECT MEASURED (B22): a property of the FILE (an unbalanced-minus-balanced aggregate delta), which
is neither a within-country position nor a cross-economy association. Declared so the write-up
cannot borrow either wording.

REGISTERED CLAIM: untouched is materially MORE exposed than used.
REGISTERED SIGN (B15): UNTOUCHED worse than USED on both statistics. The other direction is the
registered alternative, not partial confirmation.
BARS (E55's own two statistics, carried unchanged):
  P1 median |discrepancy| untouched >= 1.5x median used
  P2 share of cells at |discrepancy| >= 2.0pp at least 5pp higher in untouched than in used
  Branch A: both hold -> keep.  Branch B: either fails -> discard as registered.

ARITHMETIC CONVENTION for P1, recorded in this file BEFORE the run because E55 reported a used-region
median of exactly 0.0000pp and a ratio against zero is undefined: if both medians are 0 the ratio is
1.0 (no difference, P1 fails); if the used median is 0 and the untouched median is > 0, P1 PASSES.
This is the faithful reading of the registered sentence and is fixed here in advance.

DETECTOR HONESTY: the used/untouched split reads `findings.tsv` and `RESEARCH_LOG.md` TRUNCATED at
this cycle's own pre-registration header, so that the eleven `fin25` columns E70 opened today are
scored as UNTOUCHED — which is what they were when the cycle's breadth cell was chosen.
"""
import os
import re

import numpy as np
import pandas as pd

from harness import Findex, YEARS

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = "# Cycle 2026-09-09 — PRE-REGISTRATION"
MIN_ECON = 30
BIG = 2.0                      # E55's |discrepancy| bar, pp
P1_RATIO = 1.5
P2_GAP_PP = 5.0
NONTRIVIAL_N = 3
NONTRIVIAL_SHARE = 0.05
META = {"year", "pop_adult"}
TRANSITIONS = [(2011, 2014), (2014, 2017), (2017, 2021), (2021, 2024)]


def ledger_text():
    parts = []
    with open(os.path.join(HERE, "findings.tsv")) as fh:
        parts.append(fh.read())
    with open(os.path.join(HERE, "RESEARCH_LOG.md")) as fh:
        log = fh.read()
    i = log.find(CUT)
    parts.append(log if i < 0 else log[:i])
    return "\n".join(parts)


def wmean_pp(d, col):
    s = d.dropna(subset=[col, "pop_adult"])
    return np.nan if s.empty else float(np.average(s[col], weights=s["pop_adult"])) * 100


def main():
    fx = Findex()
    dev = fx.pan_dev
    cols = [c for c in dev.columns
            if pd.api.types.is_numeric_dtype(dev[c]) and c not in META]
    txt = ledger_text()
    used = {c for c in cols if re.search(r"\b" + re.escape(c) + r"\b", txt)}

    print("=" * 118)
    print("E71 — the B20 reporting-set audit over ALL 429 country columns (agenda item 24.2)")
    print("=" * 118)
    print("universe: %d numeric indicator columns | USED by the ledger %d | UNTOUCHED %d"
          % (len(cols), len(used), len(cols) - len(used)))
    print("detector reads findings.tsv + RESEARCH_LOG.md truncated at this cycle's own "
          "pre-registration, so today's `fin25` columns score as UNTOUCHED")

    by_year = {y: dev[dev["year"] == y] for y in YEARS}
    pop = {y: by_year[y].set_index("countrynewwb")["pop_adult"] for y in YEARS}
    sets = {}
    for c in cols:
        for y in YEARS:
            d = by_year[y]
            sets[(c, y)] = set(d[d[c].notna()]["countrynewwb"])

    rows = []
    for c in cols:
        waves_ok = sum(1 for y in YEARS if len(sets[(c, y)]) >= MIN_ECON)
        if waves_ok < 2:
            continue
        for (t0, t1) in TRANSITIONS:
            a, b = sets[(c, t0)], sets[(c, t1)]
            if len(a) < MIN_ECON or len(b) < MIN_ECON:
                continue
            both = a & b
            drop = sorted(a - b, key=lambda e: -pop[t0].get(e, 0.0))
            add = sorted(b - a, key=lambda e: -pop[t1].get(e, 0.0))
            base = pop[t0].reindex(sorted(a)).sum()
            dshare = (pop[t0].reindex(drop).sum() / base) if (drop and base) else 0.0
            d0, d1 = by_year[t0], by_year[t1]
            dub = wmean_pp(d1, c) - wmean_pp(d0, c)
            bal0 = d0[d0["countrynewwb"].isin(both)]
            bal1 = d1[d1["countrynewwb"].isin(both)]
            dba = wmean_pp(bal1, c) - wmean_pp(bal0, c)
            disc = dub - dba
            ret_m = wmean_pp(bal0, c)
            drp_m = wmean_pp(d0[d0["countrynewwb"].isin(drop)], c) if drop else np.nan
            rows.append(dict(col=c, region="used" if c in used else "untouched",
                             t0=t0, t1=t1, n0=len(a), n1=len(b), nbal=len(both),
                             ndrop=len(drop), nadd=len(add), dshare=dshare,
                             biggest=drop[0] if drop else "-",
                             d_unbal=dub, d_bal=dba, disc=disc,
                             ret_minus_drop=(ret_m - drp_m) if drop else np.nan,
                             is_s=c.endswith("_s")))
    R = pd.DataFrame(rows)
    R["absdisc"] = R["disc"].abs()

    print("\neligible columns: used %d, untouched %d | cells: used %d, untouched %d"
          % (R[R.region == "used"].col.nunique(), R[R.region == "untouched"].col.nunique(),
             (R.region == "used").sum(), (R.region == "untouched").sum()))

    def stats(sub):
        return dict(n=len(sub), med=float(sub["absdisc"].median()),
                    mean=float(sub["absdisc"].mean()),
                    p75=float(sub["absdisc"].quantile(0.75)),
                    p90=float(sub["absdisc"].quantile(0.90)),
                    mx=float(sub["absdisc"].max()),
                    big=float((sub["absdisc"] >= BIG).mean() * 100),
                    zero=float((sub["ndrop"].eq(0) & sub["nadd"].eq(0)).mean() * 100))

    su, sn = stats(R[R.region == "used"]), stats(R[R.region == "untouched"])
    print("\n" + "=" * 118)
    print("REGISTERED BARS")
    print("=" * 118)
    print("%-34s %14s %14s" % ("", "USED", "UNTOUCHED"))
    for k, lab in [("n", "cells"), ("zero", "exactly balanced %"), ("med", "median |disc| pp"),
                   ("mean", "mean |disc| pp"), ("p75", "p75 |disc| pp"), ("p90", "p90 |disc| pp"),
                   ("mx", "max |disc| pp"), ("big", "share |disc|>=2.0pp %")]:
        print("%-34s %14.4f %14.4f" % (lab, su[k], sn[k]))

    if su["med"] == 0 and sn["med"] == 0:
        ratio, ratio_txt = 1.0, "both medians are 0.0000 -> convention: ratio 1.0"
    elif su["med"] == 0:
        ratio, ratio_txt = np.inf, "used median is 0.0000 and untouched is > 0 -> convention: PASS"
    else:
        ratio, ratio_txt = sn["med"] / su["med"], "%.3f x" % (sn["med"] / su["med"])
    p1 = ratio >= P1_RATIO
    gap = sn["big"] - su["big"]
    p2 = gap >= P2_GAP_PP
    print("\n  P1  median ratio untouched/used = %s   (bar >= %.1fx)  -> %s"
          % (ratio_txt, P1_RATIO, "PASS" if p1 else "FAIL"))
    print("  P2  share |disc|>=2.0pp: untouched %.1f%% - used %.1f%% = %+.1f pp  (bar >= %.1f) -> %s"
          % (sn["big"], su["big"], gap, P2_GAP_PP, "PASS" if p2 else "FAIL"))
    print("\n  ==> BRANCH %s" % ("A: KEEP — the ledger's column choice IS a selection with respect "
                                 "to B20 exposure" if (p1 and p2) else
                                 "B: DISCARD as registered — the registered alternative stands: "
                                 "E55's bound generalises to the whole file and the ledger's column "
                                 "choice is NOT a B20 selection"))

    print("\n" + "=" * 118)
    print("SECONDARY 1 (no bar) — by transition, both regions (E55: it was ONE window)")
    print("=" * 118)
    print("%-12s %28s %28s" % ("transition", "USED  cells / >=2pp / median", "UNTOUCHED  same"))
    for (t0, t1) in TRANSITIONS:
        out = []
        for reg in ("used", "untouched"):
            s = R[(R.region == reg) & (R.t0 == t0)]
            out.append("%4d / %2d (%5.1f%%) / %6.3f"
                       % (len(s), int((s["absdisc"] >= BIG).sum()),
                          100 * (s["absdisc"] >= BIG).mean() if len(s) else 0.0,
                          s["absdisc"].median() if len(s) else np.nan))
        print("%-12s %28s %28s" % ("%d->%d" % (t0, t1), out[0], out[1]))

    print("\n" + "=" * 118)
    print("SECONDARY 2 (no bar) — the ten largest UNTOUCHED cells by |discrepancy|, named")
    print("=" * 118)
    top = R[R.region == "untouched"].nlargest(10, "absdisc")
    print("%-14s %-10s %5s %5s %5s %6s %8s %9s %9s %9s  %s"
          % ("column", "window", "n_t", "n_t1", "bal", "drop", "drop pop%", "d_unbal",
             "d_bal", "disc", "largest dropper"))
    for _, r in top.iterrows():
        print("%-14s %-10s %5d %5d %5d %6d %7.1f%% %+9.2f %+9.2f %+9.2f  %s"
              % (r.col, "%d->%d" % (r.t0, r.t1), r.n0, r.n1, r.nbal, r.ndrop,
                 100 * r.dshare, r.d_unbal, r.d_bal, r.disc, r.biggest))

    print("\n" + "=" * 118)
    print("SECONDARY 3 (no bar) — the ten largest USED cells, for comparison with E55's table")
    print("=" * 118)
    topu = R[R.region == "used"].nlargest(10, "absdisc")
    for _, r in topu.iterrows():
        print("%-14s %-10s %5d %5d %5d %6d %7.1f%% %+9.2f %+9.2f %+9.2f  %s"
              % (r.col, "%d->%d" % (r.t0, r.t1), r.n0, r.n1, r.nbal, r.ndrop,
                 100 * r.dshare, r.d_unbal, r.d_bal, r.disc, r.biggest))

    print("\n" + "=" * 118)
    print("REGISTERED MECHANISM CHECK (B15 directional; reported separately from the bars)")
    print("=" * 118)
    for reg in ("used", "untouched"):
        s = R[(R.region == reg) & ((R.ndrop >= NONTRIVIAL_N) | (R.dshare >= NONTRIVIAL_SHARE))]
        s = s.dropna(subset=["ret_minus_drop"])
        s = s[s["disc"].abs() > 1e-12]
        agree = (np.sign(s["disc"]) == np.sign(s["ret_minus_drop"])).sum()
        print("  %-10s non-trivial-drop cells %3d | sign(disc)==sign(retained-dropped) in %3d "
              "= %5.1f%% | mean |disc| %6.3f vs %6.3f elsewhere"
              % (reg, len(s), int(agree), 100 * agree / len(s) if len(s) else np.nan,
                 s["absdisc"].mean() if len(s) else np.nan,
                 R[(R.region == reg) & ~R.index.isin(s.index)]["absdisc"].mean()))
    print("  (E55 on the used region as it stood on 2026-08-21: 38 of 40 = 95.0%)")

    print("\n" + "=" * 118)
    print("SECONDARY 4 (no bar) — the `_s` conditional-column robustness read, NOT used to move a bar")
    print("=" * 118)
    for reg in ("used", "untouched"):
        s = R[R.region == reg]
        ns = s[~s.is_s]
        print("  %-10s all cells: %3d, >=2pp %5.1f%% | excluding `_s`: %3d, >=2pp %5.1f%% "
              "(`_s` cells dropped: %d)"
              % (reg, len(s), 100 * (s["absdisc"] >= BIG).mean(),
                 len(ns), 100 * (ns["absdisc"] >= BIG).mean(), len(s) - len(ns)))
    su2 = R[(R.region == "used") & ~R.is_s]
    sn2 = R[(R.region == "untouched") & ~R.is_s]
    print("  P2 recomputed without `_s`: untouched %.1f%% - used %.1f%% = %+.1f pp -> %s"
          % (100 * (sn2["absdisc"] >= BIG).mean(), 100 * (su2["absdisc"] >= BIG).mean(),
             100 * ((sn2["absdisc"] >= BIG).mean() - (su2["absdisc"] >= BIG).mean()),
             "would PASS" if 100 * ((sn2["absdisc"] >= BIG).mean()
                                    - (su2["absdisc"] >= BIG).mean()) >= P2_GAP_PP
             else "would FAIL"))

    R.to_csv(os.path.join(HERE, "e71_cells.csv"), index=False)
    print("\nfull cell table written to e71_cells.csv (%d cells)" % len(R))


if __name__ == "__main__":
    main()
