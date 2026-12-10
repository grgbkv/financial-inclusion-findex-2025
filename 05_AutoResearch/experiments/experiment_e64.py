"""E64 (pre-registered 2026-08-31) — all-waves cross-sectional promotion test of the counter-moving
family.

The debt: the ledger holds four counter-moving margins and EVERY one was established in the 2024
cross-section alone. Their status is `keep`, not `keep-general`, and nothing in the ledger says
whether the orientation existed in 2014. All four items report in 2014/2017/2021/2024.

OBJECT MEASURED (B22): CROSS-ECONOMY variation, separately in each of four single years. Four
independent cross-sections. NOT a delta design, NOT a trend; no trend language is admissible.

PRIMARY — an ALL-WAVES design (B14's admissible form). For each standing keep the registered claim
must hold in EVERY one of the four waves, not a majority: r_w <= -0.30 AND r_u <= -0.30 against
`g20_any`, with a 2,000-draw economy-resampling percentile interval EXCLUDING ZERO, on the B20 fixed
common set (economies reporting all four items and both anchors in all four waves).

REGISTERED SIGN (B15): NEGATIVE in all four waves for `fin34c` (E47), `fin22d` (E57) and
`fin32_n33_34c` (E61). `fin31d` is a registered NEGATIVE CONTROL -- the family's lens-split item
(E45 mixed, E48a discard-weighted, E50 failed its all-windows promotion on the unweighted lens) --
and is PREDICTED TO FAIL.

VERDICT RULE: each item judged separately. Clearing all four waves promotes a 2024 cross-sectional
`keep` to a WAVE-GENERAL counter-moving margin. Failing any wave leaves the item at its current
status and the failing wave is recorded as TESTED AND FAILED, never as not attempted. If no item
clears, the registered reading is that the counter-moving margins are a 2024 property.

SECONDARIES (no bar): the same four-wave screen vs `account_t_d`; B16 wave path of each item's LEVEL
beside the path of its r; Kish neff per wave beside nominal n (B10); B12 named largest LOO per item
per wave; B21 ascent depth wherever the lenses split.
"""
import numpy as np
import pandas as pd

from harness import Findex

ANCHOR = "g20_any"
ANCHOR2 = "account_t_d"
WAVES = [2014, 2017, 2021, 2024]
FAMILY = ["fin34c", "fin22d", "fin32_n33_34c", "fin31d"]
STANDING_KEEPS = {"fin34c": "E47", "fin22d": "E57", "fin32_n33_34c": "E61"}
CONTROL = "fin31d"
NDRAW = 2000
BAR = 0.30
RNG = np.random.default_rng(20260831)


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def wcorr(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def ucorr(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() >= 10 else np.nan


def classify(rw, ru):
    def one(r):
        if pd.isna(r):
            return "na"
        if abs(r) >= 0.80:
            return "restatement"
        if r >= BAR:
            return "aligned"
        if r <= -BAR:
            return "counter-moving"
        return "independent"
    a, b = one(rw), one(ru)
    return a if a == b else "mixed-lens(%s/%s)" % (a, b)


def boot(x, y, w, ndraw=NDRAW):
    m = pd.notna(x) & pd.notna(y) & pd.notna(w)
    xx, yy, ww = x[m].to_numpy(), y[m].to_numpy(), w[m].to_numpy()
    n = len(xx)
    out = []
    for _ in range(ndraw):
        idx = RNG.integers(0, n, n)
        xs, ys, ws = xx[idx], yy[idx], ww[idx]
        mx, my = np.average(xs, weights=ws), np.average(ys, weights=ws)
        sx = np.sqrt(np.average((xs - mx) ** 2, weights=ws))
        sy = np.sqrt(np.average((ys - my) ** 2, weights=ws))
        if sx <= 0 or sy <= 0:
            continue
        out.append(np.average((xs - mx) * (ys - my), weights=ws) / (sx * sy))
    out = np.array(out)
    lo, hi = np.percentile(out, [2.5, 97.5])
    p = 2 * min((out <= 0).mean(), (out >= 0).mean())
    return float(lo), float(hi), float(min(p, 1.0))


def loo_named(x, y, w):
    r0 = wcorr(x, y, w)
    best_name, best_d = None, 0.0
    for e in x.dropna().index:
        keep = [i for i in x.index if i != e]
        r1 = wcorr(x.reindex(keep), y.reindex(keep), w.reindex(keep))
        if pd.notna(r1) and abs(r1 - r0) > abs(best_d):
            best_name, best_d = e, r1 - r0
    return best_name, best_d


def ascent_depth(x, y, w, bar=BAR, maxd=6):
    idx = list(x.dropna().index)
    cur = list(idx)
    for d in range(maxd + 1):
        r = ucorr(x.reindex(cur), y.reindex(cur))
        if pd.notna(r) and abs(r) >= bar:
            return d, [e for e in idx if e not in cur]
        best, best_r = None, -np.inf
        for e in cur:
            trial = [c for c in cur if c != e]
            rr = ucorr(x.reindex(trial), y.reindex(trial))
            if pd.notna(rr) and abs(rr) > best_r:
                best, best_r = e, abs(rr)
        if best is None:
            break
        cur.remove(best)
    return None, []


def main():
    fx = Findex()
    dev = fx.pan_dev
    need = FAMILY + [ANCHOR, ANCHOR2, "pop_adult"]

    # ------------------------------------------------------- B20 fixed common set across ALL waves
    sets_by_wave = {}
    for y in WAVES:
        dy = dev[dev["year"] == y].set_index("countrynewwb")
        sets_by_wave[y] = set(dy.dropna(subset=need).index)
    common = sorted(set.intersection(*sets_by_wave.values()))

    d24 = dev[dev["year"] == 2024].set_index("countrynewwb")
    pop_all = d24["pop_adult"].sum()
    anchor_only_24 = set(d24.dropna(subset=[ANCHOR]).index)
    dropped = sorted(anchor_only_24 - set(common),
                     key=lambda e: -d24.loc[e, "pop_adult"])

    print("=" * 118)
    print("E64 — all-waves cross-sectional promotion test of the counter-moving family")
    print("=" * 118)
    print("B20 DENOMINATOR — one fixed economy set used in EVERY wave")
    print("  per-wave sets (all %d items + both anchors): %s"
          % (len(FAMILY), ", ".join("%d:%d" % (y, len(sets_by_wave[y])) for y in WAVES)))
    print("  FIXED COMMON SET (present in all four waves): %d economies" % len(common))
    print("  2024 anchor-only set: %d economies; %d drop" % (len(anchor_only_24), len(dropped)))
    sh = d24.loc[dropped, "pop_adult"].sum() / pop_all
    print("  dropped (%.1f%% of 2024 developing-panel adult population): %s"
          % (100 * sh, ", ".join("%s (%.1f%%)" % (e, 100 * d24.loc[e, "pop_adult"] / pop_all)
                                 for e in dropped)))

    # ------------------------------------------------------- SECONDARY 2 (B16): the level paths
    print("\n" + "=" * 118)
    print("SECONDARY 2 (no bar, B16) — weighted level path on the FIXED SET, beside the r path below")
    print("=" * 118)
    for c in [ANCHOR, ANCHOR2] + FAMILY:
        vals = []
        for y in WAVES:
            dy = dev[(dev["year"] == y) & dev["countrynewwb"].isin(common)]
            vals.append("%d:%6.2f" % (y, Findex.wmean(dy, c) * 100))
        print("  %-18s %s" % (c, "  ".join(vals)))

    print("\n  Kish neff per wave on the fixed set (B10 — no significance language on nominal n):")
    for y in WAVES:
        dy = dev[(dev["year"] == y) & dev["countrynewwb"].isin(common)].set_index("countrynewwb")
        print("     %d  neff %5.1f  against nominal n = %d" % (y, kish(dy["pop_adult"]), len(common)))

    # ------------------------------------------------------------------- the four-wave screens
    all_results = {}
    for anchor, tag in [(ANCHOR, "PRIMARY vs g20_any"),
                        (ANCHOR2, "SECONDARY 1 (no bar) vs account_t_d")]:
        print("\n" + "=" * 118)
        print("E64 — four independent cross-sections, %s" % tag)
        print("=" * 118)
        res = {c: {} for c in FAMILY}
        for c in FAMILY:
            role = ("standing keep %s" % STANDING_KEEPS[c] if c in STANDING_KEEPS
                    else "REGISTERED NEGATIVE CONTROL (predicted to FAIL)")
            print("\n  %-16s [%s]" % (c, role))
            print("     %-6s %8s %8s  %-32s %10s  %-19s %8s"
                  % ("wave", "r_w", "r_u", "class", "G6 droptop", "boot [2.5,97.5]", "p_boot"))
            for y in WAVES:
                dy = dev[(dev["year"] == y) & dev["countrynewwb"].isin(common)] \
                    .set_index("countrynewwb")
                x, a, w = dy[c] * 100, dy[anchor] * 100, dy["pop_adult"]
                rw, ru = wcorr(x, a, w), ucorr(x, a)
                g6 = fx.gate_jackknife(x, a, w)["r_droptop"]
                lo, hi, p = boot(x, a, w)
                nm, delta = loo_named(x, a, w)
                cls = classify(rw, ru)
                res[c][y] = dict(rw=rw, ru=ru, cls=cls, g6=g6, lo=lo, hi=hi, p=p,
                                 loo="%s %+.3f" % (nm, delta))
                print("     %-6d %+8.3f %+8.3f  %-32s %+10.3f  [%+.3f,%+.3f] %8.4f"
                      % (y, rw, ru, cls, g6, lo, hi, p))
                print("     %-6s    largest LOO (B12): %s" % ("", res[c][y]["loo"]))
                if cls.startswith("mixed-lens"):
                    d, names = ascent_depth(x, a, w)
                    print("     %-6s    B21 ascent depth %s  %s"
                          % ("", "%d" % d if d is not None else ">6",
                             ", ".join(names) if names else "-"))
        all_results[anchor] = res

    # ------------------------------------------------------------------- registered verdict
    res = all_results[ANCHOR]
    print("\n" + "=" * 118)
    print("REGISTERED VERDICT — the all-waves bar: r_w <= -0.30 AND r_u <= -0.30 AND interval "
          "excluding zero, in EVERY one of the four waves")
    print("=" * 118)
    promoted, failed = [], []
    for c in FAMILY:
        waves_pass = []
        for y in WAVES:
            r = res[c][y]
            ok = (r["rw"] <= -BAR) and (r["ru"] <= -BAR) and (r["hi"] < 0)
            waves_pass.append((y, ok, r))
        n_ok = sum(1 for _, ok, _ in waves_pass if ok)
        clears = n_ok == len(WAVES)
        pred = ("NEGATIVE in all four waves" if c in STANDING_KEEPS
                else "PREDICTED TO FAIL (registered negative control)")
        print("\n  %-16s registered: %s" % (c, pred))
        for y, ok, r in waves_pass:
            print("     %d  %-4s  r_w %+.3f  r_u %+.3f  boot [%+.3f,%+.3f]  -> %s"
                  % (y, "PASS" if ok else "FAIL", r["rw"], r["ru"], r["lo"], r["hi"], r["cls"]))
        print("     ==> %d of %d waves clear the bar; %s"
              % (n_ok, len(WAVES),
                 "PROMOTED to a WAVE-GENERAL counter-moving margin" if clears else
                 ("stays at its 2024 cross-sectional status; the failing waves are recorded as "
                  "TESTED AND FAILED" if c in STANDING_KEEPS else
                  "control behaves as registered" if n_ok < len(WAVES) else
                  "CONTROL PASSED — informative against the registration")))
        (promoted if clears else failed).append(c)

    keeps_promoted = [c for c in promoted if c in STANDING_KEEPS]
    print("\n" + "-" * 118)
    print("  standing keeps promoted : %s" % (keeps_promoted or "NONE"))
    print("  standing keeps unchanged: %s"
          % ([c for c in STANDING_KEEPS if c not in keeps_promoted] or "NONE"))
    print("  negative control %s: %s"
          % (CONTROL, "FAILED as registered" if CONTROL in failed else "PASSED — against the "
             "registration, and reported as the opposite pattern (B15)"))
    if not keeps_promoted:
        print("\n  ==> REGISTERED READING: no standing counter-moving margin holds its orientation "
              "in every wave, so the counter-moving margins are a property of the 2024 "
              "cross-section and the drafts' section 8 must say so. This is a cross-economy "
              "statement about four separate years (B22) and carries no trend language.")
    else:
        print("\n  ==> %d of 3 standing keeps promoted to WAVE-GENERAL." % len(keeps_promoted))


if __name__ == "__main__":
    main()
