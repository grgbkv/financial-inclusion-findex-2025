"""E99 — tiny published subgroup cells: a method audit of E96's education-axis statistics (agenda item 50.1).
Registered 2026-10-05 BEFORE running. Subject parent none; U52 question ancestor (strict: U52 -> E99, 2 of 3).

STEP A (listing): 2024 micro unweighted cell sizes (non-null account) per economy x pan_grp axis; cells < 100.
STEP B PRIMARY (unweighted lens): on E96's education set (65), K = economies with a 2024 education cell < 100
(expected k 6). S1 = r_u(G2021, G2024), S2 = r_u(G2011, G2024). Delta = r(set - K) - r(full).
KEEP iff Delta >= +0.10 on BOTH S1 and S2 AND each Delta > 95th pct of a random-k-drop null (2,000, seed 99).
Both Delta <= -0.10 -> DISCARD OPPOSITE. Else DISCARD. B26: no status moves whatever the result.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS
from micro import Micro

AXES = {"education": ("secondary edu or more", "prim edu or less", 65),
        "age_cat": ("age 25+", "ages 15-24", 66),
        "laborforce": ("in laborforce", "out of laborforce", 61)}
COL = "account_t_d"
BAR, N_NULL, N_BOOT = 0.10, 2000, 2000
rng_null = np.random.default_rng(99)
rng_b = np.random.default_rng(990)

print("=" * 108)
print("E99 — do sub-M2 published 2024 subgroup cells depress the education axis's cross-wave agreement?")
print("=" * 108)
print("B46 worked cell: S2 +0.24 full -> +0.36 without the six sub-floor economies; Delta +0.12 >= +0.10; null "
      "95th pct +0.06 -> passes -> 'the tiny cells pull the 13-year agreement down by about a tenth'.")

fx = Findex()
mi = Micro()
df = mi.df[mi.df["account"].notna()]
CODE = fx.pan_grp[["countrynewwb", "codewb"]].drop_duplicates().set_index("countrynewwb")["codewb"]
NAME = {v: k for k, v in CODE.items()}

# ---------------------------------------------------------------- STEP A listing
MAP = {"gender": ("female", lambda d: d["female"] == 1, lambda d: d["female"] == 2),
       "income": ("inc_q", lambda d: d["inc_q"].isin([1, 2]), lambda d: d["inc_q"].isin([3, 4, 5])),
       "education": ("educ", lambda d: d["educ"] == 1, lambda d: d["educ"].isin([2, 3])),
       "age_cat": ("age", lambda d: d["age"] < 25, lambda d: d["age"] >= 25),
       "laborforce": ("emp_in", lambda d: d["emp_in"] == 1, lambda d: d["emp_in"] == 2),
       "urbanicity": ("urbanicity", lambda d: d["urbanicity"] == 1, lambda d: d["urbanicity"] == 2)}
cells = []
for code, d in df.groupby("economycode"):
    for axis, (_, m1, m2) in MAP.items():
        cells.append({"code": code, "economy": NAME.get(code, code), "axis": axis,
                      "n1": int(m1(d).sum()), "n2": int(m2(d).sum())})
CELLS = pd.DataFrame(cells)
CELLS["min_n"] = CELLS[["n1", "n2"]].min(axis=1)
CELLS["sub"] = CELLS["min_n"] < 100
print("\nSTEP A — 2024 micro cells < 100 (M2) by axis (economies with a non-zero cell; zero-size = axis not fielded):")
for axis in MAP:
    c = CELLS[(CELLS["axis"] == axis)]
    sub = c[c["sub"] & (c["min_n"] > 0)]
    zero = c[c["min_n"] == 0]
    print(f"  {axis:<11} {len(sub):>3} sub-floor economies (min n {int(sub['min_n'].min()) if len(sub) else '-'}); "
          f"{len(zero)} with an empty cell: " + ", ".join(f"{r.economy} ({r.min_n})" for r in sub.itertuples())[:400])
CELLS.to_csv("e99_cells_listing.csv", index=False)

# ---------------------------------------------------------------- frames
dev_all = fx.pan_dev
dev_grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
HEAD = dev_all.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev_all[dev_all["year"] == 2024].set_index("countrynewwb")["pop_adult"]


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def stats(G, W, idx):
    G, W = G.loc[idx], W.loc[idx]
    o = {}
    for lens in ("u", "w"):
        f = (lambda a, b: ru(a, b)) if lens == "u" else (lambda a, b: rw(a, b, W))
        o[f"S1_{lens}"] = f(G[2021], G[2024])
        o[f"S2_{lens}"] = f(G[2011], G[2024])
        o[f"L_{lens}"] = float(np.mean([f(G[a], G[b]) for a, b in zip(YEARS[:-1], YEARS[1:])]))
    return o


GAP, SETS = {}, {}
for axis, (adv, dis, expect) in AXES.items():
    g = dev_grp[dev_grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    if len(S) != expect:
        raise SystemExit(f"ABORT: {axis} set {len(S)} != {expect}")
    SETS[axis] = S
    GAP[axis] = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)

results = {}
for axis in AXES:
    S, G = SETS[axis], GAP[axis]
    W = POP.reindex(S)
    c = CELLS[CELLS["axis"] == axis].set_index("economy")
    missing = [e for e in S if e not in c.index]
    K = [e for e in S if e in c.index and c.loc[e, "min_n"] < 100]
    print("\n" + "=" * 108)
    print(f"AXIS {axis}: n {len(S)}; not in micro {len(missing)} {missing}; K (2024 cell < 100) k = {len(K)}: "
          + ", ".join(f"{e} ({int(c.loc[e, 'min_n'])})" for e in K))
    print("=" * 108)
    if axis == "education" and len(K) == 0:
        raise SystemExit("ABORT: k = 0 on education")
    if len(K) == 0:
        print("  k = 0 -> secondary skipped")
        continue
    keep = [e for e in S if e not in K]
    full, red = stats(G, W, S), stats(G, W, keep)
    null = {k: [] for k in full}
    arr = np.array(S)
    for _ in range(N_NULL):
        drop = set(rng_null.choice(arr, len(K), replace=False))
        s = stats(G, W, [e for e in S if e not in drop])
        for k in full:
            null[k].append(s[k] - full[k])
    boot = {k: [] for k in full}
    karr = np.array(keep)
    Wk = W.loc[keep]
    for _ in range(N_BOOT):
        ix = rng_b.choice(karr, len(karr), replace=True)
        Gb = G.loc[ix].reset_index(drop=True); Wb = Wk.loc[ix].reset_index(drop=True)
        s = stats(Gb, Wb, Gb.index)
        for k in full:
            boot[k].append(s[k])
    print(f"Kish neff: full {kish(W):.2f}  reduced {kish(Wk):.2f}  parent pan_dev 2024 {kish(POP.dropna()):.2f} (B25)")
    print("B16 path, median G full : " + " ".join(f"{y} {np.median(G[y]):+.3f}" for y in YEARS))
    print("B16 path, median G red. : " + " ".join(f"{y} {np.median(G.loc[keep, y]):+.3f}" for y in YEARS))
    rec = {}
    for k in ("S1_u", "S2_u", "S1_w", "S2_w", "L_u", "L_w"):
        dlt = red[k] - full[k]
        p95 = float(np.quantile(null[k], 0.95)); pexc = float(np.mean(np.array(null[k]) >= dlt))
        ci = np.nanquantile(boot[k], [.025, .975])
        tag = "PRIMARY" if (axis == "education" and k in ("S1_u", "S2_u")) else "sec"
        print(f"  {tag:<7} {k}: full {full[k]:+.3f} -> reduced {red[k]:+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}]  "
              f"Delta {dlt:+.3f}  null 95th pct {p95:+.3f}  P(null >= Delta) {pexc:.3f}")
        rec[k] = dict(full=full[k], reduced=red[k], delta=dlt, null95=p95, p=pexc, ci_lo=ci[0], ci_hi=ci[1])
    results[axis] = (rec, K)
    if axis == "education":
        if "Ukraine" in S:
            u = [e for e in S if e != "Ukraine"]
            su = stats(G, W, u)
            print(f"  SEC5 (PEEKED, E96 LOO) Ukraine-only drop: S2_u {su['S2_u'] - full['S2_u']:+.3f}  "
                  f"S1_u {su['S1_u'] - full['S1_u']:+.3f}")
        # SEC3: E98 split-wave S_u for education pairs without K
        for other in ("age_cat", "laborforce"):
            P = sorted(set(S) & set(SETS[other]))
            Pk = [e for e in P if e not in K]

            def split(idx):
                Ga, Gb = GAP["education"].loc[idx], GAP[other].loc[idx]
                return float(np.mean([ru(Ga[a], Gb[b]) for a, b in zip(YEARS[:-1], YEARS[1:])]
                                     + [ru(Gb[a], Ga[b]) for a, b in zip(YEARS[:-1], YEARS[1:])]))
            print(f"  SEC3 E98 education x {other} split-wave S_u: full (n {len(P)}) {split(P):+.3f} -> without K "
                  f"(n {len(Pk)}) {split(Pk):+.3f}")

rec, K = results["education"]
p1 = rec["S1_u"]["delta"] >= BAR and rec["S1_u"]["delta"] > rec["S1_u"]["null95"]
p2 = rec["S2_u"]["delta"] >= BAR and rec["S2_u"]["delta"] > rec["S2_u"]["null95"]
opp = rec["S1_u"]["delta"] <= -BAR and rec["S2_u"]["delta"] <= -BAR
verdict = "KEEP" if (p1 and p2) else ("DISCARD — OPPOSITE PATTERN" if opp else "DISCARD")
print("\n" + "=" * 108)
print(f"VERDICT: S1 passes {p1}, S2 passes {p2} -> {verdict}")
rows = [{"axis": a, "stat": k, **v, "k": len(results[a][1])} for a in results for k, v in results[a][0].items()]
pd.DataFrame(rows).to_csv("e99_cells.csv", index=False)
