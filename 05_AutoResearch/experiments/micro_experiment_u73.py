"""U73 — does the old-age account deficit line up with the older cell's PRE-DETERMINED composition? 2024 micro (slot 2).
Registered 2026-11-03 BEFORE running (v20 item 44 = agenda 58.4). New chain, position 1; METHOD ancestor U57.

Within economy, DFL reweighting: weighted logistic P(35-54 | educ, female, urbanicity dummies) on the union of the
35-54 and 65+ cells (L2, C=1.0); 65+ weights x odds (cap 20). A_e = reweighted 65+ rate - raw 65+ rate (pp absorbed).
Pool as U54/U57 (economy weight = summed wgt over the two cells).
KEEP iff A_PRE >= +5pp; 2,000-draw economy-cluster CI lower > 0 (seed 73); log-odds twin > 0 with CI lower > 0;
B28 breadth share A_e > 0 among M2 economies >= 0.60; unweighted twin same sign. OPPOSITE A <= -5, CI upper < 0.
PREDICTION (B56, sep 1.0pp): D_res_PRE = D - A_PRE >= +1.0 HIT; <= 0 MISS; else UNINFORMATIVE.
"""
import subprocess
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
CAP = 20.0
rng = np.random.default_rng(73)
PRE = ["educ", "female", "urbanicity"]
U57 = ["educ", "inc_q", "emp_in", "internet_use"]
SPECS = {"educ": ["educ"], "female": ["female"], "urbanicity": ["urbanicity"],
         "educ+female": ["educ", "female"], "educ+urbanicity": ["educ", "urbanicity"], "PRE": PRE}

print("=" * 108)
print("U73 — the 65+ vs 35-54 account deficit, reweighted to the 35-54 cell's educ/sex/urbanicity mix (pre-determined)")
print("=" * 108)
print("B46 worked cell: 35-54 70%, 65+ 58%, reweighted 65+ 62% -> D +12, A +4, D_res +8 -> a third lines up with "
      "pre-determined composition.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account"] + PRE + U57[1:]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(agen=age)[["economy", "economycode", "wgt", "account", "agen"] + PRE + U57[1:]] \
    .dropna(subset=["account", "agen", "wgt"])
d = d[((d["agen"] >= 35) & (d["agen"] <= 54)) | (d["agen"] >= 65)].copy()
d["ref"] = (d["agen"] <= 54).astype(int)
n_before = len(d)
d_cc = d.dropna(subset=PRE).copy()
print(f"35-54 or 65+ with account/age/wgt: {n_before:,}; complete case on educ/female/urbanicity: {len(d_cc):,} "
      f"({1 - len(d_cc) / n_before:.2%} dropped)")
d_j = d.dropna(subset=PRE + U57[1:]).copy()
print(f"joint complete case (PRE + inc_q/emp_in/internet_use), secondary only: {len(d_j):,}")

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
           "inc": INC.get(code, "?"), "pop": POPC.get(code, np.nan)}
    for name, cols in SPECS.items():
        ro_t, capd = reweighted_old(g, cols)
        row[f"A_{name}"] = (ro_t - rO) * 100
        row[f"LA_{name}"] = float(logit(ro_t) - logit(rO))
        if name == "PRE":
            row["cap_share"] = capd
            row["A_PRE_uncapped"] = (reweighted_old(g, cols, cap=None)[0] - rO) * 100
            uo_t, _ = reweighted_old(g, cols, weighted=False)
            row["uA_PRE"] = (uo_t - O["account"].mean()) * 100
    gj = d_j[d_j["economy"] == eco]
    Rj, Oj = gj[gj["ref"] == 1], gj[gj["ref"] == 0]
    if len(Rj) and len(Oj):
        rOj = np.average(Oj["account"], weights=Oj["wgt"])
        row["dJ"] = (np.average(Rj["account"], weights=Rj["wgt"]) - rOj) * 100
        row["AJ_U57"] = (reweighted_old(gj, U57)[0] - rOj) * 100
        row["AJ_ALL6"] = (reweighted_old(gj, U57 + ["female", "urbanicity"])[0] - rOj) * 100
        row["AJ_PRE"] = (reweighted_old(gj, PRE)[0] - rOj) * 100
    rows.append(row)
E = pd.DataFrame(rows).set_index("economy")
print(f"economies with both cells non-empty: {len(E)}")
print("M3:", mi.gate_country_file("account", "account_t_d", sorted(E.index)))
print("M3 (B62): educ / female / urbanicity enter only as reweighting covariates; no registered rate is built on them.")
gr = subprocess.run(["grep", "-c", "urbanicity", "PAPER_DRAFT_v20.md"], capture_output=True, text=True).stdout.strip()
gr2 = subprocess.run(["grep", "-n", "-i", "micro.*urbanicity.*diverg\\|urbanicity.*M3", "PAPER_DRAFT_v20.md"],
                     capture_output=True, text=True).stdout.strip()
print(f"B62 grep v20: 'urbanicity' {gr} lines; documented micro divergence lines: {gr2 or 'none'}")
M2 = E[(E["nR"] >= 100) & (E["nO"] >= 100)]
print(f"M2: {len(M2)} of {len(E)} economies have both cells >= 100 (pooled n 35-54 {int(d_cc['ref'].sum()):,}, "
      f"65+ {int((d_cc['ref'] == 0).sum()):,})")
if len(M2) < 40:
    raise SystemExit("ABORT: M2 < 40")
kish_e = E["w"].sum() ** 2 / (E["w"] ** 2).sum()
kish_r = d_cc["wgt"].sum() ** 2 / (d_cc["wgt"] ** 2).sum()
print(f"Kish neff: economy-cluster {kish_e:.1f} of {len(E)}; respondent-level {kish_r:,.0f} of {len(d_cc):,}")


def wm(T, c):
    T = T[T[c].notna()]
    return float(np.average(T[c], weights=T["w"]))


def stat(T):
    return wm(T, "A_PRE"), wm(T, "LA_PRE"), float(T["uA_PRE"].mean()), wm(T, "d") - wm(T, "A_PRE")


A, LA, UA, DR = stat(E)
bA, bL, bU, bD = [], [], [], []
arr = E.reset_index()
for _ in range(N_BOOT):
    s = stat(arr.iloc[rng.integers(0, len(arr), len(arr))])
    bA.append(s[0]); bL.append(s[1]); bU.append(s[2]); bD.append(s[3])
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
breadth = float((M2["A_PRE"] > 0).mean())
D = wm(E, "d")
print(f"\nraw D on the complete-case sample {D:+.2f}pp (U54 +6.40, U57 +6.22 on their samples); log-odds {wm(E, 'L'):+.3f}")
print(f"PRIMARY A_PRE (educ+female+urbanicity absorbed) {A:+.2f}pp [{ci(bA)[0]:+.2f},{ci(bA)[1]:+.2f}]")
print(f"  (c) log-odds twin {LA:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}]")
print(f"  (d) B28 breadth {int((M2['A_PRE'] > 0).sum())} of {len(M2)} M2 economies with A_e > 0 = {breadth:.3f}")
print(f"  (e) unweighted twin {UA:+.2f}pp [{ci(bU)[0]:+.2f},{ci(bU)[1]:+.2f}]")
print(f"  B61 per-economy median A_e on M2 {M2['A_PRE'].median():+.2f}pp; median raw d {M2['d'].median():+.2f}pp")
legs = {"a A>=5pp": A >= 5, "b CI lower>0": ci(bA)[0] > 0, "c logit twin>0 CI": LA > 0 and ci(bL)[0] > 0,
        "d breadth>=.60": breadth >= 0.60, "e unweighted same sign": np.sign(UA) == np.sign(A)}
print("  legs", legs)
opp = A <= -5 and ci(bA)[1] < 0
print(f"VERDICT (primary): {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")
pred = "HIT" if DR >= 1.0 else ("MISS" if DR <= 0 else "UNINFORMATIVE")
print(f"PREDICTION D_res_PRE {DR:+.2f}pp [{ci(bD)[0]:+.2f},{ci(bD)[1]:+.2f}] -> {pred}")

print("\nSECONDARIES (no bars)")
print("  SEC1 each alone: " + "  ".join(f"{k} {wm(E, 'A_' + k):+.2f}" for k in ["educ", "female", "urbanicity"]))
print(f"       increments beyond educ: female {wm(E, 'A_educ+female') - wm(E, 'A_educ'):+.2f}  "
      f"urbanicity {wm(E, 'A_educ+urbanicity') - wm(E, 'A_educ'):+.2f}  (PEEKED educ-alone U57 +3.01 on U57's sample)")
J = E[E["dJ"].notna()]
print(f"  SEC2 joint complete-case sample ({len(J)} economies): D {wm(J, 'dJ'):+.2f}  A_PRE {wm(J, 'AJ_PRE'):+.2f}  "
      f"A_U57(4) {wm(J, 'AJ_U57'):+.2f}  A_ALL6 {wm(J, 'AJ_ALL6'):+.2f}")
for lab, T in [("developing", E[E["inc"] != "High income"]), ("high-income", E[E["inc"] == "High income"])]:
    print(f"  SEC3 {lab:<12} n {len(T)}: D {wm(T, 'd'):+.2f}  A_PRE {wm(T, 'A_PRE'):+.2f}  D_res {wm(T, 'd') - wm(T, 'A_PRE'):+.2f}  "
          f"logit d {wm(T, 'L'):+.3f} A {wm(T, 'LA_PRE'):+.3f}")
print(f"  SEC4 common support: weighted share of 65+ weight at the odds cap {wm(E, 'cap_share'):.4f}; "
      f"uncapped A_PRE {wm(E, 'A_PRE_uncapped'):+.2f}pp")
loo = {e: stat(E.drop(e))[0] - A for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
print(f"  SEC5 B12 LOO largest move of A_PRE {loo[big]:+.2f}pp ({big}); G6-analog without top-5 "
      f"({', '.join(top5)}): A_PRE {stat(E.drop(top5))[0]:+.2f}pp")
neg = M2[M2["A_PRE"] < 0].sort_values("A_PRE")
print(f"  SEC6 M2 economies with A_e < 0 ({len(neg)}): " + ", ".join(f"{e} {r.A_PRE:+.1f}" for e, r in neg.head(10).iterrows()))
E.round(4).to_csv("u73_economies.csv")
print("\nwrote u73_economies.csv")
