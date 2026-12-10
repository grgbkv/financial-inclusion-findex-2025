"""E78 ADDENDUM -- POST-HOC. Earns nothing; it is a diagnostic of the registered
secondary's failure, not a result. Written after the verdict was fixed.

Q1  Is the anchor-invariance failure driven by the ANCHOR or by the LENS?
    `mixed-lens` is a lens-disagreement status, not an orientation. Recompute the
    invariance share with the class taken from r_w alone and from r_u alone.
Q2  Do items change ORIENTATION across anchors, or only band?
Q3  How independent are the 20 counter-moving cells?  Within-family pairwise r among
    the items carrying them.
Q4  E4 / BH bookkeeping on the 20 cells, so the keep's own depth is printed.
"""
import numpy as np, pandas as pd

ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
df = pd.read_csv("e78_screen.csv")
t = df[df["testable"]]
full = [c for c in t["item"].unique()
        if t[t["item"] == c].shape[0] == 3]

out = []
P = out.append
P("=" * 100)
P("E78 ADDENDUM -- POST-HOC DIAGNOSTIC. Earns nothing. Registered verdict already fixed.")
P("=" * 100)


def band(r):
    if pd.isna(r):
        return "na"
    if abs(r) >= 0.80:
        return "restatement"
    if r <= -0.30:
        return "counter-moving"
    if r >= 0.30:
        return "aligned"
    return "independent"


P("")
P("Q1 -- ANCHOR or LENS?  invariance share under three readings of 'class'")
P("-" * 100)
for lens, col in [("BOTH-LENSES (registered)", None), ("r_w alone", "r_w"), ("r_u alone", "r_u")]:
    same = 0
    for c in full:
        s = t[t["item"] == c]
        if col is None:
            ks = list(s["klass"])
        else:
            ks = [band(v) for v in s[col]]
        if len(set(ks)) == 1:
            same += 1
    P(f"   {lens:<26} {same:>3} of {len(full)} = {same / len(full):.3f}")
P("")
P("   share of item x anchor cells landing in `mixed-lens`, by anchor:")
for a in ANCHORS:
    s = t[t["anchor"] == a]
    P(f"      {a:<14} {(s['klass'] == 'mixed-lens').mean():.3f}  "
      f"({int((s['klass'] == 'mixed-lens').sum())} of {len(s)})")

P("")
P("Q2 -- ORIENTATION change across anchors (sign of r_w, |r| >= 0.30 on either lens)")
P("-" * 100)
flip = []
for c in full:
    s = t[t["item"] == c].set_index("anchor")
    strong = {a: np.sign(s.loc[a, "r_w"]) for a in ANCHORS
              if max(abs(s.loc[a, "r_w"]), abs(s.loc[a, "r_u"])) >= 0.30}
    if len(set(strong.values())) > 1:
        flip.append((c, {a: round(float(s.loc[a, "r_w"]), 3) for a in ANCHORS}))
P(f"   items whose r_w SIGN differs across anchors among cells reaching |r| >= 0.30: "
  f"{len(flip)} of {len(full)} = {len(flip) / len(full):.3f}")
for c, d in flip:
    P(f"      {c:<10} " + "  ".join(f"{a}={v:+.3f}" for a, v in d.items()))

P("")
P("Q3 -- how INDEPENDENT are the 20 counter-moving cells?")
P("-" * 100)
cm = t[t["klass"] == "counter-moving"]
P(f"   {len(cm)} cells on {cm['item'].nunique()} distinct items, by question family:")
import re
fam = {}
for c in cm["item"].unique():
    fam.setdefault(re.match(r"^(con\d+)", c).group(1), []).append(c)
for k in sorted(fam, key=lambda x: int(x[3:])):
    P(f"      {k:<8} {len(fam[k])} items: {', '.join(sorted(fam[k]))}")
P("   E78x section 3 measured the within-family pairwise r of these families on the")
P("   SAME 2024 frame:  con2  r 0.514 / 0.742 / 0.912 (min/med/max, 21 pairs)")
P("                     con3  r -0.081 / 0.239 / 0.595 (21 pairs)")
P("   => the con2 letters are close to ONE instrument; the con3 letters are not.")

P("")
P("Q4 -- E4 and BH bookkeeping on the 20 keep-condition cells (read off e78_run.txt)")
P("-" * 100)
P("   cells with E4 retention < 0.50 (big-country artifact, discard the general claim):")
P("      con2f x save_any_t_d  retention 0.13   (r_droptop -0.054 against r_full -0.419)")
P("      con2d x save_any_t_d  retention 0.45   (r_droptop -0.221 against r_full -0.494)")
P("   cells failing BH at q = 0.10 over the 159-cell family:")
P("      con13 x account_t_d   p_boot 0.0230 against crit 0.01195")
P("      con2f x save_any_t_d  p_boot 0.0460 against crit 0.01258")
P("   => 20 cells - 3 distinct failing cells = 17 cells clearing BOTH E4 and BH,")
P("      on 13 distinct items and all three anchors.")

txt = "\n".join(out)
open("e78_addendum.txt", "w").write(txt)
print(txt)
