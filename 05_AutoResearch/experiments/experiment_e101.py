"""E101 — split-baseline audit of the ledger's earlier level-to-change rows (agenda item 52.1; rule B49).
Registered 2026-10-07 BEFORE running. Subject parent E95. Audit of method: B26 — no row's status moves.

Rows: E4, E5, E6, E9, E17, E37-R1/R2/R3 (E8 UNREACHABLE: fin11a reports 2024 only).
Reproduction: naive r_w on the original design vs logged value; miss > 0.03 -> NOT REPRODUCED (leaves the
denominator). D = r_split - r_naive on a common economy (x window) set, both lenses; 1,000-draw economy bootstrap.
PRIMARY: row moves as predicted iff D signed in its predicted direction >= +0.10 on BOTH lenses.
KEEP iff >= ceil(5/8 x reproduced) rows move; OPPOSITE iff that many move >= 0.10 against; <6 reproduced -> INCONCLUSIVE.
"""
import math

import numpy as np
import pandas as pd

from harness import Findex, YEARS

N_BOOT = 1000
rng = np.random.default_rng(101)
fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]


def P(col, frame=dev):
    return frame.pivot_table(index="countrynewwb", columns="year", values=col).reindex(columns=YEARS) * 100


POPY = dev.pivot_table(index="countrynewwb", columns="year", values="pop_adult")
ACC, G20, SAV, BOR, INA, G2P = (P(c) for c in ("account_t_d", "g20_any", "fin17a_17a1_d", "borrow_any_t_d",
                                                "inactive_t_d", "fing2p_acc"))
inc = grp[grp["group"] == "income"]
POOR = P("account_t_d", inc[inc["group2"] == "poorest 40%"])
RICH = P("account_t_d", inc[inc["group2"] == "richest 60%"])
GAPI = RICH - POOR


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


# Each row: list of windows; each window -> (X_naive series, X_split series, Y series, weight-year)
def single(xn, xs, y):
    return [(xn, xs, y)]


ROWS = {
    "E4": dict(logged=0.825, pred=+1, wins=single(ACC[2017] - ACC[2014], ACC[2014] - ACC[2011], INA[2017] / ACC[2017])),
    "E5": dict(logged=-0.590, pred=-1, wins=single(G20[2021] / ACC[2021], G20[2017] / ACC[2017], ACC[2024] - ACC[2021])),
    "E6": dict(logged=0.032, pred=-1, wins=single(POOR[2021] - POOR[2017], POOR[2017] - POOR[2014], GAPI[2024] - GAPI[2021])),
    "E9": dict(logged=-0.410, pred=+1, wins=single(G2P[2021], G2P[2017], ACC[2024] - ACC[2021])),
    "E17": dict(logged=0.480, pred=+1, wins=single(SAV[2021], SAV[2017], SAV[2024] - SAV[2021])),
}
WIN = [(2014, 2017, 2011), (2017, 2021, 2014), (2021, 2024, 2017)]
for name, up, down, logged in (("E37-R1", ACC, G20, 0.066), ("E37-R2", G20, SAV, 0.447), ("E37-R3", SAV, BOR, -0.126)):
    ROWS[name] = dict(logged=logged, pred=+1, wins=[(up[t], up[tm1], down[t1] - down[t]) for t, t1, tm1 in WIN])
WEIGHT_YEARS = {"pop2024": 2024, "pop2021": 2021, "pop2017": 2017}


def stack(row, econs, use_split_set, wyear):
    """Return stacked arrays (econ, xn, xs, y, w) over windows; common set if use_split_set."""
    out = []
    for xn, xs, y in row["wins"]:
        d = pd.DataFrame({"xn": xn, "xs": xs, "y": y, "w": POPY[wyear]}).reindex(econs)
        need = ["xn", "y", "w"] + (["xs"] if use_split_set else [])
        d = d.replace([np.inf, -np.inf], np.nan).dropna(subset=need)
        if len(d) < 20:  # window unreachable (e.g. g20_any 2011)
            continue
        d["econ"] = d.index
        out.append(d)
    return pd.concat(out, ignore_index=True) if out else None


ECON = sorted(dev["countrynewwb"].unique())
print("=" * 108)
print("E101 — split-baseline audit of the earlier level-to-change rows (B49). B26: no status moves.")
print("=" * 108)
print("B46 worked cell: E17 naive +0.48 -> split +0.60 => D +0.12 in the predicted + direction.")
print("E8: UNREACHABLE (fin11a reports in 2024 only; 0 economies in 2011-2021).\n")

rows = []
for name, row in ROWS.items():
    # reproduction: naive on the original design (own set), trying the plausible weight years
    rep = {}
    for wl, wy in WEIGHT_YEARS.items():
        d = stack(row, ECON, False, wy)
        rep[wl] = (rw(d["xn"], d["y"], d["w"]), len(d))
    hit = [wl for wl, (r, n) in rep.items() if abs(r - row["logged"]) <= 0.03]
    wl = hit[0] if hit else "pop2024"
    reproduced = bool(hit)
    d = stack(row, ECON, True, WEIGHT_YEARS[wl])
    nwin = len(row["wins"]) if d is None else d.groupby("econ").size().max()

    def st(dd):
        return {"n_w": rw(dd["xn"], dd["y"], dd["w"]), "s_w": rw(dd["xs"], dd["y"], dd["w"]),
                "n_u": ru(dd["xn"], dd["y"]), "s_u": ru(dd["xs"], dd["y"])}

    s = st(d)
    s["D_w"], s["D_u"] = s["s_w"] - s["n_w"], s["s_u"] - s["n_u"]
    econs = d["econ"].unique()
    groups = {e: g for e, g in d.groupby("econ")}
    B = []
    for _ in range(N_BOOT):
        ix = rng.choice(econs, len(econs), replace=True)
        bb = pd.concat([groups[e] for e in ix], ignore_index=True)
        b = st(bb)
        B.append({"D_w": b["s_w"] - b["n_w"], "D_u": b["s_u"] - b["n_u"]})
    B = pd.DataFrame(B)
    ci = B.quantile([0.025, 0.975])
    top5 = list(POPY[2024].reindex(econs).sort_values(ascending=False).index[:5])
    dt = d[~d["econ"].isin(top5)]
    s_drop = rw(dt["xs"], dt["y"], dt["w"])
    pw, pu = row["pred"] * s["D_w"], row["pred"] * s["D_u"]
    moves = bool(pw >= 0.10 and pu >= 0.10)
    against = bool(pw <= -0.10 and pu <= -0.10)
    w1 = d.drop_duplicates("econ")["w"]
    print(f"{name:<7} logged {row['logged']:+.3f} | naive own-set " + " ".join(f"{k} {v[0]:+.3f}(n{v[1]})" for k, v in rep.items())
          + f" -> {'REPRODUCED at ' + wl if reproduced else 'NOT REPRODUCED'}")
    print(f"        common set n {d['econ'].nunique()} econ ({len(d)} rows, {nwin} window(s)); Kish neff {kish(w1):.2f}")
    print(f"        naive  w {s['n_w']:+.3f} u {s['n_u']:+.3f} | split w {s['s_w']:+.3f} u {s['s_u']:+.3f}")
    print(f"        D_w {s['D_w']:+.3f} [{ci.loc[0.025, 'D_w']:+.3f},{ci.loc[0.975, 'D_w']:+.3f}]  D_u {s['D_u']:+.3f} "
          f"[{ci.loc[0.025, 'D_u']:+.3f},{ci.loc[0.975, 'D_u']:+.3f}]  predicted {'+' if row['pred'] > 0 else '-'}"
          f" -> moves as predicted {moves}{'  AGAINST' if against else ''}")
    print(f"        G6 split r_w drop top-5 {s_drop:+.3f} (full {s['s_w']:+.3f}); split |r_w| >= 0.30: "
          f"{abs(s['s_w']) >= 0.30} (descriptive only, B26)\n")
    rows.append({"row": name, "logged": row["logged"], "reproduced": reproduced, "weights": wl,
                 "n": d["econ"].nunique(), "rows": len(d), **s,
                 "D_w_lo": ci.loc[0.025, "D_w"], "D_w_hi": ci.loc[0.975, "D_w"],
                 "D_u_lo": ci.loc[0.025, "D_u"], "D_u_hi": ci.loc[0.975, "D_u"],
                 "pred": row["pred"], "moves": moves, "against": against, "split_w_droptop5": s_drop})

out = pd.DataFrame(rows)
out.to_csv("e101_cells.csv", index=False)
R = out[out["reproduced"]]
need = math.ceil(5 / 8 * len(R))
nm, na = int(R["moves"].sum()), int(R["against"].sum())
print("=" * 108)
print(f"reproduced {len(R)} of {len(out)}; need {need}; moved as predicted {nm}; moved against {na}")
print(f"median |D_w| {out['D_w'].abs().median():.3f}  median |D_u| {out['D_u'].abs().median():.3f}  (E95: 0.11-0.69)")
if len(R) < 6:
    verdict = "INCONCLUSIVE"
elif nm >= need:
    verdict = "KEEP"
elif na >= need:
    verdict = "DISCARD — OPPOSITE PATTERN"
else:
    verdict = "DISCARD"
print(f"VERDICT: {verdict}")
