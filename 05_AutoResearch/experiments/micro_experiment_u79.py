"""U79 — how much of the within-economy EDUCATION gap (secondary+ vs primary or less) in account ownership lines up
with pre-determined composition (age band, sex, urban/rural)? 2024 micro (slot 2 / B17). Registered 2026-11-12 BEFORE
running. Parent none (new chain, position 1); U58/U61/U64 DFL as METHOD.

Developing economies; complete case on account/age/educ/female/urbanicity/inc_q/emp_in/internet_use/wgt; HI = educ>=2,
LO = educ==1; both cells >= 30 to enter, M2 both >= 100. DFL: weighted logistic P(HI | dummies) (L2, C=1.0); LO
weights x odds (cap 20). D = rHI - rLO; A = reweighted LO - raw LO; R = D - A. PRE = {age band, female, urbanicity};
FULL = PRE + inc_q + emp_in + internet_use. Pool by summed wgt.
KEEP iff D >= +3pp AND A_pre/D >= 0.50; A_pre CI lower > 0 (2,000 economy-cluster draws, seed 79); log-odds absorbed
CI lower > 0; B28 breadth >= 0.60 among M2; unweighted A_pre > 0. OPPOSITE: share <= 0.25 with R_pre CI lower > 0.
P1: share < 0.267 HIT, >= 0.367 MISS, else UNINFORMATIVE. P2: age band alone absorbs < 0 -> HIT.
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
FLOOR = 30
rng = np.random.default_rng(79)
PRE = ["ageb", "female", "urbanicity"]
DOWN = ["inc_q", "emp_in", "internet_use"]
SPECS = {"PRE": PRE, "FULL": PRE + DOWN, "ageb": ["ageb"], "female": ["female"], "urbanicity": ["urbanicity"],
         "inc_q": ["inc_q"], "emp_in": ["emp_in"], "internet_use": ["internet_use"]}
U64_SHARE = 0.317

print("=" * 108)
print("U79 — primary-or-less account deficit within developing economies, LO reweighted to sec+ age/sex/urban (DFL)")
print("=" * 108)
print("B46 worked cell: HI 60, LO 35, LO at HI age/sex/urban mix 41 -> D +25, A +6, R +19, share 0.24.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["account", "educ", "female", "urbanicity", "inc_q", "emp_in", "internet_use"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
C24 = fx.countries[fx.countries["year"] == 2024]
INC = C24.drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = C24[C24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")["pop_adult"]
EDC = C24[C24["group"] == "education"]
CHI = EDC[EDC["group2"] == "secondary edu or more"].drop_duplicates("codewb").set_index("codewb")["account_t_d"] * 100
CLO = EDC[EDC["group2"] == "prim edu or less"].drop_duplicates("codewb").set_index("codewb")["account_t_d"] * 100
age = pd.to_numeric(df["age"], errors="coerce")
bands = pd.cut(age, [14, 24, 34, 44, 54, 64, 200], labels=[1, 2, 3, 4, 5, 6])
d = df.assign(ageb=bands)[["economy", "economycode", "wgt", "account", "educ", "ageb", "female", "urbanicity"] + DOWN]
d = d.dropna(subset=["account", "educ", "wgt"])
d["inc"] = d["economycode"].map(INC)
print("income-group map missing for economies:", sorted(d.loc[d["inc"].isna(), "economy"].unique()))
d["hi"] = (d["educ"] >= 2).astype(int)

# ---- M3 (B62) on the two registered cell rates, all respondents with account/educ/wgt (not complete case)
devs = []
for code, g in d.groupby("economycode"):
    for flag, ref in ((1, CHI), (0, CLO)):
        s = g[g["hi"] == flag]
        if len(s) >= 30 and pd.notna(ref.get(code, np.nan)):
            devs.append({"code": code, "cell": "HI" if flag else "LO",
                         "dev": abs(np.average(s["account"], weights=s["wgt"]) * 100 - ref[code])})
DV = pd.DataFrame(devs)
m3_cell_ok = bool(DV["dev"].median() <= 1.0)
print(f"M3 (B62) education cells vs country education-frame account_t_d 2024: {len(DV)} cells / "
      f"{DV['code'].nunique()} economies; median |dev| {DV['dev'].median():.3f}pp, p90 {DV['dev'].quantile(.9):.3f}, "
      f"max {DV['dev'].max():.3f} -> {'OK' if m3_cell_ok else 'FAIL (primary UNIDENTIFIED)'}")
for cell in ("HI", "LO"):
    print(f"   {cell}: median |dev| {DV[DV.cell == cell]['dev'].median():.3f}pp (n {int((DV.cell == cell).sum())})")
gr = subprocess.run(["grep", "-c", "-i", "educ", "PAPER_DRAFT_v22.md"], capture_output=True, text=True).stdout.strip()
print(f"B62 grep v22: 'educ' {gr} lines; documented micro divergence on educ: none found (M3 on educ cited to U73/U76 "
      f"as unavailable by age band; the education-frame cell check above is new)")

n0 = len(d)
cc = d.dropna(subset=PRE + DOWN).copy()
print(f"all with account/educ/wgt {n0:,}; complete case on PRE+DOWN {len(cc):,} ({1 - len(cc) / n0:.2%} dropped)")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_lo(g, cols, weighted=True, cap=CAP):
    X = design(g, cols)
    y = g["hi"].values
    sw = g["wgt"].values if weighted else np.ones(len(g))
    lo = y == 0
    if X.shape[1] == 0:
        return float(np.average(g["account"].values[lo], weights=sw[lo])), 0.0
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = p[lo] / (1 - p[lo])
    capped = float(np.average(odds > cap, weights=sw[lo])) if cap else 0.0
    if cap:
        odds = np.minimum(odds, cap)
    return float(np.average(g["account"].values[lo], weights=sw[lo] * odds)), capped


def run(data, specs, extra=True):
    rows = []
    for (eco, code), g in data.groupby(["economy", "economycode"]):
        H, L = g[g["hi"] == 1], g[g["hi"] == 0]
        if len(H) < FLOOR or len(L) < FLOOR:
            continue
        rH, rL = np.average(H["account"], weights=H["wgt"]), np.average(L["account"], weights=L["wgt"])
        row = {"economy": eco, "code": code, "nH": len(H), "nL": len(L), "w": g["wgt"].sum(),
               "rH": rH * 100, "rL": rL * 100, "D": (rH - rL) * 100,
               "uD": (H["account"].mean() - L["account"].mean()) * 100, "inc": g["inc"].iloc[0],
               "pop": POPC.get(code, np.nan)}
        for name, cols in specs.items():
            rt, capd = rew_lo(g, cols)
            row[f"A_{name}"] = (rt - rL) * 100
            row[f"LA_{name}"] = float(logit(rt) - logit(rL))
            if extra and name == "PRE":
                row["cap_share"] = capd
                row["A_PRE_uncapped"] = (rew_lo(g, cols, cap=None)[0] - rL) * 100
                ut, _ = rew_lo(g, cols, weighted=False)
                row["uA_PRE"] = (ut - L["account"].mean()) * 100
        rows.append(row)
    return pd.DataFrame(rows).set_index("economy")


ALL = run(cc, SPECS)
print(f"economies entering (both cells >= {FLOOR}): {len(ALL)} of {cc['economy'].nunique()}")
print("M3 headline:", mi.gate_country_file("account", "account_t_d", sorted(ALL.index)))
E = ALL[ALL["inc"] != "High income"].copy()
HIc = ALL[ALL["inc"] == "High income"]
E["R_PRE"] = E["D"] - E["A_PRE"]
E["share_e"] = E["A_PRE"] / E["D"]
M2 = E[(E["nH"] >= 100) & (E["nL"] >= 100)]
print(f"developing economies {len(E)} (high-income {len(HIc)}); M2 {len(M2)} of {len(E)}; "
      f"below M2: {sorted(set(E.index) - set(M2.index))}")
dev_cc = cc[cc["economy"].isin(E.index)]
print(f"Kish neff (B6): economy-cluster {E['w'].sum() ** 2 / (E['w'] ** 2).sum():.1f} of {len(E)}; respondent-level "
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
LD = float(np.average(logit(E["rH"] / 100) - logit(E["rL"] / 100), weights=E["w"]))
print(f"\nraw D {D:+.2f}pp (unweighted-econ mean {E['uD'].mean():+.2f}); log-odds D {LD:+.3f}")
print(f"PRIMARY  A_pre {A:+.2f}pp [{ci(bA)[0]:+.2f},{ci(bA)[1]:+.2f}]   R_pre {R:+.2f}pp [{ci(bR)[0]:+.2f},{ci(bR)[1]:+.2f}]"
      f"   share A/D {share:.3f}")
print(f"  (c) log-odds absorbed {LA:+.3f} [{ci(bL)[0]:+.3f},{ci(bL)[1]:+.3f}] (of log-odds D {LD:+.3f}, share {LA / LD:.3f})")
print(f"  (d) B28 breadth {int((M2['A_PRE'] > 0).sum())} of {len(M2)} = {breadth:.3f}")
print(f"  (e) unweighted A_pre {UA:+.2f}pp")
print(f"  B61 per-economy medians: D {E['D'].median():+.2f}  A_pre {E['A_PRE'].median():+.2f}  "
      f"share {E['share_e'][E['D'] >= 3].median():.3f} (economies with D >= 3pp: {int((E['D'] >= 3).sum())})")
legs = {"a D>=3 & share>=.50": D >= 3 and share >= 0.50, "b A CI lower>0": ci(bA)[0] > 0,
        "c logit absorbed CI lower>0": LA > 0 and ci(bL)[0] > 0, "d breadth>=.60": breadth >= 0.60,
        "e unweighted A>0": UA > 0}
print("  legs", legs)
opp = share <= 0.25 and ci(bR)[0] > 0
verdict = "KEEP" if all(legs.values()) else ("DISCARD (OPPOSITE)" if opp else "DISCARD")
if not m3_cell_ok:
    verdict += " [M3 cell check FAILED: primary unidentified]"
print(f"VERDICT (primary): {verdict}")
p1 = "HIT" if share < U64_SHARE - 0.05 else ("MISS" if share >= U64_SHARE + 0.05 else "UNINFORMATIVE")
print(f"P1 share {share:.3f} vs U64 income share {U64_SHARE} (min separation 0.05) -> {p1}")
aage = wm(E, "A_ageb")
print(f"P2 age band alone absorbs {aage:+.2f}pp -> {'HIT' if aage < 0 else 'MISS'}")
print("\nSECONDARIES (no bars)")
print(f"  SEC1 FULL A {wm(E, 'A_FULL'):+.2f}pp -> residual {D - wm(E, 'A_FULL'):+.2f}pp (share absorbed "
      f"{wm(E, 'A_FULL') / D:.3f})")
print("  SEC2 alone: " + "  ".join(f"{k} {wm(E, 'A_' + k):+.2f}" for k in ["ageb", "female", "urbanicity", "inc_q",
                                                                            "emp_in", "internet_use"]))
neg = M2[M2["D"] < 0].sort_values("D")
print(f"  SEC3 M2 economies with D < 0 (primary-or-less ahead): {len(neg)} of {len(M2)}"
      + (": " + ", ".join(f"{e} {r.D:+.1f}" for e, r in neg.iterrows()) if len(neg) <= 10 else ""))
print(f"  SEC4 high-income n {len(HIc)}: D {wm(HIc, 'D'):+.2f}  A_pre {wm(HIc, 'A_PRE'):+.2f}  A_full "
      f"{wm(HIc, 'A_FULL'):+.2f}" if len(HIc) else "  SEC4 no high-income economies enter")
print(f"  SEC5 share of LO weight at cap {wm(E, 'cap_share'):.4f}; uncapped A_pre {wm(E, 'A_PRE_uncapped'):+.2f}")
loo = {e: stat(E.drop(e))[1] - A for e in E.index}
big = max(loo, key=lambda k: abs(loo[k]))
top5 = E["pop"].sort_values(ascending=False).index[:5]
s5 = stat(E.drop(top5))
print(f"  SEC6 LOO largest move of A_pre {loo[big]:+.2f}pp ({big}); without top-5 ({', '.join(top5)}): "
      f"D {s5[0]:+.2f} A_pre {s5[1]:+.2f} share {s5[1] / s5[0]:.3f}")
pw = E.dropna(subset=["pop"])
print(f"       pop_adult-weighted: D {np.average(pw['D'], weights=pw['pop']):+.2f}  A_pre "
      f"{np.average(pw['A_PRE'], weights=pw['pop']):+.2f}  R_pre {np.average(pw['R_PRE'], weights=pw['pop']):+.2f}")
halves = {0: [], 1: []}
for eco in M2.index:
    g = cc[cc["economy"] == eco]
    h = rng.integers(0, 2, len(g))
    for k in (0, 1):
        gk = g[h == k]
        H, L = gk[gk["hi"] == 1], gk[gk["hi"] == 0]
        rH, rL = np.average(H["account"], weights=H["wgt"]), np.average(L["account"], weights=L["wgt"])
        rt, _ = rew_lo(gk, PRE)
        halves[k].append(((rH - rL) * 100, (rt - rL) * 100))
H0, H1 = np.array(halves[0]), np.array(halves[1])
sb = lambda r: 2 * r / (1 + r)
for j, nm in ((0, "D"), (1, "A_pre")):
    r_ = float(np.corrcoef(H0[:, j], H1[:, j])[0, 1])
    print(f"  SEC7 B53 split-half {nm}: r {r_:+.3f}, Spearman-Brown {sb(r_):+.3f} (n {len(M2)})")
rr = float(np.corrcoef(H0[:, 0] - H0[:, 1], H1[:, 0] - H1[:, 1])[0, 1])
print(f"  SEC7 B53 split-half R_pre: r {rr:+.3f}, Spearman-Brown {sb(rr):+.3f}")
E.round(4).to_csv("u79_economies.csv")
print("\nwrote u79_economies.csv")
