"""U56 — is the young accountholders' formal-saving lead smaller where the young's accounts are mobile-only? (2024)
Registered 2026-10-10 BEFORE running (agenda 55.1). Subject parent U55 (B3 position 2 of 3).

L_e = logit(formal | 15-24, account) - logit(formal | 25+, account); M_e = share of 15-24 accountholders with
account_mob==1 & account_fin==0. Sign NEGATIVE. KEEP iff r_w <= -.30, r_u <= -.30, boot CI(r_u) upper < 0,
G6 sign + E4 retention >= .5.
"""
import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

N_BOOT = 2000
rng = np.random.default_rng(56)
print("=" * 104)
print("U56 — young-accountholder formal-saving lead vs the young's mobile-money-only share (2024, developing)")
print("=" * 104)
print("B46 worked cell: (M .10, L +.50), (M .35, L +.25), (M .60, L .00) -> r = -1, negative.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "account_fin", "account_mob", "fin17a", "fin17b"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
    print(f"B30 {c} value set {sorted(df[c].dropna().unique().tolist())}")
base = df["fin17a"].notna()
df["formal_u56"] = np.where(base, ((df["fin17a"] == 1) | (df["fin17b"] == 1)).astype(float), np.nan)
df["fi_u56"] = np.where(base, (df["fin17a"] == 1).astype(float), np.nan)
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(agen=age)[base & age.notna()].copy()
d["inc"] = d["economycode"].map(INC)
d = d[d["inc"] != "High income"]
mob_ecos = sorted(d.loc[d["account_mob"].notna(), "economy"].unique())
d = d[d["economy"].isin(mob_ecos)]
A = d[d["account"] == 1].copy()
A["young"] = A["agen"] <= 24
A["mobonly"] = ((A["account_mob"] == 1) & (A["account_fin"] == 0)).astype(float)
print(f"frame: {d['economy'].nunique()} developing account_mob economies; accountholders {len(A):,}")
print(f"mobile-only coding check: account_fin NaN among accountholders {A['account_fin'].isna().sum()}, "
      f"account_mob NaN {A['account_mob'].isna().sum()}")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def wr(x, col):
    return float(np.average(x[col], weights=x["wgt"])) if len(x) else np.nan


rows, drops = [], []
for (eco, code), g in A.groupby(["economy", "economycode"]):
    Y, O = g[g["young"]], g[~g["young"]]
    if len(Y) < 100 or len(O) < 100:
        drops.append(f"{eco} (15-24 n {len(Y)}, 25+ n {len(O)})")
        continue
    rows.append({"economy": eco, "code": code, "nY": len(Y), "nO": len(O), "pop": POPC.get(code, np.nan),
                 "region": g["regionwb"].iloc[0],
                 "M": wr(Y, "mobonly"), "M_old": wr(O, "mobonly"),
                 "L": float(logit(wr(Y, "formal_u56")) - logit(wr(O, "formal_u56"))),
                 "y": (wr(Y, "formal_u56") - wr(O, "formal_u56")) * 100,
                 "L_FI": float(logit(wr(Y, "fi_u56")) - logit(wr(O, "fi_u56")))})
T = pd.DataFrame(rows).set_index("economy")
print(f"M2 (both cells >= 100): {len(T)} economies kept; {len(drops)} dropped (reason computed per economy): "
      + "; ".join(drops))
print(f"pop missing for: {list(T.index[T['pop'].isna()])}")
T = T[T["pop"].notna()]
w = T["pop"]
print(f"Kish neff {w.sum() ** 2 / (w ** 2).sum():.2f} of n {len(T)}; M median {T['M'].median():.3f} "
      f"[{T['M'].min():.3f}, {T['M'].max():.3f}]; L median {T['L'].median():+.3f}")


def rwf(x, y, wt):
    return fx.weighted_corr(pd.Series(np.asarray(x, float)), pd.Series(np.asarray(y, float)),
                            pd.Series(np.asarray(wt, float)))[0]


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


RW, RU = rwf(T["M"], T["L"], w), ru(T["M"], T["L"])
n = len(T)
bs_u, bs_w = [], []
for _ in range(N_BOOT):
    b = rng.integers(0, n, n)
    S = T.iloc[b]
    bs_u.append(ru(S["M"], S["L"])); bs_w.append(rwf(S["M"], S["L"], S["pop"]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
g6 = fx.gate_jackknife(T["M"], T["L"], w)
ret = abs(g6["r_droptop"]) / abs(RW) if RW else np.nan
print(f"\nPRIMARY r_w {RW:+.3f} [{ci(bs_w)[0]:+.3f}, {ci(bs_w)[1]:+.3f}]  r_u {RU:+.3f} [{ci(bs_u)[0]:+.3f}, {ci(bs_u)[1]:+.3f}]")
print(f"  G6 {g6}; E4 retention {ret:.3f}")
legs = {"a r_w<=-.30": RW <= -0.30, "b r_u<=-.30": RU <= -0.30, "c CI(r_u) upper<0": ci(bs_u)[1] < 0,
        "d G6+E4": bool(g6["ok"]) and ret >= 0.5}
print(f"  legs {legs}")
opp = RW >= 0.30 and RU >= 0.30 and ci(bs_u)[0] > 0
V = "KEEP" if all(legs.values()) else ("DISCARD (OPPOSITE)" if opp else "DISCARD")
print(f"  VERDICT: {V}")
rFI = ru(T["M"], T["L_FI"])
print(f"\nPREDICTION r_u(M, L_FI) {rFI:+.3f} more negative than r_u(M, L_formal) {RU:+.3f} -> "
      f"{'HIT' if rFI < RU else 'MISS'}  (r_w FI {rwf(T['M'], T['L_FI'], w):+.3f})")

print("\nSECONDARIES (no bars)")
# SEC1 split-half twin
rows2 = []
for (eco, code), g in A[A["economy"].isin(T.index)].groupby(["economy", "economycode"]):
    Y, O = g[g["young"]], g[~g["young"]]
    h = rng.random(len(Y)) < 0.5
    Y1, Y2 = Y[h], Y[~h]
    if len(Y1) < 50 or len(Y2) < 50:
        continue
    rows2.append({"economy": eco, "M1": wr(Y1, "mobonly"),
                  "L2": float(logit(wr(Y2, "formal_u56")) - logit(wr(O, "formal_u56"))), "pop": POPC.get(code)})
S2 = pd.DataFrame(rows2).set_index("economy")
print(f"  SEC1 split-half (M from half 1, L from half 2; >= 50 per half): n {len(S2)}  r_u {ru(S2['M1'], S2['L2']):+.3f}  "
      f"r_w {rwf(S2['M1'], S2['L2'], S2['pop']):+.3f}")
Md = T["M"] - T.groupby("region")["M"].transform("mean")
Ld = T["L"] - T.groupby("region")["L"].transform("mean")
print(f"  SEC2 region-demeaned: r_u {ru(Md, Ld):+.3f}  r_w {rwf(Md, Ld, w):+.3f}  (regions {T['region'].nunique()})")
for reg, g in T.groupby("region"):
    print(f"       {reg:<35} n {len(g):>3}  mean M {g['M'].mean():.3f}  mean L {g['L'].mean():+.3f}")
dM = T["M"] - T["M_old"]
print(f"  SEC3 alternative covariate dM = M(15-24) - M(25+): median {dM.median():+.3f}; r_u {ru(dM, T['L']):+.3f}  "
      f"r_w {rwf(dM, T['L'], w):+.3f}")
print(f"  SEC4 B6: r_w bootstrap [{ci(bs_w)[0]:+.3f}, {ci(bs_w)[1]:+.3f}]; Kish neff {w.sum() ** 2 / (w ** 2).sum():.2f} of {n}")
loo = {e: rwf(T.drop(e)["M"], T.drop(e)["L"], T.drop(e)["pop"]) - RW for e in T.index}
big = max(loo, key=lambda k: abs(loo[k]))
loou = {e: ru(T.drop(e)["M"], T.drop(e)["L"]) - RU for e in T.index}
bigu = max(loou, key=lambda k: abs(loou[k]))
print(f"  SEC5 B12 LOO largest on r_w {loo[big]:+.3f} ({big}); on r_u {loou[bigu]:+.3f} ({bigu})")
print("  SEC6 B50 not applicable: micro file is single-wave 2024, no adjacent-wave micro gap exists.")
print(f"  SEC7 pp twin: r_u(M, y) {ru(T['M'], T['y']):+.3f}  r_w {rwf(T['M'], T['y'], w):+.3f}")
T.round(4).to_csv("u56_economies.csv")
