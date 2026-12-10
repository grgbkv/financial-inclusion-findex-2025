"""E144 — agenda 92.1 AUDIT (exploratory): is 2021 a WEAK WAVE across the 18-row 2014 -> 2024 level-persistence family?
Registered 2026-11-23 BEFORE running. No keep/discard, no prediction (adjacent r values SEEN in source run files).
Set and gap: E143's S (B51 sub-100 removed), logit gap, verbatim. Reproduction |r_u(14,24) - E143 r_u_S| <= 0.005.
PRIMARY (sign registered): skip contrast K = r(17,24) - (r(17,21) + r(21,24)) / 2; K > 0 = noisy-2021 signature.
Class per lens (r_u; r_w pop_adult-weighted): WEAK-2021-GENERAL iff K > 0 in >= 12 of 18 AND median K >= +0.05;
NOT-GENERAL iff K > 0 in <= 9 OR median K <= 0; MIXED otherwise; lenses disagree -> LENS-SPLIT.
Secondary: Heise quasi-simplex reliabilities rel21 = r(17,21) r(21,24) / r(17,24), rel17 = r(14,17) r(17,21) / r(14,21);
per-row 1,000-draw country bootstrap CI on K (seed 144); 2017 comparison contrast K17 = r(14,21) - (r(14,17)+r(17,21))/2.
Run: python3 experiment_e144.py
"""
import numpy as np
import pandas as pd

from harness import Findex

SEED, N_BOOT = 144, 1000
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
REF = pd.read_csv("e143_cells.csv").set_index("id")["r_u_S"].to_dict()

fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
L = pd.read_csv("e99_cells_listing.csv")


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def wr(x, y, w):
    x, y, w = np.asarray(x, float), np.asarray(y, float), np.asarray(w, float)
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def gaps(ax, col):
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


def mat(G, w):
    R = {}
    for i, a in enumerate(W4):
        for b in W4[i + 1:]:
            R[(a, b)] = wr(G[a], G[b], w)
    return R


def stats(R):
    K = R[(2017, 2024)] - (R[(2017, 2021)] + R[(2021, 2024)]) / 2
    K17 = R[(2014, 2021)] - (R[(2014, 2017)] + R[(2017, 2021)]) / 2
    rel21 = R[(2017, 2021)] * R[(2021, 2024)] / R[(2017, 2024)] if R[(2017, 2024)] > 0.05 else np.nan
    rel17 = R[(2014, 2017)] * R[(2017, 2021)] / R[(2014, 2021)] if R[(2014, 2021)] > 0.05 else np.nan
    return K, K17, rel21, rel17


print("=" * 118)
print("E144 — weak-2021-wave tally across the 18-row 2014 -> 2024 level-persistence family (AUDIT, exploratory)")
print("=" * 118)
out = []
for eid, ax, col in ROWS:
    G = gaps(ax, col)
    n = len(G)
    for lens in ("u", "w"):
        w = np.ones(n) if lens == "u" else POP.loc[G.index].values
        R = mat(G, w)
        K, K17, rel21, rel17 = stats(R)
        bs = []
        for _ in range(N_BOOT):
            i = rng.integers(0, n, n)
            try:
                bs.append(stats(mat(G.iloc[i], w[i]))[0])
            except Exception:
                pass
        lo_, hi_ = float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))
        rep = abs(R[(2014, 2024)] - REF[eid]) <= 0.005 if lens == "u" else None
        row = dict(id=eid, axis=ax, item=col, lens=lens, n=n, **{f"r{a % 100}_{b % 100}": round(v, 3)
                                                                   for (a, b), v in R.items()},
                   K=round(K, 3), K_lo=round(lo_, 3), K_hi=round(hi_, 3), K17=round(K17, 3),
                   rel21=round(rel21, 3) if pd.notna(rel21) else np.nan,
                   rel17=round(rel17, 3) if pd.notna(rel17) else np.nan, reproduced=rep)
        out.append(row)
        if lens == "u":
            print(f"{eid} {ax:10s} {col:15s} n {n:3d}  r(14,24) {R[(2014, 2024)]:+.3f} "
                  f"({'ok' if rep else 'MISMATCH'} vs {REF[eid]:+.3f})")
        print(f"   {lens}: r14-17 {R[(2014, 2017)]:+.2f} r17-21 {R[(2017, 2021)]:+.2f} r21-24 {R[(2021, 2024)]:+.2f} "
              f"| r17-24 {R[(2017, 2024)]:+.2f} r14-21 {R[(2014, 2021)]:+.2f} r14-24 {R[(2014, 2024)]:+.2f} "
              f"| K {K:+.3f} [{lo_:+.3f},{hi_:+.3f}]  K17 {K17:+.3f}  rel21 {rel21:.2f}  rel17 {rel17:.2f}")

T = pd.DataFrame(out)
T.to_csv("e144_cells.csv", index=False)


def classify(Tl):
    pos, med = int((Tl["K"] > 0).sum()), float(Tl["K"].median())
    if pos >= 12 and med >= 0.05:
        c = "WEAK-2021-GENERAL"
    elif pos <= 9 or med <= 0:
        c = "NOT-GENERAL"
    else:
        c = "MIXED"
    return pos, med, c


print("\nPRIMARY (registered classification):")
cls = {}
for lens in ("u", "w"):
    Tl = T[T["lens"] == lens]
    pos, med, c = classify(Tl)
    cls[lens] = c
    ci_pos = int((Tl["K_lo"] > 0).sum())
    ci_neg = int((Tl["K_hi"] < 0).sum())
    print(f"  lens {lens}: K > 0 in {pos} of {len(Tl)}; median K {med:+.3f}; rows with K CI lower > 0: {ci_pos}; "
          f"CI upper < 0: {ci_neg} -> {c}")
final = cls["u"] if cls["u"] == cls["w"] else f"LENS-SPLIT (u {cls['u']}, w {cls['w']})"
print(f"  CLASS: {final}")
print("\nSECONDARIES (no bars):")
for lens in ("u", "w"):
    Tl = T[T["lens"] == lens]
    both = Tl.dropna(subset=["rel21", "rel17"])
    print(f"  lens {lens}: median K17 (2017 same-design contrast) {Tl['K17'].median():+.3f} (K17 > 0 in "
          f"{int((Tl['K17'] > 0).sum())}); median rel21 {Tl['rel21'].median():.2f} vs rel17 {Tl['rel17'].median():.2f}; "
          f"rel21 < rel17 in {int((both['rel21'] < both['rel17']).sum())} of {len(both)}")
    print(f"     by axis median K: {Tl.groupby('axis')['K'].median().round(3).to_dict()}")
    print(f"     by item median K: {Tl.groupby('item')['K'].median().round(3).to_dict()}")
    print(f"     median adjacent r: 14-17 {Tl['r14_17'].median():+.3f}  17-21 {Tl['r17_21'].median():+.3f}  "
          f"21-24 {Tl['r21_24'].median():+.3f}")
Tu = T[T["lens"] == "u"]
print(f"\nreproduction: {int(Tu['reproduced'].sum())} of {len(Tu)}; mismatches {Tu.loc[~Tu['reproduced'].astype(bool), 'id'].tolist()}")
print("\nwrote e144_cells.csv")
