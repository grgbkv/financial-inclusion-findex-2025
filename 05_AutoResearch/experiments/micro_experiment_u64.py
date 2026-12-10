"""U64 — how much of the within-economy income gap (richest 60% vs poorest 40%) in account ownership is age/education/sex
composition? 2024 micro (slot 2). Registered 2026-10-20 BEFORE running. Subject parent none (new chain, position 1);
U61/U58/U57 DFL as METHOD.

Developing economies; complete case on age/educ/female/inc_q/emp_in/internet_use; both income cells >= 30 to enter,
M2 = both >= 100. Within economy, DFL: weighted logistic P(rich | X dummies) on all adults (L2, C=1.0); poorest-40%
weights x odds (cap 20). D = rRich - rPoor; A = reweighted poor - raw poor; R = D - A. PRE = {age band, educ, female};
FULL = PRE + emp_in + internet_use. Pool by summed wgt.
KEEP iff D >= +3pp AND A_pre/D >= 0.50; A_pre CI lower > 0 (2,000 economy-cluster draws, seed 64); log-odds absorbed
> 0 CI lower > 0; B28 breadth A_pre,e > 0 among M2 >= 0.60; unweighted A_pre > 0.
OPPOSITE: A_pre/D <= 0.25 with R_pre CI lower > 0. PREDICTION: share A_pre/D < U61's urbanicity share 0.400.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
CAP = 20.0
FLOOR = 30
rng = np.random.default_rng(64)
PRE = ["ageb", "educ", "female"]
DOWN = ["emp_in", "internet_use"]
SPECS = {"PRE": PRE, "FULL": PRE + DOWN, "PRE+emp_in": PRE + ["emp_in"],
         "PRE+internet_use": PRE + ["internet_use"], "ageb": ["ageb"], "educ": ["educ"], "female": ["female"],
         "emp_in": ["emp_in"], "internet_use": ["internet_use"]}
U61_SHARE = 0.400

print("=" * 108)
print("U64 — poorest-40% account deficit within developing economies, poor reweighted to rich age/educ/sex (DFL), 2024")
print("=" * 108)
print("B46 worked cell: rich 70, poor 50, poor at rich age/educ/sex 60 -> D +20, A +10, R +10, share 0.50.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "urbanicity", "female", "educ", "inc_q", "emp_in", "internet_use"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "inc_q", "ageb", "educ", "female"] + DOWN]
d = d.dropna(subset=["account", "inc_q", "wgt"])
d["inc"] = d["economycode"].map(INC)
print("income-group map missing for economies:", sorted(d.loc[d["inc"].isna(), "economy"].unique()))
d["urb"] = (d["inc_q"] >= 3).astype(int)  # "urb" = richest 60% (inc_q 3-5); 0 = poorest 40%
n0 = len(d)
cc = d.dropna(subset=PRE + DOWN).copy()
print(f"all with account/inc_q/wgt {n0:,}; complete case on PRE+DOWN {len(cc):,} ({1 - len(cc) / n0:.2%} dropped)")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_rural(g, cols, weighted=True, cap=CAP):
    X = design(g, cols)
    y = g["urb"].values
    sw = g["wgt"].values if weighted else np.ones(len(g))
    rur = y == 0
    if X.shape[1] == 0:
        return float(np.average(g["account"].values[rur], weights=sw[rur])), 0.0
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = p[rur] / (1 - p[rur])
    capped = float(np.average(odds > cap, weights=sw[rur])) if cap else 0.0
    if cap:
        odds = np.minimum(odds, cap)
    return float(np.average(g["account"].values[rur], weights=sw[rur] * odds)), capped


def run(data, specs, extra=True):
    rows = []
    for (eco, code), g in data.groupby(["economy", "economycode"]):
        U, Rr = g[g["urb"] == 1], g[g["urb"] == 0]
        if len(U) < FLOOR or len(Rr) < FLOOR:
            continue
        rU, rR = np.average(U["account"], weights=U["wgt"]), np.average(Rr["account"], weights=Rr["wgt"])
        row = {"economy": eco, "code": code, "nU": len(U), "nR": len(Rr), "w": g["wgt"].sum(),
               "rU": rU * 100, "rR": rR * 100, "D": (rU - rR) * 100,
               "uD": (U["account"].mean() - Rr["account"].mean()) * 100, "inc": g["inc"].iloc[0],
               "pop": POPC.get(code, np.nan)}
        for name, cols in specs.items():
            rt, capd = rew_rural(g, cols)
            row[f"A_{name}"] = (rt - rR) * 100
            row[f"LA_{name}"] = float(logit(rt) - logit(rR))
            if extra and name == "PRE":
                row["cap_share"] = capd
                row["A_PRE_uncapped"] = (rew_rural(g, cols, cap=None)[0] - rR) * 100
                ut, _ = rew_rural(g, cols, weighted=False)
                row["uA_PRE"] = (ut - Rr["account"].mean()) * 100
        rows.append(row)
    return pd.DataFrame(rows).set_index("economy")


ALL = run(cc, SPECS)
n_eco_all = cc["economy"].nunique()
print(f"economies entering (both cells >= {FLOOR}): {len(ALL)} of {n_eco_all}")
print("M3:", mi.gate_country_file("account", "account_t_d", sorted(ALL.index)))
E = ALL[ALL["inc"] != "High income"].copy()
HI = ALL[ALL["inc"] == "High income"]
E["R_PRE"] = E["D"] - E["A_PRE"]
M2 = E[(E["nU"] >= 100) & (E["nR"] >= 100)]
print(f"developing economies {len(E)} (high-income {len(HI)}); M2 {len(M2)} of {len(E)}; "
      f"dropped below M2: {sorted(set(E.index) - set(M2.index))}")
dev_cc = cc[cc["economy"].isin(E.index)]
print(f"Kish neff: economy-cluster {E['w'].sum() ** 2 / (E['w'] ** 2).sum():.1f} of {len(E)}; respondent-level "
      f"{dev_cc['wgt'].sum() ** 2 / (dev_cc['wgt'] ** 2).sum():,.0f} of {len(dev_cc):,}")


def wm(T, c):
    return float(np.average(T[c], weights=T["w"]))


def stat(T):
    return wm(T, "D"), wm(T, "A_PRE"), wm(T, "LA_PRE"), float(T["uA_PRE"].mean())


D, A, LA, UA = stat(E)
R = D - A
bR, bA, bL = [], [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    s = stat(arr.iloc[rng.integers(0, len(arr), len(arr))])
    bR.append(s[0] - s[1]); bA.append(s[1]); bL.append(s[2])
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
share = A / D if D != 0 else np.nan
breadth = float((M2["A_PRE"] > 0).mean())
LD = float(np.average(logit(E["rU"] / 100) - logit(E["rR"] / 100), weights=E["w"]))
print(f"\nU61 comparator share {U61_SHARE}")
print(f"raw D {D:+.2f}pp (unweighted-econ mean {E['uD'].mean():+.2f}); log-odds D {LD:+.3f}")
print(f"PRIMARY  A_pre {A:+.2f}pp [{ci(bA)[0]:+.2f},{ci(bA)[1]:+.2f}]   R_pre {R:+.2f}pp [{ci(bR)[0]:+.2f},{ci(bR)[1]:+.2f}]"
      f"   share A/D {share:.3f}")
print(f"  (c) log-odds absorbed {LA:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}] (of log-odds D {LD:+.3f}, share {LA / LD:.3f})")
print(f"  (d) B28 breadth {int((M2['A_PRE'] > 0).sum())} of {len(M2)} = {breadth:.3f}")
print(f"  (e) unweighted A_pre {UA:+.2f}pp")
legs = {"a D>=3 & share>=.50": D >= 3 and share >= 0.50, "b A CI lower>0": ci(bA)[0] > 0,
        "c logit absorbed CI lower>0": LA > 0 and ci(bL)[0] > 0, "d breadth>=.60": breadth >= 0.60,
        "e unweighted A>0": UA > 0}
print("  legs", legs)
opp = share <= 0.25 and ci(bR)[0] > 0
print(f"VERDICT (primary): {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")
inc = {k: wm(E, f"A_PRE+{k}") - A for k in DOWN}
print(f"PREDICTION share {share:.3f} vs U61 urbanicity share {U61_SHARE} -> {'HIT' if share < U61_SHARE else 'MISS'}")
print("  (context) increment beyond PRE: " + "  ".join(f"{k} {v:+.2f}pp" for k, v in inc.items()))
print("\nSECONDARIES (no bars)")
print(f"  SEC1 FULL A {wm(E, 'A_FULL'):+.2f}pp -> residual {D - wm(E, 'A_FULL'):+.2f}pp (share absorbed "
      f"{wm(E, 'A_FULL') / D:.3f})")
print("  SEC2 alone: " + "  ".join(f"{k} {wm(E, 'A_' + k):+.2f}" for k in ["ageb", "educ", "female", "emp_in",
                                                                            "internet_use"]))
neg = M2[M2["D"] < 0].sort_values("D")
print(f"  SEC3 M2 economies with D < 0 (poorest 40% ahead): {len(neg)} of {len(M2)}"
      + (": " + ", ".join(f"{e} {r.D:+.1f}" for e, r in neg.iterrows()) if len(neg) <= 10 else ""))
print(f"  SEC4 high-income n {len(HI)}: D {wm(HI, 'D'):+.2f}  A_pre {wm(HI, 'A_PRE'):+.2f}  A_full {wm(HI, 'A_FULL'):+.2f}"
      if len(HI) else "  SEC4 no high-income economies enter")
print(f"  SEC5 share of rural weight at cap {wm(E, 'cap_share'):.4f}; uncapped A_pre {wm(E, 'A_PRE_uncapped'):+.2f}")
loo = {e: stat(E.drop(e))[1] - A for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
s5 = stat(E.drop(top5))
print(f"  SEC6 LOO largest move of A_pre {loo[big]:+.2f}pp ({big}); without top-5 ({', '.join(top5)}): "
      f"D {s5[0]:+.2f} A_pre {s5[1]:+.2f} share {s5[1] / s5[0]:.3f}")
pw = E.dropna(subset=["pop"])
print(f"       pop_adult-weighted: D {np.average(pw['D'], weights=pw['pop']):+.2f}  A_pre "
      f"{np.average(pw['A_PRE'], weights=pw['pop']):+.2f}  R_pre {np.average(pw['R_PRE'], weights=pw['pop']):+.2f}")
# SEC7 B53 split-half reliability on the M2 set
halves = {0: [], 1: []}
keys = []
for eco in M2.index:
    g = cc[cc["economy"] == eco]
    h = rng.integers(0, 2, len(g))
    vals = []
    for k in (0, 1):
        gk = g[h == k]
        U, Rr = gk[gk["urb"] == 1], gk[gk["urb"] == 0]
        rU, rR = np.average(U["account"], weights=U["wgt"]), np.average(Rr["account"], weights=Rr["wgt"])
        rt, _ = rew_rural(gk, PRE)
        vals.append(((rU - rR) * 100, (rt - rR) * 100))
    keys.append(eco)
    for k in (0, 1):
        halves[k].append(vals[k])
H0, H1 = np.array(halves[0]), np.array(halves[1])
sb = lambda r: 2 * r / (1 + r)
for j, nm in ((0, "D"), (1, "A_pre")):
    r_ = float(np.corrcoef(H0[:, j], H1[:, j])[0, 1])
    print(f"  SEC7 B53 split-half {nm}: r {r_:+.3f}, Spearman-Brown {sb(r_):+.3f} (n {len(keys)})")
rr = float(np.corrcoef(H0[:, 0] - H0[:, 1], H1[:, 0] - H1[:, 1])[0, 1])
print(f"  SEC7 B53 split-half R_pre: r {rr:+.3f}, Spearman-Brown {sb(rr):+.3f}")
E.round(4).to_csv("u64_economies.csv")
print("\nwrote u64_economies.csv")
