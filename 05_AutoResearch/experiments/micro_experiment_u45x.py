"""U45x -- EXPLORATORY: map the `con1` FORK, and check the join against what is already on disk.

Registered 2026-09-21 as EXPLORATORY (peek rule, 2026-07-11).  It earns nothing and binds
nothing.  Run BEFORE U45's registration so that U45's family rule is chosen with the map in
view rather than guessed.

LEG 1  B30 clause 1 + addendum -- print `con1`'s observed value set and its per-economy
       non-null rate, and DERIVE the two arm masks from the observed values.  State which
       value is affirmative and why.
LEG 2  Arm assignment of all 52 micro `con` columns, by TRANSITIVE CLOSURE over U44's
       committed router map (`u44_columns.csv`) back to a root, cross-checked against a
       direct micro purity rule.  Disagreements listed.
LEG 3  AGENDA ITEM 35.1, executed as a check rather than as a tool: the join of the arm
       labels against `e78_screen.csv`'s COMMITTED classes.  DECLARED PEEKED.  It is
       readable from two committed CSVs -- exactly E80x's situation -- and the point of item
       35.1 is that the loop should look BEFORE it registers.  Nothing in U45's bars touches
       it.
"""
import numpy as np
import pandas as pd

import micro

out = []
P = out.append

M = micro.Micro()
df = M.df
CON = [c for c in df.columns if c.startswith("con")]

P("=" * 104)
P("U45x -- EXPLORATORY map of the `con1` FORK.  Earns nothing; binds nothing (peek rule).")
P(f"micro 2024, {len(df):,} respondents, {df['economy'].nunique()} economies, {len(CON)} `con` columns")
P("=" * 104)

# ------------------------------------------------------------------ LEG 1 (B30)
P("")
P("-" * 104)
P("LEG 1 -- B30 clause 1 and the B30 addendum: the OBSERVED value set, and the DIRECTION")
P("-" * 104)
vs = sorted(df["con1"].dropna().unique())
P(f"   con1 observed value set                : {vs}")
P(f"   dtype                                  : {df['con1'].dtype}")
nn = df["con1"].notna()
P(f"   non-null respondents                   : {int(nn.sum()):,} of {len(df):,} "
  f"({nn.mean():.1%})")
per_ec = df.groupby("economy")["con1"].apply(lambda s: s.notna().mean())
P(f"   per-economy non-null rate              : median {per_ec.median():.4f} "
  f"[{per_ec.min():.4f}, {per_ec.max():.4f}]  economies with ANY: "
  f"{int((per_ec > 0).sum())}")
P("")
P("   value counts (unweighted, pooled):")
vc = df["con1"].value_counts(dropna=False).sort_index(key=lambda i: i.astype(str))
for k, v in vc.items():
    P(f"      {str(k):<8} {v:>9,}  ({v/len(df):>6.1%})")
P("")
P("   B30 addendum -- WHICH VALUE IS AFFIRMATIVE, derived and not assumed.  U44's ranking")
P("   returned `con1 == 1` as the router of the nine-column block and `con1 != 1` / `con1 == 2`")
P("   as the router of the DISJOINT con2a-con2g block.  The two arms are therefore defined")
P("   BY THE OBSERVED ROUTING, not by a coding convention:")
P("      ARM A  = {con1 == 1}      ARM B  = {con1 != 1 and con1 is not null}")
armA = df["con1"] == 1
armB = nn & (df["con1"] != 1)
P(f"      pooled unweighted: arm A {int(armA.sum()):,}  arm B {int(armB.sum()):,}  "
  f"null {int((~nn).sum()):,}")
wA = df.loc[armA, "wgt"].sum()
wB = df.loc[armB, "wgt"].sum()
P(f"      pooled weighted share of the ASKED set: arm A {wA/(wA+wB):.4f}  arm B {wB/(wA+wB):.4f}")

P("")
P("   per-economy arm B share (weighted, of the asked set) -- the ROUTING RATE:")
rows = []
for e, g in df[nn].groupby("economy"):
    w = g["wgt"]
    b = (g["con1"] != 1).astype(float)
    rows.append({"economy": e, "n_asked": len(g),
                 "nA": int((g["con1"] == 1).sum()), "nB": int((g["con1"] != 1).sum()),
                 "p_B": float(np.average(b, weights=w))})
R = pd.DataFrame(rows).sort_values("p_B")
R.to_csv("u45x_arms.csv", index=False)
P(f"      economies fielding con1                : {len(R)}")
P(f"      p_B: median {R['p_B'].median():.4f}  mean {R['p_B'].mean():.4f}  "
  f"[{R['p_B'].min():.4f}, {R['p_B'].max():.4f}]")
P(f"      economies with BOTH arms >= 100 unweighted respondents (the U45 gate): "
  f"{int(((R['nA'] >= 100) & (R['nB'] >= 100)).sum())}")
P(f"         failing on arm A only: {int(((R['nA'] < 100) & (R['nB'] >= 100)).sum())}   "
  f"arm B only: {int(((R['nA'] >= 100) & (R['nB'] < 100)).sum())}   "
  f"both: {int(((R['nA'] < 100) & (R['nB'] < 100)).sum())}")
P("      the five smallest and five largest arm-B shares:")
for _, r in pd.concat([R.head(5), R.tail(5)]).iterrows():
    P(f"         {r['economy']:<28} p_B {r['p_B']:.4f}   nA {int(r['nA']):>5}  nB {int(r['nB']):>5}")

# ------------------------------------------------------------------ LEG 2
P("")
P("-" * 104)
P("LEG 2 -- ARM ASSIGNMENT of all 52 micro `con` columns, by TRANSITIVE CLOSURE over U44's")
P("         committed router map, cross-checked against a direct micro purity rule")
P("-" * 104)
U44 = pd.read_csv("u44_columns.csv").set_index("target")


def parse(pred):
    """U44's predicates are `<col> <op> <val>` or `ALL respondents` or `-`."""
    if not isinstance(pred, str) or pred in ("-", "ALL respondents"):
        return None
    parts = pred.split()
    if len(parts) != 3:
        return None
    return parts[0], parts[1], parts[2]


def root_arm(col, seen=None):
    """Walk the router map to a root; return 'A' / 'B' / 'other-root' / 'unresolved'."""
    seen = seen or set()
    if col in seen:
        return "cycle"
    seen.add(col)
    if col not in U44.index:
        return "unresolved"
    pred = U44.loc[col, "top"]
    p = parse(pred)
    if p is None:
        return "ROOT" if pred == "ALL respondents" else "unresolved"
    pcol, op, val = p
    if pcol == "con1":
        if (op, val) == ("==", "1"):
            return "A"
        return "B"                      # `!= 1` or `== 2`
    if pcol == "internet_use":
        return "internet"
    return root_arm(pcol, seen)


assign = []
for c in CON:
    a = root_arm(c)
    # direct micro purity check: of this column's own asked set, what share sits in arm A?
    m = df[c].notna()
    if m.sum() == 0:
        pur = np.nan
    else:
        w = df.loc[m, "wgt"]
        pur = float(np.average((df.loc[m, "con1"] == 1).astype(float), weights=w))
    direct = "A" if pur >= 0.95 else ("B" if pur <= 0.05 else "mixed")
    assign.append({"col": c, "u44_top": U44.loc[c, "top"] if c in U44.index else "-",
                   "closure_arm": a, "purity_A": pur, "direct_arm": direct,
                   "n_asked": int(m.sum()),
                   "agree": (a == direct) or (a in ("ROOT", "internet", "unresolved"))})
A = pd.DataFrame(assign)
A.to_csv("u45x_assign.csv", index=False)
P(f"   {'col':<10} {'u44 top router':<20} {'closure':<12} {'purity_A':>9} {'direct':<8} "
  f"{'n_asked':>9}")
for _, r in A.iterrows():
    pu = f"{r['purity_A']:.4f}" if pd.notna(r["purity_A"]) else "   na"
    P(f"   {r['col']:<10} {str(r['u44_top']):<20} {r['closure_arm']:<12} {pu:>9} "
      f"{r['direct_arm']:<8} {r['n_asked']:>9,}")
P("")
cnt = A["closure_arm"].value_counts()
P("   closure assignment counts: " + "  ".join(f"{k}={v}" for k, v in cnt.items()))
bad = A[~A["agree"]]
P(f"   DISAGREEMENTS between closure and the direct purity rule: {len(bad)}")
for _, r in bad.iterrows():
    P(f"      {r['col']:<10} closure {r['closure_arm']:<12} direct {r['direct_arm']:<8} "
      f"purity_A {r['purity_A']:.4f}")

# ------------------------------------------------------------------ LEG 3 (item 35.1)
P("")
P("-" * 104)
P("LEG 3 -- AGENDA ITEM 35.1 executed as a CHECK: the join of arm labels against E78's")
P("         COMMITTED classes in `e78_screen.csv`.  DECLARED PEEKED; earns nothing; nothing")
P("         in U45's registered bars touches it.")
P("-" * 104)
try:
    S = pd.read_csv("e78_screen.csv")
    arm_of = dict(zip(A["col"], A["closure_arm"]))

    def base(col):
        """Country columns carry letter suffixes the micro file does not (con3g -> con3)."""
        for k in sorted(arm_of, key=len, reverse=True):
            if col == k or (col.startswith(k) and not col[len(k):len(k)+1].isdigit()):
                return k
        return None

    S["micro_base"] = S["item"].map(base)
    S["arm"] = S["micro_base"].map(arm_of)
    S = S[S["testable"] & S["arm"].notna()]
    P(f"   E78 screen rows joined to an arm: {len(S)} "
      f"({S['item'].nunique()} country items x {S['anchor'].nunique()} anchors)")
    P("")
    P(f"   {'arm':<12} {'items':>6} {'cells':>6} {'mean r_w':>10} {'mean r_u':>10} "
      f"{'counter-moving cells':>22}")
    for a, g in S.groupby("arm"):
        cm = (g["klass"] == "counter-moving").sum()
        P(f"   {a:<12} {g['item'].nunique():>6} {len(g):>6} {g['r_w'].mean():>10.4f} "
          f"{g['r_u'].mean():>10.4f} {cm:>16} ({cm/len(g):>5.1%})")
    P("")
    P("   class distribution by arm:")
    ct = pd.crosstab(S["arm"], S["klass"])
    P("   " + ct.to_string().replace("\n", "\n   "))
    P("")
    P("   PER-ANCHOR mean r_w by arm:")
    for anc, g in S.groupby("anchor"):
        line = "  ".join(f"{a} {gg['r_w'].mean():+.4f}" for a, gg in g.groupby("arm"))
        P(f"      {anc:<16} {line}")
except Exception as e:                                        # pragma: no cover
    P(f"   [could not join: {e}]")

P("")
P("-" * 104)
P("WHAT THIS PASS DOES NOT DO")
P("-" * 104)
P("   It computes no comparison between the arms' POPULATIONS (U45 Claim A) and no")
P("   correlation between the routing rate and any anchor (U45 Claim B).  Both are")
P("   registered in RESEARCH_LOG.md before this file was written and neither is readable")
P("   from anything printed above.")

txt = "\n".join(out)
open("u45x_run.txt", "w").write(txt)
print(txt)
