"""E74 — Is "access converges, use diverges" a WITHIN-COUNTRY co-occurrence,
or two independent marginals?  (Program 3; subject parent E31, design ancestor E34)

Pre-registered 2026-09-13 in RESEARCH_LOG.md. Run AFTER the registration commit.

PRIMARY (continuous, B31): mean across five pan_grp axes of the excess joint share
    phi = P(narrow_access AND widen_usage) - P(narrow_access) * P(widen_usage)
over 2014->2024 log-odds gaps.  Registered sign POSITIVE, bar >= +0.10.
"""
import numpy as np
import pandas as pd

import harness

rng = np.random.default_rng(20260913)

AXES = {                       # axis -> (advantaged group2 label, disadvantaged label)
    "gender":     ("men", "women"),
    "income":     ("richest 60%", "poorest 40%"),
    "education":  ("secondary edu or more", "prim edu or less"),
    "age_cat":    ("age 25+", "ages 15-24"),
    "laborforce": ("in laborforce", "out of laborforce"),
}
ACCESS = "account_t_d"          # G3: headline account ownership
USAGE = "g20_any"               # G3: headline digital payment
WAVES = [2014, 2017, 2021, 2024]   # B16 path; endpoints 2014 and 2024
CLIP = (0.005, 0.995)


def logit(p):
    p = np.clip(p, *CLIP)
    return np.log(p / (1 - p))


def build(f):
    """Per axis: balanced wide table of log-odds and pp gaps on both margins."""
    g = f.pan_grp
    g = g[g["incomegroupwb24"] != "High income"]
    pop = (f.pan_dev[f.pan_dev["year"] == 2024]
           .set_index("countrynewwb")["pop_adult"])
    out = {}
    for axis, (adv, dis) in AXES.items():
        sub = g[g["group"] == axis]
        recs, drops = {}, {}
        for col, tag in ((ACCESS, "acc"), (USAGE, "use")):
            for lbl, side in ((adv, "adv"), (dis, "dis")):
                d = sub[sub["group2"] == lbl]
                w = d.pivot_table(index="countrynewwb", columns="year", values=col)
                recs[(tag, side)] = w
        # balanced set: all four (margin, side) tables must have all four waves
        sets = []
        for k, w in recs.items():
            have = [y for y in WAVES if y in w.columns]
            if len(have) < len(WAVES):
                drops[k] = [y for y in WAVES if y not in w.columns]
                sets.append(set())
            else:
                sets.append(set(w.dropna(subset=WAVES).index))
        keep = set.intersection(*sets) if all(sets) else set()
        keep = sorted(keep & set(pop.dropna().index))
        rows = []
        for c in keep:
            r = {"economy": c, "pop": float(pop[c])}
            for tag in ("acc", "use"):
                for y in WAVES:
                    a = recs[(tag, "adv")].loc[c, y]
                    d = recs[(tag, "dis")].loc[c, y]
                    r[f"{tag}_L_{y}"] = logit(a) - logit(d)
                    r[f"{tag}_pp_{y}"] = (a - d) * 100
            for tag in ("acc", "use"):
                r[f"{tag}_dL"] = r[f"{tag}_L_2024"] - r[f"{tag}_L_2014"]
                r[f"{tag}_dpp"] = r[f"{tag}_pp_2024"] - r[f"{tag}_pp_2014"]
            rows.append(r)
        out[axis] = (pd.DataFrame(rows), drops)
    return out, g, pop


def phi(df, scale, weights=None):
    """Excess joint share. scale in {'dL','dpp'}."""
    if len(df) == 0:
        return np.nan, np.nan, np.nan
    na = (df[f"acc_{scale}"] < 0).to_numpy()
    wu = (df[f"use_{scale}"] > 0).to_numpy()
    w = np.ones(len(df)) if weights is None else np.asarray(weights, float)
    w = w / w.sum()
    p_na = float((w * na).sum())
    p_wu = float((w * wu).sum())
    p_jo = float((w * (na & wu)).sum())
    return p_jo - p_na * p_wu, p_na, p_wu


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def main():
    f = harness.Findex()
    data, g, pop = build(f)

    print("=" * 92)
    print("E74 — excess joint share of (access gap narrows AND usage gap widens), 2014->2024")
    print("pan_grp, developing panel economies; log-odds gaps; PRIMARY = mean phi over 5 axes, bar >= +0.10")
    print("=" * 92)

    # ---------------------------------------------------------- B20 balance
    print("\n-- B20 BALANCED SET (an economy enters an axis only if BOTH subgroups report BOTH")
    print("   margins in ALL FOUR waves 2014/2017/2021/2024) --")
    anchor = set(f.pan_dev[f.pan_dev["year"] == 2024]
                 .dropna(subset=[ACCESS])["countrynewwb"])
    tot_pop = pop.reindex(sorted(anchor)).sum()
    for axis, (df, drops) in data.items():
        kept = set(df["economy"])
        dropped = sorted(anchor - kept)
        dpop = pop.reindex(dropped).sum()
        big = pop.reindex(dropped).idxmax() if dropped else "-"
        print(f"  {axis:<11} n={len(df):>3}  dropped {len(dropped):>3} of {len(anchor)} "
              f"= {100*dpop/tot_pop:5.1f}% of dev-panel adult pop; largest dropper: {big}")
        if drops:
            print(f"              wave-level gaps: {drops}")

    # ---------------------------------------------------------- B16 path
    print("\n-- B16 PATH: population-weighted mean log-odds gap by wave (access | usage) --")
    print(f"  {'axis':<11} {'2014':>8} {'2017':>8} {'2021':>8} {'2024':>8}   |"
          f" {'2014':>8} {'2017':>8} {'2021':>8} {'2024':>8}   monotone?")
    for axis, (df, _) in data.items():
        w = df["pop"].to_numpy()
        pa = [np.average(df[f"acc_L_{y}"], weights=w) for y in WAVES]
        pu = [np.average(df[f"use_L_{y}"], weights=w) for y in WAVES]
        mono_a = all(np.diff(pa) <= 0) or all(np.diff(pa) >= 0)
        mono_u = all(np.diff(pu) <= 0) or all(np.diff(pu) >= 0)
        print(f"  {axis:<11}" + "".join(f"{v:8.3f}" for v in pa) + "   |"
              + "".join(f"{v:8.3f}" for v in pu)
              + f"   acc={'yes' if mono_a else 'NO'} use={'yes' if mono_u else 'NO'}")

    # ---------------------------------------------------------- PRIMARY
    print("\n-- PRIMARY: phi per axis, log-odds scale (unweighted = registered primary lens) --")
    print(f"  {'axis':<11} {'n':>4} {'neff':>6} {'P(narrow':>9} {'P(widen':>8} {'P(both)':>8} "
          f"{'phi_u':>8} {'phi_w':>8}   boot95 phi_u")
    print(f"  {'':<11} {'':>4} {'':>6} {'access)':>9} {'usage)':>8}")
    rows = []
    for axis, (df, _) in data.items():
        w = df["pop"].to_numpy()
        pu_, pna, pwu = phi(df, "dL")
        pw_, pna_w, pwu_w = phi(df, "dL", w)
        pjo = pu_ + pna * pwu
        # bootstrap over economies
        bs = []
        idx = np.arange(len(df))
        for _ in range(2000):
            s = df.iloc[rng.choice(idx, len(idx), replace=True)]
            v, _, _ = phi(s, "dL")
            bs.append(v)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        ne = kish(w)
        rows.append(dict(axis=axis, n=len(df), neff=ne, p_na=pna, p_wu=pwu, p_jo=pjo,
                         phi_u=pu_, phi_w=pw_, lo=lo, hi=hi,
                         p_na_w=pna_w, p_wu_w=pwu_w))
        print(f"  {axis:<11} {len(df):>4} {ne:>6.2f} {pna:>9.3f} {pwu:>8.3f} {pjo:>8.3f} "
              f"{pu_:>8.3f} {pw_:>8.3f}   [{lo:+.3f}, {hi:+.3f}]")
    R = pd.DataFrame(rows)

    mean_u = R["phi_u"].mean()
    mean_w = R["phi_w"].mean()
    # bootstrap the MEAN phi: resample economies within every axis jointly by name
    all_ec = sorted(set().union(*[set(d["economy"]) for d, _ in data.values()]))
    bs_mean = []
    for _ in range(2000):
        draw = rng.choice(all_ec, len(all_ec), replace=True)
        cnt = pd.Series(draw).value_counts()
        vals = []
        for axis, (df, _) in data.items():
            rep = df[df["economy"].isin(cnt.index)]
            reps = rep.loc[rep.index.repeat(cnt.reindex(rep["economy"]).to_numpy())]
            v, _, _ = phi(reps, "dL")
            vals.append(v)
        bs_mean.append(np.nanmean(vals))
    mlo, mhi = np.percentile(bs_mean, [2.5, 97.5])

    print(f"\n  MEAN phi over 5 axes:  unweighted {mean_u:+.4f}   weighted {mean_w:+.4f}")
    print(f"  bootstrap 95% CI on mean phi_u (2,000 economy draws): [{mlo:+.4f}, {mhi:+.4f}]")
    print(f"  BAR: >= +0.10 with registered POSITIVE sign, both lenses, CI excluding zero.")

    k = int((R["phi_u"] >= 0.10).sum())
    j = int((R[R["axis"].isin(["income", "education"])]["phi_u"] >= 0.10).sum())
    print(f"  DERIVED SUMMARY (declared lossy, B31): {k} of 5 axes at phi_u >= +0.10 "
          f"(of which {j} on the resource axes income/education)")

    # ---------------------------------------------------------- B25 parent neff
    pd24 = f.pan_dev[f.pan_dev["year"] == 2024].dropna(subset=[ACCESS, "pop_adult"])
    parent_neff = kish(pd24["pop_adult"].to_numpy())
    print(f"\n  B25: parent frame pan_dev 2024 Kish neff = {parent_neff:.2f} on n = {len(pd24)}; "
          f"axis cells run {R['neff'].min():.2f}-{R['neff'].max():.2f} on n = {R['n'].min()}-{R['n'].max()}.")
    print("       B10: no significance language attaches to nominal n.")

    # ---------------------------------------------------------- SECONDARY 2
    print("\n-- SECONDARY 2 (B26-declared re-reading; may DEMOTE E31's direction, may not promote) --")
    e31_dL_use = {"gender": -0.167, "income": +0.100, "education": +0.056,
                  "age_cat": -0.025, "laborforce": -0.067}
    e31_dL_acc = {"gender": -0.266, "income": -0.173, "education": -0.197,
                  "age_cat": -0.074, "laborforce": -0.151}
    print(f"  {'axis':<11} {'E31 wtd dL_use':>15} {'share widening':>15} {'>=60%?':>8} "
          f"{'E31 wtd dL_acc':>15} {'share narrowing':>16}")
    for _, r in R.iterrows():
        ax = r["axis"]
        print(f"  {ax:<11} {e31_dL_use[ax]:>+15.3f} {100*r['p_wu']:>14.1f}% "
              f"{'YES' if r['p_wu'] >= 0.60 else 'no':>8} "
              f"{e31_dL_acc[ax]:>+15.3f} {100*r['p_na']:>15.1f}%")
    surv = [ax for ax in ("income", "education")
            if float(R.loc[R["axis"] == ax, "p_wu"].iloc[0]) >= 0.60]
    print(f"  REGISTERED PREDICTION (share widening < 60% on BOTH income and education): "
          f"{'HIT' if not surv else 'MISS — survives on ' + ', '.join(surv)}")

    # ---------------------------------------------------------- SECONDARY 3 (B13 twin)
    print("\n-- SECONDARY 3: the B13 percentage-point twin (log-odds governs where they disagree) --")
    print(f"  {'axis':<11} {'phi_u (logodds)':>17} {'phi_u (pp)':>12} {'sign agree?':>12}")
    agree = True
    for axis, (df, _) in data.items():
        lo_, _, _ = phi(df, "dL")
        pp_, _, _ = phi(df, "dpp")
        ok = np.sign(lo_) == np.sign(pp_)
        agree = agree and ok
        print(f"  {axis:<11} {lo_:>+17.4f} {pp_:>+12.4f} {'yes' if ok else 'NO':>12}")
    mean_pp = np.mean([phi(df, "dpp")[0] for df, _ in data.values()])
    print(f"  mean phi_u on pp = {mean_pp:+.4f} against log-odds {mean_u:+.4f}; "
          f"mean signs {'agree' if np.sign(mean_pp) == np.sign(mean_u) else 'DISAGREE'}")

    # ---------------------------------------------------------- G6 / B12
    print("\n-- G6 (drop-top-5 population) and B12 (named largest leave-one-out) on the WEIGHTED twin --")
    for axis, (df, _) in data.items():
        d = df.sort_values("pop", ascending=False)
        full, _, _ = phi(d, "dL", d["pop"])
        dt5, _, _ = phi(d.iloc[5:], "dL", d.iloc[5:]["pop"])
        best, bname = 0.0, "-"
        for c in d["economy"]:
            sub = d[d["economy"] != c]
            v, _, _ = phi(sub, "dL", sub["pop"])
            if abs(v - full) > abs(best):
                best, bname = v - full, c
        print(f"  {axis:<11} phi_w {full:+.4f} -> droptop5 {dt5:+.4f} "
              f"(sign {'stable' if np.sign(full) == np.sign(dt5) else 'FLIPS'});"
              f" largest LOO {best:+.4f} ({bname})")

    # ---------------------------------------------------------- G4
    print("\n-- G4 coverage on the estimation sample --")
    for axis, (df, _) in data.items():
        share = df["pop"].sum() / tot_pop
        print(f"  {axis:<11} n={len(df):>3}  pop share of developing panel = {100*share:5.1f}%  "
              f"{'PASS' if len(df) >= 30 and share >= 0.5 else 'CHECK'}")

    # ---------------------------------------------------------- verdict
    both = (mean_u >= 0.10) and (mean_w >= 0.10)
    ci_ok = mlo > 0
    twin_ok = np.sign(mean_pp) == np.sign(mean_u)
    print("\n" + "=" * 92)
    print("REGISTERED VERDICT RULE: mean phi >= +0.10 POSITIVE on BOTH lenses, bootstrap CI on the")
    print("mean excluding zero, and log-odds/pp twins agreeing in sign.")
    print(f"  mean phi_u {mean_u:+.4f} (bar +0.10)  -> {'pass' if mean_u >= 0.10 else 'FAIL'}")
    print(f"  mean phi_w {mean_w:+.4f} (bar +0.10)  -> {'pass' if mean_w >= 0.10 else 'FAIL'}")
    print(f"  CI [{mlo:+.4f}, {mhi:+.4f}] excludes zero -> {'pass' if ci_ok else 'FAIL'}")
    print(f"  twin sign agreement -> {'pass' if twin_ok else 'FAIL'}")
    print(f"  VERDICT: {'KEEP' if (both and ci_ok and twin_ok) else 'DISCARD as registered'}")
    print("=" * 92)

    R.to_csv("e74_axes.csv", index=False)
    for axis, (df, _) in data.items():
        df.to_csv(f"e74_{axis}.csv", index=False)


if __name__ == "__main__":
    main()
