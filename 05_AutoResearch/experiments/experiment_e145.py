"""E145 — are the 2017 and 2021 GENDER (men / women) fin22b subgroup cells built like the 2014/2024 cells?
Exploratory measurement audit. Registered 2026-11-24 BEFORE running (B2: gender frame x fin22b x 2017/2021; agenda
92.2 = v23 item 64; parent E135, chain E135 -> E145 position 2 of 3; METHOD ancestor E130 verbatim).

Per item (fin22b; account_t_d same-respondent reference; borrow_any_t_d parent item) x wave 2014/2017/2021/2024:
 (i) bracket failure: headline outside [min(men,women)-0.5, max(men,women)+0.5] pp;
 (ii) implied men's share s = (all-women)/(men-women) on |men-women| >= 3pp (5pp secondary); median |s_fin22b - s_acct|;
 (iii) r_u(G_fin22b, G_acct) within wave; (iv) r_u(G_fin22b, G_borrow_any) within wave (log-odds gaps).
CLASSIFICATION: FLAG-1721 iff for 2017 or 2021 (a) median |s diff| > max(other waves) + 5pp OR (b) fin22b bracket-
failure share > max(other waves) + 10pp; FLAG-OTHER if only 2014/2024; else CONSISTENT.
COHERENCE READING: LOW-COHERENCE-1721 iff (iv) at 2017 or 2021 < min((iv) 2014, 2024) - 0.15; else NONE. Earns nothing.
"""
import numpy as np
import pandas as pd

from harness import Findex

W4 = [2014, 2017, 2021, 2024]
ITEMS = ["fin22b", "account_t_d", "borrow_any_t_d"]
HI_, LO_ = "men", "women"
THR = 3.0

print("=" * 108)
print("E145 — gender fin22b cell construction by wave (exploratory audit; agenda 92.2)")
print("=" * 108)
print("B46 worked cell: fin22b all 30 / men 32 / women 28 -> s 0.50; account all 60 / men 64 / women 56 -> s 0.50 -> "
      "|diff| 0 -> consistent; fin22b all 34 outside [27.5, 32.5] -> bracket fail.")

fx = Findex()
dev = fx.pan_dev
print("G3: DECLARED outside the registry (fin22b, borrow_any_t_d; as E135); account:", fx.gate_variant("account", "account_t_d"))
grp = fx.pan_grp[(fx.pan_grp["incomegroupwb24"] != "High income") & (fx.pan_grp["group"] == "gender")]


def logit(p):
    p = np.clip(np.asarray(p, float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def ru(x, y, w=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y))
    if w is not None:
        w = np.asarray(w, float); m &= ~np.isnan(w)
    if m.sum() <= 3:
        return float("nan")
    if w is None:
        return float(np.corrcoef(x[m], y[m])[0, 1])
    x, y, w = x[m], y[m], w[m]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.average((x - mx) * (y - my), weights=w) /
                 np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


cells = {}
for c in ITEMS:
    A = dev[dev["year"].isin(W4)].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    I = grp[grp["group2"] == HI_].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    O = grp[grp["group2"] == LO_].pivot_table(index="countrynewwb", columns="year", values=c).reindex(columns=W4) * 100
    idx = A.index.union(I.index).union(O.index)
    cells[c] = (A.reindex(idx), I.reindex(idx), O.reindex(idx))

e135 = pd.read_csv("e135_cells.csv", index_col=0)
S = list(e135.index)
print(f"\nE135 balanced set reproduced from e135_cells.csv: n {len(S)}")
_, I, O = (t.reindex(S) for t in cells["fin22b"])
rep = max(float(np.nanmax(np.abs((logit(I[y]) - logit(O[y])) - e135[f"G_{y}"].values))) for y in W4)
print(f"reproduction of E135 G_y (max |diff| over 4 waves): {rep:.5f} {'OK' if rep < 0.001 else 'MISMATCH'}")

print("\nB16/B60 — median level paths on E135's set (%; all / men / women):")
for c in ITEMS:
    A, I, O = (t.reindex(S) for t in cells[c])
    print(f"  {c:<15} " + "  ".join(f"{y}: {A[y].median():.1f} / {I[y].median():.1f} / {O[y].median():.1f}" for y in W4))

print("\n" + "-" * 108)
print("CONSTRUCTION STATISTICS (all reporting developing economies per item x wave)")
print("-" * 108)
res, SH, SH5 = {}, {}, {}
for c in ITEMS:
    A, I, O = cells[c]
    for y in W4:
        m = A[y].notna() & I[y].notna() & O[y].notna()
        lo, hi = np.minimum(I[y], O[y]) - 0.5, np.maximum(I[y], O[y]) + 0.5
        fail = ((A[y] < lo) | (A[y] > hi))[m]
        d = (I[y] - O[y])
        s = ((A[y] - O[y]) / d).where(m & (d.abs() >= THR))
        SH[(c, y)] = s
        SH5[(c, y)] = s.where(d.abs() >= 5)
        res[(c, y)] = dict(n=int(m.sum()), fail=float(fail.mean()), nfail=int(fail.sum()), s_med=float(s.median()),
                           s_iqr=float(s.quantile(.75) - s.quantile(.25)), ns=int(s.notna().sum()))
        res[(c, y)]["failers"] = ", ".join(sorted(fail[fail].index)[:6])
for c in ITEMS:
    for y in W4:
        r = res[(c, y)]
        print(f"  {c:<15} {y}: n {r['n']:3d}  bracket fail {r['nfail']:2d} ({r['fail']:.1%})  implied men share median "
              f"{r['s_med']:.3f} IQR {r['s_iqr']:.3f} (n {r['ns']})" + (f"  [{r['failers']}]" if r['nfail'] else ""))

print(f"\n(ii) median |s_fin22b - s_acct| (pp) per wave, |gap| >= {THR:.0f}pp on both items (5pp in brackets):")
sd = {}
for y in W4:
    dd = (SH[("fin22b", y)] - SH[("account_t_d", y)]).abs() * 100
    d5 = (SH5[("fin22b", y)] - SH5[("account_t_d", y)]).abs() * 100
    sd[y] = float(dd.median())
    print(f"  {y}: median {sd[y]:.2f}pp  p75 {dd.quantile(.75):.2f}  share > 10pp {(dd > 10).mean():.1%}  "
          f"(n {int(dd.notna().sum())})   [5pp: median {d5.median():.2f}, n {int(d5.notna().sum())}]")

print("\n(iii)/(iv) within-wave r_u of the fin22b gender log-odds gap with account_t_d / borrow_any_t_d gaps:")
coh, coh_b = {}, {}


def gap(c, y):
    _, Ii, Oo = cells[c]
    return pd.Series(logit(Ii[y]) - logit(Oo[y]), index=Ii.index).where(Ii[y].notna() & Oo[y].notna())


for y in W4:
    gg = gap("fin22b", y)
    ga, gb = gap("account_t_d", y).reindex(gg.index), gap("borrow_any_t_d", y).reindex(gg.index)
    coh[y], coh_b[y] = ru(gg, ga), ru(gg, gb)
    print(f"  {y}: vs account r_u {coh[y]:+.3f} (n {int((gg.notna() & ga.notna()).sum())});  vs borrow_any r_u "
          f"{coh_b[y]:+.3f} (n {int((gg.notna() & gb.notna()).sum())})")

print("\n" + "-" * 108)
print("CLASSIFICATION")
print("-" * 108)
flags = {}
for y in W4:
    oth = [w for w in W4 if w != y]
    a = sd[y] > max(sd[w] for w in oth) + 5
    b = res[("fin22b", y)]["fail"] > max(res[("fin22b", w)]["fail"] for w in oth) + 0.10
    flags[y] = (a, b)
    print(f"  {y}: (a) s-diff {sd[y]:.2f} vs max other {max(sd[w] for w in oth):.2f} -> {a};  (b) bracket fail "
          f"{res[('fin22b', y)]['fail']:.1%} vs max other {max(res[('fin22b', w)]['fail'] for w in oth):.1%} -> {b}")
if any(any(flags[y]) for y in (2017, 2021)):
    cls = "FLAG-1721 (" + ", ".join(str(y) for y in (2017, 2021) if any(flags[y])) + ")"
elif any(any(flags[y]) for y in (2014, 2024)):
    cls = "FLAG-OTHER (" + ", ".join(str(y) for y in (2014, 2024) if any(flags[y])) + ")"
else:
    cls = "CONSISTENT"
print(f"CLASSIFICATION: {cls}")
floor = min(coh_b[2014], coh_b[2024]) - 0.15
low = [y for y in (2017, 2021) if coh_b[y] < floor]
creading = "LOW-COHERENCE-1721 (" + ", ".join(map(str, low)) + ")" if low else "NONE"
print(f"COHERENCE READING: floor min(2014, 2024) - 0.15 = {floor:+.3f}; 2017 {coh_b[2017]:+.3f}, 2021 {coh_b[2021]:+.3f} "
      f"-> {creading}")

print("\n" + "-" * 108)
print("SECONDARY — E135's matrix cells dropping economies flagged in 2017 or 2021")
print("-" * 108)
fl = pd.Series(False, index=S)
for y in (2017, 2021):
    A, I, O = (t.reindex(S) for t in cells["fin22b"])
    lo, hi = np.minimum(I[y], O[y]) - 0.5, np.maximum(I[y], O[y]) + 0.5
    bf = ((A[y] < lo) | (A[y] > hi)).fillna(False)
    dd = ((SH[("fin22b", y)] - SH[("account_t_d", y)]).abs() * 100).reindex(S)
    fl |= bf | (dd > 10).fillna(False)
keep = [s for s in S if not fl[s]]
print(f"  flagged in 2017/2021: {int(fl.sum())} of {len(S)} ({', '.join(sorted(fl[fl].index)[:14])}{' ...' if fl.sum() > 14 else ''})")
for a_, b_ in ((2017, 2021), (2014, 2024), (2014, 2017), (2021, 2024)):
    x, z = e135[f"G_{a_}"], e135[f"G_{b_}"]
    print(f"  r(G{a_ % 100}, G{b_ % 100}): all u {ru(x, z):+.3f} w {ru(x, z, e135['pop']):+.3f}  |  unflagged n {len(keep)} "
          f"u {ru(x[keep], z[keep]):+.3f} w {ru(x[keep], z[keep], e135.loc[keep, 'pop']):+.3f}")
rows = []
for c in ITEMS:
    for y in W4:
        r = {k: v for k, v in res[(c, y)].items() if k != "failers"}
        rows.append(dict(item=c, year=y, **r, s_diff_med_pp=sd[y] if c == "fin22b" else np.nan,
                         coh_acct_ru=coh[y] if c == "fin22b" else np.nan,
                         coh_borrow_ru=coh_b[y] if c == "fin22b" else np.nan))
pd.DataFrame(rows).round(4).to_csv("e145_cells.csv", index=False)
print("\nLimitation: subgroup cell respondent n is not in the country file; cell sampling noise cannot be measured directly.")
print("wrote e145_cells.csv")
