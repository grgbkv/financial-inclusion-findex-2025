"""E79 -- is the WEIGHTED/UNWEIGHTED LENS SPLIT a property of the ANCHOR?  (agenda item 32.7)

Registered 2026-09-18, BEFORE any statistic in this file was computed.

PRIMARY   : mean |r_w - r_u| over a mechanically-chosen item family is LARGEST for
            `account_t_d` (ACCESS) and exceeds the LARGER of the two usage anchors'
            means by >= 0.05.
            REGISTERED PREDICTION (B15): PASS, and signed mean d for account_t_d > 0.
SECONDARY : account_t_d's `mixed-lens` share exceeds the LOWER of the two usage
            anchors' shares by >= 10 percentage points.
            REGISTERED PREDICTION (B15): PASS.
KEEP      : PRIMARY bar clears AND the 2,000-draw country-bootstrap interval for the
            margin excludes 0.
Frame     : pan_dev, group=='all', 2024 only.  Per-item B20 common set (item + all
            three anchors).  B34: the family is fixed to the intersection, so the same
            members populate every anchor's cell.  B14/B16/B20-path NOT engaged.
"""
import re
from collections import defaultdict

import numpy as np
import pandas as pd

import harness

ANCHORS = ["account_t_d", "g20_any", "save_any_t_d"]
ACCESS, USAGE = "account_t_d", ["g20_any", "save_any_t_d"]
FLOOR = 40
NBOOT = 2000
rng = np.random.default_rng(20260918)

out = []
P = out.append

f = harness.Findex()
dev = f.pan_dev[f.pan_dev["year"] == 2024].copy()
SKIP = {"year", "pop_adult", "group", "group2", "countrynewwb", "codewb",
        "regionwb24_hi", "incomegroupwb24"}

P("=" * 106)
P("E79 -- is the weighted/unweighted LENS SPLIT a property of the ANCHOR?  (first anchor-subject experiment)")
P(f"pan_dev 2024 cross-section, {dev['countrynewwb'].nunique()} economies in frame; anchors {ANCHORS}")
P("=" * 106)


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
    a, b = one(rw), one(ru)
    return a if a == b else "mixed-lens"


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
cand = [c for c in f.raw.columns if c not in SKIP and c not in ANCHORS]
numeric = [c for c in cand if pd.api.types.is_numeric_dtype(dev[c])]
con_cols = [c for c in numeric if c.startswith("con")]
pool = [c for c in numeric if not c.startswith("con")]          # con* EXCLUDED as PEEKED (B26)


def common_n(col):
    return len(dev.dropna(subset=[col] + ANCHORS + ["pop_adult"]))


fam = [c for c in pool if common_n(c) >= FLOOR]
con_fam = [c for c in con_cols if common_n(c) >= FLOOR]

P("")
P("-" * 106)
P("ITEM FAMILY (B32: named by the rule; B34: FIXED TO THE INTERSECTION, so every anchor gets the same members)")
P("-" * 106)
P(f"country-file columns, excluding 8 structural and the 3 anchors : {len(cand)}")
P(f"   numeric                                                     : {len(numeric)}")
P(f"   `con*` EXCLUDED as PEEKED (E78 screened them, B26)           : {len(con_cols)}")
P(f"   pool (non-con)                                              : {len(pool)}")
P(f"   FAMILY: common set with all three anchors >= {FLOOR} economies : {len(fam)}")
P(f"   declared PEEKED reference family (con*, same rule)           : {len(con_fam)}")

# B2 -- module composition and ledger thinness of the tested family
log_text = open("RESEARCH_LOG.md").read()
zero_mention = [c for c in fam if not re.search(r"\b" + re.escape(c) + r"\b", log_text)]
by_mod = defaultdict(list)
for c in fam:
    by_mod[module_of(c)].append(c)
P("")
P("B2 -- module composition of the tested family, with the ledger-thinness statistic per module")
P(f"   {'module':<20} {'in family':>10} {'zero ledger mentions':>22}")
for mod, mem in sorted(by_mod.items(), key=lambda kv: -len(kv[1])):
    z = len([c for c in mem if c in zero_mention])
    P(f"   {mod:<20} {len(mem):>10} {z:>22}")
P(f"   TOTAL {len(fam)} items, of which {len(zero_mention)} ({len(zero_mention)/len(fam):.1%}) "
  f"have ZERO mentions anywhere in RESEARCH_LOG.md")

# ------------------------------------------------------------------ THE GRID
rows = []
for c in fam + con_fam:
    sub = dev.dropna(subset=[c] + ANCHORS + ["pop_adult"])
    if len(sub) < FLOOR or sub[c].std() == 0:
        continue
    for a in ANCHORS:
        rw, n = harness.Findex.weighted_corr(sub[c], sub[a], sub["pop_adult"])
        ru = float(np.corrcoef(sub[c], sub[a])[0, 1])
        rows.append({"item": c, "anchor": a, "n": n, "peeked": c.startswith("con"),
                     "r_w": rw, "r_u": ru, "d": rw - ru, "absd": abs(rw - ru),
                     "klass": klass(rw, ru)})
G = pd.DataFrame(rows).dropna(subset=["r_w", "r_u"])
# B34 again, enforced: keep only items with all three anchor cells present
ok = G.groupby("item")["anchor"].nunique()
G = G[G["item"].isin(ok[ok == 3].index)]
G.to_csv("e79_grid.csv", index=False)
MAIN = G[~G["peeked"]]
PEEK = G[G["peeked"]]
items_main = sorted(MAIN["item"].unique())
P(f"   after dropping zero-variance / incomplete items: {len(items_main)} main items "
  f"({len(MAIN)} cells) and {PEEK['item'].nunique()} peeked con items ({len(PEEK)} cells)")

# ------------------------------------------------------------------ neff (B6 / B25)
w_all = dev.dropna(subset=ANCHORS + ["pop_adult"])["pop_adult"]
neff_frame = float(w_all.sum() ** 2 / (w_all ** 2).sum())
neffs = []
for c in items_main:
    s = dev.dropna(subset=[c] + ANCHORS + ["pop_adult"])["pop_adult"]
    neffs.append(float(s.sum() ** 2 / (s ** 2).sum()))
P("")
P(f"B6/B25 -- Kish neff: parent pan_dev 2024 frame on the three anchors = {neff_frame:.2f} "
  f"(nominal n {len(w_all)}); per-item neff over the family median {np.median(neffs):.2f} "
  f"[{min(neffs):.2f}, {max(neffs):.2f}], nominal n median {int(MAIN.groupby('item')['n'].first().median())}")


def companions(label, v, bar=None, direction=None):
    """B33: print magnitude-sensitive companions beside every aggregator."""
    v = pd.Series(v).dropna()
    extra = ""
    if bar is not None:
        ok = (v >= bar) if direction == "ge" else (v <= bar)
        extra = f"  pass-share {ok.mean():>6.3f} ({int(ok.sum())} of {len(v)})"
    P(f"   {label:<38} mean {v.mean():>8.4f}  median {v.median():>8.4f}  "
      f"min {v.min():>8.4f}  max {v.max():>8.4f}{extra}")
    return float(v.mean())


# ------------------------------------------------------------------ PRIMARY
P("")
P("-" * 106)
P("PRIMARY -- mean |d| = mean |r_w - r_u| per anchor.  AGGREGATOR: MEAN (magnitude-sensitive, B33);")
P("           companions median / min / max / item-level pass share printed beside it.")
P("-" * 106)
mean_absd, mean_d = {}, {}
for a in ANCHORS:
    s = MAIN[MAIN["anchor"] == a]
    mean_absd[a] = companions(f"|d|   {a}", s["absd"].values)
    mean_d[a] = float(s["d"].mean())
P("")
P(f"   {'anchor':<16} {'mean |d|':>10} {'signed mean d':>15} {'mean r_w':>10} {'mean r_u':>10} "
  f"{'sd(r_w)':>9} {'sd(r_u)':>9}")
for a in ANCHORS:
    s = MAIN[MAIN["anchor"] == a]
    P(f"   {a:<16} {mean_absd[a]:>10.4f} {mean_d[a]:>15.4f} {s['r_w'].mean():>10.4f} "
      f"{s['r_u'].mean():>10.4f} {s['r_w'].std():>9.4f} {s['r_u'].std():>9.4f}")

best_usage = max(USAGE, key=lambda a: mean_absd[a])
margin = mean_absd[ACCESS] - mean_absd[best_usage]
largest = max(ANCHORS, key=lambda a: mean_absd[a])
# B33 cell-level companion: item-level share where ACCESS |d| beats BOTH usage anchors
piv = MAIN.pivot(index="item", columns="anchor", values="absd")
beats_both = ((piv[ACCESS] > piv[USAGE[0]]) & (piv[ACCESS] > piv[USAGE[1]])).mean()
P("")
P(f"   largest mean |d| : {largest}")
P(f"   larger usage anchor: {best_usage} at {mean_absd[best_usage]:.4f}")
P(f"   MARGIN  account_t_d - {best_usage} = {margin:+.4f}  against a registered bar of >= 0.05")
P(f"   B33 CELL-LEVEL COMPANION: account_t_d's |d| exceeds BOTH usage anchors' on "
  f"{beats_both:.1%} of the {len(piv)} items ({int(((piv[ACCESS] > piv[USAGE[0]]) & (piv[ACCESS] > piv[USAGE[1]])).sum())} items)")
prim_pass = (largest == ACCESS) and (margin >= 0.05)
P(f"   -> PRIMARY BAR {'PASS' if prim_pass else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if prim_pass else 'MISSED'}]")
sign_hit = mean_d[ACCESS] > 0
P(f"   -> registered SIGN of mean d for account_t_d: POSITIVE; observed {mean_d[ACCESS]:+.4f} -> "
  f"{'HIT' if sign_hit else 'MISSED'}")

# ------------------------------------------------------------------ BOOTSTRAP (B6)
P("")
P("-" * 106)
P(f"B6 -- COUNTRY BOOTSTRAP on the MARGIN, {NBOOT} draws, economies resampled with replacement,")
P("      the WHOLE grid recomputed inside each draw (not the items resampled).")
P("-" * 106)
econ = dev["countrynewwb"].to_numpy()
sub_cache = {c: dev.dropna(subset=[c] + ANCHORS + ["pop_adult"]) for c in items_main}
boot = []
for b in range(NBOOT):
    take = rng.choice(econ, size=len(econ), replace=True)
    cnt = pd.Series(take).value_counts()
    acc = {a: [] for a in ANCHORS}
    for c in items_main:
        s = sub_cache[c]
        rep = cnt.reindex(s["countrynewwb"]).fillna(0).to_numpy()
        m = rep > 0
        if m.sum() < 10:
            continue
        x = np.repeat(s[c].to_numpy()[m], rep[m].astype(int))
        ww = np.repeat(s["pop_adult"].to_numpy()[m], rep[m].astype(int))
        for a in ANCHORS:
            y = np.repeat(s[a].to_numpy()[m], rep[m].astype(int))
            if x.std() == 0 or y.std() == 0:
                continue
            mx, my = np.average(x, weights=ww), np.average(y, weights=ww)
            cov = np.average((x - mx) * (y - my), weights=ww)
            sx = np.sqrt(np.average((x - mx) ** 2, weights=ww))
            sy = np.sqrt(np.average((y - my) ** 2, weights=ww))
            rwb = cov / (sx * sy) if sx > 0 and sy > 0 else np.nan
            rub = float(np.corrcoef(x, y)[0, 1])
            if pd.notna(rwb):
                acc[a].append(abs(rwb - rub))
    if all(len(acc[a]) > 0 for a in ANCHORS):
        boot.append(np.mean(acc[ACCESS]) - max(np.mean(acc[USAGE[0]]), np.mean(acc[USAGE[1]])))
boot = np.array(boot)
lo, hi = np.percentile(boot, [2.5, 97.5])
excl0 = lo > 0 or hi < 0
P(f"   margin bootstrap: point {margin:+.4f}  95% percentile interval [{lo:+.4f}, {hi:+.4f}]  "
  f"({len(boot)} usable draws)")
P(f"   share of draws with margin > 0: {(boot > 0).mean():.4f}")
P(f"   -> interval {'EXCLUDES' if excl0 else 'INCLUDES'} zero")

# ------------------------------------------------------------------ SECONDARY
P("")
P("-" * 106)
P("SECONDARY -- the four-way CLASS distribution per anchor; bar is the mixed-lens share")
P("-" * 106)
P(f"   {'anchor':<16} " + " ".join(f"{k:>15}" for k in
  ["restatement", "aligned", "counter-moving", "independent", "mixed-lens"]))
mixshare = {}
for a in ANCHORS:
    s = MAIN[MAIN["anchor"] == a]
    vc = s["klass"].value_counts()
    mixshare[a] = float((s["klass"] == "mixed-lens").mean())
    P(f"   {a:<16} " + " ".join(
        f"{vc.get(k, 0):>7} {vc.get(k, 0)/len(s):>6.1%}" for k in
        ["restatement", "aligned", "counter-moving", "independent", "mixed-lens"]))
low_usage = min(USAGE, key=lambda a: mixshare[a])
sec_gap = (mixshare[ACCESS] - mixshare[low_usage]) * 100
sec_pass = sec_gap >= 10.0
P("")
P(f"   mixed-lens share: account_t_d {mixshare[ACCESS]:.1%}, "
  f"{USAGE[0]} {mixshare[USAGE[0]]:.1%}, {USAGE[1]} {mixshare[USAGE[1]]:.1%}")
P(f"   GAP account_t_d - {low_usage} (the LOWER usage anchor) = {sec_gap:+.1f}pp "
  f"against a registered bar of >= 10.0pp")
P(f"   -> SECONDARY BAR {'PASS' if sec_pass else 'FAIL'}   [registered prediction PASS -> "
  f"{'HIT' if sec_pass else 'MISSED'}]")

# ------------------------------------------------------------------ PEEKED REFERENCE ROW (B26)
P("")
P("-" * 106)
P("DECLARED PEEKED REFERENCE ROW (B26) -- the SAME statistics on the con1-con29 block.")
P("E78 measured this and logged it post-hoc as item 32.7. NO STATUS IS WRITTEN ON IT and the")
P("cycle's verdict rests on none of it. Carried for comparability only.")
P("-" * 106)
if len(PEEK):
    P(f"   {'anchor':<16} {'mean |d|':>10} {'signed mean d':>15} {'mixed-lens share':>18} {'items':>7}")
    for a in ANCHORS:
        s = PEEK[PEEK["anchor"] == a]
        P(f"   {a:<16} {s['absd'].mean():>10.4f} {s['d'].mean():>15.4f} "
          f"{(s['klass'] == 'mixed-lens').mean():>17.1%} {len(s):>7}")

# ------------------------------------------------------------------ MECHANISM DIAGNOSTIC
P("")
P("-" * 106)
P("MECHANISM DIAGNOSTIC (registered as descriptive, earns nothing on its own):")
P("what is different about the ACCESS anchor's own cross-economy distribution?")
P("-" * 106)
P(f"   {'anchor':<16} {'w-mean':>9} {'u-mean':>9} {'w-sd':>9} {'u-sd':>9} {'sd ratio':>9} "
  f"{'r(level, log pop) w':>21} {'u':>9}")
base = dev.dropna(subset=ANCHORS + ["pop_adult"])
lp = np.log(base["pop_adult"])
for a in ANCHORS:
    x = base[a] * 100
    ww = base["pop_adult"]
    wm = float(np.average(x, weights=ww))
    wsd = float(np.sqrt(np.average((x - wm) ** 2, weights=ww)))
    rw_lp, _ = harness.Findex.weighted_corr(x, lp, ww)
    ru_lp = float(np.corrcoef(x, lp)[0, 1])
    P(f"   {a:<16} {wm:>9.2f} {x.mean():>9.2f} {wsd:>9.2f} {x.std():>9.2f} "
      f"{wsd/x.std():>9.3f} {rw_lp:>21.3f} {ru_lp:>9.3f}")

# ------------------------------------------------------------------ TOP ITEMS
P("")
P("-" * 106)
P("The ten items with the largest |d| against account_t_d, and their usage-anchor twins")
P("-" * 106)
top = MAIN[MAIN["anchor"] == ACCESS].nlargest(10, "absd")
P(f"   {'item':<22} {'n':>4} " + " ".join(f"{a[:12]:>26}" for a in ANCHORS))
P(f"   {'':<22} {'':>4} " + " ".join(f"{'r_w':>8}{'r_u':>8}{'d':>9} " for _ in ANCHORS))
for _, r in top.iterrows():
    line = f"   {r['item']:<22} {int(r['n']):>4} "
    for a in ANCHORS:
        z = MAIN[(MAIN["item"] == r["item"]) & (MAIN["anchor"] == a)].iloc[0]
        line += f"{z['r_w']:>8.3f}{z['r_u']:>8.3f}{z['d']:>9.3f} "
    P(line)

# ------------------------------------------------------------------ VERDICT
P("")
P("=" * 106)
P("VERDICT (registered rule: keep iff the PRIMARY bar clears AND the bootstrap margin excludes 0)")
P("=" * 106)
P(f"   PRIMARY   largest mean |d| is {largest}; margin {margin:+.4f} vs bar >= 0.05  "
  f"{'PASS' if prim_pass else 'FAIL'}")
P(f"   BOOTSTRAP [{lo:+.4f}, {hi:+.4f}]  {'EXCLUDES 0' if excl0 else 'INCLUDES 0'}")
P(f"   SECONDARY mixed-lens gap {sec_gap:+.1f}pp vs bar >= 10.0pp  "
  f"{'PASS' if sec_pass else 'FAIL'}  (cannot carry a keep alone)")
P(f"   => {'KEEP' if (prim_pass and excl0) else 'DISCARD'}")
P("   B22: this is a CROSS-ECONOMY statement about two cross-economy statistics. It is not a")
P("        within-country claim and it does not say either lens is the correct one.")

txt = "\n".join(out)
open("e79_run.txt", "w").write(txt)
print(txt)
