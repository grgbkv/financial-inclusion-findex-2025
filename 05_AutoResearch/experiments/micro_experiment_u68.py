"""U68 — which SOURCE of emergency funds carries the 2024 cross-economy NEGATIVE relation between the education fund gap
and the age fund gap (U66/U67: where the education gap is wide the young are further ahead)? 2024 micro (slot 2;
agenda 70.2; U66 chain position 3 of 3). Registered 2026-10-25 BEFORE running. Subject parent U66; U66 frame and U67
cross-half machinery copied, outcome decomposed by fin24 source code.

IDENTIFICATION (mapping only, before any relation): each fin24 code 1..6 vs country-file fin24sav/fam/work/bor/sell/other
(group all, 2024) under two denominators; assign by min median |dev|; ABORT if not one-to-one or the fam code > 1pp.
SET: developing economies in the fin24 module; complete case age/educ/female; young 15-24 vs 25+; edu_hi = educ 2-3.
Entry all four cells >= 30; PRIMARY set M2 = all four >= 100, with pop_adult; abort < 40.
Per economy (per half): LG = logit(rEduHi) - logit(rEduLo); D = r25+ - rYoung (pp); D_k = s_k,25+ - s_k,young (pp),
sum_k D_k = D exactly.
PRIMARY (B54, seeds 680-689) per lens: (a) premise cross-half r(LG, D) <= -0.30; (b) r(LG, D_fam) <= -0.30;
(c) covariance share S_fam >= 0.50; (d) seed-680 bootstrap (seed 68) of r(LG, D_fam) CI upper < 0; weighted (e) G6.
Both -> KEEP; one -> keep-weighted/-unweighted. OPPOSITE: premise holds and r(LG, D_fam) >= +0.30 on every such lens.
PREDICTION (min separation 0.05): ten-seed S_fam (u) exceeds S_work (u) by >= 0.05; else UNINFORMATIVE.
"""
import warnings

import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
N_BOOT = 2000
BAR = 0.30
FLOOR = 30
SEEDS = list(range(680, 690))
brng = np.random.default_rng(68)
SRC = ["fin24sav", "fin24fam", "fin24work", "fin24bor", "fin24sell", "fin24other"]

print("=" * 108)
print("U68 — source decomposition of the age fund gap (25+ minus 15-24) against the education fund gap across developing "
      "economies, cross-half, 2024")
print("=" * 108)
print("B46 worked cell: A LG 1.5, D -4 (D_fam -5, D_work +1); B LG 0.5, D +2 (0, +2); C LG 1.0, D -1 (-2, +1) -> "
      "r(LG, D_fam) NEGATIVE, S_fam > 0.5 -> 'where the education fund gap is wide, the young's lead is mainly a lead "
      "in drawing on family or friends'.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["fin24", "female", "educ"]:
    print(f"B30 {c} value set {sorted(pd.Series(df[c].dropna().unique()).tolist())}  null {df[c].isna().sum()}")
f24 = pd.to_numeric(df["fin24"], errors="coerce")
df["_fundA"] = np.where(f24.isna(), np.nan, f24.between(1, 6).astype(float))
df["_fundB"] = np.where(f24.isna() | (f24 >= 8), np.nan, f24.between(1, 6).astype(float))
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
c24 = fx.countries[fx.countries["year"] == 2024]
allc = c24[c24["group"] == "all"].drop_duplicates("codewb").set_index("codewb")
POP, REG = allc["pop_adult"], allc["regionwb24_hi"]
mod_eco = sorted(df.loc[f24.notna(), "economy"].unique())
cfa = c24[c24["group"] == "all"].drop_duplicates("countrynewwb").set_index("countrynewwb")


def med_dev(col, cfcol):
    cf = cfa[cfcol] * 100
    dv = [abs(mi.rate(col, economy=e)[0] - cf.get(e, np.nan)) for e in mod_eco]
    dv = [v for v in dv if pd.notna(v)]
    return float(np.median(dv)) if dv else np.inf, len(dv)


med = {}
for k in ("_fundA", "_fundB"):
    med[k] = med_dev(k, "fin24aP")[0]
    print(f"M3 capacity {k} median |dev| {med[k]:.3f}pp")
OUT = min(med, key=med.get)
if med[OUT] > 1.0:
    raise SystemExit("ABORT: no fin24 coding reproduces fin24aP")
print(f"capacity coding chosen by M3: {OUT} ({'all fin24 non-null' if OUT == '_fundA' else 'DK/RF excluded'})")

print("\n" + "-" * 108)
print("IDENTIFICATION PASS — fin24 code k vs country-file source column (median |dev| pp; mapping only)")
print("-" * 108)
tab = {}
for k in range(1, 7):
    nn = np.where(f24.isna(), np.nan, (f24 == k).astype(float))
    df[f"_s{k}nn"] = nn
    df[f"_s{k}all"] = np.where(f24.isna(), 0.0, (f24 == k).astype(float))
    for den in ("nn", "all"):
        for col in SRC:
            tab[(k, den, col)] = med_dev(f"_s{k}{den}", col)[0]
T0 = pd.Series(tab).unstack(level=2)
print(T0.round(2).to_string())
den_best = min(("nn", "all"), key=lambda dn: sum(T0.xs(dn, level=1).min(axis=1)))
TD = T0.xs(den_best, level=1)
MAP = {k: TD.loc[k].idxmin() for k in TD.index}
print(f"denominator chosen: {den_best}; assignment {MAP}; per-code min |dev| "
      f"{ {k: round(float(TD.loc[k].min()), 3) for k in TD.index} }")
inv = {v: k for k, v in MAP.items()}
if len(inv) != 6 or TD.loc[inv.get("fin24fam", 1), "fin24fam"] > 1.0:
    raise SystemExit("ABORT: source mapping not one-to-one or fin24fam code not reproduced")
for k, col in MAP.items():
    print(f"M3 code {k} -> {col}: {mi.gate_country_file(f'_s{k}{den_best}', col, mod_eco, tol_pp=1.0)}")
NAME = {k: MAP[k].replace("fin24", "") for k in MAP}
KFAM, KWORK = inv["fin24fam"], inv["fin24work"]

# source shares on the capacity coding's denominator, so sum_k s_k == fund exactly
for k in range(1, 7):
    df[f"_src{k}"] = np.where(df[OUT].isna(), np.nan, (f24 == k).astype(float))
age = pd.to_numeric(df["age"], errors="coerce")
SC = [f"_src{k}" for k in range(1, 7)]
d = df.assign(age_=age)[["economy", "economycode", "wgt", OUT, "age_", "educ", "female"] + SC].rename(columns={OUT: "fund"})
d = d.dropna(subset=["fund", "wgt"])
n0 = len(d)
d = d.dropna(subset=["age_", "educ", "female"]).copy()
print(f"\nmodule respondents {n0:,}; complete case age/educ/female {len(d):,} ({1 - len(d) / n0:.2%} dropped)")
assert np.allclose(d[SC].sum(axis=1), d["fund"])
d["old"] = (d["age_"] >= 25).astype(int)
d["ehi"] = (d["educ"] >= 2).astype(int)
d["inc"] = d["economycode"].map(INC)
d = d[d["inc"] != "High income"]


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def wr(g, mask, c="fund"):
    return float(np.average(g.loc[mask, c], weights=g.loc[mask, "wgt"]))


def cell_stats(g, extra=False):
    o, yg = g["old"] == 1, g["old"] == 0
    hi, lo = g["ehi"] == 1, g["ehi"] == 0
    rO, rY, rH, rL = wr(g, o), wr(g, yg), wr(g, hi), wr(g, lo)
    out = {"LG": float(logit(rH) - logit(rL)), "LD": float(logit(rO) - logit(rY)), "D": (rO - rY) * 100}
    for k in range(1, 7):
        sO, sY = wr(g, o, f"_src{k}"), wr(g, yg, f"_src{k}")
        out[f"D{k}"] = (sO - sY) * 100
        if extra:
            out[f"sO{k}"], out[f"sY{k}"] = sO * 100, sY * 100
    if extra:
        out.update({"rO": rO * 100, "rY": rY * 100})
    return out


rows = []
for (eco, code), g in d.groupby(["economy", "economycode"]):
    n = {"nO": int((g["old"] == 1).sum()), "nY": int((g["old"] == 0).sum()),
         "nH": int((g["ehi"] == 1).sum()), "nL": int((g["ehi"] == 0).sum())}
    if min(n.values()) < FLOOR:
        continue
    rows.append({"economy": eco, "code": code, "w": g["wgt"].sum(), **n, **cell_stats(g, extra=True)})
ALL = pd.DataFrame(rows).set_index("economy")
print(f"developing module economies entering (all four cells >= {FLOOR}): {len(ALL)} of {d['economy'].nunique()}")
M2 = ALL[(ALL[["nO", "nY", "nH", "nL"]] >= 100).all(axis=1)].copy()
M2 = M2[M2["code"].map(POP).notna()]
print(f"M2 set (all four cells >= 100, with pop_adult): {len(M2)}; below M2: {sorted(set(ALL.index) - set(M2.index))}")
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


def cw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    return float(np.average((x - np.average(x, weights=w)) * (y - np.average(y, weights=w)), weights=w))


def rw(x, y, w):
    return cw(x, y, w) / np.sqrt(cw(x, x, w) * cw(y, y, w))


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


def ser(Hd, key, k, a):
    return pd.Series({e: Hd[e][k][key] for e in a})


def xstats(a, Hd, yk):
    """cross-half r (w, u) of LG vs yk, and covariance share of yk in D (w, u); pairings averaged."""
    ww = W.loc[a].values
    rws, rus, sws, sus = [], [], [], []
    for kx, ky in ((0, 1), (1, 0)):
        X, Y, Dd = ser(Hd, "LG", kx, a), ser(Hd, yk, ky, a), ser(Hd, "D", ky, a)
        rws.append(rw(X, Y, ww)); rus.append(ru(X, Y))
        sws.append(cw(X, Y, ww) / cw(X, Dd, ww)); sus.append(np.cov(X, Y)[0, 1] / np.cov(X, Dd)[0, 1])
    return np.mean(rws), np.mean(rus), np.mean(sws), np.mean(sus)


print("\n" + "-" * 108)
print(f"PRIMARY — ten-seed cross-half: premise r(LG, D); r(LG, D_fam) (code {KFAM}); share S_fam  [B54]")
print("-" * 108)
YK = ["D"] + [f"D{k}" for k in range(1, 7)]
per, H0 = {k: [] for k in YK}, None
for sd in SEEDS:
    Hs = halves(np.random.default_rng(sd))
    if H0 is None:
        H0 = Hs
    for k in YK:
        per[k].append(xstats(E, Hs, k))
per = {k: np.array(v) for k, v in per.items()}  # cols: r_w, r_u, S_w, S_u
fam = per[f"D{KFAM}"]
mPw, mPu = per["D"][:, 0].mean(), per["D"][:, 1].mean()
mFw, mFu, mSw, mSu = fam.mean(axis=0)
print("per-seed premise r w/u | fam r w/u | S_fam w/u: " + "  ".join(
    f"{s}:{per['D'][i, 0]:+.2f}/{per['D'][i, 1]:+.2f}|{fam[i, 0]:+.2f}/{fam[i, 1]:+.2f}|{fam[i, 2]:+.2f}/{fam[i, 3]:+.2f}"
    for i, s in enumerate(SEEDS)))
print(f"ten-seed MEAN premise r(LG, D) w {mPw:+.3f} [{per['D'][:, 0].min():+.3f},{per['D'][:, 0].max():+.3f}]  u {mPu:+.3f} "
      f"[{per['D'][:, 1].min():+.3f},{per['D'][:, 1].max():+.3f}]")
print(f"ten-seed MEAN r(LG, D_fam) w {mFw:+.3f} [{fam[:, 0].min():+.3f},{fam[:, 0].max():+.3f}]  u {mFu:+.3f} "
      f"[{fam[:, 1].min():+.3f},{fam[:, 1].max():+.3f}]")
print(f"ten-seed MEAN S_fam w {mSw:+.3f} [{fam[:, 2].min():+.3f},{fam[:, 2].max():+.3f}]  u {mSu:+.3f} "
      f"[{fam[:, 3].min():+.3f},{fam[:, 3].max():+.3f}]")
arr = np.array(E)
F0 = {k: (ser(H0, k, 0, E), ser(H0, k, 1, E)) for k in ["LG"] + YK}


def xr_fixed(a, yk):
    X1, X2, Y1, Y2 = F0["LG"][0].loc[a], F0["LG"][1].loc[a], F0[yk][0].loc[a], F0[yk][1].loc[a]
    ww = W.loc[a].values
    return (0.5 * (rw(X1, Y2, ww) + rw(X2, Y1, ww)), 0.5 * (ru(X1, Y2) + ru(X2, Y1)))


FK = f"D{KFAM}"
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[brng.integers(0, len(arr), len(arr))]
    a_, b_ = xr_fixed(i, FK)
    bw.append(a_); bu.append(b_)
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
s0 = xr_fixed(arr, FK)
print(f"FIRST SEED (680): r(LG, D_fam) w {s0[0]:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]  u {s0[1]:+.3f} "
      f"[{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  (bootstrap on the first registered seed; it does not resample the split)")
top5 = W.sort_values(ascending=False).index[:5]
kp = np.array([e for e in E if e not in top5])
kF = xr_fixed(kp, FK)
ret = kF[0] / s0[0] if s0[0] != 0 else float("nan")
g6 = bool(np.sign(kF[0]) == np.sign(s0[0]) and ret >= 0.5)
print(f"G6/E4 top-5 ({', '.join(top5)}): r_w(LG, D_fam) {kF[0]:+.3f} (retention {ret:.2f}), ok {g6}; unweighted {kF[1]:+.3f}")
prem_w, prem_u = mPw <= -BAR, mPu <= -BAR
lw = prem_w and mFw <= -BAR and mSw >= 0.50 and ci(bw)[1] < 0 and g6
lu = prem_u and mFu <= -BAR and mSu >= 0.50 and ci(bu)[1] < 0
print(f"legs: premise w {prem_w} u {prem_u}; r_fam<=-.30 w {mFw <= -BAR} u {mFu <= -BAR}; S_fam>=.50 w {mSw >= 0.5} "
      f"u {mSu >= 0.5}; CI w {ci(bw)[1] < 0} u {ci(bu)[1] < 0}; G6 {g6}  ->  lens passes w {lw} u {lu}")
held = [r for p, r in ((prem_w, mFw), (prem_u, mFu)) if p]
opp = bool(held) and all(r >= BAR for r in held)
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if opp else "DISCARD")
print(f"VERDICT (primary): {verdict}")
sWk = per[f"D{KWORK}"][:, 3].mean()
pred = "UNINFORMATIVE" if abs(mSu - sWk) < 0.05 else ("HIT" if mSu > sWk else "MISS")
print(f"PREDICTION (min separation 0.05): S_fam u {mSu:+.3f} vs S_work u {sWk:+.3f} (diff {mSu - sWk:+.3f}) -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 all six sources, ten-seed mean cross-half: r(LG, D_k) w / u ; share S_k w / u")
for k in range(1, 7):
    p = per[f"D{k}"].mean(axis=0)
    print(f"     code {k} {NAME[k]:>6}: r w {p[0]:+.3f} u {p[1]:+.3f};  S w {p[2]:+.3f} u {p[3]:+.3f}")
print(f"     sum of S_k: w {sum(per[f'D{k}'][:, 2].mean() for k in range(1, 7)):+.3f}  u "
      f"{sum(per[f'D{k}'][:, 3].mean() for k in range(1, 7)):+.3f}  (1 by construction)")
T = ALL.loc[E]
print("SEC2 NAIVE full-sample: r(LG, D) w {:+.3f} u {:+.3f}; per source r_u / S_u: ".format(
    rw(T["LG"], T["D"], W), ru(T["LG"], T["D"])) + "  ".join(
    f"{NAME[k]} {ru(T['LG'], T[f'D{k}']):+.2f}/{np.cov(T['LG'], T[f'D{k}'])[0, 1] / np.cov(T['LG'], T['D'])[0, 1]:+.2f}"
    for k in range(1, 7)))
lg = [xstats(E, halves(np.random.default_rng(sd)), "LD")[:2] for sd in SEEDS[:3]]
print(f"SEC3 logit premise cross-half r(LG, LD) (U66 form, first three seeds) w {np.mean([v[0] for v in lg]):+.3f} "
      f"u {np.mean([v[1] for v in lg]):+.3f}")
pool = lambda c: float(np.average(T[c], weights=T["w"]))
print("SEC4 pooled (summed wgt) main-source shares, 25+ vs 15-24 (pp): " + "  ".join(
    f"{NAME[k]} {pool(f'sO{k}'):.1f}/{pool(f'sY{k}'):.1f}" for k in range(1, 7)) +
      f";  capacity {pool('rO'):.1f}/{pool('rY'):.1f}")
sb = lambda r: 2 * r / (1 + r)
for k in ("LG", "D", FK, f"D{KWORK}"):
    r_ = ru(F0[k][0], F0[k][1])
    print(f"SEC5 B53 split-half (seed 680) {k}: r {r_:+.3f} SB {sb(r_):+.3f}")
try:
    ag = c24[c24["group"] == "age_cat"].pivot_table(index="codewb", columns="group2", values="fin24fam") * 100
    ed = c24[c24["group"] == "education"].pivot_table(index="codewb", columns="group2", values="fin24aP") * 100
    cg = pd.DataFrame({"Dfc": ag["age 25+"] - ag["ages 15-24"],
                       "LGc": pd.Series(logit(ed["secondary edu or more"] / 100) - logit(ed["prim edu or less"] / 100),
                                        index=ed.index)})
    cs = cg.reindex(T["code"].values).dropna()
    print(f"SEC6 country-file analogue r_u(LG_edu fin24aP, age gap fin24fam pp) n {len(cs)}: {ru(cs['LGc'], cs['Dfc']):+.3f}; "
          f"micro-vs-country D_fam r {ru(T.set_index('code').loc[cs.index, FK], cs['Dfc']):+.3f}")
except Exception as ex:  # split cells may not exist for the source columns
    print(f"SEC6 country-file analogue not computable: {ex!r}")
dm = lambda v: v - v.groupby(M2["reg"]).transform("mean")
print(f"SEC7 region-demeaned naive r_u: D {ru(dm(T['LG']), dm(T['D'])):+.3f}  D_fam {ru(dm(T['LG']), dm(T[FK])):+.3f}")
fF = ru(T["LG"], T[FK])
loo = {e: ru(T["LG"].drop(e), T[FK].drop(e)) - fF for e in E}
big = max(loo, key=lambda k: abs(loo[k]))
print(f"SEC8 B12 largest LOO naive r_u(LG, D_fam): {loo[big]:+.3f} ({big})")
print(f"SEC9 Kish neff {kish(W):.2f} of {len(E)}")
cols = ["code", "nO", "nY", "nH", "nL", "LG", "LD", "D"] + [f"D{k}" for k in range(1, 7)]
out = T[cols].rename(columns={f"D{k}": f"D_{NAME[k]}" for k in range(1, 7)})
out["pop24"] = W
out.round(4).to_csv("u68_economies.csv")
print("\nwrote u68_economies.csv")
