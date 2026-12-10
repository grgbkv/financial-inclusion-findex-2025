"""U38 ADDENDUM — UNREGISTERED DIAGNOSTIC. Earns nothing; carries no verdict.

WHY IT EXISTS. U38's Arm B was registered over "every micro column with an IDENTICALLY-NAMED
country-file column". That operationalisation turned out to have NO POWER to answer its own
question: the name-match rule selected 40 columns, ALL of them `con*`, ALL behind question filters
(per-economy non-null rate 0.01-0.86), while every headline outcome the ledger actually analyses
carries a DIFFERENTLY-NAMED country twin (`account`->`account_t_d`, `saved`->`save_any_t_d`,
`anydigpayment`->`g20_any`, ...) and was excluded by the very rule meant to find it. `fin22a`, the
column the claim was about, did not enter at all (it is `categorical`, not rate-valued).

The registered verdict stands as run: CLAIM B is a DISCARD at 100.0% against a bar of 20%. This file
does NOT revise it. It runs the audit the claim MEANT to run -- U34's own COUNTRY_TWIN map, U34's own
binarise convention -- so that next cycle has a registrable statistic instead of a broken one.
Nothing below may be cited as a verdict without a fresh registration (B15/B26).
"""
import numpy as np
import pandas as pd

from micro import Micro, COUNTRY_CSV

TOL = 1.0
NAME_MAP = {"Czech Republic": "Czechia", "Slovak Republic": "Slovakia"}
# the mapping the ledger already uses (micro_experiment_u34.py), extended with fin31/fin34/fh
COUNTRY_TWIN = {"account": "account_t_d", "account_fin": "fiaccount_t_d",
                "account_mob": "mobileaccount_t_d", "saved": "save_any_t_d",
                "borrowed": "borrow_any_t_d", "anydigpayment": "g20_any",
                "dig_account": "dig_acc", "merchantpay_dig": "merchant_pay",
                "fin17a": "fin17a", "fin17c": "fin17c", "fin22a": "fin22a",
                "fin22b": "fin22b", "fin22d": "fin22d", "fin22e": "fin22e",
                "internet_use": "internet", "fh1": "fh1", "fh2": "fh2"}
# U33x's residual convention: 1/2 substantive, 3+ residual -> missing
CODED_1TO5 = {"fin17a", "fin17c", "fin22a", "fin22b", "fin22d", "fin22e"}


def binarise(s, residual_to_missing):
    v = pd.to_numeric(s, errors="coerce")
    out = (v == 1).astype(float)
    out[v.isna()] = np.nan
    if residual_to_missing:
        out[v >= 3] = np.nan
    return out


mi = Micro()
df = mi.df
cf = pd.read_csv(COUNTRY_CSV, low_memory=False)
cf["year"] = cf["year"].replace(2022, 2021)
cf = cf[(cf["year"] == 2024) & (cf["group"] == "all")]
cf = cf[~cf.index.duplicated()].set_index("countrynewwb")

print("=" * 92)
print("U38 ADDENDUM — the M3 audit Arm B MEANT to run (unregistered diagnostic)")
print("=" * 92)
print(f"{'micro':20s} {'country':18s} {'n_ec':>5s} {'med|dev|':>9s} {'max|dev|':>9s} "
      f"{'>1pp':>6s} {'ask':>6s}")
rows = []
for mc, cc in COUNTRY_TWIN.items():
    if mc not in df.columns or cc not in cf.columns:
        continue
    y = binarise(df[mc], mc in CODED_1TO5)
    work = pd.DataFrame({"economy": df["economy"], "y": y, "w": df["wgt"]}).dropna()
    ask = df.groupby("economy")[mc].apply(lambda s: s.notna().mean())
    ask = float(ask[ask > 0].median())
    devs = []
    for e, g in work.groupby("economy"):
        if len(g) < 30:
            continue
        key = NAME_MAP.get(e, e)
        if key not in cf.index or pd.isna(cf.loc[key, cc]):
            continue
        mv = float(np.average(g["y"], weights=g["w"])) * 100.0
        devs.append(abs(mv - float(cf.loc[key, cc]) * 100.0))
    if len(devs) < 10:
        continue
    devs = np.array(devs)
    rows.append({"micro": mc, "country": cc, "n_ec": len(devs),
                 "med": float(np.median(devs)), "mx": float(devs.max()),
                 "gt": float((devs > TOL).mean()), "ask": ask})
D = pd.DataFrame(rows).sort_values("med", ascending=False)
for _, r in D.iterrows():
    print(f"{r['micro']:20s} {r['country']:18s} {r['n_ec']:5d} {r['med']:9.3f} {r['mx']:9.3f} "
          f"{r['gt']:6.2f} {r['ask']:6.2f}")

n_bad = int((D["med"] > TOL).sum())
print(f"\ncolumns with median |dev| > {TOL:.1f}pp : {n_bad} of {len(D)} "
      f"({n_bad/len(D)*100:.1f}%)")
print("REGISTERED BAR WAS < 20% — but this is NOT the registered family, so this number carries")
print("no verdict. It is the statistic to register next cycle.")

print("\n--- `fin22a`, the column U32 left UNEXPLAINED, on its own twin ---")
f = D[D["micro"] == "fin22a"]
if len(f):
    r = f.iloc[0]
    rank = int((D["med"] > r["med"]).sum()) + 1
    print(f"  fin22a  median |dev| {r['med']:.3f}pp  max {r['mx']:.3f}pp  "
          f"rank {rank} of {len(D)}  ({r['n_ec']} economies)")
    print(f"  {'IT IS THE OUTLIER' if rank == 1 else 'it is NOT the worst column'} of this family.")
else:
    print("  fin22a not comparable")
D.to_csv("u38_addendum.csv", index=False)
print("\nwritten to u38_addendum.csv")
