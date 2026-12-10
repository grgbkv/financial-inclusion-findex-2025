"""E75 ADDENDUM -- UNREGISTERED DIAGNOSTIC. Earns nothing, carries no verdict (B31).
Why SECONDARY 1 changes sign between the thin early cells and the thick 2024 cell.
"""
import numpy as np
import pandas as pd

out = []
P = out.append
t = pd.read_csv("e75_pairs.csv")

P("=" * 96)
P("E75 ADDENDUM -- UNREGISTERED DIAGNOSTIC. No bar, no verdict, no promotion (B31).")
P("=" * 96)

P("\n1. THE GRID'S WAVE DIMENSION IS A NESTED-SUBSET COMPARISON, not a repeated measurement of")
P("   one family. Measured rather than assumed:")
g = t[t.anchor == "g20_any"]
S = {y: set(g[g.wave == y].pair) for y in [2014, 2017, 2021, 2024]}
for y in [2014, 2017, 2021]:
    lost = sorted(S[y] - S[2024])
    P(f"   {y}: {len(S[y]):2d} eligible pairs, {len(S[y] & S[2024]):2d} of them still eligible in "
      f"2024 (lost: {', '.join(lost) if lost else 'none'})")
P(f"   2024: {len(S[2024])} eligible pairs -- {len(S[2024] - S[2021])} of them report in NO earlier wave.")
AL = {y: set(g[(g.wave == y) & (g.r_lev_w >= 0.30)].pair) for y in [2017, 2021, 2024]}
con = sorted(p for p in AL[2024] if p.startswith("con"))
P(f"   SECONDARY 1's aligned subsets: 2017 {len(AL[2017])}, 2021 {len(AL[2021])}, 2024 {len(AL[2024])};")
P(f"   {len(con)} of 2024's {len(AL[2024])} are `con*` consumer-protection columns, which report in NO")
P(f"   earlier wave. All {len(AL[2017] & AL[2024])} of 2017's aligned pairs are still aligned in 2024.")

P("\n2. THE DECISIVE SPLIT: 2024's SECONDARY-1 mean, restricted to the pairs the earlier waves")
P("   could contain, against the pairs 2024 ADDS.")
y24 = g[(g.wave == 2024) & (g.r_lev_w >= 0.30)]
shared = y24[y24.pair.isin(AL[2017])]
added = y24[~y24.pair.isin(AL[2021])]
for nm, sub in [("all 39 aligned pairs", y24),
                ("the 6 also aligned in 2017", shared),
                ("the pairs 2024 ADDS", added),
                ("of those, the con* block", y24[y24.pair.str.startswith("con")])]:
    if not len(sub):
        continue
    P(f"   {nm:34s} n={len(sub):2d}  mean d_r_w {sub.d_r_w.mean():+.3f}  "
      f"median {sub.d_r_w.median():+.3f}  min {sub.d_r_w.min():+.3f}  "
      f"share <= -0.10 {float((sub.d_r_w <= -0.10).mean()):.2f}")
P("   2017's own reading of those same 6 pairs: mean d_r_w "
  f"{g[(g.wave == 2017) & (g.pair.isin(AL[2017]))].d_r_w.mean():+.3f}; "
  f"2021's: {g[(g.wave == 2021) & (g.pair.isin(AL[2017]))].d_r_w.mean():+.3f}")
P("   Read as the hypothesis for a later registration, NOT as a result of this one.")

P("\n3. B29 -- CELLS WHERE SECONDARY 1 IS NOT COMPUTABLE ON A LENS, named with their counts.")
for (a, y), s in t.groupby(["anchor", "wave"]):
    nw, nu = int((s.r_lev_w >= 0.30).sum()), int((s.r_lev_u >= 0.30).sum())
    if nu == 0 or nw == 0:
        P(f"   {a}@{y}: aligned pairs weighted {nw}, unweighted {nu} -- SECONDARY 1 is "
          f"B29-UNENFORCEABLE on the {'unweighted' if nu == 0 else 'weighted'} lens and is NAMED, "
          f"not passed and not counted as a plain failure.")
P("   Every other fresh cell has 3-31 aligned pairs on both lenses.")

txt = "\n".join(out)
print(txt)
open("e75_addendum.txt", "w").write(txt + "\n")
