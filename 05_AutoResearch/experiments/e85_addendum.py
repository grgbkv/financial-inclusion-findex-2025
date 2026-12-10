"""E85 ADDENDUM -- POST-HOC, LABELLED, EARNING NOTHING.

Two compositional facts about E85's family, computed after the verdict so they cannot move it:
  1. the family is not purely coverage.py's thin `fin` module -- `fing2p*` is broken out separately
     there at 9 of 11 = 82% used, and E85's module rule is a PROXY that assigns it to `fin`;
  2. the 30 cells are not 30 independent instruments.
"""
import numpy as np
import pandas as pd

g = pd.read_csv("e85_grid.csv")
out = []
P = out.append
P("E85 ADDENDUM -- POST-HOC, LABELLED, EARNING NOTHING.  Composition of the family.")
P("=" * 100)

cells = g.drop_duplicates(subset=["item", "anchor"])[["item", "anchor", "range_w", "range_u"]]
P(f"cells {len(cells)}, distinct items {cells['item'].nunique()}")

fg = cells[cells["item"].str.startswith("fing2p")]
fn = cells[~cells["item"].str.startswith("fing2p")]
P("")
P("1. MODULE COMPOSITION.  coverage.py partitions `fing2p` as its own module at 9 of 11 = 82.0%")
P("   used -- NOT thin.  E85's module rule is a name-prefix PROXY and assigns it to `fin`.")
P(f"   cells in coverage.py's thin `fin` (23.7% used) : {len(fn)} of {len(cells)}  "
  f"({fn['item'].nunique()} items)")
P(f"   cells coverage.py would call `fing2p` (82.0%)  : {len(fg)} of {len(cells)}  "
  f"({fg['item'].nunique()} items: {', '.join(sorted(fg['item'].unique()))})")
P("")
P("   the PRIMARY recomputed on the thin-module cells ALONE (post-hoc, earns nothing):")
P(f"      median range_w {fn['range_w'].median():.4f} / range_u {fn['range_u'].median():.4f}"
  f"   pass share {(fn['range_w'] <= 0.30).mean():.4f} / {(fn['range_u'] <= 0.30).mean():.4f}")
P(f"   as registered, on all {len(cells)} cells:")
P(f"      median range_w {cells['range_w'].median():.4f} / range_u {cells['range_u'].median():.4f}"
  f"   pass share {(cells['range_w'] <= 0.30).mean():.4f} / {(cells['range_u'] <= 0.30).mean():.4f}")

P("")
P("2. THE 30 CELLS ARE NOT 30 INDEPENDENT INSTRUMENTS.")
sub = g[g["wave"] == 2014].set_index(["item", "anchor"])["r_w"]
pairs = []
for a in g["anchor"].unique():
    s = g[(g["anchor"] == a)].pivot_table(index="wave", columns="item", values="r_w")
    for i, c1 in enumerate(s.columns):
        for c2 in s.columns[i + 1:]:
            rr = float(np.corrcoef(s[c1], s[c2])[0, 1])
            if abs(rr) > 0.999:
                pairs.append((a, c1, c2, rr))
P("   item pairs whose r_w series are collinear to |r| > 0.999 across the primary waves:")
for a, c1, c2, rr in pairs:
    P(f"      {c1} ~ {c2} at anchor {a}: r = {rr:+.4f}  (complementary construction)")
if not pairs:
    P("      (none at that threshold)")
P("")
P(f"   distinct question BLOCKS behind the {cells['item'].nunique()} items, by name stem:")
stems = {}
for it in sorted(cells["item"].unique()):
    st = it.split("_")[0]
    stems.setdefault(st, []).append(it)
for st, v in sorted(stems.items(), key=lambda z: -len(z[1])):
    P(f"      {st:<12} {len(v)}  {', '.join(v)}")
P(f"   {len(stems)} blocks behind {cells['item'].nunique()} items behind {len(cells)} cells.  Any")
P("   reading of the pass share as 30 independent tests overstates the evidence; the verdict's")
P("   bar is a median, which is unaffected in direction but not in effective precision.")

txt = "\n".join(out)
print(txt)
open("e85_addendum.txt", "w").write(txt + "\n")
