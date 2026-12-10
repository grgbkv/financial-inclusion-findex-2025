"""E77 ADDENDUM -- UNREGISTERED and POST-HOC. Earns nothing; filed as an agenda item.

Why did the registered prediction miss 16 of 16? A con31 level is
    con31L = (1 - internet) * q(L)      with q(L) the conditional endorsement rate offline.
So  corr(con31L, anchor) mixes the DENOMINATOR term corr(1 - internet, anchor), which is strongly
negative, with the CONDITIONAL term corr(q(L), anchor). This addendum measures both.
"""
import numpy as np
import pandas as pd

import harness

LETTERS = list("abcdefgh")
f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
need = [f"con30{L}" for L in LETTERS] + [f"con31{L}" for L in LETTERS] + \
       [f"con32{L}" for L in LETTERS] + ["internet", "g20_any", "pop_adult"]
b = dev.dropna(subset=need).copy()


def wc(x, y):
    return harness.Findex.weighted_corr(pd.Series(np.asarray(x, float)),
                                        pd.Series(np.asarray(y, float)),
                                        pd.Series(b["pop_adult"].values))[0]


def uc(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


out = []
P = out.append
P("=" * 100)
P("E77 ADDENDUM -- UNREGISTERED, POST-HOC, EARNS NOTHING. Why the registered prediction missed 16/16.")
P("=" * 100)
P("")
P(f"The DENOMINATOR term, measured once for the whole block:")
P(f"   corr(1 - internet, g20_any)  r_w {wc(1 - b['internet'], b['g20_any']):+.3f}   "
  f"r_u {uc(1 - b['internet'], b['g20_any']):+.3f}")
P(f"   corr(internet,     g20_any)  r_w {wc(b['internet'], b['g20_any']):+.3f}   "
  f"r_u {uc(b['internet'], b['g20_any']):+.3f}")
P("")
P("Per letter: the published LEVEL against the anchor, beside the CONDITIONAL rate on the arm's own")
P("base against the same anchor. If the level is `independent` while the conditional is POSITIVE, the")
P("two terms are cancelling and the denominator did NOT force the sign.")
P("")
P(f"{'letter':<7} | {'con31 level r_w':>15} {'r_u':>8} | {'con31/(1-inet) r_w':>19} {'r_u':>8} "
  f"| {'con30 level r_w':>15} {'r_u':>8} | {'con30/inet r_w':>15} {'r_u':>8}")
for L in LETTERS:
    c30, c31 = f"con30{L}", f"con31{L}"
    q31 = b[c31] / (1 - b["internet"])
    q30 = b[c30] / b["internet"]
    P(f"{L:<7} | {wc(b[c31], b['g20_any']):>+15.3f} {uc(b[c31], b['g20_any']):>+8.3f} "
      f"| {wc(q31, b['g20_any']):>+19.3f} {uc(q31, b['g20_any']):>+8.3f} "
      f"| {wc(b[c30], b['g20_any']):>+15.3f} {uc(b[c30], b['g20_any']):>+8.3f} "
      f"| {wc(q30, b['g20_any']):>+15.3f} {uc(q30, b['g20_any']):>+8.3f}")

P("")
P("THE SAME QUESTION ON THE PRIMARY'S TWO FAILING LETTERS (f and h), which ran NEGATIVE:")
P("per-economy conditional rates, online vs offline, weighted means in pp.")
P(f"{'letter':<7} {'online rate':>12} {'offline rate':>13} {'diff':>8}")
for L in LETTERS:
    c30, c31 = f"con30{L}", f"con31{L}"
    q30 = (b[c30] / b["internet"]) * 100
    q31 = (b[c31] / (1 - b["internet"])) * 100
    w = b["pop_adult"].values
    m30, m31 = np.average(q30, weights=w), np.average(q31, weights=w)
    P(f"{L:<7} {m30:>12.2f} {m31:>13.2f} {m30 - m31:>+8.2f}")

P("")
P("AND THE LEG-2 FAILURE IN ONE NUMBER: the two arms' per-respondent selection counts.")
c30s = b[[f"con30{L}" for L in LETTERS]].sum(axis=1) / b["internet"]
c31s = b[[f"con31{L}" for L in LETTERS]].sum(axis=1) / (1 - b["internet"])
P(f"   online  median {c30s.median():.2f} selections/respondent")
P(f"   offline median {c31s.median():.2f} selections/respondent")
P(f"   ratio   median {float(np.median(c30s / c31s)):.2f} against the registered bar of 2.00")
P(f"   economies with ratio <= 2.00: {int((c30s / c31s <= 2).sum())} of {len(b)} "
  f"({(c30s / c31s <= 2).mean()*100:.1f}%)")

txt = "\n".join(out)
open("e77_addendum.txt", "w").write(txt + "\n")
print(txt)
