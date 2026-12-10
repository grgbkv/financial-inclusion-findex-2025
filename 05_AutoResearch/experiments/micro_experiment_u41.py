"""U41 -- the fin48/fin49 digital-risk battery: who answers it, and what they report.

Pre-registered in RESEARCH_LOG.md (cycle 2026-09-15) BEFORE any output was inspected.
Subject parent U26x (which opened the block structurally and then excluded it without testing).
Design ancestors U19/U20/U22. 2024 single-wave cross-section -- NO trend language anywhere.

B3: the CAPPED base-identification subject is NOT entered. No candidate filter column is named and
no Jaccard set test is run. The primary is a REPRESENTATIVENESS statistic.
"""
import numpy as np
import pandas as pd

import micro

RNG = np.random.default_rng(20260915)
ITEMS = [f"fin48{L}" for L in "abcdef"] + [f"fin49{L}" for L in "abcdef"]
ARM_FLOOR = 30      # registered per-arm gate (item 28.4 / B32): |asked| >= 30 AND |not asked| >= 30
BAR_A = -5.0        # registered: mean within-economy d_e <= -5.0pp on BOTH lenses
SHARE_A = 0.50      # registered: within term must be >= 50% of the pooled difference
BAR_B = 1.0         # registered: >= 1.0 item on the 0-12 affirmative count
M2 = 100
NBOOT = 2000

m = micro.Micro()
df = m.df
out = []
P = out.append


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wrate(sub, col):
    s = sub.dropna(subset=[col, "wgt"])
    if s.empty:
        return np.nan, 0
    return float(np.average(s[col], weights=s["wgt"])) * 100, int(len(s))


P("=" * 100)
P("U41 -- the fin48/fin49 digital-risk battery: representativeness (CLAIM A) and content (CLAIM B)")
P("2024 single-wave cross-section. Micro gates M1/M2/M3, per-arm gating under item 28.4 / B32.")
P("=" * 100)

# ---------------------------------------------------------------- B30 clause 1: value sets
P("")
P("-" * 100)
P("B30 CLAUSE 1 -- observed value set of every one of the twelve columns, and the AFFIRMATIVE code")
P("COMPUTED rather than assumed (clause: getting the scheme and the DIRECTION right are two")
P("obligations, and the file's majority scheme will not warn you about the second).")
P("-" * 100)
P(f"{'column':<10} {'non-null':>9} {'observed value set':<34} {'scheme':<10} {'affirm=1 share':>15}")
for c in ITEMS:
    v = sorted(pd.to_numeric(df[c], errors="coerce").dropna().unique().tolist())
    nn = int(pd.to_numeric(df[c], errors="coerce").notna().sum())
    vs = "{" + ", ".join(f"{x:g}" for x in v) + "}"
    if set(v) <= {0, 1}:
        scheme = "binary01"
    elif set(v) <= {1, 2, 3, 4}:
        scheme = "1234"
    else:
        scheme = "other"
    sh = float((pd.to_numeric(df[c], errors="coerce") == 1).sum()) / nn * 100 if nn else np.nan
    P(f"{c:<10} {nn:>9} {vs:<34} {scheme:<10} {sh:>14.2f}%")
P("")
P("AFFIRMATIVE MAPPING ADOPTED, stated as a rule: code 1 is affirmative, codes 2/3/4 are not.")
P("This is the code that is affirmative under BOTH of the file's schemes (B30, adopted from item 28.5).")
for c in ITEMS:
    df[c + "_aff"] = (pd.to_numeric(df[c], errors="coerce") == 1).astype(float)
    df.loc[pd.to_numeric(df[c], errors="coerce").isna(), c + "_aff"] = np.nan

# ---------------------------------------------------------------- the asked set
asked = pd.to_numeric(df[ITEMS[0]], errors="coerce").notna()
for c in ITEMS[1:]:
    asked = asked | pd.to_numeric(df[c], errors="coerce").notna()
df["_asked"] = asked
P("")
P(f"ASKED SET: {int(asked.sum())} respondents of {len(df)} ({asked.mean()*100:.2f}%), in "
  f"{df.loc[asked, 'economy'].nunique()} economies of {df['economy'].nunique()}.")

# ---------------------------------------------------------------- per-arm gate
g = df.groupby("economy")["_asked"].agg(["sum", "count"])
g["n_asked"] = g["sum"].astype(int)
g["n_not"] = (g["count"] - g["sum"]).astype(int)
qual = g[(g["n_asked"] >= ARM_FLOOR) & (g["n_not"] >= ARM_FLOOR)].index.tolist()
P("")
P("-" * 100)
P("PER-ARM GATE (item 28.4, folded into B32): |asked| >= 30 AND |not asked| >= 30.")
P("A union gate cannot tell 'fielded and the arms differ' from 'never fielded'.")
P("-" * 100)
P(f"   economies in the file                      : {len(g)}")
P(f"   economies that NEVER fielded the block     : {int((g['n_asked'] == 0).sum())}")
P(f"   economies failing the ASKED arm (<30)      : {int((g['n_asked'] < ARM_FLOOR).sum())}")
P(f"   economies failing the NOT-ASKED arm (<30)  : {int((g['n_not'] < ARM_FLOOR).sum())}")
P(f"   QUALIFYING under both arms                 : {len(qual)}")
P(f"   asked-arm n among qualifiers: min {int(g.loc[qual,'n_asked'].min())} "
  f"median {int(g.loc[qual,'n_asked'].median())} max {int(g.loc[qual,'n_asked'].max())}")

pop = df.groupby("economy")["pop_adult"].first()

# ---------------------------------------------------------------- CLAIM A
P("")
P("-" * 100)
P("CLAIM A (PRIMARY) -- within-economy difference asked minus not-asked, in pp.")
P("REGISTERED SIGN NEGATIVE. Bar: mean d_e <= -5.0pp on BOTH lenses, AND the within term >= 50% of")
P("the pooled asked-vs-file difference. Falsification leg: female / age / urbanicity / inc_q.")
P("-" * 100)


def within_table(col, binary=True):
    recs = []
    for e in qual:
        sub = df[df["economy"] == e]
        a = sub[sub["_asked"]]
        b = sub[~sub["_asked"]]
        va, na = wrate(a, col)
        vb, nb = wrate(b, col)
        if np.isnan(va) or np.isnan(vb):
            continue
        recs.append((e, va - vb, na, nb, pop.get(e, np.nan)))
    return pd.DataFrame(recs, columns=["economy", "d", "n_a", "n_b", "pop"]).dropna(subset=["pop"])


def report(col, label):
    t = within_table(col)
    w = t["pop"].values
    mw = float(np.average(t["d"], weights=w))
    mu = float(t["d"].mean())
    dv = t["d"].values
    bw, bu = [], []
    for _ in range(NBOOT):
        j = RNG.integers(0, len(dv), len(dv))
        bw.append(float(np.average(dv[j], weights=w[j])))
        bu.append(float(dv[j].mean()))
    bw, bu = np.array(bw), np.array(bu)
    ciw = (np.percentile(bw, 2.5), np.percentile(bw, 97.5))
    p_w = 2 * min((bw <= 0).mean(), (bw >= 0).mean())
    # pooled asked-vs-file difference, and the between/within decomposition
    va, _ = wrate(df[df["_asked"]], col)
    vf, _ = wrate(df, col)
    pooled = va - vf
    # between term: the asked sample's economy mix evaluated on each economy's OVERALL rate
    ov = {}
    for e in df["economy"].unique():
        v, _ = wrate(df[df["economy"] == e], col)
        ov[e] = v
    aw = df[df["_asked"]].groupby("economy")["wgt"].sum()
    fw = df.groupby("economy")["wgt"].sum()
    ovs = pd.Series(ov)
    common = ovs.dropna().index
    between = (float(np.average(ovs[common], weights=aw.reindex(common).fillna(0)))
               - float(np.average(ovs[common], weights=fw.reindex(common))))
    within_part = pooled - between
    frac = within_part / pooled if pooled != 0 else np.nan
    share_neg = float((t["d"] < 0).mean()) * 100
    # B28-computability: both arms >= M2 in the same economy
    comp = int(((t["n_a"] >= M2) & (t["n_b"] >= M2)).sum())
    P("")
    P(f"{label} ({col})")
    P(f"   qualifying economies {len(t)}   Kish neff {kish(w):.2f}")
    P(f"   within-economy d_e : mean_w {mw:+.2f}pp   mean_u {mu:+.2f}pp   median {t['d'].median():+.2f}"
      f"   min {t['d'].min():+.2f}   max {t['d'].max():+.2f}")
    P(f"   B33 companions     : share of economies with d_e < 0 = {share_neg:.1f}% "
      f"({int((t['d']<0).sum())} of {len(t)})")
    P(f"   bootstrap (2000)   : weighted [{ciw[0]:+.2f}, {ciw[1]:+.2f}]  p_w {p_w:.4f}")
    P(f"   pooled asked-vs-file {pooled:+.2f}pp = BETWEEN {between:+.2f}pp + WITHIN {within_part:+.2f}pp"
      f"   -> within share {frac*100:.1f}%")
    P(f"   B28/B29 reach      : both arms >= M2 (100) in {comp} of {len(t)} economies "
      f"({comp/len(t)*100:.1f}%)")
    return dict(mw=mw, mu=mu, ciw=ciw, frac=frac, n=len(t), share_neg=share_neg, comp=comp,
                pooled=pooled, between=between, within=within_part)


ra = report("account", "PRIMARY")
P("")
P("FALSIFICATION LEG -- four rule-chosen columns the battery has no reason to select on.")
df["_female"] = (pd.to_numeric(df["female"], errors="coerce") == 2).astype(float)
df["_rural"] = (pd.to_numeric(df["urbanicity"], errors="coerce") == 1).astype(float)
df["_poorest40"] = (pd.to_numeric(df["inc_q"], errors="coerce") <= 2).astype(float)
df["_age"] = pd.to_numeric(df["age"], errors="coerce")
P("(value sets: female " + str(sorted(pd.to_numeric(df['female'], errors='coerce').dropna().unique())) +
  ", urbanicity " + str(sorted(pd.to_numeric(df['urbanicity'], errors='coerce').dropna().unique())) +
  ", inc_q " + str(sorted(pd.to_numeric(df['inc_q'], errors='coerce').dropna().unique())) + ")")
legs = {}
for col, lab in [("_female", "FALSIF female"), ("_rural", "FALSIF rural"),
                 ("_poorest40", "FALSIF poorest-40"), ("_age", "FALSIF age (years, not pp)")]:
    legs[col] = report(col, lab)

# extra context rows, not registered as legs
P("")
P("CONTEXT (not a registered leg): the same statistic on internet_use and anydigpayment.")
df["_inet"] = pd.to_numeric(df["internet_use"], errors="coerce")
df["_inet"] = (df["_inet"] == 1).astype(float).where(df["_inet"].notna())
ctx_i = report("_inet", "CONTEXT internet_use")
ctx_d = report("anydigpayment", "CONTEXT anydigpayment")

# ---------------------------------------------------------------- CLAIM B
P("")
P("-" * 100)
P("CLAIM B (SECONDARY) -- affirmative count over the twelve items (0-12), split by internet_use,")
P("within the asked sample. REGISTERED SIGN POSITIVE. Bar: gap >= 1.0 item.")
P("-" * 100)
a = df[df["_asked"]].copy()
a["_cnt"] = a[[c + "_aff" for c in ITEMS]].sum(axis=1, min_count=1)
on = a[a["_inet"] == 1]
off = a[a["_inet"] == 0]
P(f"   asked sample {len(a)};  internet_use==1 {len(on)};  internet_use==0 {len(off)};  "
  f"internet_use missing {int(a['_inet'].isna().sum())}")
P(f"   M2 (unweighted cell floor 100): online arm {'PASS' if len(on)>=M2 else 'FAIL'}, "
  f"offline arm {'PASS' if len(off)>=M2 else 'FAIL'}")
mon = float(np.average(on["_cnt"], weights=on["wgt"]))
mof = float(np.average(off["_cnt"], weights=off["wgt"]))
gap = mon - mof
P(f"   weighted mean affirmative count: online {mon:.3f}   offline {mof:.3f}   GAP {gap:+.3f} items")
P(f"   Kish neff: online {kish(on['wgt']):.1f} of {len(on)}; offline {kish(off['wgt']):.1f} of {len(off)}")
bg = []
av = a.dropna(subset=["_cnt", "_inet"])
for _ in range(NBOOT):
    j = RNG.integers(0, len(av), len(av))
    s = av.iloc[j]
    o1, o0 = s[s["_inet"] == 1], s[s["_inet"] == 0]
    if len(o1) and len(o0):
        bg.append(float(np.average(o1["_cnt"], weights=o1["wgt"]))
                  - float(np.average(o0["_cnt"], weights=o0["wgt"])))
bg = np.array(bg)
P(f"   bootstrap (2000, respondent) [{np.percentile(bg,2.5):+.3f}, {np.percentile(bg,97.5):+.3f}]")
P("")
P("   B33 magnitude companions -- the per-item pp gaps behind the count:")
P(f"   {'item':<10} {'online %':>9} {'offline %':>10} {'gap pp':>9} {'n_on':>7} {'n_off':>7}")
item_gaps = []
for c in ITEMS:
    vo, no_ = wrate(on, c + "_aff")
    vf, nf = wrate(off, c + "_aff")
    item_gaps.append(vo - vf)
    P(f"   {c:<10} {vo:>9.2f} {vf:>10.2f} {vo-vf:>+9.2f} {no_:>7} {nf:>7}")
ig = np.array(item_gaps)
P(f"   item gaps: mean {ig.mean():+.2f}pp  median {np.median(ig):+.2f}  min {ig.min():+.2f}  "
  f"max {ig.max():+.2f}  positive {int((ig>0).sum())} of {len(ig)}")

# B28/B29 reach for claim B
rec = []
for e in df.loc[df["_asked"], "economy"].unique():
    s = a[a["economy"] == e]
    o1, o0 = s[s["_inet"] == 1], s[s["_inet"] == 0]
    if len(o1) >= M2 and len(o0) >= M2:
        rec.append((e, float(np.average(o1["_cnt"], weights=o1["wgt"]))
                    - float(np.average(o0["_cnt"], weights=o0["wgt"]))))
P("")
P(f"   B28/B29 WITHIN-COUNTRY SAME-SIGN SHARE: computable in {len(rec)} of "
  f"{df.loc[df['_asked'],'economy'].nunique()} economies fielding the block "
  f"(both arms >= M2 = {M2}).")
if rec:
    v = np.array([r[1] for r in rec])
    P(f"   same-sign share {float((v>0).mean())*100:.1f}% of {len(v)}; median {np.median(v):+.3f} items")
else:
    P("   => NAMED AS B28-UNENFORCEABLE under B29. The rule is not satisfied and is not reported as")
    P("      satisfied; the qualifying-economy count is printed above and is ZERO.")

# ---------------------------------------------------------------- verdict
P("")
P("=" * 100)
P("VERDICT ARITHMETIC")
P("=" * 100)
A_bar = (ra["mw"] <= BAR_A) and (ra["mu"] <= BAR_A)
A_share = ra["frac"] >= SHARE_A
A_boot = ra["ciw"][1] < 0
big_leg = max(abs(legs["_female"]["mw"]), abs(legs["_poorest40"]["mw"]))
A_falsif = big_leg < abs(ra["mw"])
P(f"  CLAIM A bar (<= {BAR_A}pp both lenses)      : {'PASS' if A_bar else 'FAIL'} "
  f"(mean_w {ra['mw']:+.2f}, mean_u {ra['mu']:+.2f})")
P(f"  CLAIM A within-share (>= {SHARE_A:.0%})            : "
  f"{'PASS' if A_share else 'FAIL'} ({ra['frac']*100:.1f}%)")
P(f"  CLAIM A bootstrap excludes zero          : {'PASS' if A_boot else 'FAIL'}")
P(f"  CLAIM A falsification leg                : "
  f"{'PASS' if A_falsif else 'FAIL'} (largest of female/poorest-40 |mean_w| = {big_leg:.2f}pp "
  f"against account's {abs(ra['mw']):.2f}pp)")
B_pass = gap >= BAR_B
P(f"  CLAIM B bar (>= {BAR_B} items, sign POSITIVE): {'PASS' if B_pass else 'FAIL'} ({gap:+.3f})")
A_ok = A_bar and A_share and A_boot and A_falsif
P("")
P(f"  => CLAIM A {'KEEP' if A_ok else 'DISCARD'} ; CLAIM B {'KEEP' if B_pass else 'DISCARD'}")

txt = "\n".join(out)
open("u41_run.txt", "w").write(txt + "\n")
print(txt)
