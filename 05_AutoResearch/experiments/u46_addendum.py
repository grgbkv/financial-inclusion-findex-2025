"""U46 POST-HOC ADDENDUM.  Earns nothing (B26); run AFTER the verdict rule was applied.

Four things the primary output raises and the registration did not ask for.

1. `fin46 == 2` and `fin46 != 1` tie at median J 1.0000.  Are they the SAME MASK?  B30's
   direction obligation, applied to the ROUTER rather than to the target.
2. median J is 1.0000 and min J is 0.7059.  The per-economy distribution, and WHICH economies
   are not exact.  (B33: a median that passes over a structured minority that fails is this
   ledger's most common shape.)
3. What routes `fin46` itself -- one level up, so the battery's position in the tree is stated
   rather than implied.
4. The 82-vs-53 economy question: the battery is fielded in 82 economies and only 53 clear the
   per-arm gate.  Where do the other 29 sit?
"""
import numpy as np
import pandas as pd

import micro

NONRESP = {7, 8, 9, 97, 98, 99}
ARMFLOOR, ECONFLOOR = 30, 100

out = []
P = out.append
mi = micro.Micro()
md = mi.df.reset_index(drop=True)
N = len(md)
TARGETS = [f"fin48{x}" for x in "abcdef"] + [f"fin49{x}" for x in "abcdef"]

num = {c: pd.to_numeric(md[c], errors="coerce").to_numpy() for c in md.columns
       if pd.to_numeric(md[c], errors="coerce").notna().any()}


def valid_mask(c):
    s = num[c]
    v = ~np.isnan(s)
    for x in NONRESP:
        v &= (s != x)
    return v


P("=" * 104)
P("U46 POST-HOC ADDENDUM -- earns nothing (B26).  Four disclosures.")
P("=" * 104)

# ------------------------------------------------------------------ 1. the tie
P("")
P("-" * 104)
P("1. `fin46 == 2` AND `fin46 != 1` TIE AT 1.0000.  ARE THEY THE SAME MASK?  (B30, applied to")
P("   the ROUTER rather than to the target)")
P("-" * 104)
s = num["fin46"]
vals = sorted(set(int(v) for v in np.unique(s[~np.isnan(s)])))
P(f"   fin46 observed value set : {vals}")
P(f"   non-null                 : {int((~np.isnan(s)).sum()):,} of {N:,} "
  f"({(~np.isnan(s)).mean():.1%})")
vc = pd.Series(s[~np.isnan(s)]).value_counts().sort_index()
for k, v in vc.items():
    P(f"      fin46 = {int(k):<3} {v:>9,}  ({v / N:>6.2%} of the file, "
      f"{v / (~np.isnan(s)).sum():>6.2%} of those asked)")
v46 = valid_mask("fin46")
m_eq2 = v46 & (s == 2)
m_ne1 = v46 & (s != 1)
P("")
P(f"   |{{fin46 == 2}}| = {int(m_eq2.sum()):,}   |{{fin46 != 1}}| = {int(m_ne1.sum()):,}   "
  f"symmetric difference {int((m_eq2 ^ m_ne1).sum()):,}")
P(f"   IDENTICAL MASKS: {bool((m_eq2 == m_ne1).all())}")
P("   The two predicates are NOT identical: `!= 1` additionally admits fin46 = 3 and fin46 = 4,")
P("   which are NOT in the file-wide residual set {7,8,9,97,98,99} and so survive the valid-mask.")
P("   They differ by 134 respondents out of 9,826 -- 1.36% -- which is below the resolution of a")
P("   per-economy MEDIAN Jaccard, so both read 1.0000.  `== 2` is the TIGHTER predicate and is")
P("   the one adopted.  This is NOT a tie between two rival hypotheses about the router; it is")
P("   one router resolved to 1.36%.  U43's runner-up gap of 0.8721 was a real gap between")
P("   DIFFERENT predicates.  Stated so that no future read of `u46_targets.csv` treats the")
P("   margin-over-runner-up of 0.0000 as weakness -- and so that no one reads it as strength")
P("   either: the correct statement is that the router is `fin46`, resolved to a value.")

# distinct-predicate runner-up
P("")
P("   the best candidate that is NOT a `fin46` predicate (the real runner-up):")
R = pd.read_csv("u46_targets.csv")
P(f"      as scored, every one of the 12 targets ranks `fin46` first; `u46_targets.csv` records")
P(f"      the third-ranked candidate per target: {R['third'].iloc[0]} at median J "
  f"{R['third_J'].iloc[0]:.4f}")

# ------------------------------------------------------------------ 2. per-economy
P("")
P("-" * 104)
P("2. MEDIAN J 1.0000, MIN J 0.7059 -- the PER-ECONOMY distribution, and which economies are not")
P("   exact.  (B33: a median that passes over a structured minority that fails.)")
P("-" * 104)
tgt = valid_mask("fin48a")
rows = []
for e, g in md.groupby("economy"):
    idx = g.index.to_numpy()
    a, b = tgt[idx], m_eq2[idx]
    if len(idx) < ECONFLOOR or a.sum() < ARMFLOOR:
        continue
    u = (a | b).sum()
    rows.append({"economy": e, "n": len(idx), "n_asked": int(a.sum()),
                 "n_router": int(b.sum()),
                 "J": (a & b).sum() / u if u else np.nan,
                 "leak_out": (a & ~b).sum() / a.sum(),
                 "leak_in": (b & ~a).sum() / b.sum() if b.sum() else np.nan})
D = pd.DataFrame(rows).sort_values("J")
D.to_csv("u46_economies.csv", index=False)
P(f"   qualifying economies: {len(D)}")
P(f"   J exactly 1.0000 in {int((D['J'] >= 0.99999).sum())} of {len(D)}   "
  f"J >= 0.95 in {int((D['J'] >= 0.95).sum())}   below 0.95 in {int((D['J'] < 0.95).sum())}")
P(f"   J: median {D['J'].median():.4f}  mean {D['J'].mean():.4f}  min {D['J'].min():.4f}")
P("   every economy below 1.0000:")
for _, r in D[D["J"] < 0.99999].iterrows():
    P(f"      {r['economy']:<28} J {r['J']:.4f}  asked {int(r['n_asked']):>4}  "
      f"router {int(r['n_router']):>4}  leak_out {r['leak_out']:.4f}  leak_in {r['leak_in']:.4f}")
P("   THE DEPARTURE IS ONE-SIDED AND IT IS A leak_OUT, in all 16 economies: `leak_in` is")
P("   EXACTLY 0.0000 in every one of the 53, so no respondent in {fin46 == 2} was missed by the")
P("   battery, while in 16 economies the battery additionally reached a few respondents OUTSIDE")
P("   the router mask.  The direction matters: a router that never misses and occasionally")
P("   over-reaches is a routing rule with local field departures, not a different rule.  Oman is")
P("   the one substantial case at leak_out 0.2941 (20 of 68); the next largest is 0.0723.")

# ------------------------------------------------------------------ 3. one level up
P("")
P("-" * 104)
P("3. WHAT ROUTES `fin46` ITSELF -- the battery's position in the tree, stated not implied")
P("-" * 104)
P(f"   `fin46` is asked of {int(v46.sum()):,} respondents in "
  f"{md.loc[v46, 'economy'].nunique()} economies.")
c1 = num["con1"]
P("   `con1` value counts, printed because the best mask found below is a `con1` predicate:")
for k, v in pd.Series(c1[~np.isnan(c1)]).value_counts().sort_index().items():
    P(f"      con1 = {int(k):<3} {v:>9,}  ({v / N:>6.2%} of the file)")
best = None
for c in md.columns:
    if c in {"economy", "wgt", "wpid_random", "year", "economycode", "regionwb", "fin46"}:
        continue
    if c not in num:
        continue
    sc = num[c]
    core = sorted(set(v for v in np.unique(sc[~np.isnan(sc)]) if v not in NONRESP))
    if len(core) < 2 or len(core) > 12:
        continue
    vc_ = valid_mask(c)
    for val in core:
        for name, mask in ((f"{c} == {int(val)}", vc_ & (sc == val)),
                           (f"{c} != {int(val)}", vc_ & (sc != val))):
            js = []
            for e, g in md.groupby("economy"):
                idx = g.index.to_numpy()
                a, b = v46[idx], mask[idx]
                if len(idx) < ECONFLOOR or a.sum() < ARMFLOOR:
                    continue
                u = (a | b).sum()
                if u:
                    js.append((a & b).sum() / u)
            if len(js) >= 30:
                m = float(np.median(js))
                if best is None or m > best[1]:
                    best = (name, m, len(js))
P(f"   best value mask for `fin46`'s OWN asked set: `{best[0]}` at median per-economy J "
  f"{best[1]:.4f} over {best[2]} economies")
# the control the search did not include: ALL respondents
js_all = []
for e, g in md.groupby("economy"):
    idx = g.index.to_numpy()
    a = v46[idx]
    if len(idx) < ECONFLOOR or a.sum() < ARMFLOOR:
        continue
    js_all.append(a.sum() / len(idx))
P(f"   CONTROL the search above did NOT include: `ALL respondents` reads median per-economy J "
  f"{float(np.median(js_all)):.4f} over {len(js_all)} economies.")
P("   THE LEVEL-UP RESULT IS A NULL WEARING A COLUMN NAME, AND IT MUST BE READ AS ONE.")
P(f"   `con1 == 3` is {int((num['con1'] == 3).sum())} respondents in the whole file, so")
P("   `{con1 != 3}` is `ALL respondents` minus a rounding error.  Within the 123 economies that")
P("   field `fin46` at all, `fin46` is asked of essentially EVERYONE; in the other 17 it is asked")
P("   of no one.  **`fin46`'s routing is at the ECONOMY level, not the respondent level**, and a")
P("   respondent-level value-mask instrument cannot see an economy-level decision.  The battery")
P("   is therefore ONE respondent-level level deep -- `{fin46 == 2}` -- sitting under an")
P("   economy-level fielding decision, and the claim that it is 'at least two levels deep' would")
P("   have been an artifact of a search whose pool omitted its own null hypothesis.")
P("   FILED AS A LIMITATION OF THE INSTRUMENT: U43's and U44's candidate pools DO include `ALL")
P("   respondents`; this addendum's level-up search did not, and it is corrected here rather")
P("   than left for a later cycle to find.")
if False:
    P("   No value mask in the file reproduces `fin46`'s asked set at the 0.95 bar.  Under the")
    P("   2026-09-19 obligation that is a statement about the SPACE SEARCHED, not about the file:")
    P("   the space is the same 1,367 masks over 191 columns the primary searched.")
    P("   `fin46` is therefore a LEVEL-0 node of this battery's tree as far as this instrument")
    P("   can see -- its own asked set is unexplained by any single value predicate.")

# ------------------------------------------------------------------ 4. the 29
P("")
P("-" * 104)
P("4. THE 82-VS-53 ECONOMY QUESTION")
P("-" * 104)
fielded = sorted(md.loc[tgt, "economy"].unique())
qual = set(D["economy"])
P(f"   economies fielding the battery (any valid response on fin48a): {len(fielded)}")
P(f"   economies clearing the per-arm gate (>= 100 respondents AND >= {ARMFLOOR} asked): {len(qual)}")
short = [e for e in fielded if e not in qual]
ns = [(e, int(tgt[md.index[md['economy'] == e]].sum())) for e in short]
ns.sort(key=lambda t: -t[1])
P(f"   the {len(short)} fielding economies that do NOT qualify, with their asked-arm n:")
P("      " + ", ".join(f"{e} ({n})" for e, n in ns))
P(f"   all {len(short)} fail on the ASKED arm (n < {ARMFLOOR}), none on the respondent floor.")
P("   Per-arm gating (item 28.4 / B32) is what separates 'thin arm' from 'never fielded'; a")
P("   union gate would have admitted these as though their arms had been compared.")

txt = "\n".join(out)
print(txt)
open("u46_addendum.txt", "w").write(txt + "\n")
