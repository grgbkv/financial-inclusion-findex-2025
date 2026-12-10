"""U42 -- do `con30` and `con31` PARTITION the sample at respondent level?  (pays B17)

Registered 2026-09-17, BEFORE any set relation between the two blocks was computed
(E78x is forbidden from computing one).

CLAIM A (PRIMARY) -- the two arms partition the sample.
    A1 DISJOINTNESS  median per-economy |A30 & A31| / |A30 | A31| <= 0.05
    A2 COVERAGE      median per-economy |A30 | A31| / N_e        >= 0.95
    REGISTERED PREDICTION (B15): BOTH PASS.
CLAIM B -- the routing is CONNECTIVITY.
    B1 (FRESH)       median per-economy J(A31, internet_use != affirmative) >= 0.80
    B2 (REFERENCE, PEEKED, no status)  J(A30, internet_use == affirmative)
    REGISTERED PREDICTION (B15): B1 PASSES.
LEG (B37) -- instrument comparability INSIDE each arm's own asked set.
    median per-economy ratio of the larger to the smaller mean per-respondent
    affirmative count <= 2.00 (E77's bar, reused unchanged).
    REGISTERED PREDICTION (B15): the leg does NOT fire.
VERDICT: keep iff A1 and A2 and B1 all clear AND the leg does not fire.
"""
import numpy as np
import pandas as pd

import micro

NONRESP = {7, 8, 9, 97, 98, 99}
L = list("abcdefgh")
C30 = [f"con30{x}" for x in L]
C31 = [f"con31{x}" for x in L]

out = []
P = out.append

mi = micro.Micro()
md = mi.df

P("=" * 100)
P("U42 -- do con30 and con31 PARTITION the sample at respondent level?  (micro; pays B17)")
P(f"micro 2024: {len(md):,} respondents, {md['economy'].nunique()} economies, single-wave.")
P("=" * 100)

# ---------------------------------------------------------- B30 clauses 1 & 3 + the DIRECTION obligation
P("")
P("-" * 100)
P("B30 -- observed value set, detected scheme and DERIVED affirmative code, every column used")
P("-" * 100)
P(f"{'column':<14} {'scheme':>10} {'affirmative':>12} {'observed core values':<26} {'n_valid':>8}")
AFF = {}
for c in C30 + C31 + ["internet_use"]:
    s = pd.to_numeric(md[c], errors="coerce")
    core = sorted(v for v in s.dropna().unique() if v not in NONRESP)
    scheme = ("binary01" if core == [0.0, 1.0] else
              "binary12" if core == [1.0, 2.0] else f"multi{len(core)}")
    aff = 1.0 if 1.0 in core else core[0]           # DIRECTION obligation: affirmative is 1 under BOTH schemes
    AFF[c] = aff
    valid = s.notna() & ~s.isin(NONRESP)
    P(f"{c:<14} {scheme:>10} {aff:>12.0f} {str(core):<26} {int(valid.sum()):>8}")
P("The affirmative code is DERIVED (value 1 where present), not assumed, and is 1 under both schemes.")

num = {c: pd.to_numeric(md[c], errors="coerce") for c in C30 + C31 + ["internet_use"]}


def valid(c):
    s = num[c]
    return s.notna() & ~s.isin(NONRESP)


asked30 = pd.concat([valid(c) for c in C30], axis=1).any(axis=1)
asked31 = pd.concat([valid(c) for c in C31], axis=1).any(axis=1)
all30 = pd.concat([valid(c) for c in C30], axis=1).all(axis=1)
all31 = pd.concat([valid(c) for c in C31], axis=1).all(axis=1)
inet_v = valid("internet_use")
inet_yes = inet_v & (num["internet_use"] == AFF["internet_use"])
inet_no = inet_v & (num["internet_use"] != AFF["internet_use"])

# ---------------------------------------------------------- qualifying rule (B32 per-arm clause) + B30 cl.2
P("")
P("-" * 100)
P("QUALIFYING RULE (B32's per-arm clause): |A30| >= 30 AND |A31| >= 30 AND |A30 u A31| >= 100 (M2)")
P("Drop reasons are COMPUTED PER CELL (B30 clause 2), never inferred from the gates in force.")
P("-" * 100)
recs = []
for e, g in md.groupby("economy"):
    a30 = asked30.loc[g.index]
    a31 = asked31.loc[g.index]
    n30, n31 = int(a30.sum()), int(a31.sum())
    uni = int((a30 | a31).sum())
    reasons = []
    if n30 < 30:
        reasons.append("A30<30")
    if n31 < 30:
        reasons.append("A31<30")
    if uni < 100:
        reasons.append("union<100")
    recs.append({"economy": e, "N_e": len(g), "n30": n30, "n31": n31,
                 "n_inter": int((a30 & a31).sum()), "n_union": uni,
                 "n30_all8": int(all30.loc[g.index].sum()),
                 "n31_all8": int(all31.loc[g.index].sum()),
                 "qualifies": not reasons, "drop_reason": ";".join(reasons) or "-"})
q = pd.DataFrame(recs)
P(f"economies in file: {len(q)}   qualifying: {int(q['qualifies'].sum())}")
dr = q[~q["qualifies"]]["drop_reason"].value_counts()
for k, v in dr.items():
    P(f"   dropped, reason `{k}`: {v}")
P(f"   per-arm drop counts, NOT interchangeable (B32 addendum): "
  f"A30 arm fails in {int((q['n30'] < 30).sum())} economies, "
  f"A31 arm fails in {int((q['n31'] < 30).sum())}, "
  f"both in {int(((q['n30'] < 30) & (q['n31'] < 30)).sum())}")
Q = q[q["qualifies"]].copy()
P(f"   qualifying economies carry |A30| {Q['n30'].min()}-{Q['n30'].max()} and "
  f"|A31| {Q['n31'].min()}-{Q['n31'].max()}")
P(f"   `at least one letter` vs `all eight letters` (B33 companion): A30 identical in "
  f"{int((Q['n30'] == Q['n30_all8']).sum())} of {len(Q)} economies, A31 in "
  f"{int((Q['n31'] == Q['n31_all8']).sum())} of {len(Q)}")

QE = set(Q["economy"])


def wsum(mask, idx):
    return float(md.loc[idx, "wgt"][mask.loc[idx]].sum())


def companions(label, vals, bar, direction):
    """B33: the aggregator is a MEDIAN (a rank aggregator), so print the magnitude companions."""
    v = pd.Series(vals).dropna()
    ok = (v <= bar) if direction == "le" else (v >= bar)
    P(f"   {label:<34} median {v.median():>8.4f}  mean {v.mean():>8.4f}  "
      f"min {v.min():>8.4f}  max {v.max():>8.4f}  pass-share {ok.mean():>6.3f} "
      f"({int(ok.sum())} of {len(v)})")
    return float(v.median())


# ---------------------------------------------------------- CLAIM A
P("")
P("-" * 100)
P("CLAIM A (PRIMARY) -- do the two arms PARTITION the sample?")
P("   aggregator: MEDIAN across qualifying economies (a RANK aggregator -- B33 companions printed)")
P("-" * 100)
a1, a2, a1w, a2w = [], [], [], []
for e in sorted(QE):
    idx = md.index[md["economy"] == e]
    a30, a31 = asked30.loc[idx], asked31.loc[idx]
    inter, uni = (a30 & a31), (a30 | a31)
    a1.append(inter.sum() / uni.sum() if uni.sum() else np.nan)
    a2.append(uni.sum() / len(idx))
    w = md.loc[idx, "wgt"]
    a1w.append(w[inter].sum() / w[uni].sum() if w[uni].sum() else np.nan)
    a2w.append(w[uni].sum() / w.sum())
P("BAR A1 -- DISJOINTNESS, median |A30 & A31| / |A30 u A31| <= 0.05")
m_a1 = companions("A1 unweighted", a1, 0.05, "le")
companions("A1 weighted twin (M1)", a1w, 0.05, "le")
P(f"   -> {'PASS' if m_a1 <= 0.05 else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if m_a1 <= 0.05 else 'MISSED'}]")
P("")
P("BAR A2 -- COVERAGE, median |A30 u A31| / N_e >= 0.95")
m_a2 = companions("A2 unweighted", a2, 0.95, "ge")
companions("A2 weighted twin (M1)", a2w, 0.95, "ge")
P(f"   -> {'PASS' if m_a2 >= 0.95 else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if m_a2 >= 0.95 else 'MISSED'}]")

# ---------------------------------------------------------- CLAIM B
P("")
P("-" * 100)
P("CLAIM B -- is the routing CONNECTIVITY?  per-economy Jaccard, unweighted, weighted twin beside")
P("-" * 100)


def jac(A, B, idx, w=None):
    a, b = A.loc[idx], B.loc[idx]
    if w is None:
        u = (a | b).sum()
        return (a & b).sum() / u if u else np.nan
    u = w[a | b].sum()
    return w[(a & b)].sum() / u if u else np.nan


b1, b1w, b2, b2w = [], [], [], []
for e in sorted(QE):
    idx = md.index[md["economy"] == e]
    w = md.loc[idx, "wgt"]
    b1.append(jac(asked31, inet_no, idx))
    b1w.append(jac(asked31, inet_no, idx, w))
    b2.append(jac(asked30, inet_yes, idx))
    b2w.append(jac(asked30, inet_yes, idx, w))
P("BAR B1 (FRESH) -- median J(A31, internet_use != affirmative) >= 0.80")
m_b1 = companions("B1 unweighted", b1, 0.80, "ge")
companions("B1 weighted twin (M1)", b1w, 0.80, "ge")
P(f"   -> {'PASS' if m_b1 >= 0.80 else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if m_b1 >= 0.80 else 'MISSED'}]")
P("")
P("ROW B2 -- DECLARED REFERENCE ROW, PEEKED (U39 ruled it). NO STATUS MAY BE WRITTEN ON IT.")
companions("B2 unweighted (reference only)", b2, 0.80, "ge")
companions("B2 weighted twin (reference)", b2w, 0.80, "ge")

# ---------------------------------------------------------- B37 LEG
P("")
P("-" * 100)
P("FALSIFICATION LEG (B37) -- instrument comparability INSIDE each arm's own asked set")
P("   E77 measured 4.19 vs 1.63 selections per respondent using the WHOLE POPULATION as denominator")
P("   (median ratio 2.52 against a bar of 2.00, and the leg FIRED). Here the denominator is the arm.")
P("-" * 100)
aff30 = pd.concat([(num[c] == AFF[c]) & valid(c) for c in C30], axis=1).sum(axis=1)
aff31 = pd.concat([(num[c] == AFF[c]) & valid(c) for c in C31], axis=1).sum(axis=1)
sel30, sel31, ratio, r_w = [], [], [], []
for e in sorted(QE):
    idx = md.index[md["economy"] == e]
    a30, a31 = asked30.loc[idx], asked31.loc[idx]
    w = md.loc[idx, "wgt"]
    s30 = float(aff30.loc[idx][a30].mean())
    s31 = float(aff31.loc[idx][a31].mean())
    s30w = float(np.average(aff30.loc[idx][a30], weights=w[a30])) if a30.sum() else np.nan
    s31w = float(np.average(aff31.loc[idx][a31], weights=w[a31])) if a31.sum() else np.nan
    sel30.append(s30)
    sel31.append(s31)
    ratio.append(max(s30, s31) / min(s30, s31) if min(s30, s31) > 0 else np.inf)
    r_w.append(max(s30w, s31w) / min(s30w, s31w) if min(s30w, s31w) > 0 else np.inf)
P(f"   mean per-respondent affirmative count, con30a-h among A30: median "
  f"{np.median(sel30):.3f}  mean {np.mean(sel30):.3f}  min {min(sel30):.3f}  max {max(sel30):.3f}")
P(f"   mean per-respondent affirmative count, con31a-h among A31: median "
  f"{np.median(sel31):.3f}  mean {np.mean(sel31):.3f}  min {min(sel31):.3f}  max {max(sel31):.3f}")
m_leg = companions("ratio larger/smaller, unweighted", ratio, 2.00, "le")
companions("ratio, weighted twin (M1)", r_w, 2.00, "le")
fired = m_leg > 2.00
P(f"   -> leg {'FIRES' if fired else 'does NOT fire'} at median ratio {m_leg:.3f} against a bar of "
  f"2.00   [registered prediction: does NOT fire -> {'MISSED' if fired else 'HIT'}]")

# ---------------------------------------------------------- failure branch for B1
if m_b1 < 0.80:
    P("")
    P("-" * 100)
    P("REGISTERED FAILURE BRANCH for B1 -- rank EVERY candidate base against A31 (U39's procedure)")
    P("-" * 100)
    cands = {}
    for c in md.columns:
        if c in ("economy", "wgt", "wpid_random", "year"):
            continue
        s = pd.to_numeric(md[c], errors="coerce")
        core = sorted(v for v in s.dropna().unique() if v not in NONRESP)
        if len(core) != 2:
            continue
        a = 1.0 if 1.0 in core else core[0]
        v = s.notna() & ~s.isin(NONRESP)
        cands[c] = v & (s == a)
        cands["NOT " + c] = v & (s != a)
    cands["ALL respondents"] = pd.Series(True, index=md.index)
    scored = []
    for nm, mask in cands.items():
        js = [jac(asked31, mask, md.index[md["economy"] == e]) for e in sorted(QE)]
        js = [x for x in js if pd.notna(x)]
        if len(js) >= 10:
            scored.append((float(np.median(js)), nm, len(js)))
    scored.sort(reverse=True)
    P(f"   {len(scored)} candidates scored on >= 10 qualifying economies. Top five:")
    for med, nm, k in scored[:5]:
        P(f"      {nm:<34} median J {med:.4f}  on {k} economies")

# ---------------------------------------------------------- VERDICT
P("")
P("=" * 100)
P("VERDICT (registered rule: keep iff A1 and A2 and B1 clear AND the leg does not fire)")
P("=" * 100)
P(f"   A1 disjointness  median {m_a1:.4f} vs bar <= 0.05   {'PASS' if m_a1 <= 0.05 else 'FAIL'}")
P(f"   A2 coverage      median {m_a2:.4f} vs bar >= 0.95   {'PASS' if m_a2 >= 0.95 else 'FAIL'}")
P(f"   B1 connectivity  median {m_b1:.4f} vs bar >= 0.80   {'PASS' if m_b1 >= 0.80 else 'FAIL'}")
P(f"   B37 leg          median {m_leg:.4f} vs bar <= 2.00   "
  f"{'FIRES' if fired else 'does not fire'}")
allpass = (m_a1 <= 0.05) and (m_a2 >= 0.95) and (m_b1 >= 0.80) and not fired
P(f"   => {'KEEP' if allpass else 'DISCARD'}")

q.to_csv("u42_economies.csv", index=False)
txt = "\n".join(out)
open("u42_run.txt", "w").write(txt)
print(txt)
