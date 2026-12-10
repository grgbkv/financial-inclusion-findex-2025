"""U57 — does the old-age account deficit line up with the older cell's composition? 2024 micro (slot 2; B17).
Registered 2026-10-12 BEFORE running (agenda 57.4 = v16 item 42). Subject parent U54; B3 position 3 of 3.

Within economy, DFL reweighting: weighted logistic P(35-54 | educ, inc_q, emp_in, internet_use dummies) on the
union of the 35-54 and 65+ cells (L2, C=1.0); 65+ weights x odds (cap 20). A_e = reweighted 65+ rate - raw 65+
rate (pp absorbed). Pool as U54 (economy weight = summed wgt over the two cells).
KEEP iff A >= +5pp; 2,000-draw economy-cluster CI lower > 0 (seed 57); log-odds twin > 0 with CI lower > 0;
B28 breadth share A_e > 0 among M2 economies >= 0.60; unweighted twin same sign. OPPOSITE A <= -5, CI upper < 0.
PREDICTION: internet_use gives the largest incremental absorption beyond educ among inc_q / emp_in / internet_use.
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
rng = np.random.default_rng(57)
CHARS = ["educ", "inc_q", "emp_in", "internet_use"]
SPECS = {"educ": ["educ"], "inc_q": ["inc_q"], "emp_in": ["emp_in"], "internet_use": ["internet_use"],
         "educ+inc_q": ["educ", "inc_q"], "educ+emp_in": ["educ", "emp_in"],
         "educ+internet_use": ["educ", "internet_use"], "ALL4": CHARS}

print("=" * 108)
print("U57 — the 65+ vs 35-54 account deficit, reweighted to the 35-54 cell's educ/income/labour-force/internet mix")
print("=" * 108)
print("B46 worked cell: 35-54 70%, 65+ 58%, reweighted 65+ 66% -> d +12, d_res +4, A +8pp > 0.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account"] + CHARS:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(agen=age)[["economy", "economycode", "wgt", "account", "agen"] + CHARS].dropna(subset=["account", "agen", "wgt"])
d = d[((d["agen"] >= 35) & (d["agen"] <= 54)) | (d["agen"] >= 65)].copy()
d["ref"] = (d["agen"] <= 54).astype(int)
n_before = len(d)
d_cc = d.dropna(subset=CHARS).copy()
print(f"35-54 or 65+ with account/age/wgt: {n_before:,}; complete case on the four characteristics: {len(d_cc):,} "
      f"({1 - len(d_cc) / n_before:.2%} dropped)")

INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def reweighted_old(g, cols, weighted=True, cap=CAP):
    """Rate of the 65+ cell reweighted to the 35-54 cell's X distribution (DFL). Returns (rate, capped share)."""
    X = design(g, cols)
    y = g["ref"].values
    sw = g["wgt"].values if weighted else np.ones(len(g))
    old = y == 0
    if X.shape[1] == 0:
        p = np.full(len(g), np.average(y, weights=sw))
    else:
        m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
        p = m.predict_proba(X)[:, 1]
    odds = p[old] / (1 - p[old])
    capped = float(np.average(odds > cap, weights=sw[old])) if cap else 0.0
    if cap:
        odds = np.minimum(odds, cap)
    w = sw[old] * odds
    return float(np.average(g["account"].values[old], weights=w)), capped


rows = []
for (eco, code), g in d_cc.groupby(["economy", "economycode"]):
    R, O = g[g["ref"] == 1], g[g["ref"] == 0]
    if len(R) == 0 or len(O) == 0:
        continue
    rR, rO = np.average(R["account"], weights=R["wgt"]), np.average(O["account"], weights=O["wgt"])
    row = {"economy": eco, "code": code, "nR": len(R), "nO": len(O), "w": R["wgt"].sum() + O["wgt"].sum(),
           "rR": rR * 100, "rO": rO * 100, "d": (rR - rO) * 100, "L": float(logit(rR) - logit(rO)),
           "uR": R["account"].mean() * 100, "uO": O["account"].mean() * 100,
           "inc": INC.get(code, "?"), "pop": POPC.get(code, np.nan)}
    for name, cols in SPECS.items():
        ro_t, capd = reweighted_old(g, cols)
        row[f"A_{name}"] = (ro_t - rO) * 100
        row[f"LA_{name}"] = float(logit(ro_t) - logit(rO))
        if name == "ALL4":
            row["cap_share"] = capd
            row["A_ALL4_uncapped"] = (reweighted_old(g, cols, cap=None)[0] - rO) * 100
            uo_t, _ = reweighted_old(g, cols, weighted=False)
            row["uA_ALL4"] = (uo_t - O["account"].mean()) * 100
    rows.append(row)
E = pd.DataFrame(rows).set_index("economy")
print(f"economies with both cells non-empty: {len(E)}")
print("M3:", mi.gate_country_file("account", "account_t_d", sorted(E.index)))
M2 = E[(E["nR"] >= 100) & (E["nO"] >= 100)]
print(f"M2: {len(M2)} of {len(E)} economies have both cells >= 100 (pooled n 35-54 {int(d_cc['ref'].sum()):,}, "
      f"65+ {int((d_cc['ref'] == 0).sum()):,})")
kish_e = E["w"].sum() ** 2 / (E["w"] ** 2).sum()
kish_r = d_cc["wgt"].sum() ** 2 / (d_cc["wgt"] ** 2).sum()
print(f"Kish neff: economy-cluster {kish_e:.1f} of {len(E)}; respondent-level {kish_r:,.0f} of {len(d_cc):,}")


def wm(T, c):
    return float(np.average(T[c], weights=T["w"]))


def stat(T):
    return wm(T, "A_ALL4"), wm(T, "LA_ALL4"), float(T["uA_ALL4"].mean())


A, LA, UA = stat(E)
bA, bL, bU = [], [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    s = stat(arr.iloc[rng.integers(0, len(arr), len(arr))])
    bA.append(s[0]); bL.append(s[1]); bU.append(s[2])
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
breadth = float((M2["A_ALL4"] > 0).mean())
D = wm(E, "d")
print(f"\nraw D on the complete-case sample {D:+.2f}pp (U54 +6.40 on its own sample); log-odds {wm(E, 'L'):+.3f}")
print(f"PRIMARY A (ALL4 absorbed) {A:+.2f}pp [{ci(bA)[0]:+.2f},{ci(bA)[1]:+.2f}]  -> residual D_res {D - A:+.2f}pp")
print(f"  (c) log-odds twin {LA:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}]")
print(f"  (d) B28 breadth {int((M2['A_ALL4'] > 0).sum())} of {len(M2)} M2 economies with A_e > 0 = {breadth:.3f}")
print(f"  (e) unweighted twin {UA:+.2f}pp [{ci(bU)[0]:+.2f},{ci(bU)[1]:+.2f}]")
legs = {"a A>=5pp": A >= 5, "b CI lower>0": ci(bA)[0] > 0, "c logit twin>0 CI": LA > 0 and ci(bL)[0] > 0,
        "d breadth>=.60": breadth >= 0.60, "e unweighted same sign": np.sign(UA) == np.sign(A)}
print("  legs", legs)
opp = A <= -5 and ci(bA)[1] < 0
print(f"VERDICT (primary): {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")
inc = {k: wm(E, f"A_educ+{k}") - wm(E, "A_educ") for k in ["inc_q", "emp_in", "internet_use"]}
best = max(inc, key=inc.get)
print(f"PREDICTION incremental absorption beyond educ: " + "  ".join(f"{k} {v:+.2f}pp" for k, v in inc.items())
      + f" -> largest {best} -> {'HIT' if best == 'internet_use' else 'MISS'}")

print("\nSECONDARIES (no bars)")
print(f"  SEC2 PEEKED educ-only A {wm(E, 'A_educ'):+.2f}pp -> D_res {D - wm(E, 'A_educ'):+.2f}pp (U54 direct std +2.64)")
print("  SEC3 each characteristic ALONE: " + "  ".join(f"{k} {wm(E, 'A_' + k):+.2f}" for k in CHARS))
print("       educ + one: " + "  ".join(f"{k} {wm(E, 'A_educ+' + k):+.2f}" for k in ["inc_q", "emp_in", "internet_use"]))
for lab, T in [("developing", E[E["inc"] != "High income"]), ("high-income", E[E["inc"] == "High income"])]:
    print(f"  SEC4 {lab:<12} n {len(T)}: D {wm(T, 'd'):+.2f}  A {wm(T, 'A_ALL4'):+.2f}  D_res {wm(T, 'd') - wm(T, 'A_ALL4'):+.2f}  "
          f"logit d {wm(T, 'L'):+.3f} A {wm(T, 'LA_ALL4'):+.3f}")
print(f"  SEC5 common support: weighted share of 65+ weight at the odds cap {wm(E, 'cap_share'):.4f}; "
      f"uncapped A {wm(E, 'A_ALL4_uncapped'):+.2f}pp")
loo = {e: stat(E.drop(e))[0] - A for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
print(f"  SEC6 B12 LOO largest move of A {loo[big]:+.2f}pp ({big}); G6-analog without top-5 "
      f"({', '.join(top5)}): A {stat(E.drop(top5))[0]:+.2f}pp")
neg = M2[M2["A_ALL4"] < 0].sort_values("A_ALL4")
print(f"  SEC7 M2 economies with A_e < 0 ({len(neg)}): " + ", ".join(f"{e} {r.A_ALL4:+.1f}" for e, r in neg.head(10).iterrows()))
E.round(4).to_csv("u57_economies.csv")
