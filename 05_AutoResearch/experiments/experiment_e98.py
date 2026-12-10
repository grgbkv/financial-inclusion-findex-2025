"""E98 — cross-axis coherence of within-country gaps (B2 cell: thin frames, all four transitions).
Registered 2026-10-04 BEFORE running. Subject parent none; design ancestors E95 / E96 (method only).

FRAME: pan_grp developing panel, account_t_d, axes education / age_cat / laborforce; per-pair balanced set
= intersection of both axes' E96 sets (registered 65 / 60 / 61; abort if different). G_t = logit(adv) -
logit(dis), clip [.005,.995]. Weights 2024 adult population.
PRIMARY: split-wave cross-axis S_ab = mean of the 8 ordered adjacent-wave cells r(G_a,t, G_b,t+1),
r(G_b,t, G_a,t+1). KEEP iff S >= +0.30 on BOTH lenses on >= 2 of 3 pairs, each counted pair with 95%
country-bootstrap lower bound > 0 on both lenses (2,000 draws, seed 98), G6 sign stable and E4 retention
>= 0.5 on S_w (drop top-5 by population). Predicted POSITIVE (B15). >= 2 pairs <= -0.30 both -> OPPOSITE.
SECONDARIES (no bars): same-wave twin C; disattenuated S / sqrt(L_a L_b); per-window S; pp twin; LOO; B21;
B16 paths; Kish neff (B25).
"""
import itertools

import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less"),
        "age_cat": ("age 25+", "ages 15-24"),
        "laborforce": ("in laborforce", "out of laborforce")}
EXPECT = {("education", "age_cat"): 65, ("education", "laborforce"): 60, ("age_cat", "laborforce"): 61}
COL = "account_t_d"
BAR = 0.30
N_BOOT = 2000
ADJ = list(zip(YEARS[:-1], YEARS[1:]))
rng = np.random.default_rng(98)

print("=" * 108)
print("E98 — do within-country gaps on different axes co-vary across developing economies? (split-wave)")
print("=" * 108)
print("B46 worked cell: A edu 1.6 (2017) / age 0.9 (2021); B 0.6 / 0.3; C 1.1 / 0.6 -> r POSITIVE -> "
      "'economies with wider education gaps also tend to have wider age gaps'.")

fx = Findex()
print("\nG3:", fx.gate_variant("account", COL))
dev_all = fx.pan_dev
dev_grp = fx.pan_grp[fx.pan_grp["incomegroupwb24"] != "High income"]
for y in YEARS:
    print(f"G4 {y}:", fx.gate_coverage(dev_all, COL, y))
HEAD = dev_all.pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
POP = dev_all[dev_all["year"] == 2024].set_index("countrynewwb")["pop_adult"]


def kish(w):
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


PARENT_NEFF = kish(POP.dropna())
print(f"B25 parent pan_dev 2024 frame: n {POP.notna().sum()} Kish neff {PARENT_NEFF:.2f}")


def logit(p):
    p = np.clip(np.asarray(p, dtype=float) / 100.0, 0.005, 0.995)
    return np.log(p / (1 - p))


def rw(x, y, w):
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def ru(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def rl(x, y, w, lens):
    return rw(x, y, w) if lens == "w" else ru(x, y)


GAP, GPP, SETS = {}, {}, {}
for axis, (adv, dis) in AXES.items():
    g = dev_grp[dev_grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    SETS[axis] = set(S)
    GAP[axis] = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
    GPP[axis] = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)

print("\nB16 paths (median / pop-weighted mean of the log-odds gap, own E96 set):")
for axis in AXES:
    G = GAP[axis]; W = POP.reindex(G.index)
    print(f"  {axis:<11} n {len(G)}  median " + " ".join(f"{np.median(G[y]):+.3f}" for y in YEARS)
          + "  | wmean " + " ".join(f"{np.average(G[y], weights=W):+.3f}" for y in YEARS))


def pair_stats(Ga, Gb, Gpa, Gpb, w):
    out = {}
    for lens in ("w", "u"):
        cells, win = [], {}
        for t0, t1 in ADJ:
            c1 = rl(Ga[t0], Gb[t1], w, lens)
            c2 = rl(Gb[t0], Ga[t1], w, lens)
            cells += [c1, c2]
            win[f"{t0}->{t1}"] = (c1 + c2) / 2
        out[f"S_{lens}"] = float(np.mean(cells))
        out[f"C_{lens}"] = float(np.mean([rl(Ga[t], Gb[t], w, lens) for t in YEARS]))
        La = float(np.mean([rl(Ga[t0], Ga[t1], w, lens) for t0, t1 in ADJ]))
        Lb = float(np.mean([rl(Gb[t0], Gb[t1], w, lens) for t0, t1 in ADJ]))
        out[f"La_{lens}"], out[f"Lb_{lens}"] = La, Lb
        out[f"dis_{lens}"] = out[f"S_{lens}"] / np.sqrt(La * Lb) if La > 0 and Lb > 0 else np.nan
        out[f"Spp_{lens}"] = float(np.mean([rl(Gpa[t0], Gpb[t1], w, lens) for t0, t1 in ADJ]
                                           + [rl(Gpb[t0], Gpa[t1], w, lens) for t0, t1 in ADJ]))
        for k, v in win.items():
            out[f"win_{lens}_{k}"] = v
    return out


def greedy_depth(Ga, Gb, Gpa, Gpb, w, lens, target_pass, maxk=10):
    idx = list(Ga.index); removed = []; s = np.nan
    for k in range(1, maxk + 1):
        best, who = None, None
        for e in idx:
            ii = [i for i in idx if i != e]
            s = pair_stats(Ga.loc[ii], Gb.loc[ii], Gpa.loc[ii], Gpb.loc[ii], w[ii])[f"S_{lens}"]
            score = -s if target_pass else s
            if best is None or score < best:
                best, who = score, e
        idx.remove(who); removed.append(who)
        s = pair_stats(Ga.loc[idx], Gb.loc[idx], Gpa.loc[idx], Gpb.loc[idx], w[idx])[f"S_{lens}"]
        if (s >= BAR) == target_pass:
            return k, removed, s
    return f">{maxk}", removed, s


rows = []
for a, b in itertools.combinations(AXES, 2):
    S = sorted(SETS[a] & SETS[b])
    print("\n" + "=" * 108)
    print(f"PAIR {a} x {b}: n {len(S)} (registered {EXPECT[(a, b)]})")
    print("=" * 108)
    if len(S) != EXPECT[(a, b)]:
        raise SystemExit(f"ABORT: pair set {a} x {b} is {len(S)}, registered {EXPECT[(a, b)]}")
    W = POP.reindex(S)
    Ga, Gb, Gpa, Gpb = GAP[a].loc[S], GAP[b].loc[S], GPP[a].loc[S], GPP[b].loc[S]
    neff = kish(W)
    print(f"Kish neff {neff:.2f} (parent {PARENT_NEFF:.2f}, B25)")
    st = pair_stats(Ga, Gb, Gpa, Gpb, W)
    arr = np.array(S); boot = []
    for _ in range(N_BOOT):
        ix = rng.choice(arr, len(arr), replace=True)
        boot.append(pair_stats(Ga.loc[ix].reset_index(drop=True), Gb.loc[ix].reset_index(drop=True),
                               Gpa.loc[ix].reset_index(drop=True), Gpb.loc[ix].reset_index(drop=True),
                               W.loc[ix].reset_index(drop=True)))
    B = pd.DataFrame(boot)
    ci = B.quantile([0.025, 0.975])
    top5 = list(W.sort_values(ascending=False).index[:5])
    keep_ix = [e for e in S if e not in top5]
    sd = pair_stats(Ga.loc[keep_ix], Gb.loc[keep_ix], Gpa.loc[keep_ix], Gpb.loc[keep_ix], W[keep_ix])
    g6ok = bool(np.sign(sd["S_w"]) == np.sign(st["S_w"]))
    ret = sd["S_w"] / st["S_w"] if st["S_w"] != 0 else np.nan
    e4ok = bool(np.isfinite(ret) and ret >= 0.5)
    pw, pu = st["S_w"] >= BAR, st["S_u"] >= BAR
    lbok = ci.loc[0.025, "S_w"] > 0 and ci.loc[0.025, "S_u"] > 0
    counted = bool(pw and pu and lbok and g6ok and e4ok)
    opposite = st["S_w"] <= -BAR and st["S_u"] <= -BAR
    print(f"PRIMARY S (split-wave): w {st['S_w']:+.3f} [{ci.loc[0.025, 'S_w']:+.3f},{ci.loc[0.975, 'S_w']:+.3f}]"
          f"  u {st['S_u']:+.3f} [{ci.loc[0.025, 'S_u']:+.3f},{ci.loc[0.975, 'S_u']:+.3f}]")
    print(f"  G6 drop top-5 ({', '.join(top5)}): S_w {sd['S_w']:+.3f} sign stable {g6ok}; E4 retention {ret:.2f}"
          f"  -> counted {counted}{'  OPPOSITE PATTERN' if opposite else ''}")
    loo = {}
    for lens in ("w", "u"):
        best, who = 0.0, "-"
        for e in S:
            ii = [i for i in S if i != e]
            s = pair_stats(Ga.loc[ii], Gb.loc[ii], Gpa.loc[ii], Gpb.loc[ii], W[ii])[f"S_{lens}"]
            if abs(s - st[f"S_{lens}"]) > abs(best):
                best, who = s - st[f"S_{lens}"], e
        loo[lens] = (best, who)
    print(f"  B12 LOO w {loo['w'][0]:+.3f} ({loo['w'][1]})  u {loo['u'][0]:+.3f} ({loo['u'][1]})")
    b21 = ""
    if pw != pu:
        fl, al = ("w", "u") if pw else ("u", "w")
        fd = greedy_depth(Ga, Gb, Gpa, Gpb, W, fl, False)
        ad = greedy_depth(Ga, Gb, Gpa, Gpb, W, al, True)
        b21 = f"fragility({fl}) {fd[0]} ({', '.join(fd[1][:3])}) / ascent({al}) {ad[0]} ({', '.join(ad[1][:3])})"
        print(f"  B21 lens split: {b21}")
    for lens in ("w", "u"):
        print(f"  SEC1 same-wave twin C_{lens} {st[f'C_{lens}']:+.3f} [{ci.loc[0.025, f'C_{lens}']:+.3f},"
              f"{ci.loc[0.975, f'C_{lens}']:+.3f}]  C - S {st[f'C_{lens}'] - st[f'S_{lens}']:+.3f}")
        dv = st[f"dis_{lens}"]
        print(f"  SEC2 disattenuated ({lens}) S/sqrt(La Lb) = {st[f'S_{lens}']:+.3f}/sqrt({st[f'La_{lens}']:+.3f}"
              f"*{st[f'Lb_{lens}']:+.3f}) = {dv:+.3f} [{ci.loc[0.025, f'dis_{lens}']:+.3f},"
              f"{ci.loc[0.975, f'dis_{lens}']:+.3f}]{'  FLAG >1' if np.isfinite(dv) and dv > 1 else ''}")
        wins = {k: st[f"win_{lens}_{k[0]}->{k[1]}"] for k in ADJ}
        print(f"  SEC3 per-window S ({lens}): " + "  ".join(f"{t0}->{t1} {v:+.3f}" for (t0, t1), v in wins.items())
              + f"  | windows >= {BAR}: {sum(v >= BAR for v in wins.values())} of 4")
        print(f"  SEC4 pp twin S_pp ({lens}) {st[f'Spp_{lens}']:+.3f}  sign agree "
              f"{np.sign(st[f'Spp_{lens}']) == np.sign(st[f'S_{lens}'])}")
    rec = {"pair": f"{a} x {b}", "n": len(S), "neff": neff, "S_w": st["S_w"], "S_u": st["S_u"],
           "ci_w_lo": ci.loc[0.025, "S_w"], "ci_w_hi": ci.loc[0.975, "S_w"],
           "ci_u_lo": ci.loc[0.025, "S_u"], "ci_u_hi": ci.loc[0.975, "S_u"],
           "S_w_droptop": sd["S_w"], "g6_ok": g6ok, "retention": ret, "counted": counted, "opposite": opposite,
           "loo_w": loo["w"][0], "loo_w_who": loo["w"][1], "loo_u": loo["u"][0], "loo_u_who": loo["u"][1], "b21": b21}
    rec.update({k: v for k, v in st.items() if not k.startswith(("S_w", "S_u"))})
    rows.append(rec)

out = pd.DataFrame(rows)
out.to_csv("e98_cells.csv", index=False)
nc = int(out["counted"].sum()); no = int(out["opposite"].sum())
print("\n" + "=" * 108)
verdict = "KEEP" if nc >= 2 else ("DISCARD — OPPOSITE PATTERN" if no >= 2 else "DISCARD")
print(f"VERDICT: {nc} of 3 pairs counted (opposite {no}) -> {verdict}")
