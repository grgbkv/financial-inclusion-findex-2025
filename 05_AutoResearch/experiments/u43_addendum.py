"""U43 POST-HOC ADDENDUM -- labelled post-hoc, EARNS NOTHING beyond the registered verdict.
Three diagnostics that the registered verdict raises and does not answer.
"""
import numpy as np
import pandas as pd

import micro
import harness

NONRESP = {7, 8, 9, 97, 98, 99}
F = ["con11", "con12", "con14", "con16", "con17", "con18"]
L = list("abcdefgh")

out = []
P = out.append
mi = micro.Micro()
md = mi.df
num = {c: pd.to_numeric(md[c], errors="coerce") for c in md.columns}


def valid(c):
    s = num[c]
    return s.notna() & ~s.isin(NONRESP)


V = {c: valid(c) for c in F}
A_F = pd.concat([V[c] for c in F], axis=1).any(axis=1)
c1 = valid("con1") & (num["con1"] == 1)
c9v = valid("con9")
c9_2 = c9v & (num["con9"] == 2)
A31 = pd.concat([valid(f"con31{x}") for x in L], axis=1).any(axis=1)

recs = []
for e, g in md.groupby("economy"):
    if A_F.loc[g.index].sum() >= 100 and all(V[c].loc[g.index].sum() >= 30 for c in F):
        recs.append(e)
QE = sorted(recs)
IDX = {e: md.index[md["economy"] == e] for e in QE}

P("=" * 100)
P("U43 POST-HOC ADDENDUM -- POST-HOC, EARNS NOTHING. Three diagnostics the verdict raises.")
P(f"{len(QE)} qualifying economies (the registered set).")
P("=" * 100)


def J(a, b, idx):
    x, y = a.loc[idx], b.loc[idx]
    u = (x | y).sum()
    return (x & y).sum() / u if u else np.nan


def row(label, a, b):
    js = [J(a, b, IDX[e]) for e in QE]
    js = [x for x in js if pd.notna(x)]
    lo = [float((a.loc[IDX[e]] & ~b.loc[IDX[e]]).sum() / max(a.loc[IDX[e]].sum(), 1)) for e in QE]
    li = [float((b.loc[IDX[e]] & ~a.loc[IDX[e]]).sum() / max(b.loc[IDX[e]].sum(), 1)) for e in QE]
    P(f"   {label:<46} median J {np.median(js):.4f}  min {min(js):.4f}  "
      f"leak_out {np.median(lo):.4f}  leak_in {np.median(li):.4f}")


# ---- 1. the routing TREE
P("")
P("-" * 100)
P("(i) THE ROUTING TREE -- U43's router and U42's router are two levels of ONE tree")
P("-" * 100)
P("   con1 is asked of ALL 144,090 respondents in all 140 economies (rate 1.000).")
row("A_F                    ~ {con1 == 1}", A_F, c1)
row("valid(con9)            ~ {con1 == 1}", c9v, c1)
row("A31 (con31a-h asked)   ~ {con9 == 2}", A31, c9_2)
row("A31                    ~ {con9 == 2} AND {con1 == 1}", A31, c9_2 & c1)
row("A31                    ~ {con1 == 1}", A31, c1)
P("   READING: con1's value 1 admits respondents to the whole con9-con23 block; con9's value 2")
P("   then routes con31 INSIDE it. Two levels, two different questions, both exact.")

# ---- 2. does the micro router reproduce the country file's 84.40pp?
P("")
P("-" * 100)
P("(ii) DOES {con1 == 1} REPRODUCE THE COUNTRY FILE'S IMPLIED 84.40pp BASE?")
P("-" * 100)
sh = []
for e in QE:
    idx = IDX[e]
    w = md.loc[idx, "wgt"]
    sh.append((e, float(c1.loc[idx].mean()), float(w[c1.loc[idx]].sum() / w.sum())))
S = pd.DataFrame(sh, columns=["economy", "unw", "wtd"])
P(f"   per-economy share of {{con1 == 1}}: unweighted median {S['unw'].median()*100:.2f}pp "
  f"[{S['unw'].min()*100:.2f}, {S['unw'].max()*100:.2f}]")
P(f"                                       weighted   median {S['wtd'].median()*100:.2f}pp "
  f"[{S['wtd'].min()*100:.2f}, {S['wtd'].max()*100:.2f}]")
f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024]
pop = dev.set_index("countrynewwb")["pop_adult"]
mm = S[S["economy"].isin(pop.index)].copy()
mm["pop"] = pop.reindex(mm["economy"]).values
agg = float(np.average(mm["wtd"], weights=mm["pop"]) * 100)
P(f"   POPULATION-WEIGHTED across the {len(mm)} qualifying economies that are also in pan_dev: "
  f"{agg:.2f}pp")
P(f"   the country file's implied base for the seven columns (item 29.8 / E78x): 84.40pp")
P(f"   gap: {agg - 84.40:+.2f}pp")

# ---- 3. the con16 anomaly -- what routes con16?
P("")
P("-" * 100)
P("(iii) THE con16 ANOMALY -- CLAIM B's bar PASSED at median 0.9800 while its magnitude")
P("      companions (min 0.4066, 64.5% of cells clearing) say con16 sits on a NARROWER base.")
P("      What routes con16 itself?  Same candidate ranking, target = valid(con16).")
P("-" * 100)
skip = {"economy", "wgt", "wpid_random", "year", "economycode", "regionwb", "con16", "pop_adult", "age"}
cands = {}
for c in md.columns:
    if c in skip:
        continue
    s = num[c]
    core = sorted(v for v in s.dropna().unique() if v not in NONRESP)
    if len(core) < 2 or len(core) > 12:
        continue
    v = valid(c)
    for val in core:
        cands[f"{c} == {int(val)}"] = v & (s == val)
        cands[f"{c} != {int(val)}"] = v & (s != val)
tgt = V["con16"]
scored = []
for nm, mask in cands.items():
    js = [J(tgt, mask, IDX[e]) for e in QE]
    js = [x for x in js if pd.notna(x)]
    if len(js) >= 30:
        scored.append((float(np.median(js)), nm))
scored.sort(reverse=True)
P(f"   {len(scored)} candidates scored. TOP FIVE against valid(con16):")
for m, nm in scored[:5]:
    mask = cands[nm]
    lo = np.median([float((tgt.loc[IDX[e]] & ~mask.loc[IDX[e]]).sum() / max(tgt.loc[IDX[e]].sum(), 1)) for e in QE])
    li = np.median([float((mask.loc[IDX[e]] & ~tgt.loc[IDX[e]]).sum() / max(mask.loc[IDX[e]].sum(), 1)) for e in QE])
    P(f"      {nm:<26} median J {m:.4f}   leak_out {lo:.4f}   leak_in {li:.4f}")
P("   con16's per-economy valid rate: median "
  f"{np.median([float(tgt.loc[IDX[e]].mean()) for e in QE]):.4f} against 0.853-0.858 for the other five.")

txt = "\n".join(out)
open("u43_addendum.txt", "w").write(txt)
print(txt)
