"""E102 — the formal-saving (depth-margin) gap trajectory on the thin axes, 2011->2024 (Program 3).
Registered 2026-10-08 BEFORE running. Subject parent none; design ancestors E34/E36 (method). B3 position 1.

FRAME: pan_grp non-high-income panel; axes education / age_cat / laborforce; outcome fin17a_17a1_d.
B20 balanced set per axis (headline + both cells at all five waves + 2024 pop). G_t = logit(adv) - logit(dis).
PRIMARY per axis: s_u, s_w = shares with dG = G2024 - G2011 < 0. PASS iff s_u >= .60, s_w >= .60,
boot lower(s_u) > .50, G6/E4 on s_w. KEEP iff >= 2 of 3 axes pass. OPPOSITE: >= 2 axes s_u,s_w <= .40, upper < .50.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less", 65),
        "age_cat": ("age 25+", "ages 15-24", 66),
        "laborforce": ("in laborforce", "out of laborforce", 61)}
COL, ACC = "fin17a_17a1_d", "account_t_d"
N_BOOT = 2000
rng = np.random.default_rng(102)

print("=" * 108)
print("E102 — did within-country FORMAL-SAVING gaps narrow 2011->2024 on education / age / labour force?")
print("=" * 108)
print("B46 worked cell: 2011 adv 20%/dis 5% -> G +1.558; 2024 40%/20% -> G +0.981; dG -0.577 < 0 -> 'narrowed' "
      "(pp gap widened 15 -> 20pp).")

fx = Findex()
print("\nG3:", fx.gate_variant("saved_formally", COL))
dev_all = fx.pan_dev
dev_grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev_all, COL, y))
POP = dev_all[dev_all["year"] == 2024].set_index("countrynewwb")["pop_adult"]
CODE = fx.pan_grp[["countrynewwb", "codewb"]].drop_duplicates().set_index("countrynewwb")["codewb"]
CELLS = pd.read_csv("e99_cells_listing.csv")


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def wide(frame, col, label=None):
    d = frame if label is None else frame[frame["group2"] == label]
    return d.pivot_table(index="countrynewwb", columns="year", values=col).reindex(columns=YEARS) * 100


def balanced(axis, col, years):
    adv, dis, _ = AXES[axis]
    g = dev_grp[dev_grp["group"] == axis]
    H, A, D = wide(dev_all, col), wide(g, col, adv), wide(g, col, dis)
    idx = H.index
    ok = H[years].notna().all(axis=1) & A.reindex(idx)[years].notna().all(axis=1) \
        & D.reindex(idx)[years].notna().all(axis=1) & POP.reindex(idx).notna()
    S = sorted(idx[ok])
    return S, A.reindex(S), D.reindex(S)


def shares(dG, W):
    nar = (dG < 0).astype(float)
    return float(nar.mean()), float(np.average(nar, weights=W))


def r_u(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


neff_parent = kish(POP.reindex(dev_all[dev_all["year"] == 2024]["countrynewwb"]).dropna())
print(f"B25 parent pan_dev 2024 neff {neff_parent:.2f}")

passes, opposite, rows = 0, 0, []
for axis in AXES:
    S, A, D = balanced(axis, COL, YEARS)
    W = POP.reindex(S)
    G = pd.DataFrame({y: logit(A[y]) - logit(D[y]) for y in YEARS}, index=S)
    Gpp = A - D
    dG = G[2024] - G[2011]
    s_u, s_w = shares(dG, W)
    print("\n" + "=" * 108)
    print(f"AXIS {axis}: balanced n {len(S)}  Kish neff {kish(W):.2f}")
    # B20 against E96's account set
    Sacc, _, _ = balanced(axis, ACC, YEARS)
    drop = sorted(set(Sacc) - set(S))
    dpop = POP.reindex(drop)
    print(f"  B20 vs account set ({len(Sacc)}): {len(drop)} dropped, pop share "
          f"{dpop.sum() / POP.reindex(Sacc).sum():.3f}, largest {dpop.idxmax() if len(drop) else '-'}; "
          f"{len(set(S) - set(Sacc))} added")
    print("  B16 path median G: " + "  ".join(f"{y} {G[y].median():+.3f}" for y in YEARS))
    print("  B16 path wmean  G: " + "  ".join(f"{y} {np.average(G[y], weights=W):+.3f}" for y in YEARS))
    print("  B16 path median adv/dis pp: " + "  ".join(f"{y} {A[y].median():.1f}/{D[y].median():.1f}" for y in YEARS))

    bs_u, bs_w, bm_u, bm_w = [], [], [], []
    arr_d, arr_w = dG.values, W.values
    for _ in range(N_BOOT):
        i = rng.integers(0, len(S), len(S))
        nar = (arr_d[i] < 0).astype(float)
        bs_u.append(nar.mean()); bs_w.append(np.average(nar, weights=arr_w[i]))
        bm_u.append(arr_d[i].mean()); bm_w.append(np.average(arr_d[i], weights=arr_w[i]))
    ci = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
    lo_u, hi_u = ci(bs_u)
    top5 = W.sort_values(ascending=False).index[:5]
    keep_idx = [s for s in S if s not in top5]
    _, s_w_drop = shares(dG.loc[keep_idx], W.loc[keep_idx])
    g6 = s_w_drop >= 0.5 and (s_w_drop - 0.5) >= 0.5 * (s_w - 0.5)
    legs = {"a s_u>=.60": s_u >= 0.60, "b s_w>=.60": s_w >= 0.60, "c lower>.50": lo_u > 0.50, "d G6/E4": g6}
    ok = all(legs.values())
    opp = s_u <= 0.40 and s_w <= 0.40 and hi_u < 0.50
    passes += ok; opposite += opp
    print(f"  PRIMARY s_u {s_u:.3f} [{lo_u:.3f},{hi_u:.3f}]  s_w {s_w:.3f} [{ci(bs_w)[0]:.3f},{ci(bs_w)[1]:.3f}]")
    print(f"  G6 top-5 ({', '.join(top5)}): s_w_drop {s_w_drop:.3f}  -> {g6}")
    print(f"  legs {legs} -> AXIS {'PASS' if ok else 'fail'}{'  (OPPOSITE pattern)' if opp else ''}")
    # secondaries
    print(f"  SEC1 mean dG u {dG.mean():+.3f} [{ci(bm_u)[0]:+.3f},{ci(bm_u)[1]:+.3f}]  "
          f"w {np.average(dG, weights=W):+.3f} [{ci(bm_w)[0]:+.3f},{ci(bm_w)[1]:+.3f}]")
    dpp = Gpp[2024] - Gpp[2011]
    spp_u, spp_w = shares(dpp, W)
    agree = float(((dpp < 0) == (dG < 0)).mean())
    print(f"  SEC3 B13 pp twin: share narrowing u {spp_u:.3f} w {spp_w:.3f}; median pp gap 2011 {Gpp[2011].median():+.1f} "
          f"-> 2024 {Gpp[2024].median():+.1f}; per-economy sign agreement log-odds vs pp {agree:.3f}")
    adj = [r_u(G[a], G[b]) for a, b in zip(YEARS[:-1], YEARS[1:])]
    print(f"  SEC4 reliability: adjacent-wave r_u " + " ".join(f"{v:+.3f}" for v in adj)
          + f" (mean {np.mean(adj):+.3f}); r_u(G2011,G2024) {r_u(G[2011], G[2024]):+.3f}")
    c = CELLS[(CELLS["axis"] == axis) & (CELLS["min_n"] > 0) & (CELLS["min_n"] < 100)]
    K = [s for s in S if CODE.get(s) in set(c["code"])]
    rest = [s for s in S if s not in K]
    k_u, k_w = shares(dG.loc[rest], W.loc[rest])
    print(f"  SEC5 B51: {len(K)} of {len(S)} with a sub-100 2024 micro cell"
          + (f" ({', '.join(K)})" if len(K) <= 10 else "") + f"; without them s_u {k_u:.3f} s_w {k_w:.3f} (2024-only listing)")
    GA = pd.DataFrame({y: logit(wide(dev_grp[dev_grp['group'] == axis], ACC, AXES[axis][0]).reindex(S)[y])
                       - logit(wide(dev_grp[dev_grp['group'] == axis], ACC, AXES[axis][1]).reindex(S)[y])
                       for y in YEARS}, index=S)
    dA = GA[2024] - GA[2011]
    a_u, a_w = shares(dA.dropna(), W.reindex(dA.dropna().index))
    print(f"  SEC6 PEEKED access gap (account_t_d) on the same set (n {dA.notna().sum()}): s_u {a_u:.3f} s_w {a_w:.3f}; "
          f"r_u(dG_save, dG_acc) {r_u(dG[dA.notna()], dA.dropna()):+.3f} (shared respondents; unbarred)")
    S14, A14, D14 = balanced(axis, COL, [2014, 2017, 2021, 2024])
    G14 = logit(A14[2024]) - logit(D14[2024]) - (logit(A14[2014]) - logit(D14[2014]))
    t_u, t_w = shares(pd.Series(G14, index=S14), POP.reindex(S14))
    print(f"  SEC7 2014->2024 on the 2014-balanced set (n {len(S14)}): s_u {t_u:.3f} s_w {t_w:.3f}")
    loo = {s: shares(dG.drop(s), W.drop(s))[1] - s_w for s in S}
    big = max(loo, key=lambda k: abs(loo[k]))
    print(f"  SEC8 B12 LOO largest move of s_w {loo[big]:+.3f} ({big})")
    rows.append({"axis": axis, "n": len(S), "neff": round(kish(W), 2), "s_u": round(s_u, 3), "lo_u": round(lo_u, 3),
                 "hi_u": round(hi_u, 3), "s_w": round(s_w, 3), "s_w_drop": round(s_w_drop, 3), "pass": ok,
                 "mean_dG_u": round(dG.mean(), 3), "mean_dG_w": round(float(np.average(dG, weights=W)), 3),
                 "acc_s_u": round(a_u, 3), "acc_s_w": round(a_w, 3), "pp_s_u": round(spp_u, 3)})

pd.DataFrame(rows).to_csv("e102_cells.csv", index=False)
print("\n" + "=" * 108)
verdict = "KEEP" if passes >= 2 else ("DISCARD (OPPOSITE: widening majority)" if opposite >= 2 else "DISCARD")
print(f"AXES PASSING {passes} of 3 (need 2); OPPOSITE {opposite} -> VERDICT: {verdict}")
