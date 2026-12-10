"""U48 (registered 2026-09-24) -- THE REPAIRED U47.  The untouched micro columns, screened.

U47 returned `inconclusive`: its scope clause ran `coverage.py`'s usage detector against the ledger
text AT HEAD, and this cycle's own pre-registration names the 23 columns, so the detector reported
192 of 192 micro columns touched and the family was empty.  NO OUTCOME WAS SEEN, so a repair in the
same cycle is admissible (E84 -> E85 precedent).

THE ONE CHANGE, clause 0: the detector runs against the ledger text at git revision GATE_REV --
the last commit BEFORE this cycle's pre-registration, i.e. exactly the corpus the B1 gate saw.
`coverage.py` is imported unmodified; only the corpus changes.  A printed cross-check against the
34 columns the gate recorded is part of the registration.

Registered in RESEARCH_LOG.md BEFORE any rate was correlated with anything in this file.

B2 thin cell: the micro `fin` catch-all at 17 of 38 columns used = 44.7%, the thinnest micro
module, 23 columns with zero ledger mentions. Pays B17.

U47x is EXPLORATORY and earns nothing: value sets, detected coding scheme and affirmative code
(B30), denominators, per-economy asked share, M2 economy counts, country-file twin availability.
No correlation and no class is computed in U47x.

U47 is the registered four-way orientation screen (Documentation obligation 2) with a prospective
B42 leg -- the class must survive partialling out the item's own asked-set rate.

OBJECT MEASURED (B22): CROSS-ECONOMY VARIATION.  Single wave (2024), cross-sectional, no trend
language.  Subject parent NONE (module opening); U26x/U26 and E82 declared METHOD, not lineage.
"""
import subprocess

import numpy as np
import pandas as pd

import coverage as cov
from micro import Micro, COUNTRY_CSV

out = []
P = out.append

ANCHORS_PRIMARY = ["g20_any", "account_t_d"]
ANCHOR_THIRD = "save_any_t_d"
ANCHORS = ANCHORS_PRIMARY + [ANCHOR_THIRD]
M2_MIN = 100
MIN_ECON = 30
MAX_VALUES = 6
NBOOT = 2000
BH_Q = 0.10
PARTIAL_BAR = 0.30
RNG = np.random.default_rng(20260924)
GATE_REV = "94e541d"
GATE_LIST = ["fin2", "fin3", "fin4", "fin7", "fin8", "fin11_0", "fin11_1",
             "fin14c", "fin15", "fin16", "fin18", "fin19", "fin20", "fin21",
             "fin23", "fin26b", "fin27", "fin35", "fin36", "fin36a", "fin40",
             "fin41", "fin41a", "fin45", "con19", "con22", "con31c", "con31d",
             "con31f", "con31g", "fin48b", "fin49b", "fin49c", "fin49e"]
NAME_FIX = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}

# the 10 untouched micro columns excluded with the reason declared at registration
CON_SHAFT = ["con19", "con22", "con31c", "con31d", "con31f", "con31g",
             "fin48b", "fin49b", "fin49c", "fin49e"]


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    x, y, w = np.asarray(x, float), np.asarray(y, float), np.asarray(w, float)
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(w) & (w > 0)
    x, y, w = x[ok], y[ok], w[ok]
    if len(x) < 10:
        return np.nan, len(x)
    mx = np.average(x, weights=w)
    my = np.average(y, weights=w)
    cxy = np.average((x - mx) * (y - my), weights=w)
    vx = np.average((x - mx) ** 2, weights=w)
    vy = np.average((y - my) ** 2, weights=w)
    if vx <= 0 or vy <= 0:
        return np.nan, len(x)
    return float(cxy / np.sqrt(vx * vy)), len(x)


def klass(rw, ru):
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
    a, b = one(rw), one(ru)
    return a if a == b else "mixed-lens"


def partial(r_ia, r_ic, r_ac):
    d = (1 - r_ic ** 2) * (1 - r_ac ** 2)
    if not np.isfinite(d) or d <= 1e-12:
        return np.nan
    return float((r_ia - r_ic * r_ac) / np.sqrt(d))


def bh(pvals, q):
    """Benjamini-Hochberg: returns the set of indices rejected at level q."""
    idx = np.argsort(pvals)
    m = len(pvals)
    rej = set()
    for k, i in enumerate(idx, start=1):
        if pvals[i] <= q * k / m:
            rej = set(idx[:k])
    return rej


mi = Micro()
df = mi.df
c = pd.read_csv(COUNTRY_CSV, low_memory=False)
c24 = c[(c["year"] == 2024) & (c["group"] == "all")].set_index("countrynewwb")
pop = c24["pop_adult"].dropna()

# =================================================================== U47x
P("=" * 118)
P("U48x -- EXPLORATORY structural mapping pass on the UNTOUCHED micro columns (REPAIRED SCOPE)")
P("Structure only: NO correlation, NO class.  Earns nothing.")
P("=" * 118)

P("")
P("-" * 118)
P(f"CLAUSE 0 (THE REPAIR) -- the usage detector reads the ledger at git revision {GATE_REV},")
P("the last commit BEFORE this cycle's pre-registration.  coverage.py itself is UNMODIFIED.")
P("-" * 118)
parts = []
for _f in cov.LEDGER_FILES:
    parts.append(subprocess.run(["git", "show", f"{GATE_REV}:05_AutoResearch/{_f}"],
                                capture_output=True, text=True, check=True).stdout)
text = "\n".join(parts)
head_text = cov._ledger_text()
P(f"   ledger corpus at {GATE_REV}: {len(text):,} characters "
  f"({', '.join(cov.LEDGER_FILES)})")
P(f"   ledger corpus at HEAD      : {len(head_text):,} characters "
  f"(+{len(head_text)-len(text):,}, this cycle's own pre-registration)")
skip = {"economy", "economycode", "wgt", "year", "wpid_random", "pop_adult", "regionwb"}
allcols = [x for x in df.columns if x not in skip]
used = cov._used_columns(text, allcols)
untouched = [x for x in allcols if x not in used]
P(f"   micro columns (excluding ids/weights)                    : {len(allcols)}")
P(f"   touched by the ledger at {GATE_REV}                        : {len(used)} "
  f"({len(used)/len(allcols):.1%})")
P(f"   UNTOUCHED                                                : {len(untouched)}")
P(f"   touched at HEAD (the defect U47 hit)                     : "
  f"{len(cov._used_columns(head_text, allcols))} of {len(allcols)}")
missing = sorted(set(GATE_LIST) - set(untouched))
extra = sorted(set(untouched) - set(GATE_LIST))
P("")
P("   REGISTERED CROSS-CHECK against the 34 columns the B1 gate recorded:")
P(f"      in the gate list and not returned : {len(missing)}  {missing if missing else ''}")
P(f"      returned and not in the gate list : {len(extra)}  {extra if extra else ''}")
XCHECK = (not missing) and (not extra)
P(f"      -> {'MATCH -- the repair reproduces the gate exactly' if XCHECK else 'MISMATCH'}")
if not XCHECK:
    P("")
    P("   CROSS-CHECK FAILED.  U48 is INCONCLUSIVE as registered; no repair is attempted further.")
    txt = "\n".join(out)
    print(txt)
    open("u48_run.txt", "w").write(txt + "\n")
    raise SystemExit
P("")
from collections import Counter as _C
_mods = _C(cov._module_of(x) for x in untouched)
P("   module composition of the 34 (the arithmetic correction the registration declared):")
for _m, _k in sorted(_mods.items(), key=lambda z: -z[1]):
    P(f"      {_m:<10} {_k}")
P(f"   EXCLUDED with the reason declared at registration         : "
  f"{len([x for x in untouched if x in CON_SHAFT])}")
P(f"      {', '.join([x for x in untouched if x in CON_SHAFT])}")
P("      (the `con` routing-fork and digital-risk families E82/U45/U46/E83 have just worked;")
P("       B3's breadth purpose is not served by re-entering them)")
scope = [x for x in untouched if x not in CON_SHAFT]
P(f"   U48 SCOPE                                                : {len(scope)} columns")
P(f"      {', '.join(scope)}")

P("")
P("-" * 118)
P("B30 -- value set, detected scheme, affirmative code, denominator, asked share, M2 economies")
P("-" * 118)
P(f"{'col':<12} {'n_nonmiss':>9} {'n_econ':>6} {'M2 econ':>7} {'ask_med%':>8} "
  f"{'distinct':>8} {'scheme':<14} {'aff':>3} {'aff%':>6} {'twin':>5}  values")
struct = {}
for col in scope:
    s = df[col]
    nn = int(s.notna().sum())
    vals = sorted(pd.unique(s.dropna()))
    ec = df[s.notna()]["economy"].nunique()
    per = df.groupby("economy")[col].apply(lambda z: int(z.notna().sum()))
    m2 = int((per >= M2_MIN).sum())
    ask = df.groupby("economy")[col].apply(lambda z: 100.0 * z.notna().mean())
    ask_med = float(ask[ask > 0].median()) if (ask > 0).any() else np.nan
    integer = all(float(v).is_integer() for v in vals) if vals else False
    if not vals:
        scheme, aff = "EMPTY", None
    elif not integer or len(vals) > MAX_VALUES:
        scheme, aff = "CONTINUOUS/MULTI", None
    elif set(int(v) for v in vals) <= {1, 2, 3, 4, 5} and 1 in [int(v) for v in vals] \
            and 2 in [int(v) for v in vals]:
        scheme, aff = "findex 1=yes 2=no", 1
    elif set(int(v) for v in vals) <= {0, 1}:
        scheme, aff = "0/1 indicator", 1
    else:
        scheme, aff = "UNRECOGNISED", None
    affpct = (100.0 * float((s == aff).sum()) / nn) if (aff is not None and nn) else np.nan
    twin = col in c24.columns
    struct[col] = dict(n=nn, vals=vals, econ=ec, m2=m2, ask=ask_med, scheme=scheme,
                       aff=aff, affpct=affpct, twin=twin)
    P(f"{col:<12} {nn:>9} {ec:>6} {m2:>7} "
      f"{(f'{ask_med:.1f}' if pd.notna(ask_med) else '-'):>8} {len(vals):>8} {scheme:<14} "
      f"{(str(aff) if aff is not None else '-'):>3} "
      f"{(f'{affpct:.1f}' if pd.notna(affpct) else '-'):>6} "
      f"{('yes' if twin else 'no'):>5}  "
      + ", ".join(str(int(v)) if float(v).is_integer() else f"{v:g}" for v in vals[:8])
      + (" ..." if len(vals) > 8 else ""))
P("")
P("   'ask_med%' is the median over economies that field the column of the share of that economy's")
P("   respondents for whom it is non-missing -- the asked-set rate the B42 leg partials out.")
P("   'twin' = a country-file column of the SAME NAME exists (M3 is then available).")
P("   U48x ENDS HERE.  Nothing above is an outcome and no status rests on it.")

# =================================================================== U47
P("")
P("=" * 118)
P("U48 -- REGISTERED four-way orientation screen, with a PROSPECTIVE B42 LEG")
P(f"pan_dev-free frame: the 2024 country file's group=='all' rows.  Anchors {ANCHORS}")
P(f"(primary {ANCHORS_PRIMARY}; {ANCHOR_THIRD} reported under B38).")
P("OBJECT MEASURED (B22): CROSS-ECONOMY VARIATION.  Single wave, cross-sectional.")
P("=" * 118)

P("")
P("-" * 118)
P("FAMILY -- three eligibility clauses, drop reason COMPUTED per column (B30 clause 2)")
P("-" * 118)
anchor_ok = set(c24.dropna(subset=ANCHORS + ["pop_adult"]).index)
P(f"   economies carrying all three anchors and pop_adult in 2024 : {len(anchor_ok)}")

eligible, dropped = [], []
for col in scope:
    st = struct[col]
    if st["aff"] is None:
        dropped.append((col, f"clause 1: scheme {st['scheme']}, {len(st['vals'])} distinct values"))
        continue
    per = df.groupby("economy")[col].apply(lambda z: int(z.notna().sum()))
    m2econ = set(per[per >= M2_MIN].index)
    if len(m2econ) < MIN_ECON:
        dropped.append((col, f"clause 2: {len(m2econ)} economies at n>={M2_MIN} < {MIN_ECON}"))
        continue
    mapped = {e: NAME_FIX.get(e, e) for e in m2econ}
    fixed = sorted({v for v in mapped.values() if v in anchor_ok})
    if len(fixed) < MIN_ECON:
        dropped.append((col, f"clause 3: {len(fixed)} economies after the anchor intersection "
                             f"< {MIN_ECON}"))
        continue
    eligible.append((col, m2econ, fixed))
P(f"   ELIGIBLE                                                   : {len(eligible)} columns")
P(f"      {', '.join(x[0] for x in eligible)}")
P(f"   DROPPED, with the reason computed                           : {len(dropped)}")
for col, why in dropped:
    P(f"      {col:<12} {why}")

if not eligible:
    P("")
    P("NO COLUMN IS ELIGIBLE.  DISCARD ON COVERAGE as registered.")
    txt = "\n".join(out)
    print(txt)
    open("u48_run.txt", "w").write(txt + "\n")
    raise SystemExit

# ------------------------------------------------------------------ per-economy rates
P("")
P("-" * 118)
P("THE STATISTIC -- per-economy weighted share of the affirmative code over the column's OWN")
P("non-missing denominator (agenda item 9.1 / U26 precedent).  The {1,2}-only denominator is a")
P("declared COMPANION and decides nothing.  B34: the economy set is fixed per ITEM and held")
P("identical across all three anchors.")
P("-" * 118)


def rates(col, aff, m2econ):
    own, core, ask = {}, {}, {}
    for e, g in df[df["economy"].isin(m2econ)].groupby("economy"):
        key = NAME_FIX.get(e, e)
        v, w = g[col], g["wgt"]
        m = v.notna() & w.notna()
        if m.sum() == 0:
            continue
        own[key] = 100.0 * float(np.average((v[m] == aff).astype(float), weights=w[m]))
        m2 = m & v.isin([1, 2])
        if m2.sum() > 0:
            core[key] = 100.0 * float(np.average((v[m2] == aff).astype(float), weights=w[m2]))
        wa = g["wgt"].notna()
        ask[key] = 100.0 * float(np.average(m[wa].astype(float), weights=g["wgt"][wa]))
    return pd.Series(own), pd.Series(core), pd.Series(ask)


cells, itemsum = [], []
for col, m2econ, fixed in eligible:
    aff = struct[col]["aff"]
    own, core, ask = rates(col, aff, m2econ)
    idx = [e for e in fixed if e in own.index]
    if len(idx) < MIN_ECON:
        dropped.append((col, f"clause 3 (post-rate): {len(idx)} economies"))
        continue
    x = own.loc[idx]
    xc = core.reindex(idx)
    a_rate = ask.loc[idx]
    w = pop.loc[idx]
    u = pd.Series(1.0, index=idx)
    row = {"item": col, "n": len(idx), "neff": kish(w.values), "econ": idx,
           "ask_med": float(a_rate.median()), "rate_med": float(x.median())}
    for anc in ANCHORS:
        y = (c24.loc[idx, anc] * 100.0)
        rw, _ = wcorr(x, y, w)
        ru, _ = wcorr(x, y, u)
        # B42 leg: partial out the item's own asked-set rate
        r_ic_w, _ = wcorr(x, a_rate, w)
        r_ac_w, _ = wcorr(y, a_rate, w)
        r_ic_u, _ = wcorr(x, a_rate, u)
        r_ac_u, _ = wcorr(y, a_rate, u)
        pw = partial(rw, r_ic_w, r_ac_w)
        pu = partial(ru, r_ic_u, r_ac_u)
        # companion on the {1,2}-only denominator
        cw, _ = wcorr(xc, y, w) if xc.notna().sum() >= 10 else (np.nan, 0)
        cu, _ = wcorr(xc, y, u) if xc.notna().sum() >= 10 else (np.nan, 0)
        row[anc] = {"r_w": rw, "r_u": ru, "klass": klass(rw, ru),
                    "par_w": pw, "par_u": pu, "klass_par": klass(pw, pu),
                    "r_ic_w": r_ic_w, "r_ac_w": r_ac_w,
                    "core_w": cw, "core_u": cu, "klass_core": klass(cw, cu),
                    "x": x, "y": y, "w": w}
    cells.append(row)

P(f"   cells computed: {len(cells)} items x {len(ANCHORS)} anchors = {len(cells)*len(ANCHORS)}")
P("")
P(f"{'item':<12} {'n':>3} {'neff':>6} {'ask%':>6} {'rate%':>6} "
  + "  ".join(f"{a[:11]:>11} {'cls':>5}" for a in ANCHORS))
for r in sorted(cells, key=lambda z: z[ANCHORS_PRIMARY[0]]["r_w"]):
    line = f"{r['item']:<12} {r['n']:>3} {r['neff']:>6.2f} {r['ask_med']:>6.1f} {r['rate_med']:>6.1f} "
    for a in ANCHORS:
        d = r[a]
        line += f"  {d['r_w']:>+6.3f}/{d['r_u']:>+5.3f} {d['klass'][:5]:>5}"
    P(line)

# ------------------------------------------------------------------ SECONDARY 1
P("")
P("-" * 118)
P("SECONDARY 1 (no bar) -- the four-way class distribution per anchor, and ANCHOR-SPECIFIC classes")
P("-" * 118)
from collections import Counter
for a in ANCHORS:
    cnt = Counter(r[a]["klass"] for r in cells)
    P(f"   {a:<15} " + "  ".join(f"{k} {v}" for k, v in sorted(cnt.items())))
P("")
P("   B38: a class held against only ONE anchor is ANCHOR-SPECIFIC and earns no keep.")
for r in cells:
    ks = [r[a]["klass"] for a in ANCHORS]
    if len(set(ks)) > 1:
        P(f"      {r['item']:<12} " + " | ".join(f"{a}:{k}" for a, k in zip(ANCHORS, ks))
          + "   ANCHOR-SPECIFIC")
shared = [r for r in cells if len(set(r[a]["klass"] for a in ANCHORS)) == 1]
P(f"   items whose class is SHARED across all three anchors: {len(shared)} of {len(cells)}")

# ------------------------------------------------------------------ SECONDARY 3 (B41)
P("")
P("-" * 118)
P("SECONDARY 3 (no bar) -- B41's TWO MANDATORY COMPANIONS on the cross-anchor agreement rate")
P("-" * 118)
pairs = [(ANCHORS[i], ANCHORS[j]) for i in range(len(ANCHORS)) for j in range(i + 1, len(ANCHORS))]
tot = agr = allmix = 0
clean_tot = clean_agr = 0
for r in cells:
    for a, b in pairs:
        ka, kb = r[a]["klass"], r[b]["klass"]
        tot += 1
        if ka == kb:
            agr += 1
            if ka == "mixed-lens":
                allmix += 1
        if ka != "mixed-lens" and kb != "mixed-lens":
            clean_tot += 1
            if ka == kb:
                clean_agr += 1
P(f"   agree_anchor over all {tot} item x anchor-pair triples : {agr} = {agr/tot:.4f}")
P(f"   B41 (i)  of those agreements, BOTH cells `mixed-lens` : {allmix} of {agr} = "
  f"{(allmix/agr if agr else float('nan')):.4f}   ({allmix/tot:.4f} of all triples)")
P(f"   B41 (ii) agree_anchor with `mixed-lens` cells EXCLUDED: {clean_agr} of {clean_tot} = "
  f"{(clean_agr/clean_tot if clean_tot else float('nan')):.4f}")
P("   `mixed-lens` is an ABSORBING class: two cells that both fail lens agreement count as")
P("   agreeing though they share nothing but instability.")

# ------------------------------------------------------------------ PRIMARY
P("")
P("=" * 118)
P("REGISTERED PRIMARY -- KEEP requires ALL FIVE legs on the SAME item.  SIGN REGISTERED NEGATIVE.")
P("=" * 118)
cand = [r for r in cells if all(r[a]["klass"] == "counter-moving" for a in ANCHORS_PRIMARY)]
P(f"   LEG 1  counter-moving on BOTH lenses against BOTH primary anchors "
  f"(B23 depth {len(cells)} items tested): {len(cand)}")
if not cand:
    wrongsign = [r for r in cells
                 if all(r[a]["klass"] == "aligned" for a in ANCHORS_PRIMARY)]
    P("      (none)")
    P(f"   B15: items of the RIGHT MAGNITUDE and the WRONG SIGN (aligned on both primary "
      f"anchors): {len(wrongsign)}")
    for r in wrongsign:
        P(f"      {r['item']:<12} " + "  ".join(
            f"{a}:{r[a]['r_w']:+.3f}/{r[a]['r_u']:+.3f}" for a in ANCHORS_PRIMARY)
          + "   REPORTED AS THE OPPOSITE PATTERN, counts toward nothing")
    strongest = min(cells, key=lambda z: z[ANCHORS_PRIMARY[0]]["r_w"])
    P("")
    P(f"   most negative cell at {ANCHORS_PRIMARY[0]}: {strongest['item']} at "
      f"{strongest[ANCHORS_PRIMARY[0]]['r_w']:+.4f} / "
      f"{strongest[ANCHORS_PRIMARY[0]]['r_u']:+.4f} "
      f"({strongest[ANCHORS_PRIMARY[0]]['klass']})")
else:
    for r in cand:
        P(f"      {r['item']}")

# legs 2-5 on every leg-1 survivor (and, reported only, on the most negative cell)
def legs_report(r, earning):
    tag = "" if earning else "   [REPORTED ONLY -- fails leg 1, earns nothing]"
    P("")
    P(f"   --- {r['item']} (n={r['n']}, neff={r['neff']:.2f}){tag}")
    ok2 = ok3 = ok5 = True
    pv = {}
    for a in ANCHORS_PRIMARY:
        d = r[a]
        x, y, w = d["x"], d["y"], d["w"]
        top = w.sort_values(ascending=False).index[:5]
        keep = [e for e in x.index if e not in set(top)]
        rdt, _ = wcorr(x.loc[keep], y.loc[keep], w.loc[keep])
        e4 = abs(rdt) >= 0.5 * abs(d["r_w"]) and np.sign(rdt) == np.sign(d["r_w"])
        best, bname = 0.0, "-"
        for e in x.index:
            k = [z for z in x.index if z != e]
            ri, _ = wcorr(x.loc[k], y.loc[k], w.loc[k])
            if pd.notna(ri) and abs(ri - d["r_w"]) > abs(best):
                best, bname = ri - d["r_w"], e
        bs = []
        ix = np.arange(len(x))
        for _ in range(NBOOT):
            pick = RNG.choice(ix, len(ix), replace=True)
            rr, _ = wcorr(x.values[pick], y.values[pick], w.values[pick])
            if pd.notna(rr):
                bs.append(rr)
        bs = np.array(bs)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        excl = (lo > 0) or (hi < 0)
        pv[a] = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
        par_ok = abs(d["par_w"]) >= PARTIAL_BAR and abs(d["par_u"]) >= PARTIAL_BAR and \
            np.sign(d["par_w"]) == np.sign(d["r_w"]) and np.sign(d["par_u"]) == np.sign(d["r_u"])
        ok2 &= bool(e4); ok3 &= bool(excl); ok5 &= bool(par_ok)
        P(f"      {a:<15} r_w {d['r_w']:+.4f} r_u {d['r_u']:+.4f}  "
          f"LEG2 droptop5 {rdt:+.4f} (E4 retention {abs(rdt)/max(abs(d['r_w']),1e-9):.2f}) "
          f"-> {'PASS' if e4 else 'FAIL'}")
        P(f"      {'':<15} B12 largest LOO {bname} {best:+.4f}")
        P(f"      {'':<15} LEG3 bootstrap [{lo:+.4f}, {hi:+.4f}] p_boot {pv[a]:.4f} "
          f"-> {'PASS' if excl else 'FAIL'}")
        P(f"      {'':<15} LEG5 (B42) asked-set partial {d['par_w']:+.4f} / {d['par_u']:+.4f} "
          f"[r(item,ask) {d['r_ic_w']:+.3f}, r(anchor,ask) {d['r_ac_w']:+.3f}] "
          f"-> {'PASS' if par_ok else 'FAIL'}")
        P(f"      {'':<15} companion, {{1,2}}-only denominator: {d['core_w']:+.4f} / "
          f"{d['core_u']:+.4f} ({d['klass_core']})")
    return ok2, ok3, ok5, pv


P("")
P("-" * 118)
P("LEGS 2, 3, 5 (G6/E4/B12 · economy bootstrap · the prospective B42 partial)")
P("-" * 118)
results = {}
report_set = cand if cand else [min(cells, key=lambda z: z[ANCHORS_PRIMARY[0]]["r_w"])]
for r in report_set:
    results[r["item"]] = legs_report(r, earning=bool(cand))

# LEG 4 -- BH over the screen's own family, declared in advance
P("")
P("-" * 118)
P(f"LEG 4 -- BENJAMINI-HOCHBERG at q = {BH_Q:.2f} over the screen's OWN family, declared in advance")
P("-" * 118)
fam = []
for r in cells:
    for a in ANCHORS_PRIMARY:
        d = r[a]
        x, y, w = d["x"], d["y"], d["w"]
        bs = []
        ix = np.arange(len(x))
        for _ in range(500):
            pick = RNG.choice(ix, len(ix), replace=True)
            rr, _ = wcorr(x.values[pick], y.values[pick], w.values[pick])
            if pd.notna(rr):
                bs.append(rr)
        bs = np.array(bs)
        p = 2 * min((bs <= 0).mean(), (bs >= 0).mean()) if len(bs) else 1.0
        fam.append({"item": r["item"], "anchor": a, "r_w": d["r_w"], "p": max(p, 1.0 / 500)})
fam_df = pd.DataFrame(fam)
rej = bh(fam_df["p"].values, BH_Q)
fam_df["bh_reject"] = [i in rej for i in range(len(fam_df))]
P(f"   family size (item x primary anchor): {len(fam_df)} cells; "
  f"BH rejects {int(fam_df['bh_reject'].sum())} at q={BH_Q:.2f}")
P("   (500-draw economy bootstraps for the family-wide p; the primary's own cells use 2,000)")
for _, z in fam_df.sort_values("p").head(12).iterrows():
    P(f"      {z['item']:<12} {z['anchor']:<15} r_w {z['r_w']:+.4f}  p {z['p']:.4f}  "
      f"{'REJECTED' if z['bh_reject'] else 'not rejected'}")

# ------------------------------------------------------------------ SECONDARY 2 (M3)
P("")
P("-" * 118)
P("SECONDARY 2 (no bar) -- M3 where a country-file column of the SAME NAME exists (tol 1.0pp)")
P("-" * 118)
any_twin = False
for r in cells:
    col = r["item"]
    if col not in c24.columns:
        continue
    any_twin = True
    devs = []
    aff = struct[col]["aff"]
    own, _, _ = rates(col, aff, set(df["economy"].unique()))
    for e in own.index:
        cv = c24[col].get(e, np.nan)
        if pd.notna(cv):
            devs.append(abs(own[e] - cv * 100.0))
    if devs:
        P(f"   {col:<12} max |dev| {max(devs):.4f}pp over {len(devs)} economies -> "
          f"{'PASS' if max(devs) <= 1.0 else 'FAIL'}")
if not any_twin:
    P("   No eligible item has a country-file column of the same name -- M3 is UNAVAILABLE for")
    P("   every screened item, which is a property of the family and is stated rather than passed")
    P("   (B29's discipline applied to a gate).")

# ------------------------------------------------------------------ VERDICT
P("")
P("=" * 118)
P("VERDICT (rule fixed at registration)")
P("=" * 118)
keep = False
if cand:
    for r in cand:
        ok2, ok3, ok5, pv = results[r["item"]]
        ok4 = all(bool(fam_df[(fam_df["item"] == r["item"]) &
                              (fam_df["anchor"] == a)]["bh_reject"].iloc[0])
                  for a in ANCHORS_PRIMARY)
        allok = ok2 and ok3 and ok4 and ok5
        P(f"   {r['item']:<12} LEG1 PASS · LEG2 {'PASS' if ok2 else 'FAIL'} · "
          f"LEG3 {'PASS' if ok3 else 'FAIL'} · LEG4 {'PASS' if ok4 else 'FAIL'} · "
          f"LEG5 {'PASS' if ok5 else 'FAIL'}  ->  {'KEEP' if allok else 'fails'}")
        keep |= allok
else:
    P(f"   LEG 1 returns ZERO items: no untouched micro `fin` column is `counter-moving` on both")
    P(f"   lenses against both primary anchors.  Legs 2-5 cannot be satisfied.")
P("")
P(f"   -> {'KEEP' if keep else 'DISCARD'} as registered.")
P("   Descriptive cross-economy variation statement on the 2024 wave only (B22); no trend")
P("   language, nothing causal, no within-country position claim.")

rows = []
for r in cells:
    for a in ANCHORS:
        d = r[a]
        rows.append({"item": r["item"], "anchor": a, "n": r["n"], "neff": round(r["neff"], 3),
                     "ask_med": round(r["ask_med"], 3), "rate_med": round(r["rate_med"], 3),
                     "r_w": d["r_w"], "r_u": d["r_u"], "klass": d["klass"],
                     "par_w": d["par_w"], "par_u": d["par_u"], "klass_par": d["klass_par"],
                     "r_ic_w": d["r_ic_w"], "r_ac_w": d["r_ac_w"],
                     "core_w": d["core_w"], "core_u": d["core_u"], "klass_core": d["klass_core"]})
pd.DataFrame(rows).to_csv("u48_cells.csv", index=False)
pd.DataFrame([{"col": k, "n": v["n"], "n_econ": v["econ"], "m2_econ": v["m2"],
               "ask_med": v["ask"], "scheme": v["scheme"], "aff": v["aff"],
               "aff_pct": v["affpct"], "twin": v["twin"],
               "values": "|".join(str(x) for x in v["vals"])}
              for k, v in struct.items()]).to_csv("u48x_structure.csv", index=False)
fam_df.to_csv("u48_bh.csv", index=False)
P("")
P("Committed artifacts: u48x_structure.csv, u48_cells.csv, u48_bh.csv")

txt = "\n".join(out)
print(txt)
open("u48_run.txt", "w").write(txt + "\n")
