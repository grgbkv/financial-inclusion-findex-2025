"""U46 -- WHAT ROUTES THE `fin48`/`fin49` DIGITAL-RISK BATTERY, AND IS IT ONE INSTRUMENT?

Registered 2026-09-22 in RESEARCH_LOG.md, BEFORE any Jaccard in this file was computed.

Subject parent NONE -- no experiment has ruled on what routes this battery.  U41's own verdict
records that "no candidate filter column is named anywhere in micro_experiment_u41.py and no set
test is run".  Design ancestors U43 and U44 (the value-mask ranking instrument), declared as METHOD.
B3 position 1 of a new chain.  Pays B17.  B2 THIN CELL: `fin49` is 2 of 6 columns touched -- the
thinnest micro family in the file.

CLAIM A (PRIMARY)   matched = share of the 12 targets whose TOP candidate clears median per-economy
                    J >= 0.95 AND leak_out <= 0.05 AND leak_in <= 0.05.  BAR >= 0.80.  PREDICTED PASS.
CLAIM B (SECONDARY) the 12 columns share ONE asked set: median over all 66 pairs of the pair's
                    median per-economy Jaccard.  BAR >= 0.95.  PREDICTED PASS.  (U42 precedent:
                    identical POOLED counts do not establish identical respondent sets.)
COMPANION           the identified router's relation to the `con1` fork, and the composition of the
                    top candidate's mask against its complement WITHIN economy (B28/B29).

Failure branches registered in advance: A fails / B passes -> a NEGATIVE identification result, and
the 2026-09-19 search-space obligation requires printing the space searched.  B fails -> the battery
is not one instrument and U41's pooled 0-12 affirmative count spanned heterogeneous asked sets.

B22: respondent-level SET IDENTITY within an economy.  Not a cross-economy association.
B35: this IS the set test, discharged affirmatively.  B14/B16/B20-path: not engaged.
M3 NOT APPLICABLE and the reason is structural -- U26x established that no fin48/fin49 column has a
country-file twin of any name.
"""
import itertools

import numpy as np
import pandas as pd

import micro

NONRESP = {7, 8, 9, 97, 98, 99}
MAXVALS = 12
ARMFLOOR, ECONFLOOR, NECON = 30, 100, 30
BAR_MATCH = 0.80
J_BAR, LEAK_BAR = 0.95, 0.05
PAIR_BAR = 0.95

out = []
P = out.append

mi = micro.Micro()
md = mi.df.reset_index(drop=True)
N = len(md)
TARGETS = [f"fin48{x}" for x in "abcdef"] + [f"fin49{x}" for x in "abcdef"]
TARGETS = [c for c in TARGETS if c in md.columns]

P("=" * 108)
P("U46 -- WHAT ROUTES THE `fin48`/`fin49` DIGITAL-RISK BATTERY, AND IS IT ONE INSTRUMENT?")
P(f"micro 2024: {N:,} respondents, {md['economy'].nunique()} economies, single wave.")
P(f"TARGETS: the {len(TARGETS)} battery columns -> {', '.join(TARGETS)}")
P("REGISTERED IN ADVANCE: CLAIM A matched >= 0.80 (PREDICTED PASS); CLAIM B pair median J >= 0.95")
P("   (PREDICTED PASS).  U43's bars, unchanged: J >= 0.95, leak_out <= 0.05, leak_in <= 0.05.")
P("=" * 108)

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


# ---------------------------------------------------------------- B30 clause 1
P("")
P("-" * 108)
P("B30 clause 1 -- the OBSERVED value set of every target, COMPUTED not assumed, before any mask")
P("-" * 108)
P(f"   {'target':<10} {'observed values':<34} {'non-null':>10} {'valid':>10} {'economies w/ any':>17}")
for t in TARGETS:
    s = num[t]
    vals = sorted(set(v for v in np.unique(s[~np.isnan(s)])))
    nn = int((~np.isnan(s)).sum())
    va = int(valid_mask(t).sum())
    ec = md.loc[valid_mask(t), "economy"].nunique()
    P(f"   {t:<10} {str([int(v) for v in vals]):<34} {nn:>10,} {va:>10,} {ec:>17}")
P("")
P(f"   B30 addendum (DIRECTION): the residual/non-response codes removed are {sorted(NONRESP)},")
P("   the standing file-wide set.  A 'valid response' is any observed value outside it.  The")
P("   ASKED SET of a target is its valid-response mask; that is the object identified below.")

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
P("-" * 108)
P("CANDIDATE POOL -- U43/U44's instrument, unchanged, with ONE registered addition")
P("-" * 108)
skip_struct = {"economy", "wgt", "wpid_random", "year", "economycode", "regionwb"}
BATTERY = set(TARGETS)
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
P(f"   columns skipped by the declared {MAXVALS}-value cap: {len(capped)} -> " +
  ", ".join(f"{c}({n})" for c, n in capped))
P(f"   {NC} candidate masks from {len(set(cand_src)) - 1} columns, plus `ALL respondents`.")
P("   REGISTERED EXCLUSIONS: a column is never a candidate for its own asked set, AND no")
P("   `fin48`/`fin49` column may be a candidate for another battery column's asked set -- they")
P("   are co-routed siblings and would identify each other trivially without naming a router.")
P(f"   battery columns present in the pool as candidate SOURCES: "
  f"{len([c for c in set(cand_src) if c in BATTERY])} (excluded per target below, not from the pool)")

# ---------------------------------------------------------------- scoring
P("")
P("-" * 108)
P("SCORING -- median per-economy Jaccard of every candidate against every target's asked set.")
P(f"   Economy enters if >= {ECONFLOOR} respondents AND >= {ARMFLOOR} valid responses on the target;")
P(f"   a target is scored on >= {NECON} qualifying economies.")
P("-" * 108)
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

QUAL = cntA >= ARMFLOOR
P(f"   qualifying economies per target: median {int(np.median(QUAL.sum(1)))}  "
  f"min {int(QUAL.sum(1).min())}  max {int(QUAL.sum(1).max())}")

rows = []
for ti, t in enumerate(TARGETS):
    q = QUAL[ti]
    if q.sum() < NECON:
        rows.append({"target": t, "n_econ": int(q.sum()), "scored": False, "top": "-",
                     "median_J": np.nan, "leak_out": np.nan, "leak_in": np.nan,
                     "runner_up": "-", "runner_J": np.nan, "matched": False})
        continue
    excl = np.array([(s == t) or (s in BATTERY) for s in cand_src])
    Jt = np.where(excl[:, None], np.nan, J[:, ti, :])[:, q]
    med = np.nanmedian(Jt, axis=1)
    o = np.argsort(-np.nan_to_num(med, nan=-1))
    b = o[0]
    lo = float(np.nanmedian(LO[b, ti, q]))
    li = float(np.nanmedian(LI[b, ti, q]))
    matched = (med[b] >= J_BAR) and (lo <= LEAK_BAR) and (li <= LEAK_BAR)
    rows.append({"target": t, "n_econ": int(q.sum()), "scored": True,
                 "top": cand_names[b], "median_J": float(med[b]),
                 "min_J": float(np.nanmin(Jt[b])), "max_J": float(np.nanmax(Jt[b])),
                 "leak_out": lo, "leak_in": li,
                 "runner_up": cand_names[o[1]], "runner_J": float(med[o[1]]),
                 "third": cand_names[o[2]], "third_J": float(med[o[2]]),
                 "matched": bool(matched)})
R = pd.DataFrame(rows)
R.to_csv("u46_targets.csv", index=False)
S = R[R["scored"]]

# ---------------------------------------------------------------- CLAIM A
P("")
P("=" * 108)
P(f"CLAIM A (PRIMARY) -- matched = share of scored targets whose TOP candidate clears")
P(f"   median J >= {J_BAR} AND leak_out <= {LEAK_BAR} AND leak_in <= {LEAK_BAR}.  BAR >= {BAR_MATCH:.2f}.")
P("=" * 108)
P("")
P(f"   {'target':<10} {'econ':>5} {'top candidate':<24} {'J':>7} {'minJ':>7} {'l_out':>7} "
  f"{'l_in':>7} {'runner-up':<22} {'rJ':>7} {'ok':>4}")
for _, r in R.iterrows():
    if not r["scored"]:
        P(f"   {r['target']:<10} {r['n_econ']:>5} {'UNSCORED (below the 30-economy floor)':<24}")
        continue
    P(f"   {r['target']:<10} {r['n_econ']:>5} {r['top']:<24} {r['median_J']:>7.4f} "
      f"{r['min_J']:>7.4f} {r['leak_out']:>7.4f} {r['leak_in']:>7.4f} {r['runner_up']:<22} "
      f"{r['runner_J']:>7.4f} {'YES' if r['matched'] else 'no':>4}")
matched = float(S["matched"].mean()) if len(S) else np.nan
P("")
P(f"   matched = {matched:.4f}  ({int(S['matched'].sum())} of {len(S)} scored targets)"
  f"   BAR >= {BAR_MATCH:.2f}  -> {'PASS' if matched >= BAR_MATCH else 'FAIL'}")
P(f"   B23 depth: {len(S)} of {len(R)} targets scored (of which 0 multi-window -- single wave)")
P("")
P("   B33 -- the aggregator is a SHARE over targets; magnitude companions beside it:")
P(f"      top-candidate median J   : median {S['median_J'].median():.4f}  mean {S['median_J'].mean():.4f}"
  f"  min {S['median_J'].min():.4f}  max {S['median_J'].max():.4f}")
P(f"      top-candidate leak_out   : median {S['leak_out'].median():.4f}  max {S['leak_out'].max():.4f}")
P(f"      top-candidate leak_in    : median {S['leak_in'].median():.4f}  max {S['leak_in'].max():.4f}")
P(f"      margin over the runner-up: median {(S['median_J'] - S['runner_J']).median():.4f}  "
  f"min {(S['median_J'] - S['runner_J']).min():.4f}")
P("")
P("   distinct top candidates across the scored targets:")
for k, v in S["top"].value_counts().items():
    P(f"      {k:<30} {v} target(s)")

# ---------------------------------------------------------------- CLAIM B
P("")
P("=" * 108)
P(f"CLAIM B (SECONDARY) -- do the {len(TARGETS)} columns share ONE asked set?  Median over all")
P(f"   {len(TARGETS) * (len(TARGETS) - 1) // 2} pairs of the pair's median per-economy Jaccard.  BAR >= {PAIR_BAR}.")
P("   The U42 precedent: identical POOLED counts do not establish identical respondent sets.")
P("=" * 108)
pairs = []
for i, j in itertools.combinations(range(nT), 2):
    q = QUAL[i] & QUAL[j]
    if q.sum() < NECON:
        pairs.append({"a": TARGETS[i], "b": TARGETS[j], "n_econ": int(q.sum()),
                      "median_J": np.nan})
        continue
    ai, aj = Amat[i].astype(bool), Amat[j].astype(bool)
    vals = []
    for k, e in enumerate(BIG):
        if not q[k]:
            continue
        idx = ECON_IDX[e]
        x, y = ai[idx], aj[idx]
        u = (x | y).sum()
        if u:
            vals.append((x & y).sum() / u)
    pairs.append({"a": TARGETS[i], "b": TARGETS[j], "n_econ": int(q.sum()),
                  "median_J": float(np.median(vals)) if vals else np.nan})
PR = pd.DataFrame(pairs)
PR.to_csv("u46_pairs.csv", index=False)
pv = PR["median_J"].dropna()
P("")
P(f"   pairs scored {len(pv)} of {len(PR)}")
P(f"   MEDIAN pair J = {pv.median():.4f}   BAR >= {PAIR_BAR}  -> "
  f"{'PASS' if pv.median() >= PAIR_BAR else 'FAIL'}")
P(f"   B33 companions: mean {pv.mean():.4f}   MIN {pv.min():.4f}   max {pv.max():.4f}   "
  f"pairs below {PAIR_BAR}: {int((pv < PAIR_BAR).sum())} of {len(pv)}")
P("")
P("   the five lowest pairs:")
for _, r in PR.dropna(subset=["median_J"]).nsmallest(5, "median_J").iterrows():
    P(f"      {r['a']:<10} x {r['b']:<10} J {r['median_J']:.4f}  on {int(r['n_econ'])} economies")
P("   pooled unweighted valid counts, for the contrast with the set result:")
P("      " + "  ".join(f"{t} {int(valid_mask(t).sum()):,}" for t in TARGETS))

# ---------------------------------------------------------------- COMPANION
P("")
P("=" * 108)
P("COMPANION (registered, carries NO bar) -- the battery's relation to the `con1` FORK, and the")
P("   composition of the top candidate's mask against its complement WITHIN economy")
P("=" * 108)
union_asked = np.zeros(N, dtype=bool)
for t in TARGETS:
    union_asked |= valid_mask(t)
P(f"   union of the 12 asked sets: {int(union_asked.sum()):,} respondents in "
  f"{md.loc[union_asked, 'economy'].nunique()} economies")
if "con1" in num:
    c1 = num["con1"]
    fork_nn = ~np.isnan(c1)
    armA = fork_nn & (c1 == 1)
    armB = fork_nn & (c1 != 1)
    for lbl, m in (("arm A {con1 == 1}", armA), ("arm B {con1 != 1}", armB)):
        inter_ = (union_asked & m).sum()
        uni = (union_asked | m).sum()
        P(f"   J(battery asked set, {lbl:<20}) = {inter_ / uni:.4f}   "
          f"leak_out {(union_asked & ~m).sum() / union_asked.sum():.4f}   "
          f"leak_in {(m & ~union_asked).sum() / m.sum():.4f}")
    P("   (a pooled reading; the per-economy medians are what the bars use and the battery is")
    P("   fielded in far fewer economies than `con1`, so a low J here is expected and is NOT a")
    P("   finding -- it is printed to show the battery is not contained in either arm.)")

top = S["top"].value_counts().index[0] if len(S) else None
if top and top != "ALL respondents":
    bi = cand_names.index(top)
    mask = C[bi]
    P("")
    P(f"   composition INSIDE the modal top candidate `{top}` against its complement,")
    P("   within economy, weighted (M1), on economies clearing M2 = 100 in BOTH arms:")
    P(f"   {'characteristic':<18} {'mean d_e (pp)':>14} {'median':>9} {'economies':>10} "
      f"{'same-sign share':>16}")
    for ch in ["account", "anydigpayment", "internet_use", "saved", "female"]:
        if ch not in num:
            continue
        v = pd.to_numeric(md[ch], errors="coerce").to_numpy()
        ds, pos = [], 0
        for e in BIG:
            idx = ECON_IDX[e]
            mi_, mo = mask[idx], ~mask[idx]
            vi, vo = v[idx], v[idx]
            w = md["wgt"].to_numpy()[idx]
            ai_ = mi_ & ~np.isnan(vi)
            ao = mo & ~np.isnan(vo)
            if ai_.sum() < 100 or ao.sum() < 100:
                continue
            ri = np.average(vi[ai_], weights=w[ai_]) * 100
            ro = np.average(vo[ao], weights=w[ao]) * 100
            ds.append(ri - ro)
            pos += int((ri - ro) < 0)
        if ds:
            P(f"   {ch:<18} {np.mean(ds):>+14.2f} {np.median(ds):>+9.2f} {len(ds):>10} "
              f"{pos / len(ds):>16.4f}")
        else:
            P(f"   {ch:<18} {'B29: NOT COMPUTABLE -- 0 economies clear M2 in both arms':>60}")

# ---------------------------------------------------------------- VERDICT
P("")
P("=" * 108)
P("VERDICT against the registered rule")
P("=" * 108)
A_pass = matched >= BAR_MATCH
B_pass = pv.median() >= PAIR_BAR
P(f"   CLAIM A  matched {matched:.4f}  bar >= {BAR_MATCH:.2f}  -> {'PASS' if A_pass else 'FAIL'}"
  f"   (registered PREDICTION: PASS -> {'HIT' if A_pass else 'MISSED'})")
P(f"   CLAIM B  pair median J {pv.median():.4f}  bar >= {PAIR_BAR}  -> "
  f"{'PASS' if B_pass else 'FAIL'}   (registered PREDICTION: PASS -> "
  f"{'HIT' if B_pass else 'MISSED'})")
P("")
if not A_pass:
    P("   REGISTERED FAILURE BRANCH (A fails): a NEGATIVE identification result.  The 2026-09-19")
    P("   search-space obligation requires the SPACE SEARCHED to be printed:")
    P(f"      candidate masks       : {NC:,}")
    P(f"      source columns        : {len(set(cand_src)) - 1}")
    P(f"      form of a candidate   : {{col == v}} / {{col != v}} over every observed core value,")
    P(f"                              plus `ALL respondents`; columns with > {MAXVALS} core values skipped")
    P(f"      columns skipped by cap: {len(capped)}")
    P(f"      best candidate found  : {S.loc[S['median_J'].idxmax(), 'top']} at median J "
      f"{S['median_J'].max():.4f}")
    P("      A negative identification result is a statement about the space searched, never")
    P("      about the file (2026-09-19 obligation).")
if not B_pass:
    P("   REGISTERED FAILURE BRANCH (B fails): the battery is NOT one instrument, and U41's")
    P("   Claim B (a pooled 0-12 affirmative count) spanned heterogeneous asked sets.  That is a")
    P("   CORRECTION owed against U41's WORDING, not against its status (B26).")
if A_pass and B_pass:
    P("   BOTH CLAIMS KEEP: the battery is one instrument with an exactly identified router.")

txt = "\n".join(out)
print(txt)
open("u46_run.txt", "w").write(txt + "\n")
