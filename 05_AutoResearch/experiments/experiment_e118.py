"""E118 — in the 2021 country file, where the EDUCATION gap in emergency funds (fin24aP) is widest, are the young
(15-24) most nearly level with adults 25+ in naming their OWN SAVINGS as the main source (fin24sav)? A cross-file,
different-wave check of U68's secondary reading. Registered 2026-10-28 BEFORE running (slot 1 / B2: age_cat frame;
agenda 72.3 = v19 item 52; subject parent U68, disclosed as position 4 on the capped U66 chain under the strict reading).

FRAME: pan_grp developing panel. X = LG = logit(fin24aP sec+) - logit(fin24aP prim-), clip [.005,.995];
Y = D_sav = fin24sav(25+) - fin24sav(15-24), pp. Set: both cells of each + fin24fam age cells + 2024 pop_adult.
Structural count printed before registration: 2021 52 / 2024 56 / both 44.
B54 not applicable (no 2021 micro): bar tightened by U68's naive-minus-cross-half gap on this term (0.07) -> -0.37.
PRIMARY (sign NEGATIVE): r(LG_2021, D_sav_2021). KEEP iff r_w <= -0.37 AND r_u <= -0.37; 2,000-draw bootstrap CI
upper < 0 both (seed 118); G6 sign + E4 retention >= 0.5 (weighted). One lens -> keep-weighted/unweighted.
OPPOSITE both >= +0.30.
PREDICTION (min separation 0.05): r_u(LG, D_sav) - r_u(LG, D_fam) <= -0.05 in 2021.
"""
import numpy as np
import pandas as pd

from harness import Findex

FUND = "fin24aP"
SRC = ["fin24sav", "fin24fam", "fin24work", "fin24bor", "fin24sell"]
BAR = -0.37
N_BOOT = 2000
rng = np.random.default_rng(118)
OLD, YNG = "age 25+", "ages 15-24"
EHI, ELO = "secondary edu or more", "prim edu or less"

print("=" * 108)
print("E118 — education fund gap (fin24aP) vs age gap in own-savings-as-main-source (fin24sav), 2021 country file")
print("=" * 108)
print("B46 worked cell: A LG 1.5, D_sav -3; B LG 0.5, D_sav +4; C LG 1.0, D_sav +1 -> r NEGATIVE -> 'where the "
      "education fund gap is widest, the young are most nearly level with or ahead of 25+ on own savings'.")

fx = Findex()
print("\nG3:", fx.gate_variant("resilience", FUND), "(declared reading: 'possible to come up with emergency funds')")
print("G3: fin24sav DECLARED 'main source of emergency funds: savings', outside the registry")
dev = fx.pan_dev
for y in (2021, 2024):
    print(f"G4 {FUND} {y}:", fx.gate_coverage(dev, FUND, y))
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
REG = dev[dev["year"] == 2024].set_index("countrynewwb")["regionwb24_hi"]
print("group2 labels seen:", sorted(grp[grp["group"].isin(["age_cat", "education"])]["group2"].unique()))


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(v, Z, w=None):
    Z = np.column_stack([np.ones(len(v))] + [np.asarray(z, float) for z in Z])
    v = np.asarray(v, float)
    sw = np.ones(len(v)) if w is None else np.sqrt(np.asarray(w, float))
    b = np.linalg.lstsq(Z * sw[:, None], v * sw, rcond=None)[0]
    return v - Z @ b


def cell(axis, k, col, y):
    s = grp[(grp["group"] == axis) & (grp["group2"] == k) & (grp["year"] == y)]
    return s.set_index("countrynewwb")[col] * 100


def build(y):
    eh, el = cell("education", EHI, FUND, y), cell("education", ELO, FUND, y)
    po, py = cell("age_cat", OLD, FUND, y), cell("age_cat", YNG, FUND, y)
    d = pd.DataFrame({"LG": pd.Series(logit(eh), eh.index) - pd.Series(logit(el.reindex(eh.index)), eh.index),
                      "D_cap": po - py.reindex(po.index)})
    for c in SRC:
        d["D_" + c[5:]] = cell("age_cat", OLD, c, y) - cell("age_cat", YNG, c, y)
    d = d.join(POP.rename("pop"))
    ok = d[["LG", "D_sav", "D_fam", "pop"]].notna().all(axis=1) & eh.reindex(d.index).notna() & el.reindex(d.index).notna()
    return d[ok].sort_index()


T21, T24 = build(2021), build(2024)
print(f"\nB57 set 2021 n {len(T21)} (structural 52); 2024 n {len(T24)} (structural 56)")
if len(T21) < 40:
    raise SystemExit("ABORT: 2021 set < 40")
miss = sorted(set(dev["countrynewwb"].unique()) - set(T21.index))
pm = POP.reindex(miss).fillna(0)
print(f"  2021: dropped {len(miss)} of the developing panel, {pm.sum() / POP.sum():.1%} of dev pop; largest "
      f"{pm.sort_values(ascending=False).index[:5].tolist()}")
W = T21["pop"]
print(f"B25/B6 Kish neff {kish(W):.2f} of {len(T21)}; parent pan_dev 2024 {kish(POP.dropna()):.2f} of {POP.notna().sum()}")
top5 = W.sort_values(ascending=False).index[:5]
print(f"G6 top-5 by population: {', '.join(top5)}")
print(f"medians 2021: LG {T21['LG'].median():+.3f}  D_cap {T21['D_cap'].median():+.2f}pp  D_sav {T21['D_sav'].median():+.2f}pp  "
      f"D_fam {T21['D_fam'].median():+.2f}pp")

print("\n" + "-" * 108)
print("PRIMARY — r(LG_2021, D_sav_2021), registered sign NEGATIVE, bar -0.37 (B54 substitute)")
print("-" * 108)
x, y = T21["LG"], T21["D_sav"]
r_w, r_u = rw(x, y, W), ru(x, y)
arr = np.array(T21.index)
bw, bu = [], []
for _ in range(N_BOOT):
    i = arr[rng.integers(0, len(arr), len(arr))]
    bw.append(rw(x.loc[i], y.loc[i], W.loc[i]))
    bu.append(ru(x.loc[i], y.loc[i]))
ci = lambda v: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5)))
kp = [s for s in T21.index if s not in top5]
r_drop = rw(x.loc[kp], y.loc[kp], W.loc[kp])
ret = r_drop / r_w if r_w != 0 else float("nan")
g6 = bool(np.sign(r_drop) == np.sign(r_w) and ret >= 0.5)
print(f"r_w {r_w:+.3f} [{ci(bw)[0]:+.3f},{ci(bw)[1]:+.3f}]   r_u {r_u:+.3f} [{ci(bu)[0]:+.3f},{ci(bu)[1]:+.3f}]")
print(f"G6/E4: r_w without top-5 {r_drop:+.3f}, retention {ret:.2f}, ok {g6}; r_u without top-5 {ru(x.loc[kp], y.loc[kp]):+.3f}")
lw = r_w <= BAR and ci(bw)[1] < 0 and g6
lu = r_u <= BAR and ci(bu)[1] < 0
print(f"lens passes: w {lw}  u {lu}")
verdict = ("KEEP" if lw and lu else "KEEP-WEIGHTED" if lw else "KEEP-UNWEIGHTED" if lu
           else "DISCARD (OPPOSITE)" if (r_w >= 0.30 and r_u >= 0.30) else "DISCARD")
print(f"VERDICT (primary): {verdict}")

print("\n" + "-" * 108)
print("PREDICTION (B56) — r_u(LG, D_sav) - r_u(LG, D_fam), 2021")
print("-" * 108)
rf = ru(x, T21["D_fam"])
diff = r_u - rf
pred = "HIT" if diff <= -0.05 else "MISS" if diff >= 0.05 else "UNINFORMATIVE"
print(f"r_u sav {r_u:+.3f}  fam {rf:+.3f}  difference {diff:+.3f} -> {pred}")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
for lab, T in (("2021", T21), ("2024 [SEEN via U68 micro twin]", T24)):
    Wt = T["pop"]
    print(f"{lab}: n {len(T)}, Kish {kish(Wt):.2f}")
    for c in ["D_cap"] + ["D_" + s[5:] for s in SRC]:
        m = T[["LG", c]].dropna()
        if len(m) < 30:
            print(f"   {c:8s} n {len(m)} < 30, not printed")
            continue
        print(f"   r(LG, {c:7s}) n {len(m):2d}  w {rw(m['LG'], m[c], Wt.loc[m.index]):+.3f}  u {ru(m['LG'], m[c]):+.3f}")
    pu_ = ru(resid(T["LG"], [T["D_cap"]]), resid(T["D_sav"], [T["D_cap"]]))
    pw_ = rw(resid(T["LG"], [T["D_cap"]], Wt), resid(T["D_sav"], [T["D_cap"]], Wt), Wt)
    print(f"   partial r(LG, D_sav | D_cap)  w {pw_:+.3f}  u {pu_:+.3f}")

B = T21.index.intersection(T24.index)
print(f"\nboth-wave set n {len(B)}:")
for lab, T in (("2021", T21), ("2024", T24)):
    print(f"   {lab}: r(LG, D_sav) w {rw(T.loc[B, 'LG'], T.loc[B, 'D_sav'], T.loc[B, 'pop']):+.3f}  "
          f"u {ru(T.loc[B, 'LG'], T.loc[B, 'D_sav']):+.3f}")
print(f"B50 adjacent-wave r (2021 -> 2024) on the {len(B)}: LG u {ru(T21.loc[B, 'LG'], T24.loc[B, 'LG']):+.3f}  "
      f"D_sav u {ru(T21.loc[B, 'D_sav'], T24.loc[B, 'D_sav']):+.3f}  D_fam u {ru(T21.loc[B, 'D_fam'], T24.loc[B, 'D_fam']):+.3f}")

L = pd.read_csv("e99_cells_listing.csv")
SUB = sorted(set(L[(L["axis"] == "age_cat") & L["sub"]]["economy"]) | set(L[(L["axis"] == "education") & L["sub"]]["economy"]))
s21 = [s for s in T21.index if s in SUB]
s24 = [s for s in T24.index if s in SUB]
print(f"B51: sub-100 2024 age_cat/education economies: in 2021 set {len(s21)} {s21}; in 2024 set {len(s24)}")
k21 = [s for s in T21.index if s not in SUB]
k24 = [s for s in T24.index if s not in SUB]
print(f"   2021 primary without them (n {len(k21)}): w {rw(T21.loc[k21, 'LG'], T21.loc[k21, 'D_sav'], T21.loc[k21, 'pop']):+.3f}"
      f"  u {ru(T21.loc[k21, 'LG'], T21.loc[k21, 'D_sav']):+.3f}")
print(f"   2024 calibration without them (n {len(k24)}): u {ru(T24.loc[k24, 'LG'], T24.loc[k24, 'D_sav']):+.3f}")

rg = REG.reindex(T21.index)
dm = lambda v: v - v.groupby(rg).transform("mean")
print(f"region-demeaned 2021 r_u {ru(dm(x), dm(y)):+.3f}")
loo = [ru(x.drop(s), y.drop(s)) for s in T21.index]
print(f"B12 LOO r_u range [{min(loo):+.3f}, {max(loo):+.3f}]")

out = T21.add_suffix("_21").join(T24.add_suffix("_24"), how="outer")
out.to_csv("e118_cells.csv")
print("\nwrote e118_cells.csv")
