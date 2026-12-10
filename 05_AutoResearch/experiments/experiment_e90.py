"""E90 — agenda item 43.2. B21 depths on E89's lens-split cells: is a RECURRENT split a different
object from a SINGLE one? Registered 2026-09-28 BEFORE running.

PRIMARY: D = median ascent depth(RECURRENT-W) - median ascent depth(SINGLE-W) >= +2, predicted
POSITIVE (B15), AND label-permutation p_perm <= 0.10 (5,000 shuffles, one-sided).
INCONCLUSIVE if either class has < 3 cells. D <= -2 is the opposite pattern, not a keep.
SECONDARY 1: mean Jaccard of ascent-removal sets across a recurrent pair's windows (bar 0.30,
decides nothing). SECONDARY 2: the same D on fragility depth; SINGLE-U depths printed.
"""
import numpy as np
import pandas as pd

from harness import Findex

pd.set_option("display.width", 220)

FAMILY = ["fin37_39_acc", "fin37_39a", "fin37_39b", "fin42_acc"]
ANCHORS = ["g20_any", "account_t_d", "save_any_t_d"]
WAVES = [2014, 2017, 2021, 2024]
BAR = 0.30
CAP = 10
N_PERM = 5000

print("=" * 108)
print("E90 — B21 depths on E89's lens-split cells (agenda item 43.2)")
print("=" * 108)
print("\nB46 worked cell: RECURRENT-W (3,4,5) median 4; SINGLE-W (1,1,2) median 1; D = +3 >= +2,")
print("   POSITIVE = recurrent splits take more removals to close. Inequality and English agree.")

fx = Findex()
dev = fx.pan_dev
G = pd.read_csv("e89_grid.csv")


def wide(col):
    w = dev[dev["year"].isin(WAVES)].pivot_table(index="countrynewwb", columns="year",
                                                 values=col) * 100.0
    return w.reindex(columns=WAVES)


panels = {c: wide(c) for c in FAMILY + ANCHORS}
pop = dev[dev["year"] == 2024].set_index("countrynewwb")["pop_adult"]

SETS = {}
for it in FAMILY:
    ok = panels[it].notna().all(axis=1)
    for a in ANCHORS:
        ok &= panels[a].reindex(panels[it].index).notna().all(axis=1)
    ok &= pop.reindex(panels[it].index).notna()
    SETS[it] = sorted(panels[it].index[ok])


def r_lens(dx, dy, w, lens):
    if lens == "w":
        r, _ = Findex.weighted_corr(dx, dy, w)
        return r
    return float(np.corrcoef(dx, dy)[0, 1])


def greedy(dx, dy, w, lens, direction):
    """direction 'up': remove the economy that most RAISES r until r >= BAR.
       direction 'down': remove the economy that most LOWERS r until r < BAR."""
    idx = list(dx.index)
    removed = []
    r = r_lens(dx, dy, w, lens)
    done = (r >= BAR) if direction == "up" else (r < BAR)
    while not done and len(removed) < CAP:
        best, who = None, None
        for e in idx:
            k = [i for i in idx if i != e]
            r1 = r_lens(dx[k], dy[k], w[k], lens)
            if pd.isna(r1):
                continue
            if best is None or (r1 > best if direction == "up" else r1 < best):
                best, who = r1, e
        idx.remove(who)
        removed.append(who)
        r = best
        done = (r >= BAR) if direction == "up" else (r < BAR)
    depth = len(removed) if done else CAP + 1
    return depth, removed, r


# ------------------------------------------------------------------ family
S = G[G["pass_w"] != G["pass_u"]].copy()
S["dir"] = np.where(S["pass_w"], "W", "U")
cnt = S.groupby(["item", "anchor", "dir"]).size().rename("n_same").reset_index()
S = S.merge(cnt, on=["item", "anchor", "dir"])
S["cls"] = np.where(S["n_same"] >= 2, "RECURRENT", "SINGLE")
print(f"\nFAMILY: {len(S)} split cells of 36 — "
      f"RECURRENT-W {((S.cls=='RECURRENT')&(S.dir=='W')).sum()}, "
      f"RECURRENT-U {((S.cls=='RECURRENT')&(S.dir=='U')).sum()}, "
      f"SINGLE-W {((S.cls=='SINGLE')&(S.dir=='W')).sum()}, "
      f"SINGLE-U {((S.cls=='SINGLE')&(S.dir=='U')).sum()}")

# ------------------------------------------------------------------ compute
rows = []
for _, c in S.iterrows():
    it, a, t0, t1 = c["item"], c["anchor"], int(c["t0"]), int(c["t1"])
    s = SETS[it]
    dxi = (panels[it].loc[s, t1] - panels[it].loc[s, t0])
    dxa = (panels[a].loc[s, t1] - panels[a].loc[s, t0])
    ww = pop.reindex(s)
    rw = r_lens(dxi, dxa, ww, "w")
    ru = r_lens(dxi, dxa, ww, "u")
    if abs(rw - c["r_w"]) > 0.005 or abs(ru - c["r_u"]) > 0.005:
        raise SystemExit(f"ABORT (E35 rule): {it} {a} {t0}->{t1} does not reproduce "
                         f"({rw:+.3f}/{ru:+.3f} vs {c['r_w']:+.3f}/{c['r_u']:+.3f})")
    fail_l, pass_l = ("u", "w") if c["dir"] == "W" else ("w", "u")
    a_d, a_rm, a_r = greedy(dxi, dxa, ww, fail_l, "up")
    f_d, f_rm, f_r = greedy(dxi, dxa, ww, pass_l, "down")
    rows.append({"item": it, "anchor": a, "window": f"{t0}->{t1}", "dir": c["dir"],
                 "cls": c["cls"], "r_w": rw, "r_u": ru,
                 "ascent_depth": a_d, "ascent_r": a_r, "ascent_removed": "; ".join(a_rm),
                 "fragility_depth": f_d, "fragility_r": f_r,
                 "fragility_removed": "; ".join(f_rm)})
R = pd.DataFrame(rows)
R.to_csv("e90_cells.csv", index=False)
print("\nreproduction check: all cells reproduce e89_grid.csv within 0.005 (E35 rule)")

print(f"\n{'item':13s} {'anchor':13s} {'window':10s} {'dir':3s} {'class':9s} {'r_w':>7s} {'r_u':>7s} "
      f"{'asc':>4s} {'frag':>4s}  ascent removals  |  fragility removals")
for _, r in R.sort_values(["dir", "cls", "item", "anchor", "window"]).iterrows():
    ad = ">10" if r.ascent_depth > CAP else str(r.ascent_depth)
    fd = ">10" if r.fragility_depth > CAP else str(r.fragility_depth)
    print(f"{r['item']:13s} {r['anchor']:13s} {r['window']:10s} {r['dir']:3s} {r['cls']:9s} "
          f"{r.r_w:+7.3f} {r.r_u:+7.3f} {ad:>4s} {fd:>4s}  {r.ascent_removed}  |  {r.fragility_removed}")

# ------------------------------------------------------------------ PRIMARY
W = R[R["dir"] == "W"].reset_index(drop=True)
rec = W[W.cls == "RECURRENT"]["ascent_depth"].values
sgl = W[W.cls == "SINGLE"]["ascent_depth"].values
print("\n" + "=" * 108)
print("PRIMARY — D = median ascent(RECURRENT-W) - median ascent(SINGLE-W)")
print("=" * 108)
print(f"   RECURRENT-W ascent depths (n={len(rec)}): {sorted(rec.tolist())}  median {np.median(rec) if len(rec) else np.nan}")
print(f"   SINGLE-W    ascent depths (n={len(sgl)}): {sorted(sgl.tolist())}  median {np.median(sgl) if len(sgl) else np.nan}")
if len(rec) < 3 or len(sgl) < 3:
    VERDICT = "inconclusive"
    D, p = np.nan, np.nan
    print("   a class holds < 3 cells -> INCONCLUSIVE")
else:
    D = float(np.median(rec) - np.median(sgl))
    rng = np.random.default_rng(90)
    allv = W["ascent_depth"].values
    lab = (W["cls"] == "RECURRENT").values
    ge = 0
    for _ in range(N_PERM):
        pl = rng.permutation(lab)
        dp = np.median(allv[pl]) - np.median(allv[~pl])
        ge += dp >= D
    p = ge / N_PERM
    print(f"   D = {D:+.1f}   p_perm (one-sided, {N_PERM} shuffles) = {p:.4f}")
    if D >= 2 and p <= 0.10:
        VERDICT = "keep"
    elif D <= -2:
        VERDICT = "discard (OPPOSITE PATTERN, B15)"
    else:
        VERDICT = "discard"
    # magnitude companion (B33)
    print(f"   B33 companion: mean ascent RECURRENT-W {rec.mean():.2f} vs SINGLE-W {sgl.mean():.2f} "
          f"(capped cells scored {CAP+1})")

# ------------------------------------------------------------------ SECONDARY 1
print("\n" + "=" * 108)
print("SECONDARY 1 — named-economy overlap of ascent-removal sets across a RECURRENT pair's windows")
print("=" * 108)
jac = []
for (it, a), g in W[W.cls == "RECURRENT"].groupby(["item", "anchor"]):
    sets = [set(x.split("; ")) - {""} for x in g["ascent_removed"]]
    if len(sets) >= 2:
        inter = set.intersection(*sets)
        uni = set.union(*sets)
        j = len(inter) / len(uni) if uni else np.nan
        jac.append(j)
        print(f"   {it:13s} x {a:13s} windows {list(g['window'])}: J = {j:.3f}  shared {sorted(inter)}")
MJ = float(np.nanmean(jac)) if jac else np.nan
print(f"   mean Jaccard = {MJ:.3f}  (bar 0.30, decides nothing) -> "
      f"{'same small economies' if MJ >= 0.30 else 'different economies each window'}")

# ------------------------------------------------------------------ SECONDARY 2
print("\n" + "=" * 108)
print("SECONDARY 2 — fragility depth, same comparison; SINGLE-U cells")
print("=" * 108)
fr = W[W.cls == "RECURRENT"]["fragility_depth"].values
fs = W[W.cls == "SINGLE"]["fragility_depth"].values
if len(fr) and len(fs):
    print(f"   fragility RECURRENT-W {sorted(fr.tolist())} median {np.median(fr)}; "
          f"SINGLE-W {sorted(fs.tolist())} median {np.median(fs)}; D_frag = {np.median(fr)-np.median(fs):+.1f}")
U = R[R["dir"] == "U"]
for _, r in U.iterrows():
    print(f"   SINGLE-U {r['item']} x {r['anchor']} {r['window']}: ascent (weighted) {r.ascent_depth} "
          f"[{r.ascent_removed}]  fragility (unweighted) {r.fragility_depth}")

print("\n" + "=" * 108)
print(f"VERDICT: {VERDICT}   (D = {D:+.1f}, p_perm = {p:.4f})")
print("=" * 108)
print("B22: cross-economy statistic. B10: no significance language on nominal n (71; neff 7.22).")
print("written: e90_cells.csv")
