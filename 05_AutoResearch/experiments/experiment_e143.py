"""E143 — agenda 97.1 AUDIT (exploratory): B51-sensitivity tally across the 18-row 2014 -> 2024 level-persistence
family (E140's 17 rows + E141). Registered 2026-11-22 BEFORE running. No keep/discard, no prediction (several
with-sub values SEEN as run-file secondaries). For each row: r_u on S (B51 sub-100 removed) vs S0 (re-included);
2,000-draw bootstrap CI on r_u(S0) (seed 143); most influential re-included economy.
Class among persistent rows (r_u(S) >= +0.30) with >= 1 re-included economy: ROBUST iff r_u(S0) >= +0.30 and CI
lower > 0; SENSITIVE iff r_u(S0) < +0.15; ATTENUATED otherwise. Run: python3 experiment_e143.py
"""
import numpy as np
import pandas as pd

from harness import Findex

SEED, N_BOOT, BAR = 143, 2000, 0.30
W4 = [2014, 2017, 2021, 2024]
rng = np.random.default_rng(SEED)
LAB = {"gender": ("men", "women"), "education": ("secondary edu or more", "prim edu or less"),
       "age_cat": ("age 25+", "ages 15-24"), "laborforce": ("in laborforce", "out of laborforce")}
ROWS = [("E110", "laborforce", "fin24aP"), ("E111", "education", "fin24aP"), ("E112", "age_cat", "fin24aP"),
        ("E120", "laborforce", "borrow_any_t_d"), ("E123", "education", "g20_any"), ("E124", "laborforce", "g20_any"),
        ("E125", "age_cat", "g20_any"), ("E127", "education", "borrow_any_t_d"), ("E128", "age_cat", "borrow_any_t_d"),
        ("E129", "education", "fin22b"), ("E132", "gender", "borrow_any_t_d"), ("E133", "gender", "fin24aP"),
        ("E134", "gender", "g20_any"), ("E135", "gender", "fin22b"), ("E137", "gender", "fin32"),
        ("E138", "laborforce", "fin32"), ("E139", "age_cat", "fin32"), ("E141", "education", "fin32")]
REF = pd.read_csv("e140_cells.csv").set_index("id")["r_u"].to_dict()
REF["E141"] = 0.517

fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
L = pd.read_csv("e99_cells_listing.csv")


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def gaps(ax, col):
    g = grp[grp["group"] == ax]
    hi, lo = LAB[ax]
    piv = lambda k: g[g["group2"] == k].pivot_table(index="countrynewwb", columns="year",
                                                    values=col).reindex(columns=W4) * 100
    TI, TO = piv(hi), piv(lo)
    idx = TI.index.union(TO.index)
    TI, TO = TI.reindex(idx), TO.reindex(idx)
    ok = TI.notna().all(axis=1) & TO.notna().all(axis=1) & POP.reindex(idx).notna()
    S0 = sorted(idx[ok])
    subc = set(L[(L["axis"] == ax) & L["sub"]]["economy"])
    S = [s for s in S0 if s not in subc]
    G0 = pd.DataFrame({y: logit(TI.loc[S0, y]) - logit(TO.loc[S0, y]) for y in W4}, index=S0)
    return G0, S, [s for s in S0 if s in subc]


print("=" * 118)
print("E143 — B51-sensitivity tally across the 18-row 2014 -> 2024 level-persistence family (AUDIT, exploratory)")
print("=" * 118)
out = []
for eid, ax, col in ROWS:
    G0, S, SUB = gaps(ax, col)
    rS = ru(G0.loc[S, 2014], G0.loc[S, 2024])
    rep = abs(rS - REF[eid]) <= 0.005
    if not SUB:
        out.append(dict(id=eid, axis=ax, item=col, n_S=len(S), n_sub=0, r_u_S=round(rS, 3), reproduced=rep,
                        r_u_S0=round(rS, 3), ci_lo=np.nan, ci_hi=np.nan, diff=0.0, top_sub="", top_sub_shift=np.nan,
                        sub_gap_sd_ratio=np.nan, cls="B51 not engaged" if rS >= BAR else "not persistent"))
        print(f"{eid} {ax:10s} {col:15s} n {len(S):3d} +0   r_u(S) {rS:+.3f} ({'ok' if rep else 'MISMATCH'})  B51 not engaged")
        continue
    x0, y0 = G0[2014], G0[2024]
    r0 = ru(x0, y0)
    arr = np.arange(len(G0))
    bs = [ru(x0.iloc[i], y0.iloc[i]) for i in (rng.integers(0, len(arr), len(arr)) for _ in range(N_BOOT))]
    lo_, hi_ = float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))
    shift = {s: ru(x0.drop(s), y0.drop(s)) - r0 for s in SUB}
    top = max(shift, key=lambda k: abs(shift[k]))
    # noise diagnostic: spread of the 2014->2024 change in the sub-100 economies vs the kept set
    dS, dSub = (G0.loc[S, 2024] - G0.loc[S, 2014]).std(), (G0.loc[SUB, 2024] - G0.loc[SUB, 2014]).std()
    ratio = float(dSub / dS) if len(SUB) > 1 else np.nan
    if rS < BAR:
        cls = "not persistent"
    elif r0 >= BAR and lo_ > 0:
        cls = "ROBUST"
    elif r0 < 0.15:
        cls = "SENSITIVE"
    else:
        cls = "ATTENUATED"
    out.append(dict(id=eid, axis=ax, item=col, n_S=len(S), n_sub=len(SUB), r_u_S=round(rS, 3), reproduced=rep,
                    r_u_S0=round(r0, 3), ci_lo=round(lo_, 3), ci_hi=round(hi_, 3), diff=round(r0 - rS, 3),
                    top_sub=top, top_sub_shift=round(shift[top], 3), sub_gap_sd_ratio=round(ratio, 2), cls=cls))
    print(f"{eid} {ax:10s} {col:15s} n {len(S):3d} +{len(SUB):<2d} r_u(S) {rS:+.3f} ({'ok' if rep else 'MISMATCH'})  "
          f"r_u(S0) {r0:+.3f} [{lo_:+.3f},{hi_:+.3f}]  diff {r0 - rS:+.3f}  top {top} ({shift[top]:+.3f})  "
          f"sd-ratio {ratio:.2f}  -> {cls}")

T = pd.DataFrame(out)
T.to_csv("e143_cells.csv", index=False)
print("\nTALLY:")
print(T["cls"].value_counts().to_string())
print("\nby axis:")
print(pd.crosstab(T["axis"], T["cls"]).to_string())
eng = T[T["n_sub"] > 0]
print(f"\nrows with B51 engaged {len(eng)}: median diff {eng['diff'].median():+.3f}; diff < 0 in {int((eng['diff'] < 0).sum())} "
      f"of {len(eng)}; median sd-ratio (sub-100 change spread / kept-set change spread) {eng['sub_gap_sd_ratio'].median():.2f}")
print(f"by axis median diff: {eng.groupby('axis')['diff'].median().round(3).to_dict()}")
print(f"reproduction: {int(T['reproduced'].sum())} of {len(T)}; mismatches {T.loc[~T['reproduced'], 'id'].tolist()}")
print("\nwrote e143_cells.csv")
