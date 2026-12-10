"""U40 ADDENDUM — POST-HOC, earns nothing (B31/B26). Written AFTER the registered verdict
(KEEP) because the registered PRIMARY is a MEDIAN across items and a median is a rank
aggregator: it is insensitive to a minority of failing cells by construction. This addendum
prints magnitude-sensitive aggregators of the same numbers, and hunts the two asked sets the
registered bases do not match.
"""
import numpy as np
import pandas as pd

import micro

R = pd.read_csv("u40_items.csv")
V = R.dropna(subset=["J_med"])

print("=" * 100)
print("U40 ADDENDUM (POST-HOC — earns nothing; the registered verdict stands as run)")
print("=" * 100)

print("\n-- 1. THE REGISTERED PRIMARY IS A RANK AGGREGATOR. Same 14 numbers, four aggregators --")
print(f"   median of item medians (REGISTERED PRIMARY) = {V['J_med'].median():.4f}   -> passes 0.95")
print(f"   mean   of item medians                      = {V['J_med'].mean():.4f}")
print(f"   minimum item median                         = {V['J_med'].min():.4f}  ({V.loc[V['J_med'].idxmin(),'item']})")
print(f"   items at J_med >= 0.95                      = {int((V['J_med']>=0.95).sum())} of {len(V)}")

cells = []
for it in V["item"]:
    P = pd.read_csv(f"u40_{it}.csv")
    cells.append(P.assign(item=it))
C = pd.concat(cells)
print(f"   ITEM x ECONOMY cells at J >= 0.95           = {int((C['J']>=0.95).sum())} of {len(C)} "
      f"= {100*(C['J']>=0.95).mean():.1f}%")
print(f"   cell-level median J = {C['J'].median():.4f}; p10 = {C['J'].quantile(.10):.4f}; "
      f"min = {C['J'].min():.4f}")
print("   The registered primary reads 1.0000 while 5 of 14 items and "
      f"{int((C['J']<0.95).sum())} of {len(C)} cells are below the bar.")

print("\n-- 2. THE DIRECTION OF THE MISS, per family (this is U39's lesson re-measured) --")
for fam, lbl in (("A_fiaccount", "base = fiaccount_t_d"),
                 ("B_unbanked", "base = 1 - fiaccount_t_d"),
                 ("C_wage", "base = fin32")):
    sub = V[V["family"] == fam]
    print(f"   {fam:<12} {lbl:<26} leak_in {sub['leak_in'].min():.4f}-{sub['leak_in'].max():.4f} "
          f"| leak_out {sub['leak_out'].min():.4f}-{sub['leak_out'].max():.4f}")
print("   leak_in  > 0 with leak_out = 0  =>  the ASKED SET IS STRICTLY NARROWER than the base.")
print("   U39's `con` result was the mirror: leak_in = 0 with the asked set strictly WIDER.")

m = micro.Micro()
df = m.df

def jac(g, asked, cand):
    a, b = asked.fillna(False), cand.fillna(False)
    u = int((a | b).sum())
    return (int((a & b).sum()) / u) if u else np.nan

print("\n-- 3. HUNT: what set IS asked fin5 / fin6 / fin9a / fin9b? --")
num = lambda c: pd.to_numeric(df[c], errors="coerce")
CANDS = {
    "account_fin==1":            num("account_fin") == 1,
    "account==1":                num("account") == 1,
    "account_fin==1 & account_mob!=1": (num("account_fin") == 1) & (num("account_mob") != 1),
    "account_fin==1 & fin4_like": (num("account_fin") == 1),
    "dig_account==1":            num("dig_account") == 1,
}
for item in ("fin5", "fin9a"):
    print(f"   {item}:")
    for name, mask in CANDS.items():
        per = []
        for ec, g in df.groupby("economy"):
            asked = num(item).reindex(g.index).notna()
            cand = mask.reindex(g.index)
            if int(asked.sum()) < 30 or int(cand.fillna(False).sum()) < 30:
                continue
            per.append(jac(g, asked, cand))
        if per:
            print(f"      {name:<34} median J = {np.median(per):.4f}  (n_ec {len(per)})")

print("\n-- 4. HUNT: what set is asked fin34c? (registered base fin32 gives J_med 0.4066) --")
W = {
    "fin32 answered (non-null)":  num("fin32").notna(),
    "fin32 == 1":                 num("fin32") == 1,
    "fin32 == 2":                 num("fin32") == 2,
    "fin34a answered":            num("fin34a").notna(),
    "fin33 answered":             num("fin33").notna(),
    "fin33 == 1":                 num("fin33") == 1,
    "receive_wages == 1":         num("receive_wages") == 1,
}
per_all = {k: [] for k in W}
for ec, g in df.groupby("economy"):
    asked = num("fin34c").reindex(g.index).notna()
    if int(asked.sum()) < 30:
        continue
    for name, mask in W.items():
        cand = mask.reindex(g.index)
        if int(cand.fillna(False).sum()) < 30:
            continue
        per_all[name].append(jac(g, asked, cand))
for name, v in per_all.items():
    if v:
        print(f"   {name:<28} median J = {np.median(v):.4f}  (n_ec {len(v)})")

print("\n-- 5. SECONDARY 2's max failure, named --")
P = pd.read_csv("u40_fin34c.csv")
P = P.reindex(P["d_pp"].abs().sort_values(ascending=False).index)
print("   fin34c, five worst economies (weighted asked share minus country fin32, pp):")
for _, r in P.head(5).iterrows():
    print(f"     {r['economy']:<22} d = {r['d_pp']:+8.3f}pp   J = {r['J']:.4f}   "
          f"|A| = {int(r['nA'])}  |B| = {int(r['nB'])}")
print("=" * 100)
