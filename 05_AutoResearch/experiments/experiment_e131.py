"""E131 — EXPLORATORY audit (agenda 87.1 = v22 Sec14 item 60; parent none). Registered 2026-11-12 BEFORE running.
Is the weak 2014 row of the thin-frame persistence matrices general across the ten level-persistence experiments
(E110 E111 E112 E120 E123 E124 E125 E127 E128 E129), and does it read as a NOISY 2014 BASELINE or DISTANCE DECAY?

Data: committed e<n>_cells.csv only. Per experiment, both lenses (r_u Pearson; r_w 2024 pop_adult weighted):
  D1 = r(17,24) - r(14,24)    D3 = r(17,24) - r(14,21)    D2 = r(14,17) - mean(r(17,21), r(21,24))
Tally (sign POSITIVE): WEAK-ROW-GENERAL iff D1 > 0 in >= 8 of 10 AND median D1 >= +0.10.
Class (if general): NOISY-BASELINE iff med D3 >= +0.10 AND med D2 <= -0.10; DISTANCE iff |med D3| < 0.05 AND
med D2 > -0.05; else MIXED. Verdict on r_u; r_w must agree or LENS-SPLIT.
"""
import numpy as np
import pandas as pd

EXPS = {"E110": ("laborforce", "fin24aP", 71), "E111": ("education", "fin24aP", 66), "E112": ("age_cat", "fin24aP", 67),
        "E120": ("laborforce", "borrow_any_t_d", 74), "E123": ("education", "g20_any", 55),
        "E124": ("laborforce", "g20_any", 60), "E125": ("age_cat", "g20_any", 56),
        "E127": ("education", "borrow_any_t_d", 69), "E128": ("age_cat", "borrow_any_t_d", 70),
        "E129": ("education", "fin22b", 62)}
W = [2014, 2017, 2021, 2024]
N_BOOT = 1000
rng = np.random.default_rng(131)


def rw(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def corrs(G, w, lens):
    out = {}
    for i, a in enumerate(W):
        for b in W[i + 1:]:
            x, y = G[a].values, G[b].values
            if lens == "u":
                out[(a, b)] = float(np.corrcoef(x, y)[0, 1])
            elif lens == "w":
                out[(a, b)] = rw(x, y, w)
            else:
                out[(a, b)] = float(pd.Series(x).rank().corr(pd.Series(y).rank()))
    return out


def ds(c):
    d1 = c[(2017, 2024)] - c[(2014, 2024)]
    d3 = c[(2017, 2024)] - c[(2014, 2021)]
    d2 = c[(2014, 2017)] - 0.5 * (c[(2017, 2021)] + c[(2021, 2024)])
    return d1, d3, d2


print("=" * 100)
print("E131 — weak-2014-row tally over the ten thin-frame level-persistence experiments (committed cells only)")
print("=" * 100)
print("B46 worked cell: r14,24 .30 r17,24 .60 r14,21 .35 r14,17 .40 r17,21 .70 r21,24 .70 -> D1 +.30 D3 +.25 D2 -.30")
rows = []
for e, (axis, item, n_reg) in EXPS.items():
    T = pd.read_csv(f"{e.lower()}_cells.csv", index_col=0)
    pre = "Gfund_" if "Gfund_2014" in T.columns else "G_"
    G = T[[f"{pre}{y}" for y in W]].copy()
    G.columns = W
    ok = G.notna().all(axis=1) & T["pop"].notna()
    G, w = G[ok], T.loc[ok, "pop"].values
    if len(G) != n_reg:
        print(f"{e}: ABORT row count {len(G)} != registered {n_reg}")
        continue
    row = {"exp": e, "axis": axis, "item": item, "n": len(G), "neff": float(w.sum() ** 2 / (w ** 2).sum())}
    for lens in ("u", "w", "s"):
        c = corrs(G, w, lens)
        for k, v in c.items():
            row[f"r{lens}_{str(k[0])[2:]}{str(k[1])[2:]}"] = v
        row[f"D1_{lens}"], row[f"D3_{lens}"], row[f"D2_{lens}"] = ds(c)
    bs = []
    Gv = G.values
    for _ in range(N_BOOT):
        ix = rng.integers(0, len(Gv), len(Gv))
        Gb = pd.DataFrame(Gv[ix], columns=W)
        bs.append(ds(corrs(Gb, w[ix], "u"))[1])
    row["D3u_lo"], row["D3u_hi"] = np.percentile(bs, [2.5, 97.5])
    rows.append(row)
R = pd.DataFrame(rows).set_index("exp")
pd.set_option("display.width", 200)
print("\nPer-experiment unweighted matrix entries and discriminators")
print(R[["axis", "item", "n", "neff", "ru_1424", "ru_1724", "ru_1421", "ru_1417", "ru_1721", "ru_2124",
         "D1_u", "D3_u", "D3u_lo", "D3u_hi", "D2_u"]].round(3).to_string())
print("\nWeighted lens")
print(R[["rw_1424", "rw_1724", "rw_1421", "rw_1417", "rw_1721", "rw_2124", "D1_w", "D3_w", "D2_w"]].round(3).to_string())


def classify(lens):
    d1, d3, d2 = R[f"D1_{lens}"], R[f"D3_{lens}"], R[f"D2_{lens}"]
    npos = int((d1 > 0).sum())
    general = npos >= 8 and d1.median() >= 0.10
    if not general:
        cls = "NOT-GENERAL"
    elif d3.median() >= 0.10 and d2.median() <= -0.10:
        cls = "NOISY-BASELINE"
    elif abs(d3.median()) < 0.05 and d2.median() > -0.05:
        cls = "DISTANCE"
    else:
        cls = "MIXED"
    print(f"lens {lens}: D1>0 in {npos} of {len(R)}, median D1 {d1.median():+.3f}; median D3 {d3.median():+.3f} "
          f"(D3>0 in {int((d3 > 0).sum())}); median D2 {d2.median():+.3f} (D2<0 in {int((d2 < 0).sum())}) -> {cls}")
    return cls


print("\nTALLY AND CLASSIFICATION")
cu, cw = classify("u"), classify("w")
cs = classify("s")
print(f"VERDICT (r_u): {cu}; weighted {cw} -> {'AGREE' if cu == cw else 'LENS-SPLIT'}; Spearman twin {cs}")
print("\nSECONDARY: D3 (r_u) bootstrap intervals clearing zero: "
      f"{int((R['D3u_lo'] > 0).sum())} of {len(R)}; by axis medians:")
print(R.groupby("axis")[["D1_u", "D3_u", "D2_u"]].median().round(3).to_string())
print("\nby item medians:")
print(R.groupby("item")[["D1_u", "D3_u", "D2_u"]].median().round(3).to_string())
R.round(4).to_csv("e131_cells.csv")
print("\nwrote e131_cells.csv")
