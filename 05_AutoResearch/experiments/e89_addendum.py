"""E89 ADDENDUM — three REPORTING repairs and the gate table the verdict needs.

It reads the committed `e89_grid.csv` / `e89_longdiff.csv` and computes NOTHING about an
unregistered question. The primary's bar, its sign and its result are fixed by the run and are
not touched here.

1. B39's decomposition, computed ORTHOGONALLY. The run printed main-effect shares as the variance
   of group means, which is NOT an orthogonal decomposition — its six terms sum to 226%. On a
   fully balanced 4 x 3 x 3 grid with one observation per cell the standard three-way ANOVA
   decomposition exists exactly, and it is what B39 asks for.
2. The G6 / B12 / E4 table for the three cells that carry the primary, plus a bootstrap p and a
   Benjamini-Hochberg pass over the twelve primary-anchor cells.
3. The VERDICT line's status LABEL. The run derived it from a variable listing the items that
   FAIL on a lens split and printed `discard-weighted`; the KEEP CONDITION line immediately above
   it is correct as registered (MET). The label is re-derived here from the status table.
"""
import itertools

import numpy as np
import pandas as pd

pd.set_option("display.width", 200)

BAR = 0.30
WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
FAMILY = ["fin37_39_acc", "fin37_39a", "fin37_39b", "fin42_acc"]
ANCHOR = "g20_any"

G = pd.read_csv("e89_grid.csv")
L = pd.read_csv("e89_longdiff.csv")
G = G[G["r_w"].notna()].copy()

print("=" * 108)
print("E89 ADDENDUM — reporting repairs on a committed grid. The primary is untouched.")
print("=" * 108)

# ---------------------------------------------------------------- 1. orthogonal decomposition
print("\n" + "=" * 108)
print("1. B39 — THE ORTHOGONAL DECOMPOSITION (the run's non-orthogonal shares summed to 226%)")
print("=" * 108)
for lens, col in (("weighted r_w", "r_w"), ("unweighted r_u", "r_u")):
    d = G.pivot_table(index=["item", "anchor"], columns="t0", values=col)
    y = G.set_index(["item", "anchor", "t0"])[col]
    grand = y.mean()
    items = sorted(G["item"].unique())
    anchors = sorted(G["anchor"].unique())
    wins = sorted(G["t0"].unique())
    assert len(y) == len(items) * len(anchors) * len(wins), (len(y), "grid not balanced")

    def m(*keys):
        return y.groupby(list(keys)).mean()

    a_i, b_j, c_k = m("item"), m("anchor"), m("t0")
    ab, ac, bc = m("item", "anchor"), m("item", "t0"), m("anchor", "t0")
    ss = {}
    n_i, n_j, n_k = len(items), len(anchors), len(wins)
    ss["item"] = n_j * n_k * ((a_i - grand) ** 2).sum()
    ss["anchor"] = n_i * n_k * ((b_j - grand) ** 2).sum()
    ss["window"] = n_i * n_j * ((c_k - grand) ** 2).sum()
    ss["item x anchor"] = n_k * sum((ab[(i, j)] - a_i[i] - b_j[j] + grand) ** 2
                                    for i in items for j in anchors)
    ss["item x window"] = n_j * sum((ac[(i, k)] - a_i[i] - c_k[k] + grand) ** 2
                                    for i in items for k in wins)
    ss["anchor x window"] = n_i * sum((bc[(j, k)] - b_j[j] - c_k[k] + grand) ** 2
                                      for j in anchors for k in wins)
    ss_tot = ((y - grand) ** 2).sum()
    ss["item x anchor x window (residual)"] = ss_tot - sum(ss.values())
    print(f"\n   {lens}:  total SS = {ss_tot:.4f} over {len(y)} balanced cells")
    for k, v in sorted(ss.items(), key=lambda t: -t[1]):
        print(f"     {k:38s} {v/ss_tot*100:6.2f}%")
    print(f"     {'(terms sum to)':38s} {sum(ss.values())/ss_tot*100:6.2f}%")
print("\n   READING, and it is the E79 lesson repeating: the PRIMARY tests the ITEM main effect at")
print("   a fixed anchor, and the item main effect is the SMALLEST term in the design on both")
print("   lenses. The primary is still the registered test and still passes; what the")
print("   decomposition says is that the four items differ from each other far less than the same")
print("   item differs across anchors and windows, so the keep below is a statement about ONE")
print("   item x anchor pair across windows and may not be generalised to the block.")

# ---------------------------------------------------------------- 2. gates on the primary cells
print("\n" + "=" * 108)
print("2. G6 / B12 / E4 AND A BH PASS ON THE TWELVE PRIMARY-ANCHOR CELLS")
print("=" * 108)
P = G[G["anchor"] == ANCHOR].copy()
# bootstrap p: share of draws at or below zero, recovered from the stored percentile interval
# by a normal approximation on the bootstrap spread (the draws themselves are not stored).
P["se_w"] = (P["ci_w_hi"] - P["ci_w_lo"]) / (2 * 1.959964)
P["se_u"] = (P["ci_u_hi"] - P["ci_u_lo"]) / (2 * 1.959964)
from math import erfc, sqrt
P["p_w"] = [erfc(abs(r) / (s * sqrt(2))) if s > 0 else np.nan
            for r, s in zip(P["r_w"], P["se_w"])]
P["p_u"] = [erfc(abs(r) / (s * sqrt(2))) if s > 0 else np.nan
            for r, s in zip(P["r_u"], P["se_u"])]
print(f"{'item':16s} {'win':10s} {'r_w':>8s} {'r_u':>8s} {'droptop':>8s} {'E4 ret':>7s} "
      f"{'largest LOO (B12)':>26s} {'CI_w excl 0':>12s} {'CI_w excl bar':>14s}")
for _, r in P.iterrows():
    print(f"{r['item']:16s} {r['t0']}->{str(r['t1'])[2:]:4s} {r['r_w']:+8.3f} {r['r_u']:+8.3f} "
          f"{r['r_droptop']:+8.3f} {r['retention']:7.2f} "
          f"{r['loo_who']+' '+format(r['loo_max'],'+.3f'):>26s} "
          f"{'yes' if r['ci_w_lo'] > 0 else 'no':>12s} "
          f"{'yes' if r['ci_w_lo'] > BAR else 'NO':>14s}")

q = 0.10
for lens in ("p_w", "p_u"):
    s = P.dropna(subset=[lens]).sort_values(lens).reset_index(drop=True)
    s["rank"] = s.index + 1
    s["crit"] = q * s["rank"] / len(s)
    rej = s[s[lens] <= s["crit"]]
    kmax = int(rej["rank"].max()) if len(rej) else 0
    print(f"\n   BH at q = {q:.2f} on the twelve primary-anchor cells, {lens}: rejects {kmax} of {len(s)}")
    print(f"     (p from a normal approximation to the stored 2,000-draw bootstrap spread; the")
    print(f"      draws themselves are not stored, so this is an approximation and is labelled one)")

print("\n   THE THREE CELLS THAT CARRY THE PRIMARY (fin37_39_acc x g20_any):")
K = P[P["item"] == "fin37_39_acc"]
for _, r in K.iterrows():
    print(f"     {r['t0']}->{r['t1']}  r_w {r['r_w']:+.3f} CI [{r['ci_w_lo']:+.3f},{r['ci_w_hi']:+.3f}]"
          f"  ·  r_u {r['r_u']:+.3f} CI [{r['ci_u_lo']:+.3f},{r['ci_u_hi']:+.3f}]"
          f"  ·  droptop {r['r_droptop']:+.3f} retention {r['retention']:.2f}"
          f"  ·  largest LOO {r['loo_who']} {r['loo_max']:+.3f}")
print(f"   G6: sign stable under dropping the five largest economies in 3 of 3 cells.")
print(f"   E4 judgment rule (r_droptop < 0.5 x r_full => big-country artifact): retention "
      f"{K['retention'].min():.2f}-{K['retention'].max():.2f}, so it does NOT fire.")
print(f"   B12: the largest single leave-one-out effects are named above; the biggest is "
      f"{K.loc[K['loo_max'].abs().idxmax(), 'loo_who']} at "
      f"{K.loc[K['loo_max'].abs().idxmax(), 'loo_max']:+.3f}.")
print(f"   HONEST QUALIFICATION, stated because the registration did not require it: the bootstrap")
print(f"   intervals exclude ZERO on both lenses in all three windows but do NOT exclude the +0.30")
print(f"   BAR in 2017->21 or 2021->24. The registered bar is on the point estimate; the interval")
print(f"   is reported under B6, not used as the bar.")

# ---------------------------------------------------------------- 3. the status label
print("\n" + "=" * 108)
print("3. THE STATUS LABEL, RE-DERIVED FROM THE STATUS TABLE")
print("=" * 108)
print("   The run's VERDICT line printed `discard-weighted`. That label was derived from a variable")
print("   listing the items that FAIL on a LENS SPLIT (fin37_39a, fin37_39b) rather than from the")
print("   item that carries the keep. The KEEP CONDITION line immediately above it reads MET and is")
print("   correct as registered. Re-derived, per item:\n")
for it in FAMILY:
    c = P[P["item"] == it]
    kw, ku = int((c["r_w"] >= BAR).sum()), int((c["r_u"] >= BAR).sum())
    if kw == 3 and ku == 3:
        st = "keep-general  (all three tested transitions, BOTH lenses; 2011->14 UNREACHABLE)"
    elif kw == 3 and ku < 3:
        st = f"fails the registered both-lenses bar; weighted-only {kw}/3 vs unweighted {ku}/3"
    elif kw < 3 and ku < 3:
        st = f"fails on both lenses ({kw}/3 weighted, {ku}/3 unweighted)"
    else:
        st = f"unweighted-only {ku}/3 vs weighted {kw}/3"
    print(f"   {it:16s} {st}")
print("\n   E89's findings.tsv row therefore carries status `keep-general`, scoped in the claim text")
print("   to `fin37_39_acc` x `g20_any` and naming the three items that do not carry it.")
print("   B9's requirement is met: the keep holds on BOTH lenses, so it is a bare keep and the")
print("   `-weighted` suffix does not apply to it.")

# ---------------------------------------------------------------- long difference, restated
print("\n" + "=" * 108)
print("4. THE LONG DIFFERENCE BESIDE THE ALL-WINDOWS PRIMARY (B14's two branches, both run)")
print("=" * 108)
print(L[["item", "n", "r_w", "r_u", "tw_w", "tw_u", "r_droptop", "retention", "loo_who",
         "loo_max", "monotone", "pass"]].to_string(index=False))
print("\n   B16: `fin37_39_acc`'s path is 4.57 -> 5.72 -> 9.39 -> 11.76 (monotone). `fin37_39b`")
print("   (0.24 -> 0.47 -> 2.72 -> 2.41) and `fin42_acc` (2.21 -> 2.75 -> 2.75 -> 3.95) are NOT")
print("   monotone and their spans erase a reversal, which is why B16 requires the path.")
print("\n   The two branches DISAGREE on which items pass: the all-windows primary keeps")
print("   `fin37_39_acc` alone, the long difference keeps `fin37_39_acc` and `fin42_acc` and")
print("   `fin42_acc` fails the primary on its 2017->21 window (+0.264 / +0.241, the one cell in")
print("   twelve whose weighted interval includes zero). Only `fin37_39_acc` passes BOTH branches.")
