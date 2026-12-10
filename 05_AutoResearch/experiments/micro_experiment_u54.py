"""U54 — the old-age margin of account ownership, 2024 micro (slot 2; B17).
Registered 2026-10-08 BEFORE running. Subject parent none; design ancestor U2 (method). B3 position 1.

d_e = rate_e(35-54) - rate_e(65+), weighted within economy; D = mean of d_e weighted by the economy's summed wgt
over the two cells. KEEP iff D >= +5pp, 2,000-draw economy-cluster CI excl 0, log-odds twin > 0 with CI excl 0,
share of M2-qualifying economies with d_e > 0 >= 60%, unweighted twin same sign.
"""
import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

N_BOOT = 2000
rng = np.random.default_rng(54)
BANDS = [(15, 24, "15-24"), (25, 34, "25-34"), (35, 44, "35-44"), (45, 54, "45-54"), (55, 64, "55-64"), (65, 200, "65+")]

print("=" * 108)
print("U54 — do older adults (65+) hold accounts less often than prime-age adults (35-54) in the same economy? (2024)")
print("=" * 108)
print("B46 worked cell: 35-54 at 70%, 65+ at 55% -> d +15pp > 0 -> 'older adults hold accounts less often'.")

mi = Micro()
fx = Findex()
df = mi.df
# B30: value sets before use
acc_vals = sorted(pd.Series(df["account"].dropna().unique()).tolist())
age_num = pd.to_numeric(df["age"], errors="coerce")
print(f"\nB30 account value set {acc_vals}; age numeric non-null {age_num.notna().sum()} of {len(df)}, "
      f"min {age_num.min():.0f} max {age_num.max():.0f}; non-numeric age values "
      f"{sorted(df.loc[age_num.isna(), 'age'].dropna().astype(str).unique().tolist())[:10]}")
print(f"B30 educ value set {sorted(df['educ'].dropna().unique().tolist())}")
if set(acc_vals) != {0, 1}:
    raise SystemExit("ABORT: account not 0/1")
d = df.assign(agen=age_num)[["economy", "economycode", "wgt", "account", "educ"]].assign(agen=age_num)
d = d.dropna(subset=["account", "agen", "wgt"])
d["band"] = pd.cut(d["agen"], [b[0] - 0.5 for b in BANDS] + [200.5], labels=[b[2] for b in BANDS])
d = d.dropna(subset=["band"])
d["ref"] = d["band"].isin(["35-44", "45-54"])
d["old"] = d["band"] == "65+"
print(f"analysis sample {len(d)} respondents, {d['economy'].nunique()} economies")

INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def wrate(x):
    return np.average(x["account"], weights=x["wgt"]) if len(x) else np.nan


# per-economy table
rows = []
for (eco, code), g in d.groupby(["economy", "economycode"]):
    R, O = g[g["ref"]], g[g["old"]]
    if len(R) == 0 or len(O) == 0:
        continue
    rr, ro = wrate(R), wrate(O)
    # education-standardised 65+ rate: reweight 65+ to the 35-54 educ distribution
    shareR = R.groupby("educ")["wgt"].sum() / R["wgt"].sum()
    eo = O.groupby("educ").apply(wrate)
    common = shareR.index.intersection(eo.dropna().index)
    ro_std = float((shareR[common] * eo[common]).sum() / shareR[common].sum()) if len(common) else np.nan
    rows.append({"economy": eco, "code": code, "nR": len(R), "nO": len(O), "wR": R["wgt"].sum(), "wO": O["wgt"].sum(),
                 "rR": rr * 100, "rO": ro * 100, "d": (rr - ro) * 100, "L": float(logit(rr) - logit(ro)),
                 "uR": R["account"].mean() * 100, "uO": O["account"].mean() * 100,
                 "d_std": (rr - ro_std) * 100 if pd.notna(ro_std) else np.nan,
                 "inc": INC.get(code, "?"), "pop": POPC.get(code, np.nan)})
E = pd.DataFrame(rows).set_index("economy")
E["w"] = E["wR"] + E["wO"]
E["ud"] = E["uR"] - E["uO"]
print(f"economies with both cells non-empty: {len(E)}")


def stat(T):
    return (float(np.average(T["d"], weights=T["w"])), float(np.average(T["L"], weights=T["w"])),
            float(T["ud"].mean()))


D, L, U = stat(E)
bD, bL, bU = [], [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    i = rng.integers(0, len(arr), len(arr))
    s = stat(arr.iloc[i])
    bD.append(s[0]); bL.append(s[1]); bU.append(s[2])
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
M2 = E[(E["nR"] >= 100) & (E["nO"] >= 100)]
breadth = float((M2["d"] > 0).mean())
kish_e = E["w"].sum() ** 2 / (E["w"] ** 2).sum()
kish_r = d["wgt"].sum() ** 2 / (d["wgt"] ** 2).sum()
print(f"Kish neff: economy-cluster {kish_e:.1f} of {len(E)}; respondent-level {kish_r:,.0f} of {len(d):,}")

print("\nM3:", mi.gate_country_file("account", "account_t_d", sorted(E.index)))
print(f"M2: pooled cells 35-54 n {int(d['ref'].sum()):,}, 65+ n {int(d['old'].sum()):,}; "
      f"{len(M2)} of {len(E)} economies have both cells >= 100")

legs = {"a D>=5pp": D >= 5, "b CI excl 0": ci(bD)[0] > 0, "c logit>0 CI excl 0": L > 0 and ci(bL)[0] > 0,
        "d breadth>=.60": breadth >= 0.60, "e unweighted same sign": np.sign(U) == np.sign(D)}
print(f"\nPRIMARY D {D:+.2f}pp [{ci(bD)[0]:+.2f},{ci(bD)[1]:+.2f}]")
print(f"  B13 log-odds twin {L:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}]")
print(f"  breadth: {int((M2['d'] > 0).sum())} of {len(M2)} M2 economies with d_e > 0 = {breadth:.3f}")
print(f"  B9 unweighted twin (unweighted rates, economies equal) {U:+.2f}pp [{ci(bU)[0]:+.2f},{ci(bU)[1]:+.2f}]")
print(f"  legs {legs}")
opp = D <= -5 and ci(bD)[1] < 0
verdict = "KEEP" if all(legs.values()) else ("DISCARD (OPPOSITE)" if opp else "DISCARD")
print(f"VERDICT (primary): {verdict}")

print("\nSECONDARIES (no bars)")
prof = d.groupby("band", observed=True).apply(
    lambda g: pd.Series({"rate": np.average(g["account"], weights=g["wgt"]) * 100, "n": len(g)}))
print("  SEC1 pooled six-band profile (raw wgt): " + "  ".join(f"{b} {r.rate:.1f} (n {int(r.n):,})" for b, r in prof.iterrows()))
young = d[d["band"] == "15-24"]
yd = []
for eco, g in d.groupby("economy"):
    R, Y = g[g["ref"]], g[g["band"] == "15-24"]
    if len(R) and len(Y):
        yd.append(((wrate(R) - wrate(Y)) * 100, R["wgt"].sum() + Y["wgt"].sum()))
yd = np.array(yd)
print(f"  SEC1 PEEKED young deficit rate(35-54) - rate(15-24): {np.average(yd[:, 0], weights=yd[:, 1]):+.2f}pp")
Es = E.dropna(subset=["d_std"])
Dstd = float(np.average(Es["d_std"], weights=Es["w"]))
Draw_s = float(np.average(Es["d"], weights=Es["w"]))
print(f"  SEC2 education-standardised D {Dstd:+.2f}pp vs raw {Draw_s:+.2f}pp on the same {len(Es)} economies; "
      f"share accounted for by educ composition {(1 - Dstd / Draw_s) if Draw_s else float('nan'):.3f}")
for lab, T in [("developing", E[E["inc"] != "High income"]), ("high-income", E[E["inc"] == "High income"])]:
    s = stat(T)
    m2 = T[(T["nR"] >= 100) & (T["nO"] >= 100)]
    print(f"  SEC3 {lab:<12} n {len(T)}: D {s[0]:+.2f}pp  logit {s[1]:+.3f}  unweighted {s[2]:+.2f}pp  "
          f"breadth {(m2['d'] > 0).mean():.3f} of {len(m2)}")
loo = {e: stat(E.drop(e))[0] - D for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
print(f"  SEC5 B12 LOO largest move of D {loo[big]:+.2f}pp ({big}); G6-analog without top-5 by pop "
      f"({', '.join(top5)}): D {stat(E.drop(top5))[0]:+.2f}pp")
neg = M2[M2["d"] < 0].sort_values("d")
print(f"  SEC6 M2 economies with d_e < 0 ({len(neg)}): " + ", ".join(f"{e} {r.d:+.1f}" for e, r in neg.head(15).iterrows()))
E.drop(columns=["wR", "wO"]).round(3).to_csv("u54_economies.csv")
