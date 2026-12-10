"""E142 — agenda 97.2 AUDIT (exploratory): E140's within- vs between-region rule applied to E141 (education x fin32).
Registered 2026-11-22 BEFORE running. No keep/discard, no prediction (point value +0.315 SEEN in e141_run.txt SEC5).
New: 2,000-draw country-bootstrap CI on the within-region r (seed 142), between-region r, class; 18-row tally.
Class (E140's): r_u >= +0.30 -> TRAIT iff within >= +0.30 and CI lower > 0; GEOGRAPHY iff within < +0.15; else MIXED.
Run: python3 experiment_e142.py
"""
import numpy as np
import pandas as pd

from harness import Findex

SEED, N_BOOT, BAR = 142, 2000, 0.30
W4 = [2014, 2017, 2021, 2024]
rng = np.random.default_rng(SEED)
AX, COL, HI_, LO_ = "education", "fin32", "secondary edu or more", "prim edu or less"
REG_RU = 0.517

fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]
L = pd.read_csv("e99_cells_listing.csv")


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def within(x, y, reg):  # E140 verbatim
    d = lambda v: v - v.groupby(reg.values).transform("mean").values
    return ru(d(pd.Series(np.asarray(x, float))), d(pd.Series(np.asarray(y, float))))


def between(x, y, reg):  # E140 verbatim
    df = pd.DataFrame({"x": np.asarray(x, float), "y": np.asarray(y, float), "r": reg.values})
    mm = df.groupby("r")[["x", "y"]].mean()
    return ru(mm["x"], mm["y"]), len(mm)


g = grp[grp["group"] == AX]
piv = lambda k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                values=COL).reindex(columns=W4) * 100
TI, TO = piv(HI_), piv(LO_)
idx = TI.index.union(TO.index)
TI, TO = TI.reindex(idx), TO.reindex(idx)
ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
subc = set(L[(L["axis"] == AX) & L["sub"]]["economy"])
S = sorted(s for s in idx[ok] if s not in subc)
G = pd.DataFrame({y: logit(TI.loc[S, y]) - logit(TO.loc[S, y]) for y in W4}, index=S)
x, y = G[2014], G[2024]
reg = REG.loc[S]

print("=" * 104)
print("E142 — E140's within/between-region rule on E141 (education x fin32, 2014 -> 2024) — AUDIT, exploratory")
print("=" * 104)
r_u = ru(x, y)
print(f"set n {len(S)}; regions {reg.nunique()}; economies per region: {reg.value_counts().to_dict()}")
print(f"reproduction: r_u {r_u:+.3f} vs registered {REG_RU:+.3f} -> {'ok' if abs(r_u - REG_RU) <= 0.005 else 'MISMATCH'}")
r_in = within(x, y, reg)
r_bt, nreg = between(x, y, reg)
bs = []
for _ in range(N_BOOT):
    i = rng.integers(0, len(S), len(S))
    bs.append(within(x.iloc[i].values, y.iloc[i].values, reg.iloc[i].reset_index(drop=True)))
lo_, hi_ = float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))
cls = ("not persistent" if r_u < BAR else "TRAIT" if (r_in >= BAR and lo_ > 0) else
       "GEOGRAPHY" if r_in < 0.15 else "MIXED")
print(f"within-region r {r_in:+.3f} [{lo_:+.3f}, {hi_:+.3f}]  (share of draws >= +0.30: {np.mean(np.array(bs) >= BAR):.0%}; "
      f"> 0: {np.mean(np.array(bs) > 0):.0%})")
print(f"between-region r (on {nreg} region means) {r_bt:+.3f}")
print(f"CLASS (E140 rule): {cls}")

# secondary: weighted within-region r (pop_adult weights; region means weighted)
W = POP.loc[S]
dmw = lambda v: v - v.groupby(reg).transform(lambda s: np.average(s, weights=W.loc[s.index]))
print(f"SEC1 weighted within-region r (pop_adult, weighted region means) {rw(dmw(x), dmw(y), W):+.3f}")
# secondary: leave-one-region-out within r
print("SEC2 leave-one-region-out within r: " + "; ".join(
    f"{rg} {within(x[reg != rg], y[reg != rg], reg[reg != rg]):+.3f}" for rg in sorted(reg.unique())))

T = pd.read_csv("e140_cells.csv")
T = pd.concat([T, pd.DataFrame([dict(id="E141", axis=AX, item=COL, n=len(S), regions=nreg, r_u=round(r_u, 3),
                                      r_u_registered=REG_RU, reproduced=abs(r_u - REG_RU) <= 0.005,
                                      r_within=round(r_in, 3), ci_lo=round(lo_, 3), ci_hi=round(hi_, 3),
                                      r_between=round(r_bt, 3), cls=cls)])], ignore_index=True)
T.to_csv("e142_cells.csv", index=False)
print("\nSEC3 18-row family tally (E140's 17 + E141):")
print(T["cls"].value_counts().to_string())
print(pd.crosstab(T["axis"], T["cls"]).to_string())
print("\nfin32 column (axis: r_u / within [CI] / class):")
for _, r in T[T["item"] == "fin32"].iterrows():
    print(f"  {r['axis']:10s} {r['r_u']:+.3f} / {r['r_within']:+.3f} [{r['ci_lo']:+.3f},{r['ci_hi']:+.3f}] / {r['cls']}")
print("\nwrote e142_cells.csv")
