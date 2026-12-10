"""E83 -- do the FOUR established counter-moving margins survive the routing-rate partial
that retired the fifth class?

Registered 2026-09-23 in RESEARCH_LOG.md, BEFORE any partial correlation in this file was
computed.  Rule B42 (adopted 2026-09-23) falls due on every one of §8's margins; E82 ran the
same operation on the `con` block's arm B and 13 of 13 cells lost the class.

B26 asymmetry DECLARED IN ADVANCE: this file may write a DEMOTION and may NOT write a
PROMOTION.  A margin reading more counter-moving on the partial is reported and earns nothing.
"""
import numpy as np
import pandas as pd
import harness

out = []
P = out.append

ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
PRIMARY_ANCHOR = "g20_any"
FLOOR = 30
SHRINK_BAR = 0.00        # median shrink <= 0.00, registered sign NEGATIVE
LOSS_BAR = 0.25          # class_loss <= 0.25 (E82 arm B: 1.0000)
DEGEN_BAR = 0.95         # |r(anchor, base)| >= 0.95 -> DEGENERATE, excluded from primary
NBOOT = 2000
RNG = np.random.default_rng(20260923)

# ---------------------------------------------------------------- FAMILY (B32)
# base kind: "col" = a named published country column; "arith" = level/share (B35 DENOMINATOR)
PRIMARY_FAM = [
    ("fin34c",        "fin32",            "col",   "2026-08-26 / E76"),
    ("fin22d",        "borrow_any_t_d",   "col",   "E57 / E76"),
    ("fin32_n33_34c", "fin32_n33",        "col",   "E61 / E76"),
    ("fin31d",        "fin31d_s",         "arith", "E70x/E72x method (new to this family)"),
]
CONTROL_FAM = [
    ("fin34a",        "fin32",          "col"),
    ("fin34b",        "fin32",          "col"),
    ("fin32_n33_34a", "fin32_n33",      "col"),
    ("fin32_n33_34b", "fin32_n33",      "col"),
    ("fin31a",        "fin31a_s",       "arith"),
    ("fin31b",        "fin31b_s",       "arith"),
    ("fin22a",        "borrow_any_t_d", "col"),
    ("fin22g",        "borrow_any_t_d", "col"),
]

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()

P("=" * 108)
P("E83 -- THE ROUTING-RATE PARTIAL APPLIED TO THE FOUR ESTABLISHED COUNTER-MOVING MARGINS.")
P("Rule B42, adopted 2026-09-23.  pan_dev, group=='all', 2024 cross-section.")
P(f"Anchors {ANCHORS}; primary anchor {PRIMARY_ANCHOR} (the anchor all four classes were measured on).")
P("B26 DECLARED IN ADVANCE: demotion only.  A favourable reading is reported and earns nothing.")
P("B14/B16/B20-path NOT engaged (no delta, no long difference, no wave path).")
P("B20 DENOMINATOR clause IS engaged: every cell uses a fixed common set (item+anchor+base non-null).")
P("=" * 108)

P("")
P("-" * 108)
P("FAMILY (B32 -- named by the mapping the LEDGER uses, and checked that it selects the subject)")
P("-" * 108)
P(f"{'item':<16} {'base':<18} {'kind':<7} {'declared by':<40}")
for it, ba, kind, src in PRIMARY_FAM:
    P(f"{it:<16} {ba:<18} {kind:<7} {src:<40}")
P("")
P("All FOUR of PAPER_DRAFT_v12 section 8's counter-moving margins are in the primary family by")
P("construction -- the B32 check.  `fin31d` carries an ARITHMETIC base and is a DENOMINATOR claim")
P("throughout (B35); it is never worded 'asked of'.  The other three use NAMED published columns.")
P("")
P("CONTROL ARM (mechanical rule: same block prefix, carries a declared or arithmetic base):")
P("   " + ", ".join(c[0] for c in CONTROL_FAM))
P("The rule selects the same members in every anchor cell (B34): membership does not depend on anchor.")


# ---------------------------------------------------------------- statistics
def wcorr(x, y, w):
    r, n = harness.Findex.weighted_corr(x, y, w)
    return r, n


def ucorr(x, y):
    if len(x) < 10:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def partial(r_ia, r_ic, r_ac):
    d = (1 - r_ic ** 2) * (1 - r_ac ** 2)
    if not np.isfinite(d) or d <= 1e-12:
        return np.nan
    return float((r_ia - r_ic * r_ac) / np.sqrt(d))


def klass(rw, ru):
    """Four-way screen (Documentation obligation 2, 2026-08-15c).  Both lenses must agree."""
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


def neff(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def base_frame(item, base, kind):
    """Return the per-economy base RATE alongside item and anchors, on 2024 pan_dev."""
    d = dev.copy()
    if kind == "col":
        if base not in d.columns:
            return None
        d["_base"] = d[base]
    else:
        if base not in d.columns or item not in d.columns:
            return None
        with np.errstate(divide="ignore", invalid="ignore"):
            d["_base"] = np.where(d[base].abs() > 1e-9, d[item] / d[base], np.nan)
    return d


def cell(item, base, kind, anchor):
    d = base_frame(item, base, kind)
    if d is None:
        return None
    sub = d.dropna(subset=[item, anchor, "_base", "pop_adult"])
    sub = sub[np.isfinite(sub["_base"])]
    if len(sub) < FLOOR:
        return None
    x, y, z = sub[item].values, sub[anchor].values, sub["_base"].values
    w = sub["pop_adult"]
    r_ia_w, n = wcorr(sub[item], sub[anchor], w)
    r_ic_w, _ = wcorr(sub[item], sub["_base"], w)
    r_ac_w, _ = wcorr(sub[anchor], sub["_base"], w)
    r_ia_u, r_ic_u, r_ac_u = ucorr(x, y), ucorr(x, z), ucorr(y, z)
    pw, pu = partial(r_ia_w, r_ic_w, r_ac_w), partial(r_ia_u, r_ic_u, r_ac_u)
    return {
        "item": item, "base": base, "kind": kind, "anchor": anchor, "n": n,
        "neff": neff(w.values),
        "raw_w": r_ia_w, "raw_u": r_ia_u, "par_w": pw, "par_u": pu,
        "shrink_w": r_ia_w - pw, "shrink_u": r_ia_u - pu,
        "r_ic_w": r_ic_w, "r_ic_u": r_ic_u, "r_ac_w": r_ac_w, "r_ac_u": r_ac_u,
        "klass_raw": klass(r_ia_w, r_ia_u), "klass_par": klass(pw, pu),
        "degenerate": bool(abs(r_ac_w) >= DEGEN_BAR or abs(r_ac_u) >= DEGEN_BAR),
        "sub": sub,
    }


# ---------------------------------------------------------------- run cells
rows, dropped = [], []
for arm, fam in (("PRIMARY", [(a, b, c) for a, b, c, _ in PRIMARY_FAM]),
                 ("CONTROL", CONTROL_FAM)):
    for it, ba, kind in fam:
        for an in ANCHORS:
            r = cell(it, ba, kind, an)
            if r is None:
                # B30 clause 2 -- the drop reason is COMPUTED, not inferred from the gate list
                d = base_frame(it, ba, kind)
                if d is None:
                    why = f"column missing ({'base '+ba if ba not in dev.columns else 'item '+it})"
                else:
                    s = d.dropna(subset=[c for c in (it, an, "_base", "pop_adult") if c in d.columns])
                    why = f"fixed common set n={len(s)} < floor {FLOOR}"
                dropped.append((arm, it, an, why))
                continue
            r["arm"] = arm
            rows.append(r)

P("")
P("-" * 108)
P("CELLS -- raw and partial, both lenses, on the per-cell fixed common set (B20)")
P("-" * 108)
P(f"{'arm':<8} {'item':<16} {'anchor':<14} {'n':>4} {'neff':>6} "
  f"{'raw_w':>7} {'raw_u':>7} {'par_w':>7} {'par_u':>7} {'shr_w':>7} {'shr_u':>7} "
  f"{'r(i,c)w':>8} {'r(a,c)w':>8}  {'class raw':<15} {'class partial':<15}")
for r in rows:
    flag = "  DEGENERATE" if r["degenerate"] else ""
    P(f"{r['arm']:<8} {r['item']:<16} {r['anchor']:<14} {r['n']:>4} {r['neff']:>6.2f} "
      f"{r['raw_w']:>+7.3f} {r['raw_u']:>+7.3f} {r['par_w']:>+7.3f} {r['par_u']:>+7.3f} "
      f"{r['shrink_w']:>+7.3f} {r['shrink_u']:>+7.3f} "
      f"{r['r_ic_w']:>+8.3f} {r['r_ac_w']:>+8.3f}  {r['klass_raw']:<15} {r['klass_par']:<15}{flag}")
if dropped:
    P("")
    P("DROPPED CELLS, with the reason COMPUTED per cell (B30 clause 2):")
    for a, i, an, why in dropped:
        P(f"   {a:<8} {i:<16} {an:<14} {why}")
else:
    P("")
    P("DROPPED CELLS: none.  Every family member x anchor cell cleared the floor.")

# ---------------------------------------------------------------- degeneracy guard
P("")
P("-" * 108)
P(f"DEGENERACY GUARD (registered in advance): |r(anchor, base)| >= {DEGEN_BAR:.2f}")
P("-" * 108)
degen = [r for r in rows if r["degenerate"]]
if not degen:
    P(f"   NO cell is degenerate.  Largest |r(anchor, base)| over all cells: "
      f"{max(abs(r['r_ac_w']) for r in rows):.4f} weighted, "
      f"{max(abs(r['r_ac_u']) for r in rows):.4f} unweighted.")
else:
    for r in degen:
        P(f"   DEGENERATE: {r['item']} x {r['anchor']}  r(a,c) = {r['r_ac_w']:+.4f} / {r['r_ac_u']:+.4f}"
          f"  -- excluded from the primary, numbers printed above.")

prim = [r for r in rows if r["arm"] == "PRIMARY" and not r["degenerate"]]
prim_pa = [r for r in prim if r["anchor"] == PRIMARY_ANCHOR]
ctrl = [r for r in rows if r["arm"] == "CONTROL"]
ctrl_pa = [r for r in ctrl if r["anchor"] == PRIMARY_ANCHOR]

# ---------------------------------------------------------------- PRIMARY
P("")
P("=" * 108)
P(f"PRIMARY (B31 continuous; B15 registered sign NEGATIVE; B33 aggregator = MEDIAN)")
P(f"   median shrink over the primary cells at {PRIMARY_ANCHOR}   BAR <= {SHRINK_BAR:+.2f}  on BOTH lenses")
P("=" * 108)


def agg_block(vals, label):
    v = np.array([x for x in vals if np.isfinite(x)])
    if len(v) == 0:
        return f"   {label:<10} (no finite cells)"
    passes = int((v <= SHRINK_BAR).sum())
    return (f"   {label:<10} median {np.median(v):+7.4f}   mean {v.mean():+7.4f}   "
            f"min {v.min():+7.4f}   max {v.max():+7.4f}   cells <= bar {passes}/{len(v)}")


P(agg_block([r["shrink_w"] for r in prim_pa], "weighted"))
P(agg_block([r["shrink_u"] for r in prim_pa], "unweighted"))
med_w = float(np.median([r["shrink_w"] for r in prim_pa]))
med_u = float(np.median([r["shrink_u"] for r in prim_pa]))
prim_pass = (med_w <= SHRINK_BAR) and (med_u <= SHRINK_BAR)
P("")
P(f"   PRIMARY: median shrink {med_w:+.4f} weighted / {med_u:+.4f} unweighted against a bar of "
  f"{SHRINK_BAR:+.2f} -> {'PASS' if prim_pass else 'FAIL'} (both lenses required, B9/B11)")
P("   A POSITIVE shrink is E82's direction (the class belongs to the denominator).")
P("   A NEGATIVE shrink is STRENGTHENING and is the registered prediction.")

P("")
P("   ALL THREE ANCHORS (B38 -- a class that does not hold across anchors is anchor-specific):")
for an in ANCHORS:
    sel = [r for r in prim if r["anchor"] == an]
    if not sel:
        P(f"      {an:<16} no non-degenerate cells")
        continue
    P(f"      {an:<16} median shrink {np.median([r['shrink_w'] for r in sel]):+7.4f} / "
      f"{np.median([r['shrink_u'] for r in sel]):+7.4f}   ({len(sel)} cells)")

# ---------------------------------------------------------------- derived summary
P("")
P("-" * 108)
P(f"DERIVED SUMMARY, DECLARED LOSSY UNDER B31: class_loss   BAR <= {LOSS_BAR:.2f}  (E82 arm B: 1.0000)")
P("-" * 108)
cm_raw = [r for r in prim if r["klass_raw"] == "counter-moving"]
cm_lost = [r for r in cm_raw if r["klass_par"] != "counter-moving"]
cl = (len(cm_lost) / len(cm_raw)) if cm_raw else float("nan")
P(f"   primary cells classed counter-moving on BOTH lenses in the RAW reading : {len(cm_raw)}")
P(f"   of those, NO LONGER counter-moving after the partial                   : {len(cm_lost)}")
P(f"   class_loss = {cl:.4f}   -> {'PASS' if (cm_raw and cl <= LOSS_BAR) else 'FAIL'}")
for r in cm_lost:
    P(f"      LOST: {r['item']} x {r['anchor']}  {r['klass_raw']} -> {r['klass_par']}"
      f"  ({r['raw_w']:+.3f}/{r['raw_u']:+.3f} -> {r['par_w']:+.3f}/{r['par_u']:+.3f})")
if cm_raw and not cm_lost:
    P("      NONE lost.  Every raw counter-moving primary cell keeps the class after the partial.")
P("")
P("   Where the raw class was NOT counter-moving on both lenses, for the record:")
for r in prim:
    if r["klass_raw"] != "counter-moving":
        P(f"      {r['item']:<16} x {r['anchor']:<14} raw {r['klass_raw']:<15} -> partial {r['klass_par']}")

# ---------------------------------------------------------------- SECONDARY 1
P("")
P("-" * 108)
P("SECONDARY 1 -- THE MECHANISM LEG (B15: registered POSITIVE in 4 of 4, both lenses)")
P("   r(item, base): E82's arm-B `con` items load on their routing rate at mean r_w -0.764,")
P("   because an arm-B column is bounded above by the MINORITY arm's share.  A wage-mode or")
P("   borrowing-source column is bounded above by its base and should load POSITIVELY.")
P("-" * 108)
s1 = {}
for it, ba, kind, _ in PRIMARY_FAM:
    sel = [r for r in rows if r["item"] == it and r["anchor"] == PRIMARY_ANCHOR]
    if not sel:
        P(f"   {it:<16} no cell at {PRIMARY_ANCHOR}")
        continue
    r = sel[0]
    ok = (r["r_ic_w"] > 0) and (r["r_ic_u"] > 0)
    s1[it] = ok
    P(f"   {it:<16} base {ba:<18} r(item,base) = {r['r_ic_w']:+.4f} weighted / "
      f"{r['r_ic_u']:+.4f} unweighted   {'POSITIVE' if ok else 'NOT POSITIVE ON BOTH LENSES'}")
s1_pass = len(s1) == 4 and all(s1.values())
P(f"   SECONDARY 1: {sum(s1.values())} of {len(s1)} positive on both lenses -> "
  f"{'PASS' if s1_pass else 'FAIL'} (registered need: 4 of 4)")
if s1:
    mw = np.mean([r["r_ic_w"] for r in rows
                  if r["arm"] == "PRIMARY" and r["anchor"] == PRIMARY_ANCHOR])
    P(f"   mean r(item, base) over the primary arm: {mw:+.4f}   against E82's arm-B mean of -0.764")

# ---------------------------------------------------------------- SECONDARY 2
P("")
P("-" * 108)
P("SECONDARY 2 -- FALSIFICATION / CONTROL LEG: 0 of 8 control items may ENTER `counter-moving`")
P("-" * 108)
entered = [r for r in ctrl_pa if r["klass_raw"] != "counter-moving" and r["klass_par"] == "counter-moving"]
P(f"{'item':<16} {'raw_w':>7} {'raw_u':>7} {'par_w':>7} {'par_u':>7}  {'class raw':<15} {'class partial':<15}")
for r in ctrl_pa:
    P(f"{r['item']:<16} {r['raw_w']:>+7.3f} {r['raw_u']:>+7.3f} {r['par_w']:>+7.3f} {r['par_u']:>+7.3f}"
      f"  {r['klass_raw']:<15} {r['klass_par']:<15}")
s2_pass = len(entered) == 0
P(f"   control items entering counter-moving after the partial: {len(entered)} of {len(ctrl_pa)}"
  f" -> {'PASS' if s2_pass else 'FAIL'}")
for r in entered:
    P(f"      ENTERED: {r['item']} {r['klass_raw']} -> {r['klass_par']}")

# ---------------------------------------------------------------- inference
P("")
P("-" * 108)
P(f"B6 INFERENCE -- country bootstrap, {NBOOT} draws, percentile interval; and G6 / B12")
P("-" * 108)


def boot_cell(r):
    sub = r["sub"]
    idx = np.arange(len(sub))
    it, an = r["item"], r["anchor"]
    pw_d, shr_d = [], []
    for _ in range(NBOOT):
        s = sub.iloc[RNG.choice(idx, len(idx), replace=True)]
        rw, _ = wcorr(s[it], s[an], s["pop_adult"])
        rc, _ = wcorr(s[it], s["_base"], s["pop_adult"])
        ra, _ = wcorr(s[an], s["_base"], s["pop_adult"])
        if any(pd.isna(v) for v in (rw, rc, ra)):
            continue
        p = partial(rw, rc, ra)
        if np.isfinite(p):
            pw_d.append(p)
            shr_d.append(rw - p)
    return np.array(pw_d), np.array(shr_d)


P(f"{'item':<16} {'anchor':<14} {'par_w':>7}  {'95% CI on the PARTIAL':<26} "
  f"{'shrink':>7}  {'95% CI on the SHRINK':<26} {'G6':>7} {'E4 ret':>7}  largest LOO (B12)")
for r in prim:
    pw_d, shr_d = boot_cell(r)
    lo, hi = (np.percentile(pw_d, [2.5, 97.5]) if len(pw_d) else (np.nan, np.nan))
    slo, shi = (np.percentile(shr_d, [2.5, 97.5]) if len(shr_d) else (np.nan, np.nan))
    sub = r["sub"].set_index("countrynewwb")
    g6 = f.gate_jackknife(sub[r["item"]], sub[r["anchor"]], sub["pop_adult"])
    ret = abs(g6["r_droptop"]) / abs(g6["r_full"]) if g6.get("r_droptop") else float("nan")
    # B12: largest single leave-one-out on the PARTIAL, economy named
    best, bname = 0.0, "-"
    for e in sub.index:
        s = sub.drop(index=e)
        rw, _ = wcorr(s[r["item"]], s[r["anchor"]], s["pop_adult"])
        rc, _ = wcorr(s[r["item"]], s["_base"], s["pop_adult"])
        ra, _ = wcorr(s[r["anchor"]], s["_base"], s["pop_adult"])
        p = partial(rw, rc, ra)
        if np.isfinite(p) and abs(p - r["par_w"]) > abs(best):
            best, bname = p - r["par_w"], e
    P(f"{r['item']:<16} {r['anchor']:<14} {r['par_w']:>+7.3f}  [{lo:+.3f}, {hi:+.3f}]{'':<12} "
      f"{r['shrink_w']:>+7.3f}  [{slo:+.3f}, {shi:+.3f}]{'':<12} "
      f"{g6['r_droptop']:>+7.3f} {ret:>7.2f}  {bname} {best:+.4f}")

pm_w, pm_u = [], []
for _ in range(NBOOT):
    draws_w, draws_u = [], []
    for r in prim_pa:
        sub = r["sub"]
        s = sub.iloc[RNG.choice(np.arange(len(sub)), len(sub), replace=True)]
        rw, _ = wcorr(s[r["item"]], s[r["anchor"]], s["pop_adult"])
        rc, _ = wcorr(s[r["item"]], s["_base"], s["pop_adult"])
        ra, _ = wcorr(s[r["anchor"]], s["_base"], s["pop_adult"])
        pw = partial(rw, rc, ra)
        ru = ucorr(s[r["item"]].values, s[r["anchor"]].values)
        rcu = ucorr(s[r["item"]].values, s["_base"].values)
        rau = ucorr(s[r["anchor"]].values, s["_base"].values)
        pu = partial(ru, rcu, rau)
        if np.isfinite(pw):
            draws_w.append(rw - pw)
        if np.isfinite(pu):
            draws_u.append(ru - pu)
    if draws_w:
        pm_w.append(np.median(draws_w))
    if draws_u:
        pm_u.append(np.median(draws_u))
P("")
P(f"   PRIMARY median shrink, {NBOOT}-draw country bootstrap:")
P(f"      weighted   {med_w:+.4f}  95% CI [{np.percentile(pm_w, 2.5):+.4f}, {np.percentile(pm_w, 97.5):+.4f}]"
  f"   share of draws <= bar {np.mean(np.array(pm_w) <= SHRINK_BAR):.4f}")
P(f"      unweighted {med_u:+.4f}  95% CI [{np.percentile(pm_u, 2.5):+.4f}, {np.percentile(pm_u, 97.5):+.4f}]"
  f"   share of draws <= bar {np.mean(np.array(pm_u) <= SHRINK_BAR):.4f}")
P(f"   Kish neff on the primary frame: {np.mean([r['neff'] for r in prim_pa]):.2f} "
  f"against a nominal n of {np.mean([r['n'] for r in prim_pa]):.1f}.  B10: no significance language")
P("   is attached to the nominal n.  The frame is pan_dev itself, not a child frame, so B25 owes no")
P("   parent figure.")

# ---------------------------------------------------------------- verdict
P("")
P("=" * 108)
P("VERDICT (rule fixed at registration)")
P("=" * 108)
P(f"   PRIMARY     median shrink <= {SHRINK_BAR:+.2f} both lenses   : "
  f"{med_w:+.4f} / {med_u:+.4f}   {'PASS' if prim_pass else 'FAIL'}")
P(f"   DERIVED     class_loss <= {LOSS_BAR:.2f}                  : "
  f"{cl:.4f}   {'PASS' if (cm_raw and cl <= LOSS_BAR) else 'FAIL'}")
P(f"   SECONDARY 1 r(item,base) positive 4 of 4        : {sum(s1.values())} of {len(s1)}   "
  f"{'PASS' if s1_pass else 'FAIL'}")
P(f"   SECONDARY 2 0 of 8 controls enter counter-moving: {len(entered)} of {len(ctrl_pa)}   "
  f"{'PASS' if s2_pass else 'FAIL'}")
keep = prim_pass and bool(cm_raw) and cl <= LOSS_BAR and s1_pass and s2_pass
P("")
P(f"   -> {'KEEP' if keep else 'DISCARD'} as registered.")
if cm_raw and cl > 0.50:
    P("   -> class_loss > 0.50: this is a DEMOTION and a correction is owed against PAPER_DRAFT_v12 section 8.")
else:
    P("   -> class_loss <= 0.50: NO demotion is written.  Under B26, declared in advance, a favourable")
    P("      reading earns a REPORT and no promotion; no status of any existing finding moves.")

pd.DataFrame([{k: v for k, v in r.items() if k != "sub"} for r in rows]).to_csv(
    "e83_cells.csv", index=False)
P("")
P("Committed artifact: e83_cells.csv")

txt = "\n".join(out)
print(txt)
open("e83_run.txt", "w").write(txt + "\n")
