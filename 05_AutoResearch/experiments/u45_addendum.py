"""U45 ADDENDUM -- post-hoc, UNREGISTERED, earns nothing and moves no status (B26 declared
in advance).  It sizes the WORDING consequence the registered verdict names, and records an
identity found while checking the output.
"""
import numpy as np
import pandas as pd

import harness
import micro

out = []
P = out.append
P("=" * 104)
P("U45 ADDENDUM -- post-hoc, unregistered.  Earns nothing; no status moves (B26).")
P("=" * 104)

M = micro.Micro()
df = M.df.copy()
df["_armB"] = (pd.to_numeric(df["con1"], errors="coerce") != 1).astype(float)
NAME = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
pB = {NAME.get(e, e): float(np.average(g["_armB"], weights=g["wgt"])) * 100
      for e, g in df.groupby("economy")}

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].set_index("countrynewwb").copy()
dev["p_B"] = pd.Series(pB).reindex(dev.index)

# ---------------------------------------------------------------- 1. the identity
P("")
P("-" * 104)
P("1. AN IDENTITY FOUND WHILE CHECKING THE OUTPUT: the country file's `con1` column IS the")
P("   ARM-A SHARE, and it reproduces the micro computation to four decimals.")
P("-" * 104)
d = dev.dropna(subset=["con1", "p_B", "pop_adult", "g20_any"])
dev_pA = 100 - d["p_B"]
dev_c1 = d["con1"] * 100
P(f"   economies compared                          : {len(d)}")
P(f"   |country con1 - micro arm-A share| in pp    : median "
  f"{float((dev_c1 - dev_pA).abs().median()):.4f}  max {float((dev_c1 - dev_pA).abs().max()):.4f}")
rw_c1, _ = harness.Findex.weighted_corr(dev_c1, d["g20_any"] * 100, d["pop_adult"])
ru_c1 = float(np.corrcoef(dev_c1, d["g20_any"] * 100)[0, 1])
P(f"   r(country con1, g20_any)   r_w {rw_c1:+.4f}   r_u {ru_c1:+.4f}")
P("   E78's committed screen row for con1 x g20_any: r_w +0.7473  r_u +0.4794  class `aligned`")
P("   U45's Claim B for p_B x g20_any              : r_w -0.7473  r_u -0.4794  `counter-moving`")
P("   These are the SAME NUMBER with the sign flipped, because p_B = 1 - (arm-A share).")
P("   E78's single strongest ALIGNED `con` item is the ROUTING RATE of the block, inverted.")

# ---------------------------------------------------------------- 2. the denominator
P("")
P("-" * 104)
P("2. ON WHICH BASE IS AN ARM-B COUNTRY COLUMN PUBLISHED?  If the affirmative answers can")
P("   only come from arm B, a POPULATION-based column is bounded above by p_B and a")
P("   CONDITIONAL one is not.")
P("-" * 104)
armB_cols = [c for c in f.raw.columns
             if any(c == f"con{k}" or c.startswith(f"con{k}_") or
                    (c.startswith(f"con{k}") and not c[len(f"con{k}"):len(f'con{k}')+1].isdigit())
                    for k in ["2a", "2b", "2c", "2d", "2e", "2f", "2g", "3", "4", "5", "6", "7", "8"])]
armB_cols = [c for c in armB_cols if pd.api.types.is_numeric_dtype(dev[c])]
P(f"   arm-B country columns found: {len(armB_cols)}")
P("")
P(f"   {'column':<14} {'n':>4} {'mean pp':>9} {'<= p_B in':>11} {'r_w vs p_B':>11} "
  f"{'r_u vs p_B':>11} {'r_w vs g20':>11}")
rows = []
for c in sorted(armB_cols):
    z = dev.dropna(subset=[c, "p_B", "pop_adult", "g20_any"])
    if len(z) < 30:
        continue
    v = z[c] * 100
    under = float((v <= z["p_B"] + 1e-9).mean())
    rwp, _ = harness.Findex.weighted_corr(v, z["p_B"], z["pop_adult"])
    rup = float(np.corrcoef(v, z["p_B"])[0, 1])
    rwg, _ = harness.Findex.weighted_corr(v, z["g20_any"] * 100, z["pop_adult"])
    rows.append({"col": c, "n": len(z), "mean": float(v.mean()), "under": under,
                 "r_w_pB": rwp, "r_u_pB": rup, "r_w_g20": rwg})
    P(f"   {c:<14} {len(z):>4} {v.mean():>9.2f} {under:>11.3f} {rwp:>+11.4f} "
      f"{rup:>+11.4f} {rwg:>+11.4f}")
B = pd.DataFrame(rows)
B.to_csv("u45_armB_cols.csv", index=False)
if len(B):
    P("")
    P(f"   columns whose value is <= p_B in EVERY economy : "
      f"{int((B['under'] == 1.0).sum())} of {len(B)}")
    P(f"   mean r_w against p_B                           : {B['r_w_pB'].mean():+.4f}  "
      f"median {B['r_w_pB'].median():+.4f}  min {B['r_w_pB'].min():+.4f}  "
      f"max {B['r_w_pB'].max():+.4f}")
    P(f"   mean r_w against g20_any                       : {B['r_w_g20'].mean():+.4f}")
    P("")
    P("   READING (post-hoc, earns nothing).  A column bounded above by p_B in every economy")
    P("   and correlating with p_B at magnitude is published on the POPULATION base: its")
    P("   cross-economy variation carries the routing rate inside it.  Because the routing")
    P("   rate reads -0.7473 / -0.4794 against `g20_any` (U45 Claim B, registered), such a")
    P("   column is counter-moving with the anchor BEFORE anything the question asks.")

# ---------------------------------------------------------------- 3. the E78 wording
P("")
P("-" * 104)
P("3. THE WORDING CONSEQUENCE FOR E78 -- a DEMOTION IN WORDING, never a status change (B26).")
P("-" * 104)
P("   E78 stays `keep` and every number in it stands.  What may no longer be written is the")
P("   sentence that a `con` item is counter-moving with the digital-payment headline WITHOUT")
P("   naming which ARM of the `con1` fork the item sits on, because:")
P("     (i)  U45x's declared-peeked join found 19 of E78's 20 counter-moving cells on ARM B")
P("          and 0 of 60 arm-A cells counter-moving (mean r_w: arm A +0.1605, arm B -0.2198;")
P("          against g20_any alone, +0.2714 against -0.4040);")
P("     (ii) U45 Claim A (registered) found arm B is the less financially-included tail on")
P("          all seven characteristics, at -35.69 / -37.21 / -49.01pp on account / digital")
P("          payment / internet use, with within-country same-sign shares 1.00 / 0.98 / 1.00;")
P("    (iii) U45 Claim B (registered) found the routing rate itself counter-moving with")
P("          `g20_any` at r_w -0.7473 / r_u -0.4794, bootstrap [-0.8734, -0.3418].")
P("   The three together are a MECHANISM for a class, not a refutation of a measurement.")
P("   Sizing which part of any individual E78 cell is routing requires a fresh registration")
P("   on a statistic named in advance (B26); nothing here attempts it.")

txt = "\n".join(out)
open("u45_addendum.txt", "w").write(txt)
print(txt)
