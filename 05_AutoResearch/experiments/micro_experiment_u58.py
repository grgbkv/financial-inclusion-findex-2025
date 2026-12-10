"""U58 — is women's account deficit lined up with their age/education composition? 2024 micro (slot 2; B17).
Registered 2026-10-13 BEFORE running (agenda 58.4's question on a fresh subject). Subject parent none; U57 METHOD.

Developing economies. Within economy, DFL: weighted logistic P(man | X dummies) on all adults (L2, C=1.0);
women's weights x odds (cap 20). A_e = reweighted women's rate - raw women's rate; R_e = rM - reweighted rF.
PRE = {age band, educ}; FULL = PRE + inc_q + emp_in + internet_use. Pool by summed wgt (U54/U57 convention).
KEEP iff D >= +3pp AND R_pre/D >= 0.60; 2,000-draw economy-cluster CI of R_pre lower > 0 (seed 58); log-odds residual
> 0 CI lower > 0; B28 breadth share R_pre,e > 0 among M2 economies >= 0.60; unweighted R_pre > 0.
OPPOSITE: R_pre/D <= 0.40 with A_pre CI lower > 0. PREDICTION: emp_in largest single increment beyond PRE.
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
rng = np.random.default_rng(58)
PRE = ["ageb", "educ"]
DOWN = ["inc_q", "emp_in", "internet_use"]
SPECS = {"PRE": PRE, "FULL": PRE + DOWN, "PRE+inc_q": PRE + ["inc_q"], "PRE+emp_in": PRE + ["emp_in"],
         "PRE+internet_use": PRE + ["internet_use"], "ageb": ["ageb"], "educ": ["educ"], "inc_q": ["inc_q"],
         "emp_in": ["emp_in"], "internet_use": ["internet_use"]}

print("=" * 108)
print("U58 — women's account deficit within developing economies, reweighted to men's age/education (DFL), 2024")
print("=" * 108)
print("B46 worked cell: men 60, women 50, women at men's age/educ 52 -> D +10, A +2, R +8, share 0.80.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "female", "educ", "inc_q", "emp_in", "internet_use", "urbanicity"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "female", "ageb", "urbanicity"] + ["educ"] + DOWN]
d = d.dropna(subset=["account", "female", "wgt"])
d["inc"] = d["economycode"].map(INC)
print("income-group map missing for economies:", sorted(d.loc[d["inc"].isna(), "economy"].unique()))
d["man"] = (d["female"] == 2).astype(int)
n0 = len(d)
cc = d.dropna(subset=PRE + DOWN).copy()
print(f"all with account/female/wgt {n0:,}; complete case on PRE+DOWN {len(cc):,} ({1 - len(cc) / n0:.2%} dropped)")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_women(g, cols, weighted=True, cap=CAP):
    X = design(g, cols)
    y = g["man"].values
    sw = g["wgt"].values if weighted else np.ones(len(g))
    wom = y == 0
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = p[wom] / (1 - p[wom])
    capped = float(np.average(odds > cap, weights=sw[wom])) if cap else 0.0
    if cap:
        odds = np.minimum(odds, cap)
    return float(np.average(g["account"].values[wom], weights=sw[wom] * odds)), capped


def run(data, specs, extra=True):
    rows = []
    for (eco, code), g in data.groupby(["economy", "economycode"]):
        M, F = g[g["man"] == 1], g[g["man"] == 0]
        if len(M) == 0 or len(F) == 0:
            continue
        rM, rF = np.average(M["account"], weights=M["wgt"]), np.average(F["account"], weights=F["wgt"])
        row = {"economy": eco, "code": code, "nM": len(M), "nF": len(F), "w": g["wgt"].sum(),
               "rM": rM * 100, "rF": rF * 100, "D": (rM - rF) * 100, "uD": (M["account"].mean() - F["account"].mean()) * 100,
               "inc": g["inc"].iloc[0], "pop": POPC.get(code, np.nan)}
        for name, cols in specs.items():
            rt, capd = rew_women(g, cols)
            row[f"A_{name}"] = (rt - rF) * 100
            row[f"LR_{name}"] = float(logit(rM) - logit(rt))
            if extra and name == "PRE":
                row["cap_share"] = capd
                row["A_PRE_uncapped"] = (rew_women(g, cols, cap=None)[0] - rF) * 100
                ut, _ = rew_women(g, cols, weighted=False)
                row["uR_PRE"] = (M["account"].mean() - ut) * 100
        rows.append(row)
    return pd.DataFrame(rows).set_index("economy")


ALL = run(cc, SPECS)
print("M3:", mi.gate_country_file("account", "account_t_d", sorted(ALL.index)))
E = ALL[ALL["inc"] != "High income"].copy()
HI = ALL[ALL["inc"] == "High income"]
E["R_PRE"] = E["D"] - E["A_PRE"]
M2 = E[(E["nM"] >= 100) & (E["nF"] >= 100)]
print(f"developing economies {len(E)} (high-income {len(HI)}); M2 {len(M2)} of {len(E)}")
dev_cc = cc[cc["economy"].isin(E.index)]
print(f"Kish neff: economy-cluster {E['w'].sum() ** 2 / (E['w'] ** 2).sum():.1f} of {len(E)}; respondent-level "
      f"{dev_cc['wgt'].sum() ** 2 / (dev_cc['wgt'] ** 2).sum():,.0f} of {len(dev_cc):,}")


def wm(T, c):
    return float(np.average(T[c], weights=T["w"]))


def stat(T):
    return wm(T, "D"), wm(T, "A_PRE"), wm(T, "LR_PRE"), float(T["uR_PRE"].mean())


D, A, LR, UR = stat(E)
R = D - A
bR, bA, bL = [], [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    s = stat(arr.iloc[rng.integers(0, len(arr), len(arr))])
    bR.append(s[0] - s[1]); bA.append(s[1]); bL.append(s[2])
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
share = R / D if D != 0 else np.nan
breadth = float((M2["R_PRE"] > 0).mean())
print(f"\nraw D {D:+.2f}pp (unweighted-econ mean {E['uD'].mean():+.2f}); log-odds D {wm(E, 'LR_' + 'educ') if False else float(np.average(logit(E['rM'] / 100) - logit(E['rF'] / 100), weights=E['w'])):+.3f}")
print(f"PRIMARY  A_pre {A:+.2f}pp [{ci(bA)[0]:+.2f},{ci(bA)[1]:+.2f}]   R_pre {R:+.2f}pp [{ci(bR)[0]:+.2f},{ci(bR)[1]:+.2f}]"
      f"   share R/D {share:.3f}")
print(f"  (c) log-odds residual {LR:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}]")
print(f"  (d) B28 breadth {int((M2['R_PRE'] > 0).sum())} of {len(M2)} = {breadth:.3f}")
print(f"  (e) unweighted R_pre {UR:+.2f}pp")
legs = {"a D>=3 & share>=.60": D >= 3 and share >= 0.60, "b R CI lower>0": ci(bR)[0] > 0,
        "c logit resid CI lower>0": LR > 0 and ci(bL)[0] > 0, "d breadth>=.60": breadth >= 0.60, "e unweighted R>0": UR > 0}
print("  legs", legs)
opp = share <= 0.40 and ci(bA)[0] > 0
print(f"VERDICT (primary): {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")
inc = {k: wm(E, f"A_PRE+{k}") - A for k in DOWN}
best = max(inc, key=inc.get)
print("PREDICTION increment beyond PRE: " + "  ".join(f"{k} {v:+.2f}pp" for k, v in inc.items())
      + f" -> largest {best} -> {'HIT' if best == 'emp_in' else 'MISS'}")

print("\nSECONDARIES (no bars)")
print(f"  SEC1 FULL A {wm(E, 'A_FULL'):+.2f}pp -> residual {D - wm(E, 'A_FULL'):+.2f}pp (share {(D - wm(E, 'A_FULL')) / D:.3f})")
print("  SEC2 alone: " + "  ".join(f"{k} {wm(E, 'A_' + k):+.2f}" for k in ["ageb", "educ", "inc_q", "emp_in", "internet_use"]))
urb = cc[cc["economy"].isin(E.index)].dropna(subset=["urbanicity"])
U = run(urb, {"PRE": PRE, "PRE+urb": PRE + ["urbanicity"]}, extra=False)
print(f"  SEC3 urbanicity subset {len(U)} economies: D {wm(U, 'D'):+.2f}  A_pre {wm(U, 'A_PRE'):+.2f}  "
      f"A_pre+urb {wm(U, 'A_PRE+urb'):+.2f}")
print(f"  SEC4 high-income n {len(HI)}: D {wm(HI, 'D'):+.2f}  A_pre {wm(HI, 'A_PRE'):+.2f}  A_full {wm(HI, 'A_FULL'):+.2f}")
print(f"  SEC5 share of women's weight at cap {wm(E, 'cap_share'):.4f}; uncapped A_pre {wm(E, 'A_PRE_uncapped'):+.2f}")
loo = {e: (lambda s: s[0] - s[1])(stat(E.drop(e))) - R for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
s5 = stat(E.drop(top5))
print(f"  SEC6 LOO largest move of R_pre {loo[big]:+.2f}pp ({big}); without top-5 ({', '.join(top5)}): "
      f"D {s5[0]:+.2f} R_pre {s5[0] - s5[1]:+.2f}")
pw = E.dropna(subset=["pop"])
print(f"       pop_adult-weighted: D {np.average(pw['D'], weights=pw['pop']):+.2f}  R_pre "
      f"{np.average(pw['R_PRE'], weights=pw['pop']):+.2f}")
neg = M2[M2["R_PRE"] < 0].sort_values("R_PRE")
print(f"  SEC9 M2 economies with R_pre < 0 ({len(neg)}): " + ", ".join(f"{e} {r.R_PRE:+.1f}" for e, r in neg.head(12).iterrows()))
E.round(4).to_csv("u58_economies.csv")
