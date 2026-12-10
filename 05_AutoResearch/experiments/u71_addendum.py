"""U71 POST-HOC addendum (earns nothing): which country column does micro fin22a == 1 reproduce? Diagnoses the M3
failure (median |dev| 2.82pp vs country fin22a)."""
import warnings

import numpy as np

from harness import Findex
from micro import Micro

warnings.filterwarnings("ignore")
mi, fx = Micro(), Findex()
df = mi.df
CT = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")].drop_duplicates("codewb") \
    .set_index("codewb")
b = df[df["fin22a"].isin([1, 2, 3, 4])]
for nm, base in (("base fin22a in 1..4", b), ("base all respondents (null -> 0)", df[df["economycode"].isin(b["economycode"])])):
    mic = base.groupby("economycode").apply(lambda t: 100 * np.average(t["fin22a"] == 1, weights=t["wgt"]))
    for col in ("fin22a", "fin22a_1", "fin22a_22a1_22g_d"):
        dv = (mic - CT[col].reindex(mic.index) * 100).abs().dropna()
        print(f"{nm:34s} vs {col:20s} n {len(dv):3d} median |dev| {dv.median():6.3f} max {dv.max():6.3f}")
print("micro columns starting fin22:", [c for c in df.columns if c.startswith("fin22")])
print("\nfin22a_1 value set", sorted(df["fin22a_1"].dropna().unique().tolist()), "null", df["fin22a_1"].isna().sum())
u = (b["fin22a"] == 1) | (b["fin22a_1"] == 1)
mic = b.assign(u=u).groupby("economycode").apply(lambda t: 100 * np.average(t["u"], weights=t["wgt"]))
for col in ("fin22a", "fin22a_22a1_22g_d"):
    dv = (mic - CT[col].reindex(mic.index) * 100).abs().dropna()
    print(f"micro (fin22a==1 OR fin22a_1==1) vs {col:20s} n {len(dv):3d} median |dev| {dv.median():6.3f} max {dv.max():6.3f}")
