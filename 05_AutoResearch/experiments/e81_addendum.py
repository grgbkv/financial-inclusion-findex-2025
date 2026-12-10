"""E81 ADDENDUM -- post-hoc, UNREGISTERED, earns nothing and moves no status (B26 declared).

Why is `margin` only 0.1026 when 85.6% of the disagreements are a one-sided `mixed-lens`?
The two statistics are not nested the way the registration assumed: `mixed-lens` is an
ABSORBING class, so two subgroups both labelled `mixed-lens` count as AGREEING under
agree_full while their underlying r_w classes may differ completely.
"""
import numpy as np
import pandas as pd

T = pd.read_csv("e81_triples.csv")
out = []
P = out.append

P("=" * 104)
P("E81 ADDENDUM -- post-hoc, unregistered, earns nothing.  Why the margin is small.")
P("=" * 104)
P("")
P(f"   triples {len(T)}   agree_full {T['same_full'].mean():.4f}   "
  f"agree_w {T['same_w'].mean():.4f}   margin {T['same_w'].mean()-T['same_full'].mean():.4f}")
P("")
P("-" * 104)
P("THE TWO STATISTICS ARE NOT NESTED.  The 2x2 of (agree_full, agree_w):")
P("-" * 104)
ct = pd.crosstab(T["same_full"], T["same_w"])
P(f"   {'':<22} {'agree_w FALSE':>15} {'agree_w TRUE':>15}")
for v in [False, True]:
    P(f"   agree_full {str(v):<11} {ct.loc[v].get(False,0):>15} {ct.loc[v].get(True,0):>15}")
gain = int(((~T["same_full"]) & T["same_w"]).sum())
loss = int((T["same_full"] & (~T["same_w"])).sum())
P("")
P(f"   GAINED by dropping the lens requirement : {gain:>4}  ({gain/len(T):.1%} of triples)")
P(f"   LOST   by dropping the lens requirement : {loss:>4}  ({loss/len(T):.1%} of triples)")
P(f"   net = margin x N                        : {gain-loss:>4}")
P("")
P("   The registration assumed the second number was zero.  It is not, and the reason is")
P("   structural: `mixed-lens` is an ABSORBING class.")
P("")
P("-" * 104)
P("HOW MUCH OF agree_full's AGREEMENT IS `mixed-lens` MEETING `mixed-lens`?")
P("-" * 104)
agr = T[T["same_full"]]
bothmix = agr[(agr["k0"] == "mixed-lens") & (agr["k1"] == "mixed-lens")]
P(f"   agreeing triples under agree_full              : {len(agr)}")
P(f"   of which BOTH sides are `mixed-lens`           : {len(bothmix)}  "
  f"({len(bothmix)/len(agr):.1%} of the agreements, {len(bothmix)/len(T):.1%} of all triples)")
dis_w = bothmix[~bothmix["same_w"]]
P(f"   of those, DISAGREEING on the r_w class alone   : {len(dis_w)}  "
  f"({len(dis_w)/max(len(bothmix),1):.1%})")
P("")
P("   So agree_full counts as AGREEMENT a pair of cells that share nothing but the fact that")
P("   their two lenses part company.  That is the whole of the `loss` column above.")
P("")
if len(dis_w):
    P("   the ten largest such cells, by |delta r_w| between the subgroups:")
    P(f"   {'item':<20} {'axis':<12} {'anchor':<14} {'r_w sub0':>9} {'r_w sub1':>9} "
      f"{'k_w sub0':>15} {'k_w sub1':>15}")
    for _, r in dis_w.reindex(dis_w["d_rw"].abs().sort_values(ascending=False).index).head(10).iterrows():
        P(f"   {r['item']:<20} {r['axis']:<12} {r['anchor']:<14} {r['rw0']:>+9.3f} "
          f"{r['rw1']:>+9.3f} {r['kw0']:>15} {r['kw1']:>15}")
P("")
P("-" * 104)
P("THE CEILING THE REGISTRATION DID NOT SEE")
P("-" * 104)
P("   The maximum attainable margin is bounded by the share of triples with a one-sided")
P("   `mixed-lens` MINUS the share of both-mixed triples that split on r_w:")
one_sided = int(((T["k0"] == "mixed-lens") ^ (T["k1"] == "mixed-lens")).sum())
P(f"      one-sided `mixed-lens` triples            : {one_sided} ({one_sided/len(T):.1%})")
P(f"      both-sided `mixed-lens`, splitting on r_w : {len(dis_w)} ({len(dis_w)/len(T):.1%})")
P(f"      difference (a loose upper bound on margin): {(one_sided-len(dis_w))/len(T):.1%}")
P(f"      observed margin                           : {T['same_w'].mean()-T['same_full'].mean():.1%}")
P("")
P("-" * 104)
P("DESCRIPTIVE READING OF E80's OWN BAR, OUT OF SAMPLE.  Earns nothing; no status moves (B26).")
P("-" * 104)
P(f"   E80 registered agree_sub >= 0.60 on {{education, age_cat, laborforce}} and read 0.5685,")
P(f"   with a bootstrap [0.4759, 0.6370] INCLUDING the bar.  The identical statistic on the")
P(f"   complementary three axes {{gender, income, urbanicity}} reads {T['same_full'].mean():.4f}.")
P("   E80's verdict is not disturbed: it was a DISCARD on its own frame and stays one, this")
P("   experiment registered different bars, and B26 was declared in advance.  What the two")
P("   readings together say is that the subpopulation main effect is NOT uniform across the")
P("   six demographic axes -- which neither experiment registered and neither may claim.")
P("")
P("   per-axis agree_full, all six axes now measured (E80's three are quoted from e80_triples.csv):")
try:
    T80 = pd.read_csv("e80_triples.csv")
    for a, s in T80.groupby("axis")["same"].mean().items():
        P(f"      {a:<14} {s:.4f}   (E80)")
except Exception as e:                                        # pragma: no cover
    P(f"      [e80_triples.csv unreadable: {e}]")
for a, s in T.groupby("axis")["same_full"].mean().items():
    P(f"      {a:<14} {s:.4f}   (E81)")

txt = "\n".join(out)
open("e81_addendum.txt", "w").write(txt)
print(txt)
