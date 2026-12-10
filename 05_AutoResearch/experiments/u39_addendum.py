"""U39 ADDENDUM — UNREGISTERED DIAGNOSTIC. Earns nothing, carries no verdict, moves no status.

U39's two registered claims both FAILED. This file computes WHY, so the next registration can be
written against the right family. It is run after the verdict and is reported as a diagnostic, in
the form U38's addendum established on 2026-09-10.

Three questions:
  D1  Does the registered qualifying rule (|A u B| >= 100) admit economies that never FIELDED the
      module? If so the registered median mixes two populations and measures the wrong thing.
  D2  Is the asked set CONTAINED in the internet-user set (A subset B), the reverse, or neither?
      Containment one way means the base is `internet users AND something else`; the other way means
      the module reaches non-users; neither means the two sets merely overlap.
  D3  If A is a strict subset of B, which candidate column C makes A = B & C?
"""
import numpy as np
import pandas as pd

from micro import Micro

NONRESPONSE = {7, 8, 9, 97, 98, 99}
MIN_UNION = 100
BLOCK = ["con30%s" % c for c in "abcdefgh"]
CLAIM_B_COLS = ["con11", "con12", "con14", "con16", "con17", "con18"]


def asked(df, col):
    v = pd.to_numeric(df[col], errors="coerce")
    return v.notna() & ~v.isin(NONRESPONSE)


def two_valued(df, col):
    """The AFFIRMATIVE set. B30 clause 1: derived from the observed values, never assumed.

    NOTE FOR THE LOG. The first version of this helper mapped the observed set [0, 1] to
    affirmative = 0 -- it took the FIRST element instead of the affirmative one -- so every
    binary01 candidate came out inverted and its printed label was the complement of what it
    computed. The defect announced itself because D3 then printed `internet_use & 1-internet_use`
    with a non-empty intersection, which is impossible. This is a B30 clause-1 slip inside the
    diagnostic written to honour B30, found the same hour, and it is recorded rather than quietly
    corrected. The AFFIRMATIVE value is 1 under BOTH schemes -- that is what makes binary12 a trap:
    the affirmative code is the same and only the NEGATIVE code moves, so an inverted mapping is
    silent on binary12 and loud on binary01."""
    v = pd.to_numeric(df[col], errors="coerce").dropna()
    s = sorted(set(v.unique().tolist()) - NONRESPONSE)
    if s in ([0, 1], [1, 2]):
        return pd.to_numeric(df[col], errors="coerce").eq(1)
    return None


def main():
    mi = Micro()
    df = mi.df
    internet = pd.to_numeric(df["internet_use"], errors="coerce").eq(1)

    print("=" * 118)
    print("U39 ADDENDUM — UNREGISTERED DIAGNOSTIC (earns nothing, carries no verdict)")
    print("=" * 118)

    # ---------------------------------------------------------------- D1
    print("\nD1 — does the registered qualifying rule admit NON-FIELDING economies?")
    a = asked(df, "con30a")
    per = []
    for e, idx in df.groupby("economy").groups.items():
        ae, be = a.loc[idx], internet.loc[idx]
        per.append(dict(economy=e, n=len(idx), n_a=int(ae.sum()), n_b=int(be.sum()),
                        n_inter=int((ae & be).sum()), n_union=int((ae | be).sum())))
    per = pd.DataFrame(per)
    per["j"] = per["n_inter"] / per["n_union"].replace(0, np.nan)
    fielded = per[per["n_a"] >= MIN_UNION]
    notf = per[per["n_a"] < MIN_UNION]
    print("   economies in the micro file                     : %d" % len(per))
    print("   qualifying under the REGISTERED rule |A u B|>=100: %d"
          % int((per["n_union"] >= MIN_UNION).sum()))
    print("   of those, economies where con30a was NEVER ASKED (|A| < 100): %d"
          % int(((per["n_union"] >= MIN_UNION) & (per["n_a"] < MIN_UNION)).sum()))
    print("   their Jaccard is 0 BY CONSTRUCTION and they are %.1f%% of the registered "
          "denominator" % (100 * ((per["n_union"] >= MIN_UNION) & (per["n_a"] < MIN_UNION)).sum()
                           / max(1, int((per["n_union"] >= MIN_UNION).sum()))))
    print("   non-fielding economies, |A| exactly: %s"
          % sorted(set(notf["n_a"].tolist()))[:10])
    print("\n   MEDIAN JACCARD, the two populations separated:")
    print("      over ALL qualifying economies (the REGISTERED statistic) : %.4f (n=%d)"
          % (per.loc[per["n_union"] >= MIN_UNION, "j"].median(),
             int((per["n_union"] >= MIN_UNION).sum())))
    print("      over FIELDING economies only (|A| >= 100)                : %.4f (n=%d)"
          % (fielded["j"].median(), len(fielded)))
    print("      over fielding economies, p10 %.4f  min %.4f  max %.4f"
          % (fielded["j"].quantile(0.10), fielded["j"].min(), fielded["j"].max()))

    print("\n   the same split for all eight items:")
    print("   %-10s %8s %10s %10s %10s" % ("item", "n_field", "med J all", "med J field", "min J field"))
    rows = []
    for c in BLOCK:
        ac = asked(df, c)
        p = []
        for e, idx in df.groupby("economy").groups.items():
            ae, be = ac.loc[idx], internet.loc[idx]
            u = int((ae | be).sum())
            p.append((e, int(ae.sum()), u, (int((ae & be).sum()) / u) if u else np.nan))
        p = pd.DataFrame(p, columns=["economy", "n_a", "n_union", "j"])
        f = p[p["n_a"] >= MIN_UNION]
        rows.append(dict(item=c, n_field=len(f), med_all=p.loc[p["n_union"] >= MIN_UNION, "j"].median(),
                         med_field=f["j"].median(), min_field=f["j"].min()))
        print("   %-10s %8d %10.4f %10.4f %10.4f"
              % (c, len(f), rows[-1]["med_all"], rows[-1]["med_field"], rows[-1]["min_field"]))

    # ---------------------------------------------------------------- D2
    print("\nD2 — DIRECTION of containment, fielding economies only")
    print("   %-10s %14s %14s   %s" % ("item", "|A\\B|/|A|", "|B\\A|/|B|", "reading"))
    for c in BLOCK:
        ac = asked(df, c)
        r1, r2 = [], []
        for e, idx in df.groupby("economy").groups.items():
            ae, be = ac.loc[idx], internet.loc[idx]
            if ae.sum() < MIN_UNION:
                continue
            r1.append(float((ae & ~be).sum()) / float(ae.sum()))
            r2.append(float((be & ~ae).sum()) / float(be.sum()) if be.sum() else np.nan)
        m1, m2 = np.nanmedian(r1), np.nanmedian(r2)
        read = ("A subset B (the module is asked only of internet users, but not of all of them)"
                if m1 < 0.02 and m2 > 0.05 else
                "A = B" if m1 < 0.02 and m2 < 0.05 else
                "B subset A" if m2 < 0.02 else "neither: the sets merely overlap")
        print("   %-10s %14.4f %14.4f   %s" % (c, m1, m2, read))

    # ---------------------------------------------------------------- D3
    print("\nD3 — if A is a strict subset of B, which candidate C makes A = B & C?")
    cands = {}
    skip = {"year", "economy", "economycode", "regionwb", "pop_adult", "wpid_random", "wgt"}
    for c in df.columns:
        if c in skip:
            continue
        m = two_valued(df, c)
        if m is None:
            continue
        cands[c] = m
        cands["1-" + c] = asked(df, c) & ~m
    print("   candidate pool %d; target A = con30a asked set, restricted to fielding economies"
          % len(cands))
    ac = asked(df, "con30a")
    fl = set(fielded["economy"])
    sub = df["economy"].isin(fl)
    scores = []
    for name, cm in cands.items():
        if name.startswith("con30"):
            continue
        bm = internet & cm
        js = []
        for e, idx in df[sub].groupby("economy").groups.items():
            ae, be = ac.loc[idx], bm.loc[idx]
            u = int((ae | be).sum())
            if u >= MIN_UNION:
                js.append(int((ae & be).sum()) / u)
        if len(js) >= 10:
            scores.append((name, float(np.median(js)), len(js)))
    scores.sort(key=lambda t: -t[1])
    print("   top ten `internet_use & C` candidates:")
    for name, j, n in scores[:10]:
        print("      internet_use & %-24s med J %.4f  (%d fielding economies)" % (name, j, n))

    print("\n   and the same search WITHOUT the internet conjunct, for comparison:")
    scores2 = []
    for name, cm in cands.items():
        if name.startswith("con30"):
            continue
        js = []
        for e, idx in df[sub].groupby("economy").groups.items():
            ae, be = ac.loc[idx], cm.loc[idx]
            u = int((ae | be).sum())
            if u >= MIN_UNION:
                js.append(int((ae & be).sum()) / u)
        if len(js) >= 10:
            scores2.append((name, float(np.median(js)), len(js)))
    scores2.sort(key=lambda t: -t[1])
    for name, j, n in scores2[:6]:
        print("      %-38s med J %.4f  (%d fielding economies)" % (name, j, n))

    # ---------------------------------------------------------------- D4
    # ---------------------------------------------------------------- D5
    print("\nD5 — RECONCILIATION with E72x: the micro asked-set share against the country "
          "`internet` column")
    c = pd.read_csv("../01_Data/GlobalFindexDatabase2025.csv", low_memory=False)
    c = c[(c["year"] == 2024) & (c["group"] == "all")]
    c = c[c["regionwb24_hi"].notna()].set_index("countrynewwb")
    name_map = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
    recs = []
    for e, idx in df.groupby("economy").groups.items():
        ae = ac.loc[idx]
        if ae.sum() < MIN_UNION:
            continue
        w = pd.to_numeric(df.loc[idx, "wgt"], errors="coerce").fillna(0.0)
        if w.sum() <= 0:
            continue
        key = name_map.get(e, e)
        row = c.loc[key] if key in c.index else None
        recs.append(dict(economy=e,
                         asked_share_w=100 * w[ae].sum() / w.sum(),
                         internet_micro_w=100 * w[internet.loc[idx]].sum() / w.sum(),
                         internet_country=100 * row["internet"] if row is not None
                         and pd.notna(row["internet"]) else np.nan,
                         dev=(row is not None and row["incomegroupwb24"] != "High income")))
    recs = pd.DataFrame(recs)
    recs["d_asked_vs_country"] = recs["asked_share_w"] - recs["internet_country"]
    recs["d_micro_vs_country"] = recs["internet_micro_w"] - recs["internet_country"]
    for tag, sub in [("ALL fielding economies", recs),
                     ("developing only", recs[recs["dev"] == True])]:
        s2 = sub.dropna(subset=["d_asked_vs_country"])
        print("   %-24s n=%3d | median(asked_share - country internet) %+7.3f pp  "
              "p90|dev| %6.3f  max|dev| %7.3f"
              % (tag, len(s2), s2["d_asked_vs_country"].median(),
                 s2["d_asked_vs_country"].abs().quantile(0.90),
                 s2["d_asked_vs_country"].abs().max()))
        print("   %-24s     median(micro internet_use - country internet) %+7.3f pp  (M3 control)"
              % ("", s2["d_micro_vs_country"].median()))
    print("   reading: E72x's implied base is an AGGREGATE SHARE. If the asked-set share matches the "
          "country `internet` column to a fraction of a pp while the respondent-level SET does not, "
          "then the arithmetic identification is of a NUMBER and not of a SET, which is the "
          "distinction U39 was registered to draw.")
    worst = recs.dropna(subset=["d_asked_vs_country"]).reindex(
        recs["d_asked_vs_country"].abs().sort_values(ascending=False).index).head(6)
    print("   six largest |asked - country internet| gaps:")
    for r in worst.itertuples():
        print("      %-24s asked %6.2f  country internet %6.2f  d %+7.2f  (micro internet_use %6.2f)"
              % (r.economy, r.asked_share_w, r.internet_country, r.d_asked_vs_country,
                 r.internet_micro_w))

    print("\nD4 — the Claim B block: are those six columns asked of ONE set, and is `con16` really "
          "`con14`?")
    base_sets = {}
    for c in CLAIM_B_COLS:
        base_sets[c] = asked(df, c)
    print("   %-8s %10s   pairwise med J against the other five" % ("col", "n_field_ec"))
    for c in CLAIM_B_COLS:
        out = []
        nf = 0
        for c2 in CLAIM_B_COLS:
            if c2 == c:
                continue
            js = []
            for e, idx in df.groupby("economy").groups.items():
                a1, a2 = base_sets[c].loc[idx], base_sets[c2].loc[idx]
                if a1.sum() < MIN_UNION:
                    continue
                u = int((a1 | a2).sum())
                if u >= MIN_UNION:
                    js.append(int((a1 & a2).sum()) / u)
            nf = max(nf, len(js))
            out.append("%s %.4f" % (c2, np.median(js) if js else np.nan))
        print("   %-8s %10d   %s" % (c, nf, "  ".join(out)))


if __name__ == "__main__":
    main()
