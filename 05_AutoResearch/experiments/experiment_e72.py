"""E72x / E72 (pre-registered 2026-09-10) — the `_s` conditional-share COLUMN CLASS.

B2 THIN CELL, thinness statistic named: the country file holds 147 `_s` columns, every one with an
identically-named level twin, and `findings.tsv` has ever named 10 of them = **6.8% used**, thinner
by ratio than any module cell remaining in the file. It is also the class E71 excluded by name one
cycle ago, having found that all 13 of the untouched region's above-bar B20 cells were `_s`.
B20 does not bite: E72 is a SINGLE-WAVE 2024 cross-section — no path, no long difference, no delta.

E72x  EXPLORATORY (peek rule): inventory, implied base (level/share) and its identification against
      named columns in the file, and the eligibility set. Computes NO anchor correlation of any kind.

E72   REGISTERED PRIMARY (agenda item 26.1): does the four-way orientation screen classify the ITEM
      or its BASE? Among pairs whose LEVEL scores >= 3 on the ordered scale
          restatement(4) |r|>=0.80 | aligned(3) +0.30<=r<0.80 | independent(2) |r|<0.30 |
          counter-moving(1) r<=-0.30      (both lenses agree, else `mixed-lens`)
      the SHARE scores STRICTLY LOWER in >= 60% of pairs.  Direction: DOWN.  Bar: 60%.
      SECONDARY 1 (sign): mean r(share) - r(level) NEGATIVE on all four readings (w, u, twin-w,
      twin-u).
      SECONDARY 2 (the mechanism): corr( r_w(base, anchor), r_w(level) - r_w(share) ) POSITIVE.
      KEEP: primary bar + secondary 1 on all four + B6 bootstrap over pairs (>=1,000) + a COUNTRY
      bootstrap with Kish effective n on the largest-|dr| pair + G4 on every entering pair + G6 sign
      retention + B21 depths wherever the lenses disagree.
      REGISTERED ALTERNATIVE: the screen classifies the item; E70/U36 do not generalise to the class.
      B26: for pairs whose LEVEL twin backs a standing keep this may write a DEMOTION, never a
      promotion; such cells are printed with both readings side by side.
"""
import re

import numpy as np
import pandas as pd

from harness import Findex, YEARS

ANCHOR = "g20_any"
MIN_ECON = 30                      # G4 floor
NDRAW_PAIR = 2000
NDRAW_COUNTRY = 2000
CLAMP = 0.0005                     # log-odds continuity clamp, declared: 0.05pp
BAR_PRIMARY = 0.60
RNG = np.random.default_rng(20260910)

# columns whose LEVEL twin backs a standing keep -> B26 asymmetry applies
B26_LEVELS = {"fin31d", "fin31a", "fin31b", "fin43b", "fin43c",
              "fin34a", "fin34b", "fin34c", "fin34d", "fin32_acc", "fin22h"}

SCORE = {"restatement": 4, "aligned": 3, "independent": 2, "counter-moving": 1, "na": np.nan}


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def logit(pp):
    p = np.clip(np.asarray(pp, dtype=float) / 100.0, CLAMP, 1 - CLAMP)
    return np.log(p / (1 - p))


def one_class(r):
    if pd.isna(r):
        return "na"
    if abs(r) >= 0.80:
        return "restatement"
    if r >= 0.30:
        return "aligned"
    if r <= -0.30:
        return "counter-moving"
    return "independent"


def classify(rw, ru):
    a, b = one_class(rw), one_class(ru)
    if a == "na" or b == "na":
        return "na", np.nan
    if a == b:
        return a, SCORE[a]
    # mixed-lens is scored as its MORE FAVOURABLE member (conservative for a claim predicting a FALL)
    return "mixed-lens", max(SCORE[a], SCORE[b])


# ============================================================== data
fx = Findex()
d24 = fx.pan_dev[fx.pan_dev["year"] == 2024].set_index("countrynewwb")
cols = list(fx.raw.columns)
pairs_all = [(s[:-2], s) for s in cols if s.endswith("_s") and s[:-2] in cols]

print("=" * 92)
print("E72x — EXPLORATORY structural mapping of the `_s` conditional-share COLUMN CLASS")
print("=" * 92)
print(f"`_s` columns in the country file        : {len([c for c in cols if c.endswith('_s')])}")
print(f"  of which an identically-named LEVEL twin exists: {len(pairs_all)}")
print(f"developing panel, 2024                  : {d24.index.nunique()} economies")

# ---- 1. inventory: wave-by-wave economy counts for level and share
print("\n--- E72x.1  wave coverage (developing panel; economies reporting) ---")
print(f"{'pair':22s} {'lvl 11/14/17/21/24':>26s} {'shr 11/14/17/21/24':>26s}")
inv = []
for lv, sv in pairs_all:
    cnt_l, cnt_s = [], []
    for y in YEARS:
        f = fx.pan_dev[fx.pan_dev["year"] == y]
        cnt_l.append(int(f[lv].notna().sum()) if lv in f else 0)
        cnt_s.append(int(f[sv].notna().sum()) if sv in f else 0)
    inv.append({"level": lv, "share": sv, "n24_l": cnt_l[-1], "n24_s": cnt_s[-1],
                "waves_l": "/".join(map(str, cnt_l)), "waves_s": "/".join(map(str, cnt_s))})
inv = pd.DataFrame(inv)
for _, r in inv.sort_values("n24_s", ascending=False).head(20).iterrows():
    print(f"{r['level']+'/'+r['share']:22s} {r['waves_l']:>26s} {r['waves_s']:>26s}")
print(f"... {len(inv)} pairs total; "
      f"{int((inv['n24_s'] >= MIN_ECON).sum())} have >= {MIN_ECON} economies on the SHARE in 2024")

# ---- 2. implied base and its identification
print("\n--- E72x.2  implied base  (base_implied = level / share, per economy) ---")
print("identification: does the implied base match a NAMED column in the file?")
CANDIDATE_BASES = ["account_t_d", "fiaccount_t_d", "g20_any", "borrow_any_t_d", "save_any_t_d",
                   "fin24", "fin32", "fin43", "fin34", "fing2p_any", "internet"]
CANDIDATE_BASES = [c for c in CANDIDATE_BASES if c in cols]

rows = []
for lv, sv in pairs_all:
    sub = d24[[lv, sv]].dropna()
    sub = sub[sub[sv] > 0]
    if len(sub) < 10:
        continue
    imp = (sub[lv] / sub[sv]) * 100.0          # implied base in pp
    best, bestdev = None, np.inf
    for cand in CANDIDATE_BASES:
        cv = d24[cand].reindex(imp.index) * 100.0
        dev = float(np.nanmedian(np.abs(imp - cv)))
        if pd.notna(dev) and dev < bestdev:
            best, bestdev = cand, dev
        cvc = 100.0 - cv                        # the complement (e.g. the UNBANKED)
        devc = float(np.nanmedian(np.abs(imp - cvc)))
        if pd.notna(devc) and devc < bestdev:
            best, bestdev = "1-" + cand, devc
    rows.append({"level": lv, "share": sv, "n": len(sub),
                 "base_med": round(float(imp.median()), 2),
                 "base_iqr": round(float(imp.quantile(.75) - imp.quantile(.25)), 2),
                 "best_match": best, "med_dev_pp": round(bestdev, 2)})
base = pd.DataFrame(rows)
print(f"{'pair':24s} {'n':>4s} {'base_med':>9s} {'IQR':>7s} {'best match':>16s} {'med|dev|':>9s}")
for _, r in base.sort_values("med_dev_pp").head(18).iterrows():
    print(f"{r['level']+'/'+r['share']:24s} {r['n']:4d} {r['base_med']:9.2f} {r['base_iqr']:7.2f} "
          f"{str(r['best_match']):>16s} {r['med_dev_pp']:9.2f}")
ident = base[base["med_dev_pp"] <= 1.0]
print(f"\nIDENTIFIED (implied base within 1.0pp of a named column): {len(ident)} of {len(base)} pairs")
if len(ident):
    print("  " + ", ".join(sorted(set(ident["best_match"]))))
print(f"UNIDENTIFIED: {len(base) - len(ident)} pairs — the base is a question filter not published "
      f"as its own column (expected; this is what a conditional share IS).")

# ---- 3. eligibility for E72
elig = []
for lv, sv in pairs_all:
    sub = d24[[lv, sv, ANCHOR]].dropna()
    if len(sub) >= MIN_ECON:
        elig.append((lv, sv, len(sub)))
print(f"\n--- E72x.3  eligibility for E72 (level + share + anchor all present, >= {MIN_ECON}) ---")
print(f"ELIGIBLE PAIRS: {len(elig)}")
mods = {}
for lv, sv, n in elig:
    m = re.match(r"([a-z]+[0-9]*)", lv).group(1)
    mods[m] = mods.get(m, 0) + 1
print("  by module: " + ", ".join(f"{k}:{v}" for k, v in sorted(mods.items(), key=lambda t: -t[1])))
print("E72x rules nothing and computes no association with the anchor.")


# ============================================================== E72
print("\n" + "=" * 92)
print("E72 — REGISTERED: does the four-way screen classify the ITEM or its BASE?")
print("=" * 92)
print(f"anchor {ANCHOR} | pan_dev | 2024 only | per-pair fixed common set | thresholds .80/.30")

res = []
for lv, sv, _ in elig:
    sub = d24[[lv, sv, ANCHOR, "pop_adult"]].dropna()
    sub = sub[sub[sv] > 0]
    if len(sub) < MIN_ECON:
        continue
    a = sub[ANCHOR] * 100.0
    L = sub[lv] * 100.0
    S = sub[sv] * 100.0
    w = sub["pop_adult"]
    B = L / (S / 100.0)                                   # implied base, pp

    rwL, ruL = wcorr(L, a, w), ucorr(L, a)
    rwS, ruS = wcorr(S, a, w), ucorr(S, a)
    rwB = wcorr(B.clip(0, 100), a, w)
    tL_w, tL_u = wcorr(logit(L), logit(a), w), ucorr(pd.Series(logit(L), index=L.index),
                                                     pd.Series(logit(a), index=a.index))
    tS_w, tS_u = wcorr(logit(S), logit(a), w), ucorr(pd.Series(logit(S), index=S.index),
                                                     pd.Series(logit(a), index=a.index))
    clsL, scL = classify(rwL, ruL)
    clsS, scS = classify(rwS, ruS)
    res.append({"level": lv, "share": sv, "n": len(sub), "neff": round(kish(w), 1),
                "rwL": rwL, "ruL": ruL, "rwS": rwS, "ruS": ruS, "rwB": rwB,
                "twL": tL_w, "tuL": tL_u, "twS": tS_w, "tuS": tS_u,
                "clsL": clsL, "scL": scL, "clsS": clsS, "scS": scS,
                "drop": scL - scS, "dr_w": rwS - rwL, "dr_u": ruS - ruL,
                "dt_w": tS_w - tL_w, "dt_u": tS_u - tL_u})
R = pd.DataFrame(res)
print(f"\npairs screened: {len(R)}")

print("\n--- E72.0  class distribution, LEVEL vs SHARE ---")
ct = pd.crosstab(R["clsL"], R["clsS"])
print(ct.to_string())

fam = R[R["scL"] >= 3].copy()                              # the registered family
print(f"\n--- E72.1  REGISTERED PRIMARY: family = pairs whose LEVEL scores >= 3 "
      f"(restatement or aligned) ---")
print(f"family size: {len(fam)} of {len(R)} eligible pairs")
fell = int((fam["drop"] > 0).sum())
same = int((fam["drop"] == 0).sum())
rose = int((fam["drop"] < 0).sum())
share_fell = fell / len(fam) if len(fam) else np.nan
print(f"  SHARE scores strictly LOWER : {fell:3d}  ({share_fell*100:5.1f}%)")
print(f"  SHARE scores the SAME       : {same:3d}")
print(f"  SHARE scores HIGHER         : {rose:3d}")
print(f"  registered bar: >= {BAR_PRIMARY*100:.0f}% falling, direction DOWN")
P1 = bool(share_fell >= BAR_PRIMARY)
print(f"  PRIMARY: {'PASS' if P1 else 'FAIL'}")

print("\n--- E72.2  REGISTERED SECONDARY 1: mean r(share) - r(level), all four readings ---")
S1 = {}
for k, lab in [("dr_w", "pp weighted"), ("dr_u", "pp unweighted"),
               ("dt_w", "log-odds twin weighted"), ("dt_u", "log-odds twin unweighted")]:
    m = float(fam[k].mean())
    S1[k] = m
    print(f"  {lab:28s} mean d_r = {m:+.4f}   {'NEGATIVE' if m < 0 else 'POSITIVE'}")
P2 = all(v < 0 for v in S1.values())
print(f"  registered: NEGATIVE on all four -> {'PASS' if P2 else 'FAIL'}")

print("\n--- E72.3  REGISTERED SECONDARY 2 (the mechanism): "
      "corr( r_w(base,anchor), r_w(level) - r_w(share) ) ---")
mech_x = fam["rwB"]
mech_y = fam["rwL"] - fam["rwS"]
mm = pd.notna(mech_x) & pd.notna(mech_y)
mech = float(np.corrcoef(mech_x[mm], mech_y[mm])[0, 1]) if mm.sum() >= 10 else np.nan
print(f"  r = {mech:+.4f}  over {int(mm.sum())} pairs   registered sign: POSITIVE")
P3 = bool(pd.notna(mech) and mech > 0)
print(f"  SECONDARY 2: {'PASS' if P3 else 'FAIL'}")

# ---- B6 bootstrap over pairs
bs = []
idx = np.arange(len(fam))
for _ in range(NDRAW_PAIR):
    take = RNG.choice(idx, size=len(idx), replace=True)
    bs.append(float((fam["drop"].values[take] > 0).mean()))
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f"\n--- E72.4  B6 bootstrap over PAIRS ({NDRAW_PAIR} draws) on the primary share ---")
print(f"  observed {share_fell*100:.1f}%   95% CI [{lo*100:.1f}%, {hi*100:.1f}%]   "
      f"bar {BAR_PRIMARY*100:.0f}%  -> CI {'excludes' if lo >= BAR_PRIMARY or hi < BAR_PRIMARY else 'straddles'} the bar")

# ---- country bootstrap + Kish on the largest-|dr| pair
big = fam.reindex(fam["dr_w"].abs().sort_values(ascending=False).index).iloc[0]
lv, sv = big["level"], big["share"]
sub = d24[[lv, sv, ANCHOR, "pop_adult"]].dropna()
sub = sub[sub[sv] > 0]
aB, LB, SB, wB = sub[ANCHOR]*100, sub[lv]*100, sub[sv]*100, sub["pop_adult"]
cb = []
ii = np.arange(len(sub))
for _ in range(NDRAW_COUNTRY):
    t = RNG.choice(ii, size=len(ii), replace=True)
    x1 = wcorr(SB.iloc[t].reset_index(drop=True), aB.iloc[t].reset_index(drop=True),
               wB.iloc[t].reset_index(drop=True))
    x0 = wcorr(LB.iloc[t].reset_index(drop=True), aB.iloc[t].reset_index(drop=True),
               wB.iloc[t].reset_index(drop=True))
    if pd.notna(x1) and pd.notna(x0):
        cb.append(x1 - x0)
clo, chi = np.percentile(cb, [2.5, 97.5])
print(f"\n--- E72.5  B6 COUNTRY bootstrap on the largest-|dr| pair ({NDRAW_COUNTRY} draws) ---")
print(f"  pair {lv}/{sv}   n = {len(sub)}   Kish n_eff = {kish(wB):.1f}")
print(f"  d_r_w = {big['dr_w']:+.4f}   95% CI [{clo:+.4f}, {chi:+.4f}]   "
      f"{'EXCLUDES' if (clo > 0) == (chi > 0) else 'STRADDLES'} zero")
print(f"  G6 level: {fx.gate_jackknife(LB, aB, wB)}")
print(f"  G6 share: {fx.gate_jackknife(SB, aB, wB)}")

# ---- B21 where the lenses disagree
print("\n--- E72.6  B21: pairs where the two lenses disagree (mixed-lens) ---")
mx = R[(R["clsL"] == "mixed-lens") | (R["clsS"] == "mixed-lens")]
print(f"  mixed-lens cells: {len(mx)} of {len(R)} pairs "
      f"(LEVEL {int((R['clsL']=='mixed-lens').sum())}, SHARE {int((R['clsS']=='mixed-lens').sum())})")

# ---- B26 cells
print("\n--- E72.7  B26 asymmetry: pairs whose LEVEL twin backs a standing keep ---")
b26 = R[R["level"].isin(B26_LEVELS)]
if len(b26) == 0:
    print("  none eligible — no standing-keep level twin survives the eligibility filter.")
for _, r in b26.iterrows():
    verdict = "DEMOTION CANDIDATE" if r["scS"] < r["scL"] else "reported only (B26: no promotion)"
    print(f"  {r['level']:12s} LEVEL {r['rwL']:+.3f}/{r['ruL']:+.3f} -> {r['clsL']:14s} | "
          f"SHARE {r['rwS']:+.3f}/{r['ruS']:+.3f} -> {r['clsS']:14s}  {verdict}")

# ---- the ledger's own screened items, for context
print("\n--- E72.8  the twenty largest FALLS (level -> share), with both readings ---")
show = fam.sort_values("dr_w").head(20)
print(f"{'pair':24s} {'n':>4s} {'r_w L':>7s} {'r_w S':>7s} {'d':>7s} {'clsL':>14s} {'clsS':>14s}")
for _, r in show.iterrows():
    print(f"{r['level']+'/'+r['share']:24s} {r['n']:4d} {r['rwL']:+7.3f} {r['rwS']:+7.3f} "
          f"{r['dr_w']:+7.3f} {r['clsL']:>14s} {r['clsS']:>14s}")

print("\n" + "=" * 92)
print("E72 VERDICT")
print("=" * 92)
print(f"  PRIMARY    (>= {BAR_PRIMARY*100:.0f}% of level-aligned pairs fall a class): "
      f"{share_fell*100:.1f}%  {'PASS' if P1 else 'FAIL'}")
print(f"  SECONDARY1 (mean d_r negative on all four readings)          : {'PASS' if P2 else 'FAIL'}")
print(f"  SECONDARY2 (fall larger where the base is more aligned)      : {'PASS' if P3 else 'FAIL'}")
print(f"  VERDICT: {'KEEP' if (P1 and P2) else 'DISCARD'}   "
      f"(keep requires PRIMARY and SECONDARY1; SECONDARY2 is the mechanism leg)")
R.to_csv("e72_pairs.csv", index=False)
print("\nper-pair table written to e72_pairs.csv")
