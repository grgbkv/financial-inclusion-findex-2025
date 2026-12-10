"""U48 POST-HOC ADDENDUM -- labelled, earning nothing, run AFTER the verdict was recorded.
Reads only u48_cells.csv and u48x_structure.csv, this cycle's own committed artifacts.
Two readings: (1) the M3 name-match pattern; (2) the B42 leg's shrink against item 37.2's
anchor-specificity mechanism.
"""
import numpy as np
import pandas as pd

out = []
P = out.append

st = pd.read_csv("u48x_structure.csv")
cl = pd.read_csv("u48_cells.csv")

M3 = {"fin3": 62.4892, "fin7": 83.5394, "fin8": 60.7974, "fin11_0": 28.1920, "fin11_1": 44.1116,
      "fin14c": 39.9498, "fin15": 35.3676, "fin16": 43.6796, "fin19": 0.0000, "fin20": 0.0000,
      "fin21": 99.8465, "fin26b": 33.0751, "fin35": 52.0074, "fin41": 71.3921}

P("=" * 112)
P("U48 POST-HOC ADDENDUM.  Earns nothing; no status rests on it.")
P("=" * 112)
P("")
P("-" * 112)
P("READING 1 -- AN IDENTICALLY-NAMED MICRO AND COUNTRY COLUMN ARE THE SAME QUANTITY ONLY WHERE THE")
P("MICRO COLUMN IS ASKED OF EVERYONE.  The split is 14 of 14 with no exception.")
P("-" * 112)
P(f"{'col':<10} {'ask_med%':>8} {'max|dev| pp':>12}  M3")
rows = []
for c, dev in sorted(M3.items(), key=lambda z: z[1]):
    a = float(st[st["col"] == c]["ask_med"].iloc[0])
    rows.append((c, a, dev))
    P(f"{c:<10} {a:>8.1f} {dev:>12.4f}  {'PASS' if dev <= 1.0 else 'FAIL'}")
full = [r for r in rows if r[1] >= 99.99]
part = [r for r in rows if r[1] < 99.99]
P("")
P(f"   asked of ~ALL respondents (ask_med >= 99.99): {len(full)} columns, "
  f"M3 PASS {sum(1 for r in full if r[2] <= 1.0)} of {len(full)}, max |dev| "
  f"{max(r[2] for r in full):.4f}pp")
P(f"   asked of a SUBSET (ask_med < 99.99)         : {len(part)} columns, "
  f"M3 PASS {sum(1 for r in part if r[2] <= 1.0)} of {len(part)}, min |dev| "
  f"{min(r[2] for r in part):.4f}pp")
P("")
P("   The reading is arithmetic, not a discovery about the file: the micro rate here is computed on")
P("   the column's OWN non-missing denominator and the country column is published on a base this")
P("   project cannot see, so the two agree exactly when the two bases coincide and otherwise")
P("   differ by however far apart the bases are.  What is new is that the DIAGNOSTIC is free --")
P("   `ask_med` is computable without any country file at all, and it predicted M3 in 14 of 14")
P("   cases here.  REGISTRABLE FORM for a later cycle: across every identically-named micro/country")
P("   pair in the file (U38 counted 40 rate-valued ones), does `ask_med == 100` separate M3 passes")
P("   from M3 failures?  A bar and an interval would turn a free diagnostic into a rule.")

P("")
P("-" * 112)
P("READING 2 -- THE B42 LEG'S SHRINK TRACKS |r(anchor, asked-set)|, WHICH IS ITEM 37.2's")
P("ANCHOR-SPECIFICITY MECHANISM REPRODUCING PROSPECTIVELY ON A DIFFERENT BLOCK.")
P("-" * 112)
d = cl.copy()
d["shrink_w"] = d["par_w"] - d["raw_w"] if "raw_w" in d.columns else d["par_w"] - d["r_w"]
d["abs_r_ac"] = d["r_ac_w"].abs()
P(f"{'anchor':<15} {'median |r(anchor,ask)|':>22} {'median |r_w|':>13} {'median |par_w|':>15} "
  f"{'median retention':>17}")
for a in ["g20_any", "account_t_d", "save_any_t_d"]:
    s = d[d["anchor"] == a]
    ret = (s["par_w"].abs() / s["r_w"].abs().replace(0, np.nan)).median()
    P(f"{a:<15} {s['abs_r_ac'].median():>22.4f} {s['r_w'].abs().median():>13.4f} "
      f"{s['par_w'].abs().median():>15.4f} {ret:>17.4f}")
rho = d.groupby("anchor").apply(
    lambda s: s["abs_r_ac"].corr((s["par_w"].abs() / s["r_w"].abs().replace(0, np.nan)),
                                 method="spearman"))
P("")
P("   Spearman, across the 21 items within each anchor, between |r(anchor, asked-set)| and the")
P("   partial's RETENTION |par_w| / |r_w|:")
for a, v in rho.items():
    P(f"      {a:<15} {v:+.4f}")
P("")
P("   On `fin36`, the cycle's only leg-1 survivor, the two anchors read:")
f36 = d[d["item"] == "fin36"]
for _, r in f36.iterrows():
    P(f"      {r['anchor']:<15} r(anchor,ask) {r['r_ac_w']:+.4f}   r_w {r['r_w']:+.4f} -> "
      f"par_w {r['par_w']:+.4f}   retention "
      f"{abs(r['par_w'])/max(abs(r['r_w']),1e-9):.4f}   LEG5 "
      f"{'PASS' if abs(r['par_w']) >= 0.30 and abs(r['par_u']) >= 0.30 else 'FAIL'}")
P("   Item 37.2 said a partial can remove only what the anchor SHARES with the conditioner, and")
P("   read it off three points post-hoc in E82.  Here it is visible in a leg registered in")
P("   advance, on a different block, with the same ordering.  It still carries no bar and earns")
P("   nothing; item 37.2's registered form -- the grid wide enough to carry one -- remains open.")

txt = "\n".join(out)
print(txt)
open("u48_addendum.txt", "w").write(txt + "\n")
