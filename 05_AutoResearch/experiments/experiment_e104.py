"""E104 — within-stratum reproduction of emergency-fund source orientations (fin24 difficulty split).
Registered 2026-10-10 BEFORE running (RESEARCH_LOG.md). B2 thin module fin24; subject parent none.

c_SD(s) = fin24s_SD_ND / fin24aSD_ND ; c_VD(s) = fin24s_VD / fin24aVD ; P_s = fin24s / (SD_ND + VD).
Eligible (s,t,anchor): P_s directional on both lenses. Stratum cell reproduces iff r_w, r_u carry pooled sign, |r|>=.30.
KEEP iff >=3 eligible per anchor, reproduction share >=.75 at BOTH anchors, >=.75 of reproducing cells pass
G6+E4 and bootstrap CI(r_u) excl 0. COMPOSITION iff share <=.25 at both anchors.
"""
import numpy as np
import pandas as pd

from harness import Findex

N_BOOT = 1000
rng = np.random.default_rng(104)
SRC = ["bor", "fam", "other", "sav", "sell", "work"]
ANCH = ["account_t_d", "g20_any"]
WAVES = [2021, 2024]

fx = Findex()
D = fx.pan_dev
need = [f"fin24{s}{k}" for s in SRC for k in ("", "_SD_ND", "_VD")] + ["fin24aSD_ND", "fin24aVD"] + ANCH
W = {}
ok = None
for t in WAVES:
    d = D[D["year"] == t].set_index("countrynewwb")
    W[t] = d
    m = d[need].notna().all(axis=1) & (d["fin24aVD"] >= 0.02)
    ok = set(m[m].index) if ok is None else ok & set(m[m].index)
pop = D[D["year"] == 2024].set_index("countrynewwb")["pop_adult"]
allset = set(D["countrynewwb"])
dropped = sorted(allset - ok, key=lambda e: -pop.get(e, 0))
print("=" * 100)
print("E104 — fin24 source orientation within difficulty strata (pan_dev, 2021 & 2024 cross-sections)")
print("=" * 100)
print(f"B20 balanced set: {len(ok)} of {len(allset)} economies; dropped {len(dropped)} "
      f"({pop.reindex(dropped).sum() / pop.reindex(list(allset)).sum():.1%} of dev pop): {', '.join(dropped[:8])}")
E = sorted(ok)
w = pop.reindex(E)
print(f"Kish neff {w.sum() ** 2 / (w ** 2).sum():.2f} of n {len(E)}")


def corr(x, y, wt):
    mx, my = np.average(x, weights=wt), np.average(y, weights=wt)
    return float(np.average((x - mx) * (y - my), weights=wt) /
                 np.sqrt(np.average((x - mx) ** 2, weights=wt) * np.average((y - my) ** 2, weights=wt)))


def cls(r):
    if abs(r) >= 0.80:
        return "restatement"
    if r >= 0.30:
        return "aligned"
    if r <= -0.30:
        return "counter-moving"
    return "independent"


def cls2(rw, ru):
    a, b = cls(rw), cls(ru)
    return a if a == b else "mixed-lens"


def both(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return corr(x, y, w.values), float(np.corrcoef(x, y)[0, 1])


Q = {}
for t in WAVES:
    d = W[t].reindex(E)
    for s in SRC:
        Q[(t, "P", s)] = d[f"fin24{s}"] / (d["fin24aSD_ND"] + d["fin24aVD"])
        Q[(t, "SD", s)] = d[f"fin24{s}_SD_ND"] / d["fin24aSD_ND"]
        Q[(t, "VD", s)] = d[f"fin24{s}_VD"] / d["fin24aVD"]
    Q[(t, "pi", "")] = d["fin24aSD_ND"] / (d["fin24aSD_ND"] + d["fin24aVD"])

top5 = w.sort_values(ascending=False).index[:5]
rows = []
for anc in ANCH:
    for t in WAVES:
        A = W[t].reindex(E)[anc]
        for s in SRC:
            pw, pu = both(Q[(t, "P", s)], A)
            pc = cls2(pw, pu)
            for st in ("SD", "VD"):
                x = Q[(t, st, s)]
                rw, ru = both(x, A)
                rows.append({"anchor": anc, "wave": t, "src": s, "stratum": st, "P_rw": pw, "P_ru": pu,
                             "P_class": pc, "rw": rw, "ru": ru, "class": cls2(rw, ru)})
G = pd.DataFrame(rows)
G["eligible"] = G["P_class"].isin(["aligned", "restatement", "counter-moving"])
G["psign"] = np.sign(G["P_rw"])
G["repro"] = G["eligible"] & (np.sign(G["rw"]) == G["psign"]) & (np.sign(G["ru"]) == G["psign"]) & \
             (G["rw"].abs() >= 0.30) & (G["ru"].abs() >= 0.30)
G["opposite"] = G["eligible"] & (np.sign(G["rw"]) == -G["psign"]) & (np.sign(G["ru"]) == -G["psign"]) & \
                (G["rw"].abs() >= 0.30) & (G["ru"].abs() >= 0.30)

# gates + bootstrap on every stratum cell (for BH) — reproducing cells decide leg (c)
idx = np.arange(len(E))
draws = [rng.integers(0, len(E), len(E)) for _ in range(N_BOOT)]
g6, ret, lo, hi, pb, loo_s = [], [], [], [], [], []
for _, r in G.iterrows():
    x = Q[(r.wave, r.stratum, r.src)].values
    A = W[r.wave].reindex(E)[r.anchor].values
    keep = ~pd.Index(E).isin(top5)
    rd = corr(x[keep], A[keep], w.values[keep])
    g6.append(np.sign(rd) == np.sign(r.rw))
    ret.append(abs(rd) / abs(r.rw) if r.rw != 0 else np.nan)
    bs = np.array([np.corrcoef(x[b], A[b])[0, 1] for b in draws])
    lo.append(np.nanpercentile(bs, 2.5)); hi.append(np.nanpercentile(bs, 97.5))
    pb.append(min(1.0, 2 * min(np.nanmean(bs <= 0), np.nanmean(bs >= 0))))
    if r.repro:
        lv = {E[i]: corr(np.delete(x, i), np.delete(A, i), np.delete(w.values, i)) - r.rw for i in idx}
        k = max(lv, key=lambda e: abs(lv[e]))
        loo_s.append(f"{k} {lv[k]:+.3f}")
    else:
        loo_s.append("")
G["g6"], G["ret"], G["ci_lo"], G["ci_hi"], G["p_boot"], G["loo"] = g6, ret, lo, hi, pb, loo_s
G["ci_ok"] = np.where(G["psign"] > 0, G["ci_lo"] > 0, G["ci_hi"] < 0)
G["gate_ok"] = G["g6"] & (G["ret"] >= 0.5) & G["ci_ok"]

pd.set_option("display.width", 220)
print("\nPOOLED P_s classes (reference, earns nothing):")
print(G.drop_duplicates(["anchor", "wave", "src"])[["anchor", "wave", "src", "P_rw", "P_ru", "P_class"]]
      .round(3).to_string(index=False))
print("\nSTRATUM CELLS:")
print(G[["anchor", "wave", "src", "stratum", "P_class", "rw", "ru", "class", "repro", "opposite", "g6", "ret",
         "ci_lo", "ci_hi", "loo"]].round(3).to_string(index=False))

print("\nPRIMARY")
verdict_legs = {}
shares = {}
for anc in ANCH:
    g = G[(G["anchor"] == anc) & G["eligible"]]
    n_el = g.drop_duplicates(["wave", "src"]).shape[0]
    sh = g["repro"].mean() if len(g) else np.nan
    shares[anc] = sh
    print(f"  {anc}: eligible (s,t) {n_el}; stratum cells {len(g)}; reproduce {int(g['repro'].sum())} = {sh:.3f}; "
          f"OPPOSITE {int(g['opposite'].sum())}")
    verdict_legs[f"a eligible>=3 {anc}"] = n_el >= 3
    verdict_legs[f"b share>=.75 {anc}"] = bool(sh >= 0.75)
R = G[G["repro"]]
gshare = R["gate_ok"].mean() if len(R) else np.nan
print(f"  reproducing cells {len(R)}; pass G6+E4+CI {int(R['gate_ok'].sum())} = {gshare:.3f}")
verdict_legs["c gates>=.75"] = bool(gshare >= 0.75) if len(R) else False
print(f"  legs {verdict_legs}")
if all(verdict_legs.values()):
    V = "KEEP"
elif all(shares[a] <= 0.25 for a in ANCH):
    V = "DISCARD (COMPOSITION)"
else:
    V = "DISCARD (MIXED)"
print(f"  VERDICT: {V}")
el = G[G["eligible"]]
sd, vd = el[el["stratum"] == "SD"]["repro"].mean(), el[el["stratum"] == "VD"]["repro"].mean()
print(f"\nPREDICTION (VD reproduces less than SD): SD {sd:.3f} vs VD {vd:.3f} -> {'HIT' if vd < sd else 'MISS'}")

print("\nSECONDARIES (no bars)")
for t in WAVES:
    for anc in ANCH:
        rw, ru = both(Q[(t, "pi", "")], W[t].reindex(E)[anc])
        print(f"  SEC1 r(pi = SD/(SD+VD), {anc}) {t}: r_w {rw:+.3f} r_u {ru:+.3f}")
for s in SRC:
    out = []
    for st in ("P", "SD", "VD"):
        out.append(f"{st} {np.corrcoef(Q[(2021, st, s)], Q[(2024, st, s)])[0, 1]:+.3f}")
    print(f"  SEC2 adjacent-wave r_u {s:<6}: " + "  ".join(out))
for t in WAVES:
    for s in SRC:
        print(f"  levels {t} {s:<6} median P {Q[(t, 'P', s)].median():.3f}  c_SD {Q[(t, 'SD', s)].median():.3f}  "
              f"c_VD {Q[(t, 'VD', s)].median():.3f}")
ls = G[(G["class"] == "mixed-lens")]
print(f"  SEC6 lens-split stratum cells: {len(ls)} of {len(G)}")
p = G["p_boot"].sort_values().values
m = len(p)
thr = max([p[i] for i in range(m) if p[i] <= 0.10 * (i + 1) / m], default=0)
print(f"  SEC7 BH q=.10 over {m} stratum cells: {int((G['p_boot'] <= thr).sum()) if thr else 0} rejected "
      f"(threshold p_boot <= {thr:.4f}) — record only")
G.round(4).to_csv("e104_cells.csv", index=False)
