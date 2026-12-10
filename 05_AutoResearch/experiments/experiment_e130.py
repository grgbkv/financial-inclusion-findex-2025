"""E130 — are the 2014 AGE (25+ / 15-24) borrow_any_t_d subgroup cells built like the later waves' cells, and is the
2014 -> 2017 halving of the age borrowing gap specific to borrowing? Exploratory measurement audit. Registered
2026-11-10 BEFORE running (B2: age_cat frame x borrow_any_t_d x 2014; agenda 85.3; parent E128, chain E127 -> E128 ->
E130 position 3 of 3, CAPPED).

Per item (borrow_any_t_d; account_t_d as same-respondent reference) x wave 2014/2017/2021/2024 on the developing panel:
 (i) bracket failure: headline outside [min(25+,15-24)-0.5, max(25+,15-24)+0.5] pp;
 (ii) implied 25+ share s = (all-young)/(old-young) on |old-young| >= 5pp; median |s_borrow - s_acct| (pp);
 (iii) r_u(G_borrow, G_acct) within wave (log-odds gaps).
CLASSIFICATION: FLAG-2014 iff (a) 2014 median |s diff| > max(other waves) + 5pp OR (b) 2014 borrow bracket-failure share >
max(other waves) + 10pp; FLAG-OTHER if (a)/(b) holds for another wave instead; else CONSISTENT.
STEP READING (registered, earns nothing): on E128's set, median 2014->2017 change in the borrow age gap (log-odds) vs the
same for account_t_d: ITEM-SPECIFIC iff borrow step <= -0.15 AND account step > borrow step + 0.10; FRAME-WIDE iff both
<= -0.15; else NEITHER. Exploratory; earns nothing.
"""
import numpy as np
import pandas as pd

from harness import Findex

W4 = [2014, 2017, 2021, 2024]
ITEMS = ["borrow_any_t_d", "account_t_d"]
HI_, LO_ = "age 25+", "ages 15-24"

print("=" * 108)
print("E130 — age_cat borrow_any_t_d cell construction by wave (exploratory audit; agenda 85.3)")
print("=" * 108)
print("B46 worked cell: A all 40 / 25+ 44 / 15-24 24 -> s 0.80; account_t_d all 60 / 25+ 64 / 15-24 44 -> s 0.80 -> "
      "|diff| 0 -> consistent; borrow 15-24 46 -> all 40 outside [44,46] -> bracket fail.")

fx = Findex()
dev = fx.pan_dev
for c in ITEMS:
    print("G3:", "DECLARED outside the registry (borrow_any_t_d, as E120/E128)" if c == "borrow_any_t_d"
          else fx.gate_variant("account", c))
grp = fx.pan_grp[(fx.pan_grp["incomegroupwb24"] != "High income") & (fx.pan_grp["group"] == "age_cat")]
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

S124 = list(pd.read_csv("e128_cells.csv", index_col=0).index)
print(f"\nE128 balanced set reproduced from e128_cells.csv: n {len(S124)}")

print("\nB16/B60 — median level paths on E128's set (%; all / 25+ / 15-24):")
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
        print(f"  {c:<12} {y}: n {r['n']:3d}  bracket fail {r['nfail']:2d} ({r['fail']:.1%})  implied 25+ share median "
              f"{r['s_med']:.3f} IQR {r['s_iqr']:.3f} (n {r['ns']})")

print("\n(ii) median |s_borrow - s_acct| (pp) per wave, economies with both defined:")
sd = {}
for y in W4:
    dd = (S[("borrow_any_t_d", y)] - S[("account_t_d", y)]).abs() * 100
    sd[y] = float(dd.median())
    print(f"  {y}: median {sd[y]:.2f}pp  p75 {dd.quantile(.75):.2f}  share > 10pp {(dd > 10).mean():.1%}  (n {int(dd.notna().sum())})")

print("\n(iii) within-wave r_u(G_borrow, G_acct) (log-odds age gaps), all economies with both:")
coh = {}
for y in W4:
    _, Ig, Og = cells["borrow_any_t_d"]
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
    b = res[("borrow_any_t_d", y)]["fail"] > max(res[("borrow_any_t_d", w)]["fail"] for w in oth) + 0.10
    flags[y] = (a, b)
    print(f"  {y}: (a) s-diff {sd[y]:.2f} vs max other {max(sd[w] for w in oth):.2f} -> {a};  (b) bracket fail "
          f"{res[('borrow_any_t_d', y)]['fail']:.1%} vs max other {max(res[('borrow_any_t_d', w)]['fail'] for w in oth):.1%} -> {b}")
if any(flags[2014]):
    cls = "FLAG-2014"
elif any(any(flags[y]) for y in W4 if y != 2014):
    cls = "FLAG-OTHER (" + ", ".join(str(y) for y in W4 if y != 2014 and any(flags[y])) + ")"
else:
    cls = "CONSISTENT"
print(f"CLASSIFICATION: {cls}")

print("\n" + "-" * 108)
print("SECONDARY — E128's r_u(G2014, G2024) dropping economies with a 2014 construction flag")
print("-" * 108)
e = pd.read_csv("e128_cells.csv", index_col=0)
base = ru(e["G_2014"], e["G_2024"])
A, I, O = (t.reindex(S124) for t in cells["borrow_any_t_d"])
lo, hi = np.minimum(I[2014], O[2014]) - 0.5, np.maximum(I[2014], O[2014]) + 0.5
bf = (A[2014] < lo) | (A[2014] > hi)
dd = ((S[("borrow_any_t_d", 2014)] - S[("account_t_d", 2014)]).abs() * 100).reindex(S124)
fl = bf | (dd > 10)
keep = [s for s in S124 if not fl.get(s, False)]
print(f"  flagged in 2014: {int(fl.sum())} of {len(S124)} ({', '.join(sorted(fl[fl].index)[:12])}{' ...' if fl.sum() > 12 else ''})")
print(f"  r_u(G14, G24): all {base:+.3f} (E128 +0.27); unflagged n {len(keep)} {ru(e.loc[keep, 'G_2014'], e.loc[keep, 'G_2024']):+.3f}")
print(f"  r_u(G17, G24) on the same unflagged set {ru(e.loc[keep, 'G_2017'], e.loc[keep, 'G_2024']):+.3f} "
      f"(all {ru(e['G_2017'], e['G_2024']):+.3f})")

print("\n" + "-" * 108)
print("STEP READING — median 2014->2017 change in the age log-odds gap on E128's set")
print("-" * 108)
st = {}
for c in ITEMS:
    _, I, O = (t.reindex(S124) for t in cells[c])
    G = pd.DataFrame({y: logit(I[y]) - logit(O[y]) for y in W4}, index=S124)
    st[c] = float((G[2017] - G[2014]).median())
    print(f"  {c:<15} gap medians " + " ".join(f"{y} {G[y].median():+.3f}" for y in W4) +
          f" | median step 14->17 {st[c]:+.3f}; 17->21 {float((G[2021] - G[2017]).median()):+.3f}; "
          f"21->24 {float((G[2024] - G[2021]).median()):+.3f}")
sb, sa = st["borrow_any_t_d"], st["account_t_d"]
reading = ("ITEM-SPECIFIC" if (sb <= -0.15 and sa > sb + 0.10) else "FRAME-WIDE" if (sb <= -0.15 and sa <= -0.15)
           else "NEITHER")
print(f"STEP READING: borrow {sb:+.3f}, account {sa:+.3f} -> {reading}")
rows = []
for c in ITEMS:
    for y in W4:
        rows.append(dict(item=c, year=y, **res[(c, y)], s_diff_med_pp=sd[y] if c == "borrow_any_t_d" else np.nan,
                         coherence_ru=coh[y] if c == "borrow_any_t_d" else np.nan))
pd.DataFrame(rows).round(4).to_csv("e130_cells.csv", index=False)
print("\nLimitation: subgroup cell respondent n is not in the country file; 2014 cell noise cannot be measured directly.")
print("wrote e130_cells.csv")
