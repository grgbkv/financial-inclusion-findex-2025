"""E106 — is the ECA ten a distinct regime on the AGE gap in account ownership? (agenda 58.3, slot 1 / B2)
Registered 2026-10-13 BEFORE running. Subject parent E105 (its SEC2).

FRAME: pan_grp developing panel, account_t_d, E105's log-odds gaps; E98 pair set 65 (abort if different) split into
ECA-10 (the B51 ten) and REST-55. Weights 2024 pop_adult within group.
PRIMARY (sign POSITIVE): Delta_t = mean G_age(ECA) - mean G_age(REST). KEEP iff Delta_t > 0 on both lenses in >= 4
of 5 waves; five-wave mean on each lens with 2,000-draw stratified shared bootstrap CI lower > 0 (seed 106);
unweighted pp twin five-wave mean >= +5pp; E4 analog (LOO each ECA economy: unweighted mean > 0 and >= 0.5 x full;
weighted without Russia keeps sign and >= 0.5 x full). OPPOSITE: Delta_t < 0 both lenses >= 4 waves, both CI upper < 0.
PREDICTION: five-wave mean unweighted Delta_edu < 0 with >= 4 of 5 waves < 0.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less"), "age_cat": ("age 25+", "ages 15-24")}
COL = "account_t_d"
ECA = ["Albania", "Armenia", "Bulgaria", "Georgia", "Kazakhstan", "Moldova", "North Macedonia",
       "Russian Federation", "Serbia", "Ukraine"]
N_BOOT = 2000
rng = np.random.default_rng(106)

print("=" * 108)
print("E106 — ECA-10 vs REST-55: the age gap (25+ vs 15-24) in account ownership, five waves, developing panel")
print("=" * 108)
print("B46 worked cell: ECA 60/30 -> G_age 1.25; REST 50/40 -> 0.41; Delta +0.84 > 0 -> 'ECA older out-hold young by more'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", COL))
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev, COL, y))
HEAD = dev.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


GAP, GPP, SETS = {}, {}, {}
for axis, (adv, dis) in AXES.items():
    g = grp[grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    SETS[axis] = set(S)
    GAP[axis] = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
    GPP[axis] = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)

S65 = sorted(SETS["education"] & SETS["age_cat"])
print(f"\nE98 pair set n {len(S65)} (registered 65)")
if len(S65) != 65 or any(e not in S65 for e in ECA):
    raise SystemExit("ABORT: pair set differs from E98's or an ECA economy is missing")
REST = [s for s in S65 if s not in ECA]
print(f"ECA-10 n {len(ECA)}, REST n {len(REST)}; ECA share of pair-set 2024 pop "
      f"{POP.loc[ECA].sum() / POP.loc[S65].sum():.1%}")
print(f"Kish neff ECA {kish(POP.loc[ECA]):.2f} of 10 (largest {POP.loc[ECA].idxmax()}, "
      f"{POP.loc[ECA].max() / POP.loc[ECA].sum():.1%}); REST {kish(POP.loc[REST]):.2f} of {len(REST)}; "
      f"parent pan_dev 2024 {kish(POP.dropna()):.2f}")
print("regions in the ten:", REG.reindex(ECA).value_counts().to_dict())

Ga, Ge, Pa = GAP["age_cat"], GAP["education"], GPP["age_cat"]


def gmean(G, S, t, w):
    return float(np.average(G.loc[S, t], weights=POP.loc[S])) if w else float(G.loc[S, t].mean())


def delta(G, E, R, t, w):
    return gmean(G, E, t, w) - gmean(G, R, t, w)


print("\n" + "-" * 108)
print("PRIMARY — Delta_t = mean G_age(ECA) - mean G_age(REST), log-odds")
print("-" * 108)
du, dw, dpp, de = {}, {}, {}, {}
for t in YEARS:
    du[t], dw[t] = delta(Ga, ECA, REST, t, False), delta(Ga, ECA, REST, t, True)
    dpp[t] = delta(Pa, ECA, REST, t, False)
    de[t] = delta(Ge, ECA, REST, t, False)
    print(f"{t}: Delta_u {du[t]:+.3f}  Delta_w {dw[t]:+.3f}  | pp twin u {dpp[t]:+.2f}pp  | both>0 {du[t] > 0 and dw[t] > 0}")
mu, mw, mpp = np.mean(list(du.values())), np.mean(list(dw.values())), np.mean(list(dpp.values()))

E_arr, R_arr = np.array(ECA), np.array(REST)
bu, bw = [], []
for _ in range(N_BOOT):
    e = E_arr[rng.integers(0, len(E_arr), len(E_arr))]
    r = R_arr[rng.integers(0, len(R_arr), len(R_arr))]
    bu.append(np.mean([Ga.loc[e, t].mean() - Ga.loc[r, t].mean() for t in YEARS]))
    bw.append(np.mean([np.average(Ga.loc[e, t], weights=POP.loc[e]) - np.average(Ga.loc[r, t], weights=POP.loc[r])
                       for t in YEARS]))
ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
print(f"\nfive-wave mean Delta_u {mu:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]   Delta_w {mw:+.3f} "
      f"[{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   pp twin {mpp:+.2f}pp")
loo = {e: np.mean([delta(Ga, [x for x in ECA if x != e], REST, t, False) for t in YEARS]) for e in ECA}
lmin = min(loo, key=loo.get)
w_noru = np.mean([delta(Ga, [x for x in ECA if x != "Russian Federation"], REST, t, True) for t in YEARS])
print(f"E4 analog: LOO unweighted min {loo[lmin]:+.3f} (drop {lmin}); weighted without Russia {w_noru:+.3f}")
n_pos = sum(du[t] > 0 and dw[t] > 0 for t in YEARS)
n_neg = sum(du[t] < 0 and dw[t] < 0 for t in YEARS)
legs = {"a >=4 of 5 waves both>0": n_pos >= 4, "b CI lower>0 both": ci(bu)[0] > 0 and ci(bw)[0] > 0,
        "c pp twin >= +5pp": mpp >= 5,
        "d E4 LOO/Russia": loo[lmin] > 0 and loo[lmin] >= 0.5 * mu and np.sign(w_noru) == np.sign(mw)
        and abs(w_noru) >= 0.5 * abs(mw)}
print(f"waves both>0 {n_pos}; both<0 {n_neg}")
print("legs", legs)
opp = n_neg >= 4 and ci(bu)[1] < 0 and ci(bw)[1] < 0
print(f"VERDICT (primary): {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")
me = np.mean(list(de.values()))
hit = me < 0 and sum(v < 0 for v in de.values()) >= 4
print(f"PREDICTION Delta_edu per wave " + " ".join(f"{t} {de[t]:+.3f}" for t in YEARS)
      + f"; mean {me:+.3f} -> {'HIT' if hit else 'MISS'}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
print("SEC1 B16 path, unweighted group means:")
for lab, G in [("G_age", Ga), ("G_edu", Ge), ("pp_age", Pa), ("pp_edu", GPP["education"])]:
    print(f"   {lab:7s} ECA  " + "  ".join(f"{t} {G.loc[ECA, t].mean():+.3f}" for t in YEARS))
    print(f"   {lab:7s} REST " + "  ".join(f"{t} {G.loc[REST, t].mean():+.3f}" for t in YEARS))
print("SEC2 interaction slope (OLS G_age ~ G_edu * ECA, unweighted); 2017/2021/2024 SEEN via E105:")
for t in YEARS:
    X = pd.DataFrame({"edu": Ge.loc[S65, t], "eca": [float(s in ECA) for s in S65]}, index=S65)
    X["int"] = X["edu"] * X["eca"]
    M = np.column_stack([np.ones(len(X)), X.values])
    b = np.linalg.lstsq(M, Ga.loc[S65, t].values, rcond=None)[0]
    print(f"   {t}: slope REST {b[1]:+.3f}  ECA {b[1] + b[3]:+.3f}  interaction {b[3]:+.3f}")
rs = [float(np.corrcoef(Ga.loc[ECA, a], Ga.loc[ECA, b])[0, 1]) for a, b in zip(YEARS[:-1], YEARS[1:])]
print("SEC3 B50 adjacent-wave r_u of G_age within the ten: " + "  ".join(f"{r:+.3f}" for r in rs)
      + f"  mean {np.mean(rs):+.3f}")
m4 = np.mean([du[t] for t in YEARS[:-1]])
print(f"SEC4 B51 M2-floor sensitivity (2024 excluded): four-wave mean Delta_u {m4:+.3f}, Delta_w "
      f"{np.mean([dw[t] for t in YEARS[:-1]]):+.3f}")
print("SEC6 each ECA economy, five-wave mean G_age / G_edu:")
for e in ECA:
    print(f"   {e:20s} G_age {Ga.loc[e].mean():+.3f}   G_edu {Ge.loc[e].mean():+.3f}")
other = [s for s in REST if REG.get(s) == "Europe & Central Asia"]
print(f"SEC7 other developing ECA economies in REST ({len(other)}): "
      + ", ".join(f"{s} G_age {Ga.loc[s].mean():+.3f}" for s in other))
if other:
    print(f"   broad ECA ({len(ECA) + len(other)}) vs rest five-wave mean Delta_u "
          f"{np.mean([delta(Ga, ECA + other, [s for s in REST if s not in other], t, False) for t in YEARS]):+.3f}")
pd.DataFrame({"Delta_u": du, "Delta_w": dw, "pp_u": dpp, "Delta_edu_u": de}).round(4).to_csv("e106_cells.csv")
