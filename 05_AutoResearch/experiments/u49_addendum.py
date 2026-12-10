"""U49 ADDENDUM. POST-HOC AND LABELLED. Earns nothing; the verdict stands exactly as run.

Clause 2's excluder was keyed on a WORD IN A SCHEMA (`med_dev`, `max_dev`, `m3`) rather than on
the RELATION a schema records, and it over-excluded. It is B45's own defect one level down: B45
says a freshness rule is written at the grain of the CELL the experiment computes, and this code
wrote it at the grain of a column NAME appearing in a file whose header happens to contain a
deviation word. The verdict is NOT re-run on the repaired family — the outcome for the
wrongly-excluded columns is already visible in the run's own PEEKED REFERENCE arm, so a repair
here would be a family change after seeing the answer (the E84 -> E85 repair was admissible only
because no outcome had been seen). The corrected reading is printed as a post-hoc number.
"""
import numpy as np
import pandas as pd

from micro import Micro, COUNTRY_CSV

pd.set_option("display.width", 220)

ASK_SPLIT = 99.99
TOL = 1.0
DECLARED = ["fh1", "fh2", "fin3", "fin7", "fin8", "fin11_0", "fin11_1", "fin14c", "fin15",
            "fin16", "fin17a", "fin17c", "fin19", "fin20", "fin21", "fin22a", "fin22b",
            "fin22d", "fin22e", "fin26b", "fin35", "fin41"]

print("=" * 112)
print("U49 ADDENDUM — POST-HOC, LABELLED, EARNS NOTHING. The verdict stands as run.")
print("=" * 112)

# ------------------------------------------------------------------ 1. the relation, per artifact
print("\n" + "=" * 112)
print("1. WHAT RELATION DOES EACH EXCLUDING ARTIFACT ACTUALLY RECORD?")
print("=" * 112)
REL = {
    "u38_addendum.csv": ("MICRO-vs-COUNTRY deviation", True,
                         "17 mapped micro/country pairs, median and max |dev| in pp"),
    "u38_addendum.txt":  ("MICRO-vs-COUNTRY deviation", True, "the same table in prose"),
    "u48_addendum.txt":  ("MICRO-vs-COUNTRY deviation", True,
                          "14 columns, ask_med and max |dev| pp, the reading item 40.4 came from"),
    "u33_addendum.txt":  ("MICRO-vs-COUNTRY deviation", True,
                          "fin17b / fin17e / fin17f on two denominators — NOT in the "
                          "registration's hand-written list of 22"),
    "e72x_bases.csv":    ("COUNTRY-level implied-base arithmetic", False,
                          "level / share -> implied base, matched against a named COUNTRY column; "
                          "no micro file is read anywhere in it"),
    "e72x_addendum.txt": ("COUNTRY-level implied-base arithmetic", False, "the same, in prose"),
}
print(f"{'artifact':22s} {'relation':40s} {'excludes?':>10s}  what it holds")
for a, (rel, ok, what) in REL.items():
    print(f"{a:22s} {rel:40s} {'YES' if ok else 'NO':>10s}  {what}")
print("\n   The defect: clause 2 tested `does this file's header contain med_dev / max_dev / m3`.")
print("   `e72x_bases.csv`'s header contains `med_dev_pp` and records a COUNTRY-only statistic.")
print("   26 candidates were excluded by it and by its prose twin, and by nothing else.")

# ------------------------------------------------------------------ 2. the corrected set
print("\n" + "=" * 112)
print("2. THE CORRECTED EXCLUSION SET")
print("=" * 112)
mi = Micro()
df = mi.df
cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
cf["year"] = cf["year"].replace(2022, 2021)
cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")].set_index("countrynewwb")
cands = [c for c in df.columns
         if c in cf.columns and c not in {"year", "pop_adult"} and not c.startswith("con")]

AS_RUN = sorted(pd.read_csv("u49_peeked_reference.csv")["col"])
CORRECT = sorted(set(DECLARED) | {"fin17b", "fin17e", "fin17f"})
over = sorted(set(AS_RUN) - set(CORRECT))
print(f"   candidates                                    : {len(cands)}")
print(f"   excluded BY THE RUN                           : {len(AS_RUN)}")
print(f"   correctly excluded (a micro-vs-country dev)   : {len(CORRECT)}")
print(f"     = the registration's 22, plus fin17b / fin17e / fin17f from u33_addendum.txt,")
print(f"       which the hand-written list MISSED — the detector found 3 real ones")
print(f"   OVER-excluded (by a country-only statistic)   : {len(over)}")
print(f"     {over}")
print(f"   fresh family AS RUN                           : {len(cands) - len(AS_RUN)}")
print(f"   fresh family CORRECTED                        : {len(cands) - len(CORRECT)}")

# ------------------------------------------------------------------ 3. post-hoc reading
print("\n" + "=" * 112)
print("3. THE PRIMARY ON THE CORRECTED FAMILY — POST-HOC, EARNING NOTHING")
print("=" * 112)
A = pd.read_csv("u49_pairs.csv")          # the 23 fresh as run
B = pd.read_csv("u49_peeked_reference.csv")  # the 51 excluded as run
U = pd.concat([A, B], ignore_index=True)
U = U[~U["col"].isin(CORRECT)]
UI = U[U["entered"]].copy()
UI["ask_hi"] = UI["ask_med"] >= ASK_SPLIT
UI["m3_pass"] = UI["dev_med"] <= TOL
rho_c = float(UI["ask_med"].corr(UI["dev_med"], method="spearman"))
rng = np.random.default_rng(49)
bs = []
for _ in range(2000):
    g = UI.iloc[rng.choice(len(UI), len(UI), replace=True)]
    if g["ask_med"].nunique() >= 3 and g["dev_med"].nunique() >= 3:
        bs.append(float(g["ask_med"].corr(g["dev_med"], method="spearman")))
print(f"   corrected frame: {len(UI)} pairs entering (of {len(cands) - len(CORRECT)} corrected-fresh)")
print(f"   rho = {rho_c:+.4f}   2,000-draw interval [{np.percentile(bs,2.5):+.4f}, "
      f"{np.percentile(bs,97.5):+.4f}]")
print(f"   AS RUN, for comparison: rho = -0.9040 on 20 pairs, interval [-0.9599, -0.7219]")
hi, lo = UI[UI["ask_hi"]], UI[~UI["ask_hi"]]
print(f"\n   ask_med >= {ASK_SPLIT}: {len(hi)} pairs, M3 pass {int(hi['m3_pass'].sum())}, "
      f"mean dev {hi['dev_med'].mean():.3f}pp, max dev {hi['dev_med'].max():.3f}pp")
print(f"   ask_med <  {ASK_SPLIT}: {len(lo)} pairs, M3 pass {int(lo['m3_pass'].sum())}, "
      f"mean dev {lo['dev_med'].mean():.3f}pp, min dev {lo['dev_med'].min():.3f}pp")
print(f"   separation margin = {lo['dev_med'].min() - hi['dev_med'].max():+.3f}pp")
ex_hi = hi[~hi["m3_pass"]]
print(f"\n   HIGH-ask FAILS on the corrected family ({len(ex_hi)}):")
for _, r in ex_hi.sort_values("dev_med", ascending=False).iterrows():
    print(f"     {r['col']:12s} ask {r['ask_med']:6.2f}  dev_med {r['dev_med']:8.3f}  "
          f"dev_max {r['dev_max']:8.3f}  economies {int(r['n_econ'])}")
print(f"   LOW-ask PASSES on the corrected family "
      f"({int(lo['m3_pass'].sum())}): {sorted(lo[lo['m3_pass']]['col'])}")
print("\n   The DIRECTION and the MAGNITUDE of the finding are unchanged by the repair; what the")
print("   repair changes is how many pairs the registered number was computed on. That is the")
print("   reason this is reported and the verdict is not re-run: nothing turns on it, which is")
print("   exactly when a defect of this kind should be written down.")

# ------------------------------------------------------------------ 4. the DK/RF structure
print("\n" + "=" * 112)
print("4. WHY BOTH RECODINGS GIVE THE SAME FIVE PASSES (the leg-1 result, explained structurally)")
print("=" * 112)
print(f"{'col':12s} {'n non-null':>11s} {'value 1':>9s} {'value 2':>9s} {'DK (3)':>8s} "
      f"{'RF (4)':>8s} {'DK+RF share':>12s}")
for c in ["fin42", "fin30", "fh2a", "fin22f", "fin24c", "fin26a", "fin10", "fin22c"]:
    v = pd.to_numeric(df[c], errors="coerce")
    nn = int(v.notna().sum())
    n1, n2, n3, n4 = [int((v == k).sum()) for k in (1, 2, 3, 4)]
    print(f"{c:12s} {nn:11d} {n1:9d} {n2:9d} {n3:8d} {n4:8d} "
          f"{(n3+n4)/nn*100 if nn else np.nan:11.3f}%")
print("\n   The five exact reproducers are not exact because DK/RF is absent — DK/RF is present in")
print("   all of them — they are exact because their asked set IS the population the country file")
print("   publishes on, and the country file evidently places DK/RF in the denominator as a `no`.")
print("   Leg 1 (DK/RF dropped) still passes the same five because the country file's own")
print("   convention is being reproduced in the pass cases and missed by miles in the fail cases,")
print("   where the gap is 5-68pp of DENOMINATOR and a few tenths of a point of DK/RF cannot")
print("   close it. B35: this is a statement about DENOMINATORS, not about who was asked.")

# ------------------------------------------------------------------ 5. the candidate rule
print("\n" + "=" * 112)
print("5. CANDIDATE RULE, recorded and not adopted this cycle (the item-34.5 precedent)")
print("=" * 112)
print("   A freshness or peek-exclusion detector must be keyed on the RELATION a committed")
print("   artifact records, and the registration must name, per artifact, WHICH relation that is.")
print("   A schema word is not a relation: `med_dev_pp` appears in a country-only implied-base")
print("   table and in a micro-versus-country M3 table, and the two exclude different things.")
print("   B45 moved the grain from COLUMN to CELL; this moves it from CELL-BY-SCHEMA-WORD to")
print("   CELL-BY-RELATION, which is what B45's own text already says and its first")
print("   implementation did not do.")
print("\n   And the symmetric half, which is the part worth having: the run's detector found THREE")
print("   correct exclusions the registration's hand-written list had MISSED (fin17b, fin17e,")
print("   fin17f, in u33_addendum.txt). A mechanical excluder and a hand list fail in opposite")
print("   directions, and a registration should carry BOTH and print the difference — which is")
print("   what B44 already requires and what caught this.")
