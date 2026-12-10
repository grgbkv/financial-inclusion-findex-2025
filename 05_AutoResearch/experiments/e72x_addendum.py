"""E72x ADDENDUM (unregistered, exploratory — same computation as E72x.2, printed in full).

E72x.2 printed only its eighteen best matches and the summary line "IDENTIFIED: 30 of 99".
The identification it found is the cycle's most valuable exploratory output and deserves the
full table: the `con` consumer-protection battery — the module the ledger has called
"semantically opaque without a questionnaire" since 2026-08-23 — has its CONDITIONING BASE
recovered by arithmetic. No outcome, no anchor, no correlation. Nothing is ruled here.
"""
import re
import numpy as np
import pandas as pd
from harness import Findex

fx = Findex()
d24 = fx.pan_dev[fx.pan_dev["year"] == 2024].set_index("countrynewwb")
cols = list(fx.raw.columns)
pairs = [(s[:-2], s) for s in cols if s.endswith("_s") and s[:-2] in cols]
CAND = [c for c in ["account_t_d", "fiaccount_t_d", "g20_any", "borrow_any_t_d", "save_any_t_d",
                    "fin24", "fin32", "fin43", "fin34", "fing2p_any", "internet"] if c in cols]

rows = []
for lv, sv in pairs:
    sub = d24[[lv, sv]].dropna()
    sub = sub[sub[sv] > 0]
    if len(sub) < 10:
        continue
    imp = (sub[lv] / sub[sv]) * 100.0
    best, bestdev = None, np.inf
    for c in CAND:
        cv = d24[c].reindex(imp.index) * 100.0
        for nm, series in ((c, cv), ("1-" + c, 100.0 - cv)):
            dev = float(np.nanmedian(np.abs(imp - series)))
            if pd.notna(dev) and dev < bestdev:
                best, bestdev = nm, dev
    rows.append({"module": re.match(r"([a-z]+[0-9]*)", lv).group(1), "level": lv, "n": len(sub),
                 "base_med_pp": round(float(imp.median()), 2),
                 "match": best, "med_dev_pp": round(bestdev, 3)})
B = pd.DataFrame(rows)

print("=" * 88)
print("E72x ADDENDUM — implied base (level/share), FULL identification table")
print("=" * 88)
print(f"pairs with >= 10 developing-panel economies in 2024: {len(B)} of {len(pairs)}")

ID = B[B["med_dev_pp"] <= 1.0]
print(f"\nIDENTIFIED within 1.0pp of a named column: {len(ID)} of {len(B)}")
print("\n--- by matched base ---")
for m, g in ID.groupby("match"):
    print(f"  {m:18s} {len(g):3d} pairs   modules: "
          f"{', '.join(sorted(set(g['module'])))}")

print("\n--- the `con` module specifically (the block the ledger has called opaque) ---")
cb = B[B["module"].str.startswith("con")].sort_values("med_dev_pp")
print(f"{'level':12s} {'n':>4s} {'implied base pp':>16s} {'best match':>16s} {'med|dev|pp':>11s}")
for _, r in cb.iterrows():
    flag = "  <= IDENTIFIED" if r["med_dev_pp"] <= 1.0 else ""
    print(f"{r['level']:12s} {r['n']:4d} {r['base_med_pp']:16.2f} {str(r['match']):>16s} "
          f"{r['med_dev_pp']:11.3f}{flag}")
n_id = int((cb["med_dev_pp"] <= 1.0).sum())
print(f"\ncon pairs identified: {n_id} of {len(cb)}; "
      f"matched base(s): {', '.join(sorted(set(cb[cb['med_dev_pp'] <= 1.0]['match'])))}")

print("\n--- every identified pair, all modules ---")
for _, r in ID.sort_values(["match", "level"]).iterrows():
    print(f"  {r['level']:18s} n={r['n']:3d}  base~{r['base_med_pp']:6.2f}pp  = {r['match']:16s} "
          f"(med|dev| {r['med_dev_pp']:.3f}pp)")
B.to_csv("e72x_bases.csv", index=False)
print("\nfull table written to e72x_bases.csv")
