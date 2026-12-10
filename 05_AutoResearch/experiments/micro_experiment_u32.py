"""U32 (pre-registered 2026-09-01, micro stream) — the `fin22a` micro/country defect, which blocks a
line of work.

Micro `fin22a` sits on the full 102,954-respondent module base yet diverges from its country twin at
median 2.93pp / max 30.17pp, while `fin22b`, `fin22d`, `fin22e`, `fin22f` -- the module's other
full-base items -- are exact to 0.000pp (U28x). Until it is explained, no micro claim on a formal
borrowing source is admissible (2026-08-29 documentation obligation).

OBJECT MEASURED (B22): neither within-country position nor cross-economy variation. This is a
measurement-reconciliation audit of one column against its country-file twin.

CANDIDATES, declared in advance: C1 baseline · C2 union with the fin22a_1 follow-up · C3 substitution
· C4 DK/RF dropped from the denominator · C5 the wrong twin (fin22a_22a1_22g_d).
VERDICT: EXPLAINED iff some candidate reaches median |dev| <= 0.10pp AND max <= 1.00pp against a
declared twin. PARTIALLY EXPLAINED iff median <= 0.10pp but max > 1.00pp, offenders named. Else
UNEXPLAINED and the block stands.
"""
import numpy as np
import pandas as pd

from micro import Micro

COUNTRY_TWINS = ["fin22a", "fin22a_22a1_22g_d"]
EXACT_ITEMS = ["fin22b", "fin22d", "fin22e", "fin22f"]
MED_BAR = 0.10
MAX_BAR = 1.00
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}


def country_frame(m):
    c = pd.read_csv(
        __import__("os").path.join(__import__("os").path.dirname(
            __import__("os").path.abspath("micro.py")), "..", "01_Data",
            "GlobalFindexDatabase2025.csv"), low_memory=False)
    c = c[(c["year"] == 2024) & (c["group"] == "all")].set_index("countrynewwb")
    return c


def wrate(df, mask_num, mask_den):
    """Weighted rate in pp of mask_num within mask_den."""
    d = df[mask_den]
    if d.empty or d["wgt"].sum() == 0:
        return np.nan
    num = d.loc[mask_num.reindex(d.index).fillna(False), "wgt"].sum()
    return 100.0 * num / d["wgt"].sum()


def candidate_rates(df, econs, name):
    """Returns {economy: rate_pp} for the named candidate construction."""
    out = {}
    for e in econs:
        d = df[df["economy"] == e]
        base = d["fin22a"].notna()                      # the module base (U28x)
        a1 = d["fin22a"] == 1
        b1 = d["fin22a_1"] == 1
        asked1 = d["fin22a_1"].notna()
        if name == "C1":
            num, den = a1, base
        elif name == "C2":
            num, den = (a1 | b1), base
        elif name == "C3":
            num, den = ((b1 & asked1) | (a1 & ~asked1)), base
        elif name == "C4":
            den = base & d["fin22a"].isin([1, 2])
            num = a1
        else:
            raise ValueError(name)
        out[e] = wrate(d, num, den)
    return out


def compare(rates, cser, econs):
    devs, per = [], {}
    for e in econs:
        mv = rates.get(e, np.nan)
        cv = cser.get(NAME_MAP.get(e, e), np.nan)
        if pd.notna(mv) and pd.notna(cv):
            per[e] = abs(mv - cv)
            devs.append(abs(mv - cv))
    if not devs:
        return np.nan, np.nan, 0, per
    return float(np.median(devs)), float(max(devs)), len(devs), per


def main():
    m = Micro()
    df = m.df
    c = country_frame(m)

    econs = sorted(df.loc[df["fin22a"].notna(), "economy"].unique())
    print("=" * 118)
    print("U32 — the `fin22a` micro/country defect: five declared candidates against two declared twins")
    print("=" * 118)
    print("  module base (fin22a non-missing): %d respondents, %d economies"
          % (int(df["fin22a"].notna().sum()), len(econs)))
    print("  fin22a_1 (the follow-up split)  : %d respondents, %d economies"
          % (int(df["fin22a_1"].notna().sum()),
             df.loc[df["fin22a_1"].notna(), "economy"].nunique()))
    print("  M3 tolerance applied: median |dev| <= %.2fpp AND max |dev| <= %.2fpp" % (MED_BAR, MAX_BAR))

    twins = {}
    for t in COUNTRY_TWINS:
        if t in c.columns:
            twins[t] = c[t] * 100
        else:
            print("  NOTE: country column `%s` absent from the file — candidate C5 cannot use it." % t)
    print("  country twins available: %s" % ", ".join(twins) or "NONE")

    print("\n" + "=" * 118)
    print("PRIMARY — every declared candidate x every declared twin (C5 is the twin axis)")
    print("=" * 118)
    print("  %-4s %-26s %-10s %10s %10s %7s" % ("cand", "construction", "twin", "median|dev|",
                                                "max|dev|", "n_econ"))
    desc = {"C1": "fin22a==1 / module base",
            "C2": "(fin22a|fin22a_1)==1 / base",
            "C3": "fin22a_1 where asked",
            "C4": "fin22a==1 / DK,RF dropped"}
    table = {}
    for cand in ["C1", "C2", "C3", "C4"]:
        rates = candidate_rates(df, econs, cand)
        for tname, cser in twins.items():
            med, mx, n, per = compare(rates, cser, econs)
            table[(cand, tname)] = dict(med=med, mx=mx, n=n, per=per, rates=rates)
            print("  %-4s %-26s %-10s %10.3f %10.3f %7d"
                  % (cand, desc[cand], tname, med, mx, n))

    best = min(table.items(), key=lambda kv: (kv[1]["med"], kv[1]["mx"]))
    (bc, bt), bres = best
    print("\n  BEST candidate x twin by (median, max): %s x %s  ->  median %.3fpp  max %.3fpp"
          % (bc, bt, bres["med"], bres["mx"]))

    print("\n" + "=" * 118)
    print("REGISTERED VERDICT")
    print("=" * 118)
    explained = (bres["med"] <= MED_BAR) and (bres["mx"] <= MAX_BAR)
    partial = (bres["med"] <= MED_BAR) and (bres["mx"] > MAX_BAR)
    if explained:
        verdict = "EXPLAINED — the block on micro formal-borrowing claims is LIFTED"
    elif partial:
        verdict = "PARTIALLY EXPLAINED — the block is NARROWED to the named economies, not lifted"
    else:
        verdict = "UNEXPLAINED — the block stands as written"
    print("  %s x %s: median %.3fpp (bar %.2f), max %.3fpp (bar %.2f)"
          % (bc, bt, bres["med"], MED_BAR, bres["mx"], MAX_BAR))
    print("  ==> %s" % verdict)

    offenders = sorted([(v, e) for e, v in bres["per"].items() if v > MAX_BAR], reverse=True)
    print("\n  economies above the %.2fpp tolerance under the best candidate: %d of %d"
          % (MAX_BAR, len(offenders), bres["n"]))
    for v, e in offenders[:15]:
        print("     %-28s |dev| %7.3fpp" % (e, v))
    if len(offenders) > 15:
        print("     ... and %d more" % (len(offenders) - 15))

    print("\n" + "=" * 118)
    print("SECONDARY 1 (no bar) — divergence STRUCTURE: is the diverging set the `fin22a_1` set?")
    print("=" * 118)
    a1_econ = set(df.loc[df["fin22a_1"].notna(), "economy"].unique())
    for cand in ["C1", "C2", "C3", "C4"]:
        for tname in twins:
            r = table[(cand, tname)]
            div = {e for e, v in r["per"].items() if v > MAX_BAR}
            if not r["per"]:
                continue
            inter = len(div & a1_econ)
            print("  %-4s x %-18s diverging %3d of %3d;  %3d of them are fin22a_1 economies "
                  "(%3d fin22a_1 economies in the comparison set)"
                  % (cand, tname, len(div), r["n"], inter, len(a1_econ & set(r["per"]))))

    print("\n" + "=" * 118)
    print("SECONDARY 2 (no bar) — the four M3-EXACT full-base items re-checked, so a fix that breaks "
          "what already works is rejected")
    print("=" * 118)
    for item in EXACT_ITEMS:
        e_item = sorted(df.loc[df[item].notna(), "economy"].unique())
        rates = {}
        for e in e_item:
            d = df[df["economy"] == e]
            rates[e] = wrate(d, d[item] == 1, d[item].notna())
        if item in c.columns:
            med, mx, n, _ = compare(rates, c[item] * 100, e_item)
            print("  %-8s median |dev| %7.3fpp   max %7.3fpp   n_econ %3d   %s"
                  % (item, med, mx, n, "M3-EXACT" if mx <= MAX_BAR else "BROKEN"))
        else:
            print("  %-8s country twin absent" % item)

    print("\n  Note (B22): this is a measurement audit. It makes no claim about within-country "
          "position or cross-economy variation, and nothing here is a trend statement (single wave).")


if __name__ == "__main__":
    main()
