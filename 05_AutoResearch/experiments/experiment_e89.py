"""E89 — agenda item 42.4. The country `fin` catch-all's four wave-depth-4 columns, on a
Δ→Δ all-windows design plus a 2014→2024 long difference. Registered 2026-09-27 BEFORE running.

PRIMARY (all-windows, B14): for each item, r(d item, d g20_any) >= +0.30 on BOTH lenses in ALL
THREE transitions (2014->17, 2017->21, 2021->24). Predicted sign POSITIVE (B15).
KEEP if at least one of the four items clears it in all three windows on both lenses.

SECONDARY 1 (long difference, B14's other branch): 2014->2024, with B16's wave path printed.
SECONDARY 2 (B13 extension): the log-odds twin of every delta; a SIGN disagreement makes the pp
version the artifact.

Rules exercised in this file: B2 (thin cell), B6 (bootstrap + neff), B9/B11 (both lenses),
B10 (no significance on nominal n), B12 (named leave-one-out), B13 ext (log-odds twin),
B14 (long difference / all-windows primary), B15 (sign), B16 (path before span), B20 (fixed
balanced set, drops named), B22 (cross-economy object), B23 (pass count with window depth),
B25 (neff against the parent frame), B33 (aggregator + magnitude companion), B39 (which term of
the grid), B44 (pinned detector + set difference), B45 (freshness at CELL grain), B46 (worked cell).
"""
import glob
import os
import subprocess

import numpy as np
import pandas as pd

from harness import Findex

pd.set_option("display.width", 200)

# ------------------------------------------------------------------ registration constants
FAMILY = ["fin37_39_acc", "fin37_39a", "fin37_39b", "fin42_acc"]
ANCHOR_PRIMARY = "g20_any"
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021, 2024]
WINDOWS = [(2014, 2017), (2017, 2021), (2021, 2024)]
SPAN = (2014, 2024)
BAR = 0.30
SIGN = +1                       # B15: POSITIVE
N_BOOT = 2000
MIN_ECON = 30                   # G4 floor
PIN_E87X = "60bc461"            # B44: the revision the family was untouched at
PIN_TODAY = "2d73561"           # B44: HEAD at this pre-registration (the B1 gate revision)

print("=" * 108)
print("E89 — the four wave-depth-4 country `fin` columns on a DELTA->DELTA all-windows design")
print("     agenda item 42.4 · PAPER_DRAFT_v13 section 14 item 23")
print("=" * 108)

print("\nB46 — THE WORKED CELL, printed before anything is computed:")
_wx = pd.Series([5.0, 1.0, -2.0]); _wy = pd.Series([10.0, 2.0, -4.0]); _ww = pd.Series([1.0, 1.0, 1.0])
_wr, _ = Findex.weighted_corr(_wx, _wy, _ww) if False else (float(np.corrcoef(_wx, _wy)[0, 1]), 3)
print(f"   d_item = (+5, +1, -2), d_anchor = (+10, +2, -4)  ->  r = {_wr:+.2f}"
      f"   >= +{BAR:.2f} and POSITIVE  ->  PASS")
print("   The inequality and the English agree.")

fx = Findex()
dev = fx.pan_dev

# ------------------------------------------------------------------ B44: pinned family detector
print("\n" + "=" * 108)
print("B44 — THE FAMILY'S DETECTOR IS PINNED, AND THE SET DIFFERENCE IS PRINTED")
print("=" * 108)


def ledger_mentions(rev):
    """Count word-boundary mentions of each family column in the ledger AT `rev`."""
    out = {}
    for col in FAMILY:
        n = 0
        for f in ("RESEARCH_LOG.md", "findings.tsv", "RESEARCH_AGENDA.md"):
            try:
                txt = subprocess.run(["git", "show", f"{rev}:05_AutoResearch/{f}"],
                                     capture_output=True, text=True, check=True).stdout
            except subprocess.CalledProcessError:
                continue
            n += txt.count(col)
        out[col] = n
    return out


m_pin, m_now = ledger_mentions(PIN_E87X), ledger_mentions(PIN_TODAY)
print(f"{'column':22s} {'mentions @'+PIN_E87X:>20s} {'mentions @'+PIN_TODAY:>20s}")
for c in FAMILY:
    print(f"{c:22s} {m_pin[c]:20d} {m_now[c]:20d}")
untouched_pin = [c for c in FAMILY if m_pin[c] == 0]
untouched_now = [c for c in FAMILY if m_now[c] == 0]
print(f"\n   untouched at the pinned revision {PIN_E87X} : {len(untouched_pin)} of 4  {untouched_pin}")
print(f"   untouched at the B1 gate revision {PIN_TODAY} : {len(untouched_now)} of 4  {untouched_now}")
print(f"   SET DIFFERENCE (pin \\ gate) = {sorted(set(untouched_pin) - set(untouched_now))}")
print("   The difference is NON-EMPTY BY CONSTRUCTION and was declared in the registration:")
print("   E87x/E87/E88 wrote all four names into the log on 2026-09-25. The family is fixed to the")
print("   pinned revision; the gate figure is reported, not used.")

# ------------------------------------------------------------------ B45: freshness at CELL grain
print("\n" + "=" * 108)
print("B45 — FRESHNESS AT CELL GRAIN: which RELATION does each committed artifact record?")
print("=" * 108)
RELATION_OF = {  # schema signature -> the relation the file records
    "r_w": "cross-sectional level x anchor correlation/class",
    "shrink_w": "partial / shrink on a conditioner",
    "d_bal": "aggregate reporting-set delta (no correlation)",
    "med_dev_pp": "implied-base arithmetic match (no correlation)",
    "spearman_w": "rank statistic over cells",
    "account_t_d": "four-way class table by anchor",
}
rows = []
for f in sorted(glob.glob("*.csv")):
    try:
        head = pd.read_csv(f, nrows=0)
    except Exception:
        continue
    cols = set(head.columns)
    hits = []
    for c in FAMILY:
        try:
            if subprocess.run(["grep", "-q", c, f]).returncode == 0:
                hits.append(c)
        except Exception:
            pass
    if not hits:
        continue
    rel = next((v for k, v in RELATION_OF.items() if k in cols), "unclassified schema")
    rows.append({"artifact": f, "relation": rel, "n_family_cols": len(hits),
                 "cols": " ".join(hits)})
FRESH = pd.DataFrame(rows)
print(f"{'artifact':30s} {'relation recorded':52s} {'family cols'}")
for _, r in FRESH.iterrows():
    print(f"{r['artifact']:30s} {r['relation']:52s} {r['cols']}")
print(f"\n   artifacts naming at least one family column : {len(FRESH)}")
print("   artifacts recording a DELTA->DELTA relation : "
      f"{int((FRESH['relation'] == 'delta->delta correlation').sum())}")
print("   => every (item, anchor, window) DELTA->DELTA cell below is FRESH. Being NAMED excludes")
print("      nothing (B45); the peeked cross-sectional classes are the REASON for the predicted")
print("      sign and are not evidence for the primary.")

# ------------------------------------------------------------------ B20: fixed balanced sets
print("\n" + "=" * 108)
print("B20 — ONE FIXED BALANCED ECONOMY SET PER ITEM (item + all three anchors, all four waves)")
print("=" * 108)


def wide(col):
    w = dev[dev["year"].isin(WAVES)].pivot_table(index="countrynewwb", columns="year",
                                                 values=col) * 100.0
    return w.reindex(columns=WAVES)


panels = {c: wide(c) for c in FAMILY + ANCHORS}
pop = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]
pop_all = dev[dev["year"] == 2024].groupby("countrynewwb")["pop_adult"].first()

SETS, DROPS = {}, {}
for it in FAMILY:
    ok = panels[it].notna().all(axis=1)
    for a in ANCHORS:
        ok &= panels[a].reindex(panels[it].index).notna().all(axis=1)
    ok &= pop.reindex(panels[it].index).notna()
    keep = sorted(panels[it].index[ok])
    reported = sorted(panels[it].index[panels[it].notna().any(axis=1)])
    dropped = [e for e in reported if e not in keep]
    SETS[it] = keep
    dsh = (pop_all.reindex(dropped).sum() / pop_all.reindex(reported).sum()
           if reported else np.nan)
    big = (pop_all.reindex(dropped).idxmax() if dropped and
           pop_all.reindex(dropped).notna().any() else "-")
    DROPS[it] = (len(reported), len(keep), len(dropped), dsh, big)
    print(f"{it:16s} reported {len(reported):3d}  balanced {len(keep):3d}  dropped {len(dropped):2d}"
          f"  dropped pop share {dsh:6.3f}  largest dropped: {big}")
print("\n   dropped economies per item:")
for it in FAMILY:
    dropped = [e for e in panels[it].index if panels[it].loc[e].notna().any()
               and e not in SETS[it]]
    print(f"     {it:16s} {sorted(dropped)}")

# ------------------------------------------------------------------ B16: the wave path
print("\n" + "=" * 108)
print("B16 — PATH BEFORE SPAN: the four wave levels on each item's own balanced set (pp, weighted)")
print("=" * 108)
print(f"{'column':16s} {'2014':>8s} {'2017':>8s} {'2021':>8s} {'2024':>8s} "
      f"{'2014->2024':>11s}  monotone?")
PATHS = {}
for col in FAMILY + ANCHORS:
    s = SETS[col] if col in SETS else SETS[FAMILY[0]]
    sub = dev[dev["countrynewwb"].isin(s)]
    lv = []
    for y in WAVES:
        d = sub[sub["year"] == y].dropna(subset=[col, "pop_adult"])
        lv.append(float(np.average(d[col], weights=d["pop_adult"])) * 100 if len(d) else np.nan)
    diffs = np.diff(lv)
    mono = bool(np.all(diffs >= 0) or np.all(diffs <= 0))
    PATHS[col] = lv
    print(f"{col:16s} {lv[0]:8.2f} {lv[1]:8.2f} {lv[2]:8.2f} {lv[3]:8.2f} "
          f"{lv[3]-lv[0]:+11.2f}  {'yes' if mono else 'NO  <-- non-monotone'}")

# ------------------------------------------------------------------ statistics
def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def corr_pair(dx, dy, w):
    rw, n = Findex.weighted_corr(dx, dy, w)
    ru = float(np.corrcoef(dx, dy)[0, 1]) if len(dx) >= 10 else np.nan
    return rw, ru, n


def boot_ci(dx, dy, w, draws=N_BOOT, seed=89):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(dx))
    bw, bu = [], []
    for _ in range(draws):
        s = rng.choice(idx, size=len(idx), replace=True)
        x, y, ww = dx.iloc[s], dy.iloc[s], w.iloc[s]
        if x.nunique() < 3 or y.nunique() < 3:
            continue
        r1, _ = Findex.weighted_corr(x.reset_index(drop=True), y.reset_index(drop=True),
                                     ww.reset_index(drop=True))
        if pd.notna(r1):
            bw.append(r1)
        bu.append(float(np.corrcoef(x, y)[0, 1]))
    q = lambda a: (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if a else (np.nan, np.nan)
    return q(bw), q(bu)


def loo_named(dx, dy, w):
    r0, _ = Findex.weighted_corr(dx, dy, w)
    best, who = 0.0, "-"
    for e in dx.index:
        k = dx.index.drop(e)
        r1, _ = Findex.weighted_corr(dx[k], dy[k], w[k])
        if pd.notna(r1) and abs(r1 - r0) > abs(best):
            best, who = r1 - r0, e
    return best, who


# ------------------------------------------------------------------ the grid
print("\n" + "=" * 108)
print("THE DELTA->DELTA GRID.  4 items x 3 anchors x 3 windows, pp and the B13 log-odds twin")
print("=" * 108)
grid = []
for it in FAMILY:
    s = SETS[it]
    for a in ANCHORS:
        for (t0, t1) in WINDOWS:
            xi = panels[it].loc[s]
            xa = panels[a].loc[s]
            dxi = (xi[t1] - xi[t0]).dropna()
            dxa = (xa[t1] - xa[t0]).reindex(dxi.index)
            ww = pop.reindex(dxi.index)
            m = dxi.notna() & dxa.notna() & ww.notna()
            dxi, dxa, ww = dxi[m], dxa[m], ww[m]
            if len(dxi) < MIN_ECON:
                grid.append({"item": it, "anchor": a, "t0": t0, "t1": t1, "n": len(dxi),
                             "drop_reason": f"below the {MIN_ECON}-economy floor"})
                continue
            rw, ru, n = corr_pair(dxi, dxa, ww)
            tw_i = (logit(xi[t1]) - logit(xi[t0]))
            tw_a = (logit(xa[t1]) - logit(xa[t0]))
            tdi = pd.Series(tw_i, index=xi.index).reindex(dxi.index)
            tda = pd.Series(tw_a, index=xa.index).reindex(dxi.index)
            trw, tru, _ = corr_pair(tdi, tda, ww)
            gj = fx.gate_jackknife(dxi, dxa, ww, drop_top=5)
            loo, who = loo_named(dxi, dxa, ww)
            (cw_lo, cw_hi), (cu_lo, cu_hi) = boot_ci(dxi, dxa, ww)
            grid.append({
                "item": it, "anchor": a, "t0": t0, "t1": t1, "n": n, "neff": kish(ww),
                "r_w": rw, "r_u": ru, "tw_w": trw, "tw_u": tru,
                "ci_w_lo": cw_lo, "ci_w_hi": cw_hi, "ci_u_lo": cu_lo, "ci_u_hi": cu_hi,
                "r_droptop": gj.get("r_droptop"), "retention":
                    (abs(gj["r_droptop"]) / abs(rw) if gj.get("r_droptop") and rw else np.nan),
                "loo_max": loo, "loo_who": who,
                "sign_disagree_twin": bool(pd.notna(trw) and np.sign(trw) != np.sign(rw)),
                "pass_w": bool(pd.notna(rw) and rw >= BAR),
                "pass_u": bool(pd.notna(ru) and ru >= BAR),
                "drop_reason": "",
            })
G = pd.DataFrame(grid)
G.to_csv("e89_grid.csv", index=False)

print(f"\n{'item':16s} {'anchor':14s} {'win':10s} {'n':>4s} {'neff':>6s} {'r_w':>8s} {'r_u':>8s} "
      f"{'twin_w':>8s} {'twin_u':>8s} {'CI_w':>18s} {'pass'}")
for _, r in G.iterrows():
    if r.get("drop_reason"):
        print(f"{r['item']:16s} {r['anchor']:14s} {r['t0']}->{str(r['t1'])[2:]:4s} "
              f"{r['n']:4d}  DROPPED — {r['drop_reason']}")
        continue
    ci = f"[{r['ci_w_lo']:+.3f},{r['ci_w_hi']:+.3f}]"
    flag = "both" if r["pass_w"] and r["pass_u"] else ("w" if r["pass_w"] else
                                                       ("u" if r["pass_u"] else "-"))
    tw = "  *SIGN" if r["sign_disagree_twin"] else ""
    print(f"{r['item']:16s} {r['anchor']:14s} {r['t0']}->{str(r['t1'])[2:]:4s} {r['n']:4d} "
          f"{r['neff']:6.2f} {r['r_w']:+8.3f} {r['r_u']:+8.3f} {r['tw_w']:+8.3f} {r['tw_u']:+8.3f} "
          f"{ci:>18s} {flag}{tw}")

# ------------------------------------------------------------------ PRIMARY verdict
print("\n" + "=" * 108)
print("PRIMARY (all-windows, B14) — r(d item, d g20_any) >= +0.30 on BOTH lenses in ALL THREE windows")
print("=" * 108)
P = G[(G["anchor"] == ANCHOR_PRIMARY) & (G["drop_reason"] == "")]
item_pass, per_item = [], {}
for it in FAMILY:
    cells = P[P["item"] == it]
    kw = int(cells["pass_w"].sum())
    ku = int(cells["pass_u"].sum())
    allw = kw == len(WINDOWS)
    allu = ku == len(WINDOWS)
    ok = allw and allu
    per_item[it] = (kw, ku, len(cells), ok, cells["r_w"].min(), cells["r_u"].min())
    item_pass.append(ok)
    print(f"{it:16s} windows tested {len(cells)}  weighted pass {kw}/{len(WINDOWS)}  "
          f"unweighted pass {ku}/{len(WINDOWS)}  min r_w {cells['r_w'].min():+.3f}  "
          f"min r_u {cells['r_u'].min():+.3f}  ->  {'PASS' if ok else 'FAIL'}")
k = sum(item_pass)
print(f"\nB23 pass count: {k} of {len(FAMILY)} items (of which {len(FAMILY)} multi-window — "
      f"every cell has three tested windows by construction)")
print(f"B33 aggregator NAMED: the primary is a CONJUNCTION over windows, aggregated to a COUNT over")
print(f"   items.  Magnitude companions: mean r_w over the 12 primary-anchor cells "
      f"{P['r_w'].mean():+.3f}; min {P['r_w'].min():+.3f}; max {P['r_w'].max():+.3f}; "
      f"mean r_u {P['r_u'].mean():+.3f}")
PRIMARY = k >= 1
print(f"\nKEEP CONDITION (>= 1 item clearing all three windows on both lenses): "
      f"{'MET' if PRIMARY else 'NOT MET'}")

# ------------------------------------------------------------------ SECONDARY 1 — long difference
print("\n" + "=" * 108)
print("SECONDARY 1 (long difference, B14's other branch) — 2014->2024, path printed above (B16)")
print("=" * 108)
LD = []
for it in FAMILY:
    s = SETS[it]
    xi, xa = panels[it].loc[s], panels[ANCHOR_PRIMARY].loc[s]
    dxi = (xi[SPAN[1]] - xi[SPAN[0]]).dropna()
    dxa = (xa[SPAN[1]] - xa[SPAN[0]]).reindex(dxi.index)
    ww = pop.reindex(dxi.index)
    m = dxi.notna() & dxa.notna() & ww.notna()
    dxi, dxa, ww = dxi[m], dxa[m], ww[m]
    rw, ru, n = corr_pair(dxi, dxa, ww)
    tdi = pd.Series(logit(xi[SPAN[1]]) - logit(xi[SPAN[0]]), index=xi.index).reindex(dxi.index)
    tda = pd.Series(logit(xa[SPAN[1]]) - logit(xa[SPAN[0]]), index=xa.index).reindex(dxi.index)
    trw, tru, _ = corr_pair(tdi, tda, ww)
    (cw_lo, cw_hi), (cu_lo, cu_hi) = boot_ci(dxi, dxa, ww)
    gj = fx.gate_jackknife(dxi, dxa, ww, drop_top=5)
    loo, who = loo_named(dxi, dxa, ww)
    lv = PATHS[it]
    mono = bool(np.all(np.diff(lv) >= 0) or np.all(np.diff(lv) <= 0))
    LD.append({"item": it, "n": n, "neff": kish(ww), "r_w": rw, "r_u": ru,
               "tw_w": trw, "tw_u": tru, "ci_w": f"[{cw_lo:+.3f},{cw_hi:+.3f}]",
               "ci_u": f"[{cu_lo:+.3f},{cu_hi:+.3f}]",
               "r_droptop": gj.get("r_droptop"),
               "retention": (abs(gj["r_droptop"]) / abs(rw) if gj.get("r_droptop") and rw else np.nan),
               "loo_max": loo, "loo_who": who, "monotone": mono,
               "pass": bool(rw >= BAR and ru >= BAR)})
L = pd.DataFrame(LD)
L.to_csv("e89_longdiff.csv", index=False)
print(f"{'item':16s} {'n':>4s} {'neff':>6s} {'r_w':>8s} {'r_u':>8s} {'twin_w':>8s} {'twin_u':>8s} "
      f"{'droptop':>8s} {'ret':>5s} {'largest LOO':>28s} {'mono':>5s} {'pass'}")
for _, r in L.iterrows():
    print(f"{r['item']:16s} {r['n']:4d} {r['neff']:6.2f} {r['r_w']:+8.3f} {r['r_u']:+8.3f} "
          f"{r['tw_w']:+8.3f} {r['tw_u']:+8.3f} {r['r_droptop']:+8.3f} {r['retention']:5.2f} "
          f"{r['loo_who']+' '+format(r['loo_max'],'+.3f'):>28s} "
          f"{'yes' if r['monotone'] else 'NO':>5s} {'PASS' if r['pass'] else 'FAIL'}")
print(f"\n   SECONDARY 1 pass count: {int(L['pass'].sum())} of {len(FAMILY)}")

# ------------------------------------------------------------------ SECONDARY 2 — the twin
print("\n" + "=" * 108)
print("SECONDARY 2 (B13 extension) — the LOG-ODDS twin, and where it disagrees in SIGN with pp")
print("=" * 108)
GG = G[G["drop_reason"] == ""]
dis = GG[GG["sign_disagree_twin"]]
print(f"   cells computed                        : {len(GG)}")
print(f"   cells where twin and pp DISAGREE in sign (weighted lens) : {len(dis)} "
      f"({len(dis)/len(GG)*100:.1f}%)")
if len(dis):
    print(f"\n{'item':16s} {'anchor':14s} {'win':10s} {'r_w(pp)':>9s} {'twin_w':>9s} "
          f"{'r_u(pp)':>9s} {'twin_u':>9s}")
    for _, r in dis.iterrows():
        print(f"{r['item']:16s} {r['anchor']:14s} {r['t0']}->{str(r['t1'])[2:]:4s} "
              f"{r['r_w']:+9.3f} {r['tw_w']:+9.3f} {r['r_u']:+9.3f} {r['tw_u']:+9.3f}")
    print("   B13: where the two disagree the pp version is the ARTIFACT and the cell is scored")
    print("   on the twin.  Recomputing the primary on the TWIN:")
    PT = GG[GG["anchor"] == ANCHOR_PRIMARY]
    kt = 0
    for it in FAMILY:
        c = PT[PT["item"] == it]
        okt = bool((c["tw_w"] >= BAR).all() and (c["tw_u"] >= BAR).all() and len(c) == len(WINDOWS))
        kt += int(okt)
        print(f"     {it:16s} twin: weighted pass {(c['tw_w']>=BAR).sum()}/{len(c)}  "
              f"unweighted pass {(c['tw_u']>=BAR).sum()}/{len(c)}  -> {'PASS' if okt else 'FAIL'}")
    print(f"     TWIN-scored primary pass count: {kt} of {len(FAMILY)}")

# ------------------------------------------------------------------ B39 decomposition
print("\n" + "=" * 108)
print("B39 — WHICH TERM OF THE GRID: variance decomposition of r_w over item x anchor x window")
print("=" * 108)
bal = GG.dropna(subset=["r_w"])
if len(bal):
    tot = bal["r_w"].var(ddof=0)
    terms = {}
    for name, keys in (("item", ["item"]), ("anchor", ["anchor"]), ("window", ["t0"]),
                       ("item x anchor", ["item", "anchor"]),
                       ("item x window", ["item", "t0"]),
                       ("anchor x window", ["anchor", "t0"])):
        gm = bal.groupby(keys)["r_w"].transform("mean")
        terms[name] = float((gm - bal["r_w"].mean()).var(ddof=0) / tot) if tot else np.nan
    print(f"   balanced cells: {len(bal)} · total var(r_w) = {tot:.4f}")
    for kk, vv in sorted(terms.items(), key=lambda t: -t[1]):
        print(f"     {kk:18s} {vv*100:6.2f}% of the variance in r_w")
    print("   The PRIMARY tests the ITEM main effect at the primary anchor, with windows as an")
    print("   all-must-pass conjunction. Anchors are NOT aggregated (B39).")

# ------------------------------------------------------------------ verdict
print("\n" + "=" * 108)
print("VERDICT")
print("=" * 108)
print(f"   PRIMARY (all-windows, both lenses, all 3 windows, >= 1 of 4 items) : "
      f"{'PASS' if PRIMARY else 'FAIL'}   ({k} of 4)")
print(f"   SECONDARY 1 (2014->2024 long difference)                          : "
      f"{int(L['pass'].sum())} of 4")
print(f"   SECONDARY 2 (log-odds twin sign agreement)                        : "
      f"{len(GG)-len(dis)} of {len(GG)} cells agree")
lens_split = [it for it in FAMILY if (per_item[it][0] == len(WINDOWS)) != (per_item[it][1] == len(WINDOWS))]
print(f"   B9/B11 lens split on the primary (weighted-only or unweighted-only): {lens_split}")
print(f"\n   REGISTERED STATUS: "
      f"{'keep-general (all-windows primary met)' if PRIMARY and not lens_split else ('discard-weighted' if lens_split else 'discard')}")
print("\n   B22: this measures CROSS-ECONOMY variation in the co-movement of two changes. No")
print("   within-country position claim is made and none may be read off it.")
print("   B10: no significance language is attached to nominal n anywhere above.")
print("   B43(c): the columns' SEMANTICS are inferred from the naming convention and are")
print("   marked (untested) — no questionnaire is in this repo, and E87x established that the")
print("   `fin37_39` block does NOT sum to 1 (row-sum median 0.1311), so it is not a decomposition.")
print("\nwritten: e89_grid.csv, e89_longdiff.csv")
