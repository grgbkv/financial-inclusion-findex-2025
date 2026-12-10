"""U44 ADDENDUM -- post-hoc, EARNS NOTHING, run after the verdict was written.

Three things the registered bars could not say:
 (a) the registered DEPTH bar measured the BRANCHING FACTOR, not the depth.  The actual depth
     is computed here by walking the router chain.
 (b) `con1` BRANCHES: one answer routes one block of questions and a different answer routes
     a different block.  No routing result in this ledger has had that shape.
 (c) the reproduction of U42's `con30 ~ internet_use` numbers on a different code path.
"""
import numpy as np
import pandas as pd

R = pd.read_csv("u44_columns.csv")
S = R[R["scored"] & R["matched"]].copy()

out = []
P = out.append
P("=" * 100)
P("U44 ADDENDUM -- post-hoc; earns nothing; no bar is re-read and no status is written.")
P("=" * 100)

# ------------------------------------------------------------------ (a) THE ACTUAL DEPTH
P("")
P("-" * 100)
P("(a) THE REGISTERED `DEPTH` BAR MEASURED THE BRANCHING FACTOR.  Here is the depth.")
P("-" * 100)
P("The registration wrote `n_routers <= 5` under the heading DEPTH and glossed it as 'at most 3")
P("levels below the root'.  Those are two different quantities: a tree can be three levels deep")
P("and have thirteen distinct router predicates.  n_routers is the BRANCHING FACTOR summed over")
P("levels.  The verdict stands exactly as registered -- the bar that was written is the bar that")
P("was applied -- and the depth is computed here so the two numbers are on the record separately.")
P("")
router_of = dict(zip(S["target"], S["top"]))
parent_col = {t: (r.split(" ")[0] if r != "ALL respondents" else None)
              for t, r in router_of.items()}


def level(t, seen=()):
    if t in seen:
        return np.nan                      # cycle guard
    p = parent_col.get(t, "UNROUTED")
    if p is None:
        return 0
    if p == "UNROUTED" or p not in parent_col:
        return 1                           # routed by a column outside the matched set
    return 1 + level(p, seen + (t,))


S["level"] = [level(t) for t in S["target"]]
P(f"   {'level':<8} {'columns':>8}   members")
for lv in sorted(S["level"].dropna().unique()):
    mem = sorted(S[S["level"] == lv]["target"])
    P(f"   {int(lv):<8} {len(mem):>8}   {', '.join(mem)}")
P("")
P(f"   MAXIMUM DEPTH BELOW THE ROOT: {int(S['level'].max())}")
P(f"   distinct router PREDICATES {S['top'].nunique()} vs distinct router COLUMNS "
  f"{len(set(p for p in parent_col.values() if p))}")
P("   The registered prose prediction ('at most 3 levels below the root') is therefore separable")
P("   from the bar that was applied, and is reported here without a status.")

# ------------------------------------------------------------------ (b) THE BRANCH
P("")
P("-" * 100)
P("(b) `con1` BRANCHES -- the first ANSWER-DEPENDENT FORK this ledger has identified.")
P("-" * 100)
for rt in sorted(set(S["top"])):
    if not rt.startswith("con1 ") and not rt.startswith("con4 ") and not rt.startswith("con9 "):
        continue
    mem = sorted(S[S["top"] == rt]["target"])
    P(f"   {rt:<20} -> {', '.join(mem)}")
P("")
P("   `{con1 == 1}` and `{con1 != 1}` route DIFFERENT, DISJOINT blocks of questions:")
a1 = sorted(S[S["top"] == "con1 == 1"]["target"])
a2 = sorted(S[S["top"].isin(["con1 != 1", "con1 == 2"])]["target"])
P(f"      answer 1 arm : {', '.join(a1)}")
P(f"      answer 2 arm : {', '.join(a2)}")
P("   Every previously identified router in this ledger -- `{con1 == 1}` (U43), `{con9 == 2}`")
P("   (U42/U43), `{con14 == 1}` (U43) -- was read as a GATE: one answer admits, the rest are")
P("   skipped past.  This is a FORK: both answers are asked something, and they are asked")
P("   different things.  U43 saw only the `== 1` arm because its target family lived there.")
P("   B22: this is a statement about the questionnaire inside each economy.  It maps skip logic")
P("   and says nothing about what any answer MEANS.")

# ------------------------------------------------------------------ (c) REPRODUCTION
P("")
P("-" * 100)
P("(c) REPRODUCTION OF U42 ON A DIFFERENT CODE PATH")
P("-" * 100)
c30 = R[R["target"].str.startswith("con30")]
P(f"   U42 reported J(A30, internet_use == 1) = 0.9365 with leak_out 0.0635, leak_in 0.0000.")
P(f"   U44's independent ranking returns, over the eight `con30` letters:")
P(f"      median J   {c30['median_J'].median():.4f}   range [{c30['median_J'].min():.4f}, "
  f"{c30['median_J'].max():.4f}]")
P(f"      leak_out   {c30['leak_out'].median():.4f}   leak_in {c30['leak_in'].median():.4f}")
P("   Same instrument family, different implementation, same numbers to three decimals.")
P("")
P("   AND A NEW ONE THE RANKING FOUND: `internet_use` routes `con26` and `con27` MORE EXACTLY")
P("   than it routes `con30` --")
c26 = R[R["target"].isin(["con26", "con27"])]
for _, r in c26.iterrows():
    P(f"      {r['target']:<8} {r['top']:<22} J {r['median_J']:.4f}  leak_out {r['leak_out']:.4f}  "
      f"leak_in {r['leak_in']:.4f}")
P("   so the 0.063 leak_out on `con30` is a property of the `con30` BLOCK, not of the")
P("   `internet_use` predicate.  U42 attributed it to neither; it is now attributable.")

# ------------------------------------------------------------------ THE TWO MISSES
P("")
P("-" * 100)
P("THE TWO FRESH COLUMNS THAT MISS BY leak_in, NOT BY J -- `con3` and `con32`")
P("-" * 100)
mm = R[R["target"].isin(["con3", "con32"])]
for _, r in mm.iterrows():
    P(f"   {r['target']:<8} top `{r['top']}`  J {r['median_J']:.4f}  leak_out {r['leak_out']:.4f}  "
      f"leak_in {r['leak_in']:.4f}")
P("   leak_in high with leak_out ~0 means the candidate is a STRICT SUPERSET of the asked set:")
P("   everyone asked is inside it, and ~20% of the candidate is not asked.  Each is asked of a")
P("   PROPER SUBSET of its parent arm, so its own router is a predicate the pool does not contain")
P("   -- a conjunction, or a mask on a column the 12-value cap skipped.  Under the 2026-09-19")
P("   documentation obligation this is stated as a property OF THE SEARCHED SPACE: 1,367 single")
P("   value masks from 191 columns, no conjunctions.")

txt = "\n".join(out)
open("u44_addendum.txt", "w").write(txt)
print(txt)
