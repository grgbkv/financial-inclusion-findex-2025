"""U55 — the young's formal-saving lead, conditional on account and on mobile-money account type (2024 micro).
Registered 2026-10-09 BEFORE running (agenda 54.1a). Subject parent none; design ancestors U54, U15 (method).

y_e = rate_e(15-24) - rate_e(25+) of formal saving (fin17a==1 or fin17b==1), weighted within economy.
CLAIM A base account==1: KEEP iff D_A >= +5pp, CI excl 0, log-odds twin > 0 CI excl 0, M2 breadth >= .60,
unweighted twin same sign. CLAIM B base account==1 & account_mob==0 on account_mob economies:
RETAINS iff D_B >= 0.5 x D_A' and CI(D_B) excludes 0; CONCENTRATED iff D_B < 0.5 x D_A'.
"""
import numpy as np
import pandas as pd

from harness import Findex
from micro import Micro

N_BOOT = 2000
rng = np.random.default_rng(55)

print("=" * 108)
print("U55 — do young accountholders (15-24) save formally more often than accountholders 25+? (2024, developing)")
print("=" * 108)
print("B46 worked cell: accountholders 15-24 at 40%, 25+ at 32% -> y +8pp > 0.")

mi = Micro()
fx = Findex()
df = mi.df
for c in ["fin17a", "fin17b", "account", "account_mob"]:
    print(f"B30 {c} value set {sorted(df[c].dropna().unique().tolist())}")
base = df["fin17a"].notna()
df["formal_u55"] = np.where(base, ((df["fin17a"] == 1) | (df["fin17b"] == 1)).astype(float), np.nan)
df["fi_u55"] = np.where(base, (df["fin17a"] == 1).astype(float), np.nan)
print("M3 formal vs fin17a_17a1_d:", mi.gate_country_file("formal_u55", "fin17a_17a1_d",
                                                         sorted(df.loc[base, "economy"].unique())))
INC = fx.countries[fx.countries["year"] == 2024].drop_duplicates("codewb").set_index("codewb")["incomegroupwb24"]
POPC = fx.countries[(fx.countries["year"] == 2024) & (fx.countries["group"] == "all")] \
    .drop_duplicates("codewb").set_index("codewb")["pop_adult"]
age = pd.to_numeric(df["age"], errors="coerce")
d = df.assign(agen=age)[base & age.notna()].copy()
d["inc"] = d["economycode"].map(INC)
print(f"module base with age: {len(d):,} respondents, {d['economy'].nunique()} economies; income groups "
      f"{d.drop_duplicates('economy')['inc'].value_counts().to_dict()}")
d = d[d["inc"] != "High income"]
d["young"] = d["agen"] <= 24
print(f"developing frame: {len(d):,} respondents, {d['economy'].nunique()} economies")


def logit(p):
    p = np.clip(np.asarray(p, float), 0.005, 0.995)
    return np.log(p / (1 - p))


def wr(x, col):
    return float(np.average(x[col], weights=x["wgt"])) if len(x) else np.nan


def table(sub, col="formal_u55"):
    rows = []
    for (eco, code), g in sub.groupby(["economy", "economycode"]):
        Y, O = g[g["young"]], g[~g["young"]]
        if len(Y) == 0 or len(O) == 0:
            continue
        ry, ro = wr(Y, col), wr(O, col)
        rows.append({"economy": eco, "code": code, "nY": len(Y), "nO": len(O), "w": Y["wgt"].sum() + O["wgt"].sum(),
                     "rY": ry * 100, "rO": ro * 100, "y": (ry - ro) * 100, "L": float(logit(ry) - logit(ro)),
                     "uy": (Y[col].mean() - O[col].mean()) * 100, "region": g["regionwb"].iloc[0],
                     "pop": POPC.get(code, np.nan)})
    return pd.DataFrame(rows).set_index("economy")


def stat(T):
    return (float(np.average(T["y"], weights=T["w"])), float(np.average(T["L"], weights=T["w"])), float(T["uy"].mean()))


def boot(T):
    arr = T.reset_index()
    out = []
    for _ in range(N_BOOT):
        out.append(stat(arr.iloc[rng.integers(0, len(arr), len(arr))]))
    return np.array(out)


ci = lambda v: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)))

# ---------------- CLAIM A
A = d[d["account"] == 1]
EA = table(A)
DA, LA, UA = stat(EA)
bA = boot(EA)
M2 = EA[(EA["nY"] >= 100) & (EA["nO"] >= 100)]
breadth = float((M2["y"] > 0).mean())
print(f"\nCLAIM A base account==1: {len(A):,} respondents, {len(EA)} economies; M2 {len(M2)} economies")
print(f"  Kish neff economy-cluster {EA['w'].sum() ** 2 / (EA['w'] ** 2).sum():.1f} of {len(EA)}; respondent "
      f"{A['wgt'].sum() ** 2 / (A['wgt'] ** 2).sum():,.0f} of {len(A):,}")
print(f"  D_A {DA:+.2f}pp [{ci(bA[:, 0])[0]:+.2f},{ci(bA[:, 0])[1]:+.2f}]")
print(f"  log-odds twin {LA:+.3f} [{ci(bA[:, 1])[0]:+.3f},{ci(bA[:, 1])[1]:+.3f}]")
print(f"  breadth {int((M2['y'] > 0).sum())} of {len(M2)} = {breadth:.3f}")
print(f"  unweighted twin {UA:+.2f}pp [{ci(bA[:, 2])[0]:+.2f},{ci(bA[:, 2])[1]:+.2f}]")
legs = {"a D>=5": DA >= 5, "b CI>0": ci(bA[:, 0])[0] > 0, "c logit CI>0": LA > 0 and ci(bA[:, 1])[0] > 0,
        "d breadth>=.60": breadth >= 0.60, "e unweighted same sign": np.sign(UA) == np.sign(DA)}
print(f"  legs {legs}")
oppA = DA <= -5 and ci(bA[:, 0])[1] < 0
vA = "PASS" if all(legs.values()) else ("OPPOSITE" if oppA else "FAIL")
print(f"  CLAIM A: {vA}")

# ---------------- CLAIM B
mob_ecos = sorted(d.loc[d["account_mob"].notna(), "economy"].unique())
Ap = A[A["economy"].isin(mob_ecos)]
EAp = table(Ap)
DAp = stat(EAp)[0]
B = Ap[Ap["account_mob"] == 0]
EB = table(B)
DB, LB, UB = stat(EB)
bB = boot(EB)
print(f"\nCLAIM B: account_mob fielded in {len(mob_ecos)} developing economies; D_A' (base A on them) {DAp:+.2f}pp "
      f"({len(EAp)} economies)")
print(f"  base B account==1 & account_mob==0: {len(B):,} respondents, {len(EB)} economies")
print(f"  D_B {DB:+.2f}pp [{ci(bB[:, 0])[0]:+.2f},{ci(bB[:, 0])[1]:+.2f}]; log-odds {LB:+.3f}; unweighted {UB:+.2f}pp")
if DAp <= 0:
    vB = "NOT EVALUABLE"
else:
    ratio = DB / DAp
    excl = ci(bB[:, 0])[0] > 0
    vB = "RETAINS" if (ratio >= 0.5 and excl) else ("CONCENTRATED" if ratio < 0.5 else "UNDECIDED")
    print(f"  ratio D_B / D_A' {ratio:.3f}; CI excludes 0 on the positive side: {excl}")
print(f"  CLAIM B: {vB} (registered prediction RETAINS -> {'HIT' if vB == 'RETAINS' else 'MISS'})")
print(f"\nVERDICT: {'KEEP' if vA == 'PASS' else ('DISCARD (OPPOSITE)' if vA == 'OPPOSITE' else 'DISCARD')}")

# ---------------- SECONDARIES
print("\nSECONDARIES (no bars)")
E0 = table(d)
print(f"  SEC1 PEEKED unconditional (module base) D {stat(E0)[0]:+.2f}pp, log-odds {stat(E0)[1]:+.3f}, "
      f"unweighted {stat(E0)[2]:+.2f}pp ({len(E0)} economies)")
EF = table(A, "fi_u55")
print(f"  SEC2 FI-only outcome (fin17a==1) on base A: D {stat(EF)[0]:+.2f}pp, log-odds {stat(EF)[1]:+.3f}")
top5 = EA["pop"].sort_values(ascending=False).index[:5]
loo = {e: stat(EA.drop(e))[0] - DA for e in EA.index}
big = max(loo, key=lambda k: abs(loo[k]))
print(f"  SEC3 G6-analog without {', '.join(top5)}: D_A {stat(EA.drop(top5))[0]:+.2f}pp; LOO largest {loo[big]:+.2f} ({big})")
for lab, mask in [("15-24", d["young"]), ("25+", ~d["young"])]:
    g = d[mask]
    acc = wr(g, "account") * 100
    ga = g[(g["account"] == 1) & g["economy"].isin(mob_ecos)]
    mob = float(np.average(ga["account_mob"].fillna(0), weights=ga["wgt"])) * 100
    print(f"  SEC5 {lab}: account rate {acc:.1f}% (pooled raw wgt); mobile-money account among accountholders "
          f"(MM economies) {mob:.1f}%")
for reg, T in EA.groupby("region"):
    print(f"  SEC6 {reg:<35} n {len(T):>3}  D_A {stat(T)[0]:+6.2f}pp  log-odds {stat(T)[1]:+.3f}")
neg = M2[M2["y"] < 0].sort_values("y")
print(f"  M2 economies with y < 0 ({len(neg)}): " + ", ".join(f"{e} {r.y:+.1f}" for e, r in neg.head(12).iterrows()))
EA.round(3).to_csv("u55_economies.csv")
EB.round(3).to_csv("u55_economies_armB.csv")
