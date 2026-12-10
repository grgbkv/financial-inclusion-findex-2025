"""U51 — the five-stream rank test (agenda item 47.1). Registered 2026-10-02 BEFORE running.
Subject parent none (the cross-stream ORDERING); data ancestors U14 / U23 / U50. Pays B17.

Base per stream: account == 1 AND stream in {1,2,3}; outcome stream == 1 (through an account);
gap = rate(educ 3) - rate(educ 1), raw wgt pooled.
PRIMARY: D = min(agri, util, wages gaps) - max(pension, transfer gaps); 2,000-draw economy-cluster
bootstrap, ONE economy draw shared by all five streams; KEEP iff 95% lower bound of D > 0 AND M2 on
all ten cells. Predicted sign POSITIVE (B15). Point D (+6.75) is KNOWN and earns nothing.
Derived (lossy): share of draws D > 0. B33 companion: M = mean(private) - mean(institutional).
SECONDARY 1 (B34): intersection of economies contributing to all ten cells. SECONDARY 2 (B28/B29).
"""
import numpy as np
import pandas as pd

from micro import Micro

STREAMS = {"receive_pensions": "inst", "receive_transfers": "inst",
           "receive_agriculture": "priv", "pay_utilities": "priv", "receive_wages": "priv"}
INST = [s for s, k in STREAMS.items() if k == "inst"]
PRIV = [s for s, k in STREAMS.items() if k == "priv"]
N_BOOT = 2000
M2 = 100

print("=" * 108)
print("U51 — five-stream rank test: institutional < private education gaps? (subject parent none)")
print("=" * 108)
print("B46 worked cell: P +6, T +8, A +15, U +26, W +35 -> D = 15 - 8 = +7 > 0 -> ordering holds;"
      " A +7, T +9 -> D = -2 -> breaks.")

mi = Micro()
df = mi.df


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


bases, aggs, point, m2ok = {}, {}, {}, True
for s in STREAMS:
    v = pd.to_numeric(df[s], errors="coerce")
    print(f"\nB30 {s} value set: {v.value_counts(dropna=False).sort_index().to_dict()}")
    a1 = df.loc[v == 1, "account"].mean()
    print(f"   account rate within code 1: {a1:.4f}")
    if a1 < 0.95:  # repair 2026-10-02: U23 records pay_utilities code 1 at account 0.963
        raise SystemExit(f"ABORT: code 1 of {s} is not an account mode (account rate < 0.95)")
    b = df[(df["account"] == 1) & v.isin([1, 2, 3]) & df["educ"].isin([1, 3])].copy()
    b["y"] = (pd.to_numeric(b[s]) == 1).astype(float)
    bases[s] = b
    rates = {}
    for e in (1, 3):
        c = b[b["educ"] == e]
        rates[e] = float(np.average(c["y"], weights=c["wgt"])) * 100
        ok = mi.gate_cell_size(len(c), M2)["ok"]
        m2ok &= ok
        print(f"   educ {e}: rate {rates[e]:6.2f}%  n {len(c):6d}  Kish neff {kish(c['wgt']):8.1f}  "
              f"economies {c['economy'].nunique():3d}  M2 {'ok' if ok else 'FAIL'}")
    point[s] = rates[3] - rates[1]
    print(f"   gap {point[s]:+.2f}pp")
    g = b.assign(wy=b["wgt"] * b["y"]).groupby(["economy", "educ"])[["wgt", "wy"]].sum().unstack("educ")
    aggs[s] = g


def stats(gaps):
    D = min(gaps[s] for s in PRIV) - max(gaps[s] for s in INST)
    M = np.mean([gaps[s] for s in PRIV]) - np.mean([gaps[s] for s in INST])
    return D, M


D0, M0 = stats(point)
ECON = sorted(set().union(*[set(a.index) for a in aggs.values()]))
# economy x stream x (w1, wy1, w3, wy3) array; missing -> 0
arr = np.zeros((len(ECON), len(STREAMS), 4))
for j, s in enumerate(STREAMS):
    a = aggs[s].reindex(ECON).fillna(0.0)
    for k, (col, e) in enumerate([("wgt", 1), ("wy", 1), ("wgt", 3), ("wy", 3)]):
        arr[:, j, k] = a[(col, e)].values if (col, e) in a.columns else 0.0


def boot(ix_pool, seed):
    rng = np.random.default_rng(seed)
    Ds, Ms, pairs, dropped = [], [], [], 0
    for _ in range(N_BOOT):
        ix = rng.choice(ix_pool, len(ix_pool), replace=True)
        t = arr[ix].sum(axis=0)
        if (t[:, 0] <= 0).any() or (t[:, 2] <= 0).any():
            dropped += 1
            continue
        gaps = {s: (t[j, 3] / t[j, 2] - t[j, 1] / t[j, 0]) * 100 for j, s in enumerate(STREAMS)}
        d, m = stats(gaps)
        Ds.append(d); Ms.append(m)
        pairs.append({(i, p): gaps[p] - gaps[i] for i in INST for p in PRIV})
    return np.array(Ds), np.array(Ms), pairs, dropped


Ds, Ms, pairs, dropped = boot(np.arange(len(ECON)), 51)
ciD = np.percentile(Ds, [2.5, 97.5]); ciM = np.percentile(Ms, [2.5, 97.5])
share = float(np.mean(Ds > 0))

print("\n" + "=" * 108)
print("PRIMARY")
print("=" * 108)
print(f"economies in union: {len(ECON)}; draws kept {len(Ds)} (dropped {dropped})")
print(f"point gaps: " + " · ".join(f"{s.split('_', 1)[1]} {point[s]:+.2f}" for s in STREAMS))
print(f"D = min(private) - max(institutional): {D0:+.2f}pp   95% CI [{ciD[0]:+.2f}, {ciD[1]:+.2f}]")
print(f"   derived (lossy): share of draws with D > 0 = {share:.3f}")
print(f"B33 companion M = mean(private) - mean(institutional): {M0:+.2f}pp  95% CI [{ciM[0]:+.2f}, {ciM[1]:+.2f}]"
      f"  share > 0 {np.mean(Ms > 0):.3f}")
print("pairwise private - institutional (share of draws > 0, 95% CI):")
for i in INST:
    for p in PRIV:
        v = np.array([d[(i, p)] for d in pairs])
        print(f"   {p:20s} - {i:18s} {point[p] - point[i]:+7.2f}  share>0 {np.mean(v > 0):.3f}"
              f"  CI [{np.percentile(v, 2.5):+.2f}, {np.percentile(v, 97.5):+.2f}]")
# which stream binds the minimum / maximum across draws
mins = [min(PRIV, key=lambda s: d[(INST[0], s)] + 0) for d in pairs]
print("binding private stream (argmin) share: "
      + ", ".join(f"{s} {np.mean([m == s for m in mins]):.3f}" for s in PRIV))
legI = ciD[0] > 0
if ciD[1] < 0:
    verdict = "DISCARD — OPPOSITE PATTERN"
elif legI and m2ok:
    verdict = "KEEP"
else:
    verdict = "DISCARD"
print(f"   LEG interval lower bound > 0: {'PASS' if legI else 'FAIL'}   M2 all ten cells: {'ok' if m2ok else 'FAIL'}")
print(f"\nVERDICT: {verdict}")

# ------------------------------------------------------------------ SECONDARY 1 (B34)
print("\nSECONDARY 1 (B34) — intersection of economies contributing to all ten cells")
inter = np.where((arr[:, :, 0] > 0).all(axis=1) & (arr[:, :, 2] > 0).all(axis=1))[0]
t = arr[inter].sum(axis=0)
gi = {s: (t[j, 3] / t[j, 2] - t[j, 1] / t[j, 0]) * 100 for j, s in enumerate(STREAMS)}
Di, Mi = stats(gi)
Ds2, Ms2, _, dr2 = boot(inter, 151)
print(f"   {len(inter)} economies; gaps " + " · ".join(f"{s.split('_', 1)[1]} {gi[s]:+.2f}" for s in STREAMS))
print(f"   D {Di:+.2f} CI [{np.percentile(Ds2, 2.5):+.2f}, {np.percentile(Ds2, 97.5):+.2f}] share>0 "
      f"{np.mean(Ds2 > 0):.3f} | M {Mi:+.2f} CI [{np.percentile(Ms2, 2.5):+.2f}, {np.percentile(Ms2, 97.5):+.2f}]")

# ------------------------------------------------------------------ SECONDARY 2 (B28/B29)
print("\nSECONDARY 2 (B28/B29) — economies with n >= 100 in BOTH education cells")
for s, b in bases.items():
    cnt = b.groupby("economy")["educ"].apply(lambda x: min((x == 1).sum(), (x == 3).sum()))
    q = int((cnt >= M2).sum())
    print(f"   {s:20s} qualifying {q:3d}  -> {'B29-UNENFORCEABLE (named, not passed)' if q < 10 else 'computable'}")

print("\nM3 — `account` against the country file (tol 1pp)")
print("  ", mi.gate_country_file("account", "account_t_d", [ECON[i] for i in inter]))

pd.DataFrame({"stream": list(STREAMS), "kind": list(STREAMS.values()),
              "gap_pooled": [point[s] for s in STREAMS], "gap_intersection": [gi[s] for s in STREAMS]}
             ).to_csv("u51_streams.csv", index=False)
