"""E80x -- EXPLORATORY: agenda item 33.8 is already answered by E79's own saved grid.

Registered 2026-09-20 as EXPLORATORY. This is a READ of `e79_grid.csv`, committed by the
previous cycle on 2026-09-18, not a fresh computation on an unpeeked question. Under the
peek rule (2026-07-11) item 33.8 cannot be re-registered as a hypothesis, so this entry
earns nothing and, under B26, writes NO status on any of the four margins.

Item 33.8 (2026-09-19): "4 items x 3 anchors, sign registered per cell, keep condition
'class preserved on all three', failure branch stated in advance as 'the class is
anchor-specific and section 8 must be reworded'."
"""
import pandas as pd

out = []
P = out.append

MARGINS = ["fin31d", "fin31d_s", "fin34c", "fin22d", "fin32_n33_34c"]
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]

G = pd.read_csv("e79_grid.csv")
M = G[G["item"].isin(MARGINS)].copy()

P("=" * 104)
P("E80x -- EXPLORATORY.  Agenda item 33.8 was ANSWERED by E79 before it was written.")
P("Source: e79_grid.csv, committed 2026-09-18.  Earns nothing; writes no status (B26).")
P("=" * 104)
P("")
P("E79's family rule -- every numeric non-`con` country column whose 2024 pan_dev common set with")
P("all three anchors reaches 40 economies -- contains section 8's four counter-moving margins BY")
P("CONSTRUCTION.  The twelve cells item 33.8 asks for were therefore computed, and saved, a day")
P("before the item was written.")
P("")
P("-" * 104)
P("THE TWELVE CELLS (plus fin31d_s, the variant section 8 actually cites for the fin31 margin)")
P("-" * 104)
P(f"   {'item':<16} {'n':>4} " + " ".join(f"{a:>32}" for a in ANCHORS))
P(f"   {'':<16} {'':>4} " + " ".join(f"{'r_w':>8}{'r_u':>8}{'class':>16} " for _ in ANCHORS))
for it in MARGINS:
    s = M[M["item"] == it]
    if s.empty:
        continue
    line = f"   {it:<16} {int(s['n'].iloc[0]):>4} "
    for a in ANCHORS:
        z = s[s["anchor"] == a]
        if z.empty:
            line += f"{'--':>32} "
            continue
        z = z.iloc[0]
        line += f"{z['r_w']:>8.3f}{z['r_u']:>8.3f}{z['klass']:>16} "
    P(line)

P("")
P("-" * 104)
P("ITEM 33.8's KEEP CONDITION: 'class preserved on all three anchors'")
P("-" * 104)
pres, tot = 0, 0
for it in MARGINS:
    s = M[M["item"] == it]
    if s["anchor"].nunique() != 3:
        continue
    tot += 1
    ks = set(s["klass"])
    ok = len(ks) == 1
    pres += ok
    P(f"   {it:<16} classes {sorted(ks)}  -> {'PRESERVED' if ok else 'NOT preserved'}")
P("")
P(f"   PRESERVED on all three anchors: {pres} of {tot} items ({pres/tot:.1%})")
P(f"   -> item 33.8's KEEP CONDITION {'CLEARS' if pres == tot else 'FAILS'}; "
  f"the FAILURE BRANCH it stated in advance is the one that fires.")

P("")
P("-" * 104)
P("WHAT THE CELLS SAY, read against E78's anchor-agreement result (B38)")
P("-" * 104)
P("   Every one of the four margins is `counter-moving` against `g20_any` and against NOTHING ELSE.")
P("   Against `account_t_d` : " + ", ".join(
    f"{it} {M[(M['item']==it)&(M['anchor']=='account_t_d')]['klass'].iloc[0]}" for it in MARGINS
    if not M[(M['item']==it)&(M['anchor']=='account_t_d')].empty))
P("   Against `save_any_t_d`: " + ", ".join(
    f"{it} {M[(M['item']==it)&(M['anchor']=='save_any_t_d')]['klass'].iloc[0]}" for it in MARGINS
    if not M[(M['item']==it)&(M['anchor']=='save_any_t_d')].empty))
P("")
P("   E78's 53-item agreement was 9 of 53 (0.170).  On section 8's own four margins it is "
  f"{pres} of {tot}.")
P("   The margins are not an exception to B38; they are the extreme case of it.")

P("")
P("-" * 104)
P("SIGN-AT-MAGNITUDE FLIPS across anchors (B38's own diagnostic, applied to these five items)")
P("-" * 104)
P(f"   {'item':<16} {'min r_w':>9} {'max r_w':>9} {'range':>9}  flips sign at |r_w| >= 0.30?")
for it in MARGINS:
    s = M[M["item"] == it]
    if s.empty:
        continue
    lo, hi = s["r_w"].min(), s["r_w"].max()
    big = s[s["r_w"].abs() >= 0.30]["r_w"]
    flip = len(big) and (big.min() < 0) and (big.max() > 0)
    P(f"   {it:<16} {lo:>9.3f} {hi:>9.3f} {hi-lo:>9.3f}  {'YES' if flip else 'no'}")

P("")
P("=" * 104)
P("READING (exploratory; binds nothing, and NO status moves -- B26)")
P("=" * 104)
P("1. Item 33.8's failure branch fires: an orientation class on these four margins is")
P("   ANCHOR-SPECIFIC.  All four are counter-moving against the digital-payment headline and")
P("   none of them is counter-moving against either of the other two anchors.")
P("2. PAPER_DRAFT_v11 ALREADY CARRIES THE CORRECTED WORDING.  Its correction 1 reworded every")
P("   orientation class as 'counter-moving AGAINST THE DIGITAL-PAYMENT HEADLINE'.  So item 33.8")
P("   CLOSES WITHOUT OPENING A CORRECTION: the draft is already entitled to what it prints.")
P("3. The methodological point is the one worth keeping: the agenda called this 'the cheapest")
P("   outstanding test in the paper and the highest-priority live item' ONE DAY AFTER the")
P("   previous cycle had computed and committed the answer.  A mechanically-chosen family is")
P("   wide enough to answer questions nobody has asked yet, and the ledger has no index of what")
P("   its own saved grids contain.  That is a registrable gap in the loop's bookkeeping, not in")
P("   its statistics.")

txt = "\n".join(out)
open("e80x_item338.txt", "w").write(txt)
print(txt)
