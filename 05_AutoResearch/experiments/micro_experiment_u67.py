"""U67 — does matching the young (15-24) to adults 25+ on education AND income quintile AND employment account for the
2024 cross-economy NEGATIVE relation between the age fund gap and the education fund gap that U66 found education
matching alone leaves standing? 2024 micro (slot 2; agenda 69.3; U66 chain position 2 of 3). Registered 2026-10-24
BEFORE running. Subject parent U66; U66 machinery copied exactly except the matching set and the seeds.

OUTCOME: as U66 (fin24 in {1..6}; base chosen by M3 between the two declared codings; ABORT if neither median |dev| <= 1pp).
SET: developing economies in the fin24 module; complete case age/educ/female/inc_q/emp_in (China and Lesotho do not field
emp_in); young 15-24 vs 25+; edu_hi = educ 2-3. Entry all four cells >= 30; PRIMARY set M2 = all four >= 100; pop_adult.
Per economy (per half): LD = logit(r25+) - logit(rYoung); DFL reweights the young to the 25+'s educ + inc_q + emp_in
(logistic on dummies, C=1.0, cap 20): LR = logit(r25+) - logit(rYoung_rew); LG = logit(rEduHi) - logit(rEduLo).
PRIMARY (B54, seeds 670-679): r_D, r_R ten-seed mean cross-half. Per lens: (a) premise r_D <= -0.30 (sign NEGATIVE);
(b) ratio r_R / r_D <= 0.50; (c) first seed (670) 2,000-draw bootstrap (seed 67) r_R - r_D CI lower > 0; weighted also
(d) G6. Both -> KEEP; one -> keep-weighted/-unweighted. OPPOSITE: (a) holds and ratio >= 0.90 on every lens where it
holds -> DISCARD (opposite). Otherwise DISCARD.
PREDICTION (HIT/MISS): pooled LA_full (educ+inc_q+emp_in) > pooled LA_educ (education only) — the young are less often
employed, so matching them to the 25+'s employment lifts their matched rate relative to education-only matching.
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
BAR = 0.30
FLOOR = 30
SEEDS = list(range(670, 680))
brng = np.random.default_rng(67)

print("=" * 108)
print("U67 — age fund gap vs education fund gap across developing economies, before/after matching the young to the "
      "25+'s education + income quintile + employment (DFL), cross-half, 2024")
print("=" * 108)
print("B46 worked cell: A LG 1.5, LD -0.4, LR +0.2; B LG 0.5, LD +0.3, LR +0.3; C LG 1.0, LD 0.0, LR +0.3 -> r_D "
      "NEGATIVE, r_R ~ flat -> 'the young's fund lead where education gaps are wide goes with their education, income "
      "and work composition'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["fin24", "female", "educ", "inc_q", "emp_in"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
f24 = pd.to_numeric(df["fin24"], errors="coerce")
df["_fundA"] = np.where(f24.isna(), np.nan, f24.between(1, 6).astype(float))
df["_fundB"] = np.where(f24.isna() | (f24 >= 8), np.nan, f24.between(1, 6).astype(float))
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
c24 = fx.countries[fx.countries["year"] == 2024]
allc = c24[c24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
POP, REG = allc["pop_adult"], allc["regionwb24_hi"]
mod_eco = sorted(df.loc[f24.notna(), "economy"].unique())
m3 = {}
for k in ("_fundA", "_fundB"):
    m3[k] = mi.gate_country_file(k, "fin24aP", mod_eco, tol_pp=1.0)
    print(f"M3 {k}: {m3[k]}")
# median |dev| per coding (identification only)
cf = c24[c24["group"] == "all"].drop_duplicates("countrynewwb").set_index("countrynewwb")["fin24aP"] * 100
med = {}
for k in ("_fundA", "_fundB"):
    dv = [abs(mi.rate(k, economy=e)[0] - cf.get(e, np.nan)) for e in mod_eco]
    dv = [v for v in dv if pd.notna(v)]
    med[k] = float(np.median(dv)) if dv else np.inf
    print(f"M3 {k} median |dev| {med[k]:.3f}pp over {len(dv)} economies")
OUT = min(med, key=med.get)
if med[OUT] > 1.0:
    raise SystemExit("ABORT: no fin24 coding reproduces fin24aP")
print(f"outcome coding chosen by M3: {OUT} ({'all fin24 non-null' if OUT == '_fundA' else 'DK/RF excluded'})")

age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(age_=age)[["economy", "economycode", "wgt", OUT, "age_", "educ", "female", "inc_q", "emp_in"]].rename(columns={OUT: "fund"})
d = d.dropna(subset=["fund", "wgt"])
n0 = len(d)
d = d.dropna(subset=["age_", "educ", "female", "inc_q", "emp_in"]).copy()
print(f"module respondents {n0:,}; complete case age/educ/female/inc_q/emp_in {len(d):,} ({1 - len(d) / n0:.2%} dropped)")
d["old"] = (d["age_"] >= 25).astype(int)
d["ehi"] = (d["educ"] >= 2).astype(int)
d["inc"] = d["economycode"].map(INC)
d = d[d["inc"] != "High income"]


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def design(g, cols):
    return pd.get_dummies(g[cols].astype(int).astype(str), drop_first=True).astype(float).values


def rew_young(g, cols):
    X = design(g, cols)
    y = g["old"].values
    sw = g["wgt"].values
    yg = y == 0
    if X.shape[1] == 0 or len(np.unique(y)) < 2:
        return float(np.average(g["fund"].values[yg], weights=sw[yg]))
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, y, sample_weight=sw / sw.mean())
    p = m.predict_proba(X)[:, 1]
    odds = np.minimum(p[yg] / (1 - p[yg]), CAP)
    return float(np.average(g["fund"].values[yg], weights=sw[yg] * odds))


MATCH = ["educ", "inc_q", "emp_in"]


def wr(g, mask):
    return float(np.average(g.loc[mask, "fund"], weights=g.loc[mask, "wgt"]))


def cell_stats(g, extra=False):
    o, yg = g["old"] == 1, g["old"] == 0
    hi, lo = g["ehi"] == 1, g["ehi"] == 0
    rO, rY, rH, rL = wr(g, o), wr(g, yg), wr(g, hi), wr(g, lo)
    rYr = rew_young(g, MATCH)
    out = {"LD": float(logit(rO) - logit(rY)), "LR": float(logit(rO) - logit(rYr)), "LG": float(logit(rH) - logit(rL)),
           "D": (rO - rY) * 100, "R": (rO - rYr) * 100, "G": (rH - rL) * 100}
    if extra:
        out.update({"LA": float(logit(rYr) - logit(rY)), "A": (rYr - rY) * 100, "rO": rO * 100, "rY": rY * 100,
                    "C": float(np.average(g.loc[yg, "ehi"], weights=g.loc[yg, "wgt"])
                               - np.average(g.loc[o, "ehi"], weights=g.loc[o, "wgt"])),
                    "LRe": float(logit(rO) - logit(rew_young(g, ["educ"]))),
                    "LAe": float(logit(rew_young(g, ["educ"])) - logit(rY))})
    return out


rows = []
for (eco, code), g in d.groupby(["economy", "economycode"]):
    n = {"nO": int((g["old"] == 1).sum()), "nY": int((g["old"] == 0).sum()),
         "nH": int((g["ehi"] == 1).sum()), "nL": int((g["ehi"] == 0).sum())}
    if min(n.values()) < FLOOR:
        continue
    rows.append({"economy": eco, "code": code, "w": g["wgt"].sum(), **n, **cell_stats(g, extra=True)})
ALL = pd.DataFrame(rows).set_index("economy")
print(f"developing module economies entering (all four cells >= {FLOOR}): {len(ALL)} of "
      f"{d['economy'].nunique()}")
M2 = ALL[(ALL[["nO", "nY", "nH", "nL"]] >= 100).all(axis=1)].copy()
M2 = M2[M2["code"].map(POP).notna()]
print(f"M2 set (all four cells >= 100, with pop_adult): {len(M2)}; below M2: "
      f"{sorted(set(ALL.index) - set(M2.index))}")
if len(M2) < 40:
    raise SystemExit("ABORT: set < 40")
M2["pop24"] = M2["code"].map(POP).values
M2["reg"] = M2["code"].map(REG).values
W = M2["pop24"]
E = list(M2.index)
GRP = {eco: d[d["economy"] == eco] for eco in E}


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


POPALL = fx.pan_dev[fx.pan_dev["year"] == 2024]["pop_adult"]
print(f"Kish neff {kish(W):.2f} of {len(E)}; parent pan_dev 2024 {kish(POPALL):.2f} of {len(POPALL)} (B25)")


def halves(gen):
    out = {}
    for eco in E:
        g = GRP[eco]
        h = gen.integers(0, 2, len(g))
        out[eco] = [cell_stats(g[h == k]) for k in (0, 1)]
    return out


def series(Hd, key, k):
    return pd.Series({e: Hd[e][k][key] for e in E})


def xr(idx, Hd, xk, yk):
    a = list(idx)
    X1, X2, Y1, Y2 = (series(Hd, xk, 0).loc[a], series(Hd, xk, 1).loc[a], series(Hd, yk, 0).loc[a],
                      series(Hd, yk, 1).loc[a])
    ww = W.loc[a].values
    return (0.5 * (rw(X1, Y2, ww) + rw(X2, Y1, ww)), 0.5 * (ru(X1, Y2) + ru(X2, Y1)))


print("\n" + "-" * 108)
print("PRIMARY — ten-seed mean cross-half r(LG, LD) = r_D and r(LG, LR) = r_R  [B54]")
print("-" * 108)
per, H0 = [], None
for sd in SEEDS:
    Hs = halves(np.random.default_rng(sd))
    if H0 is None:
        H0 = Hs
    per.append(xr(E, Hs, "LG", "LD") + xr(E, Hs, "LG", "LR"))
per = np.array(per)  # cols: rD_w, rD_u, rR_w, rR_u
mDw, mDu, mRw, mRu = per.mean(axis=0)
print("per-seed rD w/u | rR w/u: " + "  ".join(f"{s}:{a:+.2f}/{b:+.2f}|{c:+.2f}/{e:+.2f}"
                                               for s, (a, b, c, e) in zip(SEEDS, per)))
print(f"ten-seed MEAN r_D w {mDw:+.3f} [{per[:, 0].min():+.3f},{per[:, 0].max():+.3f}]  u {mDu:+.3f} "
      f"[{per[:, 1].min():+.3f},{per[:, 1].max():+.3f}]")
print(f"ten-seed MEAN r_R w {mRw:+.3f} [{per[:, 2].min():+.3f},{per[:, 2].max():+.3f}]  u {mRu:+.3f} "
      f"[{per[:, 3].min():+.3f},{per[:, 3].max():+.3f}]")
ratio_w, ratio_u = mRw / mDw, mRu / mDu
print(f"attenuation ratio r_R / r_D: w {ratio_w:+.3f}  u {ratio_u:+.3f}")
arr = np.array(E)
F = {k: (series(H0, k, 0), series(H0, k, 1)) for k in ("LG", "LD", "LR")}


def xr_fixed(a, xk, yk):
    X1, X2 = F[xk][0].loc[a], F[xk][1].loc[a]
    Y1, Y2 = F[yk][0].loc[a], F[yk][1].loc[a]
    ww = W.loc[a].values
    return (0.5 * (rw(X1, Y2, ww) + rw(X2, Y1, ww)), 0.5 * (ru(X1, Y2) + ru(X2, Y1)))


bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[brng.integers(0, len(arr), len(arr))]
    dw_, du_ = xr_fixed(i, "LG", "LD")
    rw_, ru_ = xr_fixed(i, "LG", "LR")
    bw.append(rw_ - dw_); bu.append(ru_ - du_)
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
s0D, s0R = xr_fixed(arr, "LG", "LD"), xr_fixed(arr, "LG", "LR")
print(f"FIRST SEED (670): r_D w {s0D[0]:+.3f} u {s0D[1]:+.3f}; r_R w {s0R[0]:+.3f} u {s0R[1]:+.3f}; r_R - r_D w "
      f"{s0R[0] - s0D[0]:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]  u {s0R[1] - s0D[1]:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  (bootstrap on the first registered seed; it does not resample the split)")
top5 = W.sort_values(ascending=False).index[:5]
kp = np.array([e for e in E if e not in top5])
kD, kR = xr_fixed(kp, "LG", "LD"), xr_fixed(kp, "LG", "LR")
ret = kD[0] / s0D[0] if s0D[0] != 0 else float("nan")
g6 = bool(np.sign(kD[0]) == np.sign(s0D[0]) and ret >= 0.5 and kR[0] / kD[0] <= 0.50)
print(f"G6/E4 top-5 ({', '.join(top5)}): r_D_w {kD[0]:+.3f} (retention {ret:.2f}), r_R_w {kR[0]:+.3f}, ratio "
      f"{kR[0] / kD[0]:+.3f}, ok {g6}; unweighted r_D {kD[1]:+.3f} r_R {kR[1]:+.3f}")
prem_w, prem_u = mDw <= -BAR, mDu <= -BAR
lw = prem_w and ratio_w <= 0.50 and ci(bw)[0] > 0 and g6
lu = prem_u and ratio_u <= 0.50 and ci(bu)[0] > 0
print(f"legs: premise w {prem_w} u {prem_u}; ratio<=.50 w {ratio_w <= 0.5} u {ratio_u <= 0.5}; CI w {ci(bw)[0] > 0} "
      f"u {ci(bu)[0] > 0}; G6 {g6}  ->  lens passes w {lw} u {lu}")
held = [r for p, r in ((prem_w, ratio_w), (prem_u, ratio_u)) if p]
opp = bool(held) and all(r >= 0.90 for r in held)
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if opp else "DISCARD")
print(f"VERDICT (primary): {verdict}")
pool = lambda c: float(np.average(ALL.loc[E, c], weights=ALL.loc[E, "w"]))
print(f"PREDICTION: pooled LA_full {pool('LA'):+.4f} (A {pool('A'):+.2f}pp) vs LA_educ {pool('LAe'):+.4f} -> "
      f"{'HIT' if pool('LA') > pool('LAe') else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
T = ALL.loc[E]
print(f"SEC1 NAIVE full-sample r(LG, LD) w {rw(T['LG'], T['LD'], W):+.3f} u {ru(T['LG'], T['LD']):+.3f};  r(LG, LR) "
      f"w {rw(T['LG'], T['LR'], W):+.3f} u {ru(T['LG'], T['LR']):+.3f};  r(LG, LRe educ only = U66 form) u {ru(T['LG'], T['LRe']):+.3f}")
ag = c24[c24["group"] == "age_cat"].pivot_table(index="codewb", columns="group2", values="fin24aP") * 100
ed = c24[c24["group"] == "education"].pivot_table(index="codewb", columns="group2", values="fin24aP") * 100
cg = pd.DataFrame({"LDc": pd.Series(logit(ag["age 25+"] / 100) - logit(ag["ages 15-24"] / 100), index=ag.index),
                   "LGc": pd.Series(logit(ed["secondary edu or more"] / 100) - logit(ed["prim edu or less"] / 100),
                                    index=ed.index)})  # post-run fix: logit returns arrays; keep the codewb index
cs = cg.reindex(T["code"].values).dropna()
print(f"SEC2 country-file analogue (E112 SEC11 form) on this set n {len(cs)}: r_u {ru(cs['LGc'], cs['LDc']):+.3f}; "
      f"micro-vs-country LD r {ru(T.set_index('code').loc[cs.index, 'LD'], cs['LDc']):+.3f}, LG r "
      f"{ru(T.set_index('code').loc[cs.index, 'LG'], cs['LGc']):+.3f}")
print(f"SEC3 pooled (summed wgt) pp: D {pool('D'):+.2f}  A {pool('A'):+.2f}  R {pool('R'):+.2f};  log-odds LD "
      f"{pool('LD'):+.3f} LA {pool('LA'):+.3f} LR {pool('LR'):+.3f};  young ahead (LD<0) in {(T['LD'] < 0).mean():.3f}, "
      f"after matching (LR<0) {(T['LR'] < 0).mean():.3f}")
sb = lambda r: 2 * r / (1 + r)
for k in ("LG", "LD", "LR"):
    r_ = ru(F[k][0], F[k][1])
    print(f"SEC4 B53 split-half (seed 670) {k}: r {r_:+.3f} SB {sb(r_):+.3f}")
print(f"SEC5 cohort contrast C (young minus 25+ share educ>=secondary): median {T['C'].median():+.3f}, > 0 in "
      f"{(T['C'] > 0).mean():.3f}; naive r(C, LD) u {ru(T['C'], T['LD']):+.3f}; r(C x LG, LD) u "
      f"{ru(T['C'] * T['LG'], T['LD']):+.3f}; r(C, LG) u {ru(T['C'], T['LG']):+.3f}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC6 region-demeaned naive r_u: LD {ru(dm(T['LG']), dm(T['LD'])):+.3f}  LR {ru(dm(T['LG']), dm(T['LR'])):+.3f}")
fD = ru(T["LG"], T["LD"])
loo = {e: ru(T["LG"].drop(e), T["LD"].drop(e)) - fD for e in E}
big = max(loo, key=lambda k: abs(loo[k]))
print(f"SEC7 B12 largest LOO naive r_u(LG, LD): {loo[big]:+.3f} ({big})")
Fp = {k: (series(H0, k, 0), series(H0, k, 1)) for k in ("G", "D", "R")}
ppD = 0.5 * (ru(Fp["G"][0], Fp["D"][1]) + ru(Fp["G"][1], Fp["D"][0]))
ppR = 0.5 * (ru(Fp["G"][0], Fp["R"][1]) + ru(Fp["G"][1], Fp["R"][0]))
print(f"SEC8 B13 pp twin cross-half (seed 670) u: r_D {ppD:+.3f}  r_R {ppR:+.3f}")
print(f"SEC9 Kish neff {kish(W):.2f} of {len(E)}")
out = T[["code", "nO", "nY", "nH", "nL", "LD", "LR", "LG", "LA", "D", "A", "R", "G", "C", "LRe", "LAe"]].copy()
out["pop24"] = W
out.round(4).to_csv("u67_economies.csv")
print("\nwrote u67_economies.csv")
