"""U34 REPAIR (unregistered recomputation, 2026-09-08).

NOT a new experiment. U36x/U36 found, by accident and while testing something else, that
`emp_in` is coded 1/2 in the micro file and not 1/0. `micro_experiment_u34.py`'s AXES entry
defines "out of the labour force" as `emp_in == 0`, which selects ZERO respondents, so U34's
entire LABORFORCE axis was silently lost. U34's write-up recorded "60 of a possible 72 cells
tested (12 dropped on M2 or the 10-economy floor)"; the 12 are exactly the 12 laborforce cells
and the stated cause is wrong.

This script re-runs U34's OWN registered design, unchanged except for the corrected mask, so
the correction can be discharged in the cycle that opened it rather than deferred. It writes no
status: under B26 a re-audit of this kind may tighten and may not loosen, and this one changes
a count and a cause, not a ruling.
"""
import numpy as np
import pandas as pd

import micro_experiment_u34 as U34
from micro import Micro

# the ONLY change: emp_in is coded 1/2, so "out of the labour force" is 2, not 0.
U34.AXES = [a if a[0] != "laborforce" else
            ("laborforce", "emp_in",
             lambda d: pd.to_numeric(d["emp_in"], errors="coerce") == 1,
             lambda d: pd.to_numeric(d["emp_in"], errors="coerce") == 2,
             "in labour force", "out")
            for a in U34.AXES]

print("=" * 112)
print("U34 REPAIR — U34's registered design re-run with `emp_in == 2` for 'out of the labour")
print("             force'. Everything else, including the seed and the bars, is untouched.")
print("=" * 112)
print("ORIGINAL RUN (u34_run.txt): 60 of a possible 72 cells tested; 12 dropped, attributed to")
print("             'M2 or the 10-economy floor'. TRUE CAUSE: a mask selecting zero respondents.")
print("             Original verdict: KEEP  (H1 0 of 36 = 0.0% · H2 +29.2pp)")
print()

mi = Micro()
members, coding, base_mask, arms = U34.u34x(mi)
R = U34.u34(mi, members, coding, base_mask)

lf = R[R["axis"] == "laborforce"]
print("\n" + "=" * 112)
print("REPAIR SUMMARY — what the recovered LABORFORCE axis contributes")
print("=" * 112)
print("  laborforce cells recovered: %d" % len(lf))
print("  of which |gap| >= 5pp: %d, disagreeing with their within-country majority: %d"
      % (int((lf["stratum"] == ">=5pp").sum()),
         int(lf[lf["stratum"] == ">=5pp"]["dis"].sum())))
print("  of which |gap| <  5pp: %d, disagreeing: %d"
      % (int((lf["stratum"] == "<5pp").sum()),
         int(lf[lf["stratum"] == "<5pp"]["dis"].sum())))
print("\n  every recovered laborforce cell:")
for _, r in lf.iterrows():
    print("    %-16s gap %+7.2fpp  same-sign %5.1f%% of %3d economies  %-6s  %s"
          % (r["item"], r["gap"], r["same"], int(r["k"]), r["stratum"],
             "DISAGREE" if r["dis"] else "agrees"))
print("\n  U34's registered verdict is decided by the two bars printed above by u34() itself.")
print("  This script changes no status (B26): it corrects a CELL COUNT and the stated CAUSE of")
print("  twelve drops. The direction of any change to the bars is printed above, not asserted.")
