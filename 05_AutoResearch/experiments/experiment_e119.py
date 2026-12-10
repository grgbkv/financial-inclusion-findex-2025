"""E119 — measurement audit of v19 section 10.8's 2017->2021 flip in the AGE gap on fin24aP (25+ minus 15-24). Is the
step specific to the emergency-fund item, or shared by other items asked of the same respondents in the same waves
(a sample / mode signal)? Registered 2026-10-28 BEFORE running (slot 3; agenda 67.1 = v19 item 46). Earns nothing.

FRAME: pan_grp developing panel, age_cat; balanced set = both age cells of fin24aP, account_t_d, save_any_t_d,
borrow_any_t_d in 2014/2017/2021/2024. g_t = item(25+) - item(15-24), pp.
STEP S_k = median(g21 - g17) - 0.5 * [median(g17 - g14) + median(g24 - g21)].
READING: ITEM-SPECIFIC if every placebo |S_k| < 0.5|S_P|; SHARED if >= 2 of 3 placebos same sign as S_P and
|S_k| >= 0.5|S_P|; else MIXED. WINDOW-SPECIFIC for fin24aP if both neighbouring medians < 0.5 x |2017->2021 median|.
"""
import numpy as np
import pandas as pd

from harness import Findex

FUND = "fin24aP"
PLAC = ["account_t_d", "save_any_t_d", "borrow_any_t_d"]
ITEMS = [FUND] + PLAC
W4 = [2014, 2017, 2021, 2024]
AX = {"age_cat": ("age 25+", "ages 15-24"), "education": ("secondary edu or more", "prim edu or less"),
      "gender": ("men", "women")}

print("=" * 108)
print("E119 — is the 2017->2021 age-gap step on fin24aP item-specific or shared with same-respondent items?")
print("=" * 108)
fx = Findex()
dev = fx.pan_dev
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for c in ITEMS:
    for y in W4:
        print(f"G4 {c} {y}:", fx.gate_coverage(dev, c, y))

print("\nCOMPANION IDENTITY: fin24aP + fin24aN, group all, developing")
cid = dev[dev["year"].isin(W4)][["year", FUND, "fin24aN"]].dropna()
cid["s"] = cid[FUND] + cid["fin24aN"]
print(cid.groupby("year")["s"].agg(["count", "min", "max"]).to_string())


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def piv(axis, k, col):
    g = grp[(grp["group"] == axis) & (grp["group2"] == k)]
    return g.pivot_table(index="countrynewwb", columns="year", values=col).reindex(columns=W4) * 100


def gaps(axis, col, scale="pp"):
    hi, lo = AX[axis]
    H, Lo = piv(axis, hi, col), piv(axis, lo, col)
    idx = H.index.intersection(Lo.index)
    H, Lo = H.loc[idx], Lo.loc[idx]
    if scale == "pp":
        return H - Lo
    return pd.DataFrame(logit(H) - logit(Lo), index=idx, columns=W4)


def step(G):
    m = lambda a, b: float((G[b] - G[a]).median())
    a, b, c = m(2014, 2017), m(2017, 2021), m(2021, 2024)
    return b - 0.5 * (a + c), a, b, c


G = {c: gaps("age_cat", c) for c in ITEMS}
GL = {c: gaps("age_cat", c, "logit") for c in ITEMS}
S = sorted(set.intersection(*[set(G[c].dropna().index) for c in ITEMS]))
print(f"\nbalanced set (both age cells, all four items, 2014/2017/2021/2024): n {len(S)}")
if len(S) < 40:
    raise SystemExit("ABORT: set < 40")

print("\n" + "-" * 108)
print("PATH (B16) and STEP — age gap 25+ minus 15-24, pp; share of economies with 25+ ahead")
print("-" * 108)
res = {}
for c in ITEMS:
    g = G[c].loc[S]
    s, a, b, cc = step(g)
    sl = step(GL[c].loc[S])[0]
    res[c] = s
    med = " ".join(f"{g[y].median():+6.2f}" for y in W4)
    sh = " ".join(f"{(g[y] > 0).mean():5.0%}" for y in W4)
    print(f"{c:15s} median gap {med} | 25+ ahead {sh} | windows {a:+.2f} / {b:+.2f} / {cc:+.2f} | STEP pp {s:+.2f}  logit {sl:+.3f}")

SP = res[FUND]
big = [c for c in PLAC if np.sign(res[c]) == np.sign(SP) and abs(res[c]) >= 0.5 * abs(SP)]
small = all(abs(res[c]) < 0.5 * abs(SP) for c in PLAC)
reading = "ITEM-SPECIFIC" if small else "SHARED STEP" if len(big) >= 2 else "MIXED"
print(f"\nS_P {SP:+.2f}; placebo |S_k| / |S_P|: " + ", ".join(f"{c} {abs(res[c]) / abs(SP):.2f}" for c in PLAC))
print(f"REGISTERED READING: {reading}")
g = G[FUND].loc[S]
_, a, b, cc = step(g)
ws = abs(a) < 0.5 * abs(b) and abs(cc) < 0.5 * abs(b)
print(f"WINDOW-SPECIFIC (fin24aP): {ws}  (|{a:+.2f}|, |{cc:+.2f}| vs 0.5 x |{b:+.2f}|)")

print("\n" + "-" * 108)
print("SECONDARIES (no bars)")
print("-" * 108)
lev = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=FUND).reindex(S) * 100
print("headline fin24aP (group all) median by wave: " + " ".join(f"{y} {lev[y].median():.1f}" for y in W4))
print(f"  share of economies whose level fell 2017->2021: {(lev[2021] < lev[2017]).mean():.0%}; "
      f"median change {(lev[2021] - lev[2017]).median():+.1f}pp")
print("same-respondent placebo levels (group all) median by wave:")
for c in PLAC:
    lv = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=c).reindex(S) * 100
    print(f"  {c:15s} " + " ".join(f"{y} {lv[y].median():.1f}" for y in W4))
print("fin24aP step on other axes (own balanced sets):")
for ax in ("education", "gender"):
    ga = gaps(ax, FUND).dropna()
    s, a, b, cc = step(ga)
    hi = AX[ax][0]
    print(f"  {ax:10s} n {len(ga)}  median gap " + " ".join(f"{ga[y].median():+6.2f}" for y in W4)
          + f" | {hi} ahead " + " ".join(f"{(ga[y] > 0).mean():4.0%}" for y in W4) + f" | STEP {s:+.2f}")
    if ax == "education":
        for c in PLAC:
            gp = gaps(ax, c).reindex(ga.index).dropna()
            print(f"     placebo {c:15s} n {len(gp)} STEP {step(gp)[0]:+.2f}")

flip = ((g[2017] > 0) & (g[2021] < 0)).mean()
back = ((g[2017] < 0) & (g[2021] > 0)).mean()
print(f"\neconomy-by-economy fin24aP age gap 2017->2021: + to - {flip:.0%}, - to + {back:.0%}")
pd.concat({c: G[c].loc[S] for c in ITEMS}, axis=1).to_csv("e119_cells.csv")
print("wrote e119_cells.csv")
