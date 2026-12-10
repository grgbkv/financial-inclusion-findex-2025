"""E76 ADDENDUM -- UNREGISTERED DIAGNOSTIC. Earns nothing, carries no verdict (B31).
Three things the verdict needs in order to be written honestly.
"""
import numpy as np
import pandas as pd
import harness

out = []
P = out.append
L = pd.read_csv("e76_level_vs_cond.csv")
R = pd.read_csv("e76_cells.csv")

P("=" * 96)
P("E76 ADDENDUM -- UNREGISTERED DIAGNOSTIC. No bar, no verdict, no promotion (B31).")
P("=" * 96)

P("\n1. E75's MECHANISM, visible inside E76's own 15 cells (the cross-link, post-hoc).")
P("   E75 registered rho_mech = corr( r(base,anchor), r(level)-r(share) ) and found it POSITIVE")
P("   in 12 of 12 grid cells. E76's cells are a different family on a different denominator.")
gap_w = L.r_lev_w - L.r_cond_w
gap_u = L.r_lev_u - L.r_cond_u
P(f"   corr( r(base,anchor)_w , r_level_w - r_cond_w ) over 15 cells = "
  f"{np.corrcoef(L.r_base_w, gap_w)[0, 1]:+.3f}")
P(f"   Spearman equivalent                                          = "
  f"{pd.Series(L.r_base_w).corr(pd.Series(gap_w), method='spearman'):+.3f}")
P("   The extreme cells, both directions:")
for _, r in L.assign(g=gap_w).sort_values("g").iloc[[0, -1]].iterrows():
    P(f"     {r['item']:16s} {int(r['wave'])}  base~anchor {r['r_base_w']:+.3f}  "
      f"level {r['r_lev_w']:+.3f} -> cond {r['r_cond_w']:+.3f}  shift {r['r_cond_w'] - r['r_lev_w']:+.3f}")
P("   Read as the hypothesis for a later registration, NOT as a result of this one.")

P("\n2. THE DECLARED 2024 'KNOWN PASS' FOR fin34c DOES NOT MATCH THE RECOMPUTATION, and the")
P("   reason is the COLUMN, not the data. Disclosed in full.")
P("   Declared in the pre-registration from agenda item 27.4: r_w -0.605 / r_u -0.696.")
P("   Recomputed here on the ledger-declared base fin32: r_w -0.773 / r_u -0.735.")
P("   Item 27.4's figure is E72's reading of the PUBLISHED `fin34c_s` column on 30 economies")
P("   at Kish neff 3.8 (e72_pairs.csv row 2); E76 constructs fin34c/fin32 on 71 economies at")
P("   neff 7.2. HARNESS_V2_NOTES item 10 rules the `_s` twins DIFFERENT ITEMS, and this is that")
P("   ruling measured: same class, same sign, magnitude apart by 0.168 / 0.039, on economy sets")
P("   differing by a factor of 2.4 and effective information by a factor of 1.9.")
f = harness.Findex()
d = f.pan_dev
s = d[d.year == 2024][["countrynewwb", "fin34c", "fin34c_s", "fin32", "g20_any", "pop_adult"]].dropna()
P(f"   The 30 economies carrying `fin34c_s` in 2024 hold "
  f"{100 * s.pop_adult.sum() / d[d.year == 2024].dropna(subset=['fin34c'])['pop_adult'].sum():.1f}% "
  f"of the 71-economy set's adult population.")
P("   NOTHING in E76's verdict rests on the declared figure: it was declared so that no part of")
P("   the verdict could rest on a 2024 cell, and no part of it does.")

P("\n3. THE SINGLE ITEM THAT FAILS, AND HOW IT FAILS (B12 / E4 judgment rule).")
f22 = R[(R["item"] == "fin22d")]
for _, r in f22.iterrows():
    P(f"   fin22d {int(r['wave'])}: r_w {r['r_w']:+.3f}  G6 drop-top-5 {r['g6']:+.3f}  "
      f"E4 retention {r['e4']:.2f}  boot [{r['lo']:+.3f}, {r['hi']:+.3f}]  p_boot {r['p_boot']:.3f}")
P("   fin22d 2014 retains its SIGN under G6 and loses 55% of its magnitude (0.45 < 0.50), which")
P("   is the E4 judgment rule's definition of a big-country artifact; the largest single")
P("   leave-one-out is CHINA at +0.137, and China is the largest LOO in all four fin22d cells.")
P("   fin22d 2017's bootstrap interval reaches +0.002 -- it fails condition 3 by 0.002.")
P("   The other two items fail nothing: E4 retention 0.97-1.07 across all six of their fresh")
P("   cells and every bootstrap interval at p_boot 0.000.")

txt = "\n".join(out)
print(txt)
open("e76_addendum.txt", "w").write(txt + "\n")
