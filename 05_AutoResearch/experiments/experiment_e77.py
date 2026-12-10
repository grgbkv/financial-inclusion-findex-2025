"""E77 -- the two-arm consumer-protection instrument, read so the denominator cannot answer for it.

Pre-registered in RESEARCH_LOG.md (cycle 2026-09-15), AFTER E77x's structural map and BEFORE any
anchor correlation or lift was computed. Frame pan_dev, group=='all', 2024, B20 fixed 60-economy set.
"""
import numpy as np
import pandas as pd

import harness

RNG = np.random.default_rng(20260915)
LETTERS = list("abcdefgh")
FLOOR = 0.02          # registered: drop economy x letter cells with con30L + con31L < 2% of adults
BAR = 5.0             # registered: mean lift >= +5.0pp on both lenses
NEED = 6              # registered: at least 6 of 8 letters
SPREAD_BAR = 5.0      # falsification leg 1
RATIO_BAR = 2.0       # falsification leg 2
NBOOT = 2000

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()

out = []
P = out.append


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wmean(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float)
    return float(np.average(x, weights=w))


def wcorr(x, y, w):
    return harness.Findex.weighted_corr(pd.Series(x), pd.Series(y), pd.Series(w))[0]


P("=" * 100)
P("E77 -- CONNECTIVITY LIFT in the two-arm con30/con31 instrument, plus the declared-lossy screen")
P("pan_dev, group=='all', 2024. B20 fixed common set. B14/B16 not engaged (2024-only block).")
P("=" * 100)

# ------------------------------------------------------------------ the B20 fixed set
need = [f"con30{L}" for L in LETTERS] + [f"con31{L}" for L in LETTERS] + \
       [f"con32{L}" for L in LETTERS] + ["internet", "g20_any", "pop_adult"]
base = dev.dropna(subset=need).copy()
P("")
P(f"B20 FIXED COMMON SET: {base['countrynewwb'].nunique()} economies with all 24 block columns, "
  f"`internet`, `g20_any` and `pop_adult` present.")
P(f"G4: n = {len(base)} >= 30. Kish neff on 2024 adult population = {kish(base['pop_adult']):.2f}.")
P(f"`internet` on this set: min {base['internet'].min()*100:.2f}pp, median "
  f"{base['internet'].median()*100:.2f}pp, max {base['internet'].max()*100:.2f}pp.")

# ------------------------------------------------------------------ FALSIFICATION LEG 2 first
P("")
P("-" * 100)
P("FALSIFICATION LEG 2 (registered): do the two arms plausibly carry ONE instrument?")
P("Per-respondent selection count = sum over letters of the arm's levels, divided by the arm's base.")
P("-" * 100)
c30 = base[[f"con30{L}" for L in LETTERS]].sum(axis=1)
c31 = base[[f"con31{L}" for L in LETTERS]].sum(axis=1)
sel30 = c30 / base["internet"]
sel31 = c31 / (1 - base["internet"])
ratio = sel30 / sel31
P(f"online arm  selections/respondent: min {sel30.min():.2f}  median {sel30.median():.2f}  "
  f"mean {sel30.mean():.2f}  max {sel30.max():.2f}")
P(f"offline arm selections/respondent: min {sel31.min():.2f}  median {sel31.median():.2f}  "
  f"mean {sel31.mean():.2f}  max {sel31.max():.2f}")
wmed_ratio = float(np.median(ratio))
P(f"ratio online/offline: min {ratio.min():.2f}  MEDIAN {wmed_ratio:.2f}  max {ratio.max():.2f}  "
  f"(registered bar: |ratio| must not exceed {RATIO_BAR:.1f})")
LEG2 = wmed_ratio <= RATIO_BAR and wmed_ratio >= 1 / RATIO_BAR
P(f"=> FALSIFICATION LEG 2: {'PASS -- the content reading is permitted' if LEG2 else 'FAIL -- the CONTENT reading is BARRED; the primary may be reported only as a joint-distribution description'}")

# ------------------------------------------------------------------ PRIMARY
P("")
P("-" * 100)
P("PRIMARY: connectivity lift  lift(e,L) = con30L/(con30L+con31L) - internet(e), in pp.")
P("REGISTERED SIGN POSITIVE. Bar: weighted AND unweighted mean lift >= +5.0pp, in >= 6 of 8 letters.")
P("-" * 100)
rows, per_letter = [], {}
for L in LETTERS:
    a, b = f"con30{L}", f"con31{L}"
    d = base.copy()
    tot = d[a] + d[b]
    keepmask = tot >= FLOOR
    ndrop = int((~keepmask).sum())
    d = d[keepmask]
    tot = tot[keepmask]
    s = d[a] / tot
    lift = (s - d["internet"]) * 100
    w = d["pop_adult"].values
    mw, mu = wmean(lift, w), float(lift.mean())
    # bootstrap over economies
    idx = np.arange(len(lift))
    bw, bu = [], []
    lv, wv = lift.values, w
    for _ in range(NBOOT):
        j = RNG.integers(0, len(idx), len(idx))
        bw.append(wmean(lv[j], wv[j]))
        bu.append(float(lv[j].mean()))
    bw, bu = np.array(bw), np.array(bu)
    ciw = (np.percentile(bw, 2.5), np.percentile(bw, 97.5))
    ciu = (np.percentile(bu, 2.5), np.percentile(bu, 97.5))
    p_w = 2 * min((bw <= 0).mean(), (bw >= 0).mean())
    # G6 / E4 retention on the weighted mean
    big = d.nlargest(5, "pop_adult")["countrynewwb"]
    dd = d[~d["countrynewwb"].isin(big)]
    l6 = ((dd[a] / (dd[a] + dd[b])) - dd["internet"]) * 100
    m6 = wmean(l6, dd["pop_adult"].values)
    ret = m6 / mw if mw != 0 else np.nan
    # largest leave-one-out
    loo = []
    for name in d["countrynewwb"]:
        e = d[d["countrynewwb"] != name]
        le = ((e[a] / (e[a] + e[b])) - e["internet"]) * 100
        loo.append((abs(wmean(le, e["pop_adult"].values) - mw), name,
                    wmean(le, e["pop_adult"].values) - mw))
    loo.sort(reverse=True)
    per_letter[L] = dict(lift=lift, w=w, mw=mw, mu=mu, ciw=ciw, ciu=ciu, p_w=p_w,
                         ret=ret, n=len(d), ndrop=ndrop, share=float((lift > 0).mean()) * 100,
                         loo=loo[0], med=float(lift.median()), mn=float(lift.min()),
                         mx=float(lift.max()), neff=kish(w))
    rows.append(L)

P(f"{'L':<3} {'n':>4} {'drop':>5} {'neff':>5} {'mean_w':>8} {'mean_u':>8} {'median':>8} "
  f"{'min':>8} {'max':>8} {'>0 share':>9} {'boot_w [2.5,97.5]':>22} {'p_w':>6} {'G6 ret':>7} {'PASS':>5}")
passes = []
for L in rows:
    r = per_letter[L]
    ok = (r["mw"] >= BAR) and (r["mu"] >= BAR)
    passes.append(ok)
    P(f"{L:<3} {r['n']:>4} {r['ndrop']:>5} {r['neff']:>5.2f} {r['mw']:>+8.2f} {r['mu']:>+8.2f} "
      f"{r['med']:>+8.2f} {r['mn']:>+8.2f} {r['mx']:>+8.2f} {r['share']:>8.1f}% "
      f"[{r['ciw'][0]:>+7.2f},{r['ciw'][1]:>+7.2f}] {r['p_w']:>6.3f} {r['ret']:>7.2f} "
      f"{'yes' if ok else 'NO':>5}")

P("")
P("B33 magnitude companions are the median / min / max / '>0 share' columns above; the primary is a")
P("MEAN (a magnitude aggregator), and the per-cell pass share is printed beside it.")
P("")
P("B12 -- largest leave-one-out economy per letter (named, never 'five economies'):")
for L in rows:
    d, name, delta = per_letter[L]["loo"]
    P(f"   {L}: {name} ({delta:+.2f}pp on the weighted mean)")

npass = sum(passes)
P("")
P(f"PRIMARY DEPTH (B23): {npass} of 8 letters pass both lenses at +{BAR:.1f}pp; "
  f"{sum(1 for L in rows if per_letter[L]['mw'] > 0 and per_letter[L]['mu'] > 0)} of 8 are positive on "
  f"both lenses at any magnitude.")

# BH over the 8-letter family
P("")
P("B7 -- Benjamini-Hochberg at q = 0.10 over the 8-letter family (bootstrap p on the weighted mean):")
ps = sorted(((per_letter[L]["p_w"], L) for L in rows))
rej, crit = 0, 0.0
for i, (p, L) in enumerate(ps, 1):
    c = 0.10 * i / len(ps)
    if p <= c:
        rej, crit = i, c
P(f"   p-values {[f'{p:.4f}' for p, _ in ps]}; BH rejects {rej} of {len(ps)} at critical p {crit:.4f}")

# FALSIFICATION LEG 1
spread = max(per_letter[L]["mw"] for L in rows) - min(per_letter[L]["mw"] for L in rows)
LEG1 = spread >= SPREAD_BAR
P("")
P("-" * 100)
P("FALSIFICATION LEG 1 (registered): the lift must be an ITEM property, not a BLOCK constant.")
P(f"   spread (max - min) of the eight weighted mean lifts = {spread:.2f}pp against a bar of "
  f"{SPREAD_BAR:.1f}pp")
P(f"=> FALSIFICATION LEG 1: {'PASS -- the lift varies by item' if LEG1 else 'FAIL -- declared a block-level artifact, the primary earns nothing'}")

# ------------------------------------------------------------------ SECONDARY: the declared-lossy screen
P("")
P("-" * 100)
P("SECONDARY (declared LOSSY in advance): the four-way orientation screen vs g20_any.")
P("REGISTERED PREDICTION: all 16 con31/con32 columns read counter-moving (r <= -0.30) on BOTH lenses.")
P("con30a-h is a DECLARED REFERENCE ROW, already ruled by E73; under B26 no promotion may be written.")
P("-" * 100)


def fourway(rw, ru):
    def cls(r):
        if abs(r) >= 0.80:
            return "restatement"
        if r >= 0.30:
            return "aligned"
        if r <= -0.30:
            return "counter-moving"
        return "independent"
    a, b = cls(rw), cls(ru)
    return a if a == b else f"mixed-lens({a}/{b})"


P(f"{'column':<10} {'r_w':>8} {'r_u':>8} {'class':>24} {'pred hit':>9}")
hits, tested = 0, 0
for blk in ["con31", "con32"]:
    for L in LETTERS:
        c = f"{blk}{L}"
        rw = wcorr(base[c], base["g20_any"], base["pop_adult"])
        ru = float(np.corrcoef(base[c], base["g20_any"])[0, 1])
        k = fourway(rw, ru)
        hit = (rw <= -0.30) and (ru <= -0.30)
        hits += hit
        tested += 1
        P(f"{c:<10} {rw:>+8.3f} {ru:>+8.3f} {k:>24} {('yes' if hit else 'NO'):>9}")
    P("")
P(f"REGISTERED PREDICTION: {hits} of {tested} counter-moving on both lenses.")
P("")
P("DECLARED REFERENCE ROW (con30, already ruled by E73 -- no promotion may be written):")
for L in LETTERS:
    c = f"con30{L}"
    rw = wcorr(base[c], base["g20_any"], base["pop_adult"])
    ru = float(np.corrcoef(base[c], base["g20_any"])[0, 1])
    P(f"   {c:<10} r_w {rw:>+7.3f}  r_u {ru:>+7.3f}  {fourway(rw, ru)}")

# ------------------------------------------------------------------ verdict
P("")
P("=" * 100)
P("VERDICT ARITHMETIC")
P("=" * 100)
P(f"  primary: {npass} of 8 letters pass both lenses at +{BAR:.1f}pp (need {NEED})")
P(f"  falsification leg 1 (item property):   {'PASS' if LEG1 else 'FAIL'}  (spread {spread:.2f}pp)")
P(f"  falsification leg 2 (one instrument):  {'PASS' if LEG2 else 'FAIL'}  (ratio {wmed_ratio:.2f})")
boot_ok = all(per_letter[L]["ciw"][0] > 0 for L in rows if per_letter[L]["mw"] >= BAR
              and per_letter[L]["mu"] >= BAR)
g6_ok = all(per_letter[L]["ret"] >= 0.5 for L in rows if per_letter[L]["mw"] >= BAR
            and per_letter[L]["mu"] >= BAR)
P(f"  bootstrap excludes zero in every passing letter: {'yes' if boot_ok else 'NO'}")
P(f"  G6 / E4 retention >= 0.5 in every passing letter: {'yes' if g6_ok else 'NO'}")
verdict = (npass >= NEED) and LEG1 and LEG2 and boot_ok and g6_ok
P("")
P(f"  => {'KEEP' if verdict else 'DISCARD'} as registered"
  + ("" if LEG2 else "  [and the CONTENT reading is barred by leg 2 regardless]"))

txt = "\n".join(out)
open("e77_run.txt", "w").write(txt + "\n")
print(txt)
