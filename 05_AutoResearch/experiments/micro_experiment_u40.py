"""U40 — respondent-level SET test of E72x's three FINANCIAL base identifications.
(Agenda item 28.1's registered lesson. Subject parent U39; design ancestor U39.
 Position 3 of 3 on the E72x base-identification chain — the chain is CAPPED.)

Pre-registered 2026-09-13 in RESEARCH_LOG.md. Run AFTER the registration commit.

PRIMARY (continuous, B31): median across 14 items of the per-item median-across-economies
Jaccard between the ASKED set A and the arithmetic BASE set B.  Bar >= 0.95.
Registered prediction (B15): PASS — the financial bases set-identify; U39's `con` failure
is specific to `internet`.
"""
import numpy as np
import pandas as pd

import micro

rng = np.random.default_rng(20260913)

# B32: the family is E72x's own mapping (e72x_bases.csv, median deviation <= 1.0pp),
# restricted to pairs with an identically-named micro column. Enumerated in the registration.
FAMILY = {
    "A_fiaccount":   dict(base_col="account_fin", affirmative=True,
                          items=["fin5", "fin6", "fin9a", "fin9b"],
                          country_base="fiaccount_t_d",
                          label="base = fiaccount_t_d (account holders)"),
    "B_unbanked":    dict(base_col="account_fin", affirmative=False,
                          items=["fin11_2", "fin11a", "fin11b", "fin11c",
                                 "fin11d", "fin11e", "fin11f"],
                          country_base="fiaccount_t_d", complement=True,
                          label="base = 1 - fiaccount_t_d (the unbanked)"),
    "C_wage":        dict(base_col="fin32", affirmative=True,
                          items=["fin34a", "fin34b", "fin34c"],
                          country_base="fin32",
                          label="base = fin32 (wage receivers)"),
}
MIN_ARM = 30          # registered per-arm qualifying rule (the item-28.4 repair)
BAR_J = 0.95


def value_set(s):
    v = pd.to_numeric(s, errors="coerce").dropna().unique()
    return sorted(float(x) for x in v)


def detect_scheme(vals):
    """B30 clause 1: derive the scheme from the OBSERVED values, never assume."""
    v = set(vals)
    if v <= {0.0, 1.0}:
        return "binary01"
    if v <= {1.0, 2.0}:
        return "binary12"
    return "other:" + ",".join(f"{x:g}" for x in sorted(v))


def affirmative_mask(s, scheme):
    """B30 + item 28.5: the AFFIRMATIVE code is 1 under BOTH schemes. Getting the
    direction right is a second obligation and the majority scheme will not warn you."""
    x = pd.to_numeric(s, errors="coerce")
    return x == 1


def negative_mask(s, scheme):
    x = pd.to_numeric(s, errors="coerce")
    if scheme == "binary01":
        return x == 0
    if scheme == "binary12":
        return x == 2
    return pd.Series(False, index=s.index)


def main():
    m = micro.Micro()
    df = m.df
    cdf = pd.read_csv(micro.COUNTRY_CSV, low_memory=False)
    cdf = cdf[(cdf["year"] == 2024) & (cdf["group"] == "all")]
    cmap = {}
    for col in ("fiaccount_t_d", "fin32"):
        cmap[col] = cdf.set_index("countrynewwb")[col] * 100

    print("=" * 100)
    print("U40 — respondent-level SET test of E72x's three FINANCIAL base identifications")
    print("144,090 respondents / 140 economies, 2024. PRIMARY = median-of-item-medians Jaccard, bar >= 0.95")
    print("=" * 100)

    # ------------------------------------------------- B30 clause 1: value sets
    print("\n-- B30 CLAUSE 1: observed value set of every column used, printed BEFORE use --")
    used = sorted({f["base_col"] for f in FAMILY.values()}
                  | {i for f in FAMILY.values() for i in f["items"]})
    schemes = {}
    for c in used:
        vals = value_set(df[c])
        sch = detect_scheme(vals)
        schemes[c] = sch
        shown = vals if len(vals) <= 8 else vals[:8] + ["..."]
        print(f"  {c:<12} n_nonnull={int(pd.to_numeric(df[c], errors='coerce').notna().sum()):>7}  "
              f"values={shown}  scheme={sch}")
    print("  B30 clause 3: `micro.py` declares `account_fin` already 0/1. That declaration is")
    print(f"  EVIDENCE, not authority; the observed values govern and read {schemes['account_fin']}.")

    # ------------------------------------------------- the set test
    rows = []
    drops = []
    for fam, spec in FAMILY.items():
        bcol, items = spec["base_col"], spec["items"]
        bsch = schemes[bcol]
        for item in items:
            isch = schemes[item]
            per = []
            n_fail_A = n_fail_B = n_both = 0
            for ec, g in df.groupby("economy"):
                asked = pd.to_numeric(g[item], errors="coerce").notna()
                if spec["affirmative"]:
                    base = affirmative_mask(g[bcol], bsch)
                else:
                    base = negative_mask(g[bcol], bsch)
                base = base.fillna(False)
                nA, nB = int(asked.sum()), int(base.sum())
                # registered per-arm qualifying rule — each arm gated separately (B32/item 28.4)
                okA, okB = nA >= MIN_ARM, nB >= MIN_ARM
                if not (okA and okB):
                    n_fail_A += (not okA)
                    n_fail_B += (not okB)
                    n_both += (not okA) and (not okB)
                    drops.append(dict(family=fam, item=item, economy=ec, nA=nA, nB=nB,
                                      reason=("A<30 and B<30" if (not okA and not okB)
                                              else ("A<30" if not okA else "B<30"))))
                    continue
                inter = int((asked & base).sum())
                union = int((asked | base).sum())
                J = inter / union if union else np.nan
                leak_in = (nB - inter) / nB           # base members never asked
                leak_out = (nA - inter) / nA          # asked respondents outside the base
                # SECONDARY 2: weighted share of the asked set vs the country-file base value
                w = g["wgt"]
                wshare = 100 * float(w[asked].sum() / w.sum())
                cval = cmap[spec["country_base"]].get(ec, np.nan)
                if spec.get("complement") and pd.notna(cval):
                    cval = 100 - cval
                per.append(dict(economy=ec, nA=nA, nB=nB, J=J, leak_in=leak_in,
                                leak_out=leak_out, d_pp=(wshare - cval)))
            P = pd.DataFrame(per)
            if len(P) == 0:
                rows.append(dict(family=fam, item=item, n_ec=0, J_med=np.nan,
                                 leak_in=np.nan, leak_out=np.nan, d_med=np.nan, d_max=np.nan))
                continue
            rows.append(dict(family=fam, item=item, n_ec=len(P),
                             J_med=P["J"].median(), J_p10=P["J"].quantile(.10),
                             J_min=P["J"].min(),
                             leak_in=P["leak_in"].median(), leak_out=P["leak_out"].median(),
                             d_med=P["d_pp"].abs().median(), d_max=P["d_pp"].abs().max(),
                             d_argmax=P.loc[P["d_pp"].abs().idxmax(), "economy"]
                             if P["d_pp"].notna().any() else "-",
                             fail_A=n_fail_A, fail_B=n_fail_B, fail_both=n_both))
            P.insert(0, "item", item)
            P.to_csv(f"u40_{item}.csv", index=False)
    R = pd.DataFrame(rows)
    R.to_csv("u40_items.csv", index=False)
    pd.DataFrame(drops).to_csv("u40_drops.csv", index=False)

    # ------------------------------------------------- per-item table
    print("\n-- PER-ITEM SET TEST (per-arm qualifying rule |A| >= 30 AND |B| >= 30) --")
    for fam, spec in FAMILY.items():
        print(f"\n  FAMILY {fam}: {spec['label']}")
        print(f"  {'item':<9} {'n_ec':>5} {'J_med':>7} {'J_p10':>7} {'J_min':>7} "
              f"{'leak_in':>8} {'leak_out':>9} {'>=0.95':>7}   B30 drop reasons")
        for _, r in R[R["family"] == fam].iterrows():
            if r["n_ec"] == 0:
                print(f"  {r['item']:<9}     0  — no qualifying economy —")
                continue
            print(f"  {r['item']:<9} {int(r['n_ec']):>5} {r['J_med']:>7.4f} {r['J_p10']:>7.4f} "
                  f"{r['J_min']:>7.4f} {r['leak_in']:>8.4f} {r['leak_out']:>9.4f} "
                  f"{'YES' if r['J_med'] >= BAR_J else 'no':>7}   "
                  f"A<30:{int(r['fail_A'])} B<30:{int(r['fail_B'])} both:{int(r['fail_both'])}")

    # ------------------------------------------------- PRIMARY
    valid = R.dropna(subset=["J_med"])
    primary = float(valid["J_med"].median())
    bs = [float(np.median(rng.choice(valid["J_med"].to_numpy(), len(valid), replace=True)))
          for _ in range(1000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    k = int((valid["J_med"] >= BAR_J).sum())
    ka = int((valid[valid["family"] == "A_fiaccount"]["J_med"] >= BAR_J).sum())
    kb = int((valid[valid["family"] == "B_unbanked"]["J_med"] >= BAR_J).sum())
    kc = int((valid[valid["family"] == "C_wage"]["J_med"] >= BAR_J).sum())
    print(f"\n-- PRIMARY: median across {len(valid)} items of the per-item median Jaccard = "
          f"{primary:.4f}  (bar >= {BAR_J}) --")
    print(f"   bootstrap 95% CI (1,000 item draws): [{lo:.4f}, {hi:.4f}]")
    print(f"   DERIVED SUMMARY (declared lossy, B31): {k} of {len(valid)} items at J_med >= 0.95 "
          f"(A {ka}/4 · B {kb}/7 · C {kc}/3)")

    # ------------------------------------------------- SECONDARY 1
    li, lo_ = float(valid["leak_in"].median()), float(valid["leak_out"].median())
    print(f"\n-- SECONDARY 1: direction of the leak --")
    print(f"   median leak_in  |B\\A|/|B| = {li:.4f}   (registered <= 0.02) -> "
          f"{'PASS' if li <= 0.02 else 'FAIL'}")
    print(f"   median leak_out |A\\B|/|A| = {lo_:.4f}   (registered <= 0.05) -> "
          f"{'PASS' if lo_ <= 0.05 else 'FAIL'}")
    print("   U39's `con` reading for comparison: leak_in 0.0000 with a materially WIDER asked set.")

    # ------------------------------------------------- SECONDARY 2
    dmed = float(valid["d_med"].median())
    dmax = float(valid["d_max"].max())
    print(f"\n-- SECONDARY 2: the NUMBER/SET separation, measured directly --")
    print(f"   median across items of the per-economy median |weighted asked share - country base| "
          f"= {dmed:.3f}pp  (registered <= 1.0) -> {'PASS' if dmed <= 1.0 else 'FAIL'}")
    print(f"   max over all item x economy cells = {dmax:.3f}pp  (registered <= 5.0) -> "
          f"{'PASS' if dmax <= 5.0 else 'FAIL'}")
    print(f"   U39's `con` readings: +3.54pp median, +22.03pp max (Zimbabwe).")
    print(f"   {'item':<9} {'|d| median pp':>14} {'|d| max pp':>11}  worst economy")
    for _, r in valid.iterrows():
        print(f"   {r['item']:<9} {r['d_med']:>14.3f} {r['d_max']:>11.3f}  {r['d_argmax']}")

    # ------------------------------------------------- verdict
    ok = (primary >= BAR_J) and (li <= 0.02) and (lo_ <= 0.05)
    print("\n" + "=" * 100)
    print("REGISTERED VERDICT RULE: primary median Jaccard >= 0.95 AND both SECONDARY 1 legs pass.")
    print(f"  primary {primary:.4f} -> {'pass' if primary >= BAR_J else 'FAIL'}")
    print(f"  leak_in {li:.4f} -> {'pass' if li <= 0.02 else 'FAIL'}")
    print(f"  leak_out {lo_:.4f} -> {'pass' if lo_ <= 0.05 else 'FAIL'}")
    print(f"  REGISTERED PREDICTION (B15) was PASS: {'HIT' if ok else 'MISS'}")
    print(f"  VERDICT: {'KEEP' if ok else 'DISCARD as registered'}")
    print("=" * 100)


if __name__ == "__main__":
    main()
