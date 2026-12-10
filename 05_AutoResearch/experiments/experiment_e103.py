"""E103 — the 2024 age-gap ranking (age_cat, account) against the micro 65+ share of adults 25+ (agenda 54.3).
Registered 2026-10-09 BEFORE running. Subject parent U54 (B3 position 2); design ancestor E96 (method).

G_e = logit(p_25+) - logit(p_15-24), pan_grp developing, 2024. S_e = weighted share 65+ among micro 25+.
PRIMARY sign NEGATIVE: KEEP iff r_w <= -.30, r_u <= -.30, boot CI(r_u) upper < 0, G6/E4 on r_w.
Prediction: mechanical channel small (|mean G - G'| <= .10, Spearman(G_micro, G'_micro) >= .95).
"""
import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

N_BOOT = 2000
rng = np.random.default_rng(103)

print("=" * 108)
print("E103 — is the 2024 within-country age gap in account ownership smaller where 65+ are a larger share of 25+?")
print("=" * 108)
print("B46 worked cell: 25-64 70%, 65+ 64%, p15-24 55%; S 10% -> G .620, S 25% -> G .577 (negative, ~.04 per 15 pts).")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def r_u(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def partial(x, y, z, w=None):
    w = np.ones(len(x)) if w is None else np.asarray(w, float)
    X = np.column_stack([np.ones(len(z)), z])
    W = np.diag(w)
    res = lambda v: v - X @ np.linalg.solve(X.T @ W @ X, X.T @ W @ v)
    ex, ey = res(np.asarray(x, float)), res(np.asarray(y, float))
    return float(np.sum(w * ex * ey) / np.sqrt(np.sum(w * ex ** 2) * np.sum(w * ey ** 2)))


fx = Findex()
mi = Micro()
g = fx.pan_grp
dev = g[(g["incomegroupwb24"] != "High income") & (g["group"] == "age_cat")]
piv = {y: dev[dev["year"] == y].pivot_table(index="codewb", columns="group2", values="account_t_d")
       for y in (2021, 2024)}
P = piv[2024].dropna()
POP = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]
HEAD = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["account_t_d"]
NAME = g[["codewb", "countrynewwb"]].drop_duplicates().set_index("codewb")["countrynewwb"]
print(f"pan_grp developing age_cat 2024 economies with both cells: {len(P)}")

# micro: S and the micro gaps
df = mi.df
print(f"B30 account {sorted(df['account'].dropna().unique().tolist())}")
age = pd.to_numeric(df["age"], errors="coerce")
m = df.assign(agen=age).dropna(subset=["agen", "account", "wgt"])
rows = []
for code, h in m.groupby("economycode"):
    a25 = h[h["agen"] >= 25]
    y = h[h["agen"] <= 24]
    pm = h[(h["agen"] >= 25) & (h["agen"] <= 64)]
    o = h[h["agen"] >= 65]
    if len(a25) == 0 or len(y) == 0 or len(pm) == 0:
        continue
    wr = lambda x: float(np.average(x["account"], weights=x["wgt"]))
    rows.append({"code": code, "S": 100 * o["wgt"].sum() / a25["wgt"].sum(), "n65": len(o),
                 "Gm": float(logit(wr(a25)) - logit(wr(y))), "Gp": float(logit(wr(pm)) - logit(wr(y)))})
MI = pd.DataFrame(rows).set_index("code")

idx = sorted(set(P.index) & set(MI.index) & set(POP.dropna().index))
dropped = sorted(set(P.index) - set(idx))
print(f"B20: analysis set {len(idx)} economies; dropped {len(dropped)} (no micro or no pop): "
      f"{', '.join(NAME.get(c, c) for c in dropped[:12])}; dropped pop share "
      f"{POP.reindex(dropped).sum() / POP.reindex(P.index).sum():.3f}")
T = pd.DataFrame({"G": logit(P.loc[idx, "age 25+"]) - logit(P.loc[idx, "ages 15-24"]),
                  "S": MI.loc[idx, "S"], "Gm": MI.loc[idx, "Gm"], "Gp": MI.loc[idx, "Gp"],
                  "W": POP.reindex(idx), "H": logit(HEAD.reindex(idx))}, index=idx)
T["name"] = [NAME.get(c, c) for c in idx]

rw, n = fx.weighted_corr(T["S"], T["G"], T["W"])
ru = r_u(T["S"], T["G"])
arr = T.reset_index(drop=True)
bu, bw = [], []
for _ in range(N_BOOT):
    s = arr.iloc[rng.integers(0, len(arr), len(arr))]
    bu.append(r_u(s["S"], s["G"]))
    bw.append(fx.weighted_corr(s["S"], s["G"], s["W"])[0])
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
jk = fx.gate_jackknife(T["S"], T["G"], T["W"])
e4 = jk.get("r_droptop") is not None and abs(jk["r_droptop"]) >= 0.5 * abs(rw)
neff_p = kish(POP.reindex(fx.pan_dev[fx.pan_dev["year"] == 2024]["codewb"]).dropna()) \
    if "codewb" in fx.pan_dev else float("nan")
print(f"\nKish neff {kish(T['W']):.2f} of {len(T)} (parent pan_dev 2024 {neff_p:.2f}, B25)")
print(f"S (65+ share of 25+) median {T['S'].median():.1f}%  range {T['S'].min():.1f}-{T['S'].max():.1f}%")
print(f"\nPRIMARY r_w(S,G) {rw:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {ru:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]  n {n}")
print(f"  G6: {jk}; E4 retention >= 0.5: {e4}")
legs = {"a r_w<=-.30": rw <= -0.30, "b r_u<=-.30": ru <= -0.30, "c CI(r_u) upper<0": ci(bu)[1] < 0,
        "d G6+E4": bool(jk["ok"]) and e4}
print(f"  legs {legs}")
opp = rw >= 0.30 and ru >= 0.30 and ci(bu)[0] > 0
print(f"VERDICT: {'KEEP' if all(legs.values()) else ('DISCARD (OPPOSITE)' if opp else 'DISCARD')}")

# prediction
shift = float(np.average(T["Gm"] - T["Gp"], weights=T["W"]))
shift_u = float((T["Gm"] - T["Gp"]).mean())
sp = float(T["Gm"].rank().corr(T["Gp"].rank()))
hit = abs(shift) <= 0.10 and sp >= 0.95
print(f"\nPREDICTION mechanical channel small: weighted mean G_micro - G'_micro {shift:+.4f} (unweighted {shift_u:+.4f}); "
      f"Spearman {sp:.4f} -> {'HIT' if hit else 'MISS'}")

print("\nSECONDARIES (no bars)")
P21 = piv[2021].reindex(idx).dropna()
c21 = sorted(P21.index)
G21 = logit(P21["age 25+"]) - logit(P21["ages 15-24"])
print(f"  SEC1 B50 adjacent-wave r of G (2021 vs 2024) on {len(c21)} of the set: r_u {r_u(G21, T.loc[c21, 'G']):+.3f}  "
      f"r_w {fx.weighted_corr(G21, T.loc[c21, 'G'], T.loc[c21, 'W'])[0]:+.3f}")
cells = pd.read_csv("e99_cells_listing.csv")
sub = cells[(cells["axis"] == "age_cat") & (cells["min_n"] < 100)]["code"]
subin = [c for c in idx if c in set(sub)]
Tk = T.drop(subin)
print(f"  SEC2 B51: {len(subin)} of {len(T)} economies have a sub-100 2024 age_cat cell"
      + (f" ({', '.join(T.loc[subin, 'name'])})" if len(subin) <= 10 else "")
      + f"; without them r_w {fx.weighted_corr(Tk['S'], Tk['G'], Tk['W'])[0]:+.3f}  r_u {r_u(Tk['S'], Tk['G']):+.3f} (n {len(Tk)})")
print(f"  SEC3 partial on logit headline account: r_u {partial(T['S'], T['G'], T['H']):+.3f}  "
      f"r_w {partial(T['S'], T['G'], T['H'], T['W']):+.3f};  r_u(S,H) {r_u(T['S'], T['H']):+.3f}  r_u(H,G) {r_u(T['H'], T['G']):+.3f}")
print(f"  SEC4 mechanism leg: r_u(S, G_micro 25+) {r_u(T['S'], T['Gm']):+.3f}   r_u(S, G'_micro 25-64) {r_u(T['S'], T['Gp']):+.3f}")
print(f"  SEC5 micro vs country G: r_u {r_u(T['Gm'], T['G']):+.4f}  max |diff| {float((T['Gm'] - T['G']).abs().max()):.4f}")
print(f"  SEC6 B6 r_w interval above; Kish neff {kish(T['W']):.2f}")
loo = {c: fx.weighted_corr(T.drop(c)["S"], T.drop(c)["G"], T.drop(c)["W"])[0] - rw for c in idx}
big = max(loo, key=lambda k: abs(loo[k]))
print(f"  SEC7 B12 LOO largest move of r_w {loo[big]:+.3f} ({T.loc[big, 'name']})")
T.round(4).to_csv("e103_cells.csv")
