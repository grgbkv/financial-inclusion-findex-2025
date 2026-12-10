"""E86 POST-HOC ADDENDUM -- labelled, earning nothing, and run AFTER the verdict was recorded.

One question only: does E86's fresh 93-cell family reproduce E85's 12-of-13 under E85's OWN
statistic?  If it does, the gap between 0.9231 and E86's 0.3455 is entirely a DEFINITION, and the
definition is the finding.  Reads only e86_grid.csv, this cycle's own committed artifact.
"""
import numpy as np
import pandas as pd

out = []
P = out.append
WAVES = [2014, 2017, 2021]

g = pd.read_csv("e86_grid.csv")
piv = g.pivot_table(index=["item", "anchor"], columns="wave", values="klass", aggfunc="first")
rng = g.groupby(["item", "anchor"])["range_w"].first()

P("=" * 112)
P("E86 POST-HOC ADDENDUM -- E85's OWN statistic on E86's fresh family.  Earns nothing.")
P("=" * 112)
ks = piv[WAVES].values
n = len(piv)
agree_all = np.array([len(set(r)) == 1 for r in ks])
nonmix = np.array([not any(k == "mixed-lens" for k in r) for r in ks])
allmix = agree_all & np.array([r[0] == "mixed-lens" for r in ks])

P(f"   cells: {n}")
P(f"   E85 STATISTIC 1  agree_wave (class identical in all three waves) : "
  f"{int(agree_all.sum())} of {n} = {agree_all.mean():.4f}      [E85: 15 of 30 = 0.5000]")
P(f"   E85 STATISTIC 2  B41(i)  of those agreements, ALL THREE mixed    : "
  f"{int(allmix.sum())} of {int(agree_all.sum())} = {allmix.sum()/agree_all.sum():.4f}"
  f"   [E85: 3 of 15 = 0.2000]")
P(f"   E85 STATISTIC 3  B41(ii) agree_wave, mixed-lens cells EXCLUDED   : "
  f"{int((agree_all & nonmix).sum())} of {int(nonmix.sum())} = "
  f"{(agree_all & nonmix).sum()/nonmix.sum():.4f}   [E85: 12 of 13 = 0.9231]")
P("")
P("   WHY THE TWO NUMBERS DIFFER, stated as arithmetic:")
P("   E85's statistic 3 conditions the DENOMINATOR on the outcome -- a cell that starts clean and")
P("   TURNS `mixed-lens` leaves the denominator instead of counting as a failure.  E86's registered")
P("   hold_CLEAN keeps it and scores it a failure, which is what a forward-looking CRITERION needs.")
clean14 = np.array([r[0] != "mixed-lens" for r in ks])
turned = clean14 & ~nonmix
P(f"   cells CLEAN at 2014 that TURN `mixed-lens` later                 : "
  f"{int(turned.sum())} of {int(clean14.sum())} = {turned.sum()/clean14.sum():.4f}")
P(f"   those cells are E85's excluded denominator and E86's failures.")
held_fwd = np.array([all(r[i] == r[0] for i in (1, 2)) for r in ks])
P(f"   E86 hold_CLEAN reproduced here                                   : "
  f"{int((clean14 & held_fwd).sum())} of {int(clean14.sum())} = "
  f"{(clean14 & held_fwd).sum()/clean14.sum():.4f}")
P(f"   of the CLEAN failures, how many fail ONLY by turning mixed-lens  : "
  f"{int((clean14 & ~held_fwd & turned).sum())} of {int((clean14 & ~held_fwd).sum())}")
P("")
P("   E85's number is therefore NOT wrong and E85's KEEP does not move -- its registered primary")
P("   was median `range_wave`, not this share (B31 declared the class summary LOSSY at the time).")
P("   What E86 withdraws is the READING in agenda item 39.4/39.5 that 12 of 13 licenses a stability")
P("   CRITERION.  On the same family, E85's statistic and E86's differ by "
  f"{(agree_all & nonmix).sum()/nonmix.sum() - (clean14 & held_fwd).sum()/clean14.sum():+.4f}.")

P("")
P("-" * 112)
P("SECOND POST-HOC READING -- the thin-frame cell B25 owes a word on")
P("-" * 112)
thin = g[g["neff"] < 5].groupby(["item", "anchor"])[["n", "neff"]].first()
if len(thin):
    for (it, an), r in thin.iterrows():
        P(f"   {it:<20} x {an:<15} nominal n {int(r['n']):>3}, Kish neff {r['neff']:.2f} "
          f"-- against the parent pan_dev frame's customary 7.2 (B25)")
    P("   These cells sit in both partitions and are NOT excluded; the primary is recomputed")
    P("   without them as a robustness reading only:")
    keep = g[g["neff"] >= 5]
    pv = keep.pivot_table(index=["item", "anchor"], columns="wave", values="klass", aggfunc="first")
    k2 = pv[WAVES].values
    c2 = np.array([r[0] != "mixed-lens" for r in k2])
    h2 = np.array([all(r[i] == r[0] for i in (1, 2)) for r in k2])
    d2 = ~c2
    P(f"      cells {len(pv)}; hold_CLEAN {int((c2 & h2).sum())} of {int(c2.sum())} = "
      f"{(c2 & h2).sum()/c2.sum():.4f}; hold_DIRTY "
      f"{(d2 & h2).sum()/d2.sum():.4f}; margin "
      f"{(c2 & h2).sum()/c2.sum() - (d2 & h2).sum()/d2.sum():+.4f}   (verdict UNCHANGED)")
else:
    P("   no cell below neff 5.")

txt = "\n".join(out)
print(txt)
open("e86_addendum.txt", "w").write(txt + "\n")
