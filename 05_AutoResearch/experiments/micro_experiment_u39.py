"""U39 (pre-registered 2026-09-12) — is the `con` module's base really INTERNET USERS?
Pays the B17 micro quota (last paid 2026-09-10 by U38; next due 2026-09-13, paid a cycle early).

E72x identified the `con` module's conditioning base as `internet` by ARITHMETIC on published
aggregates: per-economy `level / share` implies a base matching the `internet` column at a median
absolute deviation of exactly 0.000pp on con26d/con26w/con27/con29 and 0.11-0.82pp on con30a-h.
That identifies a NUMBER, not a SET. Two filters selecting the same SHARE of adults in every economy
would produce the same match. The micro file settles it respondent by respondent.

CLAIM A  the con30* block's asked set IS the internet_use==1 set.
         bar: median per-economy Jaccard >= 0.95 on at least 6 of the 8 items. PREDICTED PASS.
CLAIM B  identify the base of the six micro columns whose country twins share ONE implied base at
         exactly 84.40pp and match NO named column (con11, con12, con14, con16, con17, con18).
         bar: some candidate reaches median J >= 0.95 over >= 10 qualifying economies AND wins on
         >= 5 of the 6 columns. PREDICTED PASS.
VERDICT  keep only if BOTH clear their bars; otherwise discard with the split reported.

B30 is declared and executed in all three clauses: every column prints its OBSERVED VALUE SET before
use, recoding is derived from observed values, and every drop prints a per-cell COMPUTED reason.
micro.py's BINARY_OUTCOMES declaration is treated as evidence, not authority (U38 found 3 of 10 wrong).
B28/B29 NOT APPLICABLE and declared so: U39 makes no gradient or subgroup claim of any kind.
M3 NOT APPLICABLE and declared so: U39 compares a micro set against a micro set, never against the
country file.
"""
import numpy as np
import pandas as pd

from micro import Micro, BINARY_OUTCOMES

NONRESPONSE = {7, 8, 9, 97, 98, 99}
MIN_UNION = 100           # M2 cell-size gate on |A u B|
MIN_ECON_B = 10           # registered floor for Claim B
J_BAR = 0.95
CLAIM_A_BLOCK = ["con30%s" % c for c in "abcdefgh"]
CLAIM_A_MIN_ITEMS = 6
CLAIM_B_COLS = ["con11", "con12", "con14", "con16", "con17", "con18"]
CLAIM_B_MIN_COLS = 5


def value_set(s):
    """B30 clause 1: the OBSERVED value set, non-response codes separated out."""
    v = pd.to_numeric(s, errors="coerce").dropna()
    uniq = sorted(set(v.unique().tolist()))
    subst = [u for u in uniq if u not in NONRESPONSE]
    nr = [u for u in uniq if u in NONRESPONSE]
    return uniq, subst, nr


def detect_scheme(s):
    """B30 clause 1: derive the coding scheme from the observed values. U38's rule, unchanged."""
    _, subst, _ = value_set(s)
    if set(subst) == {0, 1}:
        return "binary01", 1
    if set(subst) == {1, 2}:
        return "binary12", 1
    if len(subst) == 0:
        return "empty", None
    if len(subst) <= 8 and all(float(x).is_integer() for x in subst):
        return "categorical", None
    return "numeric", None


def asked_mask(df, col):
    """The ASKED set: non-null AND not a non-response code (U38's rule, reused unchanged)."""
    v = pd.to_numeric(df[col], errors="coerce")
    return v.notna() & ~v.isin(NONRESPONSE)


def jaccard_by_economy(df, a_mask, b_mask, wcol="wgt"):
    """Per-economy unweighted Jaccard (primary: the object is questionnaire ROUTING, an instrument
    property, not a population property) with the survey-weighted twin printed beside it."""
    rows = []
    for e, idx in df.groupby("economy").groups.items():
        a = a_mask.loc[idx]
        b = b_mask.loc[idx]
        inter, union = (a & b), (a | b)
        nu = int(union.sum())
        if nu == 0:
            rows.append(dict(economy=e, n_union=0, j=np.nan, jw=np.nan,
                             reason="union empty: item not asked in this economy"))
            continue
        w = pd.to_numeric(df.loc[idx, wcol], errors="coerce").fillna(0.0)
        jw = w[inter].sum() / w[union].sum() if w[union].sum() > 0 else np.nan
        rows.append(dict(economy=e, n_union=nu, j=int(inter.sum()) / nu, jw=float(jw),
                         n_a=int(a.sum()), n_b=int(b.sum()),
                         reason="" if nu >= MIN_UNION else "M2: |A u B| = %d < %d" % (nu, MIN_UNION)))
    return pd.DataFrame(rows)


def summarise(tab):
    ok = tab[(tab["n_union"] >= MIN_UNION) & tab["j"].notna()]
    if ok.empty:
        return dict(n_econ=0, med_j=np.nan, med_jw=np.nan, min_j=np.nan, p10_j=np.nan)
    return dict(n_econ=len(ok), med_j=float(ok["j"].median()), med_jw=float(ok["jw"].median()),
                min_j=float(ok["j"].min()), p10_j=float(ok["j"].quantile(0.10)))


def main():
    mi = Micro()
    df = mi.df
    print("=" * 120)
    print("U39 — REGISTERED micro audit: does the `con` module's conditioning base survive at the "
          "level of the individual respondent?")
    print("=" * 120)
    print("micro file: %d respondents, %d columns, %d economies, wave %s"
          % (len(df), df.shape[1], df["economy"].nunique(),
             sorted(pd.unique(df["year"].dropna()))))
    print("Single-wave 2024 cross-section throughout. No trend language. No subgroup claim, so "
          "B28/B29 are NOT APPLICABLE. No micro/country comparison, so M3 is NOT APPLICABLE.")

    # ------------------------------------------------------------------ B30 clause 1
    print("\n" + "=" * 120)
    print("B30 clause 1 — OBSERVED VALUE SETS, printed BEFORE any column is used")
    print("=" * 120)
    print("%-14s %-12s %-34s %-22s %10s"
          % ("column", "scheme", "substantive values", "non-response present", "non-null"))
    schemes = {}
    for c in CLAIM_A_BLOCK + CLAIM_B_COLS + ["internet_use"]:
        uniq, subst, nr = value_set(df[c])
        sch, aff = detect_scheme(df[c])
        schemes[c] = (sch, aff)
        print("%-14s %-12s %-34s %-22s %10d"
              % (c, sch, str(subst)[:34], str(nr) if nr else "-",
                 int(pd.to_numeric(df[c], errors="coerce").notna().sum())))

    print("\nB30 clause 3 — micro.py's BINARY_OUTCOMES declaration checked against observed values "
          "(evidence, not authority):")
    for c in BINARY_OUTCOMES:
        if c in df.columns:
            sch, _ = detect_scheme(df[c])
            _, subst, _ = value_set(df[c])
            flag = "" if sch == "binary01" else "  <== DECLARED 0/1, OBSERVED %s %s" % (sch, subst)
            print("   %-22s %-12s%s" % (c, sch, flag))

    iu_scheme, iu_aff = schemes["internet_use"]
    if iu_aff is None:
        raise SystemExit("internet_use is not two-valued (%s) — the registered recoding cannot be "
                         "derived; experiment halts rather than assuming a scheme." % iu_scheme)
    internet = pd.to_numeric(df["internet_use"], errors="coerce").eq(iu_aff)
    print("\ninternet_use scheme detected as %s; affirmative value = %s; respondents coded "
          "affirmative = %d (%.1f%% of the file, UNWEIGHTED — not a population statistic)"
          % (iu_scheme, iu_aff, int(internet.sum()), 100 * internet.mean()))

    # ------------------------------------------------------------------ CLAIM A
    print("\n" + "=" * 120)
    print("CLAIM A — is the `con30*` asked set the `internet_use==1` set? "
          "(bar: median per-economy Jaccard >= %.2f on >= %d of 8 items)" % (J_BAR, CLAIM_A_MIN_ITEMS))
    print("=" * 120)
    print("%-10s %7s %9s %9s %9s %9s   %s"
          % ("item", "n_econ", "med J", "med J_w", "p10 J", "min J", "verdict vs bar"))
    a_rows, a_pass, a_tabs = [], 0, {}
    for c in CLAIM_A_BLOCK:
        tab = jaccard_by_economy(df, asked_mask(df, c), internet)
        a_tabs[c] = tab
        s = summarise(tab)
        hit = pd.notna(s["med_j"]) and s["med_j"] >= J_BAR
        a_pass += int(hit)
        a_rows.append(dict(item=c, **s, hit=hit))
        print("%-10s %7d %9s %9s %9s %9s   %s"
              % (c, s["n_econ"],
                 "%.4f" % s["med_j"] if pd.notna(s["med_j"]) else "--",
                 "%.4f" % s["med_jw"] if pd.notna(s["med_jw"]) else "--",
                 "%.4f" % s["p10_j"] if pd.notna(s["p10_j"]) else "--",
                 "%.4f" % s["min_j"] if pd.notna(s["min_j"]) else "--",
                 "PASS" if hit else "FAIL"))

    print("\nB30 clause 2 — per-cell COMPUTED drop reasons for Claim A (never inferred from the "
          "list of gates in force):")
    drop = pd.concat([t.assign(item=c) for c, t in a_tabs.items()])
    drop = drop[(drop["n_union"] < MIN_UNION) | drop["j"].isna()]
    if drop.empty:
        print("   no economy-item cell dropped: every cell cleared |A u B| >= %d" % MIN_UNION)
    else:
        for reason, grp in drop.groupby("reason"):
            print("   %-58s %4d cells, %d economies"
                  % (reason or "(none recorded)", len(grp), grp["economy"].nunique()))

    print("\nCLAIM A RESULT: %d of 8 items clear median J >= %.2f (bar: >= %d) -> %s"
          % (a_pass, J_BAR, CLAIM_A_MIN_ITEMS, "PASS" if a_pass >= CLAIM_A_MIN_ITEMS else "FAIL"))
    worst = min([r for r in a_rows if pd.notna(r["med_j"])],
                key=lambda r: r["med_j"], default=None)
    if worst:
        t = a_tabs[worst["item"]]
        t = t[(t["n_union"] >= MIN_UNION) & t["j"].notna()].sort_values("j").head(5)
        print("   weakest item %s; its five worst economies: %s"
              % (worst["item"], ", ".join("%s %.3f" % (r.economy, r.j) for r in t.itertuples())))

    # ------------------------------------------------------------------ CLAIM B
    print("\n" + "=" * 120)
    print("CLAIM B — identify the base of the six columns whose country twins share ONE implied "
          "base at exactly 84.40pp and match NO named column")
    print("=" * 120)
    print("candidates: every micro column with a detected two-value scheme, its COMPLEMENT, and the "
          "degenerate candidate `all respondents`")
    cand = {}
    skip = {"year", "economy", "economycode", "regionwb", "pop_adult", "wpid_random", "wgt"}
    for c in df.columns:
        if c in skip:
            continue
        sch, aff = detect_scheme(df[c])
        if aff is None:
            continue
        m = pd.to_numeric(df[c], errors="coerce").eq(aff)
        cand[c] = m
        cand["1-" + c] = asked_mask(df, c) & ~m
    cand["ALL"] = pd.Series(True, index=df.index)
    print("candidate pool: %d (%d two-valued columns, their complements, plus ALL)"
          % (len(cand), (len(cand) - 1) // 2))

    best_rows, winners = [], []
    for c in CLAIM_B_COLS:
        am = asked_mask(df, c)
        scored = []
        for name, bm in cand.items():
            if name == c or name == "1-" + c:
                continue
            s = summarise(jaccard_by_economy(df, am, bm))
            if s["n_econ"] >= MIN_ECON_B:
                scored.append((name, s))
        scored.sort(key=lambda kv: -(kv[1]["med_j"] if pd.notna(kv[1]["med_j"]) else -1))
        print("\n  %-8s asked in %d economies with |A u B| >= %d; top five candidates:"
              % (c, scored[0][1]["n_econ"] if scored else 0, MIN_UNION))
        for name, s in scored[:5]:
            print("     %-26s med J %.4f  (med J_w %.4f, p10 %.4f, min %.4f, %d economies)"
                  % (name, s["med_j"], s["med_jw"], s["p10_j"], s["min_j"], s["n_econ"]))
        if scored:
            winners.append(scored[0][0])
            best_rows.append(dict(col=c, winner=scored[0][0], **scored[0][1]))
        else:
            winners.append(None)
            best_rows.append(dict(col=c, winner=None, n_econ=0, med_j=np.nan, med_jw=np.nan,
                                  min_j=np.nan, p10_j=np.nan))

    tally = pd.Series([w for w in winners if w]).value_counts()
    top = tally.index[0] if len(tally) else None
    n_top = int(tally.iloc[0]) if len(tally) else 0
    clears = [r for r in best_rows if r["winner"] == top and pd.notna(r["med_j"])
              and r["med_j"] >= J_BAR and r["n_econ"] >= MIN_ECON_B]
    b_ok = top is not None and n_top >= CLAIM_B_MIN_COLS and len(clears) >= CLAIM_B_MIN_COLS
    print("\n  per-column winners: %s" % ", ".join("%s->%s" % (r["col"], r["winner"])
                                                    for r in best_rows))
    print("  most frequent winner: %s on %d of %d columns; of those, %d also clear med J >= %.2f"
          % (top, n_top, len(CLAIM_B_COLS), len(clears), J_BAR))
    print("  CLAIM B RESULT (bar: one candidate wins on >= %d of 6 AND clears med J >= %.2f over "
          ">= %d economies) -> %s" % (CLAIM_B_MIN_COLS, J_BAR, MIN_ECON_B,
                                      "PASS" if b_ok else "FAIL"))
    if not b_ok:
        print("  FAILURE BRANCH as registered: the base is NOT identifiable from this file's "
              "columns. Best match named above; the six columns STAY OFF-LIMITS.")

    # ------------------------------------------------------------------ verdict
    a_ok = a_pass >= CLAIM_A_MIN_ITEMS
    print("\n" + "=" * 120)
    print("U39 — REGISTERED VERDICT")
    print("=" * 120)
    print("  CLAIM A (con30* asked of internet users)  predicted PASS -> %s"
          % ("PASS — HIT" if a_ok else "FAIL — MISS"))
    print("  CLAIM B (identify the 84.40pp base)       predicted PASS -> %s"
          % ("PASS — HIT" if b_ok else "FAIL — MISS"))
    print("  ==> %s" % ("KEEP: both claims clear their registered bars."
                        if (a_ok and b_ok) else
                        "DISCARD overall, split reported (U38's precedent for a two-claim audit)."))

    pd.DataFrame(a_rows).to_csv("u39_claim_a.csv", index=False)
    pd.DataFrame(best_rows).to_csv("u39_claim_b.csv", index=False)
    drop.to_csv("u39_drops.csv", index=False)
    print("\n  tables written: u39_claim_a.csv, u39_claim_b.csv, u39_drops.csv")


if __name__ == "__main__":
    main()
