"""E65 (pre-registered 2026-09-01) — agenda item 18.4: is the DECLINE of an item's cross-economy
correlation across waves an ordering, or noise?

E64 produced 12-of-12 monotone decline on the unweighted lens across four cross-sections without
registering it. B14/B15 forbid promoting a pattern out of the experiment that produced it. This is
item 18.4's registered form: a WIDER family, chosen by a rule fixed before any r is computed, with a
permutation null over wave labels, both lenses reported separately, and E64's four items excluded
from the primary as PEEKED.

OBJECT MEASURED (B22): CROSS-ECONOMY variation, and specifically how the cross-economy relationship
differs BY YEAR. Not a within-country trend; no result here may be worded as one.

FAMILY RULE (fixed in advance): every non-`_s` column of `fin31`, `fin34`, `fin22`, `fin32` reporting
in ALL FOUR waves at >=60 developing-panel economies per wave; anchors excluded.

PRIMARY: mean over the NON-PEEKED family of Spearman(wave index, r_wave), per lens.
REGISTERED SIGN (B15): NEGATIVE.
NULL: wave labels permuted independently per item, 10,000 draws.
KEEP BAR per lens: mean Spearman <= -0.50 AND p_perm <= 0.05.
Both lenses -> keep; one -> keep-weighted / keep-unweighted (B9/B11); neither -> discard.
"""
import numpy as np
import pandas as pd

from harness import Findex

ANCHOR = "g20_any"
ANCHOR2 = "account_t_d"
WAVES = [2014, 2017, 2021, 2024]
MODULES = ("fin31", "fin34", "fin22", "fin32")
MIN_ECON = 60
PEEKED = ["fin34c", "fin22d", "fin32_n33_34c", "fin31d"]
NPERM = 10000
NBOOT = 1000
BAR_MEAN = -0.50
BAR_P = 0.05
RNG = np.random.default_rng(20260901)


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def spearman_vs_wave(rs):
    """Spearman between wave index (0..3) and the four r values."""
    if any(pd.isna(v) for v in rs):
        return np.nan
    a = pd.Series(range(len(rs))).rank()
    b = pd.Series(rs).rank()
    return float(np.corrcoef(a, b)[0, 1])


def build_family(dev):
    """The family rule, applied before any r is computed."""
    cand = []
    for c in dev.columns:
        if not any(c.startswith(m) for m in MODULES):
            continue
        if c.endswith("_s") or "_s_" in c:
            continue
        if c in (ANCHOR, ANCHOR2):
            continue
        if not pd.api.types.is_numeric_dtype(dev[c]):
            continue
        ok = True
        for y in WAVES:
            dy = dev[dev["year"] == y]
            n = dy.dropna(subset=[c, ANCHOR, "pop_adult"])["countrynewwb"].nunique()
            if n < MIN_ECON:
                ok = False
                break
        if ok:
            cand.append(c)
    return sorted(cand)


def item_paths(dev, col, anchor):
    """r path on the item's OWN B20 fixed four-wave common set."""
    sets = {}
    for y in WAVES:
        dy = dev[dev["year"] == y].set_index("countrynewwb")
        sets[y] = set(dy.dropna(subset=[col, anchor, "pop_adult"]).index)
    common = sorted(set.intersection(*sets.values()))
    rw, ru, lev, neff = [], [], [], []
    for y in WAVES:
        dy = dev[(dev["year"] == y) & dev["countrynewwb"].isin(common)].set_index("countrynewwb")
        x, a, w = dy[col] * 100, dy[anchor] * 100, dy["pop_adult"]
        rw.append(wcorr(x, a, w))
        ru.append(ucorr(x, a))
        lev.append(float(np.average(dy[col].dropna(), weights=dy.loc[dy[col].notna(), "pop_adult"])) * 100)
        neff.append(kish(dy["pop_adult"]))
    return common, rw, ru, lev, neff


def perm_p(spearmans, observed_mean):
    """Permute wave labels independently per item; p = P(mean_perm <= mean_obs).
    Each item's four r values are held fixed, so the null is over ORDERINGS only."""
    per_item = np.array(spearmans, dtype=float)
    k = len(per_item)
    # the set of attainable Spearman values for 4 points under the 24 permutations
    base = np.arange(4)
    perms = []
    from itertools import permutations
    for p in permutations(range(4)):
        a = pd.Series(base).rank()
        b = pd.Series(list(p)).rank()
        perms.append(float(np.corrcoef(a, b)[0, 1]))
    perms = np.array(perms)
    draws = RNG.choice(perms, size=(NPERM, k))
    means = draws.mean(axis=1)
    return float((means <= observed_mean).mean()), perms


def boot_family_mean(dev, cols, anchor, lens):
    """B6: economy bootstrap of the family mean Spearman (resample economies with replacement
    inside each item's own fixed set)."""
    out = []
    prepared = {}
    for c in cols:
        common, _, _, _, _ = item_paths(dev, c, anchor)
        prepared[c] = common
    for _ in range(NBOOT):
        sps = []
        for c in cols:
            common = prepared[c]
            idx = RNG.integers(0, len(common), len(common))
            sample = [common[i] for i in idx]
            rs = []
            for y in WAVES:
                dy = dev[(dev["year"] == y)].set_index("countrynewwb")
                dy = dy.reindex(sample)
                x, a, w = dy[c] * 100, dy[anchor] * 100, dy["pop_adult"]
                rs.append(wcorr(x, a, w) if lens == "w" else ucorr(x, a))
            sps.append(spearman_vs_wave(rs))
        sps = [s for s in sps if pd.notna(s)]
        if sps:
            out.append(np.mean(sps))
    lo, hi = np.percentile(out, [2.5, 97.5])
    return float(lo), float(hi)


def run_anchor(dev, family, anchor, tag, do_boot):
    print("\n" + "=" * 118)
    print("E65 — %s   (anchor `%s`)" % (tag, anchor))
    print("=" * 118)
    rows = {}
    print("  %-20s %6s  %-31s  %-31s %7s %7s"
          % ("item", "n_set", "r_w path 2014/17/21/24", "r_u path 2014/17/21/24", "sp_w", "sp_u"))
    for c in family:
        common, rw, ru, lev, neff = item_paths(dev, c, anchor)
        sw, su = spearman_vs_wave(rw), spearman_vs_wave(ru)
        rows[c] = dict(common=common, rw=rw, ru=ru, lev=lev, neff=neff, sw=sw, su=su)
        peek = "  [PEEKED]" if c in PEEKED else ""
        print("  %-20s %6d  %-31s  %-31s %+7.2f %+7.2f%s"
              % (c, len(common),
                 " ".join("%+.3f" % v for v in rw),
                 " ".join("%+.3f" % v for v in ru), sw, su, peek))
    return rows


def verdict_block(rows, family, label, do_boot, dev, anchor):
    print("\n  " + "-" * 114)
    print("  %s — family of %d items" % (label, len(family)))
    print("  " + "-" * 114)
    res = {}
    for lens, key in [("WEIGHTED", "sw"), ("UNWEIGHTED", "su")]:
        sps = [rows[c][key] for c in family if pd.notna(rows[c][key])]
        mean = float(np.mean(sps))
        p, perms = perm_p(sps, mean)
        mono = sum(1 for s in sps if s <= -0.999)
        passes = (mean <= BAR_MEAN) and (p <= BAR_P)
        res[lens] = dict(mean=mean, p=p, mono=mono, k=len(sps), passes=passes)
        print("    %-11s mean Spearman %+.3f   p_perm %.4f   monotone-declining items %d of %d "
              "(per-item null 1/24 = 0.042)   bar(<= %.2f and p <= %.2f): %s"
              % (lens, mean, p, mono, len(sps), BAR_MEAN, BAR_P, "PASS" if passes else "FAIL"))
        if do_boot and passes:
            lo, hi = boot_family_mean(dev, family, anchor, "w" if lens == "WEIGHTED" else "u")
            print("      B6 bootstrap of the family mean (%d draws): [%+.3f, %+.3f]" % (NBOOT, lo, hi))
    return res


def main():
    fx = Findex()
    dev = fx.pan_dev

    print("=" * 118)
    print("E65 — agenda item 18.4: the ORDERING of an item's cross-economy correlation across four waves")
    print("=" * 118)
    family_all = build_family(dev)
    nonpeek = [c for c in family_all if c not in PEEKED]
    peeked_in = [c for c in family_all if c in PEEKED]
    print("FAMILY RULE (fixed before any r): non-`_s` columns of %s reporting in all four waves at "
          ">= %d developing-panel economies" % (", ".join("`%s`" % m for m in MODULES), MIN_ECON))
    print("  family admitted            : %d items" % len(family_all))
    print("  PRIMARY (non-peeked)       : %d items -> %s" % (len(nonpeek), ", ".join(nonpeek)))
    print("  PEEKED, excluded (E64)     : %d items -> %s" % (len(peeked_in), ", ".join(peeked_in)))
    print("  E64's four, %d of which cleared the family rule; any that did not are named above by "
          "absence." % len(peeked_in))

    print("\n  Kish neff per wave (pan_dev, all economies reporting the anchor) — B10:")
    for y in WAVES:
        dy = dev[dev["year"] == y].dropna(subset=[ANCHOR, "pop_adult"])
        print("     %d  neff %5.1f  against nominal n = %d" % (y, kish(dy["pop_adult"]), len(dy)))

    rows = run_anchor(dev, family_all, ANCHOR, "PRIMARY four-wave r paths", True)

    print("\n" + "=" * 118)
    print("SECONDARY 3 (no bar, B16) — weighted LEVEL path on each item's own fixed set, so a "
          "declining r is not read as a declining item")
    print("=" * 118)
    for c in family_all:
        print("  %-20s %s%s" % (c, "  ".join("%d:%6.2f" % (y, v) for y, v in zip(WAVES, rows[c]["lev"])),
                                "  [PEEKED]" if c in PEEKED else ""))

    print("\n" + "=" * 118)
    print("REGISTERED PRIMARY — mean Spearman(wave index, r) over the NON-PEEKED family, per lens")
    print("=" * 118)
    prim = verdict_block(rows, nonpeek, "PRIMARY (non-peeked family)", True, dev, ANCHOR)

    print("\n" + "=" * 118)
    print("SECONDARY 4 (no bar) — the PEEKED E64 four, reported separately; produces no keep")
    print("=" * 118)
    verdict_block(rows, peeked_in, "PEEKED diagnostic", False, dev, ANCHOR)

    rows2 = run_anchor(dev, family_all, ANCHOR2, "SECONDARY 2 (no bar) four-wave r paths", False)
    print("\n" + "=" * 118)
    print("SECONDARY 2 (no bar) — the same apparatus against `account_t_d` (item 18.5: the family's "
          "readings are anchor-dependent)")
    print("=" * 118)
    verdict_block(rows2, nonpeek, "non-peeked family, anchor account_t_d", False, dev, ANCHOR2)

    print("\n" + "=" * 118)
    print("REGISTERED VERDICT")
    print("=" * 118)
    w, u = prim["WEIGHTED"]["passes"], prim["UNWEIGHTED"]["passes"]
    if w and u:
        status = "keep (both lenses agree)"
    elif w:
        status = "keep-weighted (B9 — the ordering is a population-weighted-lens property)"
    elif u:
        status = "keep-unweighted (B11 — the ordering is an unweighted-lens property)"
    else:
        status = "discard"
    print("  weighted lens   : %s" % ("PASS" if w else "FAIL"))
    print("  unweighted lens : %s" % ("PASS" if u else "FAIL"))
    print("  ==> STATUS: %s" % status)
    if not (w or u):
        print("\n  ==> REGISTERED ALTERNATIVE STANDS: E64's 12-of-12 monotone decline does not "
              "generalise to the wider family under a permutation null over wave labels. The "
              "ordering is a property of E64's four items, not of the four screened modules.")
    print("\n  WORDING RESTRICTION (B22): whatever this returns is a statement about how the "
          "CROSS-ECONOMY relationship differs by year. It is not a within-country trend.")


if __name__ == "__main__":
    main()
