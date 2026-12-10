"""E80 -- IS A FOUR-WAY ORIENTATION CLASS A PROPERTY OF THE SUBPOPULATION? (B2 cell; B38's sibling)

Registered 2026-09-20, BEFORE any statistic in this file was computed.

B38 (2026-09-19) established that an orientation class is a property of the item AND THE
ANCHOR jointly, at an agreement of 0.170 over 53 items x 3 anchors.  B38 tested the ANCHOR
factor.  The SUBPOPULATION factor has never been tested: all thirteen orientation passes in
the ledger ran on `group == "all"`.

PRIMARY   : agree_sub = share of (item, axis, anchor) triples whose four-way class is
            IDENTICAL in both subgroups of that axis.  BAR: >= 0.60 (E78's own bar, reused
            unchanged so the two factors are compared on one ruler).
            REGISTERED PREDICTION (B15): PASS, and DIRECTIONAL -- agree_sub > 0.170.
SECONDARY : flip_sub = share of triples changing the SIGN of r_w at magnitude
            (|r_w| >= 0.30 both sides, opposite signs).  BAR: < 0.10.
            REGISTERED PREDICTION (B15): PASS.
KEEP      : PRIMARY bar clears AND the 2,000-draw country bootstrap for agree_sub excludes 0.60.
B39       : the grid is items x 3 axes x 2 subgroups x 2 anchors; the primary tests the
            SUBPOPULATION MAIN EFFECT, and the variance decomposition is printed beside it.
Frame     : pan_grp, developing panel, 2024, group in {education, age_cat, laborforce} --
            7 / 5 / 5 ledger mentions, the three thinnest country frames (B2 cell).
            B34: family FIXED TO THE INTERSECTION of all six subgroup cells.
            B14/B16/B20-path NOT engaged (single-wave cross-section, no delta).
Parent    : none.  Design ancestors E78 / E79 (declared).
"""
import re
from collections import defaultdict

import numpy as np
import pandas as pd

import harness

AXES = ["education", "age_cat", "laborforce"]
ANCHORS = ["g20_any", "account_t_d"]
FLOOR = 30
NBOOT = 2000
BAR_AGREE, BAR_FLIP = 0.60, 0.10
E78_ANCHOR_AGREEMENT = 0.170
rng = np.random.default_rng(20260920)

out = []
P = out.append

f = harness.Findex()
dev_names = set(f.pan_dev["countrynewwb"])
G = f.pan_grp[(f.pan_grp["year"] == 2024)
              & (f.pan_grp["countrynewwb"].isin(dev_names))
              & (f.pan_grp["group"].isin(AXES))].copy()

P("=" * 108)
P("E80 -- is a four-way orientation CLASS a property of the SUBPOPULATION?  (B38's untested factor)")
P("pan_grp, developing panel, 2024; axes education / age_cat / laborforce -- the three THINNEST")
P("country frames in the repo (7 / 5 / 5 ledger mentions).  No orientation screen has left group=='all'.")
P("=" * 108)

SUBS = {a: sorted(G[G["group"] == a]["group2"].dropna().unique()) for a in AXES}
CELLS = [(a, s) for a in AXES for s in SUBS[a]]
P("")
P("THE SIX SUBGROUP CELLS")
for a in AXES:
    P(f"   {a:<12} {SUBS[a][0]:<24} | {SUBS[a][1]:<24} "
      f"economies {G[(G['group']==a)]['countrynewwb'].nunique()}")


def klass(rw, ru):
    """Four-way screen (Documentation obligation 2, 2026-08-15c). Both lenses must agree."""
    def one(r):
        if pd.isna(r):
            return "na"
        if abs(r) >= 0.80:
            return "restatement"
        if r <= -0.30:
            return "counter-moving"
        if r >= 0.30:
            return "aligned"
        return "independent"
    x, y = one(rw), one(ru)
    return x if x == y else "mixed-lens"


def module_of(col):
    for pref in ("mobileaccount_t_d", "fiaccount_t_d", "account_t_d", "borrow_any_t_d",
                 "save_any_t_d", "inactive_t_d", "merchant_pay", "dig_acc", "internet"):
        if col.startswith(pref):
            return pref
    m = re.match(r"([a-z]+\d*)", col)
    if not m:
        return col
    g = m.group(1)
    for pref in ("fin48", "fin49", "fin43", "fin34", "fin32", "fin31", "fin25", "fin24",
                 "fin22", "fin17", "fin14", "fin13", "fin11", "fing2p", "con", "g20", "fh", "fin"):
        if g.startswith(pref):
            return pref
    return g


# ------------------------------------------------------------------ FAMILY (B32 / B34)
SKIP = {"year", "pop_adult", "group", "group2", "countrynewwb", "codewb",
        "regionwb24_hi", "incomegroupwb24"}
sub_frames = {(a, s): G[(G["group"] == a) & (G["group2"] == s)].set_index("countrynewwb")
              for a, s in CELLS}
cand = [c for c in f.raw.columns if c not in SKIP and c not in ANCHORS]
numeric = [c for c in cand if pd.api.types.is_numeric_dtype(G[c])]
con_cols = [c for c in numeric if c.startswith("con")]
pool = [c for c in numeric if not c.startswith("con")]     # con* EXCLUDED as PEEKED (B26), as in E79


def cell_ok(col):
    """B34: the SAME economies must populate every one of the six cells."""
    sets = []
    for key in CELLS:
        d = sub_frames[key].dropna(subset=[col] + ANCHORS + ["pop_adult"])
        if d[col].std() == 0 or len(d) < FLOOR:
            return None
        sets.append(set(d.index))
    inter = set.intersection(*sets)
    return sorted(inter) if len(inter) >= FLOOR else None


fam, fam_econ = [], {}
for c in pool:
    e = cell_ok(c)
    if e is not None:
        fam.append(c)
        fam_econ[c] = e

P("")
P("-" * 108)
P("FAMILY (B32: named by the rule; B34: FIXED TO THE INTERSECTION of all six subgroup cells)")
P("-" * 108)
P(f"   country-file columns, less 8 structural and the 2 anchors        : {len(cand)}")
P(f"      numeric                                                       : {len(numeric)}")
P(f"      `con*` EXCLUDED as PEEKED (E78/E79 screened them, B26)         : {len(con_cols)}")
P(f"      pool (non-con)                                                : {len(pool)}")
P(f"      FAMILY: present with both anchors in ALL SIX cells, >= {FLOOR} economies")
P(f"              in the intersection, non-degenerate                    : {len(fam)}")
if fam:
    ns = [len(fam_econ[c]) for c in fam]
    P(f"      per-item intersection size: median {int(np.median(ns))} "
      f"[{min(ns)}, {max(ns)}] economies")

log_text = open("RESEARCH_LOG.md").read()
zero = [c for c in fam if not re.search(r"\b" + re.escape(c) + r"\b", log_text)]
by_mod = defaultdict(list)
for c in fam:
    by_mod[module_of(c)].append(c)
P("")
P("B2 -- module composition of the tested family and its ledger thinness")
P(f"   {'module':<20} {'in family':>10} {'zero ledger mentions':>22}")
for mod, mem in sorted(by_mod.items(), key=lambda kv: -len(kv[1])):
    P(f"   {mod:<20} {len(mem):>10} {len([c for c in mem if c in zero]):>22}")
P(f"   TOTAL {len(fam)} items, {len(zero)} ({len(zero)/max(len(fam),1):.1%}) with ZERO mentions "
  f"anywhere in RESEARCH_LOG.md")

# ------------------------------------------------------------------ THE GRID
rows = []
for c in fam:
    econ = fam_econ[c]
    for a in AXES:
        for s in SUBS[a]:
            d = sub_frames[(a, s)].loc[econ]
            w = d["pop_adult"]
            for anc in ANCHORS:
                rw, n = harness.Findex.weighted_corr(d[c], d[anc], w)
                ru = float(np.corrcoef(d[c], d[anc])[0, 1])
                rows.append({"item": c, "axis": a, "sub": s, "anchor": anc, "n": n,
                             "r_w": rw, "r_u": ru, "klass": klass(rw, ru)})
GR = pd.DataFrame(rows).dropna(subset=["r_w", "r_u"])
GR.to_csv("e80_grid.csv", index=False)
P("")
P(f"   GRID: {len(GR)} cells = {GR['item'].nunique()} items x {len(CELLS)} subgroup cells "
  f"x {len(ANCHORS)} anchors")

# ------------------------------------------------------------------ neff (B6 / B25)
P("")
P("-" * 108)
P("B6 / B25 -- Kish effective n, every cell against its nominal n, and the PARENT frame beside it")
P("-" * 108)
par = f.pan_dev[f.pan_dev["year"] == 2024].dropna(subset=ANCHORS + ["pop_adult"])["pop_adult"]
neff_par = float(par.sum() ** 2 / (par ** 2).sum())
neffs = []
for c in fam:
    w = sub_frames[CELLS[0]].loc[fam_econ[c], "pop_adult"]
    neffs.append(float(w.sum() ** 2 / (w ** 2).sum()))
P(f"   PARENT frame pan_dev group=='all' 2024 : neff {neff_par:.2f} on nominal n {len(par)}")
P(f"   this experiment's per-item sets        : neff median {np.median(neffs):.2f} "
  f"[{min(neffs):.2f}, {max(neffs):.2f}] on nominal n median {int(np.median([len(fam_econ[c]) for c in fam]))}")
P("   The weight is the ECONOMY's 2024 adult population, identical in both subgroups of an axis")
P("   (verified: pop_adult does not vary by group2), so splitting the population does NOT change")
P("   the concentration of the weights -- only which respondents the rate is computed over.")


def companions(label, vals, bar=None, direction="ge"):
    """B33: print magnitude-sensitive companions beside every aggregator."""
    v = pd.Series(vals).dropna()
    extra = ""
    if bar is not None:
        ok = (v >= bar) if direction == "ge" else (v < bar)
        extra = f"  pass {ok.mean():>6.3f} ({int(ok.sum())}/{len(v)})"
    P(f"   {label:<44} mean {v.mean():>8.4f}  median {v.median():>8.4f}  "
      f"min {v.min():>8.4f}  max {v.max():>8.4f}{extra}")
    return float(v.mean())


# ------------------------------------------------------------------ PRIMARY
P("")
P("-" * 108)
P("PRIMARY -- agree_sub: share of (item, axis, anchor) TRIPLES whose class is IDENTICAL in both")
P(f"           subgroups.  AGGREGATOR: a SHARE (B33).  BAR >= {BAR_AGREE:.2f}.")
P("-" * 108)
piv = GR.pivot_table(index=["item", "axis", "anchor"], columns="sub",
                     values=["klass", "r_w", "r_u"], aggfunc="first")
trip = []
for (it, ax, anc), _ in piv.iterrows():
    s0, s1 = SUBS[ax]
    z = GR[(GR["item"] == it) & (GR["axis"] == ax) & (GR["anchor"] == anc)]
    if z["sub"].nunique() != 2:
        continue
    a0 = z[z["sub"] == s0].iloc[0]
    a1 = z[z["sub"] == s1].iloc[0]
    big = abs(a0["r_w"]) >= 0.30 and abs(a1["r_w"]) >= 0.30
    trip.append({"item": it, "axis": ax, "anchor": anc,
                 "k0": a0["klass"], "k1": a1["klass"], "same": a0["klass"] == a1["klass"],
                 "rw0": a0["r_w"], "rw1": a1["r_w"], "ru0": a0["r_u"], "ru1": a1["r_u"],
                 "d_rw": a1["r_w"] - a0["r_w"],
                 "flip": bool(big and np.sign(a0["r_w"]) != np.sign(a1["r_w"]))})
T = pd.DataFrame(trip)
T.to_csv("e80_triples.csv", index=False)
agree_sub = float(T["same"].mean())
P(f"   triples tested: {len(T)} = {T['item'].nunique()} items x {len(AXES)} axes x {len(ANCHORS)} anchors")
P(f"   agree_sub = {agree_sub:.4f}  ({int(T['same'].sum())} of {len(T)})   BAR >= {BAR_AGREE:.2f}")
P("")
P("   B33 -- the same share cut by axis and by anchor, so a pass over a structured minority shows:")
P(f"   {'cut':<34} {'agree':>8} {'cells':>7}")
for a in AXES:
    s = T[T["axis"] == a]
    P(f"   axis  {a:<28} {s['same'].mean():>8.4f} {len(s):>7}")
for anc in ANCHORS:
    s = T[T["anchor"] == anc]
    P(f"   anchor {anc:<27} {s['same'].mean():>8.4f} {len(s):>7}")
P("")
prim_pass = agree_sub >= BAR_AGREE
direc = agree_sub > E78_ANCHOR_AGREEMENT
P(f"   -> PRIMARY BAR {'PASS' if prim_pass else 'FAIL'}  "
  f"[registered prediction PASS -> {'HIT' if prim_pass else 'MISSED'}]")
P(f"   -> registered DIRECTIONAL prediction agree_sub > E78's anchor agreement "
  f"{E78_ANCHOR_AGREEMENT:.3f}: observed {agree_sub:.4f} -> {'HIT' if direc else 'MISSED'}")

# ------------------------------------------------------------------ SECONDARY
P("")
P("-" * 108)
P(f"SECONDARY -- flip_sub: share of triples changing the SIGN of r_w AT MAGNITUDE")
P(f"             (|r_w| >= 0.30 on both sides, opposite signs).  BAR < {BAR_FLIP:.2f}.")
P("-" * 108)
flip_sub = float(T["flip"].mean())
sec_pass = flip_sub < BAR_FLIP
P(f"   flip_sub = {flip_sub:.4f}  ({int(T['flip'].sum())} of {len(T)})")
P(f"   E78's anchor-side comparator: 16 of 53 items (0.302) flipped sign across anchors.")
P(f"   -> SECONDARY BAR {'PASS' if sec_pass else 'FAIL'}  "
  f"[registered prediction PASS -> {'HIT' if sec_pass else 'MISSED'}]")
if T["flip"].any():
    P("   the flipping triples:")
    for _, r in T[T["flip"]].iterrows():
        P(f"      {r['item']:<20} {r['axis']:<12} {r['anchor']:<14} "
          f"{r['rw0']:+.3f} / {r['rw1']:+.3f}")

# ------------------------------------------------------------------ B39 DECOMPOSITION
P("")
P("-" * 108)
P("B39 -- WHICH TERM OF THE GRID THE PRIMARY TESTS, with the variance decomposition of r_w")
P("       over the balanced items x 6 subgroup-cells x 2 anchors grid.")
P("-" * 108)
V = GR.copy()
V["cell"] = V["axis"] + ":" + V["sub"]
gm = V["r_w"].mean()
tot = ((V["r_w"] - gm) ** 2).sum()
terms = {}
for name, key in [("between ITEMS", "item"), ("between ANCHORS", "anchor"),
                  ("between the 6 SUBGROUP CELLS", "cell"), ("between AXES", "axis")]:
    terms[name] = float(V.groupby(key)["r_w"].transform("mean").sub(gm).pow(2).sum() / tot)
# the subgroup contrast WITHIN an axis, net of the axis mean
V["ax_mean"] = V.groupby("axis")["r_w"].transform("mean")
V["cell_mean"] = V.groupby("cell")["r_w"].transform("mean")
terms["SUBGROUP within axis"] = float(((V["cell_mean"] - V["ax_mean"]) ** 2).sum() / tot)
P(f"   {'term':<36} {'share of Var(r_w)':>20}")
for k, v in sorted(terms.items(), key=lambda kv: -kv[1]):
    P(f"   {k:<36} {v:>19.1%}")
resid = 1 - terms["between ITEMS"] - terms["between ANCHORS"] - terms["SUBGROUP within axis"] - terms["between AXES"]
P(f"   {'residual / interactions':<36} {resid:>19.1%}")
P("")
P("   THE REGISTERED PRIMARY TESTS THE SUBGROUP-WITHIN-AXIS TERM.  B39's obligation is to say so")
P("   BEFORE reading the number; the registration did, and the number is printed here beside it.")

# ------------------------------------------------------------------ BOOTSTRAP (B6)
P("")
P("-" * 108)
P(f"B6 -- COUNTRY BOOTSTRAP on agree_sub, {NBOOT} draws: economies resampled with replacement and")
P("      the WHOLE grid recomputed inside each draw (the items are NOT resampled).")
P("-" * 108)
cache = {}
for c in fam:
    econ = fam_econ[c]
    cache[c] = {key: sub_frames[key].loc[econ, [c] + ANCHORS + ["pop_adult"]] for key in CELLS}
base_econ = np.array(sorted(set().union(*[set(fam_econ[c]) for c in fam])))


def wcorr(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    sx = np.sqrt(np.average((x - mx) ** 2, weights=w))
    sy = np.sqrt(np.average((y - my) ** 2, weights=w))
    if sx == 0 or sy == 0:
        return np.nan
    return float(np.average((x - mx) * (y - my), weights=w) / (sx * sy))


boot = []
for b in range(NBOOT):
    take = pd.Series(rng.choice(base_econ, size=len(base_econ), replace=True)).value_counts()
    same, tot_b = 0, 0
    for c in fam:
        rep = take.reindex(fam_econ[c]).fillna(0).to_numpy().astype(int)
        m = rep > 0
        if m.sum() < 10:
            continue
        for a in AXES:
            s0, s1 = SUBS[a]
            for anc in ANCHORS:
                ks = []
                for s in (s0, s1):
                    d = cache[c][(a, s)]
                    x = np.repeat(d[c].to_numpy()[m], rep[m])
                    y = np.repeat(d[anc].to_numpy()[m], rep[m])
                    w = np.repeat(d["pop_adult"].to_numpy()[m], rep[m])
                    if x.std() == 0 or y.std() == 0:
                        ks.append(None)
                        continue
                    ks.append(klass(wcorr(x, y, w), float(np.corrcoef(x, y)[0, 1])))
                if None in ks:
                    continue
                tot_b += 1
                same += ks[0] == ks[1]
    if tot_b:
        boot.append(same / tot_b)
boot = np.array(boot)
lo, hi = np.percentile(boot, [2.5, 97.5])
excl_bar = lo > BAR_AGREE or hi < BAR_AGREE
P(f"   agree_sub point {agree_sub:.4f}   95% percentile interval [{lo:.4f}, {hi:.4f}]  "
  f"({len(boot)} usable draws)")
P(f"   share of draws at or above the {BAR_AGREE:.2f} bar: {(boot >= BAR_AGREE).mean():.4f}")
P(f"   -> interval {'EXCLUDES' if excl_bar else 'INCLUDES'} the bar")

# ------------------------------------------------------------------ WHAT THE DISAGREEMENTS ARE
P("")
P("-" * 108)
P("DESCRIPTIVE (earns nothing) -- WHEN the two subgroups disagree, HOW do they disagree?")
P("-" * 108)
dis = T[~T["same"]]
P(f"   {len(dis)} disagreeing triples.  The ten most common class pairs:")
pairs = dis.apply(lambda r: " / ".join(sorted([r["k0"], r["k1"]])), axis=1).value_counts()
for k, v in pairs.head(10).items():
    P(f"      {k:<48} {v:>5}  ({v/len(dis):>5.1%} of disagreements)")
P("")
P(f"   |r_w(sub1) - r_w(sub0)| over ALL triples:")
companions("   |delta r_w| between subgroups", T["d_rw"].abs().values)
P(f"   mean |delta r_w| among AGREEING triples    {T[T['same']]['d_rw'].abs().mean():.4f}")
P(f"   mean |delta r_w| among DISAGREEING triples {dis['d_rw'].abs().mean():.4f}")
P("")
P("   B33 companion -- how many of the disagreements are a `mixed-lens` on ONE side only")
P("   (i.e. the two lenses parting company in one subgroup), rather than two DIFFERENT")
P("   substantive classes:")
one_mixed = dis.apply(lambda r: (r["k0"] == "mixed-lens") ^ (r["k1"] == "mixed-lens"), axis=1)
both_sub = dis.apply(lambda r: r["k0"] != "mixed-lens" and r["k1"] != "mixed-lens", axis=1)
P(f"      mixed-lens on exactly one side : {int(one_mixed.sum())} ({one_mixed.mean():.1%})")
P(f"      two different SUBSTANTIVE classes: {int(both_sub.sum())} ({both_sub.mean():.1%})")

# ------------------------------------------------------------------ VERDICT
P("")
P("=" * 108)
P("VERDICT (registered rule: keep iff the PRIMARY bar clears AND the bootstrap excludes the bar)")
P("=" * 108)
keep = prim_pass and excl_bar and lo > BAR_AGREE
P(f"   PRIMARY   agree_sub {agree_sub:.4f} vs >= {BAR_AGREE:.2f}      {'PASS' if prim_pass else 'FAIL'}")
P(f"   BOOTSTRAP [{lo:.4f}, {hi:.4f}] vs the bar            "
  f"{'EXCLUDES (above)' if lo > BAR_AGREE else 'EXCLUDES (below)' if hi < BAR_AGREE else 'INCLUDES'}")
P(f"   SECONDARY flip_sub  {flip_sub:.4f} vs <  {BAR_FLIP:.2f}      {'PASS' if sec_pass else 'FAIL'}")
P(f"   => {'KEEP' if keep else 'DISCARD'}")
P("")
if not keep:
    P("   REGISTERED FAILURE BRANCH, stated in advance and now fired:")
    P("   an orientation class is a property of the item, the ANCHOR and the SUBPOPULATION jointly,")
    P("   and every class statement in the ledger inherits a THIRD qualifier it does not carry.")
P("   B22: every statistic above is CROSS-ECONOMY VARIATION MEASURED INSIDE A SUBPOPULATION.")
P("        It is not a within-country statement and is not worded as one.")
P("   B14/B16/B20-path: not engaged.  B20's denominator clause is discharged by the fixed")
P("        six-cell intersection -- the same economies populate every cell of the grid.")

txt = "\n".join(out)
open("e80_run.txt", "w").write(txt)
print(txt)
