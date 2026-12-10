"""E126 — are the 2014 LABOUR-FORCE g20_any subgroup cells built like the later waves' cells? Exploratory measurement
audit. Registered 2026-11-07 BEFORE running (slot 1 / B2: laborforce frame x g20_any x 2014; agenda 82.2 = v21 Sec14
item 57; parent E124, chain position 2 of 3).

Per item (g20_any; account_t_d as same-respondent reference) x wave 2014/2017/2021/2024 on the developing panel:
 (i) bracket failure: headline outside [min(in,out)-0.5, max(in,out)+0.5] pp;
 (ii) implied labour-force share s = (all-out)/(in-out) on |in-out| >= 5pp; median |s_g20 - s_acct| (pp);
 (iii) r_u(G_g20, G_acct) within wave (log-odds gaps).
CLASSIFICATION: FLAG-2014 iff (a) 2014 median |s diff| > max(other waves) + 5pp OR (b) 2014 g20 bracket-failure share >
max(other waves) + 10pp; FLAG-OTHER if (a)/(b) holds for another wave instead; else CONSISTENT. Exploratory; earns nothing.
"""
import numpy as np
import pandas as pd

from harness import Findex

W4 = [2014, 2017, 2021, 2024]
ITEMS = ["g20_any", "account_t_d"]
HI_, LO_ = "in laborforce", "out of laborforce"

print("=" * 108)
print("E126 — laborforce g20_any cell construction by wave (exploratory audit; agenda 82.2)")
print("=" * 108)
print("B46 worked cell: A all 40 / in 50 / out 20 -> s 0.67; account_t_d all 60 / in 70 / out 40 -> s 0.67 -> |diff| 0 "
      "-> consistent; g20 out 45 -> all 40 outside [45,50] -> bracket fail.")

fx = Findex()
dev = fx.pan_dev
for c in ITEMS:
    print("G3:", fx.gate_variant("digital_payment" if c == "g20_any" else "account", c))
grp = fx.pan_grp[(fx.pan_grp["incomegroupwb24"] != "High income") & (fx.pan_grp["group"] == "laborforce")]
POP = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def ru(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y))
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() > 3 else float("nan")


cells = {}
for c in ITEMS:
    A = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    I = grp[grp["group2"] == HI_].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    O = grp[grp["group2"] == LO_].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    idx = A.index.union(I.index).union(O.index)
    cells[c] = (A.reindex(idx), I.reindex(idx), O.reindex(idx))

S124 = list(pd.read_csv("e124_cells.csv", index_col=0).index)
print(f"\nE124 balanced set reproduced from e124_cells.csv: n {len(S124)}")

print("\nB16/B60 — median level paths on E124's set (%; all / in LF / out LF):")
for c in ITEMS:
    A, I, O = (t.reindex(S124) for t in cells[c])
    print(f"  {c:<12} " + "  ".join(f"{y}: {A[y].median():.1f} / {I[y].median():.1f} / {O[y].median():.1f}" for y in W4))

print("\n" + "-" * 108)
print("CONSTRUCTION STATISTICS (all reporting economies per item x wave)")
print("-" * 108)
res = {}
S = {}
for c in ITEMS:
    A, I, O = cells[c]
    for y in W4:
        m = A[y].notna() & I[y].notna() & O[y].notna()
        lo, hi = np.minimum(I[y], O[y]) - 0.5, np.maximum(I[y], O[y]) + 0.5
        fail = ((A[y] < lo) | (A[y] > hi))[m]
        d = (I[y] - O[y])
        s = ((A[y] - O[y]) / d).where(m & (d.abs() >= 5))
        S[(c, y)] = s
        res[(c, y)] = dict(n=int(m.sum()), fail=float(fail.mean()), nfail=int(fail.sum()), s_med=float(s.median()),
                           s_iqr=float(s.quantile(.75) - s.quantile(.25)), ns=int(s.notna().sum()))
for c in ITEMS:
    for y in W4:
        r = res[(c, y)]
        print(f"  {c:<12} {y}: n {r['n']:3d}  bracket fail {r['nfail']:2d} ({r['fail']:.1%})  implied LF share median "
              f"{r['s_med']:.3f} IQR {r['s_iqr']:.3f} (n {r['ns']})")

print("\n(ii) median |s_g20 - s_acct| (pp) per wave, economies with both defined:")
sd = {}
for y in W4:
    dd = (S[("g20_any", y)] - S[("account_t_d", y)]).abs() * 100
    sd[y] = float(dd.median())
    print(f"  {y}: median {sd[y]:.2f}pp  p75 {dd.quantile(.75):.2f}  share > 10pp {(dd > 10).mean():.1%}  (n {int(dd.notna().sum())})")

print("\n(iii) within-wave r_u(G_g20, G_acct) (log-odds lf gaps), all economies with both:")
coh = {}
for y in W4:
    _, Ig, Og = cells["g20_any"]
    _, Ia, Oa = cells["account_t_d"]
    gg = pd.Series(logit(Ig[y]) - logit(Og[y]), index=Ig.index).where(Ig[y].notna() & Og[y].notna())
    ga = pd.Series(logit(Ia[y]) - logit(Oa[y]), index=Ia.index).reindex(gg.index).where(Ia[y].reindex(gg.index).notna())
    coh[y] = ru(gg, ga)
    print(f"  {y}: r_u {coh[y]:+.3f}  (n {int((gg.notna() & ga.notna()).sum())})")

print("\n" + "-" * 108)
print("CLASSIFICATION")
print("-" * 108)
flags = {}
for y in W4:
    oth = [w for w in W4 if w != y]
    a = sd[y] > max(sd[w] for w in oth) + 5
    b = res[("g20_any", y)]["fail"] > max(res[("g20_any", w)]["fail"] for w in oth) + 0.10
    flags[y] = (a, b)
    print(f"  {y}: (a) s-diff {sd[y]:.2f} vs max other {max(sd[w] for w in oth):.2f} -> {a};  (b) bracket fail "
          f"{res[('g20_any', y)]['fail']:.1%} vs max other {max(res[('g20_any', w)]['fail'] for w in oth):.1%} -> {b}")
if any(flags[2014]):
    cls = "FLAG-2014"
elif any(any(flags[y]) for y in W4 if y != 2014):
    cls = "FLAG-OTHER (" + ", ".join(str(y) for y in W4 if y != 2014 and any(flags[y])) + ")"
else:
    cls = "CONSISTENT"
print(f"CLASSIFICATION: {cls}")

print("\n" + "-" * 108)
print("SECONDARY — E124's r_u(G2014, G2024) dropping economies with a 2014 construction flag")
print("-" * 108)
e = pd.read_csv("e124_cells.csv", index_col=0)
base = ru(e["G_2014"], e["G_2024"])
A, I, O = (t.reindex(S124) for t in cells["g20_any"])
lo, hi = np.minimum(I[2014], O[2014]) - 0.5, np.maximum(I[2014], O[2014]) + 0.5
bf = (A[2014] < lo) | (A[2014] > hi)
dd = ((S[("g20_any", 2014)] - S[("account_t_d", 2014)]).abs() * 100).reindex(S124)
fl = bf | (dd > 10)
keep = [s for s in S124 if not fl.get(s, False)]
print(f"  flagged in 2014: {int(fl.sum())} of {len(S124)} ({', '.join(sorted(fl[fl].index)[:12])}{' ...' if fl.sum() > 12 else ''})")
print(f"  r_u(G14, G24): all {base:+.3f} (E124 +0.22); unflagged n {len(keep)} {ru(e.loc[keep, 'G_2014'], e.loc[keep, 'G_2024']):+.3f}")
print(f"  r_u(G17, G24) on the same unflagged set {ru(e.loc[keep, 'G_2017'], e.loc[keep, 'G_2024']):+.3f} "
      f"(all {ru(e['G_2017'], e['G_2024']):+.3f})")
rows = []
for c in ITEMS:
    for y in W4:
        rows.append(dict(item=c, year=y, **res[(c, y)], s_diff_med_pp=sd[y] if c == "g20_any" else np.nan,
                         coherence_ru=coh[y] if c == "g20_any" else np.nan))
pd.DataFrame(rows).round(4).to_csv("e126_cells.csv", index=False)
print("\nLimitation: subgroup cell respondent n is not in the country file; 2014 cell noise cannot be measured directly.")
print("wrote e126_cells.csv")
