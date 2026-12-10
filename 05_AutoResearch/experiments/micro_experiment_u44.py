"""U44 -- DOES THE `con` BLOCK HAVE A ROUTING TREE, AND HOW DEEP IS IT?  (item 34.3; pays B17)

Registered 2026-09-20, BEFORE any Jaccard in this file was computed.

U43 identified `{con1 == 1}` exactly as the router of the 84.40pp family and found two deeper
routers post-hoc.  Item 34.3 asks for the same instrument pointed at EVERY remaining `con`
column and REQUIRES THE EXPECTED DEPTH TO BE REGISTERED IN ADVANCE, because a ranking that
returns a different router for every column is evidence of NO TREE AT ALL.

PRIMARY (MATCH) : `matched` = share of scored `con` columns whose TOP candidate reaches
                  median J >= 0.95 AND median leak_out <= 0.05 AND median leak_in <= 0.05.
                  BAR: matched >= 0.80.
PRIMARY (DEPTH) : `n_routers` = number of DISTINCT predicates appearing as a top candidate
                  among the matched columns (`ALL respondents` counts as one).
                  BAR: n_routers <= 5.
REGISTERED PREDICTION (B15): BOTH BARS PASS; the tree is at most 3 levels below the root; and
                  `{con1 == 1}` is the MODAL router.
FAILURE BRANCH (registered, item 34.3's own wording): a large `n_routers` is evidence of NO
                  tree -- the `con` block is independently-filtered questions, not a nested
                  instrument.  That branch is reported AS THE FINDING, not as a null.
VERDICT         : keep iff BOTH primary bars clear.
Frame           : micro 2024, 144,090 respondents, 140 economies.  Per-column: an economy
                  enters if it has >= 100 respondents (M2) and >= 30 valid responses on the
                  target; a column is scored on >= 30 qualifying economies.
B22             : every statistic is a WITHIN-COUNTRY routing statement.  Maps skip logic,
                  never content.  B35: this IS the respondent-level set test.
B14/B16/B20-path: not engaged (single-wave micro, no delta).
Parent          : none.  Design ancestor U43 (declared).
"""
import numpy as np
import pandas as pd

import micro

NONRESP = {7, 8, 9, 97, 98, 99}
MAXVALS = 12                 # declared implementation cap, as in U43
ARMFLOOR, ECONFLOOR, NECON = 30, 100, 30
BAR_MATCH, BAR_ROUTERS = 0.80, 5
J_BAR, LEAK_BAR = 0.95, 0.05
# declared PEEKED calibration rows (B26): U43 ruled on these and NO status is written on them
PEEKED_TARGETS = {"con11", "con12", "con14", "con16", "con17", "con18",
                  "con20", "con21", "con23", "con31a", "con31b", "con31c", "con31d",
                  "con31e", "con31f", "con31g", "con31h"}

out = []
P = out.append

mi = micro.Micro()
md = mi.df.reset_index(drop=True)
N = len(md)
TARGETS = [c for c in md.columns if c.startswith("con")]

P("=" * 104)
P("U44 -- does the `con` block have a ROUTING TREE, and how DEEP is it?  (item 34.3; pays B17)")
P(f"micro 2024: {N:,} respondents, {md['economy'].nunique()} economies, single wave.")
P(f"TARGETS: all {len(TARGETS)} `con` columns in the micro file.")
P("REGISTERED IN ADVANCE: matched >= 0.80, n_routers <= 5, depth <= 3 levels, modal router {con1 == 1}.")
P("=" * 104)

num = {}
for c in md.columns:
    s = pd.to_numeric(md[c], errors="coerce")
    if s.notna().any():
        num[c] = s.to_numpy()


def valid_mask(c):
    s = num[c]
    v = ~np.isnan(s)
    for x in NONRESP:
        v &= (s != x)
    return v


# ---------------------------------------------------------------- economy index
econ = md["economy"].to_numpy()
order = np.argsort(econ, kind="stable")
econ_sorted = econ[order]
uniq, starts = np.unique(econ_sorted, return_index=True)
bounds = list(starts) + [N]
ECON_IDX = {uniq[i]: order[bounds[i]:bounds[i + 1]] for i in range(len(uniq))}
BIG = [e for e in uniq if len(ECON_IDX[e]) >= ECONFLOOR]
P("")
P(f"economies with >= {ECONFLOOR} respondents (M2 floor): {len(BIG)} of {len(uniq)}")

# ---------------------------------------------------------------- candidate pool
P("")
P("-" * 104)
P("CANDIDATE POOL -- U43's instrument, unchanged: every value mask {col == v} and {col != v} over")
P(f"   every observed core value of every micro column, plus `ALL respondents`.  DECLARED cap:")
P(f"   columns with > {MAXVALS} distinct core values are skipped (a router is a categorical filter).")
P("   A column is NEVER a candidate for its own asked set.")
P("-" * 104)
skip_struct = {"economy", "wgt", "wpid_random", "year", "economycode", "regionwb"}
cand_names, cand_masks, cand_src = [], [], []
capped = []
for c in md.columns:
    if c in skip_struct or c not in num:
        continue
    s = num[c]
    core = sorted(set(v for v in np.unique(s[~np.isnan(s)]) if v not in NONRESP))
    if len(core) < 2:
        continue
    if len(core) > MAXVALS:
        capped.append((c, len(core)))
        continue
    v = valid_mask(c)
    for val in core:
        cand_names.append(f"{c} == {int(val)}"); cand_masks.append(v & (s == val)); cand_src.append(c)
        cand_names.append(f"{c} != {int(val)}"); cand_masks.append(v & (s != val)); cand_src.append(c)
cand_names.append("ALL respondents")
cand_masks.append(np.ones(N, dtype=bool))
cand_src.append("__all__")
C = np.vstack(cand_masks)
NC = len(cand_names)
P(f"   columns skipped by the cap: {len(capped)} -> " + ", ".join(f"{c}({n})" for c, n in capped))
P(f"   {NC} candidate masks from {len(set(cand_src)) - 1} columns.")

# ---------------------------------------------------------------- per-economy intersection counts
P("")
P("-" * 104)
P("SCORING -- median per-economy Jaccard of every candidate against every target's valid-response")
P("   mask.  leak_out = |A \\ B| / |A| (asked, not in the candidate); leak_in = |B \\ A| / |B|.")
P("-" * 104)
A = {t: valid_mask(t) for t in TARGETS}
nT = len(TARGETS)
Amat = np.vstack([A[t] for t in TARGETS]).astype(np.float32)

inter = np.zeros((NC, nT, len(BIG)), dtype=np.float32)
cntB = np.zeros((NC, len(BIG)), dtype=np.float32)
cntA = np.zeros((nT, len(BIG)), dtype=np.float32)
for k, e in enumerate(BIG):
    idx = ECON_IDX[e]
    Ce = C[:, idx].astype(np.float32)
    Ae = Amat[:, idx]
    inter[:, :, k] = Ce @ Ae.T
    cntB[:, k] = Ce.sum(1)
    cntA[:, k] = Ae.sum(1)

union = cntB[:, None, :] + cntA[None, :, :] - inter
with np.errstate(invalid="ignore", divide="ignore"):
    J = np.where(union > 0, inter / union, np.nan)
    LO = np.where(cntA[None, :, :] > 0, (cntA[None, :, :] - inter) / cntA[None, :, :], np.nan)
    LI = np.where(cntB[:, None, :] > 0, (cntB[:, None, :] - inter) / cntB[:, None, :], np.nan)

# per-target qualifying economies: >= ARMFLOOR valid responses on the target
QUAL = cntA >= ARMFLOOR
P(f"   qualifying economies per target (>= {ARMFLOOR} valid responses, on the "
  f"{len(BIG)} economies past the {ECONFLOOR}-respondent floor):")
P(f"      median {int(np.median(QUAL.sum(1)))}  min {int(QUAL.sum(1).min())}  max {int(QUAL.sum(1).max())}")

# ---------------------------------------------------------------- per-target ranking
rows = []
for ti, t in enumerate(TARGETS):
    q = QUAL[ti]
    if q.sum() < NECON:
        rows.append({"target": t, "n_econ": int(q.sum()), "scored": False, "top": "-",
                     "median_J": np.nan, "leak_out": np.nan, "leak_in": np.nan,
                     "runner_up": "-", "runner_J": np.nan, "matched": False,
                     "peeked": t in PEEKED_TARGETS})
        continue
    own = np.array([s == t for s in cand_src])          # never its own candidate
    Jt = np.where(own[:, None], np.nan, J[:, ti, :])[:, q]
    med = np.nanmedian(Jt, axis=1)
    o = np.argsort(-np.nan_to_num(med, nan=-1))
    b = o[0]
    lo = float(np.nanmedian(LO[b, ti, q]))
    li = float(np.nanmedian(LI[b, ti, q]))
    matched = (med[b] >= J_BAR) and (lo <= LEAK_BAR) and (li <= LEAK_BAR)
    rows.append({"target": t, "n_econ": int(q.sum()), "scored": True,
                 "top": cand_names[b], "median_J": float(med[b]),
                 "leak_out": lo, "leak_in": li,
                 "runner_up": cand_names[o[1]], "runner_J": float(med[o[1]]),
                 "matched": bool(matched), "peeked": t in PEEKED_TARGETS})
R = pd.DataFrame(rows)
R.to_csv("u44_columns.csv", index=False)

S = R[R["scored"]]
MAIN = S[~S["peeked"]]
PEEK = S[S["peeked"]]
P("")
P(f"   targets: {len(R)}   scored on >= {NECON} qualifying economies: {len(S)}   "
  f"unscored: {len(R) - len(S)}")
P(f"   of the scored, {len(MAIN)} are FRESH and {len(PEEK)} are the DECLARED PEEKED calibration")
P(f"   rows (B26: U43 ruled on these; NO status is written on them and they are excluded from")
P(f"   both primary bars).")
if len(R) > len(S):
    P("   unscored targets and their qualifying-economy counts: " +
      ", ".join(f"{r['target']}({r['n_econ']})" for _, r in R[~R["scored"]].iterrows()))

# ---------------------------------------------------------------- PRIMARY: MATCH
P("")
P("-" * 104)
P(f"PRIMARY BAR 1 -- MATCH.  matched = share of FRESH scored `con` columns whose top candidate")
P(f"   clears median J >= {J_BAR} AND leak_out <= {LEAK_BAR} AND leak_in <= {LEAK_BAR}.  BAR >= {BAR_MATCH:.2f}.")
P("-" * 104)


def companions(label, v, bar=None, direction="ge"):
    """B33: magnitude companions beside the share/count aggregators."""
    v = pd.Series(v).dropna()
    extra = ""
    if bar is not None:
        ok = (v >= bar) if direction == "ge" else (v <= bar)
        extra = f"  pass {ok.mean():>6.3f} ({int(ok.sum())}/{len(v)})"
    P(f"   {label:<42} median {v.median():>8.4f}  mean {v.mean():>8.4f}  "
      f"min {v.min():>8.4f}  max {v.max():>8.4f}{extra}")


matched = float(MAIN["matched"].mean())
companions("top-candidate median J", MAIN["median_J"].values, J_BAR, "ge")
companions("top-candidate leak_out", MAIN["leak_out"].values, LEAK_BAR, "le")
companions("top-candidate leak_in", MAIN["leak_in"].values, LEAK_BAR, "le")
P("")
P(f"   matched = {matched:.4f}  ({int(MAIN['matched'].sum())} of {len(MAIN)})   BAR >= {BAR_MATCH:.2f}")
match_pass = matched >= BAR_MATCH
P(f"   -> MATCH BAR {'PASS' if match_pass else 'FAIL'}  "
  f"[registered prediction PASS -> {'HIT' if match_pass else 'MISSED'}]")

# ---------------------------------------------------------------- PRIMARY: DEPTH
P("")
P("-" * 104)
P(f"PRIMARY BAR 2 -- DEPTH.  n_routers = DISTINCT top-candidate predicates among the matched")
P(f"   columns.  BAR <= {BAR_ROUTERS}.  Registered in advance, as item 34.3 requires.")
P("-" * 104)
MM = MAIN[MAIN["matched"]]
vc = MM["top"].value_counts()
n_routers = int(len(vc))
P(f"   {'router predicate':<28} {'columns routed':>15}   the columns")
for k, v in vc.items():
    cols = ", ".join(sorted(MM[MM["top"] == k]["target"]))
    P(f"   {k:<28} {v:>15}   {cols}")
P("")
P(f"   n_routers = {n_routers}   BAR <= {BAR_ROUTERS}")
depth_pass = n_routers <= BAR_ROUTERS
P(f"   -> DEPTH BAR {'PASS' if depth_pass else 'FAIL'}  "
  f"[registered prediction PASS -> {'HIT' if depth_pass else 'MISSED'}]")
modal = vc.index[0] if len(vc) else "-"
modal_hit = modal == "con1 == 1"
P(f"   -> registered MODAL-ROUTER side-prediction `{{con1 == 1}}`: observed modal router "
  f"`{modal}` -> {'HIT' if modal_hit else 'MISSED'}")

# ---------------------------------------------------------------- THE TREE
P("")
P("-" * 104)
P("THE TREE AS THE RANKING DRAWS IT (descriptive; the depth BAR above is what earns anything)")
P("-" * 104)
P(f"   {'target':<10} {'econ':>5} {'top candidate':<26} {'J':>7} {'l_out':>7} {'l_in':>7} "
  f"{'runner-up':<22} {'J':>7} {'':>3}")
for _, r in S.sort_values(["matched", "median_J"], ascending=[False, False]).iterrows():
    tag = "PEEK" if r["peeked"] else ("ok" if r["matched"] else "--")
    P(f"   {r['target']:<10} {r['n_econ']:>5} {r['top']:<26} {r['median_J']:>7.4f} "
      f"{r['leak_out']:>7.4f} {r['leak_in']:>7.4f} {r['runner_up']:<22} {r['runner_J']:>7.4f} {tag:>4}")

# depth of the tree: how many distinct router LEVELS the matched set implies
P("")
routers = sorted(set(MM["top"]))
router_cols = sorted(set(k.split(" ")[0] for k in routers if k != "ALL respondents"))
P(f"   DISTINCT router COLUMNS among the matched set: {len(router_cols)} -> {router_cols}")
P("   A router that is itself routed by another router is one level deeper; the level structure is")
P("   read off the router columns' own rows above.")

# ---------------------------------------------------------------- NEAR MISSES
P("")
P("-" * 104)
P("B33 COMPANION -- the FRESH columns that did NOT match, with what stopped them")
P("-" * 104)
NM = MAIN[~MAIN["matched"]]
if len(NM):
    P(f"   {'target':<10} {'top candidate':<26} {'J':>7} {'l_out':>7} {'l_in':>7}   failed bar(s)")
    for _, r in NM.sort_values("median_J", ascending=False).iterrows():
        bad = []
        if r["median_J"] < J_BAR:
            bad.append("J")
        if r["leak_out"] > LEAK_BAR:
            bad.append("leak_out")
        if r["leak_in"] > LEAK_BAR:
            bad.append("leak_in")
        P(f"   {r['target']:<10} {r['top']:<26} {r['median_J']:>7.4f} {r['leak_out']:>7.4f} "
          f"{r['leak_in']:>7.4f}   {'+'.join(bad)}")
else:
    P("   none -- every fresh scored column matched.")

# ---------------------------------------------------------------- PEEKED CALIBRATION
P("")
P("-" * 104)
P("DECLARED PEEKED CALIBRATION ROW (B26) -- columns U43 already ruled on.  NO STATUS is written")
P("on them and neither primary bar counts them.  Carried because a known answer is the only way")
P("to tell a working instrument from a flattering one.")
P("-" * 104)
if len(PEEK):
    P(f"   {'target':<10} {'top candidate':<26} {'J':>7} {'l_out':>7} {'l_in':>7}  U43's answer")
    known = {"con11": "{con1 == 1}", "con12": "{con1 == 1}", "con14": "{con1 == 1}",
             "con17": "{con1 == 1}", "con18": "{con1 == 1}", "con16": "{con14 == 1}"}
    for _, r in PEEK.sort_values("median_J", ascending=False).iterrows():
        P(f"   {r['target']:<10} {r['top']:<26} {r['median_J']:>7.4f} {r['leak_out']:>7.4f} "
          f"{r['leak_in']:>7.4f}  {known.get(r['target'], '(co-routed sibling / con31 arm)')}")
    P(f"   reproduction: {int(PEEK['matched'].sum())} of {len(PEEK)} peeked columns match.")

# ---------------------------------------------------------------- VERDICT
P("")
P("=" * 104)
P("VERDICT (registered rule: keep iff BOTH primary bars clear)")
P("=" * 104)
keep = match_pass and depth_pass
P(f"   MATCH  matched   {matched:.4f} vs >= {BAR_MATCH:.2f}   {'PASS' if match_pass else 'FAIL'}")
P(f"   DEPTH  n_routers {n_routers:>6} vs <= {BAR_ROUTERS}      {'PASS' if depth_pass else 'FAIL'}")
P(f"   => {'KEEP' if keep else 'DISCARD'}")
P("")
if not depth_pass:
    P("   REGISTERED FAILURE BRANCH FIRES (item 34.3's own wording): a ranking that returns a")
    P("   different router for nearly every column is evidence of NO TREE.")
P("   B22: every statistic above is a WITHIN-COUNTRY routing statement -- a property of the")
P("        questionnaire inside each economy.  This maps SKIP LOGIC, never content.")
P("   B35: this is the respondent-level SET test; no denominator is recovered by arithmetic.")
P("   M1: set statistics are unweighted counts by construction; the weighted twin of the")
P("        headline identification is reported for the modal router below.")

# ---------------------------------------------------------------- M1 weighted twin
if len(MM):
    P("")
    P("-" * 104)
    P("M1 -- weighted twin of the MODAL router's identification")
    P("-" * 104)
    bidx = cand_names.index(modal)
    bm = C[bidx]
    wg = md["wgt"].to_numpy()
    tw = []
    for t in sorted(MM[MM["top"] == modal]["target"]):
        ti = TARGETS.index(t)
        q = QUAL[ti]
        js = []
        for k, e in enumerate(BIG):
            if not q[k]:
                continue
            idx = ECON_IDX[e]
            a, b2, w = A[t][idx], bm[idx], wg[idx]
            u = w[a | b2].sum()
            js.append(w[a & b2].sum() / u if u else np.nan)
        tw.append((t, float(np.nanmedian(js))))
    for t, v in tw:
        P(f"   {t:<10} weighted median per-economy J {v:.4f}")

txt = "\n".join(out)
open("u44_run.txt", "w").write(txt)
print(txt)
