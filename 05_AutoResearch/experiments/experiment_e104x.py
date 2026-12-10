"""E104x — EXPLORATORY structural mapping of the untouched fin24 columns (2026-10-10). Earns nothing.
No anchor correlation is computed: identities and value ranges only."""
import numpy as np
import pandas as pd

from harness import Findex

fx = Findex()
D = fx.pan_dev
SRC = ["bor", "fam", "other", "sav", "sell", "work"]
for y in (2021, 2024):
    d = D[D["year"] == y].set_index("countrynewwb")
    print(f"\n===== wave {y} (pan_dev group=='all', {len(d)} economies) =====")
    print(f"fin24aSD_ND n {d['fin24aSD_ND'].notna().sum()}  fin24aVD n {d['fin24aVD'].notna().sum()}  "
          f"median SD_ND+VD {np.nanmedian(d['fin24aSD_ND'] + d['fin24aVD']):.4f}")
    rows = []
    for s in SRC:
        a, b, t = d[f"fin24{s}_SD_ND"], d[f"fin24{s}_VD"], d[f"fin24{s}"]
        dev_sum = (t - (a + b)).abs()
        dev_cond = (t - (a * d["fin24aSD_ND"] + b * d["fin24aVD"])).abs()
        rows.append({"src": s, "n_SDND": a.notna().sum(), "n_VD": b.notna().sum(), "n_tot": t.notna().sum(),
                     "SDND_range": f"{a.min():.3f}-{a.max():.3f}", "VD_range": f"{b.min():.3f}-{b.max():.3f}",
                     "medAD_sum_pp": round(np.nanmedian(dev_sum) * 100, 3),
                     "medAD_cond_pp": round(np.nanmedian(dev_cond) * 100, 3),
                     "maxAD_cond_pp": round(np.nanmax(dev_cond) * 100, 3)})
    print(pd.DataFrame(rows).to_string(index=False))
    sd = sum(d[f"fin24{s}_SD_ND"] for s in SRC)
    vd = sum(d[f"fin24{s}_VD"] for s in SRC)
    tt = sum(d[f"fin24{s}"] for s in SRC)
    print(f"sum of six _SD_ND: median {np.nanmedian(sd):.4f} [{np.nanmin(sd):.3f}, {np.nanmax(sd):.3f}]")
    print(f"sum of six _VD   : median {np.nanmedian(vd):.4f} [{np.nanmin(vd):.3f}, {np.nanmax(vd):.3f}]")
    print(f"sum of six totals: median {np.nanmedian(tt):.4f}; vs fin24aSD_ND+fin24aVD median "
          f"{np.nanmedian(tt - (d['fin24aSD_ND'] + d['fin24aVD'])):+.4f}")
d = D[D["year"] == 2024].set_index("countrynewwb")
print("\n===== 2024 other untouched columns =====")
for c in ["fin24ba", "fin24bb", "fin24bc", "fin24bd", "fin24c", "fin24d1", "fin24d1_s", "fin24d2", "fin24d2_s",
          "fin24d3", "fin24d3_s"]:
    v = d[c]
    print(f"{c:<11} n {v.notna().sum():>3}  median {np.nanmedian(v):.3f}  range {v.min():.3f}-{v.max():.3f}")
s4 = d["fin24ba"] + d["fin24bb"] + d["fin24bc"] + d["fin24bd"]
print(f"fin24ba+bb+bc+bd median {np.nanmedian(s4):.4f} range {s4.min():.3f}-{s4.max():.3f}")
for k in (1, 2, 3):
    r = d[f"fin24d{k}_s"] / d[f"fin24d{k}"]
    print(f"fin24d{k}_s / fin24d{k}: median {np.nanmedian(r):.3f} (n {r.notna().sum()})")
