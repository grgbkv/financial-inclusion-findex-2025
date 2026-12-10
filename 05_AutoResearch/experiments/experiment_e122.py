"""E122 — the B60 level-break screen, ledger-wide (agenda 77.3 = v20 item 55). Registered 2026-11-02 BEFORE running
(slot 1 / B2; exploratory; earns nothing).

FRAME: pan_dev (group all). For every indicator column c and adjacent wave pair (a, b) with >= 30 economies reporting
both: s = c_b - c_a (pp); dir = max(share s > 0, share s < 0); m = median s; A = median account_t_d step on the SAME
economies. FLAG (B60 literal): dir >= 0.90 AND |m| > 2|A|. Floored flag: also |m| >= 5pp.
C1: fin24aP 2017->2021 must flag, else INVALID. P1: 2017->21 has the highest flag rate among steps with >= 30 eligible
pairs. P2: of thin-frame (column, step) pairs where BOTH subgroup cells flag (own account step), >= 80% also flag at the
headline (UNINFORMATIVE if < 10 pairs).
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

STEPS = list(zip(YEARS, YEARS[1:]))
SKIP = {"year", "pop_adult", "group", "group2", "countrynewwb", "codewb", "regionwb24_hi", "incomegroupwb24"}
AX = {"education": ("secondary edu or more", "prim edu or less"), "age_cat": ("age 25+", "ages 15-24"),
      "laborforce": ("in laborforce", "out of laborforce")}

print("=" * 108)
print("E122 — B60 level-break screen over every multi-wave country column (developing panel)")
print("=" * 108)
fx = Findex()
cols = [c for c in fx.raw.columns if c not in SKIP]


def screen(frame, label):
    acc = frame.pivot_table(index="countrynewwb", columns="year", values="account_t_d") * 100
    rows = []
    for c in cols:
        P = frame.pivot_table(index="countrynewwb", columns="year", values=c) * 100
        for a, b in STEPS:
            if a not in P or b not in P:
                continue
            s = (P[b] - P[a]).dropna()
            if len(s) < 30:
                continue
            A = float((acc[b] - acc[a]).reindex(s.index).median())
            m = float(s.median())
            d = float(max((s > 0).mean(), (s < 0).mean()))
            fl = d >= 0.90 and abs(m) > 2 * abs(A)
            rows.append({"frame": label, "col": c, "step": f"{a}->{b}", "n": len(s), "dir": round(d, 3),
                         "median_step": round(m, 2), "acc_step": round(A, 2), "flag": fl,
                         "flag_floor": fl and abs(m) >= 5})
    return pd.DataFrame(rows)


H = screen(fx.pan_dev, "all")
print(f"eligible (column, step) pairs: {len(H)}  (structural count registered: 272)")
c1 = H[(H["col"] == "fin24aP") & (H["step"] == "2017->2021")]
print("\nC1 instrument check, fin24aP 2017->2021:")
print(c1.to_string(index=False))
valid = bool(len(c1) and c1["flag"].iloc[0])
print(f"C1 {'PASS' if valid else 'FAIL -> SCREEN INVALID'}")
if not valid:
    H.to_csv("e122_flags.csv", index=False)
    raise SystemExit("INVALID")

print("\n" + "-" * 108)
print("FLAG RATES by transition (headline, group all)")
print("-" * 108)
rate = H.groupby("step").agg(eligible=("flag", "size"), flags=("flag", "sum"), floored=("flag_floor", "sum"),
                             acc_step=("acc_step", "median"))
rate["rate"] = (rate["flags"] / rate["eligible"]).round(3)
print(rate.to_string())
big = rate[rate["eligible"] >= 30]
top = big["rate"].idxmax()
print(f"P1: highest flag rate (steps with >= 30 eligible) = {top} -> {'HIT' if top == '2017->2021' else 'MISS'}")

F = H[H["flag"]].copy()
F["module"] = F["col"].str.extract(r"^([a-z]+[0-9]*)")[0]
print(f"\nflagged pairs: {len(F)} of {len(H)} (floored |m| >= 5: {int(H['flag_floor'].sum())}); "
      f"distinct columns {F['col'].nunique()}")
print("flags by module x step:")
print(F.groupby(["module", "step"]).size().unstack(fill_value=0).to_string())

print("\n" + "-" * 108)
print("B16 / B60 — headline median level path of every flagged column (same economies per wave, pp)")
print("-" * 108)
dev = fx.pan_dev
for c in sorted(F["col"].unique()):
    P = dev.pivot_table(index="countrynewwb", columns="year", values=c) * 100
    path = " ".join(f"{y} {P[y].median():5.1f}({P[y].notna().sum()})" for y in YEARS if y in P and P[y].notna().any())
    st = ", ".join(f"{r.step} m{r.median_step:+.1f}/A{r.acc_step:+.1f}/dir{r.dir:.0%}"
                   for r in F[F["col"] == c].itertuples())
    print(f"{c:28s} {path} | {st}")

print("\n" + "-" * 108)
print("SECONDARY — thin frames (pan_grp developing panel): the same screen on each subgroup's cells")
print("-" * 108)
grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
hset = set(zip(F["col"], F["step"]))
helig = set(zip(H["col"], H["step"]))
both_tot, both_hit, out = 0, 0, [H]
for ax, (hi, lo) in AX.items():
    S = {k: screen(grp[(grp["group"] == ax) & (grp["group2"] == k)], f"{ax}:{k}") for k in (hi, lo)}
    out += list(S.values())
    fl = {k: set(zip(S[k].loc[S[k]["flag"], "col"], S[k].loc[S[k]["flag"], "step"])) for k in S}
    both = (fl[hi] & fl[lo]) & helig
    one = (fl[hi] ^ fl[lo])
    hit = both & hset
    both_tot += len(both)
    both_hit += len(hit)
    print(f"{ax:10s} eligible {len(S[hi])}/{len(S[lo])}; flags {len(fl[hi])}/{len(fl[lo])}; both-cells {len(both)} "
          f"(of which headline-flagged {len(hit)}); one-cell-only {len(one)}")
    for c, st in sorted(one):
        k = hi if (c, st) in fl[hi] else lo
        r = S[k][(S[k]["col"] == c) & (S[k]["step"] == st)].iloc[0]
        print(f"    one-cell only: {c} {st} [{k}] m {r.median_step:+.1f} A {r.acc_step:+.1f} dir {r.dir:.0%}"
              f" | headline flag {(c, st) in hset}")
sh = both_hit / both_tot if both_tot else float("nan")
p2 = "UNINFORMATIVE" if both_tot < 10 else "HIT" if sh >= 0.80 else "MISS"
print(f"P2: both-cell flags also at headline {both_hit} / {both_tot} ({sh:.0%}) -> {p2}")
pd.concat(out).to_csv("e122_flags.csv", index=False)
print("\nwrote e122_flags.csv")
