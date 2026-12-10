"""v16 distillation audit arithmetic (B43 clause a) — NOT an experiment, earns nothing, no bar.
Reconciles two committed 2024 same-wave numbers on E98's education x age_cat pair:
  U53 (micro, 55 economies clearing M2 on all five cells): r_u(G_edu, G_age) = -0.272
  E100 SEC6 (country file, the full 65-economy pair set):   r_u(G_edu, G_age) = +0.114
Question: is the difference the 10 sub-M2 economies E100's B51 leg named? 2024 only (no earlier-wave
same-wave r is computed, so agenda item 53.1 is not peeked)."""
import numpy as np
from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less"), "age_cat": ("age 25+", "ages 15-24")}
COL = "account_t_d"
SUBM2 = ["Albania", "Armenia", "Bulgaria", "Georgia", "Kazakhstan", "Moldova", "North Macedonia",
         "Russian Federation", "Serbia", "Ukraine"]
fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
HEAD = dev.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS)
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
lg = lambda p: np.log(np.clip(p, .005, .995) / (1 - np.clip(p, .005, .995)))
G, SETS = {}, {}
for ax, (a, d) in AXES.items():
    g = grp[grp["group"] == ax]
    A = g[g["group2"] == a].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS)
    D = g[g["group2"] == d].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS)
    ok = HEAD.notna().all(1) & A.reindex(HEAD.index).notna().all(1) & D.reindex(HEAD.index).notna().all(1) \
        & POP.reindex(HEAD.index).notna()
    SETS[ax] = set(HEAD.index[ok])
    G[ax] = (lg(A[2024]) - lg(D[2024]))
S = sorted(SETS["education"] & SETS["age_cat"])
def rw(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return np.average((x-mx)*(y-my), weights=w) / np.sqrt(np.average((x-mx)**2, weights=w)*np.average((y-my)**2, weights=w))
print("pair set n", len(S), "| named sub-M2 in set:", sum(s in S for s in SUBM2))
for lab, ss in [("all 65", S), ("without the 10 sub-M2", [s for s in S if s not in SUBM2]),
                ("the 10 sub-M2 only", [s for s in S if s in SUBM2])]:
    x, y, w = G["education"].loc[ss].values, G["age_cat"].loc[ss].values, POP.loc[ss].values
    print(f"{lab:24s} n {len(ss):3d}  r_u {np.corrcoef(x, y)[0,1]:+.3f}  r_w {rw(x, y, w):+.3f}"
          f"  mean G_edu {x.mean():+.2f}  mean G_age {y.mean():+.2f}")
