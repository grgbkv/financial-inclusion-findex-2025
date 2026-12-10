"""E93 — the 13-year inequality panel read ACROSS economies on the three thin axes.
Registered 2026-09-30 BEFORE running.

FRAME: pan_grp developing panel, axes education / age_cat / laborforce; headline from pan_dev group 'all'.
B20: per axis one balanced set (headline + both subgroups of account_t_d in all 5 waves + pop 2024).
X = headline account_t_d 2024-2011 (pp); Y = log-odds gap(adv - disadv) 2024 - 2011.
PRIMARY: r(X,Y) <= -0.30 on BOTH lenses on >= 2 of 3 axes, predicted NEGATIVE (B15); each counted axis
passes G6 (sign stable dropping top-5) and E4 (r_droptop >= 0.5 r_full, weighted).
B6 2,000-draw bootstrap + Kish neff (B25 vs parent); B12 LOO; B21 depths on lens splits; B13 pp twin.
SECONDARY 1 partial on 2011 headline level; 2 B16 path; 3 adjacent-window diagnostics (B14).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less"),
        "age_cat": ("age 25+", "ages 15-24"),
        "laborforce": ("in laborforce", "out of laborforce")}
COL = "account_t_d"
BAR = -0.30
N_BOOT = 2000
rng = np.random.default_rng(93)

print("=" * 108)
print("E93 — does within-country gap closing go with headline account growth, across developing economies?")
print("=" * 108)
print("B46 worked cell: X=+40pp, gap 0.60->0.30 (Y=-0.30) beside flatter economies -> r NEGATIVE -> "
      "'gaps closed most where ownership rose most'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", COL))
dev_all = fx.pan_dev
dev_grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev_all, COL, y))

HEAD = dev_all.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev_all[dev_all["year"] == 2024].set_index("countrynewwb")["pop_adult"]


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


PARENT_NEFF = kish(POP.dropna())
print(f"B25 parent pan_dev 2024 frame: n {POP.notna().sum()} Kish neff {PARENT_NEFF:.2f}")


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    return Findex.weighted_corr(pd.Series(np.asarray(x, float)), pd.Series(np.asarray(y, float)),
                                pd.Series(np.asarray(w, float)))[0]


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(v, z, w=None):
    v = np.asarray(v, float); z = np.asarray(z, float)
    Z = np.column_stack([np.ones_like(z), z])
    if w is None:
        b = np.linalg.lstsq(Z, v, rcond=None)[0]
    else:
        sw = np.sqrt(np.asarray(w, float))
        b = np.linalg.lstsq(Z * sw[:, None], v * sw, rcond=None)[0]
    return v - Z @ b


def greedy_depth(x, y, w, lens, target_pass, maxk=10):
    """Fewest greedy single-economy removals flipping the lens across the bar.
    target_pass=True: drive r to <= BAR (ascent); False: drive r above BAR (fragility)."""
    idx = list(x.index); removed = []
    for k in range(1, maxk + 1):
        best, who = None, None
        for e in idx:
            ii = [i for i in idx if i != e]
            r = rw(x[ii], y[ii], w[ii]) if lens == "w" else ru(x[ii], y[ii])
            score = r if target_pass else -r
            if best is None or score < best:
                best, who = score, e
        idx.remove(who); removed.append(who)
        r = rw(x[idx], y[idx], w[idx]) if lens == "w" else ru(x[idx], y[idx])
        if (r <= BAR) == target_pass:
            return k, removed, r
    return f">{maxk}", removed, r


rows = []
for axis, (adv, dis) in AXES.items():
    g = dev_grp[dev_grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    drop = [e for e in HEAD.index if e not in S]
    dpop = POP.reindex(drop).fillna(0)
    print("\n" + "=" * 108)
    print(f"AXIS {axis}: adv '{adv}' vs disadv '{dis}'")
    print("=" * 108)
    big = dpop.sort_values(ascending=False).index[:3].tolist()
    print(f"B20 balanced set n {len(S)}; dropped {len(drop)} ({dpop.sum() / POP.sum() * 100:.1f}% of dev pop), "
          f"largest: {', '.join(big)}")
    W = POP.reindex(S)
    G = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
    Gpp = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)
    H = HEAD.loc[S]
    X = H[2024] - H[2011]
    Y = G[2024] - G[2011]
    Ypp = Gpp[2024] - Gpp[2011]
    r_w, r_u = rw(X, Y, W), ru(X, Y)
    tw_w, tw_u = rw(X, Ypp, W), ru(X, Ypp)
    neff = kish(W)
    print(f"Kish neff {neff:.2f} on n {len(S)} (parent {PARENT_NEFF:.2f}, B25)")
    # B16 path
    print("B16 path   " + "  ".join(f"{y}" for y in YEARS))
    print("  headline med  " + " ".join(f"{np.median(H[y]):6.2f}" for y in YEARS)
          + " | wmean " + " ".join(f"{np.average(H[y], weights=W):6.2f}" for y in YEARS))
    print("  gap LO med    " + " ".join(f"{np.median(G[y]):+6.3f}" for y in YEARS)
          + " | wmean " + " ".join(f"{np.average(G[y], weights=W):+6.3f}" for y in YEARS))
    print("  gap pp med    " + " ".join(f"{np.median(Gpp[y]):+6.2f}" for y in YEARS))
    print(f"  X mean {X.mean():+.2f}pp sd {X.std(ddof=0):.2f} | Y mean {Y.mean():+.3f} sd {Y.std(ddof=0):.3f}"
          f" | share of economies with gap narrowed {np.mean(Y < 0) * 100:.1f}%")
    # G6 / E4
    g6 = fx.gate_jackknife(X, Y, W)
    ret = g6["r_droptop"] / g6["r_full"] if g6.get("r_droptop") is not None else np.nan
    # B6 bootstrap
    bw, bu = [], []
    arr = np.array(S)
    for _ in range(N_BOOT):
        ix = rng.choice(arr, len(arr), replace=True)
        x, y, w = X[ix].values, Y[ix].values, W[ix].values
        if np.std(x) > 0 and np.std(y) > 0:
            bw.append(rw(x, y, w)); bu.append(ru(x, y))
    ciw = np.percentile(bw, [2.5, 97.5]); ciu = np.percentile(bu, [2.5, 97.5])
    # B12 LOO
    loo = {}
    for lens in ("w", "u"):
        best, who = 0.0, "-"
        base = r_w if lens == "w" else r_u
        for e in S:
            ii = [i for i in S if i != e]
            r = rw(X[ii], Y[ii], W[ii]) if lens == "w" else ru(X[ii], Y[ii])
            if abs(r - base) > abs(best):
                best, who = r - base, e
        loo[lens] = (best, who)
    # SECONDARY 1 partial on 2011 headline
    z = H[2011]
    p_u = ru(resid(X, z), resid(Y, z))
    p_w = rw(resid(X, z, W), resid(Y, z, W), W)
    # SECONDARY 3 adjacent windows
    diag = []
    for t0, t1 in zip(YEARS[:-1], YEARS[1:]):
        dx = H[t1] - H[t0]; dy = G[t1] - G[t0]
        diag.append(f"{t0}->{t1} w {rw(dx, dy, W):+.3f} u {ru(dx, dy):+.3f}")
    pw, pu = r_w <= BAR, r_u <= BAR
    g6ok = bool(g6["ok"]); e4ok = bool(np.isfinite(ret) and ret >= 0.5)
    counted = pw and pu and g6ok and e4ok
    opposite = r_w >= -BAR and r_u >= -BAR
    print(f"PRIMARY r_w {r_w:+.3f} [{ciw[0]:+.3f},{ciw[1]:+.3f}]  r_u {r_u:+.3f} [{ciu[0]:+.3f},{ciu[1]:+.3f}]"
          f"  ({len(bw)} draws)")
    print(f"  G6 {g6}  E4 retention {ret:.2f}  -> counted {counted}{'  OPPOSITE PATTERN' if opposite else ''}")
    print(f"  B13 pp twin r_w {tw_w:+.3f} r_u {tw_u:+.3f}  sign agree w {np.sign(tw_w) == np.sign(r_w)}"
          f" u {np.sign(tw_u) == np.sign(r_u)}")
    print(f"  B12 LOO w {loo['w'][0]:+.3f} ({loo['w'][1]})  u {loo['u'][0]:+.3f} ({loo['u'][1]})")
    print(f"  SECONDARY 1 partial | headline 2011: w {p_w:+.3f}  u {p_u:+.3f}")
    print(f"  SECONDARY 3 diagnostic windows: " + " | ".join(diag))
    b21 = ""
    if pw != pu:
        if pw:  # weighted passes, unweighted fails
            fd = greedy_depth(X, Y, W, "w", False); ad = greedy_depth(X, Y, W, "u", True)
        else:
            fd = greedy_depth(X, Y, W, "u", False); ad = greedy_depth(X, Y, W, "w", True)
        b21 = f"fragility {fd[0]} ({', '.join(fd[1][:fd[0] if isinstance(fd[0], int) else 3])}) / " \
              f"ascent {ad[0]} ({', '.join(ad[1][:ad[0] if isinstance(ad[0], int) else 3])})"
        print(f"  B21 lens split: {b21}")
    rows.append({"axis": axis, "n": len(S), "dropped": len(drop), "neff": neff, "r_w": r_w, "r_u": r_u,
                 "ci_w_lo": ciw[0], "ci_w_hi": ciw[1], "ci_u_lo": ciu[0], "ci_u_hi": ciu[1],
                 "twin_w": tw_w, "twin_u": tw_u, "g6_ok": g6ok, "r_droptop": g6.get("r_droptop"),
                 "retention": ret, "partial_w": p_w, "partial_u": p_u, "counted": counted,
                 "opposite": opposite, "loo_w": loo["w"][0], "loo_w_who": loo["w"][1],
                 "loo_u": loo["u"][0], "loo_u_who": loo["u"][1], "b21": b21,
                 "share_narrowed": float(np.mean(Y < 0))})

R = pd.DataFrame(rows)
R.to_csv("e93_cells.csv", index=False)
print("\n" + "=" * 108)
print("VERDICT")
print("=" * 108)
print(R[["axis", "n", "neff", "r_w", "r_u", "retention", "partial_w", "partial_u", "counted", "opposite"]]
      .to_string(index=False, float_format=lambda v: f"{v:+.3f}"))
nc = int(R["counted"].sum()); no = int(R["opposite"].sum())
verdict = "KEEP" if nc >= 2 else ("DISCARD — OPPOSITE PATTERN" if no >= 2 else "DISCARD")
print(f"\ncounted axes {nc} of 3 (bar 2); opposite-pattern axes {no}")
print(f"VERDICT: {verdict}")
