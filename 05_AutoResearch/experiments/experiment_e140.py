"""E140 — agenda 94.3 AUDIT (exploratory): within- vs between-region split of the 2014 -> 2024 level-persistence family.
Registered 2026-11-19 BEFORE running. No keep/discard, no prediction (most region-demeaned values were SEEN as run-file
secondaries). New: one uniform function, a reproduction check per row, a 2,000-draw country-bootstrap CI on each
within-region r (demeaning recomputed inside each draw, seed 140), the between-region r on region means, and the
registered classification (rows with r_u >= +0.30): TRAIT iff within r >= +0.30 and CI lower > 0; GEOGRAPHY iff within
r < +0.15; MIXED otherwise. Run: python3 experiment_e140.py (after E139 has run).
"""
import re
import numpy as np
import pandas as pd

from harness import Findex

SEED, N_BOOT, BAR = 140, 2000, 0.30
W4 = [2014, 2017, 2021, 2024]
rng = np.random.default_rng(SEED)
LAB = {"gender": ("men", "women"), "education": ("secondary edu or more", "prim edu or less"),
       "age_cat": ("age 25+", "ages 15-24"), "laborforce": ("in laborforce", "out of laborforce")}
ROWS = [("E110", "laborforce", "fin24aP"), ("E111", "education", "fin24aP"), ("E112", "age_cat", "fin24aP"),
        ("E120", "laborforce", "borrow_any_t_d"), ("E123", "education", "g20_any"), ("E124", "laborforce", "g20_any"),
        ("E125", "age_cat", "g20_any"), ("E127", "education", "borrow_any_t_d"), ("E128", "age_cat", "borrow_any_t_d"),
        ("E129", "education", "fin22b"), ("E132", "gender", "borrow_any_t_d"), ("E133", "gender", "fin24aP"),
        ("E134", "gender", "g20_any"), ("E135", "gender", "fin22b"), ("E137", "gender", "fin32"),
        ("E138", "laborforce", "fin32"), ("E139", "age_cat", "fin32")]

F = pd.read_csv("findings.tsv", sep="\t", dtype=str)
REGRU = {}
for eid, _, _ in ROWS:
    row = F[F["id"] == eid]
    if len(row):
        REGRU[eid] = float(row.iloc[0]["r_u"].split()[0])
if "E139" not in REGRU:
    m = re.search(r"r_u ([+-]\d\.\d+) \[", open("e139_run.txt").read())
    REGRU["E139"] = float(m.group(1))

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


def within(x, y, reg):
    d = lambda v: v - v.groupby(reg.values).transform("mean").values
    return ru(d(pd.Series(np.asarray(x, float))), d(pd.Series(np.asarray(y, float))))


def between(x, y, reg):
    df = pd.DataFrame({"x": np.asarray(x, float), "y": np.asarray(y, float), "r": reg.values})
    mm = df.groupby("r")[["x", "y"]].mean()
    return ru(mm["x"], mm["y"]), len(mm)


def gap(ax, col):
    g = grp[grp["group"] == ax]
    hi, lo = LAB[ax]
    piv = lambda k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                    values=col).reindex(columns=W4) * 100
    TI, TO = piv(hi), piv(lo)
    idx = TI.index.union(TO.index)
    TI, TO = TI.reindex(idx), TO.reindex(idx)
    ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
    subc = set(L[(L["axis"] == ax) & L["sub"]]["economy"])
    S = sorted(s for s in idx[ok] if s not in subc)
    return pd.DataFrame({y: logit(TI.loc[S, y]) - logit(TO.loc[S, y]) for y in W4}, index=S)


print("=" * 112)
print("E140 — within- vs between-region split of the 2014 -> 2024 level-persistence family (AUDIT, exploratory)")
print("=" * 112)
out = []
for eid, ax, col in ROWS:
    G = gap(ax, col)
    S = G.index.values
    reg = REG.loc[S]
    x, y = G[2014], G[2024]
    r_u = ru(x, y)
    r_in = within(x, y, reg)
    r_bt, nreg = between(x, y, reg)
    bs = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(S), len(S))
        rr = reg.iloc[i].reset_index(drop=True)
        # a draw where a region has one economy contributes a zero row after demeaning; kept (uniform rule)
        bs.append(within(x.iloc[i].values, y.iloc[i].values, rr))
    lo_, hi_ = float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))
    rep = abs(r_u - REGRU[eid]) <= 0.005
    if r_u < BAR:
        cls = "not persistent"
    elif r_in >= BAR and lo_ > 0:
        cls = "TRAIT"
    elif r_in < 0.15:
        cls = "GEOGRAPHY"
    else:
        cls = "MIXED"
    out.append(dict(id=eid, axis=ax, item=col, n=len(S), regions=nreg, r_u=round(r_u, 3),
                    r_u_registered=REGRU[eid], reproduced=rep, r_within=round(r_in, 3), ci_lo=round(lo_, 3),
                    ci_hi=round(hi_, 3), r_between=round(r_bt, 3), cls=cls))
    print(f"{eid} {ax:10s} {col:15s} n {len(S):3d} reg {nreg}  r_u {r_u:+.3f} (reg {REGRU[eid]:+.3f} "
          f"{'ok' if rep else 'MISMATCH'})  within {r_in:+.3f} [{lo_:+.3f},{hi_:+.3f}]  between {r_bt:+.3f}  -> {cls}")

T = pd.DataFrame(out)
T.to_csv("e140_cells.csv", index=False)
print("\nTALLY (registered classification, rows with r_u >= +0.30):")
print(T["cls"].value_counts().to_string())
print("\nby axis (cls counts):")
print(pd.crosstab(T["axis"], T["cls"]).to_string())
print("\nmedian within-region r by axis (all rows):")
print(T.groupby("axis")["r_within"].median().round(3).to_string())
pers = T[T["r_u"] >= BAR]
print(f"\npersistent rows {len(pers)}: median r_u {pers['r_u'].median():+.3f}, median within {pers['r_within'].median():+.3f}"
      f", median between {pers['r_between'].median():+.3f}")
print(f"reproduction: {int(T['reproduced'].sum())} of {len(T)} rows within 0.005 of the registered r_u; mismatches "
      f"{T.loc[~T['reproduced'], 'id'].tolist()}")
print("\nwrote e140_cells.csv")
