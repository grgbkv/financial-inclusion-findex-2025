"""E79 POST-HOC ADDENDUM -- labelled post-hoc, EARNS NOTHING, registered as the form of a
later cycle's question.  Run AFTER the registered verdict was written.

The registered primary asked whether |d| = |r_w - r_u| is a property of the ANCHOR and the
answer was no.  These three diagnostics ask what it IS a property of.
"""
import numpy as np
import pandas as pd

ANCHORS = ["account_t_d", "g20_any", "save_any_t_d"]
out = []
P = out.append

G = pd.read_csv("e79_grid.csv")
MAIN = G[~G["peeked"]]
PEEK = G[G["peeked"]]

P("=" * 100)
P("E79 POST-HOC ADDENDUM -- POST-HOC, EARNS NOTHING. Three diagnostics, none registered.")
P("=" * 100)

# ---- 1. variance decomposition of |d|: anchor vs item
P("")
P("-" * 100)
P("(i) IS |d| AN ANCHOR PROPERTY OR AN ITEM PROPERTY?  two-way decomposition of |d| on the")
P("    188-item x 3-anchor main grid (balanced by construction, B34)")
P("-" * 100)
piv = MAIN.pivot(index="item", columns="anchor", values="absd")[ANCHORS]
gm = piv.values.mean()
a_eff = piv.mean(axis=0) - gm
i_eff = piv.mean(axis=1) - gm
ss_tot = ((piv.values - gm) ** 2).sum()
ss_anchor = len(piv) * (a_eff ** 2).sum()
ss_item = 3 * (i_eff ** 2).sum()
ss_res = ss_tot - ss_anchor - ss_item
P(f"   total sum of squares in |d| over {piv.size} cells : {ss_tot:9.3f}")
P(f"   between ANCHORS (3 levels)                       : {ss_anchor:9.3f}  {ss_anchor/ss_tot:6.1%}")
P(f"   between ITEMS   ({len(piv)} levels)                   : {ss_item:9.3f}  {ss_item/ss_tot:6.1%}")
P(f"   residual (item x anchor interaction)             : {ss_res:9.3f}  {ss_res/ss_tot:6.1%}")
P("   READING: the anchor main effect is the SMALLEST of the three terms. The registered primary")
P("   tested the smallest term in the design and it is the term the addendum's first line explains.")

# ---- 2. does |d| travel with the item across anchors?
P("")
P("-" * 100)
P("(ii) DOES |d| TRAVEL WITH THE ITEM?  pairwise correlation of |d| across anchor pairs")
P("-" * 100)
for a, b in [(ANCHORS[0], ANCHORS[1]), (ANCHORS[0], ANCHORS[2]), (ANCHORS[1], ANCHORS[2])]:
    P(f"   r(|d| vs {a:<14}, |d| vs {b:<14}) = {piv[a].corr(piv[b]):+.3f}  (Spearman "
      f"{piv[a].corr(piv[b], method='spearman'):+.3f})")

# ---- 3. the block dependence: the same three anchors, two different item families
P("")
P("-" * 100)
P("(iii) THE BLOCK DEPENDENCE -- the same three anchors read on two disjoint item families.")
P("      The con column is the DECLARED PEEKED family (B26); no status rests on it.")
P("-" * 100)
P(f"   {'anchor':<16} {'non-con mean |d|':>18} {'con mean |d|':>14} {'difference':>12} "
  f"{'non-con mixed':>15} {'con mixed':>11}")
for a in ANCHORS:
    m = MAIN[MAIN["anchor"] == a]
    c = PEEK[PEEK["anchor"] == a]
    P(f"   {a:<16} {m['absd'].mean():>18.4f} {c['absd'].mean():>14.4f} "
      f"{c['absd'].mean()-m['absd'].mean():>+12.4f} "
      f"{(m['klass']=='mixed-lens').mean():>14.1%} {(c['klass']=='mixed-lens').mean():>10.1%}")
P("")
P("   RANK of the three anchors by mean |d|:")
P(f"      non-con family (188 items, FRESH) : "
  f"{' > '.join(MAIN.groupby('anchor')['absd'].mean().sort_values(ascending=False).index)}")
P(f"      con block      ( 96 items, PEEKED): "
  f"{' > '.join(PEEK.groupby('anchor')['absd'].mean().sort_values(ascending=False).index)}")
P("   The two families put the SAME three anchors in DIFFERENT orders, which is the registered")
P("   form of the next cycle's question and is claimed as nothing more.")

txt = "\n".join(out)
open("e79_addendum.txt", "w").write(txt)
print(txt)
