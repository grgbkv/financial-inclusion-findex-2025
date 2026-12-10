"""U42 ADDENDUM -- POST-HOC. Earns nothing; the registered verdict is already fixed.

Q1 The failure branch named `NOT con9` at median J 0.9932. Verify it as a SET identity
   with U40's directional statistics (leak_out = |A \ B| / |A|, leak_in = |B \ A| / |B|)
   rather than by Jaccard alone, and print con30's twin for comparison.
Q2 Who is asked BOTH arms, and who is asked NEITHER?
Q3 What does E77's leg look like when its own denominator is used, so the two readings
   of the same quantity sit side by side?
"""
import numpy as np, pandas as pd, micro

NONRESP = {7, 8, 9, 97, 98, 99}
L = list("abcdefgh")
C30 = [f"con30{x}" for x in L]
C31 = [f"con31{x}" for x in L]

mi = micro.Micro(); md = mi.df
num = {c: pd.to_numeric(md[c], errors="coerce") for c in C30 + C31 + ["internet_use", "con9"]}
def valid(c):
    s = num[c]; return s.notna() & ~s.isin(NONRESP)
asked30 = pd.concat([valid(c) for c in C30], axis=1).any(axis=1)
asked31 = pd.concat([valid(c) for c in C31], axis=1).any(axis=1)
inet_yes = valid("internet_use") & (num["internet_use"] == 1)
inet_no  = valid("internet_use") & (num["internet_use"] != 1)
con9_2   = valid("con9") & (num["con9"] == 2)
con9_1   = valid("con9") & (num["con9"] == 1)

Q = pd.read_csv("u42_economies.csv")
QE = sorted(Q[Q["qualifies"]]["economy"])

out = []; P = out.append
P("=" * 100)
P("U42 ADDENDUM -- POST-HOC DIAGNOSTIC. Earns nothing. Registered verdict already fixed at DISCARD.")
P("=" * 100)

def pair(A, B, label):
    j, lo, li = [], [], []
    for e in QE:
        idx = md.index[md["economy"] == e]
        a, b = A.loc[idx], B.loc[idx]
        u = (a | b).sum()
        if u == 0: continue
        j.append((a & b).sum() / u)
        lo.append((a & ~b).sum() / a.sum() if a.sum() else np.nan)
        li.append((b & ~a).sum() / b.sum() if b.sum() else np.nan)
    P(f"   {label:<42} J {np.median(j):.4f}   leak_out {np.nanmedian(lo):.4f}   "
      f"leak_in {np.nanmedian(li):.4f}   ({len(j)} economies)")
    return float(np.median(j))

P("")
P("Q1 -- DIRECTIONAL set statistics (U40's leak_out / leak_in), not Jaccard alone")
P("     leak_out = median |A \\ B| / |A|  (share of the ASKED set outside the candidate)")
P("     leak_in  = median |B \\ A| / |B|  (share of the CANDIDATE outside the asked set)")
P("-" * 100)
pair(asked31, con9_2,   "A31 vs {con9 == 2}          (failure branch)")
pair(asked31, inet_no,  "A31 vs {internet_use != 1}  (REGISTERED, failed)")
pair(asked30, inet_yes, "A30 vs {internet_use == 1}  (reference, peeked)")
pair(asked30, con9_1,   "A30 vs {con9 == 1}          (the mirror, for symmetry)")

P("")
P("Q2 -- the overlap and the gap: who is asked BOTH arms, and who is asked NEITHER?")
P("-" * 100)
rows = []
for e in QE:
    idx = md.index[md["economy"] == e]
    a30, a31 = asked30.loc[idx], asked31.loc[idx]
    n = len(idx)
    both, none_ = (a30 & a31), ~(a30 | a31)
    rows.append({
        "economy": e,
        "share_both": both.sum() / n, "share_none": none_.sum() / n,
        "both_online": (inet_yes.loc[idx][both]).mean() if both.sum() else np.nan,
        "none_online": (inet_yes.loc[idx][none_]).mean() if none_.sum() else np.nan,
        "all_online":  inet_yes.loc[idx].mean(),
        "a31_online":  (inet_yes.loc[idx][a31]).mean() if a31.sum() else np.nan,
    })
d = pd.DataFrame(rows)
P(f"   asked BOTH arms:    median {d['share_both'].median():.4f} of respondents "
  f"(mean {d['share_both'].mean():.4f}, max {d['share_both'].max():.4f})")
P(f"   asked NEITHER arm:  median {d['share_none'].median():.4f} of respondents "
  f"(mean {d['share_none'].mean():.4f}, max {d['share_none'].max():.4f})")
P("")
P("   connectivity composition, median across the 75 qualifying economies:")
P(f"      share online, whole sample        {d['all_online'].median():.4f}")
P(f"      share online, A31 (the OFFLINE arm) {d['a31_online'].median():.4f}")
P(f"      share online, asked BOTH arms     {d['both_online'].median():.4f}")
P(f"      share online, asked NEITHER arm   {d['none_online'].median():.4f}")
P("   => if con31 were the offline arm, `share online, A31` would be near 0.")

P("")
P("Q3 -- E77's leg computed both ways on the SAME 75 economies, side by side")
P("-" * 100)
aff30 = pd.concat([(num[c] == 1) & valid(c) for c in C30], axis=1).sum(axis=1)
aff31 = pd.concat([(num[c] == 1) & valid(c) for c in C31], axis=1).sum(axis=1)
r_pop, r_arm = [], []
for e in QE:
    idx = md.index[md["economy"] == e]
    a30, a31 = asked30.loc[idx], asked31.loc[idx]
    on, off = inet_yes.loc[idx], inet_no.loc[idx]
    p30 = aff30.loc[idx][a30].sum() / on.sum() if on.sum() else np.nan
    p31 = aff31.loc[idx][a31].sum() / off.sum() if off.sum() else np.nan
    if p30 and p31 and p31 > 0:
        r_pop.append(max(p30, p31) / min(p30, p31))
    s30 = aff30.loc[idx][a30].mean(); s31 = aff31.loc[idx][a31].mean()
    if s31 > 0:
        r_arm.append(max(s30, s31) / min(s30, s31))
P(f"   E77's denominator (whole connectivity population): median ratio {np.median(r_pop):.4f}  "
  f"[E77 reported 2.52 at country level]")
P(f"   U42's denominator (each arm's own asked set):      median ratio {np.median(r_arm):.4f}  "
  f"[bar 2.00 -> does not fire]")
P(f"   the two readings of one quantity differ by {np.median(r_pop) - np.median(r_arm):+.4f}")

txt = "\n".join(out); open("u42_addendum.txt", "w").write(txt); print(txt)
