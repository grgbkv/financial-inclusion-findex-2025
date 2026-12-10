"""U43 -- WHAT ROUTES THE 84.40pp FAMILY?  (micro; agenda item 32.6; pays B17)

Registered 2026-09-18, BEFORE any Jaccard in this file was computed.

CLAIM A (PRIMARY) -- a single VALUE MASK on an earlier question routes the family.
    top candidate by median per-economy Jaccard against A_F reaches
    median J >= 0.95 AND median leak_out <= 0.05 AND median leak_in <= 0.05,
    on >= 30 qualifying economies.
    REGISTERED PREDICTION (B15): PASS, and the router is an EARLY `con` question (con1-con10).
CLAIM B (SECONDARY) -- is the 84.40pp family ONE asked set at all?
    median per-economy pairwise Jaccard among the six members' valid-response masks >= 0.95.
    REGISTERED PREDICTION (B15): FAIL, on DECLARED INFORMED grounds (E78x logged con16 at
    0.697 against 0.853-0.860 for the others).
VERDICT: keep iff CLAIM A clears all three of its bars.
"""
import numpy as np
import pandas as pd

import micro

NONRESP = {7, 8, 9, 97, 98, 99}
# B32: the family is the micro twins of item 29.8's seven country columns, under the FILE's
# own naming -- con12d -> con12, con17a/con17b -> con17, the rest identical.
F = ["con11", "con12", "con14", "con16", "con17", "con18"]
COUNTRY_SEVEN = ["con11", "con12d", "con14", "con16", "con17a", "con17b", "con18"]
MAXVALS = 12          # implementation cap, DECLARED: a router is a categorical filter
NFLOOR, ARMFLOOR = 100, 30

out = []
P = out.append

mi = micro.Micro()
md = mi.df

P("=" * 100)
P("U43 -- what ROUTES the 84.40pp family?  (micro; registered router hunt; pays B17)")
P(f"micro 2024: {len(md):,} respondents, {md['economy'].nunique()} economies, single-wave.")
P(f"country columns carrying the 84.40pp signature (item 29.8): {COUNTRY_SEVEN}")
P(f"FAMILY F, their micro twins under the file's own naming (B32): {F}")
P("=" * 100)

# ---------------------------------------------------------------- B30 clauses 1 & 3 + DIRECTION
P("")
P("-" * 100)
P("B30 -- observed core value set, detected scheme and DERIVED affirmative code, every member of F")
P("-" * 100)
P(f"{'column':<10} {'scheme':>10} {'affirmative':>12} {'core values':<24} {'n_valid':>9} {'rate':>7}")
for c in F:
    s = pd.to_numeric(md[c], errors="coerce")
    core = sorted(v for v in s.dropna().unique() if v not in NONRESP)
    scheme = ("binary01" if core == [0.0, 1.0] else
              "binary12" if core == [1.0, 2.0] else f"multi{len(core)}")
    aff = 1.0 if 1.0 in core else core[0]
    v = s.notna() & ~s.isin(NONRESP)
    P(f"{c:<10} {scheme:>10} {aff:>12.0f} {str([int(x) for x in core]):<24} "
      f"{int(v.sum()):>9} {v.mean():>7.3f}")
P("The affirmative code is DERIVED (value 1 where present), not assumed (B30 direction addendum).")

num = {c: pd.to_numeric(md[c], errors="coerce") for c in md.columns
       if pd.api.types.is_numeric_dtype(md[c]) or md[c].dtype == object}


def valid(c):
    s = num[c]
    return s.notna() & ~s.isin(NONRESP)


V = {c: valid(c) for c in F}
A_any = pd.concat([V[c] for c in F], axis=1).any(axis=1)     # the registered asked set
A_all = pd.concat([V[c] for c in F], axis=1).all(axis=1)     # B33 companion

# ---------------------------------------------------------------- qualifying rule (B32 addendum)
P("")
P("-" * 100)
P("QUALIFYING RULE (B32 addendum: a union gate needs a gate on EACH ARM)")
P(f"   |A_F| >= {NFLOOR} (M2)  AND  every member of F has >= {ARMFLOOR} valid responses")
P("   Drop reasons COMPUTED PER CELL (B30 clause 2), never inferred from the gates in force.")
P("-" * 100)
recs = []
for e, g in md.groupby("economy"):
    idx = g.index
    n_any = int(A_any.loc[idx].sum())
    per = {c: int(V[c].loc[idx].sum()) for c in F}
    reasons = []
    if n_any < NFLOOR:
        reasons.append("|A_F|<100")
    thin = [c for c in F if per[c] < ARMFLOOR]
    if thin:
        reasons.append("arm<30:" + "+".join(thin))
    recs.append({"economy": e, "N_e": len(g), "n_any": n_any,
                 "n_all": int(A_all.loc[idx].sum()), "rate_any": n_any / len(g),
                 **{f"n_{c}": per[c] for c in F},
                 "qualifies": not reasons, "drop_reason": ";".join(reasons) or "-"})
q = pd.DataFrame(recs)
q.to_csv("u43_economies.csv", index=False)
P(f"economies in file: {len(q)}   qualifying: {int(q['qualifies'].sum())}")
for k, v in q[~q["qualifies"]]["drop_reason"].value_counts().items():
    P(f"   dropped, reason `{k}`: {v}")
P("   PER-ARM drop counts (B32 addendum -- NOT interchangeable):")
P(f"      |A_F| < {NFLOOR} in {int((q['n_any'] < NFLOOR).sum())} economies")
for c in F:
    P(f"      {c} arm < {ARMFLOOR} in {int((q['n_' + c] < ARMFLOOR).sum())} economies")
Q = q[q["qualifies"]].copy()
QE = sorted(Q["economy"])
P(f"   qualifying economies carry |A_F| {Q['n_any'].min()}-{Q['n_any'].max()}, "
  f"per-economy rate {Q['rate_any'].min():.3f}-{Q['rate_any'].max():.3f} "
  f"(median {Q['rate_any'].median():.4f})")
P(f"   B33 COMPANION -- `at least one member` vs `all six members`: identical in "
  f"{int((Q['n_any'] == Q['n_all']).sum())} of {len(Q)} economies; median all/any ratio "
  f"{(Q['n_all'] / Q['n_any']).median():.4f}")

IDX = {e: md.index[md["economy"] == e] for e in QE}
WGT = {e: md.loc[IDX[e], "wgt"] for e in QE}


def companions(label, vals, bar, direction):
    """B33: the aggregator is a MEDIAN (rank aggregator) -- magnitude companions beside it."""
    v = pd.Series(vals).dropna()
    ok = (v >= bar) if direction == "ge" else (v <= bar)
    P(f"   {label:<40} median {v.median():>8.4f}  mean {v.mean():>8.4f}  min {v.min():>8.4f}  "
      f"max {v.max():>8.4f}  pass {ok.mean():>6.3f} ({int(ok.sum())}/{len(v)})")
    return float(v.median())


def jac(a, b, w=None):
    if w is None:
        u = (a | b).sum()
        return (a & b).sum() / u if u else np.nan
    u = w[a | b].sum()
    return w[a & b].sum() / u if u else np.nan


# ---------------------------------------------------------------- CLAIM B first (it frames A)
P("")
P("-" * 100)
P("CLAIM B (SECONDARY) -- is the 84.40pp family ONE asked set?  15 pairwise Jaccards among the")
P("   six members' VALID-RESPONSE masks.  Bar: median per-economy pairwise J >= 0.95.")
P("   REGISTERED PREDICTION: FAIL (informed; source declared: e78x_micro_cols.csv).")
P("-" * 100)
pair_med = {}
allpairs = []
for i, a in enumerate(F):
    for b in F[i + 1:]:
        js = [jac(V[a].loc[IDX[e]], V[b].loc[IDX[e]]) for e in QE]
        pair_med[(a, b)] = float(np.nanmedian(js))
        allpairs.extend(js)
P(f"   {'pair':<24} {'median J':>10}")
for (a, b), m in sorted(pair_med.items(), key=lambda kv: -kv[1]):
    P(f"   {a} ~ {b:<12} {m:>10.4f}")
m_b = companions("CLAIM B: all 15 pairs pooled", allpairs, 0.95, "ge")
P(f"   median OF THE 15 PAIR MEDIANS (B33 second aggregator): {np.median(list(pair_med.values())):.4f}")
claim_b = m_b >= 0.95
P(f"   -> CLAIM B {'PASS' if claim_b else 'FAIL'} at {m_b:.4f} vs bar >= 0.95   "
  f"[registered prediction FAIL -> {'HIT' if not claim_b else 'MISSED'}]")
P(f"   per-economy median valid rate by member: " +
  ", ".join(f"{c} {float(np.median([V[c].loc[IDX[e]].mean() for e in QE])):.4f}" for c in F))

# ---------------------------------------------------------------- CANDIDATE POOL
P("")
P("-" * 100)
P("CANDIDATE POOL (CLAIM A) -- registered: every VALUE MASK {col == v} and {col != v}, over every")
P("   observed core value of every micro column EXCEPT the six members of F, plus ALL respondents.")
P(f"   DECLARED IMPLEMENTATION CAP, not in the registration: columns with > {MAXVALS} distinct core")
P("   values are skipped (a router is a categorical filter, not a continuous measure).")
P("-" * 100)
skip_struct = {"economy", "wgt", "wpid_random", "year", "economycode", "regionwb"}
cands, capped = {}, []
for c in md.columns:
    if c in skip_struct or c in F:
        continue
    s = num.get(c)
    if s is None:
        continue
    core = sorted(v for v in s.dropna().unique() if v not in NONRESP)
    if len(core) < 2:
        continue
    if len(core) > MAXVALS:
        capped.append((c, len(core)))
        continue
    v = valid(c)
    for val in core:
        cands[f"{c} == {int(val)}"] = v & (s == val)
        cands[f"{c} != {int(val)}"] = v & (s != val)
cands["ALL respondents"] = pd.Series(True, index=md.index)
P(f"   columns skipped by the cap: {len(capped)} -> " +
  ", ".join(f"{c}({n})" for c, n in capped))
P(f"   {len(cands)} candidate masks built from "
  f"{len(set(k.split(' ')[0] for k in cands if k != 'ALL respondents'))} columns.")

# ---------------------------------------------------------------- CLAIM A
P("")
P("-" * 100)
P("CLAIM A (PRIMARY) -- rank every candidate by median per-economy Jaccard against A_F.")
P("   leak_out = |A_F \\ B| / |A_F|   (asked, but not in the candidate)")
P("   leak_in  = |B \\ A_F| / |B|     (in the candidate, but not asked)")
P("   Bar: median J >= 0.95 AND median leak_out <= 0.05 AND median leak_in <= 0.05.")
P("-" * 100)
A_by_e = {e: A_any.loc[IDX[e]] for e in QE}
scored = []
for nm, mask in cands.items():
    js = []
    for e in QE:
        a, b = A_by_e[e], mask.loc[IDX[e]]
        u = (a | b).sum()
        js.append((a & b).sum() / u if u else np.nan)
    js = [x for x in js if pd.notna(x)]
    if len(js) >= 30:
        scored.append((float(np.median(js)), nm, len(js)))
scored.sort(reverse=True)
P(f"   {len(scored)} candidates scored on >= 30 qualifying economies. TOP TEN:")
P(f"   {'rank':>4} {'candidate':<28} {'median J':>9} {'leak_out':>9} {'leak_in':>9} "
  f"{'J weighted':>11} {'econ':>5}")
top_rows = []
for k, (medj, nm, ne) in enumerate(scored[:10], 1):
    mask = cands[nm]
    lo, li, jw = [], [], []
    for e in QE:
        a, b = A_by_e[e], mask.loc[IDX[e]]
        w = WGT[e]
        lo.append((a & ~b).sum() / a.sum() if a.sum() else np.nan)
        li.append((b & ~a).sum() / b.sum() if b.sum() else np.nan)
        jw.append(jac(a, b, w))
    r = {"rank": k, "candidate": nm, "median_J": medj,
         "leak_out": float(np.nanmedian(lo)), "leak_in": float(np.nanmedian(li)),
         "J_weighted": float(np.nanmedian(jw)), "n_econ": ne}
    top_rows.append(r)
    P(f"   {k:>4} {nm:<28} {medj:>9.4f} {r['leak_out']:>9.4f} {r['leak_in']:>9.4f} "
      f"{r['J_weighted']:>11.4f} {ne:>5}")
T = pd.DataFrame(top_rows)
T.to_csv("u43_candidates.csv", index=False)

best = top_rows[0]
mask = cands[best["candidate"]]
P("")
P(f"   TOP CANDIDATE: `{best['candidate']}`")
jj = [jac(A_by_e[e], mask.loc[IDX[e]]) for e in QE]
jjw = [jac(A_by_e[e], mask.loc[IDX[e]], WGT[e]) for e in QE]
m_a = companions("A: median per-economy Jaccard", jj, 0.95, "ge")
companions("A: weighted twin (M1)", jjw, 0.95, "ge")
lo = [(A_by_e[e] & ~mask.loc[IDX[e]]).sum() / A_by_e[e].sum() for e in QE]
li = [(mask.loc[IDX[e]] & ~A_by_e[e]).sum() / max(mask.loc[IDX[e]].sum(), 1) for e in QE]
m_lo = companions("A: leak_out", lo, 0.05, "le")
m_li = companions("A: leak_in", li, 0.05, "le")
early = best["candidate"].split(" ")[0] in [f"con{i}" for i in range(1, 11)]
claim_a = (m_a >= 0.95) and (m_lo <= 0.05) and (m_li <= 0.05) and best["n_econ"] >= 30
P(f"   -> J {m_a:.4f} vs >= 0.95 {'PASS' if m_a >= 0.95 else 'FAIL'} | "
  f"leak_out {m_lo:.4f} vs <= 0.05 {'PASS' if m_lo <= 0.05 else 'FAIL'} | "
  f"leak_in {m_li:.4f} vs <= 0.05 {'PASS' if m_li <= 0.05 else 'FAIL'}")
P(f"   -> CLAIM A {'PASS' if claim_a else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if claim_a else 'MISSED'}]")
P(f"   -> registered SIDE-PREDICTION: the router is an EARLY `con` question (con1-con10). "
  f"Top candidate sits on `{best['candidate'].split(' ')[0]}` -> {'HIT' if early else 'MISSED'}")

# ---------------------------------------------------------------- CO-ROUTED SIBLINGS
P("")
P("-" * 100)
P("REGISTERED DESCRIPTIVE ROW, EARNS NO STATUS -- the CO-ROUTED SIBLINGS.")
P("   Columns outside F whose VALID-RESPONSE mask matches A_F at median J >= 0.95.")
P("   These are NOT routers: they are questions sharing the same base. The distinction is")
P("   registered so the value-mask pool cannot be read as having missed them.")
P("-" * 100)
sib = []
for c in md.columns:
    if c in skip_struct or c in F or c not in num:
        continue
    v = valid(c)
    js = [jac(A_by_e[e], v.loc[IDX[e]]) for e in QE]
    js = [x for x in js if pd.notna(x)]
    if len(js) >= 30:
        m = float(np.median(js))
        if m >= 0.95:
            sib.append((m, c, float(np.median([v.loc[IDX[e]].mean() for e in QE]))))
sib.sort(reverse=True)
P(f"   {len(sib)} co-routed siblings found:")
for m, c, rate in sib:
    P(f"      {c:<12} median J(valid) {m:.4f}   per-economy median valid rate {rate:.4f}")

# ---------------------------------------------------------------- VERDICT
P("")
P("=" * 100)
P("VERDICT (registered rule: keep iff CLAIM A clears all three of its bars)")
P("=" * 100)
P(f"   CLAIM A  `{best['candidate']}`  J {m_a:.4f} / leak_out {m_lo:.4f} / leak_in {m_li:.4f}  "
  f"on {best['n_econ']} economies   {'PASS' if claim_a else 'FAIL'}")
P(f"   CLAIM B  family-is-one-set  median pairwise J {m_b:.4f} vs >= 0.95   "
  f"{'PASS' if claim_b else 'FAIL'}  (cannot carry a keep alone)")
P(f"   => {'KEEP' if claim_a else 'DISCARD'}")
P("   B22: every statistic above is a WITHIN-COUNTRY routing statement -- a property of the")
P("        questionnaire inside each economy -- and none of it is a cross-economy association.")
P("   B35: this IS the respondent-level set test that an arithmetic denominator claim requires.")

txt = "\n".join(out)
open("u43_run.txt", "w").write(txt)
print(txt)
