"""E88 -- agenda item 37.2: is the SHRINK a partial correlation produces predicted by
`|r(anchor, conditioner)|` ALONE?

Registered 2026-09-25 in RESEARCH_LOG.md, together with E87 and BEFORE either was run.
Subject parent E87 (B3 position 2 of 3 on `E87x/E87 -> E88`).  E82 and U48 are METHOD ancestors,
declared as method and not lineage; E82's own chain is at 3 of 3 and is NOT entered, which is why
this grid's items, conditioners and economy sets are all fresh.

THE STANDING CLAIM.  E82 read the anchor-specificity of its partial off r(anchor, con1) across
THREE points and the agenda recorded it as item 37.2.  U48's B42 leg reproduced the ordering
prospectively on an unrelated block (item 40.5).  The partial is
    r_p = (r_ia - r_ic * r_ac) / sqrt((1 - r_ic^2)(1 - r_ac^2))
and NEITHER reading has ever checked r_ic, the ITEM-conditioner term.

GRID (B39/B34): FAMILY R (34 items) x 7 conditioners x 3 anchors.  The conditioners are the
country file's population-base headline rates that are NOT anchors, so every (item, conditioner)
triple carries all three anchors and the rule selects the same members in every cell.

PRIMARY L1 (the ANCHOR main effect -- item 37.2 exactly as stated): within a triple r_ic is
CONSTANT, so shrink variation across anchors is attributable to the anchor terms alone.  Mean
within-triple Spearman(|r_ac|, shrink) >= +0.50.  SIGN REGISTERED POSITIVE.  Aggregator = MEAN
(B33), printed beside median, minimum and pass share.
PRIMARY L2 (the word "ALONE"): sp_A - sp_C >= 0, where sp_A = rho(shrink, |r_ac| . |r_ic|) and
sp_C = rho(shrink, |r_ic| . |r_ac|).  SIGN REGISTERED POSITIVE.
KEEP iff L1 AND L2 on BOTH lenses.  L1 passing with L2 failing is a DISCARD as registered (B31).

B14/B16 not engaged (single wave).  B20 denominator clause engaged: one fixed economy set per
triple, identical across anchors.  B23: every cell is depth 1.  B26 declared: no status moves.
"""
import itertools
import subprocess

import numpy as np
import pandas as pd

import harness
import coverage

PIN = "60bc461"
LEDGER_FILES = ["findings.tsv", "RESEARCH_LOG.md", "results_prediction.tsv"]
MODULE = "fin"
FLOOR = 40
WAVE = 2024
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
CONDITIONERS = ["fiaccount_t_d", "mobileaccount_t_d", "borrow_any_t_d", "merchant_pay",
                "internet", "inactive_t_d", "dig_acc"]
RIA_FLOOR = 0.10
L1_BAR = 0.50
NBOOT = 2000
RNG = np.random.default_rng(20260925)

out = []
P = out.append

P("=" * 118)
P("E88 -- agenda item 37.2: is the SHRINK a partial produces predicted by |r(anchor, cond)| ALONE?")
P("pan_dev, group=='all', wave 2024.  Grid = 34 items x 7 conditioners x 3 anchors (B39/B34).")
P("B14/B16 not engaged (single wave).  B20 denominator clause engaged.  B23: every cell depth 1.")
P("B26 DECLARED IN ADVANCE: no status of any existing finding moves.  E82's and U48's numbers all")
P("stand; the most this experiment can write against them is a WORDING obligation.")
P("=" * 118)


def ledger_text_at(rev):
    parts = []
    for fpath in LEDGER_FILES:
        try:
            parts.append(subprocess.run(["git", "show", f"{rev}:05_AutoResearch/{fpath}"],
                                        capture_output=True, text=True, check=True,
                                        cwd="..").stdout)
        except subprocess.CalledProcessError:
            pass
    return "\n".join(parts)


f = harness.Findex()
dev = f.pan_dev.copy()
d24 = dev[dev["year"] == WAVE]
skip = {"year", "pop_adult", "group", "group2", "countrynewwb", "codewb",
        "regionwb24_hi", "incomegroupwb24"}
allcols = [c for c in f.raw.columns if c not in skip]
fin_cols = sorted([c for c in allcols if coverage._module_of(c) == MODULE])
used_pin = coverage._used_columns(ledger_text_at(PIN), allcols)
fam = []
for c in [x for x in fin_cols if x not in used_pin]:
    v = dev[c].dropna()
    if len(v) == 0 or v.min() < -0.001 or v.max() > 1.001:
        continue
    if d24[d24[c].notna()]["countrynewwb"].nunique() >= FLOOR:
        fam.append(c)

P("")
P("-" * 118)
P("CLAUSE 0 -- the pinned detector, and the grid's factors")
P("-" * 118)
P(f"   pin {PIN}; FAMILY R rebuilt by the rule: {len(fam)} items (E87 registered 34)")
P(f"   ANCHORS ({len(ANCHORS)})      : {', '.join(ANCHORS)}")
P(f"   CONDITIONERS ({len(CONDITIONERS)}) : {', '.join(CONDITIONERS)}")
P("   B34: no conditioner is an anchor, so every (item, conditioner) triple carries ALL THREE")
P("   anchors by construction and the rule selects the same members in every cell.")


def ucorr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 10 or x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def wcorr(x, y, w):
    return harness.Findex.weighted_corr(pd.Series(x), pd.Series(y), pd.Series(w))[0]


def neff(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def partial(r_ia, r_ic, r_ac):
    den = np.sqrt(max((1 - r_ic ** 2) * (1 - r_ac ** 2), 0.0))
    return np.nan if den < 1e-12 else (r_ia - r_ic * r_ac) / den


def spearman(a, b):
    a, b = pd.Series(a), pd.Series(b)
    m = a.notna() & b.notna()
    if m.sum() < 3:
        return np.nan
    ra, rb = a[m].rank(), b[m].rank()
    if ra.std() == 0 or rb.std() == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def partial_spearman(y, x, z):
    """rho(y, x | z), on ranks."""
    r_yx, r_yz, r_xz = spearman(y, x), spearman(y, z), spearman(x, z)
    if any(pd.isna(v) for v in (r_yx, r_yz, r_xz)):
        return np.nan
    den = np.sqrt(max((1 - r_yz ** 2) * (1 - r_xz ** 2), 0.0))
    return np.nan if den < 1e-12 else (r_yx - r_yz * r_xz) / den


# ------------------------------------------------------------------ the grid
P("")
P("-" * 118)
P("THE GRID -- one fixed economy set per (item, conditioner) triple, identical across anchors")
P("-" * 118)
rows, drops = [], []
maxerr = 0.0
for item, cond in itertools.product(fam, CONDITIONERS):
    if cond == item:
        drops.append((item, cond, "conditioner is the item"))
        continue
    d = d24.dropna(subset=[item, cond] + ANCHORS + ["pop_adult"]).set_index("countrynewwb")
    if len(d) < FLOOR:
        drops.append((item, cond, f"fixed triple set n={len(d)} < floor {FLOOR}"))
        continue
    w = d["pop_adult"].values
    xi, xc = d[item].values, d[cond].values
    r_ic_w, r_ic_u = wcorr(xi, xc, w), ucorr(xi, xc)
    for a in ANCHORS:
        xa = d[a].values
        r_ia_w, r_ia_u = wcorr(xi, xa, w), ucorr(xi, xa)
        r_ac_w, r_ac_u = wcorr(xa, xc, w), ucorr(xa, xc)
        p_w, p_u = partial(r_ia_w, r_ic_w, r_ac_w), partial(r_ia_u, r_ic_u, r_ac_u)
        rows.append({"item": item, "cond": cond, "anchor": a, "n": len(d),
                     "neff": neff(w),
                     "r_ia_w": r_ia_w, "r_ic_w": r_ic_w, "r_ac_w": r_ac_w, "r_p_w": p_w,
                     "r_ia_u": r_ia_u, "r_ic_u": r_ic_u, "r_ac_u": r_ac_u, "r_p_u": p_u,
                     "shrink_w": abs(r_ia_w) - abs(p_w), "shrink_u": abs(r_ia_u) - abs(p_u),
                     "ret_w": p_w / r_ia_w if r_ia_w else np.nan,
                     "ret_u": p_u / r_ia_u if r_ia_u else np.nan})
D = pd.DataFrame(rows)
P(f"   cells : {len(D)}  ({D['item'].nunique()} items x {D['cond'].nunique()} conditioners x "
  f"{len(ANCHORS)} anchors)")
P(f"   triples (item x conditioner) : {D.groupby(['item', 'cond']).ngroups}")
P(f"   dropped : {len(drops)} (every reason COMPUTED, B30 clause 2)")
dr = pd.DataFrame(drops, columns=["item", "cond", "why"]) if drops else pd.DataFrame()
if len(dr):
    for why, k in dr["why"].str.replace(r"n=\d+", "n=<floor", regex=True).value_counts().items():
        P(f"      {why:<48} {k}")
    P(f"      conditioners losing triples: "
      + ", ".join(f"{c} {k}" for c, k in dr["cond"].value_counts().items()))
P(f"   economy-set size across cells: min {D['n'].min()}  median {D['n'].median():.0f}  "
  f"max {D['n'].max()}")
P(f"   Kish neff across cells       : min {D['neff'].min():.2f}  median {D['neff'].median():.2f}  "
  f"max {D['neff'].max():.2f}   || PARENT FRAME pan_dev 2024 neff "
  f"{neff(d24.dropna(subset=['pop_adult'])['pop_adult'].values):.2f} (B25)")

# (iv) the algebraic control, done properly: weighted residualisation vs the closed form
P("")
P("   (iv) ALGEBRAIC CONTROL (a correctness check on the implementation, not a result):")
errs = []
for _, r in D.sample(min(60, len(D)), random_state=7).iterrows():
    d = d24.dropna(subset=[r["item"], r["cond"]] + ANCHORS + ["pop_adult"])
    xi, xa, xc = d[r["item"]].values, d[r["anchor"]].values, d[r["cond"]].values
    bi = np.polyfit(xc, xi, 1)
    ba = np.polyfit(xc, xa, 1)
    direct = ucorr(xi - np.polyval(bi, xc), xa - np.polyval(ba, xc))
    errs.append(abs(direct - r["r_p_u"]))
P(f"      unweighted partial reproduced by direct residualisation on 60 sampled cells: "
  f"max |diff| {max(errs):.2e}")

# ------------------------------------------------------------------ PRIMARY L1
P("")
P("-" * 118)
P("PRIMARY L1 -- the ANCHOR main effect (B39's named term).  Within a triple r_ic is CONSTANT.")
P(f"Registered: mean within-triple Spearman(|r_ac|, shrink) >= +{L1_BAR:.2f}, SIGN POSITIVE (B15).")
P(f"Eligibility registered in advance: |r_ia| >= {RIA_FLOOR} at ALL THREE anchors.")
P("-" * 118)
l1 = {}
for lens in ("w", "u"):
    sp, elig_keys = [], []
    for (item, cond), g in D.groupby(["item", "cond"]):
        if len(g) < 3 or (g[f"r_ia_{lens}"].abs() < RIA_FLOOR).any():
            continue
        s = spearman(g[f"r_ac_{lens}"].abs().values, g[f"shrink_{lens}"].values)
        if pd.isna(s):
            continue
        sp.append(s)
        elig_keys.append((item, cond))
    sp = np.array(sp)
    boot = np.array([np.mean(RNG.choice(sp, len(sp), replace=True)) for _ in range(NBOOT)]) \
        if len(sp) else np.array([np.nan])
    ci = np.nanpercentile(boot, [2.5, 97.5])
    l1[lens] = {"sp": sp, "keys": elig_keys, "mean": float(np.mean(sp)) if len(sp) else np.nan,
                "ci": ci}
    P(f"   lens r_{lens}:  eligible triples {len(sp)} of {D.groupby(['item', 'cond']).ngroups}"
      f"   (dropped for |r_ia| < {RIA_FLOOR} at some anchor: "
      f"{D.groupby(['item', 'cond']).ngroups - len(sp)})")
    if len(sp):
        P(f"      AGGREGATOR NAMED (B33) = MEAN : {np.mean(sp):+.4f}   bar +{L1_BAR:.2f}   "
          f"{'PASS' if np.mean(sp) >= L1_BAR else 'FAIL'}")
        P(f"      magnitude-sensitive companions: median {np.median(sp):+.4f}   "
          f"min {np.min(sp):+.4f}   max {np.max(sp):+.4f}")
        P(f"      cell-level pass share (Spearman = +1.0)   : "
          f"{float(np.mean(sp >= 0.999)):.4f}  ({int((sp >= 0.999).sum())} of {len(sp)})")
        P(f"      share with Spearman > 0                   : {float(np.mean(sp > 0)):.4f}")
        P(f"      2,000-draw bootstrap over TRIPLES, 95%    : [{ci[0]:+.4f}, {ci[1]:+.4f}]   "
          f"draws clearing the bar {float(np.mean(boot >= L1_BAR)):.4f}")

# ------------------------------------------------------------------ PRIMARY L2
P("")
P("-" * 118)
P('PRIMARY L2 -- the word "ALONE".  Registered: sp_A - sp_C >= 0, SIGN POSITIVE (B15).')
P("-" * 118)
l2 = {}
for lens in ("w", "u"):
    g = D.dropna(subset=[f"shrink_{lens}", f"r_ac_{lens}", f"r_ic_{lens}"])
    y = g[f"shrink_{lens}"].values
    xa = g[f"r_ac_{lens}"].abs().values
    xc = g[f"r_ic_{lens}"].abs().values
    sp_A = partial_spearman(y, xa, xc)
    sp_C = partial_spearman(y, xc, xa)
    marg_A, marg_C = spearman(y, xa), spearman(y, xc)
    items = g["item"].values
    uniq = np.array(sorted(set(items)))
    bd = []
    for _ in range(NBOOT):
        pick = RNG.choice(uniq, len(uniq), replace=True)
        idx = np.concatenate([np.where(items == p)[0] for p in pick])
        bd.append(partial_spearman(y[idx], xa[idx], xc[idx])
                  - partial_spearman(y[idx], xc[idx], xa[idx]))
    bd = np.array(bd, dtype=float)
    ci = np.nanpercentile(bd, [2.5, 97.5])
    l2[lens] = {"sp_A": sp_A, "sp_C": sp_C, "diff": sp_A - sp_C, "ci": ci}
    P(f"   lens r_{lens}:  cells {len(g)}")
    P(f"      marginal Spearman(shrink, |r_ac|) {marg_A:+.4f}   "
      f"Spearman(shrink, |r_ic|) {marg_C:+.4f}")
    P(f"      sp_A = rho(shrink, |r_ac| . |r_ic|) : {sp_A:+.4f}")
    P(f"      sp_C = rho(shrink, |r_ic| . |r_ac|) : {sp_C:+.4f}")
    P(f"      sp_A - sp_C                         : {sp_A - sp_C:+.4f}   bar >= 0   "
      f"{'PASS' if sp_A - sp_C >= 0 else 'FAIL'}")
    P(f"      2,000-draw ITEM-CLUSTERED bootstrap, 95% : [{ci[0]:+.4f}, {ci[1]:+.4f}]   "
      f"draws >= 0: {float(np.nanmean(bd >= 0)):.4f}")

# ------------------------------------------------------------------ B39 decomposition
P("")
P("-" * 118)
P("B39 -- variance decomposition of `shrink` over the balanced sub-grid")
P("-" * 118)
comp = D.groupby(["item", "cond"]).filter(lambda g: len(g) == len(ANCHORS))
piv = comp.pivot_table(index=["item", "cond"], columns="anchor", values="shrink_w")
full_items = [i for i in fam if (piv.reset_index()["item"] == i).sum() == len(CONDITIONERS)]
bal = comp[comp["item"].isin(full_items)]
P(f"   balanced sub-grid: {bal['item'].nunique()} items x {bal['cond'].nunique()} conditioners x "
  f"{len(ANCHORS)} anchors = {len(bal)} cells")
for lens in ("w", "u"):
    y = bal[f"shrink_{lens}"].values
    gm = y.mean()
    sst = ((y - gm) ** 2).sum()
    terms = {}
    for name, keys in (("item", ["item"]), ("cond", ["cond"]), ("anchor", ["anchor"]),
                       ("item x cond", ["item", "cond"]), ("item x anchor", ["item", "anchor"]),
                       ("cond x anchor", ["cond", "anchor"])):
        mu = bal.groupby(keys)[f"shrink_{lens}"].transform("mean").values
        terms[name] = ((mu - gm) ** 2).sum() / sst
    # two-way terms above are main+interaction; subtract mains for the pure interaction
    pure = {"item x cond": terms["item x cond"] - terms["item"] - terms["cond"],
            "item x anchor": terms["item x anchor"] - terms["item"] - terms["anchor"],
            "cond x anchor": terms["cond x anchor"] - terms["cond"] - terms["anchor"]}
    P(f"   lens r_{lens}:  SS total {sst:.4f}   grand mean shrink {gm:+.4f}")
    P(f"      main effects   item {terms['item']:.4f}   conditioner {terms['cond']:.4f}   "
      f"ANCHOR {terms['anchor']:.4f}")
    P(f"      interactions   item x cond {pure['item x cond']:+.4f}   "
      f"item x anchor {pure['item x anchor']:+.4f}   cond x anchor {pure['cond x anchor']:+.4f}")

# ------------------------------------------------------------------ context, earning nothing
P("")
P("-" * 118)
P("CONTEXT, EARNING NOTHING (B26) -- what E82 and U48 published, beside this grid's answer")
P("-" * 118)
P("   E82 (agenda item 37.2), three points on the `con1` routing rate:")
P("      r(account_t_d, con1) -0.0142  ->  shrink +0.0599, retention  1.4143")
P("      r(save_any_t_d, con1) +0.4035 ->  loses 2 of 5 cells")
P("      r(g20_any, con1)     +0.5631  ->  class_loss 1.0000, all 13 cells")
P("   U48 (agenda item 40.5), retention vs |r(anchor, asked-set)| across 21 micro items:")
P("      Spearman -0.6726 (g20_any) / -0.4297 (account_t_d) / -0.0239 (save_any_t_d)")
P("   Both readings order the ANCHOR term correctly.  Neither computed r_ic.  This grid's own")
P("   r_ic spread is printed below, because it is the quantity the two readings held fixed:")
for lens in ("w", "u"):
    v = D[f"r_ic_{lens}"].abs()
    P(f"      |r_ic_{lens}| across {len(v)} cells: min {v.min():.4f}  p25 {v.quantile(.25):.4f}  "
      f"median {v.median():.4f}  p75 {v.quantile(.75):.4f}  max {v.max():.4f}")

# ------------------------------------------------------------------ verdict
P("")
P("=" * 118)
pass_l1 = all(pd.notna(l1[x]["mean"]) and l1[x]["mean"] >= L1_BAR for x in ("w", "u"))
pass_l2 = all(pd.notna(l2[x]["diff"]) and l2[x]["diff"] >= 0 for x in ("w", "u"))
P(f"L1 (anchor main effect, mean within-triple Spearman >= +{L1_BAR:.2f}, both lenses): "
  f"{'PASS' if pass_l1 else 'FAIL'}"
  f"   [r_w {l1['w']['mean']:+.4f}, r_u {l1['u']['mean']:+.4f}]")
P(f'L2 ("ALONE": sp_A - sp_C >= 0, both lenses): {"PASS" if pass_l2 else "FAIL"}'
  f"   [r_w {l2['w']['diff']:+.4f}, r_u {l2['u']['diff']:+.4f}]")
if pass_l1 and pass_l2:
    P("VERDICT: KEEP.  Item 37.2 is confirmed: the shrink is predicted by the anchor term, and the")
    P("anchor term carries at least as much as the item term.")
else:
    P("VERDICT: DISCARD as registered.  Under B31 the passing leg is a DESCRIPTION of its own")
    P("margin and earns nothing toward item 37.2, which required BOTH.")
P("=" * 118)

D.to_csv("e88_grid.csv", index=False)
pd.DataFrame({"triple": [f"{i}|{c}" for i, c in l1["w"]["keys"]],
              "spearman_w": l1["w"]["sp"]}).to_csv("e88_l1_triples.csv", index=False)
P("committed artifacts: e88_grid.csv, e88_l1_triples.csv")

txt = "\n".join(out)
print(txt)
open("e88_run.txt", "w").write(txt + "\n")
