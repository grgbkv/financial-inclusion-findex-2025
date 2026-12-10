"""E96 — persistence of the within-country gap ordering across 13 years (the reliability question E95
left behind). Registered 2026-10-03 BEFORE running. Parent E95 (chain E93 -> E95 -> E96, 3 of 3, CAPPED).

FRAME: identical to E95 (rebuilt; abort if the balanced sets are not 65 / 66 / 61). pan_grp developing
panel, account_t_d, axes education / age_cat / laborforce, G_t = logit(adv) - logit(dis), clip [.005,.995].
PRIMARY: r(G2011, G2024) >= +0.50 on BOTH lenses on >= 2 of 3 axes, predicted POSITIVE (B15); counted axes
pass G6 (sign) and E4 (retention >= 0.5). >= 2 axes at <= -0.30 both lenses -> OPPOSITE PATTERN.
SECONDARY 1: lag profile, decay = mean(lag-1 r) - r(lag-4), bootstrap CI, predicted POSITIVE.
SECONDARY 2: Heise rho(t2) = r12 r23 / r13 per consecutive triad, with its bootstrap interval (B47).
SECONDARY 3: implied noise share of Var(G2024 - G2014) under the median Heise rho (model-dependent).
B6 2,000-draw bootstrap (seed 96) + Kish neff (B25 vs parent); B12 LOO; B13 pp twin; B16 path; B21.
"""
import numpy as np
import pandas as pd

from harness import Findex, YEARS

AXES = {"education": ("secondary edu or more", "prim edu or less", 65),
        "age_cat": ("age 25+", "ages 15-24", 66),
        "laborforce": ("in laborforce", "out of laborforce", 61)}
COL = "account_t_d"
BAR = 0.50
N_BOOT = 2000
TRIADS = [(2011, 2014, 2017), (2014, 2017, 2021), (2017, 2021, 2024)]
LAGS = {k: [(YEARS[i], YEARS[i + k]) for i in range(len(YEARS) - k)] for k in range(1, 5)}
rng = np.random.default_rng(96)

print("=" * 108)
print("E96 — is the cross-economy ordering of within-country gaps persistent 2011 -> 2024?")
print("=" * 108)
print("B46 worked cell: A 1.6 -> 1.3, B 0.4 -> 0.5, C 1.0 -> 0.8; ranking A > C > B preserved -> r POSITIVE -> "
      "'economies with wider gaps in 2011 still had wider gaps in 2024'.")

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


def r_lens(G, a, b, w, lens):
    return rw(G[a], G[b], w) if lens == "w" else ru(G[a], G[b])


def stats(G, w, lens):
    """All quantities that get bootstrapped, on one sample."""
    out = {"primary": r_lens(G, 2011, 2024, w, lens)}
    for k, pairs in LAGS.items():
        out[f"lag{k}"] = float(np.mean([r_lens(G, a, b, w, lens) for a, b in pairs]))
    out["decay"] = out["lag1"] - out["lag4"]
    for t1, t2, t3 in TRIADS:
        r13 = r_lens(G, t1, t3, w, lens)
        out[f"heise{t2}"] = r_lens(G, t1, t2, w, lens) * r_lens(G, t2, t3, w, lens) / r13 if r13 > 0 else np.nan
    return out


def greedy_depth(G, w, lens, target_pass, maxk=10):
    """Fewest greedy single-economy removals flipping the lens across BAR."""
    idx = list(G.index); removed = []
    r = np.nan
    for k in range(1, maxk + 1):
        best, who = None, None
        for e in idx:
            ii = [i for i in idx if i != e]
            r = r_lens(G.loc[ii], 2011, 2024, w[ii], lens)
            score = -r if target_pass else r
            if best is None or score < best:
                best, who = score, e
        idx.remove(who); removed.append(who)
        r = r_lens(G.loc[idx], 2011, 2024, w[idx], lens)
        if (r >= BAR) == target_pass:
            return k, removed, r
    return f">{maxk}", removed, r


rows = []
for axis, (adv, dis, expect) in AXES.items():
    g = dev_grp[dev_grp["group"] == axis]
    A = g[g["group2"] == adv].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    D = g[g["group2"] == dis].pivot_table(index="countrynewwb", columns="year", values=COL).reindex(columns=YEARS) * 100
    ok = HEAD.notna().all(axis=1) & A.reindex(HEAD.index).notna().all(axis=1) \
        & D.reindex(HEAD.index).notna().all(axis=1) & POP.reindex(HEAD.index).notna()
    S = sorted(HEAD.index[ok])
    drop = [e for e in HEAD.index if e not in S]
    dpop = POP.reindex(drop).fillna(0)
    print("\n" + "=" * 108)
    print(f"AXIS {axis}: adv '{adv}' vs disadv '{dis}'")
    print("=" * 108)
    print(f"B20 balanced set n {len(S)} (expected {expect}); dropped {len(drop)} "
          f"({dpop.sum() / POP.sum() * 100:.1f}% of dev pop), largest: "
          f"{', '.join(dpop.sort_values(ascending=False).index[:3])}")
    if len(S) != expect:
        raise SystemExit(f"ABORT: balanced set for {axis} is {len(S)}, registered {expect}")
    W = POP.reindex(S)
    G = pd.DataFrame({y: logit(A.loc[S, y]) - logit(D.loc[S, y]) for y in YEARS}, index=S)
    Gpp = pd.DataFrame({y: A.loc[S, y] - D.loc[S, y] for y in YEARS}, index=S)
    neff = kish(W)
    print(f"Kish neff {neff:.2f} on n {len(S)} (parent {PARENT_NEFF:.2f}, B25)")
    print("B16 path        " + "  ".join(f"{y:>6}" for y in YEARS))
    print("  gap LO median " + "  ".join(f"{np.median(G[y]):+6.3f}" for y in YEARS))
    print("  gap LO wmean  " + "  ".join(f"{np.average(G[y], weights=W):+6.3f}" for y in YEARS))
    print("  gap LO sd(u)  " + "  ".join(f"{G[y].std(ddof=0):6.3f}" for y in YEARS))
    print("  gap pp median " + "  ".join(f"{np.median(Gpp[y]):+6.2f}" for y in YEARS))
    print("  cross-wave correlation matrix of G (upper w / lower u):")
    for a in YEARS:
        cells = []
        for b in YEARS:
            if a == b:
                cells.append("   --  ")
            elif a < b:
                cells.append(f"{rw(G[a], G[b], W):+.3f}w")
            else:
                cells.append(f"{ru(G[a], G[b]):+.3f}u")
        print(f"    {a}  " + "  ".join(cells))

    st = {lens: stats(G, W, lens) for lens in ("w", "u")}
    boot = {"w": [], "u": []}
    arr = np.array(S)
    for _ in range(N_BOOT):
        ix = rng.choice(arr, len(arr), replace=True)
        Gb, Wb = G.loc[ix].reset_index(drop=True), W.loc[ix].reset_index(drop=True)
        for lens in ("w", "u"):
            boot[lens].append(stats(Gb, Wb, lens))
    ci = {lens: pd.DataFrame(boot[lens]).quantile([0.025, 0.975]) for lens in ("w", "u")}

    r_w, r_u = st["w"]["primary"], st["u"]["primary"]
    g6 = fx.gate_jackknife(G[2011], G[2024], W)
    ret = g6["r_droptop"] / g6["r_full"] if g6.get("r_droptop") is not None else np.nan
    tw_w, tw_u = rw(Gpp[2011], Gpp[2024], W), ru(Gpp[2011], Gpp[2024])
    loo = {}
    for lens in ("w", "u"):
        best, who = 0.0, "-"
        base = st[lens]["primary"]
        for e in S:
            ii = [i for i in S if i != e]
            r = r_lens(G.loc[ii], 2011, 2024, W[ii], lens)
            if abs(r - base) > abs(best):
                best, who = r - base, e
        loo[lens] = (best, who)
    pw, pu = r_w >= BAR, r_u >= BAR
    g6ok = bool(g6["ok"]); e4ok = bool(np.isfinite(ret) and ret >= 0.5)
    counted = pw and pu and g6ok and e4ok
    opposite = r_w <= -0.30 and r_u <= -0.30
    print(f"PRIMARY r(G2011,G2024): w {r_w:+.3f} [{ci['w'].loc[0.025, 'primary']:+.3f},{ci['w'].loc[0.975, 'primary']:+.3f}]"
          f"  u {r_u:+.3f} [{ci['u'].loc[0.025, 'primary']:+.3f},{ci['u'].loc[0.975, 'primary']:+.3f}]")
    print(f"  G6 {g6}  E4 retention {ret:.2f}  -> counted {counted}{'  OPPOSITE PATTERN' if opposite else ''}")
    print(f"  B13 pp twin r(Gpp2011,Gpp2024) w {tw_w:+.3f} u {tw_u:+.3f}  sign agree w {np.sign(tw_w) == np.sign(r_w)}"
          f" u {np.sign(tw_u) == np.sign(r_u)}")
    print(f"  B12 LOO w {loo['w'][0]:+.3f} ({loo['w'][1]})  u {loo['u'][0]:+.3f} ({loo['u'][1]})")
    b21 = ""
    if pw != pu:
        fl, al = ("w", "u") if pw else ("u", "w")
        fd = greedy_depth(G, W, fl, False); ad = greedy_depth(G, W, al, True)
        b21 = f"fragility({fl}) {fd[0]} ({', '.join(fd[1][:3])}) / ascent({al}) {ad[0]} ({', '.join(ad[1][:3])})"
        print(f"  B21 lens split: {b21}")
    rec = {"axis": axis, "n": len(S), "dropped": len(drop), "neff": neff, "r_w": r_w, "r_u": r_u,
           "ci_w_lo": ci["w"].loc[0.025, "primary"], "ci_w_hi": ci["w"].loc[0.975, "primary"],
           "ci_u_lo": ci["u"].loc[0.025, "primary"], "ci_u_hi": ci["u"].loc[0.975, "primary"],
           "g6_ok": g6ok, "r_droptop": g6.get("r_droptop"), "retention": ret, "twin_w": tw_w, "twin_u": tw_u,
           "loo_w": loo["w"][0], "loo_w_who": loo["w"][1], "loo_u": loo["u"][0], "loo_u_who": loo["u"][1],
           "b21": b21, "counted": counted, "opposite": opposite}
    for lens in ("w", "u"):
        s, c = st[lens], ci[lens]
        print(f"  SECONDARY 1 lag profile ({lens}): " + "  ".join(f"lag{k} {s[f'lag{k}']:+.3f}" for k in range(1, 5))
              + f"  | decay {s['decay']:+.3f} [{c.loc[0.025, 'decay']:+.3f},{c.loc[0.975, 'decay']:+.3f}]"
              + ("  -> drifting" if c.loc[0.025, "decay"] > 0 else "  -> consistent with stable trait + wave noise"))
        hs = []
        for t1, t2, t3 in TRIADS:
            v = s[f"heise{t2}"]
            hs.append(v)
            flag = "  FLAG >1" if np.isfinite(v) and v > 1 else ("  FLAG undefined" if not np.isfinite(v) else "")
            print(f"  SECONDARY 2 Heise rho({t2}) [{t1},{t2},{t3}] ({lens}) {v:+.3f} "
                  f"[{c.loc[0.025, f'heise{t2}']:+.3f},{c.loc[0.975, f'heise{t2}']:+.3f}]{flag}")
            rec[f"heise{t2}_{lens}"] = v
        rho = float(np.nanmedian(hs))
        Y = G[2024] - G[2014]
        if lens == "w":
            v14, v24, vY = (float(np.average((v - np.average(v, weights=W)) ** 2, weights=W)) for v in (G[2014], G[2024], Y))
        else:
            v14, v24, vY = G[2014].var(ddof=0), G[2024].var(ddof=0), Y.var(ddof=0)
        ns = ((1 - rho) * v14 + (1 - rho) * v24) / vY
        print(f"  SECONDARY 3 ({lens}) median Heise rho {rho:+.3f} -> implied noise share of Var(G2024-G2014) "
              f"{ns:.2f}  (Var G2014 {v14:.3f}, G2024 {v24:.3f}, Y {vY:.3f}; model-dependent)")
        rec.update({f"lag{k}_{lens}": s[f"lag{k}"] for k in range(1, 5)})
        rec.update({f"decay_{lens}": s["decay"], f"decay_lo_{lens}": c.loc[0.025, "decay"],
                    f"decay_hi_{lens}": c.loc[0.975, "decay"], f"rho_med_{lens}": rho, f"noise_share_{lens}": ns})
    rows.append(rec)

R = pd.DataFrame(rows)
R.to_csv("e96_cells.csv", index=False)
print("\n" + "=" * 108)
print("VERDICT")
print("=" * 108)
print(R[["axis", "n", "neff", "r_w", "r_u", "ci_w_lo", "ci_u_lo", "retention", "decay_w", "decay_u",
         "noise_share_w", "noise_share_u", "counted", "opposite"]].to_string(index=False, float_format=lambda v: f"{v:+.3f}"))
nc = int(R["counted"].sum()); no = int(R["opposite"].sum())
verdict = "KEEP" if nc >= 2 else ("DISCARD — OPPOSITE PATTERN" if no >= 2 else "DISCARD")
print(f"counted axes {nc} of 3; opposite {no} of 3 -> {verdict}")
