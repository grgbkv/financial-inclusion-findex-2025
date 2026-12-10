"""U52 — how much of the 2024 cross-economy spread of within-country gaps is sampling error? (agenda 49.1)
Registered 2026-10-04 BEFORE running. Subject parent none; E96 a design/question ancestor. Pays B17.

Frame: micro 2024, the E96 balanced developing sets (65 / 66 / 61) joined on economycode = codewb.
G = logit(p_adv) - logit(p_dis), weighted account within economy, clip [.005,.995].
SE per economy: 500-draw respondent bootstrap (seed 52), weights carried; no PSU/strata (understates).
N = mean(SE^2)/Var(G) (u) and pop-weighted N_w. PRIMARY: N <= 0.30 on BOTH lenses on >= 2 of 3 axes AND
the 95% economy-cluster upper bound (2,000 draws, seed 520) <= 0.40 on both lenses -> KEEP. >= 2 axes with
N >= 0.50 both lenses -> OPPOSITE PATTERN. Wording qualifier: N2 (SE^2 x 2).
SECONDARIES: E96 bridge (rho vs r(G2021,G2024) and lag-1 r), M2-floor sensitivity, top-3 SE^2, micro vs
country G agreement, delta-method SE companion (B47).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS
from micro import Micro

AXES = {"education": ("secondary edu or more", "prim edu or less", 65),
        "age_cat": ("age 25+", "ages 15-24", 66),
        "laborforce": ("in laborforce", "out of laborforce", 61)}
COL = "account_t_d"
N_SE = 500
N_BOOT = 2000
BAR, UB_BAR, OPP = 0.30, 0.40, 0.50
rng_se = np.random.default_rng(52)
rng_b = np.random.default_rng(520)

print("=" * 108)
print("U52 — sampling-error share of the 2024 cross-economy variance of within-country gaps (micro)")
print("=" * 108)
print("B46 worked cell: SE^2 ~ 0.03, Var(G) ~ 0.20 -> N = 0.15 <= 0.30 -> 'sampling error is about one "
      "seventh of the cross-economy spread of the 2024 education gap'.")

fx = Findex()
dev_all = fx.pan_dev
dev_grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
HEAD = dev_all.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev_all[dev_all["year"] == 2024].set_index("countrynewwb")["pop_adult"]
CODE = fx.pan_grp[["countrynewwb", "codewb"]].drop_duplicates().set_index("countrynewwb")["codewb"]

mi = Micro()
df = mi.df
print("\nB30 coding: educ", sorted(df["educ"].dropna().unique().tolist()), "| emp_in",
      sorted(df["emp_in"].dropna().unique().tolist()), "| age min/max", df["age"].min(), df["age"].max(),
      "| account", sorted(df["account"].dropna().unique().tolist()))
MASK = {"education": (lambda d: d["educ"].isin([2, 3]), lambda d: d["educ"] == 1),
        "age_cat": (lambda d: d["age"] >= 25, lambda d: d["age"] < 25),
        "laborforce": (lambda d: d["emp_in"] == 1, lambda d: d["emp_in"] == 2)}


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def wvar(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float)
    m = np.average(x, weights=w)
    return float(np.average((x - m) ** 2, weights=w))


def noise(se2, g, w):
    return {"u": float(np.mean(se2) / np.var(g)), "w": float(np.average(se2, weights=w) / wvar(g, w))}


PARENT_NEFF = kish(POP.dropna())
rows, verdict_rows = [], []
for axis, (adv, dis, expect) in AXES.items():
    g = dev_grp[dev_grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    if len(S) != expect:
        raise SystemExit(f"ABORT: {axis} set {len(S)} != {expect}")
    Gc = pd.DataFrame({y: logit(A.loc[S, y] / 100) - logit(D.loc[S, y] / 100) for y in YEARS}, index=S)
    print("\n" + "=" * 108)
    print(f"AXIS {axis}: n {len(S)}")
    print("=" * 108)
    recs = []
    for e in S:
        d = df[df["economycode"] == CODE[e]]
        ma, md = MASK[axis][0](d), MASK[axis][1](d)
        out = {"economy": e}
        for tag, m in (("a", ma), ("d", md)):
            s = d[m & d["account"].notna() & d["wgt"].notna()]
            y, w = s["account"].to_numpy(float), s["wgt"].to_numpy(float)
            p = np.average(y, weights=w)
            out[f"p_{tag}"], out[f"n_{tag}"], out[f"neff_{tag}"] = p, len(s), kish(w)
            ix = rng_se.integers(0, len(s), (N_SE, len(s)))
            wb = w[ix]
            out[f"boot_{tag}"] = (wb * y[ix]).sum(1) / wb.sum(1)
        out["G"] = float(logit(out["p_a"]) - logit(out["p_d"]))
        gb = logit(out["boot_a"]) - logit(out["boot_d"])
        out["se2"] = float(np.var(gb, ddof=1))
        pa, pd_ = np.clip(out["p_a"], .005, .995), np.clip(out["p_d"], .005, .995)
        out["se2_delta"] = 1 / (out["neff_a"] * pa * (1 - pa)) + 1 / (out["neff_d"] * pd_ * (1 - pd_))
        out["dev_a_pp"] = out["p_a"] * 100 - A.loc[e, 2024]
        out["dev_d_pp"] = out["p_d"] * 100 - D.loc[e, 2024]
        out["G_country"] = Gc.loc[e, 2024]
        del out["boot_a"], out["boot_d"]
        recs.append(out)
    R = pd.DataFrame(recs).set_index("economy")
    W = POP.reindex(R.index)
    m3 = float(np.max(np.abs(np.r_[R["dev_a_pp"], R["dev_d_pp"]])))
    m3ok = m3 <= 1.0
    print(f"M3 subgroup rates vs country file 2024: max |dev| {m3:.2f}pp over {len(R)} economies x 2 cells"
          f" -> {'ok' if m3ok else 'FAIL'}; median |dev| "
          f"{np.median(np.abs(np.r_[R['dev_a_pp'], R['dev_d_pp']])):.2f}pp")
    print(f"SEC3 micro G vs country G 2024: r_u {ru(R['G'], R['G_country']):+.4f}  max |diff| "
          f"{np.max(np.abs(R['G'] - R['G_country'])):.3f}")
    print(f"Kish neff (economy pop weights) {kish(W):.2f} (parent {PARENT_NEFF:.2f}, B25); "
          f"cells: min n median {np.median(np.minimum(R['n_a'], R['n_d'])):.0f}, <100 in "
          f"{int((np.minimum(R['n_a'], R['n_d']) < 100).sum())}")
    G, se2 = R["G"].to_numpy(), R["se2"].to_numpy()
    Nn = noise(se2, G, W)
    N2 = noise(2 * se2, G, W)
    Nd = noise(R["se2_delta"].to_numpy(), G, W)
    print(f"Var(G) u {np.var(G):.4f} w {wvar(G, W):.4f} | mean SE^2 u {np.mean(se2):.4f} w {np.average(se2, weights=W):.4f}")
    arr = np.arange(len(R)); bN = {"u": [], "w": []}
    Wa = W.to_numpy()
    for _ in range(N_BOOT):
        ix = rng_b.choice(arr, len(arr), replace=True)
        nb = noise(se2[ix], G[ix], Wa[ix])
        for lens in ("u", "w"):
            bN[lens].append(nb[lens])
    ci = {lens: np.quantile(bN[lens], [0.025, 0.975]) for lens in ("u", "w")}
    pass_ax = all(Nn[l] <= BAR and ci[l][1] <= UB_BAR for l in ("u", "w"))
    opp_ax = all(Nn[l] >= OPP for l in ("u", "w"))
    for lens in ("w", "u"):
        print(f"PRIMARY N_{lens} {Nn[lens]:.3f} [{ci[lens][0]:.3f},{ci[lens][1]:.3f}]  rho {1 - Nn[lens]:.3f}"
              f"  | N2 (deff 2) {N2[lens]:.3f} | delta-method N {Nd[lens]:.3f}")
    print(f"  -> axis passes: {pass_ax}{'  OPPOSITE' if opp_ax else ''}")
    print(f"  delta vs bootstrap SE^2: median ratio {np.median(R['se2_delta'] / R['se2']):.2f}")
    big = R["se2"].sort_values(ascending=False).head(3)
    print("  SEC2 top-3 SE^2: " + ", ".join(f"{e} {v:.3f} (cells {R.loc[e, 'n_a']}/{R.loc[e, 'n_d']})"
                                             for e, v in big.items()))
    m2 = np.minimum(R["n_a"], R["n_d"]) >= 100
    Nm2 = noise(se2[m2.to_numpy()], G[m2.to_numpy()], Wa[m2.to_numpy()])
    print(f"  SEC2 M2-floor (both cells >= 100, n {int(m2.sum())}): N_w {Nm2['w']:.3f} N_u {Nm2['u']:.3f}")
    Gs = Gc
    r2124 = {"w": rw(Gs[2021], Gs[2024], W), "u": ru(Gs[2021], Gs[2024])}
    lag1 = {"w": np.mean([rw(Gs[a], Gs[b], W) for a, b in zip(YEARS[:-1], YEARS[1:])]),
            "u": np.mean([ru(Gs[a], Gs[b]) for a, b in zip(YEARS[:-1], YEARS[1:])])}
    for lens in ("w", "u"):
        rho = 1 - Nn[lens]
        print(f"  SEC1 bridge ({lens}): rho {rho:.3f} vs E96 r(G2021,G2024) {r2124[lens]:+.3f} (rho - r = "
              f"{rho - r2124[lens]:+.3f}); lag-1 mean {lag1[lens]:+.3f} (rho - lag1 = {rho - lag1[lens]:+.3f})")
    verdict_rows.append({"axis": axis, "n": len(R), "neff": kish(W), "N_w": Nn["w"], "N_u": Nn["u"],
                         "ci_w_lo": ci["w"][0], "ci_w_hi": ci["w"][1], "ci_u_lo": ci["u"][0], "ci_u_hi": ci["u"][1],
                         "N2_w": N2["w"], "N2_u": N2["u"], "Ndelta_w": Nd["w"], "Ndelta_u": Nd["u"],
                         "N_m2_w": Nm2["w"], "N_m2_u": Nm2["u"], "m3_max_dev": m3, "m3_ok": m3ok,
                         "r2124_w": r2124["w"], "r2124_u": r2124["u"], "lag1_w": lag1["w"], "lag1_u": lag1["u"],
                         "passes": pass_ax, "opposite": opp_ax})
    R.drop(columns=[]).assign(axis=axis)[["axis", "G", "G_country", "se2", "se2_delta", "n_a", "n_d"]] \
        .round(4).to_csv(f"u52_{axis}.csv")

V = pd.DataFrame(verdict_rows)
V.to_csv("u52_cells.csv", index=False)
npass, nopp = int(V["passes"].sum()), int(V["opposite"].sum())
print("\n" + "=" * 108)
print(f"VERDICT: {npass} of 3 axes pass -> " + ("KEEP" if npass >= 2 else
      ("DISCARD — OPPOSITE PATTERN" if nopp >= 2 else "DISCARD")))
