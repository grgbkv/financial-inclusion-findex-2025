# Research agenda — seven programs (opened 2026-08-01)

Replaces the ad-hoc idea backlog. Each cycle picks from here, subject to the breadth rules B1–B7 in
`program_findex.md`; at least one experiment per cycle must land on an untouched coverage cell
(`python3 coverage.py`). Entries are sketches, not pre-registrations — the pre-registration is still
written into `RESEARCH_LOG.md` before the answer is computed, with the exact test and threshold.

Programs are ordered by priority. Programs 1 and 2 are debts against results already claimed;
3–7 open new ground. Column names below are verified present in the data with the wave/country
coverage shown; frames are the fixed `harness.Findex` / `micro.Micro` frames.

---

## Program 1 — Earlier wave transitions (the replication debt)

**Why.** Every country-level keep except two is 2021→2024, so under rule B4 the entire E-series is
`keep-window`. Three transitions are unused: 2011→14, 2014→17, 2017→21. The paper draft already
shows this is not a formality — over 2014→2024 total saving is flat (53.1 → 53.0) while formal
saving rises ~16pp, which is the *relabelling* signature that E27 rejected inside 2021–24.

| # | question | design |
|---|---|---|
| 1.1 | Does the mobile-money ~ formal-saving co-movement (E1, r=0.72) exist in 2014→17 and 2017→21? | E1's exact construction, three windows, same gates; report all three side by side |
| 1.2 | Same for the wage rail (E10, 0.79) and digital payments (E12, 0.37) | E10/E12 constructions across windows |
| 1.3 | Is "access converges, use diverges" (E17) a decade regularity or a 2021–24 feature? | level-at-t vs subsequent change, all four transitions, account and saving |
| 1.4 | Does the E27 accounting flip on the decade? Formal vs total vs other-method saving | E27's construction on 2014→2021 and 2014→2024; resolve whether the 2014→17 drop in `save_any_t_d` (53.1→43.6) is real or a definitional break |
| 1.5 | Is the 2021–24 saving surge unique in magnitude *within countries*, or only in aggregate? | distribution of country-level Δ by transition; share of countries above +10pp |

**Promotion rule:** each replicated keep moves from `keep-window` to `keep-general` (or is
demoted). This program is the precondition for the paper's Section 4 surviving review.

## Program 2 — Inference layer (the statistics debt)

**Why.** The ledger has no standard errors, no intervals and no multiple-testing correction across
50 tests, and population weighting concentrates most of the weight in five economies.

| # | question | design |
|---|---|---|
| 2.1 | How wide are the intervals on the headline associations? | country bootstrap (≥1,000 draws, percentile interval) for E1/E10/E12/E23/E24/E27; report Kish `neff` |
| 2.2 | How many keeps survive false-discovery control? | BH-adjusted view over the association ledger (rule B7) |
| 2.3 | How much of each result is the population weighting? | unweighted replication of every kept association, reported beside the weighted one |
| 2.4 | Are micro standard errors defensible? | check whether PSU/strata are available in the micro file; if so, design-based SEs, else document the limitation explicitly |

## Program 3 — The 13-year inequality panel (`pan_grp`)

**Why.** Six demographic slices × five waves × 117 economies, used by two experiments. This is the
largest untouched *frame* in the repo, and it converts the micro stream's 2024 snapshot into a
dynamic question. Slices: `gender`, `income`, `education`, `age_cat`, `laborforce`, `urbanicity`.

| # | question | design |
|---|---|---|
| 3.1 | Do inclusion gaps follow an inverted-U against the access level — widening while adoption is early and elite-led, narrowing at saturation? | per-country gap (advantaged − disadvantaged) in `account_t_d` vs the country's own access level, pooled across waves; test for a hump (quadratic / tercile pattern) per dimension |
| 3.2 | Which dimension's gap closed fastest over 2011→2024? | gap trajectories per slice, population-weighted, with G6 |
| 3.3 | Is the education gap in *usage* (`g20_any`) closing while the *access* gap closes, or diverging? | two-margin gap trajectories, education slice |
| 3.4 | Age: the micro stream found access absorbs only 10% of the age gap (U15). Does the age gap in access itself move at all over 13 years? | `age_cat` slice, `account_t_d` and `g20_any`, four transitions |
| 3.5 | Labour force: is the out-of-workforce gap (U13, +15.0pp in 2024) a stable structural feature or a widening one? | `laborforce` slice, all waves |
| 3.6 | Does the 2021–24 saving surge show up in *every* slice, or only the advantaged half? | `fin17a_17a1_d` by slice, 2021→2024, all six dimensions |

**Note.** The gap-vs-level design in 3.1 has a mechanical ceiling artifact (gaps must compress as the
advantaged group approaches 100%); pre-registrations must declare a scale-free variant (log-odds
gap, as E21 used) as the primary, with the pp gap as secondary.

## Program 4 — Reopening the welfare margin

**Why.** Section 6 of the paper draft rests on a single self-reported measure (`fin24aSD_ND`), and
three tests (E2, E15, E26) agree it does not move with digitalization. The financial-health items
`fh1`, `fh2`, `fh1_fh2` are available for **2021 and 2024** on ~74/71 developing economies — a second
and third welfare margin with a usable Δ — and `fh2a` for 2024. None has been touched.

| # | question | design |
|---|---|---|
| 4.1 | Do the three digitalization rails co-move with Δ financial health 2021→2024? | E26's construction with `fh1`/`fh2` as the destination; the registered comparison is against E26's +0.294 |
| 4.2 | Is the resilience null a measure artifact or a real boundary? | agreement between `fin24aSD_ND` and `fh1/fh2` changes; if they disagree, the boundary claim is measure-specific |
| 4.3 | Emergency-fund *sources* beyond savings and borrowing (`fin25*`, 14 columns, 2021+2024) | which sources gained where saving surged, extending E7/E18 |
| 4.4 | Does financial health track the saving surge itself? | Δ`fh1_fh2` ~ Δ`fin17a_17a1_d`, dev panel |

## Program 5 — Connectivity as prerequisite

**Why.** The rails story has no answer to "are these three margins just measuring internet
penetration?". `internet` (country, 2024, 77 dev economies) and `internet_use` (micro) are untouched.

| # | question | design |
|---|---|---|
| 5.1 | Is there a connectivity threshold below which digital rails do not function? | account/digital-payment/mobile-money levels vs `internet` in 2024; test for nonlinearity (tercile means, spline or piecewise), not just correlation |
| 5.2 | Do the rails survive conditioning on connectivity? | E23/E24 partials with `internet` (2024 level) added as a control — declared as a *level* control on a Δ design, with that mismatch stated |
| 5.3 | Micro: is `internet_use` the binding constraint on digital-payment use among accountholders? | the access-absorption ruler with connectivity as a third margin: unconditional → account-conditional → account-and-connectivity-conditional |
| 5.4 | Who is offline among accountholders? | demographic profile of `internet_use == 0` within `account == 1`, M2 per cell |

## Program 6 — Sequencing: does financial deepening follow a ladder?

**Why.** Rule B5 opened lagged designs. The hypothesis is that margins move in order — account →
digital payment → saving → credit → resilience — which is testable across five waves and is a
genuine theory rather than a correlation hunt.

| # | question | design |
|---|---|---|
| 6.1 | Does the *level* of account ownership at t predict subsequent growth in digital payments? | level-at-t vs Δ(t→t+1), pooled over transitions, dev panel; convergence benchmark reported alongside (a level always predicts its own subsequent change) |
| 6.2 | Digital-payment level → subsequent saving growth? | same design, one rung up the ladder |
| 6.3 | Saving level → subsequent borrowing growth? | same design |
| 6.4 | Is the ladder order *ordered* — does each rung predict the next better than it predicts rungs two away? | matrix of level-at-t vs Δ-next for all margin pairs; the pre-registered statistic is whether the diagonal dominates |
| 6.5 | Does the E5b "accounts-first" pattern (usage intensity at t → slower subsequent account growth) replicate on earlier transitions? | E5b construction, all four transitions — also settles a weak keep flagged in the paper |

## Program 7 — The consumer-protection and digital-risk module

**Why.** 133 country columns (`con1`–`con32`, 2024, 75–140 economies) and 52 micro columns, plus
`fin48*`/`fin49*` digital-risk items — the single largest untouched block in the repo, and the
natural place to look for the downside of the episode the paper documents. Cross-sectional only
(2024), so all claims are descriptive snapshots with no trend language.

| # | question | design |
|---|---|---|
| 7.1 | Does reported fraud/scam exposure scale with digital-payment penetration across countries? | country level, `con*` fraud items vs `g20_any` 2024 level; declare the exact item(s) under G3 |
| 7.2 | Who is exposed? Is fraud exposure graded like usage, or inverted? | micro, fraud items by educ / inc_q / age / gender among digital-payment users; the access-absorption ruler applied to the risk side |
| 7.3 | Does trust in providers track usage, or lag it? | `con*` trust items vs usage levels, country and micro |
| 7.4 | Are the least-educated over-represented among those who report losing money? | micro, M2 per cell, conditional on digital use |
| 7.5 | Does the fraud gradient run the *opposite* way to the usage gradient? | the sharp version of 7.2: if usage is elite-skewed but *losses* are poor-skewed, that is a first-order policy finding |

**First move in this program must be a mapping experiment**: `python3 coverage.py --module con`
prints the family with per-wave coverage, but the items are unlabelled in the country file. Identify
the items by their 2024 cross-sections and document the mapping in `HARNESS_V2_NOTES.md` before any
hypothesis is registered on them — and log that mapping pass as *exploratory* under the peek rule.

---

## Scheduling suggestion

Roughly one cycle per program on rotation, with Programs 1 and 2 interleaved every third cycle until
the replication and inference debts are paid. A cycle of three experiments that satisfies B2 might
look like: one Program 1 replication, one new-ground experiment (3–7), one prediction-stream
experiment — which is also the natural shape for keeping the paper draft honest while it grows.

---

## Addendum (2026-08-02, from the E28/E29/P24 cycle)

- **Program 1 status.** E28 paid the first instalment: E1/E10/E12 are now `keep-general` (replicated
  on 2017→2021). Still `keep-window` and owed a replication: E5b, E7, E11, E13, E14, E22, E23, E24,
  E25, E29. Agenda item 1.3 (E17 "access converges, use diverges") and 1.4 (the E27 accounting on the
  decade) are the next two with the most riding on them.
- **Program 2 status.** B6 machinery now exists inside `experiment.py` (country bootstrap + Kish
  neff) and can be lifted verbatim. The recurring number is **neff ≈ 7** on the developing panel
  whatever the nominal n — items 2.2 (BH correction, rule B7) and 2.3 (unweighted replication of
  every kept association) are now the highest-value inference items, because a 7-effective-observation
  ledger with 50 tests is exactly where FDR bites.
- **Program 5 status.** 5.1 and 5.2 are answered (E29): no connectivity floor in the 2024
  cross-section, and the rails survive conditioning on the internet level. **5.3 and 5.4 (micro
  `internet_use`) are untouched and now the better half of the program** — E29's finding that mobile
  money is nearly orthogonal to country internet penetration (r = +0.097) makes the individual-level
  question sharper, not redundant.
- **New prediction-stream candidate (from P24), registered for a later cycle:** *shrinkage-neutral*
  reliability grading — rescale `k_g = neff_g/(neff_g+m)` so its population-weighted mean equals the
  incumbent 0.1, so the CV tests the **relative** grading across basins without also cutting the
  average shrinkage. P24's grid could not separate the two and rejected on the level, not the shape.

## Addendum (2026-08-03, from the E30/E31/P25 cycle)

- **Program 1 status.** E30 paid the second instalment: **E11, E13 and E14 are now `keep-general`**
  (replicated on 2017→2021; E14 also on 2014→2017). The ledger has **six** general claims
  (E1, E10, E11, E12, E13, E14). Still `keep-window` and owed a replication: **E5b, E7, E22, E23,
  E24, E25** (E29 is unpromotable — `internet` is single-wave). Agenda items **1.3** (E17 "access
  converges, use diverges" on country levels) and **1.4** (the E27 accounting on the decade) remain
  the two with the most riding on them. Note for whoever runs 1.4: **2014→2017 has now failed to
  produce a stable sign in five of six cells across E28 and E30** — treat it as a low-power window
  and register the variance check up front rather than reading nulls there as absence.
- **Program 3 status.** E31 opened the `education`, `age_cat` and `laborforce` frames and returned a
  clean discard with a useful mechanism: **population-weighted gap trajectories are dominated by a
  handful of large economies** — on gender and education a *minority* of economies narrowed while the
  weighted mean fell 5.8–9.1pp. Any future `pan_grp` item (3.1, 3.4, 3.5, 3.6) should pre-register
  the **unweighted share of economies moving in the claimed direction** as a primary, not a
  diagnostic, alongside G6. The live sub-question E31 raises and does not answer: **why the usage
  log-odds gap widens for income and education while every access log-odds gap narrows** — 3.3 is
  now the highest-value item in this program.
- **Prediction stream — an axis is closed.** P25 (shrinkage-neutral grading, level confound removed,
  incumbent nested) rejects monotonically, as P24 did unnormalized. Combined with P22/P23 (basin
  center) and P9 (global constant), **every knob on the shrinkage operator except the basins
  themselves has been tested and none beats `k = 0.1` toward a population-weighted mean.** Do not
  register another adaptive-`k` or alternative-center variant. The remaining live direction is the
  one P16–P18 actually exploited: **more and better basins** (cross-indicator, data-driven cuts).
  A fifth-stage basin on a genuinely new axis — e.g. terciles of a *non-financial* covariate such as
  `internet` (2024-only, so unusable in features) or a pre-2021 demographic composition variable —
  is the natural next candidate, subject to the ≤2021 constraint.
- **Inference debt (Program 2) is now the most overdue item.** Kish `neff` has come in at **5.7–7.6
  in every cell of every experiment that has measured it** (E28, E29, E30, E31) across four different
  frame families. Items **2.2** (BH correction over the association ledger, rule B7) and **2.3**
  (unweighted replication of every kept association) should be the next cycle's Program-2 slot —
  with six `keep-general` claims now standing, an FDR accounting is owed before any of them reaches
  the paper draft as a regularity.


## Addendum (2026-08-05, from the E32/E33/P26 cycle)

- **Program 2 status — item 2.2 and 2.3 are PAID for the Δ→Δ family, and the answer is bracing.**
  E32 applied BH (q=0.10) and an unweighted replication to the declared sixteen-test family. Two
  results the rest of the agenda must now absorb: (i) **at Kish `neff` ≈ 7, BH rejects 0 of 16** —
  no association in the ledger's core family is defensible as "significant" once the population
  weighting's true degrees of freedom are used, versus 11 of 16 at nominal n. Every future write-up
  must report `neff` beside n and must not attach significance language to nominal n. (ii) the
  weighting **relocates rather than inflates** (median |r| change on de-weighting **+0.011**), which
  kills the simplest dismissal of the ledger but raises a new item: **`E16` is +0.198 weighted and
  +0.555 unweighted**, i.e. a *discard* that an unweighted ledger would have kept. **New item 2.5:
  re-examine the discards whose unweighted counterpart clears 0.30 (E16 the clearest case) — the
  weighting has been silently setting the keep/discard boundary in both directions.**
- **A demotion is owed. E7 (`keep-window`) fails all three lenses** — BH (p_boot 0.068), the
  unweighted replication (+0.541 → +0.283) and the E4 magnitude rule (retention 0.44, applied here
  for the first time since the rule post-dates E7). **Recommend demoting E7 to `discard` at the next
  distillation**; E13 fails the unweighted lens only and is flagged, not demoted, since its
  2017→2021 replication is independent evidence. Items 2.2/2.3 remain **open for the non-Δ→Δ
  families** (partials E5b/E23/E24, level→change E5/E9/E17, gap designs E20/E21).
- **Program 4 status — reopened and productive. E33 is the answer to 4.1, 4.2 and 4.4 in one pass**,
  and it overturns the framing of the paper's Section 6: the "rails do not reach welfare" boundary is
  a property of **`fin24aSD_ND`**, not of welfare. The `fh` family co-moves with all three rails
  (0.354–0.705) while being **nearly orthogonal to `fin24aSD_ND`** (+0.03 to +0.15). Two live
  follow-ups: **4.5 (new) — obtain the `fh1`/`fh2` questionnaire labels and settle the polarity**;
  until then no welfare *direction* may be asserted, and this is the first item owed to
  `HARNESS_V2_NOTES.md`. **4.3 (`fin25*` emergency-fund sources, 14 columns) is untouched** and is
  now the natural next step in this program. Note `fh2a` is 2024-only (level 9.5) and unusable for Δ.
- **Prediction stream — a second axis closes, and a screening rule falls out.** P26 tested basin
  **resolution** (bin count 2–6, incumbent nested). Account's CV is **single-peaked at B=3** — the
  tercile is tuned, not inherited. Saving's CV preferred B=6 by −0.060 on a **bimodal** curve and the
  holdout worsened +0.193pp: the fifth CV→holdout non-transfer. **New screening rule for this stream:
  read the SHAPE of the CV curve, not just its argmin — a thin margin at a secondary local minimum
  at `neff` ≈ 7 is noise, and should not trigger a holdout evaluation.** With adaptive `k`
  (P24/P25), basin center (P22/P23), the global constant (P9) and now resolution (P26) all closed,
  and stage-count exhausted (P19/P20/P21), **the shrinkage operator has no untested knobs left**.
  The next prediction cycle should register a **different mechanism**, not another parameter — the
  honest options are a change in the base predictor (the trend term, untouched since P2 and never
  basin-varying) or accepting the champion as final and turning the stream to characterising its
  errors.
- **B2 note for the next cycle.** `fh` is now used; still-untouched country modules include **`con`
  (133 cols, Program 7, still the largest block), `fin25`, `fin31`, `fin34`, `fin43`, `fin13`,
  `fin14`, `dig_acc`, `merchant_pay`, `borrow_any_t_d`**. The **`age_cat` frame remains at zero
  mentions**, and **2011→2014 remains the thinnest transition (1 mention)**.

## Addendum (2026-08-08, from the E34/E35/P27 cycle)

- **Program 1 status — the replication debt has hit a wall, and it is an informative one.** E35 tried
  the first replication of any *partial* and **0 of 3 promoted**. E23/E24/E25 stay `keep-window` and
  are now on record as having **failed** their promotion test, which is a stronger negative than "not
  yet attempted". The mechanism matters more than the verdict: **r(Δmobile money, Δdigital payments)
  = +0.871 in 2017→2021 versus +0.600 in 2021→2024**, so the two rails were nearly collinear in the
  earlier window and there was no independent variation left to partial. Read the rail decomposition
  as describing the window in which the rails **decoupled**, not as a general structure. **New rule
  for this program, adopted from the E35 run: every replication file must recompute the original
  window inside itself** — that is what caught a weight-join defect before any verdict was read.
  Still `keep-window` and owed a replication: **E5b, E7, E22** (E23/E24/E25 now failed, E29
  unpromotable).
- **Program 2 status — item 2.2/2.3 now paid for a second family, with a new fact.** BH at q=0.10
  over E35's six primary cells: **4/6 on p_boot, 0/6 at `neff` ≈ 7**. The E32 finding reproduces
  exactly. What is *new*: **partials are far more weighting-dependent than bivariates** — only **2/6**
  cells clear 0.30 unweighted, and E25's earlier-window cell flips sign (+0.459 → −0.055). Residualizing
  with the same weights compounds the weighting rather than neutralising it. Items 2.2/2.3 remain open
  only for the **level→change family (E5/E9/E17)** and the **gap designs (E20/E21/E31/E34)**.
- **Program 3 status — a genuine asymmetry across axes, and the highest-value open item shifts.**
  E34 opened the `age_cat` frame and returned a weak keep: the age access gap narrowed in 63.6% of
  economies over the decade, with G6 *strengthening* the effect — the mirror image of E31, where the
  weighted mean moved far but a minority of economies moved with it. More importantly, the **usage**
  age gap narrowed too (64.5%), where E31 found the income and education **usage** log-odds gaps
  *widening*. So **"access converges, use diverges" is axis-specific**: it holds where disadvantage is
  defined by *resources* and fails where it is defined by *cohort*. **New item 3.7: test the same
  two-margin split on `laborforce` and `urbanicity`** — if employment behaves like income and
  urbanicity like age, the resource/cohort dividing line is the finding. Note E34's decade result is
  an accumulation of two mild middle windows against a **widening 2021→24**; the last window deserves
  its own look before the decade claim is leaned on.
- **Prediction stream — the stream stays open on the rule, but P27 changes what "open" means.** The
  champion is **biased, not just noisy**: signed/MAE = **0.72 on saving, 0.49 on resilience**, both
  under-predicting. Against the **movement scale** (median |actual Δ|: 3.405 / 5.761 / 9.234) only
  **saving** has a MAE below the typical country's actual move; **resilience has 0.8% skill over
  persistence** after twenty-seven experiments. Account~saving signed residuals correlate **+0.624**.
  **The binding constraint on the next registration, stated up front:** the residual bias is a broad
  upward 2021-24 level shift invisible to ≤2021 history — the regime change P3 and P10 already failed
  to learn — and any correction fitted to P27's residuals is **peek-informed and inadmissible**. The
  next prediction pre-registration must name how its mechanism is estimable from ≤2021 data alone. If
  none can be named, **close the stream on the benchmark ladder**; that is now the recommended
  default rather than a fallback.
- **B2 note for the next cycle.** `age_cat` is now used. Untouched country modules unchanged and still
  led by **`con` (133 cols, Program 7)**, then `fin25`, `fin31`, `fin34`, `fin43`, `fin13`, `fin14`,
  `dig_acc`, `merchant_pay`, `borrow_any_t_d`. **2011→2014 is no longer the thinnest transition**
  (E34 used it). The thinnest *frames* are now `gender` and `urbanicity`; the largest untouched
  surface in the whole repo remains the **micro consumer-protection/digital-risk block** (`con` 52
  cols, `fin48`/`fin49` 12 cols, zero mentions).

## Addendum (2026-08-09, from the E36/U21/P28 cycle)

- **Program 3 — item 3.7 is answered, negatively, and the lineage cap now binds.** The
  resource/ascription dividing line does **not** hold as a two-class rule: employment's *usage* gap
  narrowed in 57.4% of economies (the registered divergence bar was < 50%), and the `gender` frame
  is a coin flip on both margins (54.5% access, 53.2% usage, both p > 0.5). What survives is an
  **ordering, not a split**: access-minus-usage asymmetry runs income +23.3pp > education +18.0 >
  laborforce +7.1 > gender +1.3 > age −0.9. **New item 3.8:** if this ordering is to become a claim,
  it needs a pre-registered *monotonicity* statistic (e.g. rank correlation of the asymmetry against
  an independent measure of how resource-linked each axis is), not five separate share tests — and
  it must take a parent other than E31, since **E31 → E34 → E36 exhausts rule B3's cap**.
  Second finding, on a frame at zero prior mentions: **`gender` is the purest big-country artifact
  in the ledger** — weighted mean Δ log-odds access −0.266 against an unweighted −0.002, with G6
  flipping the sign to +0.057. The pop-weighted gender access gap fell 10.2 → 4.6pp over 13 years;
  in the typical economy it barely moved.
- **Program 5 — the micro half is open and item 5.3 is answered.** Among accountholders the
  connectivity gap in digital-payment use is **+13.6pp**, *smaller* than the education gap
  (**+16.8pp**) on the same sample, and conditioning on `internet_use` absorbs only **22.8%** of the
  education gradient. The result that reframes the ruler: **account holding absorbs 55.5% of the
  unconditional connectivity gap** (+30.5 → +13.6pp), where it absorbs almost none of the education,
  income or age gradients. Connectivity is mostly an *access* story; the resource axes are not.
  **5.4 is answered descriptively** (offline share among accountholders: 43.6% primary-or-less vs
  2.3% tertiary; 34.6% at 65+; 22.7% rural vs 11.8% urban; sex nearly flat). **New item 5.5:** the
  within-country version of 5.3 (per-economy connectivity gaps, M2 per economy, the U19/U20 design)
  — the pooled figure could still be a composition artifact and every other ruler axis has had that
  test.
- **The prediction stream is CLOSED.** P28 (basin-level drift, the last untested knob on the base
  predictor and the mechanism P27's rule demanded) cleared both of P26's screening conditions on
  account — single-peaked <=2021 CV curve, interior minimum, +0.107pp margin — and then **worsened
  the holdout 5.014 → 5.124**. Sixth CV→holdout non-transfer, first to pass the shape screen: at
  `neff` ≈ 7 the *shape* of a CV curve is no more informative about the holdout than its argmin was.
  Champion final: **account 5.014 / resilience 6.625 / saving 6.831**, skill over persistence
  10.1% / 0.8% / 30.1%. Do not register another predictor experiment; if the stream is ever
  reopened it should be by a change to the *task* (a new target, or an earlier holdout wave), not by
  another mechanism on this one.
- **Program 7 is BLOCKED, not deferred.** The microdata zip ships no codebook and the `con*` items
  are bare numeric codes, so the mandatory mapping pass cannot be done from the repo (see
  `HARNESS_V2_NOTES.md` item 5). Until the questionnaire is obtained, the largest untouched block is
  unreachable — plan cycles as if it did not exist.
- **B2 note for the next cycle.** `gender` and `laborforce` are now used; `internet_use` is now used.
  The thinnest remaining *frame* is `urbanicity` (single-wave, so gap trajectories are impossible).
  Untouched country modules unchanged: `fin25` (emergency-fund sources, agenda 4.3, the best
  remaining new-ground target), `fin31`, `fin34`, `fin43`, `fin13`, `fin14`, `dig_acc`,
  `merchant_pay`, `borrow_any_t_d`. The untouched micro surface outside `con` is `fin22`, `fin24`,
  `fin31`, `fin34`, `fin39`, `fin43` and the payment-channel singletons.

## Addendum (2026-08-10, from the E37/E38/E39 cycle)

- **Program 6 is CLOSED, negatively, by the experiment that opened it.** E37 ran items 6.1–6.3 as
  the loop's first lagged design and no rung survives: **R1 +0.066** (interval through zero, G6
  flips the sign), **R2 +0.447** but with jackknife retention **0.28** and a **−0.434** reversal in
  2014→2017, **R3 −0.126** pooled while the three windows read **+0.295 / +0.280 / −0.742**. **Item
  6.4 (the diagonal-dominance matrix) is withdrawn, not deferred** — a 4×4 matrix of a design whose
  best cell is a five-country artifact, evaluated at `neff` ≈ 7, is a false-discovery machine. Item
  **6.5 is answered by E38** (below). Program 6 has no live items.
- **Two rules for every future pooled-transition design, both learned the hard way in E37.**
  (i) Report the **country-level** Kish `neff`, not the stacked one: three rows per economy tripled
  the row-level figure to 22.2 while the honest figure stayed at **7.5**, and the bootstrap must
  resample **countries carrying all their rows**. (ii) **Always print the per-window terms.** R3's
  pooled −0.126 was the average of a stable positive relationship and a violent negative one; the
  pooled number described neither.
- **Program 1 — the replication debt is now effectively exhausted, and mostly negatively.** E38 ran
  E5b on both earlier transitions: the partial is **−0.654 / +0.591 / −0.595**, i.e. it reverses
  between consecutive windows and reverses back, with G6 retentions of 0.41 / 0.05 / 0.05 and every
  bootstrap interval straddling zero. **E5b fails promotion and is recommended for demotion to
  `discard`.** Remaining `keep-window` and unreplicated: **E7** (already recommended for demotion by
  E32) and **E22**. With E23/E24/E25 failed (E35) and E5b failed here, the honest summary is that
  **only the six E28/E30 rail promotions ever replicated**. **New rule proposed for the next
  protocol amendment: a promotion requires EVERY tested earlier window to agree in sign, not one of
  them** — E38's promotion rule passed mechanically on a claim that reverses, and only the standing
  E4 magnitude rule stopped it.
- **A distillation is now overdue and has a concrete backlog.** Two demotions are pending and
  un-executed (**E7**, **E5b**); items 2.2/2.3 are paid for the Δ→Δ and partial families but open
  for the level→change and gap families; and E39 changes the framing the paper draft is built on.
  **The next cycle should be a distillation pass, not three new experiments.**
- **Program 1 item 1.5 is answered, and it is the cycle's keep.** E39: 2021→24 is a real
  within-country saving episode (**42.1%** of economies ≥ +10pp against a 20.8% previous best,
  largest unweighted median of the four windows, G5 ok at 1.7pp) — it survives the weighting
  critique that sank E31/E36. **But each margin peaks in a different window: account ownership
  2011→14, digital payments 2014→17 (2021→24 is digital payments' WEAKEST window, 21.1%), saving and
  borrowing 2021→24 (borrowing highest of all, 52.6%).** **New item 1.6:** rewrite the paper draft's
  Section 4 around a **balance-sheet** window rather than a digital-inclusion one, and check the
  rails claims (E1/E10/E12) against the fact that the rails themselves were **decelerating** in the
  window where they correlate best with saving.
- **Movers do not repeat, and this is now measured.** Consecutive-window Spearman of per-country
  changes is **≤ +0.07 in all ten pairs and negative in eight** (formal saving −0.413 / −0.350 /
  +0.070). Together with E37's null this is one fact: nothing observable at t predicts the size of
  the next move. It is the best available post-hoc account of why the prediction stream closed where
  it did, and it should be cited whenever anyone proposes reopening it.
- **B2 note for the next cycle.** `borrow_any_t_d` is now used and **2011→2014 is no longer thin**
  (E39). Untouched country modules: `fin25` (agenda 4.3, still the best remaining new-ground
  target), `fin31`, `fin34`, `fin43`, `fin13`, `fin14`, `dig_acc`, `merchant_pay`, plus the blocked
  `con`. **A micro design was pre-checked and abandoned before registration:** mobile-only vs
  bank-only accountholders on the untouched `merchantpay_dig` column qualifies only **5 of 77**
  economies at M2's n ≥ 100 per cell, so that column is pooled-only and badly composition-confounded
  — do not re-propose it as a within-country design.

## Addendum (2026-08-11, from the E40/E41 distillation cycle)

- **Rule B7 is PAID and Program 2 is effectively closed.** E40 ran a **ledger-wide** BH over
  **thirty-three** association tests in six blocks (Δ→Δ, partials, level→change, gap designs, the
  2024 cross-section, and the earlier-window replications), all recomputed from raw frames —
  **33/33 reproduced the r on record within 0.02**. Items 2.2 and 2.3 are now paid for **every**
  association family, not just Δ→Δ and partials. Results: **18/20 kept rows survive BH on `p_boot`**,
  and **the only two failures are E7 and E5b — exactly the two demotions that were already pending**.
  **1/33 survives at `neff`** (E22a, SSA, `neff` = 9.5, the highest in the family precisely because
  it excludes the giants) against **26/33 on nominal n**. Median `neff` **7.2** vs median nominal n
  **71**. Median de-weighting shift ledger-wide is **−0.051** — E32's "relocates rather than
  inflates" survives, now measured on six designs instead of one.
- **Item 2.5 is the live inference item and it has been upgraded from clean-up to structural.**
  E40's claim C **failed**: two ledger discards cross 0.30 on de-weighting (**E16** +0.198/+0.555,
  **E26** +0.294/+0.364), and **E41 produced a third the same day in a live test** — +0.039 weighted
  against **+0.418 unweighted**, with drop-top-5 at **+0.421**. The weighting is deciding
  keep/discard in both directions at roughly one case per handful of tests. **New rule B9** now
  requires the unweighted twin on every association keep and a `keep-weighted` status when the two
  lenses disagree. **New item 2.6:** re-examine E16 and E26 under B9 as candidate `keep-weighted`
  rows — E26 in particular, because the paper's Section 6 boundary rests on it.
- **Two demotions executed, one flag raised.** E7 and E5b are now `discard` in `findings.tsv`
  (recommended by E32 and E38, confirmed independently by E40). **E13 is flagged**: it fails the
  unweighted lens in **both** windows (+0.188 and, in its E30b replication, +0.248), so its
  `keep-general` promotion rests on the population weighting twice over. Flagged, not demoted.
- **Program 1 status — final.** The replication debt is closed. Only **E22** remains `keep-window`
  and unreplicated (E22 is a 2021→24 regional split of E1, whose parent *is* replicated). The
  honest ledger summary: **six bivariate co-movements replicated (E1/E10/E11/E12/E13/E14), one of
  them flagged; every partial and every level→change design that was tested on an earlier window
  failed.**
- **E39's balance-sheet reframing passed an out-of-sample check.** E41 inserted a margin chosen
  *after* the reframing was written — `merchant_pay`, an untouched module — into E39's table and it
  sorted with the digital rails (**26.3%** of economies gaining ≥ 10pp) rather than the balance
  sheet (saving 42.1%, borrowing 52.6%). **Item 1.6 is executed**: `PAPER_DRAFT_v2.md` now carries a
  seven-point CORRECTIONS OWED block and `EXTENSIONS_DRAFT.md` a status block; the v3 rewrite itself
  is the natural next non-experiment cycle.
- **B2 note for the next cycle.** `merchant_pay` is now used. Untouched country modules: **`fin25`**
  (emergency-fund detail — note that only `fin25e2`/`fin25e2b` have 2021 *and* 2024; the other
  twelve columns are 2024-only, so the agenda's "2021+2024" description of this family was too
  generous), `fin31` (digital-payment detail, **four waves × 77 economies — the best-covered
  untouched block left**), `fin34` (wage payment modes, four waves), `fin43` (agricultural payments,
  four waves), `fin13`/`fin14` (2024, only 27 economies), `dig_acc` (2024-only), plus the blocked
  `con`. **Caution carried from Program 7:** `fin31`/`fin34`/`fin43` are letter-suffixed items with
  no questionnaire in the repo, so any experiment on them needs the mandatory mapping pass logged as
  exploratory first — they are not as free as their wave coverage makes them look. The thinnest
  remaining *frame* is `urbanicity` (single wave).

## Addendum (2026-08-13, from the E42/E43 cycle)

- **Program 2 is CLOSED, and item 2.6 resolved in an unexpected direction.** E42 executed the B9
  re-status (**E16 and E26 → `discard-weighted`**) and then found that the substantive question
  behind it has a clean answer: the account-growth ~ formal-saving co-movement holds at
  **+0.470 / +0.361 / +0.394 / +0.555 unweighted across all four transitions**, every bootstrap
  interval excluding zero, and at **+0.431 / +0.736 / +0.641 / +0.198 weighted** — clearing 0.30 in
  three of four windows there too. **E16 was never a weak association; it was a strong one measured
  in the single window where the weighting cancels it, and P3 shows the cancellation is China
  alone** (drop China: +0.198 → +0.726; drop India: +0.273). New statuses **B11**
  (`keep-unweighted` / `keep-general-unweighted`) and **B12** (name the economy, never "five
  economies") are in `program_findex.md`. Item 2.5 is subsumed: the answer to "how much of each
  result is the weighting" is *cell-specific and sometimes one country*, which is why B12 now
  requires the leave-one-out by name.
- **The single most consequential line for the paper draft.** E40's "BH rejects 1 of 33 at
  `neff` ≈ 7" is a critique of the **population-weighted** ledger only — an unweighted correlation
  over 77 economies has `neff` = n. The corrections block in `PAPER_DRAFT_v2.md` currently states the
  `neff` problem without this qualification and should be amended in the v3 rewrite: the honest
  framing is that the repo has been reporting the typical-*person* statistic as though it answered the
  typical-*economy* question, not that its associations are undersupported across the board.
  Regional clustering remains unmodelled under either lens and is a genuine unaddressed limitation.
- **Program 3 — item 3.6 is answered and it is a `keep-window`.** E43: the 2021–24 saving surge
  reached **every** disadvantaged half (weighted Δ +7.4 to +16.0pp; 29–56% of economies delivering
  ≥+10pp to the disadvantaged group against E39's 42.1% all-adults reference), with **the young the
  only slice to out-gain its counterpart** (+16.0 vs +14.2). **New item 3.9, and it is now this
  program's highest-value one:** replicate the primary on 2017→2021 — the slice frame supports it and
  it is the only route to `keep-general` under B4.
- **A gap-design trap sprung for the second time.** E43's registered pp-gap secondary showed the
  income, education and labour-force gaps widening in roughly three economies of four, surviving G6
  *and* de-weighting; its scale-free log-odds twin showed **no systematic widening**, with income at a
  52.7% coin flip and unweighted/G6 changes turning negative. This is E21's discard reproduced on five
  axes at once. `program_findex.md` now requires the log-odds twin on every gap claim. **Anyone
  tempted to write "the surge was regressive" should read E43's diagnostic table first.**
- **B2 note for the next cycle.** The `education`, `age_cat`, `laborforce` and `gender` slice frames
  are now properly used (five dimensions in one experiment) and **2011→2014 and 2014→2017 gained a
  four-window design**. `urbanicity` remains the only untouched frame and is single-wave, so it admits
  cross-sections only. Untouched country modules are unchanged and still led by **`fin31`** (digital
  payment detail, four waves × 77 — the best-covered untouched block), then `fin25`, `fin34`, `fin43`,
  `fin13`, `fin14`, `dig_acc`, plus the blocked `con`. **All of them are letter-suffixed items with no
  questionnaire in the repo**, so each needs the mandatory exploratory mapping pass first, and
  `dig_acc` was pre-checked this cycle: it correlates **+0.963** with `g20_any` in the 2024
  cross-section, so it is close to a restatement of the digital-payment headline and is a poor
  new-ground target despite being untouched.

## Addendum (2026-08-15, from the E44/E45 cycle)

- **Program 3 — item 3.9 is answered, negatively, and E43's promotion route is closed.** E44 ran
  E43's bars verbatim on all three earlier transitions: **0/5, 0/5 and 1/5 dimensions** clear them
  against 5/5 in 2021→24, so **E43 stays `keep-window` and is now on record as having *failed* its
  promotion test**. The failure is a **magnitude** failure, declared in advance: bar (a) is nearly met
  in the earlier windows (+4.49 to +6.41pp across slices) while bar (b) — 25% of economies delivering
  ≥+10pp to the disadvantaged half — is missed everywhere (0.0–36.8% against 29.1–56.4%). E39 had
  already established 2021→24 as the largest within-country saving episode of the four; **there was no
  earlier episode of that size for the breadth question to be asked of.** No further replication of
  E43 should be registered — the answer will not change by re-asking it.
- **A frame fact for anyone planning `pan_grp` work on earlier waves:** the slice frame covers only
  **27 / 34 / 38** economies in 2011→14 / 2014→17 / 2017→21 against 55 in 2021→24, at country-level
  Kish `neff` of **4.2 / 4.6 / 4.8**. The earlier windows are thin in this frame in a way the `all`
  frame is not, and any design there should be powered accordingly.
- **New item 1.7, from E44's earlier-window table:** formal saving **declines in every slice** in
  2014→2017 (weighted Δ −3.65 to +2.35pp, unweighted medians negative in four of five). That is the
  slice-level counterpart of the `save_any_t_d` 53.1 → 43.6 drop that item 1.4 flags as possibly
  definitional. **Settling whether the 2014→17 drop is real or a definitional break is now blocking
  two items** (1.4 and any decade-scale claim on this margin) and should be the next Program-1 slot.
- **Program 7-adjacent — `fin31` is screened and the module is HALF-open (E45).** It is neither a
  `dig_acc`-style restatement (median |r_level| **0.745 wtd / 0.680 unwtd** against a 0.80 bar) nor
  cleanly independent (no item clears the independence definition). **New item 7.6, and it is the best
  new-ground target this cycle produced:** `fin31d` / `fin31d_s` are the **only country-file columns
  that move against the digital-payment headline** (−0.401 and −0.730 in 2024 levels, on both lenses,
  through G6), and `fin31d` **falls 47.1 → 26.6pp** across the decade while `g20_any` rises 34.3 →
  60.9. Structurally this reads as a **cash / non-digital residual margin** and it is the loop's first
  candidate for measuring the *retreat of cash* rather than the advance of digital payment — with the
  standing caveat that all `fin31` item meanings are inferred from levels and coverage
  (`HARNESS_V2_NOTES.md` item 6), never from a questionnaire. Four waves × 77 economies, so it
  supports Δ designs and earlier-window replication, unlike most untouched blocks.
- **A `neff` clarification that changes how results should be read, now rule-level.** E45's
  `fin31a_31b` cell has the ledger's usual `neff` = 7.2 and is simultaneously the most robust cell in
  it: weighted +0.797 vs unweighted +0.815, drop-top-5 +0.821, largest leave-one-out **Brazil at
  −0.042**. A low `neff` says the *weights* are concentrated, not that the *result* is fragile —
  contrast E42's China cell at the same `neff`. Four diagnostics, four questions.
- **B2 note for the next cycle.** `fin31` is now used (its `_s` family supports 2021→24 only; the
  unsuffixed items support all four transitions). Untouched country modules remaining: **`fin34`**
  (wage payment modes, four waves — now the best-covered untouched block), `fin43` (agricultural
  payments, four waves), `fin25` (mostly 2024-only), `fin13`/`fin14` (2024, 27 economies), `dig_acc`
  (2024-only and a near-restatement of the headline), plus the blocked `con`. The `pan_grp` slice
  frames are now used on **all four** transitions. `urbanicity` remains the only untouched frame and
  is single-wave.

## Addendum (2026-08-15b, from the E46/E47/E48 cycle)

- **Program 1 — item 1.4 is ANSWERED and item 1.7 is unblocked.** E46 ran five pre-registered
  diagnostics on the 2014→2017 `save_any_t_d` drop (53.1 → 43.6) with the verdict rule fixed in
  advance. The rule returns **inconclusive** (1 of 3 pass), but **two of the three failures are
  failures of the definitional hypothesis**: high-income economies **rose** in the same window
  (+1.65pp weighted, only 45.0% falling, against a 70% bar) under the *same* questionnaire, and the
  developing series returns to **53.0 in 2024 — 0.1pp from its 2014 value** after passing through
  43.6 and 42.4. An instrument does not un-break itself. **Treat the decade series on this margin as
  continuous; stop hedging decade-scale saving claims on a suspected definitional break.** What
  diagnostic (c) adds and no future write-up should drop: **90.2% of the drop sits in the non-formal
  residual** (Δformal −0.91pp against Δresidual −8.36pp; per economy, total falls in 62.3% but formal
  in 49.4%). Whatever happened in 2014→17 happened to saving *outside* financial institutions. The
  design cannot separate a real informal-saving contraction from a change in how non-formal channels
  were enumerated, and it should not pretend to. **Program 1 now has no live items.**
- **A frame fact worth carrying:** the **high-income panel** (`pan_all` minus `pan_dev`, 40 economies,
  `neff` 9.2 — the highest in the ledger, precisely because it excludes the giants) is now used and is
  a cheap, powerful **placebo frame** for any "did the instrument change?" question. Caveat: it holds
  only **5** economies reporting `save_any_t_d` in 2024, so it supports early-wave contrasts, not 2024
  ones.
- **Programs 7-adjacent — a second counter-moving margin, and the module screen that found it.** E47
  drew **`fin34`** (wage payment modes, 8 cols × four waves, **zero prior mentions**) and its
  registered screen **keeps**: **`fin34c` correlates −0.552 wtd / −0.486 unwtd with `g20_any`** in the
  2024 cross-section, through G6 (−0.553), largest leave-one-out **Brazil +0.096**. The screen used a
  **four-way classification** (restatement / aligned / **counter-moving** / independent, both lenses
  agreeing or else `mixed-lens`) that directly fixes the bar E45 logged as mis-specified against
  itself — **and it earned its keep on first use**: E45's independence definition would have missed
  `fin34c` exactly as it missed `fin31d_s`. **This screen is now the recommended first move on any
  untouched module**, replacing the redundancy/independence pair.
- **The orientation EMERGES, which is the part worth following.** `fin34c` vs `g20_any` by wave:
  **+0.028/−0.122 (2014) → −0.419/−0.323 (2017) → −0.690/−0.367 (2021) → −0.552/−0.486 (2024)**. It
  starts orthogonal and turns counter-moving as digital payment spreads. Both candidate cash margins
  also share an odd trajectory: a decade-long fall then a **rebound in the last window** (`fin34c`
  15.9 → 8.0 → 15.2; `fin31d` 47.1 → 20.5 → 26.6). **New item 7.8: what is the 2021→24 rebound?** It
  is common to two items in two modules and is unexplained.
- **Item 7.6 is answered in two halves, and the split is the finding.** E48's **primary is
  `discard-weighted`**: r(Δ`fin31d`, Δ`g20_any`) clears −0.30 on both lenses in **1 of 3** registered
  cells — the weighted lens would have kept 3/3 (−0.400 / −0.759 / −0.336), the unweighted 1/3
  (−0.159 / −0.352 / −0.266). **E45's counter-moving level correlation is a cross-sectional
  composition fact — cash-heavy economies are digital-poor economies — not a within-country dynamic
  one.** The **secondary keeps** (`keep-window`): the two counter-moving margins **retreat together**,
  r(Δ`fin31d`, Δ`fin34c`) = **+0.515 / +0.389** over 2014→2024, surviving BH at q = 0.10 over four
  registered pairs, with a partial controlling for Δ`g20_any` that **strengthens to +0.597 / +0.383**.
  The two digital-aligned modes run the other way (`fin34a` −0.744, `fin34b` −0.799), so all four
  items sort onto opposite sides of one axis. **New item 7.7, the promotion route for E48b:**
  replicate the `fin31d`~`fin34c` pair **per window** (2014→17, 2017→21, 2021→24) — it is currently a
  single long-difference cell.
- **A registered *direction* did real work, and this is a design lesson.** E48's secondary named the
  predicted sign in advance. `fin34a` and `fin34b` came back **larger** than the keep pair (−0.744,
  −0.799) and were **not eligible**, because they point the opposite way. Without the direction in the
  registration, the obvious write-up would have been "three of four pairs cohere at |r| ≥ 0.30" — a
  sentence that describes two contradictory patterns as one. **Every future multi-item family test
  should register the sign, not just the magnitude.**
- **B2 note for the next cycle.** `fin34` is now used, and the **high-income panel frame** is now
  used. Untouched country modules remaining: **`fin43`** (agricultural payments, four waves × 71 — now
  the best-covered untouched block and the natural next four-way screen), `fin25` (mostly 2024-only),
  `fin13`/`fin14` (2024, 27 economies), `dig_acc` (2024-only, a near-restatement), plus the blocked
  `con`. The largest untouched surface in the repo is still the **micro** side: `con` (52 cols),
  `fin48`/`fin49` (12), and `fin22`/`fin24`/`fin31`/`fin34`/`fin39`/`fin43` — **154 micro columns in
  19 families, zero mentions**, and the micro stream has not run since U21. `urbanicity` remains the
  only untouched frame and is single-wave.

---

# Cycle shape — REWRITTEN 2026-08-15c (the old one aimed a third of every run at closed programs)

**The old shape is dead and must not be used.** It read *"one Program-1 replication + one new-ground
experiment + one prediction experiment, with Programs 1 and 2 interleaved every third cycle."*
**Program 1 closed on 2026-08-15** (E46 answered its last live item, 1.4/1.7). **Program 2 closed on
2026-08-13** (E42). **The prediction stream closed at P28 on 2026-08-09.** Two of the three slots
named point at nothing.

## The current shape

| slot | what goes in it | the rule behind it |
|---|---|---|
| 1 | **an untouched-module pass**: mandatory mapping (exploratory) + the four-way orientation screen | B2 + Documentation obligation 2 |
| 2 | **a micro-stream (`U`) experiment**, at least every third cycle | **B17** |
| 3 | **a replication, promotion test, or inference pass on a standing keep** — under B14 this is now a long difference or an all-windows design, never a fresh single adjacent window | **B14**, B4/B8 |

**Before slot 1 is chosen:** run `python3 coverage.py` (B1), regenerate and read
`LEDGER_INDEX.md` (`python3 make_index.py`), and **check the B18 distillation trigger**. If the
trigger has fired, the whole cycle is a rewrite cycle and none of the three slots is used.

## Live programs, as of 2026-08-15c

- **Programs 1, 2 and 6 are CLOSED.** Do not register against them.
- **Program 3** (`pan_grp` inequality panel): items 3.1, 3.2, 3.5, 3.8 live; 3.6/3.9 closed by E44.
- **Program 4** (welfare margin): item **4.3** (`fin25` emergency-fund sources) live; **4.5** (obtain
  the `fh1`/`fh2` labels) blocked on the questionnaire.
- **Program 5** (connectivity): item **5.5** live (the within-country version of 5.3).
- **Program 7** (consumer protection): **BLOCKED** on the questionnaire. Its adjacent items **7.7**
  and **7.8**, below, are not.
- **New item 7.7** — the promotion route for E48b: replicate the `fin31d`~`fin34c` pair **per window**
  (2014→17, 2017→21, 2021→24). Currently a single long-difference cell.
- **New item 7.8** — **what is the 2021→24 rebound?** Both counter-moving margins fall for a decade
  and then turn: `fin31d` 47.1 → 34.1 → 20.5 → **26.6**, `fin34c` 15.9 → 11.8 → 8.0 → **15.2**. Common
  to two items in two modules, and unexplained.
- **New item 3.10** — the best remaining untouched *country* module is **`fin43`** (agricultural
  payments, four waves × 71). It is the natural next slot-1 four-way screen.

## The prediction stream — the ONE condition that reopens it

P28's closing rule says the stream may reopen only by a change to the **task**, never by another
mechanism on this one. The strongest available task change, and the only one currently recommended:

> **An earlier holdout wave.** Train on history ≤ 2017 and predict 2021, scoring with the same
> evaluator. The champion has been evaluated on **exactly one** holdout, so its MAEs — account
> **5.014**, resilience **6.625**, saving **6.831** — have no error bar, and nobody knows whether
> 5.014 is a property of the method or of the 2024 wave. This is estimable entirely from data the
> current rules already allow, and it is a *validation* of the closed champion rather than a new
> attempt to beat it.

Everything else stays closed. In particular, **do not** register another shrinkage-operator variant:
adaptive `k` (P24/P25), basin center (P22/P23), the global constant (P9), resolution (P26), stage
count (P19–P21) and basin drift (P28) are all tested and rejected, and there have been **six
CV→holdout non-transfers**, one of them after passing P26's shape screen.

---

## Addendum (2026-08-16, the B18 distillation cycle — no experiments)

**The cycle registered nothing.** Rule B18 fired on its first cycle in force: `PAPER_DRAFT_v2.md`
carried **seven** CORRECTIONS OWED against a threshold of five. The count branch had *not* fired
(seven experiments since the 2026-08-11 distillation, against a threshold of ten), so the draft was
stale by being **wrong**, not by being **behind**. Output: **`PAPER_DRAFT_v3.md`**, which executes all
seven corrections and folds in E42–E48; v2 marked SUPERSEDED with its corrections block frozen;
`EXTENSIONS_DRAFT.md` marked absorbed into v3; B18 amended to read the highest-numbered draft file.

- **The micro quota (B17) is UNPAID and is carried.** The micro stream has not run since **U21
  (2026-08-09)**, which is now two cycles. **The next cycle must open with a `U` experiment** — this
  is the single most binding constraint on the next run, ahead of the B2 breadth cell. The reason has
  not changed and has strengthened: the micro stream holds **14 of the ledger's 36 keeps** on 23
  experiments (a 61% keep rate against 44% country-side), and **154 micro columns in 19 families have
  zero mentions**.
- **A design-family fact the rewrite surfaced, and it belongs in the agenda rather than only in the
  paper.** Grouping the ledger by *design* rather than by topic gives base rates that no single
  experiment shows: **`level-to-change` is 0 keeps in 7 attempts**, while `micro-cross-section` is
  14/23 and `delta-delta-multi` (the all-windows design B14 now requires) is 3/4. Read the 0/7 as a
  property of the *instrument on this panel*, not of the seven hypotheses — it is the same fact as
  E39's repeat-mover null (consecutive-window Spearman ≤ +0.07 in all ten pairs, negative in eight)
  seen from the design side. **Do not register another level-to-change design without first stating
  what makes it different from the seven that failed.**
- **The distillation confirmed the agenda's live-item list is accurate.** No status changes were
  owed: the E7/E5b demotions were executed 2026-08-11, the failed promotions (E23/E24/E25, E43, E5b)
  are recorded as *failed* rather than *not attempted*, and E13's weighting flag stands. The ledger
  was in sync with itself; only the draft was behind it.
- **Live items, unchanged by this cycle:** 3.1, 3.2, 3.5, 3.8 (`pan_grp`); 4.3 (`fin25`); 5.5
  (within-country connectivity gaps — **the natural B17 micro draw for the next cycle**); 7.7
  (per-window replication of the `fin31d`~`fin34c` co-retreat); 7.8 (the unexplained 2021→24 rebound);
  3.10 (`fin43` as the next untouched-module screen). Programs 1, 2 and 6 stay closed; Program 7 stays
  blocked on the questionnaire; the prediction stream stays closed with one reopening condition (an
  earlier holdout wave).
- **A non-analytical item promoted to the top of v3's agenda, because three separate lines of work are
  blocked on it:** obtain the Findex questionnaire. It blocks the `fh1`/`fh2` polarity (Program 4),
  the `fin31`/`fin34` cash-margin labels (items 7.6–7.8, currently structural inference only), and the
  entire `con` module (Program 7, 133 country columns and 52 micro columns).
- **B2 note for the next cycle.** No new coverage was consumed — the cycle computed no outcome.
  Country modules untouched: `con` (blocked), **`fin` (93 cols — see the correction below)**,
  `fin13`, `fin25`, `fin14`, `fin43`, `inactive_t_d_s`. `urbanicity` remains the only unused frame and
  is single-wave. Transition mention counts remain lopsided at 19 / 64 / 127 / **286** across
  2011→14 / 14→17 / 17→21 / 21→24.

- **CORRECTION, same day — every B2 note since 2026-08-05 has named the wrong "best remaining
  untouched block", and this one did too until it was checked.** The notes have rotated through
  `fin25` → `fin31` → `fin34` → `fin43`, each crowned "the best-covered untouched block left", while
  the **93-column `fin` catch-all sat unopened** because the module summary lists it as one anonymous
  family and no cycle ran `coverage.py --module fin`. Opened on 2026-08-16, it contains **24 columns
  with at least three waves at ≥70 developing economies**, of which **`fin10` and `fin2_t_d` have all
  five waves × 77 economies** — better wave coverage than any indicator the ledger has ever used
  outside the headline set, and far better than `fin43` (6 cols, four waves × 71). Also present with
  usable Δ coverage: `fin30` and `fin37` (four waves × 77), the `fin37_39*` family (five columns, four
  waves), the `fin37_38*` and `fin38*` families (three waves × 77), and `fin26a` (three waves).
  **`fin10` / `fin2_t_d` are now the recommended slot-1 draw, ahead of item 3.10's `fin43`**, subject
  to the standing rule that an untouched module gets the mandatory exploratory mapping pass and the
  four-way orientation screen first — and to the standing caveat that item *meaning* is inferred from
  levels and coverage, never from a questionnaire.
  **The process lesson is the reusable part:** a module-level coverage summary hides a catch-all, and
  five consecutive cycles inherited the previous cycle's B2 note instead of re-deriving it — the same
  seeded-from-the-last-cycle failure the 2026-08-01 audit created rule B1 to stop, reappearing one
  level up in the *instrument's own summary line*. **Every cycle must run `coverage.py --module` on
  the largest untouched family before naming a target, not read the family count and move on.**

## Addendum (2026-08-17, from the U22/E49/E50 cycle)

- **Program 5 — item 5.5 is ANSWERED and the program's micro half is now closed.** U22 keeps: the
  connectivity gap in digital-payment use among accountholders has a **median of +10.62pp within
  economies, positive in 55 of 56 (98.2%)**, with a composition wedge of **+4.58pp (30.1% of the
  pooled gap)** — the largest wedge of the three ruler axes given this test (U19 22%, U20 28%) and
  still a minority of the pooled figure. U21's pooled 55.5% absorption of the connectivity gap by
  account holding becomes a **median 65.0% within economies**, so the pooled number understated the
  typical economy. **A frame fact for anyone planning micro within-country work:** M2 on *both* cells
  of a connectivity split qualifies only **56 of 140 economies holding 40.8% of accountholding
  respondents**, because the offline accountholder cell is thin wherever internet use is high. The
  qualifying set is tilted toward lower-connectivity economies and any median computed on it is a
  statement about them. The saturated cases (Kenya +0.3, Malawi +0.1, both 97–99% on both sides)
  show the gradient closing where digital payment is universal.
- **The `fin` catch-all is OPENED and it is not a source of counter-moving margins.** E49 screened
  all **24 eligible columns** (≥3 waves × ≥70 developing economies, out of 93) and returned
  **0 counter-moving, 12 aligned, 7 independent, 4 mixed-lens, 1 restatement**. `fin26a` at
  **+0.933 / +0.852** is a re-description of the digital headline and must not be used as an
  independent margin — a second `dig_acc`. `fin2_t_d` and `fin10`, the two five-wave columns the
  2026-08-16 correction recommended as the best untouched draw, are both `mixed-lens`
  restatement/aligned and both moved by **China alone**. **The consequence: `fin31d` and `fin34c`
  remain the ONLY counter-moving country-file margins in the ledger, now out of three modules
  screened identically.**
- **Three structural facts recorded in `HARNESS_V2_NOTES.md` item 9, and one is a standing rule.**
  (i) The `fin37`/`fin38`/`fin39` items **compose** — `fin37_38`, `fin37_39x`, `fin38_39x` and
  `fin37_38_39x` are intersections or unions of the base items. **Any future experiment on this
  family must pick ONE level of the composition and say which**; correlating a parent with its own
  component is exactly the redundancy trap E45 was written to catch, and this family makes it easy to
  fall into. (ii) The `a`/`b`/`c`/`d` suffixes behave consistently across all three composites (a, b
  rise and are aligned; c, d fall and are independent-to-slightly-negative), the strongest available
  structural evidence that the letters are the same four categories throughout. (iii) **`fin30` falls
  57.0 → 45.3 across the decade and is NOT counter-moving** (+0.254/+0.306) — the loop's first clean
  case separating a *declining* margin from a *counter-moving* one, and a caution against reading
  the two as the same thing.
- **Item 7.7 is ANSWERED and E48b's promotion route is closed.** E50's all-windows test gives
  weighted **+0.795 / +0.650 / +0.615** (3/3) against unweighted **+0.431 / +0.243 / +0.263** (1/3),
  so the promotion is `discard-weighted` and **E48b stays `keep-window`, recorded as FAILED**. Two
  registered observations survive the failure. It is **not a reversal** — all six lens-windows are
  positive, a magnitude failure of the 0.30 bar rather than an E5b-style sign flip. And it
  **reproduces E48's primary lens split exactly (weighted 3/3, unweighted 1/3) on a different pair of
  margins in the same two modules**, with China and India carrying it. **New item 7.9:** the cash
  margins' cell is now the ledger's clearest standing case of a *stable* weighted/unweighted
  disagreement — the same split from two designs — and it deserves a B12 leave-one-out sweep rather
  than another correlation. Do not re-register the promotion; the answer will not change.
- **Item 7.8 (the 2021→24 rebound) is UNANSWERED and gained a third instance.** `fin42` in the `fin`
  catch-all falls **24.6 → 14.7 → 10.8** and rebounds to **13.4**, the same shape as `fin31d`
  (47.1 → 20.5 → 26.6) and `fin34c` (15.9 → 8.0 → 15.2). Three items in three modules now share it.
  This is the best-supported unexplained pattern in the repo and should be the next cycle's slot-3
  or slot-1 draw.
- **B2 note for the next cycle — re-derived, not inherited.** `fin` is now used. Country modules
  still untouched: **`fin43`** (agricultural payments, 6 cols × four waves × 71 — now genuinely the
  best-covered untouched country block, and this note was checked with `coverage.py --module`
  rather than read off the family count), `fin25` (mostly 2024-only), `fin13`/`fin14` (2024,
  27 economies), plus the blocked `con`. **The largest untouched surface in the repo remains the
  micro side**: `con` (52 cols), `fin48`/`fin49` (12), and `fin22`/`fin24`/`fin31`/`fin34`/`fin39`/
  `fin43` — ~150 micro columns in 18 families, zero mentions. `urbanicity` remains the only unused
  frame and is single-wave. **B17 is PAID this cycle (U22) and next falls due in three cycles.**

## Addendum (2026-08-18, from the E51/E52 cycle)

- **`fin43` is OPENED and the counter-moving margin count stays at two.** E51's four-way screen on
  the agricultural-payments module returns **0 of 4 counter-moving** against the digital headline:
  `fin43a` +0.370/+0.492 and `fin43b` +0.431/+0.391 are `aligned`, `fin43c` −0.146/−0.234 and
  `fin43d` −0.023/−0.135 are `independent`. **Four modules have now been screened with the same
  instrument (`fin31`, `fin34`, `fin`, `fin43`) and `fin31d` and `fin34c` are still the only
  counter-moving country-file margins in the ledger.** `fin43` was the best remaining prior for a
  third — payments in the part of the economy where cash persists longest — so the two-margin count
  is now hard to read as a sampling accident.
- **NEW ITEM 7.10 — the anchor split on `fin43c`, the loop's best-specified unregistered lead.**
  `fin43c` is *independent* of `g20_any` (−0.146/−0.234) and **counter-moving with `account_t_d` on
  both lenses** (−0.389 / −0.322, G6 −0.273, CI [−0.653, +0.035]). That is the **mirror image of
  `fin34c`**, which counter-moves with digital payment and not with access. E51's secondary carried
  no registered bar and the interval includes zero, so this is a **lead, not a finding**. The
  registered version is a primary against `account_t_d` with a Δ design or a long difference — note
  `fin43c` carries four waves — and it should say in advance which anchor a "cash margin" is supposed
  to run against, because the two known cases disagree.
- **`_s` columns are CONDITIONAL versions and must never share a correlation with their base item.**
  `fin43c` 8.8% of adults vs `fin43c_s` 77.8% on 30 economies; `fin43b` 2.2% vs `fin43b_s` 46.8% on 3.
  Recorded as `HARNESS_V2_NOTES.md` item 10. All `_s` columns in the country file are unusable on
  coverage grounds anyway (2–52 economies).
- **Item 7.9 is ANSWERED and the answer is "neither mechanism", which is itself the result.** E52's
  weight-structure sweep on the `fin31d`~`fin34c` cell returns **INCONCLUSIVE** under its registered
  rule. **Leverage is rejected 0/4**: winsorizing the weights at the 90th percentile lifts `neff`
  from 7.2 to ~32 and leaves r_w at **+0.591 / +0.466 / +0.418 / +0.476**; even a median cap
  (`neff` ≈ 60) gives +0.468 / +0.294 / +0.292 / +0.403. **The binary heterogeneity pattern fires
  only 2/4**, and it fails because the *bottom* population tercile also clears +0.30 in two cells,
  not because the top fails — the top tercile clears the bar in **4 of 4**.
- **NEW ITEM 2.1b (inference layer) — the graded size gradient, and it must be registered fresh.**
  E52's within-tercile unweighted r rises with population size in **4 of 4 cells** (mean
  top-minus-bottom **+0.253**, monotone across all three terciles in 3 of 4). This is the natural
  registered form of the heterogeneity hypothesis and **E52 cannot claim it, having looked first**.
  A clean registration would test the gradient on a *different* cell — the six bivariate rails
  (E28/E30) are the obvious candidates and would say whether population-graded association strength
  is a property of this cash cell or of the ledger.
- **NEW ITEM 2.2b — ASCENT DEPTH belongs beside G6 in every write-up.** E52's mirror statistic to
  fragility depth shows the **unweighted** verdict on this cell is decided by one or two *small*
  economies: **removing Bulgaria alone lifts the 2021→24 unweighted r above +0.30**, and Ukraine plus
  Bulgaria does it for 2017→21 — exactly the two windows that produced E50's lens split. Fragility
  depth on the weighted side is 5 / 2 / 2 / 3 named economies. **G6 and B12 look only at the largest
  economies by construction, so the ledger has been reporting one-sided stability evidence.** The
  cheap fix is to report both depths on any cell where the lenses disagree; the loop should adopt it
  as a reporting habit before it becomes a rule.
- **Item 7.8 (the 2021→24 rebound) gains a FOURTH instance and is now the repo's clearest unexplained
  pattern.** `fin43c` runs 21.5 → 10.7 → 6.6 → **8.8**, joining `fin31d` (47.1 → 20.5 → 26.6),
  `fin34c` (15.9 → 8.0 → 15.2) and `fin42` (24.6 → 10.8 → 13.4). Four items, four modules, all
  cash-side, all rebounding in the same window. It still needs a **B14-compliant primary that is not
  another adjacent-window Δ→Δ**; the most promising shape is a *distribution* design in E39's mould
  (is the rebound within-country or compositional?) crossed with cross-item co-occurrence, since
  single-item mean reversion explains a V-shape but not four V-shapes in the same window.
- **B2 note for the next cycle — re-derived.** The country file is now **69/429 columns (16%)**
  touched (`coverage.py` counts all six `fin43` columns, the two unusable `_s` ones included). **Every untouched country family that clears the eligibility floor is gone**: what remains
  is `con` (133 cols, 2024-only, blocked for want of a questionnaire), `fin25` (14, mostly 2024-only),
  `fin13`/`fin14` (38 cols, 2024, 27 economies). **The B2 breadth cell therefore has to move to the
  micro side or to the frames**: 112 untouched micro columns in 17 families, and `urbanicity` remains
  the only untouched country frame (single-wave). **B17 falls due in two cycles and the next cycle
  should pay it early**, since micro is now also where B2 has to point.

## Addendum (2026-08-19, from the U23/E53/E54 cycle)

- **ITEM 7.8 IS OVERTURNED AND MUST BE REWRITTEN — the aggregate four-item cash rebound is largely
  ITEM-LEVEL ATTRITION.** E53's registered Secondary A/B, plus one labelled diagnostic, show that the
  paths this agenda has been quoting are computed over whoever reports the item in each wave. **Six
  economies report `fin31d`/`fin34c`/`fin42`/`fin43c` in 2021 and not in 2024 — Algeria, China, Iran,
  Mauritius, Russia, Ukraine — and all six ARE in the 2024 wave** (`account_t_d` present for each).
  On the balanced 71-economy set the 2021→24 changes are **−0.28 / +4.77 / +0.11 / −0.42**: three of
  the four items do not rebound at all, and **unweighted all four are flat or still falling**. The
  share of economies whose 2021→24 change is positive is **39.4 / 42.3 / 46.5 / 47.9%** — under half
  on every item, median change negative on all four. **China alone holds 25.9% of the 2021 reporting
  population on these items at levels 4.5 / 1.3 / 6.2 / 1.1; dropping China lifts the 2021 trough by
  +5.7 / +2.3 / +1.6 / +2.0pp.** The rebound is China leaving the denominator. `PAPER_DRAFT_v3.md`
  now carries this as its first CORRECTIONS OWED item (count 1 of 5).
- **What replaces item 7.8: a MINORITY within-country V-cluster, and it is real.** 10 of 71 economies
  carry the fall-then-rebound on **≥3 of the 4** items — **2.11×** an independence permutation null,
  above its p97.5, `p_perm` 0.003, bootstrap CI [7.0%, 22.5%]. Named: **Bulgaria, Congo Rep.,
  Dominican Republic, India, Madagascar, Philippines, Sri Lanka, Thailand, Uganda, Viet Nam.** The
  keep is **margin-dependent** (the two-part bar fires at the registered 1pp margin, not at 0 or 2pp,
  though direction and `p_perm` hold at all three). The population-weighted twin is 44.2% vs a 6.8%
  null — that number is India.
- **NEW ITEM 8.1 (audit, high priority) — how much of the ledger rests on item-level attrition
  between 2021 and 2024?** E53 found a six-economy, China-led attrition pattern on four cash-side
  items by accident. **No experiment in the ledger has ever checked whether its wave-to-wave
  comparison holds the economy set fixed.** The registered form is a ledger-wide sweep: for every
  column used in a Δ or path claim, the count and population share of economies reporting at t and
  not at t+1, and the aggregate difference between the unbalanced and balanced series. This is
  cheap, mechanical, and it is the natural successor to E40's BH/de-weighting audit.
- **ITEM 2.1b IS ANSWERED: NO.** E54 registered E52's size gradient fresh on the six E28/E30 rails ×
  three windows and it fails wide — mean Δr **+0.047** against a +0.15 bar, positive in **9 of 18**,
  monotone in 3 of 18, bootstrap CI [−0.074, +0.162]. The registered random-split null is decisive:
  splitting economies by population does **no more** than splitting them at random (null band
  [−0.115, +0.108], `p_perm` 0.209). **The ledger's weighted/unweighted disagreements therefore
  cannot be reread as the weighted lens correctly detecting a stronger association among large
  economies; the B9/B11/E40 de-weighting critique stands as written.**
- **NEW ITEM 2.1c (a lead, explicitly unregistered).** E54's window means are 2014→17 **−0.113**
  (2/6 rails positive), 2017→21 **+0.014** (2/6), 2021→24 **+0.240** (**5 of 6**). The size gradient
  is visible only in the most recent window — the window E52's cash cell spans. It has no
  multiplicity control and is a subset of a failed primary. A fresh registration must name the
  window in advance and should say why 2021→24 would differ.
- **PROGRAM 7's MICRO HALF IS OPEN and the country half is confirmed permanently blocked.** U23
  opened three untouched micro columns — `receive_pensions`, `receive_agriculture`, `pay_utilities` —
  and keeps: the last-mile education gradient in digital payment *mode* holds in **all three**
  (**+6.51 / +14.16 / +26.07pp**, all intervals excluding zero), so it is a property of the adult and
  not of one payer. The `con` module was re-checked this cycle and stays blocked: no questionnaire
  ships with either file and the column names are opaque, so **no `con` claim can be worded**, at
  either level. `domestic_remittances` is blocked on the same grounds — its four codes do not match
  the payment-stream family (code 4 has account 0.942 but anydigpayment 0.481).
- **NEW ITEM 7.11 — the payer-set / self-directed split in access absorption, the cycle's most
  suggestive unregistered pattern.** Account holding absorbs **69.0%** of the education gradient in
  the **pension** stream (an institution pays), **49.4%** in agriculture, and only **30.3%** in
  utilities and **30.9%** in wages. The ruler's standing ~64% figure (U10/U19) is reproduced almost
  exactly by the one stream where the payer is a public institution and missed by half where it is
  not. The registered secondary that produced it cleared its bar by **0.6pp** and is a coin flip; the
  *pattern across streams* is what deserves a fresh registration, with the ordering named in advance.
- **A FRAME FACT for micro within-country work, alongside U22's.** The within-economy composition
  check is **unrunnable** for pensions and agriculture: **zero** economies reach 100 unweighted
  respondents in both education cells. Those two streams are pooled-only and unverified on
  composition. `pay_utilities` qualifies 8 economies (14.4% of participants) with a composition wedge
  of **+3.91pp (11%)** — the smallest of any axis measured this way (U19 22%, U20 28%, U22 30%).
- **B2 note for the next cycle — re-derived.** Country file **69/429 (16%)**, unchanged: E53 and E54
  reused touched columns and bought their breadth in *design*. Micro **48/192 (25%)** after U23. The
  reachable untouched micro surface is now `fin22` (9, borrowing sources), `fin24`/`fin25e` (11,
  emergency funds — the country-side twin is also untouched), `fin13`/`fin14` (13, 36 economies),
  `fin39` (4, utility-payment detail), `fin48`/`fin49` (12, digital-risk exposure, 8,037 respondents
  in 82 economies — a split-sample module, check the weights before registering), plus `fin32`/
  `fin33`/`dig_account`. `urbanicity` remains the only untouched country frame and is single-wave.
  **B17 is PAID this cycle (U23) and next falls due in three cycles.**

## Addendum (2026-08-20, the second B18 distillation cycle — no experiments)

**The cycle registered nothing.** Rule B18 fired on the **count** branch: ten experiments (U22, E49x,
E49, E50, E51x, E51, E52, U23, E53, E54) since the 2026-08-16 rewrite, against a corrections count of
**1 of 5**. This is the mirror of the first firing (corrections 7, count 7 of 10): v3 was stale by
being **behind**, not by being **wrong**. It was still a full rewrite, and it retired a claim v3 made
in its newest section. Output: **`PAPER_DRAFT_v4.md`**; v3 SUPERSEDED with its corrections block
closed and frozen at one item, executed; two new rules **B20** and **B21** in `program_findex.md`.

- **What the rewrite changed, and it is one section.** §8 (the cash side) is rebuilt in full from four
  experiments. v3's "both margins fall for a decade and then rebound" is **deleted**; the section now
  carries the four-module screen base rate (2 counter-moving margins from `fin31`, `fin34`, `fin`,
  `fin43`), E48b's **failed** per-window promotion (weighted 3/3, unweighted 1/3, reproducing E48a's
  split exactly), E52's audit rejecting both leverage and binary heterogeneity, and E53's attrition
  correction with the surviving minority V-cluster. §9 gains U22's connectivity axis and U23's
  four-stream last-mile gradient; §10 gains E54's rejection of the population-gradient defence and
  E52's ascent-depth symmetry; §13's items 2, 3 and 6 are **closed** by that evidence.
- **NEW RULE B20 — hold the denominator fixed.** Any path, long difference or Δ must be computed on a
  **balanced** economy set and must say so; an unbalanced one is not admissible as a primary. Reason:
  reporting sets are correlated across items within a module, so one large drop-out manufactures
  apparent co-movement — which is the evidence a co-occurrence claim rests on. Headline coverage
  (76–77 economies every wave) is why every prior cycle's habits were safe and the first narrow-item
  path claim was not.
- **NEW RULE B21 — ascent depth beside G6.** Wherever the lenses disagree, report both the fragility
  depth (large economies, the G6/B12 direction) and the ascent depth (small economies, the mirror).
  E52 recommended this as a habit one cycle ago; it is a rule now because §10 could not state its
  stability result honestly without it. **Neither lens is the stable one.**
- **ITEM 2.1b's answer is now load-bearing and the defence it closes should not be reopened.** E54's
  random-split null (`p_perm` 0.209) is recorded in B21's block: the weighted lens is not correctly
  detecting stronger association among large economies. Item **2.1c** (the 2021→24-only window mean of
  +0.240, 5 of 6 rails) survives as a lead with the window to be named in advance.
- **ITEM 8.1 IS THE PROJECT'S HIGHEST-PRIORITY OPEN ITEM**, promoted from "new, high priority" to the
  top of v4's extension agenda and named in v4 §12 as the largest known **unquantified** risk. Until
  the ledger-wide reporting-set sweep runs, nobody knows how many other Δ or path claims share E53's
  failure. Its registered form is unchanged: per column used in a Δ or path claim, the count and
  population share of economies reporting at *t* and not *t+1*, and the unbalanced-minus-balanced
  difference. It is cheap and mechanical and should be **the next cycle's slot-3 draw**.
- **Live items after this cycle.** Program 3: 3.1, 3.2, 3.5, 3.8 (`pan_grp`). Program 4: 4.3 (`fin25`
  emergency-fund sources); 4.5 blocked. Program 5: closed on the micro half (U22), country half
  unchanged. Program 7: country half **permanently blocked** (`con` re-checked 2026-08-19); micro half
  **open**. Items **7.10** (the `fin43c` anchor split — v4 §8.5 states the anchor question the
  registration must answer), **7.11** (the payer-set ordering in access absorption, 69% institutional
  vs ~30% self-directed, from a secondary that cleared by 0.6pp), **2.1c**, **8.1**, **3.10** closed by
  E51. Items **7.7** (closed, failed) and **7.8** (**RETIRED** — the premise was wrong; what replaces
  it is E53's minority V-cluster, which has no promotion route) are struck.
- **B2 note for the next cycle — re-derived, not inherited.** No coverage consumed (no outcome
  computed): country file **70/429 (16%)**, micro **51/192 (27%)**. Untouched country families:
  `con` (133, blocked), `fin13` (30, 2024 × 27 economies), `fin25` (14, mostly 2024-only), `fin14`
  (8, 2024 × 27) — **185 columns of which 133 are blocked and the rest fail the wave-coverage floor**,
  so the country side has **no eligible untouched module left** and B2's cell must come from the micro
  file or the frames. Untouched micro: **102 columns in 10 families** — `con` (52, blocked),
  `fin22` (9, borrowing sources), `fin13` (8), `fin24` (7, emergency funds), `fin48`/`fin49` (12,
  digital-risk exposure — a split-sample module, check the weights first), `fin14` (5), `fin25` (4),
  `fin39` (4, utility-payment detail), `dig_account` (1). `urbanicity` remains the only untouched
  country frame and is single-wave. **B17 was paid 2026-08-19 (U23) and next falls due in two
  cycles**; this skip carries no micro debt, unlike the 2026-08-16 firing.

## Addendum (2026-08-21, from the U24x/U24/E55 cycle)

- **ITEM 8.1 IS ANSWERED, and the answer is "one window, not the whole ledger".** E55's registered
  localization claim is **REJECTED at Branch 3** on its own bars — (b) 19 of 137 cells at ≥2pp =
  **13.9%** against a <10% bar, and (c) **8 keep-backing cells** against a bar of zero — but the
  shape of the failure is the usable result. Cells above 2pp by transition: 2011→14 **0/6**, 2014→17
  **2/33**, 2017→21 **1/43**, 2021→24 **16/55 (29.1%)**. Median |discrepancy| is **exactly 0.000pp**
  in the three earlier windows and 0.534pp in 2021→24; **78 of 137 cells (56.9%) are perfectly
  balanced**. The registered mechanism check fires at **38 of 40 (95.0%)**: the discrepancy's sign
  follows `sign(retained − dropped)` at *t*, so the bias is predictable from the drop, not random.
- **TWO NEW CORRECTIONS OWED in `PAPER_DRAFT_v4.md` (its corrections branch now reads 2 of 5).**
  `fin32_acc` — **E10's wage rail, a `keep-general`** — reads **−3.21pp** unbalanced and **+4.40pp**
  balanced over 2021→24 (discrepancy −7.61, the largest non-`_s` figure in the audit). The entire
  `fh` family — **E33's second welfare margin** — flips the same way (`fh1` −1.40 → +1.81, `fh2`
  −0.67 → +2.72, `fh1_fh2` −0.85 → +2.70). **E53 had touched neither.** The associations themselves
  are Δ→Δ and balanced by construction; what is wrong is any statement about the **aggregate
  direction** of these margins in 2021→24.
- **NEW ITEM 8.2 — the 2021→24 six-economy item block, now the best-specified open question on the
  country side.** Five or six economies holding **31.7–32.3%** of the *t* reporting population drop
  out of the narrow-item block between 2021 and 2024 while remaining in the wave, China alone at
  **26.4–27.2%**. E53 named them on four cash items; E55 shows the same block hitting `fin32_acc`,
  `fin31a`, `fin34a`, `fin30`, `fin32`, `fin31a_31b` and the three `fh` columns. The registered
  question is whether the affected columns share a **questionnaire module** or a **country-file
  release rule**, since a single cause would let every affected claim be corrected at once rather
  than one at a time.
- **NEW ITEM 8.3 — SAMPLE exposure is a second, separate risk and it is now measured.** E55's
  labelled diagnostic: E12 and E11 hold 76–77 economies and 97–100% of panel adult population in
  every window, but the three **mobile-money rails (E1, E13, E14) run on 54–59 economies and 67–71%
  of the population throughout** — a coverage property of `mobileaccount_t_d`, not attrition — and
  **E10's wage rail falls from 77 economies / 100% to 71 / 69% in exactly the 2021→24 window its keep
  is measured in**. Nothing in the ledger reports the population share behind an association. The
  registered form is a standing reporting requirement, not an experiment.
- **THE MICRO EMERGENCY-FUND MODULE IS OPEN and fully identified (U24x).** The 11 columns carry
  numeric codes; they were identified by matching per-economy weighted shares against the labelled
  country file, at **median |dev| 0.000pp and max 0.000pp on 98 economies**. `fin24` is the **main
  source** of emergency funds (savings / family-friends / working / borrowing / selling assets /
  other / not possible), `fin24a` the **difficulty** follow-up, and `fin24a ∈ {2,3}` over the `fin24`
  denominator **is** the harness's `resilience` headline `fin24aSD_ND`, exactly. **This method
  generalizes**: any numerically-coded micro module with a labelled country-file twin can be opened
  the same way, which is the first crack in the wall that blocks `con`. `con` itself stays blocked —
  its country twin is unlabelled too — but the technique should be tried on `fin13`/`fin14`/`fin22`
  before those are written off.
- **U24 KEEPS and Program 4's welfare margin now has an individual-level result.** Account holding
  absorbs **56.9%** of the education gradient in digital-payment use and **8.6%** of the gradient in
  emergency-fund resilience, on the same 98-economy sample; bootstrap intervals **[+38.4%, +72.8%]**
  and **[−3.1%, +21.1%]** do not overlap, and the resilience interval contains zero. Within-country,
  the account-conditional gap is positive in **64 of 64** qualifying economies (median +20.61pp).
  The ledger's access-absorption ruler is a **usage** instrument and does not reach welfare — which
  is the country stream's E2/E15/E26 resilience null seen from the individual side.
- **NEW ITEM 4.6 — the SOURCE composition of emergency funds, the cycle's clearest unregistered
  lead.** U24x's mapping (an exploratory pass, so nothing here is claimable) shows the pooled main
  source is **family/friends 37.5%**, working 16.8%, **savings only 16.3%**, selling assets 10.9%,
  borrowing 7.4%. The registered question is whether the *source* is education- or income-graded in
  the direction the balance-sheet story predicts — savings-side up the gradient, family/friends down
  — with the **sign named per source in advance** (B15), and whether account holding absorbs the
  savings-source gradient the way it absorbs usage. `fin24b` (the second source) supports the same
  design and reproduces `fin24ba`–`bd` exactly.
- **B2 note for the next cycle — re-derived, not inherited.** Country file **70/429 (16%)**: E55
  reused touched columns by construction (its audit set *is* the touched set) and bought its breadth
  in design. Micro **62/192 (32%)** after U24x's eleven. Reachable untouched micro: `con` (52,
  blocked), `fin22` (9, borrowing sources), `fin13` (8), `fin48`/`fin49` (12, digital-risk exposure —
  split-sample, check the weights, and try U24x's country-twin matching method first), `fin14` (5),
  `fin39` (4), `dig_account` (1). `urbanicity` remains the only untouched country frame and is
  single-wave. **B17 was paid this cycle (U24) and next falls due in three cycles.**
- **B18 state after this cycle.** Corrections branch **2 of 5** (both opened by E55); count branch
  **3 of 10** (U24x, U24, E55 since the 2026-08-20 rewrite). Neither fires next cycle unless the
  next cycle opens three more corrections.

## Addendum (2026-08-22, from the U25x/U25/E56 cycle)

- **THE MOBILE-MONEY USAGE MODULE IS OPEN, and it is two blocks (U25x).** 19 code-cells identified
  against labelled country twins, **18 at median |dev| of exactly 0.000pp** on 36 economies, using
  U24x's method — which has now opened a second module and should be treated as the standard opener.
  The structural find is that **`fin13` is asked only of mobile-money HOLDERS and `fin14` only of
  NON-holders**, disjoint subsamples with **zero overlap**, a fact the country file's column names do
  not carry. `fin13a`/`b`/`c` are four-level frequency partitions; `fin13d` and `fin14e` have no
  country twin and remain unidentified. Any future use of either block is conditional and must say so.
- **NEW ITEM 9.1 — the DENOMINATOR trap, the cycle's most transferable result (U25).** Aggregating a
  conditionally-asked micro block to the population denominator its country twin uses gives
  *penetration × conditional rate*, so a screen run on it measures **penetration**. U25's two
  counter-moving items (**−0.611/−0.760** and **−0.685/−0.744**, both G6-stable with bootstrap
  intervals excluding zero) collapse to **−0.073/−0.322** and **−0.245/−0.247** on their own
  denominator, while the complement factor alone reproduces the anchor at **−0.903/−0.938**. Nine of
  19 items restate `mobileaccount_t_d` at |r| ≥ 0.80 on the same denominator. **Registered form: a
  standing addition to the four-way screen** — run it on the block's own denominator and report the
  complement factor's own correlation beside any negative classification.
- **NEW ITEM 9.2 — the existential bar needs a family-wise correction, and it bites.** The four-way
  screen's keep condition is *at least one item in the module*, which is a multiplicity design. U25's
  sole conditional-denominator survivor (`fin14d`, −0.556/−0.396, G6 −0.515, CI [−0.759, −0.150])
  **fails BH at q = 0.10 over its own 19-test family — BH rejects 0 of 19**. The five modules screened
  to date (`fin31`, `fin34`, `fin`, `fin43`, `fin13`/`fin14`) have never carried one. **Registered
  form: BH over the module's own family is part of the screen, declared in the pre-registration.**
- **ITEM 8.2 ANSWERED in substance, registered bar FAILED (E56).** The 2021→24 dropout is **one
  six-economy release block** — Algeria, China, Iran, Mauritius, Russia, Ukraine, **31.4%** of
  developing-panel adult population, **all six present in the 2024 wave** — spanning **ten column
  families across the payments section**, not one questionnaire module. 55 of 78 non-trivially-
  dropping columns (**70.5%**) share it exactly against an 80% bar → **discard**. Among the **63
  usable** columns there are only **three distinct dropper sets** and the figure is **87.3%**.
- **NEW ITEM 8.4 — `_s` columns in audit denominators, opened by E56's own failure.** E56's verdict
  turns entirely on whether 13 documented-unusable `_s` columns belong in the denominator.
  `HARNESS_V2_NOTES` item 10 already records them as unusable and no claim rests on one, but E56 did
  not declare their exclusion in advance and therefore could not take its verdict from the cut. E55
  ran the same cut and its verdict did not turn on it. **Registered form: a standing declared rule
  excluding `_s` from audit denominators**, so the choice is never available to a cycle that has
  already seen the number.
- **BOTH E55 CORRECTIONS NOW HAVE REPLACEMENT NUMBERS (E56 secondary, rule B16).** `fin32_acc`
  **8.04 → 10.35 → 12.03 → 16.43**, monotone, largest step **+4.40** in the very window the unbalanced
  series calls a −3.21pp retreat; `fh1` **+1.81**, `fh2` **+2.72**, `fh1_fh2` **+2.70**. All four
  last-window deltas sign-flip. `PAPER_DRAFT_v4.md` is annotated; **execution is owed at the next
  distillation and the corrections branch stays at 2 of 5**.
- **B2 note for the next cycle.** Country file unchanged in columns touched by claims (E56 audits the
  touched set); micro **81/192 (42%)** after U25x's 19. Reachable untouched micro: `con` (52,
  blocked), `fin22` (9), `fin48`/`fin49` (12, digital-risk — try U24x's matching method), `fin39` (4),
  `dig_account` (1), plus `fin13d`/`fin14e` which have no country twin. `urbanicity` remains the only
  untouched country frame. **B17 paid again this cycle** (U25x/U25).
- **B3 IS AT ITS CAP.** E53 → E55 → E56 is three consecutive experiments in one lineage. **The next
  cycle may not extend it** — no further descendant of E53's reporting-set line.
- **B18 state after this cycle.** Corrections branch **2 of 5** (annotated, not executed); count
  branch **6 of 10** (U24x, U24, E55, U25x, U25, E56 since the 2026-08-20 rewrite). Neither fires
  next cycle; the count branch fires the cycle after next if that cycle runs three or more.
- **DEFERRED BY BUDGET, carried forward as the strongest open micro lead: item 4.6**, the
  education/income gradient in the *source* of emergency funds (`fin24`/`fin24b`), signs named per
  source in advance.

## Addendum (2026-08-23, from the U26x/U26/U27 cycle)

- **THE REACHABLE UNTOUCHED MICRO SURFACE IS EXHAUSTED (U26x).** `fin39` (4 columns) and
  `fin48`/`fin49` (12) are open; what remains untouched is `con` (52, still blocked) and `fin22`
  (thin, 1 of 9 used). **Neither of this cycle's modules has any country-file twin**, so the
  share-matching method that opened `fin24` and `fin13`/`fin14` at median |dev| 0.000pp **could not
  run**, and both maps are structural and **not M3-validated** — a materially weaker footing that
  must travel with any future use. Structural maps are in `HARNESS_V2_NOTES` item 12.
- **NEW ITEM 10.1 — `fin48`/`fin49` is the first module the loop must declare UNUSABLE at the
  country level, and the reason generalizes.** One 12-item battery, one identical 8,037-respondent
  sample, **median 50 respondents per economy and only 23 of 82 economies at n ≥ 100**. The
  registered eligibility rule (≥ 30 economies at n ≥ 100, fixed before the run) excluded it
  mechanically. **Registered form: make that eligibility rule a standing part of the four-way
  screen**, declared in advance, so a thin block is never screened and then explained away. The
  block remains available for **pooled individual-level** description, on a sample that must be
  described as **61.1% unbanked against 26.2% in the file** — never as representative.
- **ITEM 9.1 NEEDS REWORDING, and U26 is why.** U25 found a denominator that *manufactured*
  counter-movement; U26 finds one that *suppresses* a positive association (`fin39a` +0.284/+0.482
  on its own denominator, **+0.484/+0.600** on the population denominator, `mixed-lens` → `aligned`,
  complement factor **−0.273/−0.437**), while `fin39b` is nearly denominator-invariant. **The shift
  is item-specific in size and in direction.** The standing addition to the screen should read
  *report both denominators and the complement factor*, not *the own denominator is the primary*.
- **ITEM 4.6 IS ANSWERED and the registered claim is REJECTED (U27) — but the shape of the failure
  is the usable result.** The savings source of emergency funds is education-graded at **+8.17pp**
  [+6.36, +10.16] and the substitution runs against the **distress** cells — selling assets
  **−5.74**, "not possible" **−4.68** — **not** against family and friends, which is **flat**
  (38.7% vs 39.0%, gap **−0.35pp**, CI straddling zero). All four registered signs are correct; bar
  (ii) fails and under B15 correct signs do not rescue a magnitude bar. On the **income** axis the
  same four signs hold and family/friends reaches **−4.10** — the informal-transfer substitution is
  an income phenomenon and not an education one, which is the sharpest new fact in the cycle.
- **THE ACCESS-ABSORPTION RULER NOW HAS THREE MARGINS AND A CLEAN SPLIT.** On the identical
  98-economy sample: usage (`anydigpayment`) **56.9%**, welfare (`fin24aSD_ND`) **8.6%**,
  savings-*source* composition **5.1%** with CI **[−12.3%, +29.4%]** containing zero. Two welfare-side
  margins now sit an order of magnitude below the usage margin. **NEW ITEM 4.7: the ruler is worth a
  registered fourth and fifth margin** — the natural candidates are the `fin24a` difficulty scale's
  *very difficult* cell and a borrowing-side margin — before any distillation writes the two-sided
  reading into a draft.
- **A composition-wedge benchmark worth carrying.** U27's pooled savings gap is **+7.93pp** over the
  same 88 economies whose median is **+7.84pp** — a wedge of **+0.09pp**, against U23's +3.91pp
  (11%). This is the cleanest within-country/between-country agreement the ledger has produced and
  it is the number future pooled micro claims should be compared to.
- **B2 note for the next cycle.** Micro **94/192 (49%)** after U26x's sixteen; country file
  unchanged at **98/429 (23%)**. Untouched and reachable: `fin22` (9, thin — and it HAS a labelled
  country twin, so U24x's method works there), `dig_account` (1), `fin13d`/`fin14e` (no twin).
  `con` stays blocked at both levels. **`urbanicity` is the only untouched country frame** and is
  single-wave — with the micro surface exhausted, it is the next breadth cell by default.
  **B17 paid a third consecutive cycle** (U27).
- **B3.** U26x/U26 parent **none**; U27 parent **U24**, chain length 1. The E53 → E55 → E56 chain was
  **not** extended, as its cap required.
- **B18 state after this cycle. Corrections branch 2 of 5** (still annotated, not executed).
  **Count branch 9 of 10** (U24x, U24, E55, U25x, U25, E56, U26x, U26, U27 since the 2026-08-20
  rewrite). **The next cycle fires on the count branch the moment it registers anything**, so it
  should be planned as a distillation/rewrite cycle producing `PAPER_DRAFT_v5.md` and executing
  E55's two outstanding corrections with E56's replacement numbers.
- **DEFERRED BY BUDGET, carried forward:** the **all-windows promotion test of E22** (`keep-window`,
  the mobile-money~saving-surge co-movement outside Sub-Saharan Africa), which has no descendants and
  has never been tested outside 2021→24. Under B14 it must be an all-windows design over 2014→17 /
  2017→21 / 2021→24 with sign agreement required in every window (B8).

## Addendum (2026-08-24, from the E57x/E57/E58 cycle)

- **THE `fin22` BORROWING-SOURCES MODULE IS OPEN and it produced the cycle's keep (E57x/E57).** Six
  of eleven columns are screenable under the standing eligibility rule; `fin22f` (1 wave) and
  `fin22h` (2) fail it, and `fin22a_22a1_22g_d` (declared composite / registered headline) and
  `fin22h_s` (`_s`, 8–10 economies) were excluded **before** the run. Item meanings are **not**
  established — no questionnaire — but the harness's own headline definition fixes `fin22a` and
  `fin22g` as the **formal** sources, which is enough to place `fin22d` as non-formal.
- **NEW ITEM 11.1 — the counter-moving count is THREE and the standing description is retired.**
  `fin22d` at **−0.557 / −0.400** joins `fin31d` and `fin34c`. Both of those are payment-mode items
  and this one is **liability-side**, so "the counter-moving margins are payment modes" is no longer
  the right sentence and must be removed wherever the drafts say it. It is also the **first**
  counter-moving item in six screened modules to survive **BH over its own family** (agenda 9.2),
  which is the bar that retired U25's `fin14d`.
- **NEW ITEM 11.2 — `fin22d` is the best-conditioned cell the screen has produced, and it is worth a
  Δ design.** Fragility depth **14** (against `fin22b`'s 1 and E52's 2–5 on the `fin31d`/`fin34c`
  cells), ascent depth **0**, denominator-invariant (**−0.582 / −0.534** conditional), base factor
  only **−0.261 / −0.026**, and **M3-exact** against the micro file (median and max |dev| 0.000pp on
  98 economies). E57 is a **cross-sectional composition** claim by construction and E48 is the
  standing proof that cross-section and Δ come apart. The registered next move is an **all-windows
  Δ→Δ** (B14) of `d fin22d` against `d g20_any` over 2014→17 / 2017→21 / 2021→24, with **B20's
  balanced denominator declared in advance** — `fin22` is in E56's payments block risk zone and the
  2024 reporting set is 76 against 77 earlier.
- **NEW ITEM 11.3 — E22 is DISCARDED as a promotion and its intensity sentence is retired (E58).**
  E22 stays `keep-window`. Four of six cells pass on both lenses; **both failures are 2014→2017**,
  and the regional split shows the pooled null in that window is **not** two regional stories
  cancelling. Separately, E22's declared "mobile money is the more dominant rail inside SSA" reverses
  in 2017→2021 (**SSA +0.405 vs rest +0.675**), so it is a **window** property. `PAPER_DRAFT_v4.md`
  repeats the intensity reading and the **next distillation must fix it**.
- **NEW ITEM 11.4 — the E4 magnitude rule needs one clause.** It is a ratio `|r_droptop| / |r_full|`
  and explodes near zero: E58's `rest` 2014→17 cell "passes" E4 at **11.17** on an `r_full` of
  **+0.054**. Harmless there because the 0.30 bar rejects first, but the rule reads like a stability
  test and is only meaningful **conditional on the association clearing its threshold**. Registered
  form: add that clause at the next amendment pass.
- **A `neff` fact worth carrying (E58).** The SSA subsample has `neff` **9.4–9.5 on 25–26 economies**
  while rest-of-developing has **4.8–5.0 on 28–33** — the smaller subsample has the **larger**
  effective n. Regional splits are therefore not uniformly worse-conditioned than the pooled frame,
  and the pooled `pan_dev` figure of ~7 is an average over two very different weight structures.
- **B2 note for the next cycle.** Country file **107 of 429 (25%)** after E57x's nine; micro
  unchanged at 94/192 (49%). Untouched and reachable: micro `fin22` (8 of 9 — and E57's M3 result
  means U24x's method already works there), `dig_account` (1), `fin13d`/`fin14e` (no twin). `con`
  stays blocked at both levels. **`urbanicity` is still the only untouched country frame.**
- **B17.** Not due (paid in each of the three preceding cycles) and **not paid** this cycle; the
  reachable untouched micro surface is exhausted and both strong leads were country-level. **Owed by
  the first cycle after the rewrite.**
- **B18 state after this cycle. Corrections branch 2 of 5** (still annotated, not executed).
  **Count branch 12 of 10 — OVER THRESHOLD.** The next cycle **must** be a distillation/rewrite
  cycle producing `PAPER_DRAFT_v5.md`: it executes E55's two corrections with E56's replacement
  numbers, retires the payment-mode description (11.1) and E22's intensity sentence (11.3), and
  folds in U24, U27, E53–E58.

## Addendum (2026-08-25, the third B18 distillation cycle — no experiments)

- **B18 FIRED on the COUNT branch, 12 of 10** (U24x, U24, E55, U25x, U25, E56, U26x, U26, U27, E57x,
  E57, E58 since the 2026-08-20 rewrite), corrections branch at 2 of 5. Output: **`PAPER_DRAFT_v5.md`**;
  `PAPER_DRAFT_v4.md` marked SUPERSEDED with its corrections block **closed and frozen at two items,
  both EXECUTED**. `EXTENSIONS_DRAFT.md`'s status block re-pointed at v5 and its two E22 intensity
  passages explicitly retired. **The B18 counter resets here: count branch runs from 2026-08-25 at
  experiment count 95; corrections branch opens at 0 of 5.**
- **BOTH v4 CORRECTIONS EXECUTED.** (i) v5 §10 Result 7 and §12 item 3 replace "unquantified" with the
  E55/E56 numbers — 137 cells over 57 columns, three transitions clean at a median discrepancy of
  **exactly 0.000pp**, 2021→24 at **29.1%** of cells ≥2pp, cause a **six-economy release block**
  (Algeria, China, Iran, Mauritius, Russia, Ukraine, 31.4% of panel population, all six present in
  2024) spanning ten column families. (ii) v5 §2 Table 1 now prints the **balanced 71-economy** wage
  series **8.04 → 10.35 → 12.03 → 16.43** (monotone, largest step +4.40 in the window the unbalanced
  series called a −3.21pp retreat) and §7 prints the balanced 69-economy `fh` family, all three rising.
  **Agenda item 8.1 is closed and was v4's highest-priority open item.**
- **TWO STANDING SENTENCES RETIRED, as items 11.1 and 11.3 required.** "The counter-moving margins are
  payment-mode items" is gone — there are three, and `fin22d` is liability-side (v5 §8.1). "Mobile
  money is the more dominant saving rail inside SSA" is gone — the ordering reverses in 2017→21 (v5 §5,
  and the two `EXTENSIONS_DRAFT.md` passages).
- **NEW ITEM 12.1 — the promotion record is itself a finding and should be stated as one.** Before B8
  (2026-08-11) two multi-window designs promoted six bivariates (E28, E30) and E42 established the
  four-transition result. **Since B8, three promotions have been attempted and three have failed**
  (E43→E44, E48b→E50, E22→E58). v5 §12 item 8 states it. Any future cycle proposing a promotion should
  register against that base rate rather than against the pre-B8 record.
- **NEW ITEM 12.2 — the two oldest counter-moving margins have NOT been denominator-checked.** v5 §12
  item 4 records this honestly: only `fin22d` has been run on both denominators. `fin31d` and `fin34c`
  were screened before rule 9.1 existed and both plausibly describe a subsample. **Registered form: a
  denominator re-check on `fin31d` and `fin34c` with the complement factor reported, cheap and owed
  before either is used in another design.** This is the natural companion to item 11.2's Δ design.
- **PRIORITY ORDER coming out of the rewrite** (v5 §13, in its own numbering): (1) the all-windows
  Δ→Δ on `fin22d` with a balanced denominator declared in advance — item 11.2; (2) a fourth and fifth
  margin on the access-absorption ruler — item 4.7; (3) `urbanicity`, the last untouched country frame,
  single-wave; (4) the payer-set ordering; (5) the cash-margin anchor question; (6) the access-minus-
  usage monotonicity statistic; (7) the earlier forecasting holdout; (8) obtain the questionnaire.
- **B2 / B17 for the NEXT cycle.** No experiments ran, so nothing was paid. **B17's micro quota is OWED
  by the next cycle** (last paid U27, 2026-08-23; three cycles counting this one). B2's breadth cell is
  owed too, and with the reachable untouched micro surface exhausted (U26x) the default is
  **`urbanicity`** — the only untouched country frame — or the micro `fin22` block, where E57's M3-exact
  result means U24x's share-matching method already works.
- **B3.** No lineage extended (no experiments). The E53 → E55 → E56 chain is now two cycles cold.

## Addendum (2026-08-26, from the E59/U28x/U28 cycle)

- **B18 did NOT fire** — v5 opened both branches at zero the day before, so this was a normal cycle:
  **E59** (`discard`), **U28x** (exploratory, module opened), **U28** (`discard`). Two registered
  tests, both rejected, and in both cases the rejected direction is the informative half.
- **NEW ITEM 13.1 — E57's counter-moving margin is COMPOSITION ONLY, and the ledger now has three
  modules where cross-section and Δ come apart.** r(Δ`fin22d`, Δ`g20_any`) reads **+0.130 / −0.295 /
  +0.355** weighted across the three windows against a registered bar of −0.30, and the **only**
  interval excluding zero is 2021→24 at **+0.355** — the **opposite** sign. The 2014→2024 long
  difference is **+0.072**. E57 stands unchanged (registered in advance). **Anything the drafts say
  about a counter-moving margin must now say "across economies in one year", never "as digital
  payment advances".** v5 §8.1 should be checked against this wording at the next distillation.
- **NEW ITEM 13.2 — B20 returned a CLEAN result for the first time, prospectively.** The fixed
  76-economy set and the per-window pairwise set differ by **Δr_w ≤ 0.008** in every window; one
  economy drops (Russian Federation, 2.6%). Worth recording because every prior B20 result was a
  finding of damage, and a rule that only ever fires looks like a rule that is fitting noise.
- **NEW ITEM 13.3 — agenda item 12.2 is CLOSED, half discharged and half unidentifiable.** `fin34c`'s
  counter-moving classification is denominator-**robust and stronger** conditional on `fin32`
  (**−0.773 / −0.735** against **−0.552 / −0.486**), base factor **+0.411 / +0.599**, so it is not a
  penetration artifact. `fin31d`'s conditional twin is **NOT IDENTIFIED** — the only candidate base in
  the repo is the anchor itself. **That item cannot be denominator-checked without the questionnaire**,
  which moves "obtain the questionnaire" up the priority list from eighth.
- **NEW ITEM 13.4 — the ruler has a fourth margin and it reads AMPLIFICATION: usage 56.9% · welfare
  8.6% · liability −2.0%.** Account holding absorbs *nothing* of the education gradient in `fin22d`
  (conditional gap **−10.46pp** against unconditional **−10.26pp**). The reference margin computed on
  the **same** 98 economies reproduces U24's 56.9% **exactly**, so this is a property of the item and
  not of the frame. Agenda item 4.7 is **half paid**; a fifth margin is still open.
- **NEW ITEM 13.5 — the standalone registration U28 could not make, and it is the strongest lead the
  cycle produced.** `fin22d` carries the micro stream's **first negative education gradient**
  (**−10.26pp**, log-odds **−0.638**, economy-cluster boot [−12.35, −8.07]) against five standing
  positive ones, and `fin22f` mirrors it at −11.56pp. It could not be kept because it was one leg of a
  conjunctive test. **Registered form for a future cycle:** a standalone pre-registration of the
  negative education gradient on `fin22d` **and** `fin22f`, with the within-country leg at the U19/U20
  bar and the income axis beside education — noting in advance that U28's within-country share was
  **73.0%**, so a 75% bar is a genuine risk and the registration must set its bar without reference to
  that number being known.
- **NEW ITEM 13.6 — substitution is REJECTED as the mechanism, and two family items point the other
  way.** Accountholders use `fin22d` only **2.13pp** less than the unbanked (interval contains zero),
  and `fin22b`/`fin22e` are used **MORE** by accountholders (**+3.92 / +4.08pp**). Non-formal borrowing
  is a **resource** margin, not an **access** margin. Any future design reading a non-formal source as
  "what you do without an account" has to answer this first.
- **NEW ITEM 13.7 — an open data discrepancy, and it blocks a whole side of the module.** Micro
  `fin22a` sits on the **full** module base (102,954) yet diverges from its country twin at median
  **2.93pp** / max **30.17pp**, while every other full-base item is exact to **0.000pp**. No
  explanation exists in the repo. **Every micro claim on a FORMAL borrowing source is blocked until
  this is resolved**, and resolving it is cheap to attempt (compare against `fin22a_22a1_22g_d` and
  against the `fin22a_1` follow-up).
- **B2 note for the next cycle.** Country file **107 of 429 (25%)**, unchanged — E59 used only columns
  already opened. Micro **101 of 192 (53%)** after U28x's eight. Untouched and reachable: micro
  `dig_account` (1 column) and nothing else; `con` stays blocked at both levels. **`urbanicity`
  remains the only untouched country frame** and is now the default breadth cell for the next cycle,
  since the micro surface is genuinely exhausted.
- **B17.** **PAID** this cycle (U28x/U28). Next due by the cycle of 2026-08-29 at the latest.
- **B3.** **E57 now has two children (E59, U28) and the chain stands at two of three.** A third
  E57-descended experiment is permitted but would exhaust the cap; the next cycle should prefer to
  jump, and item 13.5 — which descends from U28, not E57 — is the natural way to do it.
- **B18 state after this cycle. Corrections branch 0 of 5** — no statement in v5 is known to be wrong;
  item 13.1 is a **wording tightening**, not a falsity, and is recorded as such rather than inflating
  the corrections count. **Count branch 3 of 10** (E59, U28x, U28). Does not fire next cycle.

## Addendum (2026-08-27, from the E60x/E60/U29 cycle)

- **B18 did NOT fire** (corrections 0 of 5, count 3 of 10). Normal cycle: **E60x** (exploratory),
  **E60** (`discard`), **U29** (`keep`). Slot 3 deliberately skipped and logged as a choice.
- **NEW ITEM 14.1 — the last country frame is open, and every one of the seven has now been used.**
  `urbanicity` carries **232 of 429** columns on both sides, **74** clearing a 50-economy floor, over
  **77** developing panel economies. It is **2024-only**, so it can never carry a Δ, a wave path or a
  long difference: it is a cross-section generator, and its value is that it converts a pooled gap
  into a **per-economy** gap. Breadth is now genuinely exhausted at the frame level; future B2 cells
  have to come from **thin** columns, not untouched ones.
- **NEW ITEM 14.2 — the word "blocked" on `con` was wrong and should be replaced.** Eighteen `con`
  columns clear the floor in this frame and `con1` reports for all 77 economies. The module is
  **coverage-reachable and semantically uninterpretable** — the blocker is the missing questionnaire,
  not missing data. Combined with item 13.3 (`fin31d`'s conditional twin is unidentifiable for the
  same reason), **obtaining the questionnaire is now the single highest-value non-analytic action
  available to this project**: it unlocks 133 country columns and 52 micro columns at once.
- **NEW ITEM 14.3 — rural disadvantage is MARGIN-SPECIFIC and the drafts must stop using it in the
  singular.** ACCESS~USAGE gaps correlate at **+0.934 / +0.940**, USAGE~WELFARE at **+0.693 /
  +0.368**, and ACCESS~WELFARE **fails both lenses** (+0.623 / **+0.277**, drop-top-5 **+0.064**, E4
  retention **0.10**; B21 fragility depth 2 = China+India, ascent depth 1 = Tanzania). An economy's
  rural **access** gap says almost nothing about its rural **resilience** gap.
- **NEW ITEM 14.4 — a near-universal within-country reversal with ZERO cross-economy signal, and it
  is a registered instance of a pattern the ledger keeps meeting.** The rural side is ahead on
  `fin22d` in **83.9%** of economies (median log-odds −0.329), yet the per-economy gap correlates
  **+0.045 / +0.026 / −0.256** (unweighted) with the access, usage and welfare gaps. Together with
  E57 (cross-section) vs E59 (Δ), the ledger now has **two independent demonstrations** that *where
  an item sits within a country* and *how economies differ on it* are separate objects. This deserves
  a named section in the next draft; it is the most transferable methodological result the loop has.
- **NEW ITEM 14.5 — the access-absorption ruler is now two-axis, and the ordering is identical on
  both.** `usage(educ) 56.9% · usage(income) 60.0% · welfare(educ) 8.6% · liability(educ) −2.0% ·
  liability(income) −8.9%`. Item 4.7 is **paid on both resource axes**; what remains open is a
  **fifth margin class**, not a third axis. The natural candidates are a *savings-depth* margin and a
  *payment-mode* margin, both of which exist in the micro file.
- **NEW ITEM 14.6 — U29's claim is about TWO ITEMS, not a category, and the registration proved it.**
  `fin22d` (family or friends) and `fin22f` (savings club) carry the negative income gradient;
  `fin22b` (**+0.71pp**) and `fin22e` (**+1.73pp**) run the other way, exactly as they did on U28's
  access leg (item 13.6). Any future design treating "non-formal borrowing" as one construct is
  refuted twice over. **Registered form for a future cycle:** what distinguishes the two pairs? The
  obvious split is *interpersonal network* vs *institutional-but-non-formal*, and it is testable on
  the country file's `fin22` block as a four-way orientation screen within the module.
- **NEW ITEM 14.7 — the income axis is the CLEANER within-country axis, which inverts a working
  assumption.** 92.8% of 97 economies on income against 73.0% of 89 on education for the same item.
  Every U19/U20/U22 statement in the drafts treats education as the ruler's primary axis because it
  was the largest in **pooled pp**. On **within-country consistency** income wins on this item. Worth
  re-checking on the standing usage margins before the next distillation — cheap, and it may reorder
  a sentence the drafts repeat.
- **B2 note for the next cycle.** Country **107 of 429 (25%)**, micro **101 of 192 (53%)**, both
  unchanged — E60 used only already-opened columns in a never-opened frame. **All seven country
  frames used.** Reachable untouched: micro `dig_account` (1 column) and nothing else; `con`
  reachable but uninterpretable. The next cycle's B2 cell should be a **thin** cell — the
  `education` / `age_cat` / `laborforce` `pan_grp` slices (4 / 3 / 3 mentions) or the **2011→2014**
  transition (27 mentions, the thinnest used) — since untouched cells no longer exist.
- **B17.** **PAID** this cycle (U29), a cycle early. Next due by 2026-08-30.
- **B3.** E57's chain stays at **two of three**; neither experiment today descends from it. U29's
  parent is U28 (chain length 1). E60 has no parent.
- **B18 state after this cycle. Corrections branch 0 of 5** — nothing in v5 is known to be wrong;
  item 14.3 is a **new** result, not a correction, and item 14.2 corrects a statement in this agenda
  and in `program_findex.md`'s B17 rationale, not in the draft. **Count branch 6 of 10** (E59, U28x,
  U28, E60x, E60, U29). Does not fire next cycle; fires the cycle after if four more experiments run.

## Addendum (2026-08-28, from the E61x/E61/U30 cycle)

- **B18 did NOT fire** (corrections **0 of 5**, count **6 of 10**). Normal cycle: **E61x**
  (exploratory), **E61** (`keep`), **U30** (`keep`). **Two keeps in one cycle for the first time
  since 2026-08-15**, and both were registered with their sign in advance.
- **NEW ITEM 15.1 — there are now FOUR counter-moving country-level margins, and for the first time
  one was PREDICTED before it was found.** `fin32_n33_34c` reads **−0.518 / −0.463** against
  `g20_any` (G6 −0.511, E4 retention **0.99**, boot [−0.723, −0.285], BH-rejected in a 13-test
  family, largest LOO **Brazil +0.100**). B15's registration named **mode `c`** in advance, by
  analogy with E47's `fin34c`, and mode `c` is what delivered. Seven modules have now been through
  the four-way screen and **three have produced a keep** (E47, E57, E61) — the screen's base rate is
  no longer 1 in 6.
- **NEW ITEM 15.2 — the nested denominator STRENGTHENS the orientation in both subpopulations, which
  is the test `fin31d` cannot be given.** On its own nested base, `fin32_n33_34c` goes
  **−0.518 → −0.776 / −0.463 → −0.735** and `fin32_33_34c` goes **−0.372 → −0.615 / −0.291 →
  −0.563**. Agenda 9.1's diagnostic has now returned *strengthening* on `fin34c` (item 13.3) and on
  both halves of the `fin32` mode-`c` pair, and *unidentifiable* only on `fin31d`. **The
  penetration-artifact reading of the counter-moving margins is close to closed**, and closing it
  fully needs only the questionnaire.
- **NEW ITEM 15.3 — orientation is subpopulation-invariant; LEVEL is not.** Four of five modes fall
  in the same four-way class in both wage-receiver subpopulations (the fifth differs at a class
  boundary of **0.009**), yet the **cross-subpopulation correlation of mode `c`'s levels is the
  lowest of the five at +0.148 / +0.256**, against +0.296 to +0.473 for the other four. Two disjoint
  subpopulations of the same economies agree on which way the mode points and barely agree on how
  much of it there is. **This is a third instance of item 14.4's pattern** — *where an item sits*
  and *how economies differ on it* are separate objects — now demonstrated within a single wave and
  a single module.
- **NEW ITEM 15.4 — the ruler is FIVE margin classes and the ordering has an outlier the drafts must
  carry.** `usage(educ) 56.9% · usage(income) 60.0% · saving(educ) 29.6% · saving(income) 8.5% ·
  welfare(educ) 8.6% · liability(educ) −2.0% · liability(income) −8.9%`. Item 4.7 is now **paid on a
  fifth margin class**. But the **saving/education** entry is the ruler's first knife-edge: its
  bootstrap interval is **[9.8%, 53.1%]** with only **49.6%** of draws below the 30% bar, against
  **[0.5%, 17.2%]** and 100% on income. **The claim rests on the income axis.**
- **NEW ITEM 15.5 — the ruler needs an interval on EVERY entry, retrospectively.** U30 is the first
  experiment to bootstrap the absorption *ratio* rather than the gaps that compose it, and the first
  number it produced was a warning. **Registered form for a future cycle: recompute the economy-cluster
  interval on all seven ruler entries and print the ruler as intervals, not points.** Cheap — the
  code is in `micro_experiment.py`'s addendum — and it bears on every sentence three drafts have
  written about the ruler.
- **NEW ITEM 15.6 — the liability HEADLINE is flat while its sources are steeply graded in opposite
  directions.** `borrowed` carries **−2.19pp** (education) and **+1.17pp** (income) against
  **+14.83 / +20.00** for `saved` on the same 102,954 respondents, while U28/U29 showed `fin22d` and
  `fin22f` negative and `fin22b`/`fin22e` positive. **Headline liability margins are cancellation
  artifacts as inequality instruments**, and the drafts should say so wherever they use one.
- **NEW ITEM 15.7 — `saved` is graded inside essentially every economy in the file.** 88 of 89
  M2-qualifying economies on education (**98.9%**, median **+21.00pp**) and 95 of 97 on income
  (**97.9%**, median **+20.14pp**) — the strongest within-country consistency in the micro stream,
  above U19's 63/64 and U20's 74/83. Note this **inverts item 14.7's ordering on this item**:
  education edges income here, where on `fin22d` income won 92.8% to 73.0%. **The ordering is
  item-specific, not axis-specific**, and item 14.7's proposed re-check should be re-registered in
  that form.
- **B2 note for the next cycle.** Country **114 of 429 (27%)** after E61's screen family; micro **94 of
  192 (49%)** — `saved` was already inside coverage.py's matcher, so the micro count is unchanged. All seven country frames used; no untouched module remains. Next B2
  cells, in order of thinness: **`fin25`** emergency-fund detail (2 of 14, two waves, 76–77
  economies), **`fing2p`** government-to-person payments (2 of 11, three waves, 71–77), **`fin17`**
  saving modes (4 of 12, 2024 only), **`fin11`** barriers (5 of 17, 2024 only, 47 economies), and the
  thin `pan_grp` slices (`education` 4 mentions, `age_cat` 3, `laborforce` 3). `con` remains
  reachable and uninterpretable (item 14.2).
- **B17.** **PAID** this cycle (U30), a second consecutive cycle. Next due by 2026-08-31.
- **B3.** E57's chain stays **cold at 2 of 3** — neither of today's experiments descends from it.
  E61 has no parent; U30's parent is U24 (chain length 1).
- **B18 state after this cycle. Corrections branch 0 of 5** — nothing in `PAPER_DRAFT_v5.md` is known
  to be wrong. **Count branch 9 of 10** (E59, U28x, U28, E60x, E60, U29, E61x, E61, U30). **It fires
  on the next cycle**: the cycle of 2026-08-29 is a distillation/rewrite cycle producing
  `PAPER_DRAFT_v6.md` and registers no new experiments. That draft owes items 13.1 (the wording
  restriction), 14.1–14.7, and 15.1–15.7.

## Addendum (2026-08-29, the fourth B18 distillation cycle — no experiments)

- **B18 FIRED on the count branch** (corrections **0 of 5**, count **9 of 10** by the letter and
  pre-committed by the 2026-08-28 wrap-up). No experiments registered. Output: **`PAPER_DRAFT_v6.md`**;
  v5 marked SUPERSEDED with its corrections block **closed and frozen at ZERO items** — the first
  draft in the series to retire with nothing known wrong in it.
- **PROTOCOL CHANGE — B18.1.** The count branch now fires at **one short of the threshold** (nine of
  ten), stated equivalently as: *a cycle may not register experiments if doing so would carry the
  count past the threshold*. This resolves the one-experiment disagreement between the literal rule
  and the previous cycle's dated pre-commitment, in the conservative direction, and records the
  precedent: where a dated pre-commitment and a literal threshold disagree and the pre-commitment is
  the more conservative action, honour it and amend the rule in the same cycle.
- **PROTOCOL CHANGE — B22.** Every pre-registration must state whether its primary measures
  **within-country position** or **cross-economy variation**, and may not word one as the other. Four
  demonstrations that the two objects come apart (E57/E59, E60, E61, E48a) are recorded in
  `program_findex.md`. This is v6 §10, the draft's one new named section.
- **ITEMS DISCHARGED INTO v6.** All fifteen owed items are executed: 13.1 (v6 §2 rule 7 + §8.4 —
  generalised from a wording note into a numbered rule), 14.1 (§10.1), 14.2 (§13 item 10 — "blocked"
  replaced by "coverage-reachable and semantically uninterpretable" throughout), 14.3 (§10.1),
  14.4 (§10, the new named section), 14.5 + 15.4 (§9.1 Table 4), 14.6 (§9.1), 14.7 + 15.7 (§9.2),
  15.1 (§8.2), 15.2 (§8.2, §8.3), 15.3 (§8.2, §10.2), 15.5 (§9.1 + §14 item 1), 15.6 (§9.1).
- **NEW ITEM 16.1 — the ruler's two liability entries still have no interval, and that is now the
  project's highest-priority cheap job.** Six of the eight entries carry an economy-cluster bootstrap;
  the two `fin22d` rows do not. The one time an interval was computed on an absorption *ratio* it
  turned a 0.4pp pass into a **49.6% coin flip** (U30's saving/education entry, [9.8%, 53.1%]).
  Printing the ruler as eight point estimates is exactly the practice that produced that surprise.
- **NEW ITEM 16.2 — the subpopulation-invariance design should be run a second time, and there is one
  eligible module.** E61's test — same items, two disjoint populations, same economies, one wave — is
  the cleanest instrument the project has for separating an item's orientation from its level. Its
  eligibility condition is a module whose respondents split into disjoint blocks over a common base.
  **`fin13`/`fin14` satisfies it exactly** (U25x established the zero-overlap block structure) and has
  never been asked this question.
- **NEW ITEM 16.3 — the base rate of the four-way screen should be tracked as a running statistic, not
  re-derived each cycle.** It has moved 1-in-2 → 1-in-6 → 3-in-7 → 4-in-8 across the eight module
  passes, and each cycle's write-up has quoted whichever version was current. `make_index.py` is a
  loop-owned tool and could carry it.
- **B2 note for the next cycle, and a change in what B2 means.** Country **114 of 429 (27%)**, micro
  **94 of 192 (49%)**, all four transitions and **all seven frames used**. **No untouched,
  interpretable cell remains**, so from this cycle B2 is satisfied by a **thin** cell and the
  pre-registration must name the thinness statistic it used (see the documentation obligation in
  `program_findex.md`). Thinnest remaining, in order: **`fin25`** emergency-fund detail (2 of 14),
  **`fing2p`** government-to-person payments (2 of 11), **`fin17`** saving modes (4 of 12),
  **`fin11`** barriers (5 of 17, 47 economies), the **2011→2014** transition (27 ledger mentions), and
  the thin `pan_grp` slices (`education` 4 mentions, `age_cat` 3, `laborforce` 3).
- **B17.** Paid in each of the last two cycles (U29, U30). **Next due by 2026-08-31.** A distillation
  cycle does not consume the quota.
- **B3.** No lineage this cycle — no experiments were registered. E57's chain stays **cold at 2 of 3**.
- **B18 state after this cycle. Corrections branch 0 of 5** against `PAPER_DRAFT_v6.md`; **count branch
  0 of 10**, reset at ledger experiment count **104**. Under B18.1 it next fires at **nine**
  experiments.

## Addendum (2026-08-30, from the E62x/E62/U31 cycle)

- **B18 did NOT fire** (corrections **0 of 5** against `PAPER_DRAFT_v6.md`, count **0 of 10**; under
  B18.1 it next fires at nine). Normal cycle: **E62x** (exploratory), **E62** (`discard`), **U31**
  (`keep`). Ledger now **107 rows, 45 keeps**.
- **NEW ITEM 17.1 — the counter-moving cash pattern is a PRIVATE-PAYER property.** `fing2p_cash`
  reads **−0.200 / −0.154** against `g20_any`: right sign, wrong magnitude, `independent`, and under
  B15 that is not partial confirmation. Four private-payer screens (`fin31`, `fin34`, `fin32` twice)
  produced three counter-moving margins; the **first government-payer screen produces none**. The
  drafts' §8 should say *whose* payment the pattern is about — it has never been stated, because
  until today every screened payer was private.
- **NEW ITEM 17.2 — the nested-denominator diagnostic returns STRENGTHENING for a fourth time, and
  for the first time the diluting base CO-MOVES with the anchor.** On its own receipt base
  `fing2p_cash` goes **−0.200 → −0.408 / −0.154 → −0.481** against `g20_any` and **−0.321 → −0.665 /
  −0.164 → −0.554** against `account_t_d`, while the base factor `fing2p` is itself **+0.429 / +0.510**
  with the anchor. That is a named mechanism for the dilution, not just an observation of it, and it
  is the sharpest lead the cycle produced. **Registered form for a future cycle:** the conditional
  (own-base) screen registered as the PRIMARY on a module whose base co-moves with the anchor, with
  the all-adult screen as the diagnostic — the reverse of the current standard order. It cannot be
  promoted out of E62 after the fact (B14/B15).
- **NEW ITEM 17.3 — the amplification reading of the ruler's liability rows is WITHDRAWN.** Both
  `fin22d` intervals straddle zero: **[−16.0, +11.5]** (education) and **[−25.0, +5.1]** (income).
  The ordering claim survives — liability sits far below the usage block, which is what U31's leg 3
  tests and passes — the **sign claim does not**. Every sentence in the drafts and in this agenda
  reading "holding an account makes the gradient slightly larger" must become "**no detectable
  absorption**". This is a **CORRECTION OWED against `PAPER_DRAFT_v6.md`** (§9.1, Table 4 note) — the
  first item in v6's block.
- **NEW ITEM 17.4 — one cell in the ten-entry grid does carry an amplification reading, and it is
  new.** `welfare-B(income)` — using savings as the emergency-fund source — absorbs **−11.2%**,
  interval **[−19.7, −3.5]**, excluding zero. Among accountholders the income gradient in
  self-funded emergency coverage is **larger** (+10.40 → +11.57pp). Worth a registered follow-up on
  what distinguishes this cell from the other nine.
- **NEW ITEM 17.5 — the ruler is now a ten-entry grid with an interval on every entry, and it is
  square.** Items 16.1 and 15.5 are **discharged**. The two welfare-income entries are new
  (`welfare-A` **+3.5%** [−1.8, +8.3]; `welfare-B` as above), so the welfare class is no longer
  education-only and the ordering is confirmed identical on both axes. `saving(education)` remains the
  single knife-edge (**50.6%** of draws below the bar, reproducing U30's 49.6%).
- **NEW ITEM 17.6 — 2,000 draws is enough, and the ruler is reproducible.** All six standing
  intervals reproduce under a new seed and a re-derived implementation (worst endpoint **1.6pp**) and
  **all eight standing point estimates reproduce to the printed decimal**. The project has not
  previously demonstrated this for any bootstrap it reports.
- **A methodological note the cycle owes itself.** U31's first run **failed M3 at 7.92pp** because it
  used U27's `fin24 ∈ {1..7}` base for U24's difficulty item; the M3-exact base is `fin24`
  non-missing. Two experiments in the same module family had used two different bases and nothing in
  the protocol caught it until a gate did. **Candidate rule for the next distillation:** where two
  experiments reuse an item, the later one must state which earlier base it inherits and verify the
  inherited gate, not merely cite it.
- **B2 note for the next cycle.** Country **119 of 429 (28%)** after E62x consumed five `fing2p`
  columns; micro unchanged at **94 of 192 (49%)**. All four transitions and all seven frames used.
  Thinnest remaining, in order: **`fin25`** emergency-fund detail (2 of 14, two waves only — no wave
  path is available in it, which is why this cycle passed it over), **`fin17`** saving modes (4 of 12,
  2024 only), **`fin11`** barriers (5 of 17, 2024 only, 47 economies), **`fing2p`** itself now at 7 of
  11 (the four unusable `_s` variants are the remainder), the **2011→2014** transition (27 mentions),
  and the thin `pan_grp` slices (`education` 4, `age_cat` 3, `laborforce` 3).
- **B17.** **PAID** by U31, a third consecutive cycle. Next due by 2026-09-02.
- **B3.** E62x/E62 parent **none**. U31 parent **U24**, bringing that chain to **3** (U27, U30, U31),
  non-consecutive. **The next micro experiment must jump off the ruler** — the ruler is also now
  complete, so there is nothing left to add to it.
- **B18 state after this cycle. Corrections branch 1 of 5** — item 17.3 opens v6's block. **Count
  branch 3 of 10** (E62x, E62, U31), reset at experiment count 104. Under B18.1 it next fires at
  nine.

## Addendum (2026-08-31, from the E63x/E63/E64 cycle)

- **B18 did NOT fire** (corrections **1 of 5** against `PAPER_DRAFT_v6.md`, count **3 of 10**; under
  B18.1 it fires at nine). Normal cycle: **E63x** (exploratory, B2's thin cell), **E63**
  (`discard-weighted`), **E64** (`discard`). Ledger now **110 rows, 45 keeps**. **Two discards and no
  keep** — the first such cycle since 2026-08-27, and both discards are informative.
- **NEW ITEM 18.1 — the counter-moving pattern is a TRANSACTION-AND-LIABILITY property; it does not
  reach the asset side.** `fin17c`, the `fin17` module's semi-formal saving mode and the exact
  structural analogue of `fin34c` / `fin22d` / `fin32_n33_34c`, reads **-0.445 / -0.112** conditional
  on its own base and **+0.035 / +0.185** on the all-adult denominator. Ten module screens, three
  keeps, and now a **named boundary**: the three standing margins are *payment modes* and a
  *borrowing source*, and the saving-mode analogue does not join them. §8 of the drafts should state
  the boundary alongside item 17.1's payer boundary — the pattern now has two edges, **whose**
  payment (private, not government) and **which side of the balance sheet** (transactions and
  liabilities, not assets).
- **NEW ITEM 18.2 — item 17.2's inversion RAN, its eligibility gate passed, and the design is
  validated even though the item failed.** `r(save_any_t_d, g20_any)` is **+0.561 / +0.607**, so the
  conditional screen was the primary as registered. Conditioning moved `fin17c`'s **weighted** reading
  by **-0.480** — the largest denominator effect the nested-denominator diagnostic has produced in
  five outings — and its **unweighted** reading by only **-0.297**. **The dilution mechanism is real
  and it is NOT lens-neutral**, which is a sharper statement than the four earlier no-bar
  strengthening results could make. **Registered form for a future cycle:** run the inversion on a
  module where the standing keep already exists (`fin34` or `fin22`) and ask whether conditioning
  *widens the lens gap there too*. If it does, the ledger has found a general property of the
  denominator rather than a property of `fin17c`.
- **NEW ITEM 18.3 — the counter-moving margins are DATED, and the drafts must date them.** E64's
  all-waves promotion test returns **0 of 3**: `fin34c` 2 of 4 waves, `fin32_n33_34c` 2 of 4,
  `fin22d` 1 of 4, control `fin31d` 1 of 4 and failed as registered. Every §8 sentence asserting a
  counter-moving margin is a claim about the **2024 cross-section** and must say so. The failing
  waves are recorded as **tested and failed**. This is the cross-sectional analogue of B4's
  replication requirement and the ledger should treat a 2024-only cross-sectional `keep` the way it
  treats a `keep-window`.
- **NEW ITEM 18.4 — the sharpest unregistered result the loop has produced, and it must be registered
  before it may be claimed.** On the **unweighted** lens all four E64 items' correlations with
  `g20_any` decline **monotonically across four cross-sections — 12 of 12 consecutive comparisons** —
  with the negative control starting at **+0.284** and ending at **-0.358**. On the **weighted** lens
  the count is **8 of 12** and only the control is monotone. **The orderly pattern is an
  unweighted-lens property, which inverts the ledger's usual asymmetry.** B14/B15 forbid promoting it
  out of E64. **Registered form:** the ordering of an item's cross-sectional r across waves, with a
  permutation null over wave labels (24 orderings per item), on a family chosen in advance and wider
  than E64's four, both lenses reported separately. This is a claim about how the **cross-economy**
  relationship differs by year (B22) and must never be worded as a within-country trend.
- **NEW ITEM 18.5 — the counter-moving family's ANCHOR DEPENDENCE, confirmed on a third item and
  extended to `fin34c`.** v6 §8.8 already raises the anchor question and already carries
  `fin32_n33_34c` at **+0.083 / -0.383** against `account_t_d`; E64 reproduces that cell exactly and
  adds `fin34c` at **+0.024 / -0.416**, with largest single leave-one-out **India at -0.631 and
  -0.597** respectively. **One economy moves the weighted 2024 correlation by six tenths.** What is
  new is not the question but its scope: the weighted sign inverts on **two** of the three standing
  keeps under anchor substitution, so the B12 named-leave-one-out obligation should be read as
  covering **anchor substitution** as well as economy removal, and §8.8 should be promoted from a
  lead to a stated property of the family.
- **NEW ITEM 18.6 — a CORRECTION OWED against `PAPER_DRAFT_v6.md` §8.1, found by accident, and rule
  B20 reaching a second column family.** v6 §8.1 quotes `fin34c`'s per-wave screen as
  **+0.028/-0.122 -> -0.419/-0.323 -> -0.690/-0.367 -> -0.552/-0.486** and concludes the relationship
  "starts orthogonal and is counter-moving by 2017". That series is computed on **whoever reports in
  each wave**. On the **B20 fixed 71-economy set** it is **-0.319/-0.171 -> -0.188/-0.301 ->
  -0.303/-0.373 -> -0.552/-0.486**: 2014 is already counter-moving on the weighted lens and **2017 is
  the weakest wave**, so the sentence does not survive. `fin22d`'s 2021 cell goes **-0.531 -> -0.265**
  and `fin32_n33_34c`'s **-0.726 -> -0.304**, both roughly halved, and the economies responsible are
  the **same six-economy release block** B20 and E53 identified in the payments section. E64's verdict
  is unchanged either way (no item clears all four waves on either set), but the quoted series is
  wrong and this is **item 2 in v6's corrections block**. B20's rationale said the ledger-wide size of
  this risk was unknown until a sweep ran; a second family has now been hit by accident, exactly as
  the first was. **Agenda item 8.1's sweep is overdue.**
- **B2 note for the next cycle.** Country **123 of 429 (29%)** after E63x consumed four `fin17`
  columns; micro unchanged at **94 of 192 (49%)**. All four transitions and all seven frames used.
  Thinnest remaining, in order: **`fin25`** emergency-fund detail (2 of 14, two waves only — passed
  over twice now for want of a wave path), **`fin11`** barriers (5 of 17, 2024-only at 47 economies,
  below the screen's economy floor), **`fin14`**/**`fin13`** mobile-money usage (3 of 8 and 5 of 30,
  27 economies — below the floor at country level but usable in micro, see item 16.2), the
  **2011->2014** transition (27 ledger mentions), and the thin `pan_grp` slices (`education` 4,
  `age_cat` 3, `laborforce` 3). **Note the country-side thin cells are nearly exhausted for the
  screen design specifically** — what remains fails either the wave-path requirement or the economy
  floor — so the next cycle should expect to take a thin **frame** rather than a thin **module**.
- **B17.** **NOT PAID** this cycle and it was **not due** (paid U29/U30/U31, next due 2026-09-02).
  Recorded as a deliberate choice: both country-side jobs were registered forms already written into
  this agenda, and B3 requires the next micro experiment to jump off the ruler, which needs a fresh
  subject. **Due next cycle** — agenda item **16.2** (the E61 subpopulation-invariance design on
  `fin13`/`fin14`) is the standing candidate and satisfies the jump.
- **B3.** E63x/E63 subject parent **none**; *design* parent E62 (chain 1). E64 parent E47/E57/E61
  (chain 1 on each). E57's chain is now at **3 of 3** counting E64 and must jump.
- **B18 state after this cycle. Corrections branch 2 of 5** — item 17.3 stays open and **item 18.6
  opens the second** (v6 §8.1's `fin34c` per-wave series is computed on an unbalanced economy set,
  and the sentence built on it does not survive B20). Items 18.3 and 18.5 are **restrictions on how
  existing claims may be worded** rather than corrections: v6 §14 item 3 already states that all four
  margins are 2024 cross-sections, and §8.8 already names the anchor question.
  **Count branch 6 of 10** (E62x, E62, U31, E63x, E63, E64), reset at experiment count 104. Under
  B18.1 it fires at nine, i.e. **the cycle after next** if three or more experiments run next cycle.

## Addendum (2026-09-01, from the E65/E66/U32 cycle)

- **B18 did NOT fire** (corrections **2 of 5** against `PAPER_DRAFT_v6.md`, count **6 of 10**; under
  B18.1 it fires at nine). Normal cycle: **E65** (`discard`), **E66** (`discard`, the B2 cell),
  **U32** (`discard`, pays B17). Ledger now **113 rows, 45 keeps**. **Three discards and no keep** —
  the second such cycle in the ledger's history and the first with three.
- **NEW ITEM 19.1 — the six `keep-general` rails were promoted under a standard the ledger has since
  replaced, and the weak window is 2014→17. This is the project's highest-priority open item.**
  E66's registered no-bar reference row applied today's strict bar — `r_w ≥ +0.30` **AND** `r_u ≥
  +0.30` in **every** window, on balanced pairwise sets — to the six E28/E30 rails on
  `group=="all"`, and **only E14 (`Δmobileaccount ~ Δg20_any`) clears all three windows**. E1 reads
  **−0.041 / +0.145** in 2014→17, E12 **−0.272 / +0.283**, E11 **−0.195 / +0.365**, E13 **−0.393 /
  +0.143** and fails 2021→24 unweighted as well (**+0.435 / +0.188**). **This is not a demotion and
  E66 did not register one.** The bar is stricter than the one E28/E30 used — **B9/B11** (the
  mandatory unweighted twin) and **B8** (sign agreement on every tested window) both postdate them —
  and the sets differ. **Registered form for the distillation cycle or the one after it:** a
  ledger-wide re-audit of the six rails at the *current* standard, registered in advance, with the
  status vocabulary's own rules deciding each outcome (`keep-general` / `keep-general-unweighted` /
  `keep-weighted` / demotion), and with the 2014→17 window's role stated explicitly. Six
  `keep-general` rows are the spine of §5–§7 of every draft; the drafts should not restate them until
  this runs.
- **NEW ITEM 19.2 — E64's 12-of-12 is dead, and the peek rule killed it in one cycle.** Item 18.4's
  registered form returns mean Spearman **−0.061 / −0.217** (`p_perm` 0.320 / 0.036) on a 23-item
  rule-chosen family against a **−0.50** bar, with **0 of 23 monotone on both lenses**. The four
  peeked E64 items return **−0.650 / −0.950** and **3 of 4** monotone. Item 18.4 is **DISCHARGED**
  and no draft may carry the 12-of-12 as anything but an illustration of selection. The small
  unweighted tilt that survives (−0.217, `p_perm` 0.036) is **detectable and a fifth of the
  registered size**, is anchor-fragile (it vanishes against `account_t_d`), and no claim rests on it.
- **NEW ITEM 19.3 — a single-window cell may not be counted toward an all-windows verdict, and the
  pass count must be printed with its tested-window count.** E66's raw headline was **9 of 18
  invariant**; every one of the nine was a **single tested window**. Without the per-cell
  tested-window bookkeeping the registration happened to require, the natural write-up is "half the
  rails are subpopulation-invariant", which the data does not support at all. **Candidate rule for
  the distillation cycle (B23):** any design whose verdict aggregates cells must report, beside every
  pass count, the number of cells that were testable in more than one window, and may not describe as
  "all-windows" a cell that had one. This is B14's principle applied to *aggregation* rather than to
  a single primary.
- **NEW ITEM 19.4 — the `fin22a` defect is UNEXPLAINED after five declared candidates, it is DIFFUSE
  rather than blocked, and the cause is on the country-file side.** Best of eight candidate × twin
  combinations: median **2.775pp**, max **29.903pp**, against bars of 0.10 / 1.00 — an improvement of
  **0.157pp** on the baseline. **67 of 98 economies** are outside tolerance. The `fin22a_1` follow-up
  does **not** partition the divergence (31 follow-up economies agree; 21 non-follow-up economies
  diverge), so the B20/E53 "release block" explanation that has fitted every previous defect does
  **not** fit this one. The four sibling full-base items are exact at **0.000pp median and max**, so
  the loop's own construction is exonerated. **The block on micro formal-borrowing claims stands and
  should now be described the way `con` is: blocked by a missing questionnaire, not by missing data.**
  Item 16.4's formal-borrowing line stays closed.
- **NEW ITEM 19.5 — the pp trap fires a FOURTH time, now inside a subgroup cell.** E11 among adults
  with primary education or less, 2021→24: **+0.519 / +0.270** on percentage points, **−0.385 /
  −0.602** on the log-odds twin — a **sign reversal**, not a magnitude difference. B13 says the pp
  version is the artifact where the two disagree. The three earlier instances (E21, E43's secondary,
  E44's P2) were all *gap* designs; this one is a plain Δ→Δ correlation inside a subgroup whose levels
  are low, which is a **new shape for the same trap** and should be stated as such: B13's requirement
  applies to any comparison whose subgroup levels sit far from 50%, not only to between-group ones.
- **NEW ITEM 19.6 — `neff` in the thin `pan_grp` slices is 3.5 to 5.6, roughly half the `pan_dev`
  figure.** Nominal n runs 30–55 in the subgroup cells and the Kish effective n runs **3.5–5.6**
  against `pan_dev`'s customary **7.2**. Splitting an economy's adults into two subgroups does not
  split its population weight evenly, so the weighted subgroup correlation is decided by even fewer
  economies than the whole-population one. **Any future `pan_grp` work must print this**, and B10's
  no-significance-language rule bites harder here than anywhere else in the ledger.
- **B2 note for the next cycle.** Country **123 of 429 (29%)** — E65 and E66 used only columns the
  ledger already had; micro unchanged at **96 of 192 (50%)**. The three thin `pan_grp` slices are now
  **used** (`education`, `age_cat`, `laborforce` each +1 experiment). Thinnest remaining: **`fin25`**
  emergency-fund detail (2 of 14, two waves only — passed over three times now for want of a wave
  path), **`fin11`** barriers (5 of 17, 2024-only at 47 economies, below the screen's floor),
  **`fin14`**/**`fin13`** (3 of 8 and 5 of 30, 27 economies at country level), the **2011→2014**
  transition (27 ledger mentions), and `fing2p` at 7 of 11. **The country-side thin cells are now
  exhausted for the screen design**; the next non-rewrite cycle should expect to take either the
  2011→2014 transition or a micro cell.
- **B17.** **PAID by U32.** Next due 2026-09-04 (three cycles), noting that the next cycle is a
  rewrite cycle and registers no experiments.
- **B3.** E65 parent **E64** (chain 1). E66 parent **E28 / E30** (chain 1 on each). U32 parent
  **U28x** (chain 1). **E57's chain stayed closed** — `fin22d` appeared today only inside E65's peeked
  diagnostic set and was the subject of no primary.
- **B18 state after this cycle. Corrections branch 2 of 5** — items 17.3 and 18.6 stay open; today's
  three discards opened **no new correction**, because none of them contradicts a statement v6 makes.
  Item 19.1 is deliberately **not** logged as a correction: v6's §5–§7 state the rails at the standard
  they were promoted under, which is not the same as stating something false. **Count branch 9 of 10**
  (E62x, E62, U31, E63x, E63, E64, E65, E66, U32), reset at experiment count 104. **Under B18.1 this
  fires: the NEXT CYCLE IS A B18 DISTILLATION/REWRITE CYCLE and registers no new experiments.** Its
  first job should be item **19.1**, because the rewrite would otherwise restate six rails whose
  status is under a registered question.

## Addendum (2026-09-02, the fourth B18 distillation cycle — no experiments)

- **B18 FIRED on the count branch at 9 of 10**, under **B18.1** and for the first time without any
  adjudication needed: the rule and the previous cycle's dated pre-commitment agreed. Corrections stood
  at **2 of 5**, both discharged. Output **`PAPER_DRAFT_v7.md`** (1,906 lines against v6's 1,585);
  v6 marked SUPERSEDED, corrections block closed and frozen at two items. Ledger unchanged at **113
  rows, 45 keeps**. The B18 counter resets at experiment count **113**.
- **Items DISCHARGED by v7:** 17.3–17.5 (the ruler as a ten-entry grid with an interval on every entry
  and the amplification reading withdrawn — v7 §9.1), 18.4 (dead, discharged by E65 — carried in v7
  §11 Result 8 as an illustration of selection, which is the only use the item permits), 18.6 (the
  balanced `fin34c` series — v7 §8.1 prints both series side by side and deletes the sentence), 19.2
  (same), 19.3 (adopted as rule **B23**, and stated in v7 §11 Result 9), 19.4 (v7 §9.5 and §13 item 11
  — the `fin22a` block is now described as a missing-document blocker alongside `con`), 19.5 (adopted
  as the **B13 extension**), 19.6 (adopted as rule **B25**, and stated in v7 §11 Result 1).
- **ITEM 19.1 IS NOT DISCHARGED, and it is the next cycle's first registered experiment.** A
  distillation cycle registers no experiments, so what v7 could do it did: §5 is rewritten so the six
  rails are stated **with** E66's reference row in the same table and **with** the promotion standard
  named (§5.1–§5.3), and §13 item 1 tells a reader to take the table at the strength §5.1 prints rather
  than at the strength the status field implies. **No `findings.tsv` status was changed**, because
  changing one requires recomputing the rails on E28's and E30's **original** economy sets, which is an
  experiment.
  - **What the attempt to execute 19.1 inside the rewrite revealed, and it is the reason the item was
    not runnable as written:** the status vocabulary **has no status for the case the reference row
    produces**. Four of the six rails clear +0.30 on both lenses in **two of three** tested windows
    with **no window opposing at magnitude** — neither `keep-window` (one transition) nor
    `keep-general` (every tested transition). A re-audit run today would have had to invent a status
    while running. **Rule B24 was adopted this cycle to supply it: `keep-partial`.**
  - **Registered form, restated for the next cycle.** Recompute all six rails on E28's/E30's original
    economy sets, both lenses, every transition the columns support — **including 2011→14 wherever a
    column reports there**, which E66's reference row could not reach — with the status table and B24
    deciding each row, the outcome registered in advance, and the 2014→17 window's role stated
    explicitly. Expected landing zones, registered here so the audit is falsifiable: **E14
    `keep-general`**, **E1 / E10 / E11 / E12 `keep-partial`**, **E13 demoted** (its 2014→17 weighted
    cell is −0.393, past the bar on the wrong side, and it fails the unweighted lens in both windows it
    passes weighted). B24's fourth clause governs the wording: this is a correction to the **ledger**,
    not to the world — no number E28 or E30 printed is contradicted.
- **NEW ITEM 20.1 — E28's variance argument survives as an explanation and dies as a licence, and the
  general form of that is worth stating.** E28 recorded 2014→17 as replicating nothing and argued, with
  a pre-registered variance check, that the window carried "no usable signal either way" (dev-panel
  saving margin *fell* 22.2 → 21.0pp at SD **4.9pp** against 8.4 and 7.2; two of three cells
  G6-unstable). That is a true and useful property of the window — v7 §4 establishes it
  independently — and it is now written into B24's rationale. **What it may no longer do is license a
  promotion**, because the current table's failure clause says a failed replication is "recorded as
  *failed*, never as *not attempted*". Any future pre-registration that wants to excuse a window on
  variance grounds must say so **before** the window is run and must register the excuse as a
  condition, not offer it afterwards.
- **NEW ITEM 20.2 — two designs that share no registration point at the same window, and that is worth
  a design of its own.** E58 (a *regional* promotion test, six cells) found both its failures in
  2014→17. E66's reference row (a *whole-panel* re-reading, eighteen cells) finds 2014→17 the weak
  window for five of six rails, three of them negative weighted. Neither was looking for a window
  effect. **Registered form:** a window-level statistic over the whole ledger — for every Δ association
  in `findings.tsv` with cells in more than one transition, the mean and sign distribution of `r` by
  transition, with a permutation null over transition labels and the sign registered in advance
  (**NEGATIVE for 2014→17 relative to the others**). This is the honest, family-wide version of what
  E65 showed cannot be done on a peeked handful.
- **NEW ITEM 20.3 — the counter-moving family is bounded on three sides and rests on one anchor, which
  is now the family's sharpest vulnerability rather than a footnote.** v7 §8.9 collects the three
  registered boundaries (private payers / transaction-and-liability items / 2024). Against that, E64's
  SECONDARY 1 inverts two of the three 2024 weighted readings by substituting `account_t_d` for
  `g20_any`, with **India alone** worth −0.597 and −0.631. **A single-anchor family with three
  boundaries is a well-described local phenomenon, not a general one**, and §14 item 3 should be read
  as the item that decides which it is.
- **B2 note for the next cycle.** Country **123 of 429 (29%)**, micro **96 of 192 (50%)** — unchanged,
  a rewrite cycle consumes no coverage. Thinnest remaining: the **2011→2014** transition (28 mentions),
  `fin25` (2 of 14, two waves only), `fin11` (5 of 17, 2024-only at 47 economies), `fin14`/`fin13`
  (3 of 8, 5 of 30), `fing2p` at 7 of 11. **Item 19.1's re-audit itself lands on 2011→14 wherever the
  columns permit**, which is the first design in the ledger to reach the thinnest transition for a
  reason other than breadth bookkeeping — B2's cell and the cycle's primary in one experiment.
- **B17.** Next micro experiment due **2026-09-04** (U32 paid it on 2026-09-01; a rewrite cycle does
  not consume the quota).
- **B3.** No experiments registered, so no lineage consumed. Next cycle's item 19.1 has parents
  **E28 / E30** (chain 2 on each, after E66) and **E66** (chain 2) — within the cap, but the rails'
  chain is now half spent and should be closed by the re-audit rather than extended past it.
- **B18 state after this cycle. Corrections branch 0 of 5** — v7 opens empty. **Count branch 0 of 10**,
  reset at experiment count 113.

## Addendum (2026-09-03, from the E67/E68 cycle)

- **B18 did NOT fire** (corrections **0 of 5** against `PAPER_DRAFT_v7.md`, count **0 of 10** — the
  counter reset at experiment count 113 on 2026-09-02). Normal cycle: **E67** (`keep`), **E68**
  (`discard-weighted`, and the cycle's B2 cell). Ledger now **115 rows, 46 keeps**.
- **ITEM 19.1 IS DISCHARGED, and it cost the ledger five of its six general claims.** E67 recomputed
  the six rails on E28's and E30's **own** economy sets — construction reproduced to a max deviation of
  **0.0005** with every n identical — and the status table plus B24 decided each row: **E14
  `keep-general` (retained, and now the ledger's ONLY unqualified one), E1/E10/E11/E12 `keep-partial`,
  E13 demoted to `keep-window`.** **All six match the landing zones registered on 2026-09-02, 6 of 6,
  no departures.** `E28` and `E30` keep their own `keep` status — each did what it registered — and
  their rows now carry a pointer to the re-reading so the ledger does not contradict itself. Under B24
  clause 4 this is a correction to the ledger and not to the world.
- **NEW ITEM 21.1 — the drafts' §5–§7 rest on a spine that is now one rail, and v8 must be written to
  that.** `PAPER_DRAFT_v7.md` §5 already prints the rails beside E66's reference row and names the
  promotion standard, which was the most a no-experiment cycle could do. It is now **out of date in the
  other direction**: the statuses have changed, `keep-partial` is live, and E14 stands alone. **This is
  a CORRECTION owed against v7** (the first item in its block) and it is the next distillation cycle's
  first job. Every sentence in any draft that says "six bivariate rails" must be rewritten, not
  softened.
- **NEW ITEM 21.2 — E1's surviving 2017→21 window is a pp artifact, and a status now rests on it.**
  Percentage points read **+0.454 / +0.371**; the scale-free log-odds twin reads **−0.006 / −0.019** —
  a collapse to nothing, not a magnitude difference. B13 says the pp version is the artifact where the
  two disagree. E67 did **not** change the status on this basis, because its registered verdict rule
  was stated on the pp statistics and rewriting a rule after the answer is visible is what
  pre-registration exists to prevent. **Registered form for a future cycle:** re-run E67's verdict rule
  with the **log-odds twin as the primary statistic** on all six rails and all three windows, the
  outcome registered in advance, and the two rulings printed side by side. Expected landing zone,
  registered here so it is falsifiable: **E1 falls to `keep-window`** (2021→24 only, twin +0.597 /
  +0.669) and **E13's demotion hardens** (its 2014→17 twin is −0.581, worse than the pp −0.393). This is
  the pp trap's **fifth** instance and the first inside a window a live status depends on.
- **NEW ITEM 21.3 — the 2011→2014 transition is UNREACHABLE for the ledger's spine, permanently.**
  `mobileaccount_t_d`, `g20_any`, `fin32_acc` and `fin22a_22a1_22g_d` all report **zero**
  developing-panel economies in 2011. Five of the six rails can never form a 2011→14 Δ and the sixth
  needs `mobileaccount_t_d`. **The rails are a three-window object by construction.** More generally,
  only **6 of the country file's 422 share-valued columns** report ≥ 50 developing-panel economies in
  all five waves (`account_t_d`, `fiaccount_t_d`, `fin10`, `fin17a`, `fin17a_17a1_d`, `fin2_t_d`).
  **B2's use of "2011→2014" as a breadth cell is nearly exhausted** — any future cycle taking it gets a
  five-column family and should say so in the registration rather than discovering it afterwards.
- **NEW ITEM 21.4 — E28's variance argument is retired as an EXPLANATION as well as a licence, and
  item 20.1 is discharged.** E68 tested it on a family the ledger did not choose: 2014→17 *is* the
  lowest-dispersion window (mean cross-economy Δ SD **5.571pp** against 6.319 and 5.959) but by
  **6.5%** against a registered **10%** bar, and only **28 of 58** columns have 2014→17 as their own
  lowest-dispersion window — one in three, which is what a coin gives. The variance collapse was a
  property of **the six cells**, not of the window. Any draft sentence explaining the 2014→17 failures
  by low dispersion must now say that the explanation does not generalise.
- **NEW ITEM 21.5 — item 20.2 is discharged as `discard-weighted`, and the weak-window belief is a
  WEIGHTED-LENS reading.** Rule-chosen family, 57 columns: weighted mean |r| **0.305 / 0.327 / 0.366**
  (2014→17 lowest, gap +0.023 against a +0.05 bar, `p_perm` 0.121); unweighted **0.321 / 0.303 /
  0.351** (**2017→21** lowest, `p_perm` 0.364). The split reproduces on **all three** anchors, under
  drop-top-5, and on the log-odds twin — where the weighted gap **grows to +0.119** while the
  unweighted lens still names 2017→21. **The effect is lens-dependent, not scale-dependent**, which is
  the cleanest separation of those two the ledger has produced and belongs in the draft's B9/B11
  section rather than its window section.
- **NEW ITEM 21.6 — a registration error was found and corrected inside the same experiment, and the
  general form is worth a rule.** E68's pre-registration described 2014→17 and 2017→21 as "neither of
  which was a selection window". **Wrong for 2017→21**: E28's and E30's promotion rule selected on "at
  least ONE earlier window" and 2017→21 delivered in all six cases, so the ledger family has **no**
  clean window and E68's SECONDARY 2 licenses no contrast — it measures selection and nothing else.
  Measured as such: the six rails step **−0.033 → +0.635** between those windows where the rule-chosen
  family steps **+0.023**, a factor of about **twenty-nine**. **Candidate rule for the next
  distillation cycle:** any experiment that compares a selected family against a rule-chosen one must
  state, in the registration, **which windows the selection touched** — including windows touched by
  a *promotion* rule and not only by the original keep.
- **B2 note for the next cycle.** The cycle's cell was the **2011→2014 transition** (29 mentions
  against 319 for 2021→2024) via E68's SECONDARY 3, thinness statistic named. Country coverage rises
  to **~150 of 429 columns** — E68's rule-chosen family used 58 columns at once, many of them for the
  first time — micro unchanged at **96 of 192 (50%)**. Thinnest remaining after this cycle: **`fin25`**
  emergency-fund detail (2 of 14, two waves only), **`fin11`** barriers (5 of 17, 2024-only at 47
  economies, below the screen's floor), **`fin14`**/**`fin13`** (3 of 8 and 5 of 30, 27 economies at
  country level), `fing2p` at 9 of 11. Item 21.3 records that 2011→2014 is nearly exhausted as a cell.
  **The next cycle should take a micro cell**, which B17 requires anyway.
- **B17.** **DUE 2026-09-04** — the next cycle must register a micro (`U`) experiment. This cycle
  registered none and says so: both slots went to items 19.1 and 20.2, which had been blocking every
  draft since 2026-09-01, and U32 paid the quota on 2026-09-01.
- **B3.** E67 parents **E28 / E30** (chain 2) and **E66** (chain 2) — **and the chain is now CLOSED as
  the 2026-09-02 addendum instructed.** No further experiment may descend from the rails without a
  stated jump. E68 parents **E58 / E66** as design ancestors only (chain 1); its family is rule-chosen
  and belongs to neither.
- **B18 state after this cycle. Corrections branch 1 of 5** — item 21.1 is a genuine correction against
  v7 (§5's rail statuses are now stale in the other direction) and is logged as one; items 21.2–21.6
  are new results, not contradictions of a v7 statement. **Count branch 2 of 10**, reset at experiment
  count 113.

## Addendum (2026-09-04, from the U33x/U33/E69 cycle)

- **B18 did NOT fire** (corrections **1 of 5** against `PAPER_DRAFT_v7.md`, count **2 of 10** — the
  counter reset at experiment count 113 on 2026-09-02). Normal cycle: **U33x** (`exploratory`),
  **U33** (`discard`, the B2 thin cell and the B17 payment), **E69** (`keep-exploratory`). Ledger now
  **118 rows, 47 keeps**.
- **ITEM 21.2 IS DISCHARGED, and the switch of statistic moves ONE rail of six.** E69 re-ruled the
  six rails with the **log-odds twin** as the primary on E28's/E30's own sets (construction
  reproduced to **0.0005**, every n identical). **E1 `keep-partial` → `keep-window`** — its 2017→21
  carrying window collapses from pp **+0.454 / +0.371** to twin **−0.006 / −0.019**. **E14 retains
  `keep-general` on the twin as well as on pp**; E10 / E12 / E11 rule `keep-partial` on both
  statistics; E13 stays `keep-window` with its opposing 2014→17 window **deeper** on the twin
  (−0.581 against pp −0.393). Both registered landing zones matched. The spine's stable statement is
  now **1 `keep-general` · 3 `keep-partial` · 2 `keep-window`**, and it is stable *under a change of
  ruler*, which is more than the 2026-09-03 version of item 21.1 could say. Correction item 1 against
  v7 is **extended**, not replaced.
- **NEW ITEM 22.1 — B13's own trigger condition has now been tested, and §2 rule 4's count is wrong.**
  E69 printed the wave-end levels for all eighteen cells and declared the trigger met where both ends
  of at least one column sit below 25pp or above 75pp: **met on 14, not met on 4** (all four the
  2021→24 cells, where both columns have climbed past 25pp). **All three pp/twin sign disagreements
  sit inside the fourteen and none inside the four.** This is the first evidence that B13's "far from
  50%" clause is specified *correctly* rather than merely plausibly, and it belongs in v8's §2 and
  §11. In the same place, **v7 §2 rule 4 says the pp rule "has now fired four times" and the true
  count is five** — E69's E1 cell is the fifth and the first inside a cell a live status depends on.
  This is **correction item 2 against v7**.
- **NEW ITEM 22.2 — the asymmetry clause is a candidate rule, and it earned that today.** E69
  registered, before running, that a re-ruling on a statistic adopted *after* an earlier ruling was
  recorded may **write a demotion and may not write a promotion**. It mattered: two of the three
  pp/twin sign disagreements ran in the rails' favour (E12 2014→17 pp **−0.248 / +0.283** vs twin
  **+0.074 / +0.401**; E11 2014→17 pp **−0.181 / +0.365** vs twin **+0.149 / +0.514**). Neither
  reached the both-lenses bar, so nothing was at stake today — which is exactly when a rule should be
  adopted. **Candidate for the next distillation cycle:** *a re-audit that changes the statistic
  rather than the data may only tighten a status; a loosening is reported and requires a fresh
  registration on a statistic chosen in advance.*
- **NEW ITEM 22.3 — the `fin22a` defect is more isolated than it was, and the rule that isolates it is
  now stated cleanly.** U33x found every `fin17` column reproducing the country file at **0.000pp
  median AND max** over 98 economies — the two full-base columns on their own denominator, the three
  conditional columns once moved to the population denominator (U25x's fix). The rule *a micro column
  identifies exactly when its denominator matches the country twin's* now holds across `fin24`,
  `fin13`/`fin14`, `fin22` (four of five items) and `fin17` (five of five). **`fin22a` remains the
  only known exception, on the full base, with no denominator excuse**, at median 2.93pp / max
  30.17pp. Item 19.4's block on micro formal-borrowing claims stands and is now better motivated.
- **NEW ITEM 22.4 — the pooled/within sign reversal is a NEW failure mode for the micro stream and
  should be screened for, not discovered.** U33's `fin17c` education gap is **−2.48pp pooled** and
  **positive in 77.5% of the 89** qualifying economies at a median **+3.45pp**. U19 and U20 exist
  because the loop suspected this could happen and found it did not on the ruler's axes; today it did.
  **Candidate standing addition to every micro gradient claim:** print the pooled gap and the
  within-country sign distribution *together*, and treat a disagreement as a status the way B9/B11
  treats a lens disagreement. The cross-economy composition term should be named where it is
  (here `r(fin17c rate, share with secondary+ education)` = **−0.473 / −0.481** across the 98
  economies, reported strictly as a cross-economy statement under B22).
- **NEW ITEM 22.5 — the denominator decides the SIGN on the asset side, where at country level it
  decided the LENS.** U33's `fin17c` access gap is **+6.48pp** on the population denominator and
  **−9.04pp** among savers; education **−2.48pp** and **−15.18pp**. E63 found the same denominator
  move worth −0.480 at country level and *lens*-dependent. **Registered form for a future cycle:** run
  the two-denominator contrast as a *primary* on a family of micro items rather than as a secondary on
  one, with the sign registered per item, and ask whether the sign flip is a property of items whose
  conditional base is a behaviour (saving, borrowing) rather than a status (having an account).
- **B2 note for the next cycle.** The cycle's cell was the **micro `fin17` saving-modes block**;
  thinness statistic as required — **1 of 6 micro `fin17*` columns used** before today, `fin17b`–`f`
  with **zero** mentions across 115 experiments. Micro coverage rises to **101 of 192 (53%)**; country
  unchanged at **126 of 429 (29%)**. Thinnest remaining on the micro side after this cycle:
  **`fin48`/`fin49`** (3 of 12 — an *unrepresentative* battery by U26x, 61.1% unbanked, and
  semantically opaque without a questionnaire) and **`con`** (1 of 52, blocked for the same reason).
  On the country side: **`fin25`** (2 of 14, two waves only), **`fin11`** (5 of 17, 2024-only at 47
  economies), **`fin14`**/**`fin13`** (3 of 8 and 5 of 30, 27 economies), `fing2p` at 9 of 11, and the
  **2011→2014** transition, which item 21.3 records as nearly exhausted (a five-column family).
  **The interpretable thin surface is now genuinely small at both levels**, and the next cycle should
  expect to take a thin *frame* or a *design* cell rather than a thin module.
- **B17.** **PAID by U33**, on the day it was due. Next due **2026-09-07** (three cycles).
- **B3.** U33x/U33 **parent: none** (subject), design ancestor **U28** — this is the jump off the
  access-absorption ruler that the 2026-08-30 addendum required, and it is recorded as taken. **E69
  parent: the B13 pp-trap line** (E21 → E43 secondary → E44 P2 → E66, chain position 5), with E67 as
  the *procedural* ancestor only — the **stated jump** the 2026-09-03 addendum demanded before any
  further work touching the rails. **The rails' subject chain stays closed.**
- **B18 state after this cycle. Corrections branch 2 of 5** — item 1 extended by E69, item 2 opened by
  E69 against v7 §2 rule 4's "four times". **Count branch 5 of 10** (E67, E68, U33x, U33, E69), reset
  at experiment count 113. Under B18.1 it fires at nine, i.e. the cycle after next if three or more
  experiments run next cycle.

## Addendum (2026-09-06, from the U34x/U34/U35 cycle)

- **B18 did NOT fire** (corrections **2 of 5** against `PAPER_DRAFT_v7.md`, count **5 of 10** — the
  counter reset at experiment count 113 on 2026-09-02). Normal cycle: **U34x** (`exploratory`),
  **U34** (`keep`), **U35** (`discard`). Ledger now **121 rows, 48 keeps**.
- **ITEM 22.4 IS DISCHARGED, with a KEEP that bounds the micro stream's Simpson's-paradox exposure.**
  U34 screened a rule-chosen family of **60 item × axis cells** (12 items on the 98-economy full
  module base × 6 demographic axes; `fin22a` excluded under item 19.4). A pooled gap disagrees with
  its own within-country majority in **0 of 36** cells at **|gap| ≥ 5pp** and **7 of 24** below it
  (**29.2%**), against registered bars of ≤10% and ≥+15pp. **Unregistered and sharper: all seven
  disagreements sit at |gap| < 2.5pp and the 2.5–5pp band is 0 of 7.** The weakest large-gap cell
  (`merchantpay_dig` × age) still holds **52.3%** of economies on the pooled sign. **All six standing
  micro-keep cells agree — no correction is owed** to `findings.tsv` or to `PAPER_DRAFT_v7.md`. The
  peeked cell (`fin17c` × education, printed by U33) is disclosed and shown non-material: dropping it
  leaves H2 at **+26.1pp**.
- **ITEM 22.5 IS DISCHARGED, with a DISCARD that RELOCATES the question — this is the cycle's most
  useful output.** U35 ran the two-denominator contrast as a **primary** for the first time in 118
  experiments. The item-type explanation fails flat: **0 of 5** behaviour-base and **0 of 4**
  status-base **education** gaps flip sign under the denominator move. But the registered no-bar
  secondary flips **2 of 5** on the **access** axis (`fin17c` **+6.48 → −9.04pp**, `fin22b` **+3.92 →
  −3.92pp**), pp and log-odds twin agreeing on both. **The denominator's sign effect is AXIS-dependent,
  not ITEM-TYPE-dependent.**
- **NEW ITEM 23.1 — the axis question, in registered form for a future cycle.** Run the two-denominator
  contrast as a primary **across the six demographic axes on a fixed item family**, with the sign
  registered per axis rather than per item. The registered prediction the evidence already supports:
  the **access** axis flips and the **education** axis does not. The mechanism worth registering
  against is that conditioning on a behaviour removes a subpopulation that is *selected on the
  conditioning axis itself* — accountholders are selected on account-holding in a way the educated are
  not selected on education — so the access gap is the one axis whose conditional base is not
  independent of the axis. State that mechanism in advance so the test can fail it.
- **NEW ITEM 23.2 — the micro stream should adopt the ≥5pp screen as a habit, and the loop should not
  rely on having been lucky.** U34's boundary and the micro stream's own group-difference keep bar are
  the **same 5pp**, which is why 19 micro keeps survived a screen nobody had run. **Candidate standing
  addition for the next distillation cycle:** every micro gradient claim prints the pooled gap **and**
  the within-country same-sign share, and a claim below 5pp may not be logged as a keep without that
  share exceeding 50%. This is item 22.4's candidate rule, now with the evidence to state its
  threshold.
- **NEW ITEM 23.3 — the two disagreeing axes are disagreeing for different reasons and may not be
  merged.** U34's composition term is **−0.410 to −0.596** (weighted) on the four **education**
  reversals and only **−0.127 to −0.251** on the three **urbanicity** ones. A write-up that says "small
  gaps reverse" is true but conflates two mechanisms; the education reversals sit with a strong
  cross-economy relation between an item's rate and the economy's educated share, and the urbanicity
  ones do not. Worth one registered experiment to name the urbanicity mechanism.
- **ITEM 22.3 EXTENDED.** M3 now holds at **0.000pp median AND max** across six micro families
  (`fin24`, `fin13`/`fin14`, `fin22`, `fin17`, and now the headline binaries and `fin22b/d/e`),
  including three items whose country twins are named differently (`dig_acc`, `g20_any`,
  `merchant_pay`). **`fin22a` is still the file's only known identification exception.** Item 19.4's
  block on micro formal-borrowing claims stands.
- **B2 note for the next cycle.** The cycle's cell was a thin **DESIGN** cell, as the 2026-09-04
  addendum instructed: the two-denominator contrast, **0 primaries in 118 experiments** against two
  prior secondary appearances (E63, U33). Micro coverage is unchanged at **101 of 192 (53%)** — U34
  and U35 re-used opened columns rather than opening new ones, which is what a design cell does.
  Thinnest remaining: micro `fin48`/`fin49` (3 of 12) and `con` (1 of 52), both semantically opaque
  without a questionnaire; country `fin25` (2 of 14), `fin11` (5 of 17), `fin14`/`fin13`, `fing2p`
  (9 of 11); and the **gender** and **urbanicity** micro axes, which U34 used and which appear in only
  a handful of experiments each.
- **B17.** **PAID 2026-09-06**, one day before it was due, by U34 and U35 (both micro). Next due
  **2026-09-09**.
- **B3.** U34 parent **U33** (item 22.4), U35 parent **U33** (item 22.5) — both at chain position 1 of
  the cap of three. The access-absorption ruler chain stays closed.
- **B18 state after this cycle. Corrections branch 2 of 5** — unchanged; U34's Secondary 1 explicitly
  **closed** a potential third item by finding no standing keep affected. **Count branch 8 of 10**
  (E67, E68, U33x, U33, E69, U34x, U34, U35). **Under B18.1 the next cycle FIRES**: at 8, registering
  two or more experiments carries the count to 10 or past it, and B18.1 forbids that. **The next cycle
  is a distillation/rewrite cycle producing `PAPER_DRAFT_v8.md` and registering no new experiments.**
  This is a dated pre-commitment in the sense of B18.1's own precedent clause.

## Addendum (2026-09-07, the FIFTH B18 distillation cycle — no experiments)

- **B18 FIRED**, on the **count branch**, at **8 of 10** (E67, E68, U33x, U33, E69, U34x, U34, U35
  since the 2026-09-02 reset at experiment count 113), with the **corrections branch at 2 of 5** and
  **both items against §5, the draft's spine**. First firing since the second in which both branches
  point the same way: v7 was *behind* and *wrong*, in the same place. Output: **`PAPER_DRAFT_v8.md`**;
  v7 marked SUPERSEDED with its corrections block closed and frozen at **2 items, both discharged**.
  The B18 counter resets at this rewrite, ledger experiment count **121**.
- **The firing needed one paragraph of adjudication, and the rule is amended so it never needs another.**
  B18.1's threshold formulation ("fires at nine or more") said 8 does not fire; its forward-looking
  formulation ("may not carry the count *past* the threshold") permitted exactly two experiments and
  forbade three; and the 2026-09-06 wrap-up had already committed in writing to firing today. Three
  readings, two answers. B18.1's own precedent clause decides it — honour the dated pre-commitment
  where it is the more conservative action, and amend the rule in the same cycle — so **B18.2** is
  adopted: the count branch fires when `count + minimum cycle budget (two)` **reaches** the threshold,
  i.e. at **eight or more** against ten. Stated in terms of the budget rather than a count, so it
  cannot drift out of step with the budget again.
- **THREE FURTHER RULES ADOPTED, each one handed to this cycle by a named agenda item.**
  **B26** (item 22.2) — a re-audit that changes the *statistic* rather than the data may write a
  demotion and may not write a promotion; a favourable re-reading is reported and needs a fresh
  registration. E69's asymmetry clause refused two cells that ran the rails' way.
  **B27** (item 21.6) — any selected-versus-rule-chosen contrast must name the windows the selection
  touched, **including windows touched by a promotion rule**. E68's own registration got this wrong
  for 2017→21 and measured the selection at a factor of about twenty-nine.
  **B28** (items 22.4 + 23.2) — every micro gradient claim prints its within-country same-sign share,
  and a sub-5pp pooled gap may not be a keep without that share exceeding 50%; a pooled/within sign
  disagreement is a **status**, the way B9/B11 treat a lens disagreement.
- **CORRECTION ITEM 1 DISCHARGED, and it is the largest single change in the draft series.** §5 is
  rewritten around the two rulings: **E14 `keep-general` · E10, E12, E11 `keep-partial` · E1, E13
  `keep-window`**. The count of unqualified general claims falls from six to one, the ruling is stable
  under a change of statistic, and 6 of 6 registered landing zones matched.
- **CORRECTION ITEM 2 DISCHARGED.** §2 rule 4's count is corrected to **five**, the fifth named, and
  E69's test of B13's own trigger condition enters the draft as **§11 Result 11** — the first time this
  project has tested the trigger of one of its own rules rather than asserting it.
- **NEW ITEM 24.1 — v8 carries no corrections, and that is a fact about the ledger's knowledge, not
  about the draft's correctness.** Three of the previous six drafts opened their first correction by
  accident, inside an experiment registered to do something else. The next cycle should not read an
  empty block as evidence of anything.
- **NEW ITEM 24.2 — the `audit` design family is now the ledger's second-most productive and should be
  registered deliberately.** 12 experiments / 5 keeps, grown fastest since v6, and four of the five
  consequential results in v8 came from one. An audit needs **no new coverage**, which matters now that
  B2 is satisfied only by thin cells chosen by the researcher (§13 item 14). Candidate audits already
  named: the standing keeps' economy sets against B20 (the sweep covered used columns, not all 429),
  and the micro payment-stream gradients of §9.4 against B28's new requirement — **they are outside
  U34's 60-cell screen**, which covered full-base binary items only.
- **ITEMS CARRIED FORWARD UNCHANGED.** 23.1 (the axis question — the two-denominator contrast run
  across the six axes with the sign registered per axis; it is v8's §14 item 1 and the sharpest open
  question in the ledger), 23.3 (name the urbanicity mechanism), 22.3/19.4 (`fin22a` is the file's
  only known identification exception; the block on micro formal-borrowing claims stands), 21.3
  (2011→2014 is nearly exhausted — a five-column family), and the questionnaire item.
- **B2.** No breadth cell is owed: B2 binds cycles that register experiments and this one registers
  none. The 2026-09-06 note on the remaining thin surface carries forward unchanged — micro
  `fin48`/`fin49` (3 of 12) and `con` (1 of 52), both semantically opaque; country `fin25` (2 of 14),
  `fin11` (5 of 17), `fin13`/`fin14`, `fing2p` (9 of 11); the gender and urbanicity micro axes.
  Coverage at this rewrite: country **126 of 429 (29%)**, micro **101 of 192 (53%)**.
- **B17.** **NOT DUE and not paid.** Last paid 2026-09-06 by U34/U35; next due **2026-09-09**. A
  distillation cycle registers no experiments of any stream, so the counter is untouched.
- **B3.** No chains advance. The access-absorption ruler chain and the rails' subject chain both stay
  closed; E69 remains on record as the stated jump off the latter.
- **B18 state after this cycle. Corrections branch 0 of 5** against `PAPER_DRAFT_v8.md`. **Count branch
  0 of 10**, reset at experiment count **121**. Under **B18.2** the next firing is at a count of eight.

## Addendum (2026-09-08, from the U36x/U36/U37 cycle)

- **B18 did NOT fire** (corrections **0 of 5** against `PAPER_DRAFT_v8.md`, count **0 of 10** — the
  counter reset at experiment count **121** on 2026-09-07; under **B18.2** the arithmetic is
  `0 + 2 = 2`). Normal cycle: **U36x** (`exploratory`), **U36** (`discard`), **U37** (`discard`),
  plus an unregistered **U34 REPAIR**. Ledger now **124 rows, 48 keeps**.
- **ITEM 23.1 IS DISCHARGED, and its own mechanism is REJECTED.** U36 ran the two-denominator
  contrast across seven axes on a fixed 9-pair item family, excluding the 14 education and access
  cells U35 had printed and deciding the primary on **45 fresh cells**. The denominator flips **6 of
  45** against a bar of **<= 2** (income 1, age 3, laborforce 2, gender 0, urbanicity 0), and the
  **age axis flips 3 of 9 (33.3%) against access's 2 of 5 (40.0%)** — the access axis is **not
  special**. The registered arithmetic account stands in its place: **where an item is a subset of its
  conditioning base the flip question has a closed form** — a gap flips exactly when the group's
  advantage in the *conditioning behaviour* exceeds its advantage in the *item* on the log-ratio
  scale. Item 23.1's proposed selection mechanism is closed; do not re-open it without a design that
  differs from U36's in a stated way.
- **THE STRONGEST RESULT OF THE CYCLE IS A DOMAIN, NOT A NUMBER.** U36's Secondary 1 missed its 90%
  bar at **89.8% (53 of 59)**, and the registration's own two-branch form made the miss readable:
  U36x had measured containment **before any gap was computed**, and splitting on that pre-measured
  partition gives **41 of 41 = 100.0%** where containment is exact and **12 of 18 = 66.7%** where it
  is not. **All six disagreements sit on `borrowed`/`account` and `saved`/`account`, the two largest
  containment violations (19.7% and 11.3%), and every one predicts a flip that does not occur.** The
  third violated pair, `anydigpayment`/`account` at 0.1528%, never disagrees. A bar missed by one cell
  turned out to separate an identity from its domain, because the domain was registered in advance.
- **NEW ITEM 25.1 — B28 needs a REACH CLAUSE, and this is the cycle's most consequential output.**
  U37 audited the ten standing micro keeps that sit on conditional denominators, each reproduced on
  its own registered contrast. **Compliance passes** — 0 of 10 fail B28, and `U15` (**−1.88pp**) is
  the family's only sub-5pp cell and clears the majority requirement at **69.8%**. **Reach fails**:
  the within-country share B28 *requires* is **not computable on 5 of 10 cells** (bar 80%, observed
  **50.0%**; **71.4%** excluding the three cells §9.4 had peeked on testability). The failures
  concentrate on the **largest** gradients — `U14`'s **+35.28pp** wage-stream result, §9.4's biggest
  last-mile number, rests on **one** M2-qualifying economy, and the pension and agriculture streams on
  **zero**. **Registered form of the amendment owed:** B28 gains a clause requiring that a cell whose
  within-country share is not computable be **named as unenforceable**, with its qualifying-economy
  count printed, rather than passing silently. A rule skipped without a record on exactly the cells
  with the least within-country evidence is worse than one that names them. **This is a repeal of
  nothing** — B28's bar stands wherever it can be evaluated.
- **NEW ITEM 25.2 — B23 requires that dropped cells be NAMED; it does not require that the drop REASON
  be VERIFIED, and that gap has now cost the ledger a wrong sentence.** U36x found `emp_in` coded
  **1/2, not 1/0**. `micro_experiment_u34.py` defines "out of the labour force" as `emp_in == 0`, a
  mask matching **zero respondents**, so U34's **entire laborforce axis** was silently lost and its
  write-up attributed the twelve missing cells to "M2 or the 10-economy floor". Both gates were real,
  both were in force, and **neither had fired**. **Candidate standing addition for the next
  distillation cycle:** any experiment reporting dropped cells must print the drop reason **per cell,
  computed**, not inferred from the gate list.
- **THE U34 CORRECTION IS DISCHARGED IN THE CYCLE THAT OPENED IT, AND U34'S KEEP SURVIVES ON MORE
  EVIDENCE.** `u34_repair.py` re-ran U34's own registered design with the single corrected mask:
  **72 of 72 cells (0 dropped)** against the published 60 of 72; **H1 0 of 47 = 0.0%** against 0 of
  36; **H2 +28.0pp** against +29.2pp; **verdict unchanged at KEEP**. All twelve recovered laborforce
  cells **agree** with their within-country majority, eleven at `|gap| >= 5pp` and same-sign shares of
  **68.8–100.0%** over 96 economies. The correction is to a **cell count and a stated cause**, not to
  a ruling; under **B26** nothing was promoted. `findings.tsv`'s U34 row carries both readings.
- **ITEM 24.2's SECOND CANDIDATE AUDIT IS EXECUTED** (the §9.4 gradients against B28). Its **first**
  candidate — the standing keeps' economy sets against B20, over all 429 columns rather than the used
  ones — is **still open** and is now the cheapest remaining audit.
- **U34's 5pp BOUNDARY REPLICATES ON A DENOMINATOR CLASS U34 NEVER COVERED.** U37 arm B ruled 54
  conditional-denominator cells by U34's own two bars: **0 of 28** disagree at `|gap| >= 5pp` and
  **8 of 26 (30.8%)** below it, against U34's **0 of 36** and **7 of 24 (29.2%)** on the population
  denominator. Both bars **PASS** and the registered prediction is **CONFIRMED**. The boundary is not
  an artifact of the denominator U34 happened to use.
- **B28's EXPOSURE MAP GAINS AN AXIS.** U36's Secondary 3 found **8 B28 failures among 28 sub-5pp
  cells**: U34's seven reproduced exactly, plus one U34's six axes could not see — **`fin22d` on the
  ACCESS axis, −2.13pp pooled against 29.2% of 89 economies**. Worth carrying into §9.6.
- **A DATA FACT WORTH RECORDING ON ITS OWN.** U36x measured containment for the first time in the
  ledger: **19.7% of adults who borrowed, and 11.3% of those who saved, did so without holding an
  account**, while `merchantpay_dig` and every saving/borrowing *mode* item is exactly contained in
  its base. `anydigpayment` violates by only **0.1528%**.
- **B2 note for the next cycle.** The cycle took **two thin cells**, both named with their thinness
  statistics in the pre-registration: (1) the thin micro demographic axes carried as registered
  **primary** axes — `laborforce` at **3** mentions and `urbanicity` at **4–6** across the 43 micro
  rows of `findings.tsv`, against education's 25 — and (2) the **ACCESS axis as a grouping variable**,
  **0 primaries in 121 experiments** against three no-bar secondary appearances (U24, U33, U35).
  Coverage is unchanged — country **126 of 429 (29%)**, micro **97 of 192 (51%)** by `coverage.py`'s
  count — because both U36 and U37 re-used opened columns, which is what an axis cell and an audit
  cell do. Thinnest remaining: micro `fin48`/`fin49` (3 of 12) and `con` (1 of 52), both semantically
  opaque without a questionnaire; country `fin25` (2 of 14), `fin11` (5 of 17), `fin13`/`fin14`,
  `fing2p` (9 of 11).
- **B17.** **PAID 2026-09-08**, a day early for the second cycle running — both registered experiments
  are micro. Next due **2026-09-11**.
- **B3.** U36 parent **U35** (item 23.1). The U33 subject chain now stands at **U34 → U35 → U36,
  chain position 3 of the cap of three — THE NEXT EXPERIMENT TOUCHING IT MUST JUMP**, and this was
  recorded in advance in the pre-registration. U37 parent: the §9.4 conditional-base micro keeps
  (subject), design ancestor U34 — a compliance audit of standing keeps against a rule adopted the day
  before, not an extension of the access-absorption shaft.
- **B18 state after this cycle. Corrections branch 0 of 5** against `PAPER_DRAFT_v8.md` — U36 and U37
  are both `discard`, U34's correction was **discharged inside this cycle** rather than filed against
  the draft, and §9.4's numbers were **reproduced exactly**, so nothing in v8 is known to be wrong.
  Items 25.1 and 25.2 are **rule amendments owed**, not draft corrections. **Count branch 3 of 10**
  (U36x, U36, U37), reset at experiment count 121. Under **B18.2** the next firing is at a count of
  eight, i.e. after two more full cycles.

## Addendum (2026-09-09, from the E70x/E70/E71 cycle)

- **B18 did NOT fire** (corrections **0 of 5** against `PAPER_DRAFT_v8.md`, count **3 of 10** — the
  counter reset at experiment count **121** on 2026-09-07; under **B18.2** the arithmetic was
  `3 + 2 = 5`). Normal cycle: **E70x** (`exploratory`), **E70** (`discard`), **E71** (`discard`).
  Ledger now **127 rows, 48 keeps**.
- **THE COUNTER-MOVING FAMILY IS CLOSED AT FOUR, AND ITS BOUNDARY NOW HAS A NAME.** E70 tested the
  last untested class — the **welfare** side — and the registered target `fin25e3lm` (the slowest
  emergency-fund time-to-raise bucket, registered NEGATIVE) came back **+0.685 / +0.480** on pp and
  **+0.705 / +0.516** on the twin: `aligned` on all four readings. With **E63**'s asset-side discard
  already on the record, the draft should stop describing the four margins as "manual financial life"
  and describe them as a property of **payment and liability instruments**. Do not re-open the welfare
  side without a design differing from E70's in a stated way.
- **NEW ITEM 26.1 — THE CONTAINMENT MECHANISM IS NOT A MICRO FACT, IT IS A GENERAL ONE, and this is
  the cycle's most transferable output.** E70's entire time ladder is aligned with the anchor because
  the base it partitions (`fin25e2`) is **itself a restatement of the anchor at +0.870 / +0.814**. A
  component of a strongly-aligned base inherits the alignment unless the component's *share* of the
  base runs hard the other way. That is **U36's containment result** — where an item sits inside its
  conditioning base, the base's behaviour decides the sign — reproduced **at country level, on a
  different statistic, in a different file, by an experiment registered to test something else.**
  Registered form of the work owed: a screen that divides each component by its own base *before*
  classifying, so the four-way screen reports the **share's** orientation rather than the level's.
  E63 ran exactly this inversion on `fin17` and its eligibility gate is the precedent to copy.
- **ITEM 24.2's FIRST CANDIDATE AUDIT IS EXECUTED AND THE ITEM IS FULLY DISCHARGED.** E71 re-ran
  E55's B20 sweep over **all 429 columns** (126 used / 303 untouched; 88 + 42 eligible; 281 cells)
  and **rejected its own registered sign**. The untouched region is **not** more exposed: P2 reads
  **+3.3pp against a +5.0pp bar**, and excluding `_s` conditional-share columns the untouched region
  holds **0 of 61** cells above the 2pp bar (max **1.73pp**) against the used region's **20 of 192 =
  10.4%** (max **15.17pp**). **All 13** of the untouched region's above-bar cells are `_s`.
- **NEW ITEM 26.2 — v8 §12's B20 limitation can be UPGRADED at the next distillation, not corrected.**
  It may be restated over **all 429 columns / 281 column × transition cells** instead of the used
  ones, with the operational addition that **B20 risk to future breadth cells is close to zero
  provided `_s` conditional columns stay excluded** — which matters because B2 now forces every future
  breadth cell into precisely the untouched region. This is a strengthening; nothing in v8 is wrong.
- **A CORRECTION TO THE LEDGER'S OWN FOLKLORE.** The natural story for why the ledger's columns might
  be safer — "it chose well-covered columns" — is wrong in its premise. The ledger chose **prominent**
  columns, and the six-economy 2021→24 attrition (**China** largest at 25.9–32.3% of the *t* reporting
  population) falls on **exactly the headline items the ledger uses**. Prominence and exposure went
  together. E55's "it is one window" shape also does **not** hold in the untouched region (2pp cells
  at 15.4% / 14.3% / 19.5% across three windows) — though there, again, entirely `_s`.
- **NEW ITEM 26.3 — an unregistered counter-moving candidate is parked, and B15 is why it is parked
  rather than kept.** `fin25e4a` classes **counter-moving on both lenses on the log-odds twin**
  (**−0.559 / −0.305**, G6 −0.387, bootstrap [−0.736, −0.228], p_boot 0.0020, BH REJECT at q=0.10,
  B21 ascent depth 3 — Nicaragua, Niger, Senegal) while reading `mixed-lens` on percentage points.
  No sign was registered on the `fin25e4*` block because E70x's arithmetic could not identify it
  (the block sums to 47.12 against `fin25e2`'s 37.25; per-economy median deviation **23.16pp**).
  Under **B15** it earns **nothing**. It needs a **fresh registration on a statistic named in
  advance** (B26) and, before that, an identification of what the `e4` block actually is.
- **A MEASUREMENT DEFECT-SHAPED FACT, filed beside `fin22a`.** `fin25e2` and `fin25e2b` agree to
  within **0.7pp** on every published aggregate in both waves and have **completely different
  cross-economy structure** (**+0.870 / +0.814** against **−0.028 / +0.164** vs `g20_any`). Two
  columns that agree on every level disagree about which economies are high. Not admissible as
  interchangeable; unlike `fin22a` this blocks nothing, because no claim rests on `e2b`.
- **B2.** The cycle took **one thin cell**, named with its thinness statistic: country **`fin25`,
  2 of 14 columns used = 14.3%**, the thinnest interpretable module in the file, and the only thin
  cell landing on **Program 4 (the welfare margin)**, which had had no experiment since E33. Coverage
  after the cycle: country **133 of 429 (31%)** — E70 opened seven further `fin25` columns — micro unchanged
  at **97 of 192 (51%)**. Thinnest remaining: micro `fin48`/`fin49` (3 of 12) and `con` (1 of 52),
  both semantically opaque without a questionnaire; country `fin11` (5 of 17), `fin13`/`fin14`,
  `fing2p` (9 of 11), `fin24` (16 of 35).
- **B17.** **NOT DUE and NOT PAID** — last paid 2026-09-08, next due **2026-09-11**. This cycle was
  country-side and says so, as the rule requires. The next cycle is a distillation and registers no
  experiments of any stream, so the counter is untouched by it; **B17 falls due on the cycle after.**
- **B3.** E70x/E70 parent **none** (module opening). E71 parent **E55** (design), subject parent
  none. No chain reaches two. The U33 chain remains at its cap of three, untouched.
- **B26.** Declared in advance that E71 writes no promotion for any existing finding, and honoured:
  E71 reproduced E55's eight keep-backing cells (`fin32_acc` −7.61, `fin31d` +6.48, `fin34a` −7.83
  and the rest) without re-ruling any of them.
- **B18 state after this cycle. Corrections branch 0 of 5** against `PAPER_DRAFT_v8.md` — nothing this
  cycle contradicts the draft and E71 **strengthens** §12 rather than correcting it. **Count branch
  6 of 10** (U36x, U36, U37, E70x, E70, E71), reset at experiment count 121. Under **B18.2** the next
  cycle's arithmetic is `6 + 2 = 8 ≥ 8`: **the next cycle FIRES and is a distillation/rewrite cycle
  producing `PAPER_DRAFT_v9.md`.** Recorded here as a dated pre-commitment, which under B18.1's
  precedent clause is binding.

## Addendum (2026-09-10, from the E72x/E72/U38 cycle)

- **B18 did NOT fire, and the previous cycle's contrary pre-commitment was an ARITHMETIC ERROR.**
  The 2026-09-09 addendum closed with `6 + 2 = 8 ≥ 8`, comparing the **sum** against B18.2's firing
  **count** instead of against its **threshold of ten**. Corrections **0 of 5**, count **6 of 10**,
  `6 + 2 = 8 < 10` — neither branch fires. B18.1's precedent clause does not rescue it: that clause
  governs a rule with **two formulations that genuinely disagree**, and here the formulations agree
  while a wrap-up mis-executed them. Reading it otherwise would make every miscalculation
  self-ratifying. Normal cycle: **E72x** (`exploratory`), **E72** (`discard`), **U38** (`discard`).
  Ledger now **130 rows, 48 keeps**.

- **NEW ITEM 27.1 — B18.2 needs a WORKED EXAMPLE, not an amendment.** The rule is unambiguous and has
  now been mis-executed once. Owed at the next distillation: two lines appended to B18.2 showing the
  arithmetic in both directions (*count 6, budget 2, sum 8, threshold 10 → does not fire; count 8,
  budget 2, sum 10, threshold 10 → fires*), plus a standing requirement that **every wrap-up state
  the count, the budget, the sum and the threshold as four separate numbers.** This cycle's own
  hand-off does so: count **9**, budget **2**, sum **11**, threshold **10** → **2026-09-11 FIRES.**

- **PROGRAM 7 IS UNBLOCKED, AND BY AN EXPERIMENT REGISTERED TO TEST SOMETHING ELSE.** E72x recovered
  the `con` module's **conditioning base by arithmetic**: `con26d`, `con26w`, `con27` and `con29`
  match the **`internet`** column at a per-economy median deviation of **exactly 0.000pp**, and
  `con30a`–`con30h` at **0.11–0.82pp**. **The consumer-protection battery is asked of internet
  users.** `con` has been called "semantically opaque without a questionnaire" in every addendum
  since 2026-08-23, and it is the largest block in the country file (**133 columns, 1 used**). The
  identification says **who was asked**, not **what** — but it says it about a base the ledger
  already uses, so Program 7 and **Program 5 (connectivity)** now share a denominator.

- **NEW ITEM 27.2 — the registrable Program 7 opening, now that the base is known.** `con30a`–`con30h`
  is an eight-item battery on a known base with **45–59 developing-panel economies** and a published
  `_s` twin. Registered form of the work owed: the four-way orientation screen on the `con30*` block
  **against `internet` as well as against `g20_any`** — the first anchor tells you whether the item
  varies with connectivity itself, the second whether it varies with digital payment given
  connectivity. Register both signs. **Do not screen `con11`, `con12d`, `con14`, `con16`, `con17a`,
  `con17b`, `con18`** until their base is identified: E72x found all seven sharing **one** implied
  base at exactly **84.40pp** median that matches **no** named column, which is a common filter of
  unknown content.

- **NEW ITEM 27.3 — THE FOUR-WAY SCREEN'S RULER IS TOO COARSE FOR ITS OWN MECHANISM, and this is the
  cycle's methodological finding.** E72's registered primary failed at **35.9%** against a 60% bar
  (pair bootstrap **[20.5%, 51.3%]**, excluding the bar) while **both** mechanism legs passed: mean
  `d_r` **negative on all four readings** (−0.199 / −0.144 / −0.188 / −0.139) and the closed-form leg
  at **+0.593** — *the fall is larger where the base is more aligned with the anchor.* The reason is
  arithmetic: the `aligned` band runs 0.30–0.80 and is **0.50 wide**, the mean fall is **0.199**, and
  **24 of 39 pairs stay in the same class at a mean `d_r_w` of −0.110**. `fin32_acc` shows the noise
  running the other way — it changes class on a `d_r_w` of **−0.024** by straddling 0.80.
  **Registered form of the work owed:** re-register item 26.1 on the **continuous** statistic
  (`d_r_w` and its twin, with a magnitude bar) rather than on class-crossings, and state in the
  registration that class-crossing is a **derived, lossy** summary of it. The post-hoc numbers
  (**89.7%** fall at all, **69.2%** fall by ≥ 0.10) are named here so the next registration cannot
  quietly inherit them as evidence — they are the hypothesis, not the test.

- **NEW ITEM 27.4 — three counter-moving items look STRONGER on their own base, and B26 is why they
  are parked.** `fin31d` mixed-lens (−0.343/−0.273) → **counter-moving** (−0.730/−0.713); `fin34c`
  mixed-lens (−0.062/−0.465) → **counter-moving** (−0.605/−0.696); `fin43c` independent
  (−0.027/−0.264) → **counter-moving** (−0.679/−0.485). Each backs a standing claim and each reads
  more favourably on the share. Under **B26** they earn nothing and need a fresh registration on a
  statistic named in advance. **A defect in E72's own scale is recorded with them:** the ordered scale
  measures **alignment, not support**, so for a counter-moving claim a move *down* the scale is a
  *strengthening*. Any re-registration must score **|r| toward the claim's registered sign**, not
  position on an alignment ladder.

- **NEW ITEM 27.5 — `micro.py` mis-declares three of its ten `BINARY_OUTCOMES`, and the module is
  FIXED.** `receive_wages`, `receive_transfers` and `pay_utilities` are **categorical [1,2,3,4,5]**,
  not 0/1. **The defect is INERT and no standing keep is affected** — U34 printed their value sets
  and dropped both entering columns, U36 uses `.isin([1,2,3])`, and no experiment calls
  `Micro.rate()` on any of the three. It is a **live trap for a future experiment**, not a draft
  correction. Owed at the next distillation: a named warning in the harness notes, and the standing
  rule that **any experiment using a micro column must print its observed value set before using
  it** — which is item 25.2's amendment, now with a second instance behind it.

- **ITEM 25.2 IS UPGRADED FROM A COLUMN TO A CLASS.** U38 Arm A: **`binary12` is the majority coding
  scheme among two-valued micro items at 84.2% (48 of 57)**. `emp_in` was not unlucky; a 0/1
  assumption is wrong on five sixths of the file's two-valued items. The amendment owed should be
  written as a **default** (detect the scheme, do not assume it), not as a caution.

- **NEW ITEM 27.6 — U38's Claim B must be RE-REGISTERED, and the reason is a lesson about
  operationalisation.** The registered rule ("every micro column with an identically-named
  country-file column") selected **40 columns, all `con*`, all filter-asked** (non-null rate
  0.01–0.86), and **excluded every headline outcome the ledger analyses**, because those carry
  differently-named twins. **`fin22a` did not enter its own audit.** The verdict stands as run —
  DISCARD at 100.0% — because rewriting a test after seeing its answer is what the peek rule
  forbids. The **unregistered diagnostic** (`u38_addendum.py`) shows what to register: over U34's own
  `COUNTRY_TWIN` map, **11 of 17 ledger-used columns reproduce the country file at exactly 0.000pp
  median and maximum**, the next five at 0.004–0.039pp, and **`fin22a` is the sole column above
  tolerance at 2.885pp median / 30.139pp max / 71% of 98 economies, rank 1 of 17**. Register that
  family and that statistic; the substantive answer — the defect **is** isolated — is then claimable.
  **Generalisable lesson: a registration must name the family by the mapping the ledger USES, not by
  a syntactic rule that happens to be easy to write.**

- **A NUMBER FOR §12.** E72's headline pair `fin17dlm` has a country bootstrap excluding zero
  (**−0.9245, 95% CI [−1.2286, −0.5977]**), both G6 gates passing, and a **Kish effective n of 3.3 on
  n = 31**. An interval that excludes zero on an effective sample of three economies is not evidence
  of a general regularity. The draft should state the rule that **a bootstrap interval and its Kish
  n_eff are read together or not at all.**

- **B2.** The cycle took one thin cell, named with its thinness statistic: the **`_s` conditional-share
  COLUMN CLASS**, **10 of 147 = 6.8% used** — thinner by ratio than any module cell remaining
  (`fin11` 5 of 17 = 29.4%, `fin24` 16 of 35 = 45.7%) — and the class **E71 excluded by name** one
  cycle ago. **B20 did not bite**: E72 is a single-wave 2024 cross-section, so there is no path, no
  long difference and no Δ. Coverage unchanged at country **133 of 429 (31%)**, micro **97 of 192
  (51%)**, because `_s` columns are twins of columns the detector already counts. Thinnest remaining:
  country `con` outside the `con30` block (now partly readable), `fin11` (5 of 17), `fin13`/`fin14`
  (27 economies); micro `con` (1 of 52) and `fin48`/`fin49` (3 of 12) — **still opaque: the microdata
  archive contains the CSV only, no codebook, verified this cycle.**

- **B17.** **PAID 2026-09-10** by U38, one cycle early, with the reason recorded in the
  pre-registration: **2026-09-11 is a distillation cycle and cannot pay a quota**, so a due date of
  2026-09-11 is missed by construction. Next due **2026-09-13**.

- **B3.** E72x/E72 parent **E70** (item 26.1); design ancestor E49. Chain position **2 of 3**. U38
  parent **U32**; design ancestor E71. Chain `U28x → U32 → U38`, **position 3 of the cap — the next
  experiment touching the `fin22a` defect must jump.** The U33 chain remains at its cap, untouched.

- **B18 state after this cycle.** Corrections branch **0 of 5** against `PAPER_DRAFT_v8.md`; U38's
  `micro.py` mis-declaration is inert and contradicts nothing in the draft. **Count branch 9 of 10**
  (U36x, U36, U37, E70x, E70, E71, E72x, E72, U38), reset at experiment count 121. **Count 9 · budget
  2 · sum 11 · threshold 10 → the next cycle FIRES and is a distillation/rewrite cycle producing
  `PAPER_DRAFT_v9.md`.** v9 inherits agenda items **26.1–26.3** and **27.1–27.6**.

## Addendum (2026-09-11, the SIXTH B18 distillation cycle — no experiments)

- **B18 FIRED on the count branch, and the arithmetic is stated as four separate numbers** (the form
  item 27.1 asked for, now a standing requirement under the B18.2 addendum): **count 9** (U36x, U36,
  U37, E70x, E70, E71, E72x, E72, U38, against the reset at experiment count **121** on 2026-09-07) ·
  **budget 2** · **sum 11** · **threshold 10** ⇒ fires. **Corrections branch 0 of 5.** Output
  `PAPER_DRAFT_v9.md`; `PAPER_DRAFT_v8.md` marked SUPERSEDED, corrections block closed and frozen at
  **zero**. Ledger unchanged at **130 rows, 48 keeps**; `make_index.py --check` clean.
- **TWO CONSECUTIVE DRAFTS RETIRE WITH AN EMPTY CORRECTIONS BLOCK, a first for this project.** v8 went
  out of date by being **behind**, not wrong. Of the nine intervening experiments, three *strengthen*
  a v8 statement (E71 on §13 item 5, U37 arm B on §11 Result 10, U38 arm A on §9.5), one *unblocks* a
  line v8 lists as blocked (E72x on §13 item 11), one *repairs a ledger row* without moving a ruling
  (the U34 repair, recorded in v9 Appendix B as correction **L1**, a correction to the ledger that
  never reached a draft), and none contradicts a sentence in it.
- **THE CYCLE'S OUTPUT IS A SECTION, NOT A SENTENCE. v9 §8.10 is new and it is the draft's most
  transferable material.** Containment: where an item sits inside its conditioning base, the base's
  behaviour — not the item's — decides the sign. It has a closed form (a gap flips exactly when the
  group's advantage in the conditioning behaviour exceeds its advantage in the item, on the log-ratio
  scale), a measured domain (**41 of 41** where containment is exact, **12 of 18** where it is not),
  and three independent confirmations in three frames (U36 micro-registered, E70 country-accidental,
  E72 country-registered-continuous).
- **FOUR RULES ADOPTED**, each named to the experiment that forced it: **B29** (a non-computable
  within-country share is named unenforceable with its qualifying-economy count, never passed — item
  25.1, from U37), **B30** (detect the coding scheme, print the observed value set, compute the drop
  reason per cell; a harness declaration is evidence, not authority — items 25.2 + 27.5, from the
  `emp_in` mask defect and U38 arm A), **B31** (where the mechanism is continuous the registered
  primary must be continuous; a class-crossing count is a declared lossy summary — item 27.3, from
  E72), **B32** (name the family by the mapping the ledger uses, not by a syntactic rule — item 27.6,
  from U38 claim B). Plus the **B18.2 addendum**: a worked example in both directions and the standing
  four-number requirement (item 27.1).
- **ITEMS DISCHARGED BY THIS CYCLE:** 25.1 (→ B29), 25.2 (→ B30), 26.2 (→ v9 §11 Result 7 and §13 item
  5, restated over all 429 columns / 281 cells), 27.1 (→ B18.2 addendum), 27.3 (→ B31, and v9 §14 item
  1 carries the re-registration owed), 27.5 (→ B30), 27.6 (→ B32, and v9 §14 item 6 carries the
  re-registration owed).
- **ITEMS CARRIED FORWARD, unchanged and still live:** **26.1** (the containment screen, now to be
  re-registered on the continuous statistic — v9 §14 item 1), **26.3** (`fin25e4a` parked under B15
  until the `e4` block is identified — v9 §14 item 4), **27.2** (the Program 7 opening on `con30a`–
  `con30h` against both `internet` and `g20_any`; the seven columns sharing the unidentified 84.40pp
  base stay off-limits — v9 §14 item 3), **27.4** (the three counter-moving items reading stronger on
  their own base, parked under B26, to be re-registered scoring |r| toward the claim's sign — v9 §14
  item 2).
- **A COVERAGE-INSTRUMENT FACT THE NEXT CYCLE SHOULD NOT MISREAD.** `coverage.py` now reports country
  **147 of 429 (34%)** and micro **107 of 192 (56%)**, against **133 / 97** in the 2026-09-10 wrap-up
  — a jump of 14 country columns and 10 micro columns with **no new column analysed**. The detector
  reads `findings.tsv` and `RESEARCH_LOG.md`, and E72x and U38 named large numbers of columns in the
  log. **The coverage percentage measures what the ledger has written about, not what it has tested**,
  and a future B2 breadth argument may not lean on a percentage that a mapping pass moved.
- **B17.** Not due and not payable — a distillation cycle registers no experiments of any stream. Last
  paid **2026-09-10** by U38, one cycle early and for exactly this reason. **Next due 2026-09-13.**
- **B2 / B3.** Not engaged (no hypothesis chosen). The B3 state carried forward is unchanged: the
  `U28x → U32 → U38` chain stands at **3 of 3 — the next experiment touching the `fin22a` defect must
  jump** — and the U33 chain remains at its cap.
- **B26.** Declared in advance and honoured: this cycle wrote no status for any existing finding. The
  rewrite reports the nine experiments' statuses as `findings.tsv` carries them and re-rules nothing.
- **B18 state after this cycle. Counter RESET at experiment count 130** (2026-09-11). **Corrections
  branch 0 of 5** against `PAPER_DRAFT_v9.md`. **Count branch 0 of 10.** Under B18.2 the next cycle's
  arithmetic is **count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire**: the next cycle is a
  normal three-slot cycle, and under B17 it **must carry a micro experiment** (due 2026-09-13).

## Addendum (2026-09-12, from the E73x/E73/U39 cycle)

- **B18 did NOT fire and the arithmetic is stated as four numbers** (the standing requirement):
  **count 0** (counter reset at experiment count 130 on 2026-09-11) · **budget 2** · **sum 2** ·
  **threshold 10** → `2 < 10`, does not fire; corrections **0 of 5** against `PAPER_DRAFT_v9.md` at
  the gate. Normal cycle: **E73x** (`exploratory`), **E73** (`discard`), **U39** (`discard`, pays
  B17). Ledger now **133 rows, 48 keeps**.

- **PROGRAM 7 IS OPEN.** Item 27.2 executed. The `con30a`–`con30h` block is a **multi-select battery**
  (eight shares summing per economy to a median of **459.26**), 2024-only, levels on **60**
  developing-panel economies and shares on **12–59**. `con30f` is excluded by the registered G4 rule
  at 12. The parallel `con31*`/`con32*` blocks sit on a **different denominator** (near `1 - internet`)
  and were named and left out under B20.

- **v9's PAYMENT-AND-LIABILITY BOUNDARY SURVIVES ITS FIRST OUTSIDE TEST, and earns no status doing
  it.** `min r_w` over the block is **−0.072** against a counter-moving bar of −0.30, and the full
  gate set returns **NONE**. Block mean **+0.182 / +0.188** is positive as registered but below the
  `|r| >= 0.30` association bar, so E73 is a `discard` and the confirmation is one instance, not a
  promotion. BH rejects **0 of 7**; nearest miss `con30e_s` at p_boot 0.0240 against critical 0.0143.

- **NEW ITEM 28.1 — A CORRECTION IS OWED AGAINST `PAPER_DRAFT_v9.md`, the first against any draft
  since v7, and the corrections branch moves to 1 of 5.** v9 states **"the consumer-protection battery
  is asked of internet users"** in three places: the headline list item 4, the §13 breadth discussion,
  and **§13 item 11**. U39 rejects it at respondent level. Every internet user **is** asked (median
  `|B \ A| / |B|` = **0.0000**) but the asked set is **strictly wider** — a median **6.3%** of those
  asked are not internet users, and the weighted asked-set share exceeds the `internet` column by
  **+3.54pp** at the median (p90 8.44, max **+22.03pp**, Zimbabwe 53.67 against 31.64). **Registered
  form of the correction owed at the next distillation:** `internet` is the module's **published
  denominator** (the `_s` column divides by it, which is why `level / share` returned it at 0.000pp)
  and a **lower bound on who was asked**; the questionnaire filter is **not identified by any column
  in the micro file**. **E73 is unaffected** — its object is the published share, whose denominator is
  `internet` by construction — and so is any statement about the `_s` columns; what changes is every
  statement about *whose* answers they summarise.

- **THE GENERALISABLE LESSON, and the cycle's methodological finding: an arithmetic identification of
  a NUMBER cannot identify a SET.** `level / share` recovers whatever the publisher divided by. Where
  the publisher's denominator and the questionnaire's filter differ, the arithmetic returns the former
  at **0.000pp** and says nothing about the latter — here the number matched to a fraction of a
  percentage point while the set missed by up to 22. Candidate rule for the next distillation, stated
  so it can be adopted or rejected on its merits: **a base recovered by aggregate arithmetic is a
  DENOMINATOR claim and may not be worded as a SAMPLE claim until a respondent-level set test has been
  run.** E70x's and E72x's identifications of `fiaccount_t_d`, `1-fiaccount_t_d` and `fin32` bases are
  in the same position and have **not** been set-tested.

- **NEW ITEM 28.2 — `con16` is asked of `con14 == 1`, and five of the six unidentified columns share
  ONE asked set.** `con16`'s asked set matches the `con14 == 1` set at median J **1.0000** (p10
  0.9970, min 0.9904, 75 economies) — an exact within-block skip. `con11`, `con12`, `con14`, `con17`,
  `con18` share one asked set at pairwise J **0.9747–0.9950**; **`con16` is apart from every one of
  them at 0.8224–0.8350** and should be removed from the "seven columns sharing one base" description
  the agenda has carried since 2026-09-10. The **outer** filter is still unidentified (best candidate
  `1-con23` at median J 0.8655–0.8721, 0 of 5 clearing 0.95), so **the columns stay off-limits** —
  but "unidentified" is now "unidentifiable from this file", which is a stronger and more useful
  statement.

- **NEW ITEM 28.3 — CONTAINMENT HAS ITS FIRST OUT-OF-SAMPLE CONFIRMATION AND IT IS LARGE.** E73's
  registered SECONDARY 1: dividing each `con30` item by its own conditioning base cuts the mean
  `|r_w|` against that base from **+0.848** to **+0.237**, a fall of **+0.610** against a registered
  bar of **0.20**, with **all seven items falling and none rising** (d −0.472 to −1.107). v9 §8.10 was
  built on `fin17`, `fin22`, `fin24` and the micro access-absorption ruler; `con30` contributed
  nothing to it and its base is **connectivity, not a financial behaviour**. Owed at the next
  distillation: §8.10 should state that containment is **arithmetic rather than financial**, with this
  as the out-of-sample case.

- **NEW ITEM 28.4 — B32's FAILURE MODE RECURRED ONE CYCLE AFTER B32 WAS ADOPTED, and the near-miss is
  the lesson.** U39's registered qualifying rule (`|A u B| >= 100`) admitted **65 economies that never
  fielded the module** — `|A| = 0` exactly, **46.4% of its own denominator** — dragging the median
  Jaccard from 0.9363 to 0.7738. **The verdict survives the repair** (0.9363 is still below the 0.95
  bar, on 8 of 8 items), so nothing was at stake, **which is exactly when this should be recorded**.
  Candidate amendment: B32 currently governs how a family is *named*; it should extend to the
  **qualifying rule**, which is a family definition wearing a different hat. A gate written on the
  UNION of two sets cannot distinguish "the module was fielded and the sets differ" from "the module
  was never fielded"; a gate on the union must be accompanied by a gate on **each arm**.

- **NEW ITEM 28.5 — B30 needs one sentence it does not currently have.** The diagnostic written to
  honour B30 contained a B30 clause-1 slip: it detected the observed value set correctly and then
  mapped `[0, 1]` to affirmative = **0**, inverting every `binary01` candidate. **The affirmative code
  is 1 under BOTH schemes**, so an inverted mapping is **silent on `binary12` and loud on
  `binary01`** — the file's *minority* scheme is the only one that complains. Owed: B30 should say
  that detecting the scheme and getting the **direction** right are two obligations, not one, and that
  the majority scheme will not warn you.

- **B2.** The cycle's thin cell was the **`con` module**, **14 of 133 country columns used = 10.5%**
  and **1 of 52 micro = 1.9%** — the largest block in the file and the thinnest by ratio. The B2
  argument was deliberately made on module counts rather than on `coverage.py`'s headline percentage,
  which the 2026-09-11 addendum showed a mapping pass can move without testing anything. **B20/B14/B16
  were not engaged by construction**: every `con` column reports in 2024 only.

- **B17.** **PAID 2026-09-12** by U39, one cycle early again (nominally due 2026-09-13). **Next due
  2026-09-15.**

- **B3.** E73x/E73 and U39 all take subject parent **E72x** (item 27.2); design ancestors E49/E70 and
  U38 respectively. Both branches now stand at **position 2 of the cap of three**, counting the
  exploratory-plus-registered pair as one position per the 2026-09-10 precedent. **The `con`-base
  subject reaches its cap after ONE more experiment on either branch.** The `U28x → U32 → U38` fin22a
  chain was deliberately **not** touched and remains at 3 of 3, so agenda item 27.6's re-registration
  is still owed and still needs a lineage jump.

- **B26.** Declared in advance and honoured. E73 ruled eight items that had never been ruled, so every
  cell was a first ruling; **no existing status was moved by any experiment this cycle.** The one
  standing statement the cycle *does* move — v9's "asked of internet users" — is moved **downward**, by
  a registered rejection, which is the direction B26 permits.

- **ITEMS CARRIED FORWARD, unchanged and still live:** **26.1** (the containment screen re-registered
  on the continuous statistic — note that E73's SECONDARY 1 is a continuous containment test and
  **passed**, which strengthens the case for the re-registration rather than discharging it),
  **26.3** (`fin25e4a` parked under B15), **27.2** (PARTLY DISCHARGED — the `con30*` screen is run;
  the seven columns on the unidentified base are now six-plus-`con16` and stay off-limits), **27.4**
  (the three counter-moving items reading stronger on their own base, parked under B26), **27.6**
  (U38's Claim B re-registration on U34's `COUNTRY_TWIN` map — **blocked by B3 until the fin22a chain
  jumps**).

- **B18 state after this cycle.** **Corrections branch 1 of 5** — the first non-empty block since v7,
  opened by item 28.1. **Count branch 3** (E73x, E73, U39), against the reset at experiment count
  **130**. Under B18.2 the next cycle's arithmetic is **count 3 · budget 2 · sum 5 · threshold 10 →
  does NOT fire**: the next cycle is a normal three-slot cycle.

## Addendum (2026-09-13, from the E74/U40 cycle)

- **B18 did NOT fire and the arithmetic is stated as four numbers** (the standing requirement):
  **count 3** (E73x, E73, U39, against the counter reset at experiment count 130 on 2026-09-11) ·
  **budget 2** · **sum 5** · **threshold 10** → `5 < 10`, does not fire; corrections **1 of 5**
  against `PAPER_DRAFT_v9.md` at the gate. Normal cycle, **two** experiments rather than three, both
  heavy: **E74** (`discard`), **U40** (`keep`, pays B17). Ledger now **135 rows, 49 keeps**.

- **NEW ITEM 29.1 — "ACCESS CONVERGES, USE DIVERGES" IS NOT MERELY ABSENT WITHIN COUNTRIES; THE TWO
  MOVES EXCLUDE EACH OTHER.** E74 registered the **excess joint share**
  `phi = P(narrow access gap AND widen usage gap) − P(narrow)·P(widen)` over 2014→2024, sign
  registered POSITIVE, bar +0.10. It came back **−0.1831 unweighted / −0.1365 weighted**, bootstrap
  **[−0.1982, −0.1598]**, **negative on all five axes**, pp twin agreeing 5 of 5. Among economies that
  narrowed the access log-odds gap, the share widening the usage gap is **3.2% / 8.3% / 9.7% / 16.7% /
  21.1%** (laborforce / age_cat / gender / education / income) against **73.1–95.5%** among those that
  did not — **57% to 92% of the arithmetic maximum exclusion**. Registered alternative (ii) occurred.
  This is a **within-country co-occurrence** statement (B22) and may not be worded as a cross-economy
  association.

- **NEW ITEM 29.2 — A FIFTH CONTAINMENT CONFIRMATION IS AVAILABLE AND IT IS THE FIRST ON A GAP
  TRAJECTORY. It needs a fresh registration (B31/B26) and is NOT claimed.** E74's post-hoc addendum:
  the two gap changes co-move at **r_u +0.854 to +0.927** (r_w +0.663 to +0.950, same-sign share
  83.9–91.7%), and the usage level sits at or below the access level in **100.0%** of economy × wave
  cells in both subgroups in 2014/2017/2021 and **99.2–100.0%** in 2024. `PAPER_DRAFT_v9.md` §8.10 was
  built on **levels** (`fin17`, `fin22`, `fin24`, the micro access-absorption ruler) and confirmed by
  U36, E70, E72 and E73's SECONDARY 1. **Registered form for a later cycle:** *containment governs
  within-country gap TRAJECTORIES as well as levels, so "access converges while use diverges" cannot
  be a within-country pattern wherever the usage margin is contained in the access margin.* Owed at
  the next distillation if and only if that registration passes.

- **NEW ITEM 29.3 — E31's USAGE-DIVERGENCE DIRECTION IS DEMOTED, under the B26 asymmetry declared
  before the run.** E31 put on record that the population-weighted mean log-odds usage gap widened on
  **income (+0.100)** and **education (+0.056)** over 2014→2024. On the economy-count statistic E34
  later promoted to primary, the share of economies widening is **48.3%** and **56.5%** — and **no
  axis reaches 60%** (gender 46.8, income 48.3, education 56.5, age_cat 35.5, laborforce 43.3). This
  is a **correction to the LEDGER, not to the draft**: `PAPER_DRAFT_v9.md` retired the
  "access converges, use diverges" motif in v3 and carries no live statement E74 contradicts, so the
  corrections branch does **not** move on E74's account. *Not a replication failure:* E31's access
  shares are 2011→2024 and E74's are 2014→2024, different statistics on different windows.

- **NEW ITEM 29.4 — ITEM 28.1's CANDIDATE RULE IS ESTABLISHED, AND THE ARITHMETIC DEVIATION CARRIES
  NO INFORMATION ABOUT THE SET.** U40 set-tested E72x's three financial base identifications at
  respondent level across 14 items. The family E72x matched **worst** — `1 − fiaccount_t_d`, the
  unbanked, at **0.287–0.729pp** — is the **only** one that set-identifies on every item (Jaccard
  exactly **1.0000** in all **57** economies). The two matched at **exactly 0.000pp** contain the
  design's best cell (`fin34a`/`fin34b` at 1.0000) and its worst (**`fin34c` at 0.4066**). Family A
  (`fin5`, `fin6`, `fin9a`, `fin9b`) reads **0.9103–0.9195**. **Adopt as written at the next
  distillation:** *a base recovered by aggregate arithmetic is a DENOMINATOR claim and may not be
  worded as a SAMPLE claim until a respondent-level set test has been run.*

- **NEW ITEM 29.5 — A SECOND CORRECTION IS OWED AGAINST `PAPER_DRAFT_v9.md`; the corrections branch
  moves to 2 of 5.** Item 28.1 targets the sentence *"the consumer-protection battery is asked of
  internet users"*. **Item 29.5 targets a different and more consequential sentence:** §13 item 13's
  methodological recommendation that *"a module's conditioning base can be recovered arithmetically,
  from levels alone, without any document — the cheapest general tool the project has found"*, and
  §1's *"has had its conditioning base recovered by arithmetic"* (line 177). **Registered form of the
  correction:** the method recovers a **denominator**, and two of the four bases it has recovered are
  **not** the asked set. It remains cheap and remains worth running; what it produces is a
  **hypothesis about a set**, testable only in the micro file, and the draft must say so wherever it
  recommends the method.

- **NEW ITEM 29.6 — THE MISS RUNS IN BOTH DIRECTIONS, which U39 alone could not show.** `leak_out` is
  **0.0000 on all 14 items** while `leak_in` is **0.0805–0.0897** (Family A) and **0.5934**
  (`fin34c`): the asked set is a strict **SUBSET** here, where `con30`'s was a strict **SUPERSET** of
  `internet`. A median **8.05–8.97% of FI-account holders are never asked** `fin5`/`fin6`/`fin9a`/
  `fin9b`, and a median **59.34% of wage receivers are never asked** `fin34c`. **An arithmetic base
  can be too wide or too narrow and the arithmetic looks identical in both cases.** Respondent-level
  status of the ledger's four arithmetic bases, for the record: `1 − fiaccount_t_d` **EXACT**;
  `fin32` **EXACT on `fin34a`/`fin34b`, FAILS on `fin34c`**; `fiaccount_t_d` a correct **upper
  bound**; `internet` a correct **lower bound**.

- **NEW ITEM 29.7 — CANDIDATE RULE B33: B31 names the statistic and does not name the AGGREGATOR.**
  U40's registered primary is a **median across items**, and a median is a **rank** aggregator. The
  same 14 numbers read median **1.0000** (registered, passes), mean **0.9333**, minimum **0.4066**,
  **9 of 14** items above the bar, and **711 of 1,041 item × economy cells = 68.3%** with a cell-level
  p10 of **0.7751**. The primary reads 1.0000 while **330 of 1,041 cells** are below the bar.
  **Proposed B33:** *where a primary aggregates cells, the registration must state the aggregator and
  print at least one magnitude-sensitive companion (mean, minimum, or the cell-level pass share)
  beside it; a rank aggregator alone may not carry a keep.* This is B31's own failure mode one rung
  up — a median over cells masks a minority of failures exactly as a class-crossing count masks a
  continuous shift. Nothing was at stake (the per-family split is reported in full and the verdict
  stands as run, per the U38/B32 precedent), which is when a rule of this kind should be adopted.

- **NEW ITEM 29.8 — TWO ASKED SETS ARE UNIDENTIFIABLE FROM THE MICRO FILE, and the hunts are on
  record so they are not repeated.** Family A: `account_fin == 1` at **0.9103/0.9195** BEATS all four
  alternatives (`account == 1` 0.8334/0.8504; `account_fin & not account_mob` 0.5851/0.6119;
  `dig_account` 0.5271/0.5563) — `fiaccount_t_d` is the **right** base and a correct upper bound, and
  the filter removing the last ~9% is not in the file. `fin34c`: `fin32 == 1`, `fin34a`'s own asked
  set and `fin33` answered all read **0.4066**, `fin32` answered 0.0929, `fin33 == 1` 0.0436,
  `receive_wages == 1` 0.0039 — **unidentifiable**, the same shape U39 reached on `con16`'s outer
  filter. Item 28.2's phrasing applies: *"unidentified" is now "unidentifiable from this file"*.

- **ITEM 28.4's REPAIR EXECUTED AND IT MATTERED.** U40 gated **each arm** (`|A| ≥ 30` AND `|B| ≥ 30`)
  rather than U39's union. The per-arm drop counts are not interchangeable: Family A loses **42–50
  economies to the A arm and ZERO to the B arm**; Family B loses **83 to A and 28 to B**, all 28 also
  failing A. The candidate amendment of item 28.4 — *a gate on the union must be accompanied by a gate
  on each arm* — should be folded into **B32** at the next distillation.

- **B2.** The cycle's thin cell was the **`pan_grp` demographic frame family**, named with its
  thinness statistic as the 2026-08-28 obligation requires: **`group == "laborforce"` at 3 ledger
  mentions**, the thinnest of the seven country frames, with `education` and `age_cat` at **5** each,
  against `income` at 42. `coverage.py` reports **0 untouched country families and 0 untouched micro
  families**, so no empty cell was available.

- **B17.** **PAID 2026-09-13** by U40, two cycles early (nominally due 2026-09-15). **Next due
  2026-09-16.**

- **B3.** E74 subject parent **E31**, design ancestor **E34**; chain **E31 → E74**, position **1 of
  the cap of three**. U40 subject parent **U39**, design ancestor **U39**, and it takes **position 3**
  on the `E72x` base-identification chain (`E72x → {E73x/E73, U39} → U40`). **THAT CHAIN IS NOW
  CAPPED.** Declared in the pre-registration, before the answers: **no experiment in the next cycle
  may descend from E72x, E73, U39 or U40 on the base-identification subject** — the branch must jump.
  The `U28x → U32 → U38` `fin22a` chain remains at 3 of 3 and untouched, so **item 27.6 is still owed
  and still needs a lineage jump**; with two capped chains the next cycle's micro slot must come from
  somewhere else entirely.

- **B26.** Declared in advance on E74's SECONDARY 2 and honoured: it wrote a **demotion** (item 29.3)
  and could not have written a promotion. U40 ruled 14 pairs that had never been set-tested, so every
  U40 cell was a first ruling and B26 was not engaged there.

- **ITEMS CARRIED FORWARD, unchanged and still live:** **26.1** (the containment screen re-registered
  on the continuous statistic — now with a **second** strengthening case, E74's trajectory evidence,
  alongside E73's SECONDARY 1), **26.3** (`fin25e4a` parked under B15), **27.2** (partly discharged),
  **27.4** (the three counter-moving items on their own base, parked under B26), **27.6** (blocked by
  B3, and now doubly so), **28.1/28.2/28.3/28.5** (all live; 28.4 is folded into item 29.x above).

- **B18 state after this cycle.** **Corrections branch 2 of 5** (items 28.1 and 29.5). **Count branch
  5** (E73x, E73, U39, E74, U40), against the reset at experiment count **130**. Under B18.2 the next
  cycle's arithmetic is **count 5 · budget 2 · sum 7 · threshold 10 → `7 < 10`, does NOT fire**: the
  next cycle is a normal cycle.

## Addendum (2026-09-14, from the E75/E76 cycle)

- **B18 did NOT fire and the arithmetic is stated as four numbers** (the standing requirement):
  **count 5** (E73x, E73, U39, E74, U40, against the counter reset at experiment count 130 on
  2026-09-11) · **budget 2** · **sum 7** · **threshold 10** → `7 < 10`, does not fire; corrections
  **2 of 5** against `PAPER_DRAFT_v9.md` at the gate. Normal cycle, **two** experiments, both
  `discard`: **E75** and **E76**. Ledger now **137 rows, 49 keeps**.

- **NEW ITEM 30.1 — AGENDA ITEM 26.1 IS DISCHARGED, AND THE ANSWER SPLITS THE MECHANISM FROM THE
  EFFECT.** E75 re-registered containment on the continuous statistic across a 3-anchor × 4-wave
  grid. `rho_mech` — the correlation between how aligned a pair's base is with the anchor and how
  much the item loses on division — is **POSITIVE in 12 of 12 cells on BOTH lenses**, BH rejecting
  **9 of 12** at q = 0.10. The registered **bar** of +0.30 is missed in one fresh cell
  (`g20_any@2021`, `r_u` **+0.293**, short by **0.007**) and three of four registered conditions
  fail, so it is a **DISCARD as registered** and under B31 the mechanism reading is post-hoc and
  earns nothing. **Owed at the next distillation:** `PAPER_DRAFT_v9.md` §8.10 may keep its
  *mechanism* sentence and must **not** claim the *effect* generally — see item 30.2.

- **NEW ITEM 30.2 — §8.10's EFFECT IS A PROPERTY OF THE PAIRS THE 2024 FILE ADDS, AND THIS IS A
  THIRD CORRECTION OWED; the corrections branch moves to 3 of 5.** E75's SECONDARY 1 (mean fall in
  alignment among already-aligned pairs) is **positive — the wrong sign — in three fresh cells** and
  passes in only 3 of 8. The unregistered addendum locates it: of 2024's **51** eligible pairs,
  **37 report in no earlier wave**, and **18 of the 39** aligned pairs carrying SECONDARY 1 at 2024
  are `con*` columns that exist only in 2024. Restricted to the **six** pairs 2017 and 2024 share,
  2024 itself reads **−0.096** and would **fail** the bar, while the pairs 2024 **adds** read
  **−0.296** with 89% passing; 2017's own reading of those same six is **+0.048**. **Registered form
  of the correction:** wherever the draft says dividing by the base *reduces* alignment as a general
  property, it must say that the general property is the **mechanism** (the direction of the shift
  tracks the base's own alignment) and that the measured **size** of the fall is carried by the
  consumer-protection block the 2024 file adds.

- **NEW ITEM 30.3 — CANDIDATE RULE B34: B20 holds the DENOMINATOR fixed; nothing holds the FAMILY
  fixed.** E75's grid confounds "earlier wave" with "a much smaller subset of the `_s` class": 9 of
  2017's 10 pairs and 14 of 2021's 15 survive into 2024, so the sets are **nested**, but 2024 adds
  37 the earlier waves cannot contain. **Proposed B34:** *an all-cells or all-waves design whose
  cells are populated by a rule must report, in the registration, whether the rule selects the same
  members in every cell — and where it does not, either fix the family to the intersection or declare
  in advance that the cells are not comparable.* This is B20's argument one level up, and E75 is the
  first design in the ledger whose cells were populated by a coverage rule rather than fixed by hand.

- **NEW ITEM 30.4 — E64's ALL-WAVES REJECTION *WAS* A DENOMINATOR ARTIFACT, AND E76 CANNOT CLAIM IT.**
  On the conditioning base the ledger itself declared for each item, the registered primary passes
  **9 of 9 fresh pre-2024 cells on both lenses** (12 of 12 with the peeked 2024 cells), BH rejecting
  **15 of 15**. On the **same fixed economy sets** the conditional reading is more negative than
  E64's published level in **12 of 12 cells on both lenses**, mean shift **−0.348 / −0.369**; level
  cells clearing −0.30 on both lenses **6 of 12**, conditional cells **12 of 12**. The registered
  falsification leg is clean — **0 of 19** aligned control cells enter the counter-moving band. **It
  discards on ONE item and TWO gates:** `fin22d` @2014 retains its sign under G6 and loses **55% of
  its magnitude** (E4 retention **0.45**, largest LOO **China +0.137**, China largest in all four
  `fin22d` cells), and `fin22d` @2017's interval reaches **[−0.823, +0.002]** at `p_boot` 0.051,
  failing by **0.002**. `fin34c` and `fin32_n33_34c` fail nothing (E4 retention 0.97–1.07,
  `p_boot` 0.000 in all six fresh cells). **E47, E57 and E61 keep their current status** and no
  status was invented after the fact.

- **NEW ITEM 30.5 — THE RE-REGISTRATION THAT SHOULD FOLLOW, named now so it is not lost.** E76's
  failure is confined to `fin22d` and is diagnosable: it is a **China** result at 2014. Register, on
  a statistic named in advance, the **two-item** family `fin34c`/`fin32` and
  `fin32_n33_34c`/`fin32_n33` with `fin22d` excluded **by the stated E4 reason, not by its answer**,
  and the same conditional all-waves bar. That family has already passed every registered condition
  in every cell, so the re-registration is a **wording** question and must be treated as one: it may
  not be run as though its answer were unknown. **The honest alternative — and the preferred one —
  is to leave E76 as run and carry item 30.4 into the draft as a DISCARD whose substance is recorded.**

- **NEW ITEM 30.6 — E62's PRIVATE-PAYER CONCLUSION DOES NOT SURVIVE THE DENOMINATOR CHANGE, and it
  earns nothing here.** `fing2p_cash` — E62's `independent` government-payer item — is
  **counter-moving on both lenses in all three of its waves** on its own base (−0.446/−0.536,
  −0.321/−0.520, −0.408/−0.481) against level readings of −0.051/−0.006, +0.009/−0.109,
  −0.200/−0.154. It was registered as a **declared secondary on a discarded item**, so it produces
  nothing; it needs a fresh registration, and the claim at stake is E62's sentence *"the
  counter-moving cash pattern is a property of PRIVATE payers and does NOT extend to the GOVERNMENT
  payer."*

- **NEW ITEM 30.7 — A PRE-REGISTERED "KNOWN PASS" FIGURE DID NOT REPRODUCE, and the reason is the
  COLUMN.** E76 declared `fin34c`'s 2024 conditional reading as **−0.605 / −0.696** from item 27.4;
  it recomputes to **−0.773 / −0.735**. Item 27.4's figure is E72's reading of the published
  **`fin34c_s`** on **30 economies at Kish neff 3.8**; E76 constructs `fin34c / fin32` on **71
  economies at neff 7.2**, and the 30 carry 70.8% of the 71's adult population. Same class, same
  sign, **0.168 / 0.039** apart. This is `HARNESS_V2_NOTES` item 10's ruling — *the `_s` twins are
  different items* — **measured for the first time**, and it means **every agenda entry quoting an
  `_s` reading as if it were the item conditionalised is quoting a different column.** Item 27.4's
  `fin31d` entry (−0.730/−0.713) is in exactly that position and `fin31d`'s true conditional twin is
  **not identified** (the only candidate base is the anchor itself). Owed: item 27.4 should be
  restated with the column named beside every number.

- **ITEM 27.4 IS DISCHARGED** (by E76, in the negative as registered but with its substance recorded
  as item 30.4) **and ITEM 26.1 IS DISCHARGED** (by E75, likewise). `PAPER_DRAFT_v9.md` §14 items 1
  and 2 are both closed.

- **`fin43c`'s BASE IS UNIDENTIFIABLE FROM THE FILE, recorded so the hunt is not repeated** (item
  29.8's precedent). Containment against the only candidate `fin43a` holds in **1% / 8% / 14% / 13%**
  of economies at 2014/2017/2021/2024.

- **B2.** The cycle's thin cell was the **conditional / own-base reading in waves other than 2024**,
  named with its thinness statistic: **0 of the ledger's 6 own-base readings** (E57, E61, E62, E70,
  E72, E73) tests any wave before 2024. Both experiments landed there. The secondary cell was the
  **ANCHOR**: **0 of 10** four-way-screen primaries had ever used anything but `g20_any`, and E75
  adds `account_t_d` and `save_any_t_d` as primaries. `coverage.py` reports 0 untouched country
  families and 0 untouched micro families, so no empty cell was available.

- **B17.** **NOT DUE and NOT PAID.** Last paid 2026-09-13 by U40; **next due 2026-09-16**. The reason
  no micro slot ran is recorded in the pre-registration: both live micro lineages are capped
  (`E72x` by U40, `U28x → U32 → U38` at 3 of 3 with item 27.6 still blocked). **The next cycle must
  carry a micro experiment, and it must open a new micro subject.**

- **B3 — FOUR CHAINS ARE NOW CAPPED AND THE NEXT CYCLE HAS NONE LEFT.** E75 took position **3 of 3**
  on `E70 → {E72x/E72} → E75` and E76 took position **3 of 3** on `{E47/E57/E61} → E64 → {E65, E76}`.
  Together with the already-capped `E72x` base-identification chain and the `U28x → U32 → U38`
  `fin22a` chain, **no unc apped lineage remains in either stream**. This was declared in the
  pre-registration before any answer. **The next cycle must open a new subject on both slots.**

- **B26.** Declared in advance and honoured on both branches. E75's only already-ruled cell was
  PEEKED and excluded by construction. E76 re-ruled E64's cells on a **different statistic** with the
  asymmetry declared — it could write a demotion and not a promotion on a 2024 cell — and it wrote
  neither: the verdict rests only on the nine fresh cells and **no standing status moved.**

- **B33 (candidate rule 29.7) was adopted voluntarily for this cycle** and is recommended for
  adoption: E75 printed mean, median, minimum, maximum and the pair-level pass share beside every
  aggregate, and the companions did real work — `save_any_t_d@2024` reads mean **−0.170** and median
  **+0.004**, so the mean and the median of that cell disagree about the sign of the effect.

- **ITEMS CARRIED FORWARD, unchanged and still live:** **26.3** (`fin25e4a` parked under B15),
  **27.2** (partly discharged), **27.6** (blocked by B3, doubly), **28.1 / 28.2 / 28.3 / 28.5**,
  **29.1 / 29.2 / 29.3 / 29.5 / 29.6 / 29.7 / 29.8**. Note that **29.2** (containment on gap
  trajectories) is now the **only** live containment item that has not been registered, and E75's
  result narrows what it may claim: the mechanism, not the effect.

- **B18 state after this cycle.** **Corrections branch 3 of 5** (items 28.1, 29.5, 30.2). **Count
  branch 7** (E73x, E73, U39, E74, U40, E75, E76), against the reset at experiment count **130**.
  Under B18.2 the next cycle's arithmetic is **count 7 · budget 2 · sum 9 · threshold 10 → `9 < 10`,
  does NOT fire**: the next cycle is a normal cycle, and the one after it fires on the count branch
  unless a distillation intervenes.

## Addendum (2026-09-15, from the E77x/E77/U41 cycle)

- **B18 did NOT fire and the arithmetic is stated as four numbers** (the standing requirement):
  **count 7** (E73x, E73, U39, E74, U40, E75, E76, against the counter reset at experiment count 130
  on 2026-09-11) · **budget 2** · **sum 9** · **threshold 10** → `9 < 10`, does not fire; corrections
  **3 of 5** against `PAPER_DRAFT_v9.md` at the gate. Normal cycle, **three** experiments — checked
  against both formulations of the rule before registering, since three carries the count to 10 and
  B18.1's superseded wording forbade carrying it *past* the threshold, which 10 does not do.
  **E77x** (`exploratory`), **E77** (`discard`), **U41** (`discard`, pays B17). Ledger now **140 rows,
  49 keeps**.

- **NEW ITEM 31.1 — PROGRAM 7's LARGEST REMAINING BLOCK IS OPENED AND IDENTIFIED: `con31`/`con32` are
  the OFFLINE ARM of `con30`.** E77x's arithmetic: `con30` divided by **`internet`** at a median
  deviation of **0.11–1.16pp** across all eight letters (11.96–62.10pp against every other candidate);
  `con31` and `con32` divided by **`1 − internet`** at **3.91–11.29pp** and **4.45pp**. Containment
  holds — `con30L ≤ internet` in 95.0–100% of economies, `con31L ≤ 1 − internet` in 96.7–100%. Both
  arms are multi-select (per-economy letter sums: `con30` median 246.82, `con31` 64.17, `con32`
  21.87). `con31` and `con32` are close to one instrument (letterwise `r` **+0.478 to +0.990**);
  `con32` alone is not internally coherent (within-block pairwise `r` median **+0.161**, min −0.307).
  Per item 29.4 all of this is a **denominator** statement and none of it says who was asked.

- **NEW ITEM 31.2 — THE REGISTERED PREDICTION MISSED 16 OF 16, AND THE REASON IS CONTAINMENT READ
  BACKWARDS. This needs a fresh registration and is NOT claimed.** E77 predicted in advance that all
  sixteen `con31`/`con32` levels would read `counter-moving` against `g20_any` because a `con31` level
  is the share of adults who are *offline and endorse the item*. **None did** — 11 `independent`, 5
  `mixed-lens`, 0 clearing −0.30 on both lenses. Post-hoc: the denominator term is as predicted at
  `corr(1 − internet, g20_any)` **−0.494 / −0.264**, but `corr(con31L/(1 − internet), g20_any)` is
  **POSITIVE on all eight letters weighted, +0.299 to +0.435**, and the two cancel. **Dividing by a
  NEGATIVELY-aligned base moved every correlation UP by +0.45 to +0.76; dividing `con30` by its
  POSITIVELY-aligned base `internet` (+0.494) moved every correlation DOWN, from levels of
  +0.424…+0.602 to conditionals of +0.001…+0.484.** E75's mechanism was registered and measured only
  on positively-aligned bases. **Registered form for a later cycle:** *the shift a conditional reading
  produces is signed by the base's own alignment with the anchor, and on a negatively-aligned base the
  published level is the one that looks null.* Blocked today by B3 — the containment chain is capped —
  and post-hoc in any case.

- **NEW ITEM 31.3 — A FALSIFICATION LEG FIRED FOR THE FIRST TIME IN THE LEDGER AND IT SAVED A WRONG
  CLAIM.** E77's leg 2 required the two arms to carry comparable instruments: **4.19 selections per
  online respondent against 1.63 offline, median ratio 2.52** against a bar of 2.00, with only **18 of
  60 economies (30.0%)** inside it. The primary had passed at exactly its registered need (6 of 8, BH
  6 of 8, bootstraps clean, G6/E4 0.69–0.98), so **without the leg this cycle would have logged a keep
  asserting that connected adults report more digital risk** — on two arms that are not asking the
  same number of questions. **Recommendation, stated for adoption on its merits:** a screen comparing
  two populations on what is claimed to be one instrument must register an instrument-comparability
  leg before the run. Note the shape: the leg is not a robustness check on the primary's *magnitude*,
  it is a check on whether the primary's *words* are available.

- **NEW ITEM 31.4 — THE `fin48`/`fin49` BATTERY IS HALF A FILTERED INSTRUMENT AND HALF A COMPOSITION
  ARTIFACT, and the registration had no branch for that.** U41: pooled asked-vs-file **−35.87pp =
  BETWEEN −18.34 + WITHIN −17.53**, a within share of **48.9%** against a registered bar of **50%**.
  The magnitude bar passes decisively (**−26.77 / −23.32pp**, negative in **51 of 53** economies,
  bootstrap **[−31.14, −17.14]**, `p_w` 0.0000) and the registered void condition is not met (`female`
  +11.77/−0.45 at `p_w` 0.677; `poorest-40` −7.21/+7.42 at `p_w` 0.710). **Consequence for any future
  use of this block:** its published rates are **not** population rates and are **not** purely a
  country-mix effect either; roughly half of the −35.87pp gap is selection inside the economy. The
  asked sample is also **9.48 years younger** (unweighted), so **the filter is not purely financial**.

- **NEW ITEM 31.5 — A STABLE MINORITY RUNS AGAINST THE GRAIN IN BOTH DIGITAL-RISK INSTRUMENTS, on two
  different files. Post-hoc, earns nothing, and it is the cycle's best candidate for a fresh
  registration.** E77: six of `con30`/`con31`'s eight letters concentrate among the connected
  (weighted lift +10.46 to +30.92pp) while **`f` and `h` run negative** (−9.78, −2.34) and are the only
  two letters whose offline conditional rate exceeds the online one (**23.45 against 10.99**, **25.10
  against 19.80**). U41: nine of twelve `fin48`/`fin49` items lean online (+0.56 to +6.21pp) while
  **three `fin48` items lean offline** (`fin48c` **−15.72**, `fin48e` **−13.17**, `fin48d` **−9.29**).
  **Registered form for a later cycle:** *name the minority items in advance on one instrument and test
  whether the same items run against the grain on the other.* Both instruments are 2024-only and one
  is country-level while the other is micro, so the design would be a cross-file item correspondence,
  which the ledger has never run.

- **NEW ITEM 31.6 — A REGISTRATION MUST NAME THE SET EACH OF ITS BARS LIVES ON.** U41's Claim A carried
  two bars: a magnitude bar on the **53** economies clearing the per-arm gate, and a decomposition bar
  on all **82** economies that field the block — because a decomposition of the *pooled* figure cannot
  drop thin-armed economies without ceasing to decompose it. Most of the gap between **−26.77pp** and
  **−17.53pp** is that difference in set, not a difference in finding. **Candidate rule:** where a
  registration carries more than one bar, each bar must name its own frame, and where the frames
  differ the registration must say why the difference is necessary. This is B20's argument applied to
  *bars* rather than to denominators, and B25's (`neff` printed against the frame it was split from)
  applied to thresholds.

- **NEW ITEM 31.7 — `neff` 3.94 ON 53 ECONOMIES, and a keep that would have rested on four countries.**
  U41's adult-population weights over its 53 qualifying economies give a Kish effective n of **3.94**.
  The falsification legs show what that does: `female` reads **+11.77pp weighted against −0.45pp
  unweighted**, and `rural` **−6.38 against +0.46**. Claim A survives only because **51 of 53 economies
  are negative individually** and the unweighted mean is −23.32pp. Worth carrying into the draft's
  methods section beside B10: **on a thin frame the population-weighted mean is a statement about four
  countries, and the economy-count statistic is the one that carries the evidence.**

- **B2.** The cycle's thin cells, named with their thinness statistics. Country: **`con31`/`con32`, 24
  columns with ZERO ledger mentions**, inside `con`, the thinnest country module by ratio at **29 of
  133 columns used = 21.8%** and the largest contiguous untouched block left in either file. Micro:
  **`fin48`/`fin49`, 3 of 12 columns used = 25.0%**, the thinnest micro block, holding a structural
  mapping pass (U26x) and **no registered result** — U26's eligibility rule had excluded it without
  testing. `coverage.py` reports 0 untouched families in either file, so no empty cell was available.
  A secondary cell E77 occupies: the **anchor `internet`** enters a registered primary for the first
  time, as the null of the lift statistic.

- **B17.** **PAID 2026-09-15** by U41, one cycle early and **deliberately**: the quota's nominal due
  date was 2026-09-16, which the same cycle's B18 arithmetic makes a distillation cycle registering no
  experiments, so the due date was unreachable. The 2026-09-14 addendum's instruction — *"the next
  cycle must carry a micro experiment, and it must open a new micro subject"* — is discharged.
  **Next due 2026-09-18.**

- **B3.** E77x/E77 take subject parent **NONE** (block opening) at position **1 of the cap of three**;
  design ancestors E73x/E49/E70/E73, procedural only. U41 takes subject parent **U26x** at position
  **2 of 3** on `U26x → U41`; design ancestors U19/U20/U22. **The CAPPED base-identification subject
  was declared out of scope at the gate and was not entered** — E77 read levels on the population
  denominator and no `_s` twin, U41 named no candidate filter column and ran no set test. **A
  CORRECTION to the 2026-09-14 B3 statement:** that wrap-up wrote *"no uncapped lineage remains in
  either stream"*; **`E31 → E74` was declared at position 1 of 3 on 2026-09-13 and is uncapped**, and
  agenda item **29.2** sits on it. This cycle did not use it, because 29.2's numbers were computed in
  E74's post-hoc addendum and a re-registration would be a registration on peeked cells.

- **B26.** Declared in advance and honoured. E77's only already-ruled cells are `con30`'s eight,
  carried as a declared reference row from E73's `discard`; **no promotion was written on any of
  them** and nothing in the verdict rests on one. E77x, E77's 16 primary columns and both U41 claims
  rule cells that had never been ruled.

- **B33 (candidate rule 29.7) adopted voluntarily for the third cycle running, and it DECIDED a
  reading.** U41's Claim B item gaps read **mean −0.53pp** and **median +2.02pp** — two aggregators of
  one set disagreeing about the sign — which is what exposed the nine/three item split behind a
  headline null. **Recommend adoption at the next distillation.**

- **ITEMS CARRIED FORWARD, unchanged and still live:** **26.3** (`fin25e4a` parked under B15), **27.2**
  (partly discharged), **27.6** (blocked by B3, doubly), **28.1 / 28.2 / 28.3 / 28.5**, **29.1 / 29.2 /
  29.3 / 29.5 / 29.6 / 29.7 / 29.8**, **30.1–30.7**. Note that **29.2** is confirmed live and uncapped
  by this cycle's B3 correction, and that **30.5**'s standing recommendation (leave E76 as run) is
  unchanged.

- **B18 state after this cycle.** **Corrections branch 3 of 5** (items 28.1, 29.5, 30.2) — **nothing in
  this cycle contradicts a statement in `PAPER_DRAFT_v9.md`**, because v9 carries no statement about
  `con31`/`con32` or `fin48`/`fin49` at all. **Count branch 10** (E73x, E73, U39, E74, U40, E75, E76,
  E77x, E77, U41), against the reset at experiment count **130**. Under B18.2 the next cycle's
  arithmetic is **count 10 · budget 2 · sum 12 · threshold 10 → `12 ≥ 10`, FIRES**. **The next cycle is
  a distillation/rewrite cycle and registers no new experiments**, producing `PAPER_DRAFT_v10.md` with
  v9 marked SUPERSEDED and its corrections block closed at three items.

## Addendum (2026-09-16, the SEVENTH B18 distillation cycle — no experiments)

- **B18 FIRED on the count branch and the arithmetic is stated as four numbers** (the standing
  requirement): **count 10** (E73x, E73, U39, E74, U40, E75, E76, E77x, E77, U41, against the counter
  reset at experiment count **130** on 2026-09-11) · **budget 2** · **sum 12** · **threshold 10** →
  `12 >= 10`, **FIRES**. Corrections branch **3 of 5** — below its own threshold and **not empty**,
  which no previous firing combined. Distillation cycle, **no experiments registered**. Output
  `PAPER_DRAFT_v10.md` (3,432 lines against v9's 2,800); v9 SUPERSEDED, block **closed and frozen at
  three items**. Ledger unchanged at **140 rows, 49 keeps**; `make_index.py --check` clean.

- **THE THREE CORRECTIONS ARE DISCHARGED, AND THEY HAVE ONE SHAPE.** Item **28.1** (v9's "the
  consumer-protection battery is asked of internet users" → `internet` is the **published denominator**
  and a **lower bound on who was asked**; every internet user is asked at median `|B \ A| / |B|`
  0.0000, but a median 6.3% of those asked are not internet users and the asked-set share exceeds the
  column by a weighted median +3.54pp, max +22.03pp). Item **29.5** (v9 §13 item 13's arithmetic
  base-recovery recommendation → the method recovers a **DENOMINATOR**; two of four recovered bases are
  not the asked set; what it produces is a hypothesis about a set). Item **30.2** (v9 §8.10's
  containment **EFFECT** → the **mechanism** is general at 12 of 12 grid cells on both lenses, the
  effect's **size** belongs to the pairs the 2024 file adds, 37 of 51 of which report in no earlier
  wave). **All three are statements v9 made about the ledger's own METHOD and none is a statement about
  the Findex panel** — seven distillations, zero data-side retractions, eighteen method-side ones.

- **FIVE RULES ADOPTED AND TWO CLAUSES ADDED**, each with the experiment that forced it named:
  **B33** (name the aggregator, print a magnitude-sensitive companion, no keep on a rank aggregator
  alone — item 29.7, from U40's median 1.0000 against 330 of 1,041 failing cells and U41's mean/median
  sign disagreement); **B34** (an all-cells design must say whether its rule selects the same members
  in every cell — item 30.3, from E75's nested-subset grid); **B35** (an arithmetic base is a
  DENOMINATOR claim until a respondent-level set test has been run — items 28.1/29.4/29.6, from U39's
  and U40's set tests); **B36** (each bar names its own frame — item 31.6, from U41's 53-vs-82 split);
  **B37** (a two-population screen registers an instrument-comparability leg — item 31.3, from E77's
  leg 2 firing at ratio 2.52). Clause additions: **B30** gains the DIRECTION obligation (item 28.5 —
  the affirmative code is 1 under both schemes, so an inverted mapping is silent on the majority
  scheme) and **B32** gains the PER-ARM gate clause (item 28.4 — a union gate cannot tell "the sets
  differ" from "the module was never fielded").

- **PROGRAM 7 HAS A SECTION.** v10 §8.11 is the whole of it: structure (multi-select battery, eight
  shares summing to a median 459.26), both denominators (`con30` / `internet` at 0.11–1.16pp,
  `con31`/`con32` / `1 − internet` at 3.91–11.29pp), the online/offline arm identification, the screen
  (block mean +0.182/+0.188, min −0.072, BH 0 of 7), the connectivity lift and the falsification leg
  that barred it, and the explicit statement that **what the items ask is still unknown**. §8.1's
  module table gains an eleventh identical-instrument pass; the base rate is now **three keeps from
  eleven passes**, with the last five returning nothing.

- **ITEMS DISCHARGED BY THE REWRITE:** 28.1, 28.2, 28.3, 28.5, 29.4, 29.5, 29.6, 29.7, 30.2, 30.3,
  30.7, 31.1, 31.3, 31.4, 31.6, 31.7, and the 28.4 repair folded into B32. **Item 30.5's standing
  recommendation is taken as written:** E76 is left as run and item 30.4's substance is carried into
  §8.9 Boundary 3 as a DISCARD whose evidence is recorded.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3** (`fin25e4a` parked under B15 — v10 §14
  item 5); **27.6** (the `fin22a` isolation re-registration, still blocked by B3 until the chain jumps
  — §14 item 7); **29.1** (E74's exclusion result, now *stated* in §10.4 as a within-country
  co-occurrence under B22, with no containment reading claimed); **29.2** (containment on gap
  trajectories — §14 item 4, the only live containment item not yet registered, and it sits on the
  **uncapped** `E31 → E74` lineage); **29.3** (E31's demotion, a ledger correction, recorded in §10.4);
  **29.8** (two asked sets unidentifiable from the micro file); **30.1**, **30.4**, **30.6** (E62's
  private-payer conclusion not surviving the denominator change — needs a fresh registration and is
  **not** in v10); **31.2** (the containment mechanism's SIGN — v10 §14 item 1, the loop's sharpest
  unclaimed result); **31.5** (the cross-file minority-item correspondence — v10 §14 item 3).

- **THE THREE THINGS v10 PRINTS AND COUNTS AS ZERO**, listed so no later cycle inherits them as
  evidence: §8.10(iii)'s 12-of-12 mechanism grid (E75's primary missed by 0.007); §8.10(vi)'s SIGN
  result (E77's prediction missed 16 of 16 and the reading is post-hoc); §8.9 Boundary 3's 9-of-9
  conditional passes (E76 discards on `fin22d` at 2014, a China result). Add §10.4's containment
  reading and §8.11's minority-item pattern and it is **five**.

- **B2 / B3 — not engaged** (no hypothesis chosen). B3 state carried forward unchanged: four chains
  capped (`E70→{E72x/E72}→E75`, `{E47/E57/E61}→E64→{E65,E76}`, `E72x→{E73x/E73,U39}→U40`,
  `U28x→U32→U38`), **`E31 → E74` uncapped at 1 of 3**, `E77x/E77` at 1 of 3, `U26x → U41` at 2 of 3.

- **B17 — not due and not payable.** Paid 2026-09-15 by U41, deliberately early because this date was
  known in advance to be unreachable. **Next due 2026-09-18.**

- **B26 — declared and honoured.** This cycle wrote no status for any existing finding.

- **B18 counter RESET at experiment count 140.** Next cycle: **count 0** · **budget 2** · **sum 2** ·
  **threshold 10** → `2 < 10`, **does NOT fire**. It is a normal three-slot cycle with a fresh
  corrections block at **0 of 5** against `PAPER_DRAFT_v10.md`. **B17 falls due 2026-09-18**, so the
  cycle after next must carry a micro experiment. Both open slots need a subject that is not on a
  capped chain; **the uncapped `E31 → E74` lineage and agenda item 29.2 are the obvious country-side
  entry, and the micro side has no uncapped lineage at all** — U41's `U26x → U41` at 2 of 3 is the only
  one with room.

## Addendum (2026-09-17, from the E78x/E78/U42 cycle)

- **B18 did NOT fire and the arithmetic is stated as four numbers** (the standing requirement):
  **count 0** (nothing since the counter reset at experiment count 140 on 2026-09-16) · **budget 2** ·
  **sum 2** · **threshold 10** → `2 < 10`, does not fire; corrections **0 of 5** against
  `PAPER_DRAFT_v10.md` at the gate. Normal cycle, **three** experiments: **E78x** (`exploratory`),
  **E78** (`keep`), **U42** (`discard`, pays B17). Ledger now **143 rows, 50 keeps**.

- **NEW ITEM 32.1 — THE LAST UNTOUCHED SURFACE IS OPEN AND IT IS NOT ONE INSTRUMENT.** E78x: the
  `con1`–`con29` block is **93 country columns** (54 levels + 39 `_s` twins, 27 question families) and
  **35 micro**, **2024-only without exception** (0 of 54 levels report before 2024, so B14/B16/B20-path
  cannot be engaged on it at all). Within-family pairwise `r`: **`con2` 0.514 / 0.742 / 0.912** over 21
  pairs — seven letters close to one item — against **`con3` −0.081 / 0.239 / 0.595**, **`con12`
  −0.414 / 0.167 / 0.696**, **`con17` −0.663 / −0.047 / 0.282**, **`con26` −0.585 / 0.150 / 0.609**,
  **`con28` −0.412 / −0.100 / 0.192**, and `con9a`~`con9b` at **−0.907** (a complementary pair). At
  least **six distinct arithmetic denominators** appear across the 22 `_s` twins with coverage;
  only **4 of 22** match a named candidate within 1.0pp. All denominator statements, per B35.

- **NEW ITEM 32.2 — A FIFTH COUNTER-MOVING MARGIN CLASS, and the registered prediction MISSED.** E78:
  **20 counter-moving cells on both lenses**, on **15 items**, across **all three anchors**; **17 clear
  both E4 and BH**; **BH rejects 18 of 20** over the 159-cell family; every cell at n = 60 and
  `neff` **7.00** against the parent frame's 7.2. Strongest: `con8 × g20_any` **−0.610 / −0.499**,
  bootstrap [−0.812, −0.373], E4 retention **0.99**; `con3g × save_any_t_d` **−0.617 / −0.448**,
  retention 0.73. **India is the largest single leave-one-out in 11 of 20 cells and moves every one
  FURTHER NEGATIVE.** Three cells named as failing rather than dropped (`con2f × save` on both gates,
  `con2d × save` on E4 at 0.45, `con13 × account` on BH). **The honest count is smaller than twenty:**
  the cells sit on six families and `con2`'s seven letters are close to one instrument, so the claim is
  a margin **class on roughly two to six independent instruments**. **What the items ask is unknown.**

- **NEW ITEM 32.3 — A FOUR-WAY CLASS IS A PROPERTY OF THE ITEM *AND THE ANCHOR*, and this is a
  CORRECTION owed against `PAPER_DRAFT_v10.md`; the corrections branch moves to 1 of 5.** E78's
  registered secondary failed at **0.170 against a bar of 0.60** — only **9 of 53** items testable
  against all three anchors carry the same class under all three. Pairwise agreement **0.358** (`g20_any`
  vs `account_t_d`), **0.377** (`g20_any` vs `save_any_t_d`), **0.472** (`account_t_d` vs
  `save_any_t_d`). Post-hoc and earning nothing: it is **not** a lens artifact (`r_w` alone gives the
  identical 0.170, `r_u` alone 0.396); **16 of 53 items change the SIGN of `r_w`** across anchors at
  magnitude, systematically — `con2b/c/d/e/f/g`, `con3b`, `con3d`, `con4`, `con5a`, `con7` read negative
  against `g20_any` and `save_any_t_d` and **positive against `account_t_d`**, while `con14`/`con16`/
  `con21` do the reverse; and `account_t_d` is the deviant anchor, with **60.4%** of its cells in
  `mixed-lens` against 24.5% for `g20_any`. **Registered form of the correction:** *wherever the draft
  reports a four-way orientation class it must name the anchor as part of the finding, and it may not
  describe a class as a property of the item.* **Candidate rule for the next distillation (B38):** *a
  four-way orientation screen must be run against at least two anchors, and a class that is not shared
  across them is reported as anchor-specific.*

- **NEW ITEM 32.4 — `con31` IS NOT THE OFFLINE ARM, AND THE ROUTER IS A QUESTION INSIDE THE MODULE.
  A SECOND CORRECTION against `PAPER_DRAFT_v10.md`; the branch moves to 2 of 5.** U42 at respondent
  level: `J(A30, internet_use == 1)` **0.9365**, `leak_out` **0.0635** (U39's 6.3% reproduced on a
  different construction), `leak_in` 0.0000 — the **online** arm is well identified. `J(A31,
  internet_use != 1)` **0.4094**, **0 of 75 economies** inside an 0.80 bar, with **21.9%** of those
  asked `con31` being internet users and **50.8%** of the offline population never asked it. The
  registered failure branch ranks 115 candidates and returns **`{con9 == 2}` at J 0.9932, `leak_out`
  0.0068, `leak_in` 0.0000**. The arms do **not** partition the sample: median overlap **0.0665**
  (bar 0.05) and median union coverage **0.8830** (bar 0.95), so 6.0% are asked both and 11.7% neither,
  and the asked-both are **100% online** while the asked-neither are **0% online**. **This is the fourth
  and largest instance of B35's thesis: the `1 − internet` denominator matched at 3.91–11.29pp and the
  SET is something else entirely.**

- **NEW ITEM 32.5 — THE LEDGER'S FIRST FALSIFICATION LEG FIRED ON ITS DENOMINATOR. A THIRD CORRECTION;
  the branch moves to 3 of 5.** Inside each arm's own asked set B37's ratio reads **1.5213** (bar 2.00,
  inside in 57 of 75 economies; weighted 1.4837, 66 of 75) and the leg does **not** fire; per-respondent
  counts **3.826** (`con30` among `A30`) against **2.589** (`con31` among `A31`). The same quantity on
  E77's whole-connectivity-population denominator reproduces E77's country-level **2.52** at
  **2.5861** on the same 75 economies. **The +1.065 gap is entirely denominator.** **What does NOT
  change:** E77 stays `discard`, E77x stays as run, and **B37 is not repealed** — B26 forbids a
  promotion on a later statistic and none is sought, because E77's content reading is barred by
  something stronger than its leg (its lift statistic assumes `con31` is the offline arm, which item
  32.4 falsifies). **Candidate clause for B37 (next distillation):** *the instrument-comparability leg's
  denominator must be each arm's own asked set, not a population the arm is presumed to sit on; where
  the asked set is unknown, the leg is reported as unavailable rather than as passing or firing.*

- **NEW ITEM 32.6 — ITEM 29.8's UNIDENTIFIABLE BASE IS LOCATED AS A ROUTING RATE, though still not as a
  column.** E78x: the seven country columns item 29.8 recorded as unidentifiable (`con11`, `con12d`,
  `con14`, `con16`, `con17a`, `con17b`, `con18`) reproduce their signature exactly — implied base
  **84.40pp** on all seven, best candidate "ALL adults" at 15.60pp — and their **micro twins carry a
  per-economy non-null rate of 0.8530–0.8601**. The filter is therefore **in the instrument and visible
  as a rate**, while U39 already established it is not identifiable as a **column**. Item 29.8's
  phrasing ("unidentifiable from this file") stands unchanged; this measures the same object from the
  other side. **A registrable follow-up now exists and did not before:** `con9` turned out to be a
  router for `con31`, so the module's other early questions are candidate routers for the 84.40pp
  family, and the failure-branch ranking that found `con9` can be pointed at them.

- **NEW ITEM 32.7 — `account_t_d` BEHAVES DIFFERENTLY AS AN ANCHOR, and it needs a fresh registration.
  Post-hoc, earns nothing.** Across E78's 53 items, `account_t_d` lands **60.4%** of its cells in
  `mixed-lens` against 24.5% for `g20_any` and 49.1% for `save_any_t_d`, and its block mean is
  **+0.012 weighted against −0.034 unweighted** — the lens disagreement is on the anchor, not on the
  items. **Registered form for a later cycle:** *the access anchor's weighted and unweighted readings
  diverge more than the usage anchors' do, across a rule-chosen family of items, and the divergence is
  a property of the anchor.* This is testable on the ledger's existing screened families and would be
  the first experiment in this repo whose subject is an **anchor** rather than an item.

- **B2.** The cycle's thin cell, named with its thinness statistic. Country: the **`con1`–`con29` block,
  93 of the 133 `con` columns with ZERO ledger mentions**; `con` was the thinnest country module by
  ratio at **40 of 133 = 30.1%**. Micro: **`con31a`–`con31h` plus `con32`, 9 columns with zero
  mentions**, plus the 35-column micro `con1`–`con29` block inventoried by E78x and not ruled on.
  `coverage.py` reports 0 untouched families in either file, so no empty cell was available. A secondary
  cell E78 occupies: **two anchors that had never carried a four-way-screen primary** — before E75 the
  count was 0 of 10, and E78 is the first screen to run all three at once as its registered object.

- **B17. PAID 2026-09-17** by U42, one cycle early and by free choice (2026-09-18 was reachable); the
  reason is in the pre-registration — U42 is the respondent-level half of the question E78 leaves open,
  and splitting them would have put the country screen in the ledger before the set test that says
  whether the block may be read at all. **Next due 2026-09-20.**

- **B3.** E78x/E78 take subject parent **NONE** (block opening), position **1 of 3**; design ancestors
  E49/E70/E73/E77 and E75, procedural only. U42 takes subject parent **E77x**, position **2 of 3** on
  `E77x/E77 → U42`; design ancestor U39. The four capped chains (`E70→{E72x/E72}→E75`,
  `{E47/E57/E61}→E64→{E65,E76}`, `E72x→{E73x/E73,U39}→U40`, `U28x→U32→U38`) were declared out of scope
  at the gate and **not entered**, so item **31.2** is again unregistered. **`E31 → E74` remains
  uncapped at 1 of 3** and item **29.2** still sits on it, again not entered for the reason the
  2026-09-15 gate gave — its numbers were computed in E74's post-hoc addendum.

- **B26.** Declared in advance and honoured. U42's one already-ruled cell (`con30`'s asked set against
  `internet_use`, ruled by U39) was carried as a **peeked reference row** and **no status was written on
  it**; nothing in U42's verdict rests on it. E78's 159 cells and E78x's 93 columns were all first
  rulings. **No status of any existing finding moved in this cycle** — in particular E77 stays `discard`
  and E77x stays as run, although both are re-read by item 32.4.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6** (still blocked by B3), **29.1**,
  **29.2** (uncapped lineage, still unregistered), **29.3**, **29.8** (re-read but not closed by item
  32.6), **30.1**, **30.4**, **30.6**, **31.2**, **31.5**.

- **B18 state after this cycle.** **Corrections branch 3 of 5** (items 32.3, 32.4, 32.5). **Count branch
  3** (E78x, E78, U42), against the reset at experiment count **140**. Under B18.2 the next cycle's
  arithmetic is **count 3 · budget 2 · sum 5 · threshold 10 → `5 < 10`, does NOT fire**: the next cycle
  is a normal cycle.

## Addendum (2026-09-18, from the E79/U43 cycle)

- **B18 did NOT fire at the gate and the arithmetic is stated as four numbers** (the standing
  requirement): **count 3** (E78x, E78, U42, against the reset at experiment count 140 on 2026-09-16) ·
  **budget 2** · **sum 5** · **threshold 10** → `5 < 10`, does not fire; corrections **3 of 5** against
  `PAPER_DRAFT_v10.md` at the gate. Normal cycle, **two** experiments: **E79** (`discard`), **U43**
  (`keep`, pays B17). Ledger now **145 rows, 51 keeps**. **It fires at the END of this cycle — see the
  last bullet.**

- **NEW ITEM 33.1 — THE LENS SPLIT IS NOT A PROPERTY OF THE ANCHOR, AND ITEM 32.7 IS FALSIFIED.
  A CORRECTION; the corrections branch moves to 4 of 5.** E79, the first experiment in this repo whose
  subject is an **anchor** rather than an item, registered item 32.7's own form and rejected it on a
  fresh 188-item family chosen by a mechanical coverage rule. Mean `|r_w − r_u|`: **`save_any_t_d`
  0.2717 > `account_t_d` 0.1899 > `g20_any` 0.1527** — the access anchor is **second**, and the
  registered margin is **−0.0818** against a bar of **+0.05**. The registered **sign reversed**: mean
  `d` for `account_t_d` reads **−0.0690** against a predicted positive, so under B15 it earns nothing.
  The secondary (mixed-lens gap ≥ 10pp) failed at **+2.7pp**. **Registered form of the correction:**
  *item 32.7's "the divergence is a property of the anchor" is false; `account_t_d`'s deviance is a
  property of the `con` block it was measured on.*

- **NEW ITEM 33.2 — THE LENS SPLIT IS AN INTERACTION, AND THE NUMBER IS 8.3%.** Post-hoc in E79,
  earning nothing. A two-way decomposition of `|d|` on the balanced 564-cell grid: between **ANCHORS
  8.3%**, between **ITEMS 38.4%**, **item × anchor interaction 53.3%**. The registered primary tested
  the **smallest term in its own design**. And `|d|` does not travel with the item either — across
  anchor pairs it correlates **−0.295** (`account`~`g20`), **−0.147** (`account`~`save`) and **+0.699**
  (`g20`~`save`): the two usage anchors agree about which items split the lenses and the access anchor
  **disagrees with both**. **Registered form for a later cycle:** *which (item, anchor) pairings split
  the lenses is predictable from a property of the pairing — candidate: the item's own correlation with
  log population, or the anchor–item level distance — and not from either side alone.*

- **NEW ITEM 33.3 — THE 84.40pp BASE IS `{con1 == 1}`, EXACTLY, AND B35 IS DISCHARGED IN THE
  AFFIRMATIVE FOR THE FIRST TIME.** U43: ranking **1,335 value masks** from **185 columns**, the top
  candidate against the family's asked set is **`{con1 == 1}`** at median per-economy Jaccard
  **1.0000** (minimum **0.9984**, weighted twin 1.0000), **`leak_out` 0.0000** (max 0.0000) and
  **`leak_in` 0.0000** (max 0.0016), in **75 of 75** economies; the runner-up sits at **0.8721**, so it
  is not a near-tie. `con1` is asked of **all 144,090 respondents in all 140 economies**, so this is an
  **answer-based filter**, not a non-response artifact. **This is the ledger's first EXACT set
  identification** — U42's `con9` was 0.9932 — and item 29.8's "unidentifiable from this file" is now
  **closed**, not merely re-read.

- **NEW ITEM 33.4 — THE CONSUMER-PROTECTION MODULE IS A ROUTING TREE WITH THREE IDENTIFIED LEVELS.**
  Post-hoc in U43, earning nothing, and it is the cycle's structural result. **`{con1 == 1}`** admits
  ~86% of respondents to the whole `con9`–`con23` block (`A_F` J **1.0000**; `valid(con9)` J
  **0.9986**). **`{con9 == 2}`** then routes `con31` **inside** it at J **0.9932**, `leak_out` 0.0068 —
  **reproducing U42 to the fourth decimal on the same 75 economies** — while `{con1 == 1}` **alone**
  reads J **0.2716** against `con31` with `leak_in` **0.7284**, so the two levels are **not
  substitutes**. **`{con14 == 1}`** routes **`con16`** at J **1.0000** with both leaks **0.0000**.
  **Registrable follow-up:** the same ranking, pointed at every remaining `con` column's asked set, would
  map the whole tree; `con20`, `con21` and `con23` are already known co-routed siblings of `A_F`
  (J(valid) 0.9978–0.9987).

- **NEW ITEM 33.5 — ITEM 32.6's STATED NON-NULL RANGE IS WRONG ON ONE OF SIX. A CORRECTION; the
  branch moves to 5 of 5 AND FIRES B18.** Item 32.6 states the seven columns' micro twins "carry a
  per-economy non-null rate of **0.8530–0.8601**". Five do (`con11` 0.8566, `con12` 0.8580, `con14`
  0.8570, `con17` 0.8530, `con18` 0.8580); **`con16` reads 0.6970**, outside the range by **15.6
  points** — and item 33.4 says why. **Registered form of the correction:** *the 84.40pp family is five
  columns on one base plus `con16` one filter deeper, gated by `{con14 == 1}`.*

- **NEW ITEM 33.6 — A PUBLISHED BASE IS A TYPICAL-ECONOMY QUANTITY, NOT A TYPICAL-PERSON ONE.**
  Post-hoc in U43, earning nothing, and it bears on every arithmetic base the ledger has recovered.
  `{con1 == 1}`'s per-economy **weighted median** share is **84.24pp** against the country file's
  implied **84.40pp** — a **0.16pp** match. The **population-weighted** share across the 60 qualifying
  economies also in `pan_dev` is **76.71pp**, a **−7.69pp** gap. **The arithmetic base-recovery method
  matches on the median economy and would have missed by nearly eight points on the population
  aggregator.** **Registered form for a later cycle:** *re-run E72x's base identification under both
  aggregators and report which of the four recovered bases change candidate.*

- **NEW ITEM 33.7 — B33 FIRED TWICE IN ONE CYCLE AND CHANGED A READING ONCE.** U43's CLAIM B **passed**
  at pooled median **0.9800** (bar 0.95) while its companions read **minimum 0.4066** and a cell-level
  pass share of **0.645** — and the failing cells are **structured**, not scattered: the **ten** pairs
  without `con16` run **0.9747–0.9950** and **all five** pairs with it run **0.8224–0.8350**. E79's
  primary supplied the second instance from the other side: its cell-level companion put `account_t_d`
  ahead of both usage anchors on only **38.3%** of 188 items. **A median that passes over a structured
  minority that fails is now the ledger's most common shape**, and in this cycle the companion turned a
  bare pass into the finding at item 33.4.

- **B2.** The cycle's thin cells, named with their thinness statistics. **E79**: the family is drawn by
  a mechanical coverage rule across **every** country module, and **76 of its 188 items (40.4%) have
  ZERO mentions anywhere in `RESEARCH_LOG.md`** — concentrated in `fin` (49 of 72) and `fin24` (16 of
  32). **U43**: the micro `con1`–`con29` block, **35 columns** inventoried by E78x and ruled on by no
  experiment; all nine columns on the ~85.7% base carried zero ledger mentions before today.
  `coverage.py` reports 0 untouched families in either file, so no empty cell was available.

- **B17. PAID 2026-09-18** by U43. **Next due 2026-09-21.**

- **B3.** E79 takes subject parent **E78** (item 32.7), position **2 of 3**; U43 takes subject parent
  **E78x** (item 32.6), position **3 of 3**. **The `E78x/E78` chain is now CAPPED** and the next cycle
  must jump — which, being a rewrite cycle, it does by registering nothing. The five capped chains and
  `E31 → E74` (still uncapped at 1 of 3, item **29.2** still unregistered) were declared out of scope at
  the gate and **not entered**.

- **B26.** Declared in advance and honoured. E79's peeked material — the `con1`–`con29` block — was
  **excluded from the primary family** and carried as a 96-item reference row with **no status written
  on it**; the verdict rests on none of it. U43's one already-ruled relation (`A31 ~ {con9 == 2}`,
  ruled by U42) appears only in the post-hoc addendum as a reproduction check. **No status of any
  existing finding moved in this cycle.**

- **ITEMS CLOSED BY THIS CYCLE:** **29.8** (the unidentifiable base, closed by item 33.3) and **32.6**
  (its follow-up, executed and corrected by items 33.4/33.5). **ITEM FALSIFIED:** **32.7**, by E79.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.6**, **31.2**, **31.5**, **32.1**, **32.2**.

- **B18 state after this cycle — IT FIRES, ON THE CORRECTIONS BRANCH.** **Corrections branch 5 of 5**
  (items 32.3, 32.4, 32.5 carried in, plus **33.1** and **33.5** opened today) — **at threshold**.
  Count branch **5** (E78x, E78, U42, E79, U43) against the reset at experiment count 140; under B18.2
  the next cycle's count arithmetic is **count 5 · budget 2 · sum 7 · threshold 10 → does NOT fire on
  count**. **The corrections branch fires on its own, and B18's first amendment is explicit that such a
  firing is still a full rewrite cycle and is not discounted because the count is low.** **The next
  cycle is a DISTILLATION/REWRITE cycle producing `PAPER_DRAFT_v11.md` and registers NO new
  experiments.** Two rule candidates are already queued for it by the 2026-09-17 cycle — **B38** (a
  four-way screen must run against at least two anchors) and the **B37 denominator clause** — and this
  cycle adds a third: **B39 candidate — where a registered primary aggregates over a grid, the
  registration must say which TERM of the grid it is testing**, because E79 registered the 8.3% term
  and not the 53.3% one.

## Addendum (2026-09-19, the EIGHTH B18 distillation cycle — no experiments)

- **B18 FIRED on the CORRECTIONS branch, the second such firing ever and the first at exactly the
  threshold.** Both branches as separate numbers: **corrections 5 of 5** (items 32.3, 32.4, 32.5, 33.1,
  33.5) ⇒ fires; **count 5** · **budget 2** · **sum 7** · **threshold 10** ⇒ does not fire on count.
  Output: `PAPER_DRAFT_v11.md` (4,116 lines against v10's 3,432); `PAPER_DRAFT_v10.md` marked SUPERSEDED
  with its corrections block closed and frozen at **five**. `findings.tsv` **unchanged at 145 rows / 51
  keeps**; `make_index.py --check` clean.

- **NEW ITEM 34.1 — A SIXTH CORRECTION WAS FOUND DURING THE REWRITE AND THE GATE HAD NOT COUNTED IT.**
  `PAPER_DRAFT_v10.md` §8.11 printed *"'unidentified' has become 'unidentifiable from this file'"* of the
  84.40pp family. **U43 identified it exactly** (`{con1 == 1}`, median per-economy Jaccard 1.0000 in 75
  of 75 economies), so the sentence is false as printed. The 2026-09-18 addendum logged that result as
  **CLOSING** item 29.8 rather than as **CORRECTING** a draft, which is why the gate counted five. It is
  discharged in v11 as correction 6 with the accounting stated in the front matter. **Adopted as a
  documentation obligation in this cycle's amendment: closing an agenda item that a draft has quoted is
  a correction against that draft, and the corrections branch must count it.** Nothing turned on it here
  — the branch was already at threshold — which is the right time to write such a rule down.

- **NEW ITEM 34.2 — A NEGATIVE IDENTIFICATION RESULT IS A STATEMENT ABOUT THE SEARCH SPACE, AND THIS
  PROJECT STATED ONE AS A PROPERTY OF THE FILE.** The substantive lesson under item 34.1. v10's search
  ranged over whole **columns** and its best candidate reached median Jaccard **0.8655–0.8721** with 0 of
  5 clearing 0.95; U43 ranged over **1,335 value masks** (column-equals-value predicates) across 185
  columns and returned **1.0000** with both leaks 0.0000. **Any future "unidentifiable" claim must print
  the space it searched.** Live consequence: **`fin34c`'s filter is now the LAST arithmetic base in the
  ledger without a set result**, and the wider mask search has not been pointed at it. That is a
  registrable one-experiment follow-up.

- **THREE RULES ADOPTED**, all queued by the two preceding cycles and all executed here: **B38** (a
  four-way orientation screen runs against at least two anchors; an unshared class is anchor-specific —
  item 32.3), the **B37 denominator clause** (the comparability leg's denominator is each arm's own asked
  set; where the asked set is unknown the leg is reported as UNAVAILABLE — item 32.5), and **B39** (a
  registration aggregating over a grid must name which TERM it tests, with the variance decomposition
  printed beside the verdict where the grid supports one — item 33.2). B38 explicitly does **not**
  retrofit: the four standing counter-moving margins keep their status and testing them on a second
  anchor is a registrable experiment, which is item 33.8 below.

- **NEW ITEM 33.8 — RETROFIT THE TWO-ANCHOR SCREEN ONTO §8's FOUR ESTABLISHED MARGINS. The cheapest
  outstanding test in the paper and the highest-priority live item.** `fin31d`, `fin34c`, `fin22d` and
  `fin32_n33_34c` were each screened against `g20_any` alone, before B38 existed. On the one family where
  three anchors have been run, **only 9 of 53 items hold their class across all three and 16 of 53 flip
  the sign of `r_w` at magnitude**. The existing evidence already leans the same way: three of the four
  run against digital payment and not access, `fin43c` does the reverse, `fin32`'s two disjoint
  subpopulations **swap** on the anchor, and substituting the account headline inverts two of the three
  2024 weighted readings with **India alone** worth six tenths. **Registered design: 4 items × 3 anchors,
  sign registered per cell, keep condition "class preserved on all three", failure branch stated in
  advance as "the class is anchor-specific and §8 must be reworded".** `fin43c` carries four waves, so it
  is the one cell with a wave dimension available.

- **NEW ITEM 34.3 — MAP THE WHOLE `con` ROUTING TREE WITH U43's RANKING.** The instrument that found
  levels 1–3 (1,335 masks × 185 columns, per-economy Jaccard with both leaks separate) pointed at every
  remaining `con` column's asked set. `con20`, `con21` and `con23` are known co-routed siblings of the
  level-1 set (`J(valid)` 0.9978–0.9987), giving the design a known-answer calibration row. **Register
  the expected DEPTH of the tree in advance**, because a ranking that returns a different router for
  every column is evidence of no tree at all. Maps skip logic, never content.

- **NEW ITEM 34.4 — RE-RUN THE FOUR EARLIER ARITHMETIC BASE IDENTIFICATIONS UNDER BOTH AGGREGATORS.**
  From item 33.6, now a limitation in the draft (§13 item 21). `{con1 == 1}` matches its published base at
  **0.16pp** on the per-economy weighted median and misses by **−7.69pp** population-weighted; none of the
  four earlier bases recorded which aggregator it matched, so the match qualities in §9.8's table are not
  strictly comparable. **Register the prediction that at least one of the four changes its top candidate
  under the swap**, with the failure branch (none changes) stated as evidence the choice is immaterial at
  the match qualities this ledger works at.

- **NEW ITEM 34.5 — SHOULD METHOD-SIDE CLAIMS CARRY PRE-REGISTRATION DISCIPLINE?** Eight distillations,
  **twenty-three method-side corrections, zero data-side**. §11.6 of v11 states the mechanism: every data
  claim is pre-registered with a threshold and a predicted sign, and **none of the descriptions the
  project gives of its own instruments is** — sentences like "the battery is asked of internet users",
  "`con31` is the offline arm" and "a four-way class is a property of the item" enter a draft as
  connective tissue and face no gate until an experiment happens to point an instrument at them. This is
  not an experiment; it is a candidate **protocol** change for a later amendment, and the minimal form is:
  *a statement of the form "X is asked of Y" may not be printed until the test that would falsify it has
  been named.* Recorded here rather than adopted, because adopting a discipline on the loop's own prose
  in the same cycle that discovered the problem is exactly the pattern B18's rationale warns about.

- **B2 / B3 — not engaged**; no hypothesis was chosen. B3 state carried forward unchanged: **six of
  seven named chains are capped** (`E70→{E72x/E72}→E75`, `{E47/E57/E61}→E64→{E65,E76}`,
  `E72x→{E73x/E73,U39}→U40`, `U28x→U32→U38`, `E78x/E78→E79→U43`, and `U26x→U41` at 2 of 3 which is not
  capped but is one short); **`E31 → E74` remains uncapped at 1 of 3** with item 29.2 still sitting on it.
  **The next normal cycle must plan around this**: its subject parents are close to exhausted and items
  33.8, 34.3 and 34.4 all open new chains rather than extending old ones, which is the intended effect of
  B3 and should be treated as a feature.

- **B17 — not due and not payable.** Paid 2026-09-18 by U43; **next due 2026-09-21**. A distillation
  cycle registers no experiments of any stream and cannot pay a micro quota; the quota is carried, not
  skipped. Note that items 34.3 and 34.4 are both micro-stream designs, so the next normal cycle can pay
  it without straining for a subject.

- **B26 — declared and honoured.** No status of any existing finding moved in this cycle. In particular
  **E77 stays `discard` and E77x stays as run** despite the B37 addendum, for the reason the amendment
  gives: a falsification leg that stops firing does not rescue a primary whose premise has been falsified.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.6**, **31.2**, **31.5**, **32.1**, **32.2**, **33.2**, **33.4**, **33.6**,
  **33.8**, **34.2**, **34.3**, **34.4**, **34.5**.

- **B18 state after this cycle. Counter RESET at experiment count 145.** Corrections branch **0 of 5**
  against `PAPER_DRAFT_v11.md`. Count branch **0**; under B18.2 the next cycle's arithmetic is **count 0
  · budget 2 · sum 2 · threshold 10 → does NOT fire**. **The next cycle is a normal cycle.**

## Addendum (2026-09-20, from the E80x/E80/U44 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 0**
  (the counter was reset at experiment count 145 on 2026-09-19) · **budget 3** · **sum 3** ·
  **threshold 10** → `3 < 10`, does not fire; corrections **0 of 5** against `PAPER_DRAFT_v11.md`.
  Normal cycle, **two registered experiments plus one exploratory read**: **E80x** (`exploratory`),
  **E80** (`discard`), **U44** (`discard`, pays B17). Ledger now **148 rows, 51 keeps**.

- **ITEM 33.8 IS CLOSED AT 0 OF 5, AND IT WAS ANSWERED BEFORE IT WAS WRITTEN.** E80x: `e79_grid.csv`,
  committed 2026-09-18, already contained the twelve cells item 33.8 asked for, because E79's
  mechanically-chosen 188-item family contains all five §8 margins by construction. **No margin
  preserves its class across the three anchors**: all five are `counter-moving` against `g20_any` and
  against nothing else (`account_t_d`: `fin31d` independent, `fin31d_s` counter-moving, the other
  three `mixed-lens`; `save_any_t_d`: all five `mixed-lens`). **No correction is opened** — v11's
  correction 1 already reworded every class as "counter-moving against the digital-payment headline".
  Under the peek rule this could not be re-registered, so it earns nothing.

- **NEW ITEM 35.1 — THE LEDGER HAS NO INDEX OF WHAT ITS OWN SAVED GRIDS CONTAIN, AND IT COST THIS
  CYCLE ITS TOP SLOT.** The methodological half of E80x. Since mechanically-chosen families became the
  standard move (E68, E71, E75, E79), a single experiment routinely computes hundreds of (item, anchor)
  cells and writes them to CSV; **`LEDGER_INDEX.md` indexes experiments, not cells.** The agenda then
  proposed, as its highest-priority live item, a test whose twelve cells were already on disk.
  **Registrable and cheap: extend `make_index.py` with a cell-level index** over the committed
  `e*_grid.csv` / `e*_cells.csv` / `u*_candidates.csv` artifacts — (item, anchor, wave, frame,
  experiment) → file — so a proposed registration can be checked against what has already been computed
  **before** it is written. `make_index.py` is loop-owned and may be extended; this is the first
  extension with a demonstrated cost behind it.

- **NEW ITEM 35.2 — AN ORIENTATION CLASS IS ALSO A PROPERTY OF THE SUBPOPULATION, BUT THE QUALIFIER IS
  ABOUT LENSES, NOT SIGNS.** E80, the first orientation screen in thirteen to leave `group == "all"`.
  `agree_sub` **0.5685** (307 of 540 triples) against a bar of 0.60, bootstrap **[0.4759, 0.6370]**
  including the bar — **rejected as registered**. But the registered **direction HIT**: against B38's
  anchor-side **0.170** on the identical ruler, a class is **more than three times more stable across
  subpopulations than across anchors**. And the shapes differ in kind: **80.7%** of E80's 233
  disagreements are a `mixed-lens` on exactly one side, only **8.3%** of all triples put two different
  **substantive** classes on the two subgroups, and `flip_sub` is **0.0056** against E78's **0.302**.
  **Registered form for a later cycle:** *the subpopulation qualifier on an orientation class is a
  LENS-STABILITY qualifier and not a sign qualifier, so a class read off `group == "all"` may be
  reported with its sign intact and its lens agreement in doubt* — testable by re-running the screen on
  the four remaining axes (`gender`, `income`, `urbanicity`) with the sign registered separately from
  the lens.

- **NEW ITEM 35.3 — THE `con` BLOCK IS A TREE WITH TWO ROOTS, EIGHT ROUTER COLUMNS AND A MAXIMUM DEPTH
  OF 2; IT IS WIDE, NOT DEEP.** U44, discarding on both bars. `matched` **0.6970** (23 of 33) against
  0.80 and `n_routers` **13** against ≤ 5 — but item 34.3's own failure wording ("evidence of no tree
  at all") **is falsified by the same output**: the 13 predicates sit on **eight** router columns
  (`con1`, `con4`, `con9`, `con18`, `con21`, `con24`, `con27`, `internet_use`), level 0 holds **two**
  roots (`con1` and `con24`, both asked in all 140 economies), level 1 holds 20 columns and level 2
  holds 18. Peeked calibration reproduces **17 of 17**.

- **NEW ITEM 35.4 — `con1` BRANCHES, AND EVERY ROUTER THIS LEDGER HAD FOUND WAS READ AS A GATE.** The
  cycle's structural result, post-hoc in U44 and earning nothing. `{con1 == 1}` routes
  `con9`/`con11`/`con12`/`con14`/`con17`/`con18`/`con20`/`con21`/`con23`; `{con1 != 1}` / `{con1 == 2}`
  routes the **disjoint** block `con2a`–`con2g` plus `con4`, which then routes `con5`–`con8`. A
  **gate** admits one answer and skips the rest; a **fork** asks both arms different things. U43 saw
  only the `== 1` arm **because its target family lived there** — the 2026-09-19 search-space
  obligation arriving from a second direction. **Registrable consequence:** every content statistic the
  ledger computes on a `con` column is conditioned on an arm of this fork, and **no experiment has yet
  asked whether the two arms are comparable populations** (B37's instrument-comparability leg, never
  run on a fork).

- **NEW ITEM 35.5 — A BAR'S NAME IS NOT ITS QUANTITY, AND U44 REGISTERED THE WRONG ONE.** U44's
  registration wrote `n_routers ≤ 5` under the heading **DEPTH** and glossed it as "at most 3 levels
  below the root". Those are different quantities and here they **disagree**: the prose prediction held
  (depth **2** ≤ 3) while the bar attached to it **failed at 13**, because `n_routers` is the
  **branching factor summed over levels**. The verdict stands as registered — the bar written is the
  bar applied — but this is **B39's argument one level down**: B39 makes a registration name which
  TERM of a grid it tests, and nothing yet makes it check that the **statistic it writes** is the
  quantity its **prose** names. **Recorded as a candidate protocol change, not adopted**, for the same
  reason item 34.5 was: adopting a discipline on the loop's own prose in the cycle that discovered the
  problem is what B18's rationale warns against.

- **NEW ITEM 35.6 — `con30`'s LEAK IS A PROPERTY OF THE BLOCK, NOT OF `internet_use`.** U44, post-hoc.
  `internet_use` routes `con26` and `con27` at J **0.9952** / **0.9976** with `leak_out` **0.0000** —
  better than it routes `con30` at 0.9360 / 0.0630. U42 reported the 0.063 and could attribute it to
  neither side; it is now attributable to the `con30` block. **`con3` and `con32` remain unidentified
  within a NAMED space** (1,367 single value masks from 191 columns, **no conjunctions**), both missing
  on `leak_in` ≈ 0.20 with `leak_out` ≈ 0 — the signature of a strict superset. A conjunction search is
  the obvious next instrument and has never been run.

- **B2.** The cycle's thin cell, with its statistic: **E80** ran on `pan_grp` `group ∈ {education,
  age_cat, laborforce}` — **7 / 5 / 5** ledger mentions against `income`'s 44 — and is **the first of
  the ledger's thirteen orientation screens to leave `group == "all"`**. Its 90-item family carries
  **21 items (23.3%) with zero mentions anywhere in `RESEARCH_LOG.md`**. U44 ruled on **33 fresh `con`
  columns** no experiment had ruled on. `coverage.py` reports **0 untouched families** in either file.

- **B17. PAID 2026-09-20** by U44, a day early. **Next due 2026-09-23.**

- **B3.** Both registered experiments open **new chains at position 1**: E80's subject parent is
  **none** (the subpopulation factor; design ancestors E78/E79 declared as ancestry of method), U44's
  is **none** (the whole `con` block's routing; design ancestor U43). **No capped chain was extended.**
  `E31 → E74` remains uncapped at 1 of 3 with item 29.2 still sitting on it.

- **B26. Declared in advance and honoured.** No status of any existing finding moved. E80x is a read of
  a committed artifact and writes no status on the four §8 margins; U44's 17 peeked columns are carried
  as a calibration row with no status and are excluded from both primary bars.

- **ITEMS CLOSED BY THIS CYCLE: 33.8** (at 0 of 5, by E80x) and **34.3** (by U44, with its own failure
  wording falsified — see item 35.3).

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.6**, **31.2**, **31.5**, **32.1**, **32.2**, **33.2**, **33.4**, **33.6**,
  **34.2**, **34.4**, **34.5**, **35.1**, **35.2**, **35.3**, **35.4**, **35.5**, **35.6**.

- **B18 state after this cycle.** Corrections branch **0 of 5** against `PAPER_DRAFT_v11.md` — this
  cycle opened none, and E80x explicitly closed an item **without** opening one. Count branch **3**
  (E80x, E80, U44) against the reset at experiment count 145; under B18.2 the next cycle's arithmetic is
  **count 3 · budget 2 · sum 5 · threshold 10 → does NOT fire**. **The next cycle is a normal cycle.**

## Addendum (2026-09-21, from the E81/U45x/U45 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 3**
  (E80x, E80, U44 since the reset at experiment count 145 on 2026-09-19) · **budget 2** · **sum 5** ·
  **threshold 10** → `5 < 10`, does not fire; corrections **0 of 5** against `PAPER_DRAFT_v11.md` at
  the gate. Normal cycle, **two registered experiments plus one exploratory pass**: **E81**
  (`discard`), **U45x** (`exploratory`), **U45** (`keep`, pays B17). Ledger now **151 rows, 52 keeps**.

- **NEW ITEM 36.1 — A CORRECTION IS OWED AGAINST `PAPER_DRAFT_v11.md` §8.12 AND §11 RESULT 18: the
  fifth counter-moving margin class is the `con1` FORK's ROUTING RATE, wearing twenty hats.** The
  cycle's headline, and the corrections branch moves to **1 of 5**. Three findings compose it, two
  registered and one declared peeked:
  (i) **U45x leg 3, PEEKED and earning nothing** — joined to `e78_screen.csv`, **arm A carries 0 of 60
  counter-moving cells at mean `r_w` +0.1605 and arm B carries 19 of 60 at −0.2198**; against
  `g20_any` alone the arm means are **+0.2714** and **−0.4040**. Every one of E78's counter-moving
  cells but one sits on the minority arm.
  (ii) **U45 Claim A, registered and KEPT** — arm B is the less financially-included tail on **all
  seven** characteristics: `internet_use` **−49.01pp**, `anydigpayment` **−37.21**, `account`
  **−35.69**, `saved` −25.24, `inc_rich60` −16.09, `female` −11.32, `educ_high` −8.01, with
  within-country same-sign shares **1.0000 / 0.9804 / 1.0000** on the three registered digital/access
  characteristics and the log-odds twin agreeing in sign 7 of 7.
  (iii) **U45 Claim B, registered and KEPT** — the **routing rate itself** reads `r_w` **−0.7473** /
  `r_u` **−0.4794** against `g20_any`, bootstrap **[−0.8734, −0.3418]**, G6 −0.4810, E4 retention
  **0.64**, largest LOO **China +0.2208**. Class is **anchor-specific** (B38): `mixed-lens` against
  both `account_t_d` and `save_any_t_d`.
  **E78 stays `keep` and every number in it stands** (B26, declared in advance). The sentence the
  draft may no longer print is a `con` item's orientation class **without naming which arm of the
  fork it sits on.**

- **NEW ITEM 36.2 — THE ARM-B COUNTRY COLUMNS ARE PUBLISHED ON THE POPULATION BASE, AND THE
  DENOMINATOR CARRIES THE ROUTING RATE.** U45's post-hoc addendum, earning nothing and needing a fresh
  registration. All **20** arm-B country columns clearing 30 economies are **≤ p_B in EVERY economy**
  and correlate with p_B at mean `r_w` **+0.7640** / median **+0.8097** (`con2a` +0.9842, `con8`
  +0.9524, `con4` +0.9290; sole exception `con3f` at −0.0113 on a mean level of 0.57pp). A column
  bounded above by the routing rate and tracking it that closely is counter-moving with the anchor
  **before anything the question asks**. **Registered form for a later cycle:** *partial out the
  routing rate — for each arm-B item, the partial correlation of the item with `g20_any` given `p_B`,
  with the sign and a magnitude bar registered in advance* — which would size how much of E78's class
  survives the denominator. **B26 forbids doing it post-hoc here.**

- **NEW ITEM 36.3 — AN EXACT IDENTITY THE LEDGER DID NOT KNOW IT HAD: the country file's `con1` column
  IS the arm-A share.** It reproduces the weighted micro computation at **0.0000pp median AND
  maximum** across 76 economies, so E78's committed `con1 × g20_any` row at **+0.7473 / +0.4794
  `aligned`** and U45's Claim B at **−0.7473 / −0.4794 `counter-moving`** are the same number with the
  sign flipped. **E78's single strongest `aligned` `con` item is the block's routing rate, inverted.**
  Two consequences worth carrying: the country file publishes routing rates as if they were content
  items, and a **free M3-grade validation** of any micro-derived routing statistic is available
  wherever the router has a country twin.

- **NEW ITEM 36.4 — `mixed-lens` IS AN ABSORBING CLASS, AND IT MANUFACTURES AGREEMENT.** E81's
  structural finding and the reason its primary failed. Under the four-way screen two cells are
  counted as **agreeing** when both are `mixed-lens`, although they share nothing but the fact that
  their two lenses part company: **126 of E81's 358 `agree_full` agreements (35.2%, and 23.1% of all
  546 triples)** are of that kind, and **13** of them disagree once the lens requirement is dropped.
  That is why dropping the requirement **gains 69 and loses 13** and the margin came in at **0.1026**
  against a 0.20 bar with a loose ceiling of 27.1%. **Candidate protocol change, NOT adopted this
  cycle** (the item-34.5 precedent — do not adopt a discipline in the cycle that discovered its
  need): any agreement statistic over the four-way screen should report the **both-`mixed-lens` share
  of its agreements** beside the share itself, because a screen whose classes include an absorbing
  state has an agreement rate that is partly a measure of lens instability.

- **NEW ITEM 36.5 — ALL SIX DEMOGRAPHIC AXES ARE NOW SCREENED AND THEY SPLIT CLEANLY, BUT NO
  EXPERIMENT REGISTERED THE CONTRAST.** On E80's identical `agree_full` statistic: `urbanicity`
  **0.6868**, `gender` **0.6484**, `income` **0.6319** (E81) all sit **above** `age_cat` **0.5889**,
  `education` **0.5611**, `laborforce` **0.5556** (E80) — three above and three below, with the line
  falling exactly between the two cycles' frames. E80's own 0.60 bar is missed on its frame (0.5685)
  and cleared on E81's (0.6557). **Neither experiment registered a between-axis contrast and neither
  may claim one**; E80 stays `discard` (B26). **Registered form for a later cycle:** *orientation-class
  subpopulation stability is higher on axes that split the population near 50/50 than on axes that
  split it unevenly* — testable, and it needs the per-axis split ratio registered as the predictor,
  not the axis name.

- **NEW ITEM 36.6 — THE SIGN HALF OF E80's COMPANION REPLICATED OUT OF SAMPLE AND THE LENS HALF DID
  NOT CARRY A BAR.** E81's SECONDARY read `flip_sub` **0.0055** (3 of 546) against E80's **0.0056** on
  three disjoint axes — as close to an exact out-of-sample reproduction as this ledger has produced —
  and the registered COMPANION read **85.6%** one-sided `mixed-lens` against E80's post-hoc 80.7%.
  **The substantive stability of an orientation class across subpopulations is now established twice
  on disjoint frames.** What is NOT established is the quantitative decomposition, because the
  statistic chosen to express it turned out not to be nested (item 36.4). A later registration should
  use **`flip_sub` and the two-substantive-classes share** — both of which passed twice — rather than
  a difference of agreement rates.

- **NEW ITEM 36.7 — ITEM 35.1's HABIT WORKED ON ITS FIRST OUTING, AND THE TOOL IS STILL OWED.** U45x
  leg 3 executed item 35.1 as a *check* — join the committed artifacts before registering — and it
  found the most consequential fact of the cycle in one loop. It also cost that fact its status:
  because it is readable from two committed CSVs it is **declared peeked and earns nothing**, exactly
  as E80x was. **The tool item 35.1 actually asked for is still unbuilt**: a cell-level index over the
  committed `e*_grid.csv` / `e*_cells.csv` / `u*_candidates.csv` artifacts, (item, anchor, wave,
  frame, experiment) → file, inside `make_index.py` (loop-owned, extensible). Two cycles have now paid
  for its absence in different currencies — 2026-09-20 in a wasted slot, 2026-09-21 in a keep that had
  to be logged as exploratory.

- **B2.** The cycle's thin cell with its thinness statistic: **E81** on `pan_grp`
  `group ∈ {gender, income, urbanicity}` — **`urbanicity` is the thinnest country frame in the repo at
  TWO ledger entries** (E60x, E60), **`gender` has ZERO standalone entries** (it appears only inside
  five multi-slice gap designs), and `income` (44 mentions) was included deliberately as the
  well-covered control. **Zero of the ledger's FOURTEEN orientation screens had run on any of the
  three.** E81's 91-item family carries **21 items (23.1%) with zero mentions anywhere in
  `RESEARCH_LOG.md`**. After this cycle **all six demographic axes are screened and there are no
  others.** `coverage.py` reports 0 untouched families in either file.

- **B17. PAID 2026-09-21** by U45, two days early. **Next due 2026-09-24.**

- **B3.** **E81** takes subject parent **E80**, position **2 of the cap of 3** on `E80 → E81`.
  **U45x / U45** open a **new chain at position 1**, subject parent **none** (the `con1` fork's arms as
  populations), design ancestors U44 and U42 declared as method. No capped chain was entered.
  `E31 → E74` remains uncapped at 1 of 3 with item 29.2 still sitting on it, again not entered for the
  stated peek reason.

- **B26. Declared in advance and honoured.** No status of any existing finding moved. U45 writes a
  **WORDING** demotion against E78's claim text and **E78 stays `keep`** with every number intact.
  U45x leg 3 and both post-hoc addenda are labelled as earning nothing.

- **ITEMS CLOSED BY THIS CYCLE: 35.2** (by E81 — the decomposition is rejected as registered, and the
  sign/lens split is re-expressed as item 36.6's statistic) and **35.4** (by U45, on both legs).

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **32.2**, **33.2**, **33.4**,
  **33.6**, **34.2**, **34.4**, **34.5**, **35.1**, **35.3**, **35.5**, **35.6**, **36.1**, **36.2**,
  **36.3**, **36.4**, **36.5**, **36.6**, **36.7**.

- **B18 state after this cycle.** **Corrections branch 1 of 5** against `PAPER_DRAFT_v11.md` (item
  36.1). **Count branch 6** — E80x, E80, U44 plus E81, U45x, U45 — against the reset at experiment
  count 145. Next cycle's arithmetic under B18.2, as four separate numbers: **count 6 · budget 2 ·
  sum 8 · threshold 10** → `8 < 10`, **does NOT fire**. **The next cycle is a normal cycle, and it is
  the LAST one before the count branch fires** — a cycle of two takes the count to 8 and the one after
  it to a sum of 10.

## Addendum (2026-09-22, from the E82/U46 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 6**
  (E80x, E80, U44, E81, U45x, U45 since the reset at experiment count 145 on 2026-09-19) ·
  **budget 2** · **sum 8** · **threshold 10** → `8 < 10`, does not fire; corrections **1 of 5**
  against `PAPER_DRAFT_v11.md` at the gate (item 36.1). Normal cycle, **two registered experiments
  plus one tool build**: **E82** (`keep`), **U46** (`keep`, pays B17). Ledger now **153 rows,
  54 keeps**.

- **NEW ITEM 37.1 — A SECOND CORRECTION IS OWED AGAINST `PAPER_DRAFT_v11.md` §8.12 AND §11 RESULT 18:
  the fifth counter-moving margin class is SUBSTANTIALLY ITS OWN DENOMINATOR, and the number is
  13 of 13.** The cycle's headline; the corrections branch moves to **2 of 5**. E82, registered and
  kept on all three primary bars on **both** lenses. Partialling the `con1` fork's routing rate out of
  every arm-B `con` item's correlation with `g20_any`: `shrink` **+0.5293 / +0.2882** (registered
  POSITIVE), `retention` **−0.2164 / +0.3357** against a bar of 0.50, and **`class_loss` 1.0000 —
  every one of the THIRTEEN arm-B cells E78 classified `counter-moving` on both lenses loses the
  class** (nine → `independent`, four → `mixed-lens`). E78's strongest cell, `con8` at −0.610 / −0.499,
  goes to **−0.293 / −0.163**. **E78 stays `keep` and every number in it stands** (B26, declared in
  advance); item 36.1's correction was *structural* — name the arm — and this one makes it
  *quantitative*: **a `con` item's counter-moving class against the digital-payment headline may not
  be printed as a property of what the item asks.**
  **Two statements, and the addendum separates them because they are not equally robust:** (i) *the
  class loses more than half its magnitude* holds on both lenses, on drop-top-5 (−0.2164 → **+0.3969**,
  still inside the bar) and on every single-economy drop tested — this is the claim; (ii) *the partials
  turn positive in the median* is **INDIA-DEPENDENT** (largest LOO **+0.4526**; India-dropped
  **+0.2363**) and is never worded as a property of the block. `class_loss` survives every single drop
  (13 of 13 full, 14 of 16 India-dropped, 11 of 11 Brazil-dropped) and is the load-bearing number.

- **NEW ITEM 37.2 — THE ANCHOR-SPECIFICITY OF A DENOMINATOR EFFECT HAS AN EXACT MECHANICAL READING,
  AND IT IS REGISTRABLE.** E82's post-hoc addendum, earning nothing. **A partial correlation can
  remove only what the ANCHOR shares with the conditioning variable.** At `account_t_d`, where
  `r(anchor, con1)` is **−0.0142**, the partial changes almost nothing (`shrink` +0.0599, `retention`
  **1.4143**); at `g20_any`, where it is **+0.5631**, the class is wiped out; `save_any_t_d` sits
  between at **+0.4035** and loses **2 of 5**. Across the three anchors **|r(anchor, con1)| and
  arm-B `shrink` rank in the same order**. Three points carry no bar. **Registered form for a later
  cycle:** *across a family of conditioning variables and anchors, the shrink a partial produces is
  predicted by `|r(anchor, conditioner)|` alone* — a testable account of B38's anchor-specificity that
  would replace "classes differ by anchor" with a mechanism, on a grid wide enough to carry one.

- **NEW ITEM 37.3 — THE LEDGER'S SECOND EXACT SET IDENTIFICATION, AND ITS FIRST OUTSIDE THE `con`
  BLOCK: the `fin48`/`fin49` digital-risk battery is `{fin46 == 2}` at Jaccard 1.0000.** U46, both
  claims kept, both predictions hit. All **12 of 12** targets rank the same predicate first at median
  per-economy `J` **1.0000**, `leak_out` **0.0000**, `leak_in` **0.0000** on 53 economies; the best
  non-`fin46` rival is `con11 != 1` at **0.1689**, a gap of **0.83** against U43's 0.13. `fin46` is
  asked of **126,323** respondents (87.7%) in 123 economies, **92.12%** answer code 1, and the battery
  goes to the **7.78%** answering code 2. **What `fin46` asks is unknown** — the same
  no-questionnaire limitation `{con1 == 1}` carries. **The battery is not contained in either arm of
  the `con1` fork** (pooled J 0.0410 / 0.1295): a different branch of the instrument entirely.
  **And the U42 trap did not spring:** the twelve columns really do share one asked set (66 of 66
  pairs at **1.0000**, minimum 1.0000), so `PAPER_DRAFT_v11.md` §8.3 / §9.7's phrase *"one identical
  8,037-respondent sample"* — asserted from pooled counts, which U42 proved insufficient — **is now
  earned rather than assumed.** That is not a correction, because the sentence turned out true; it is
  **material for the next draft**, which can now say *why* the sample is identical and *who* is in it.

- **NEW ITEM 37.4 — A VALUE-MASK SEARCH WHOSE POOL OMITS `ALL respondents` RETURNS A NULL WEARING A
  COLUMN NAME.** U46's addendum, correcting itself inside the same run. Its level-up search for what
  routes `fin46` returned **`{con1 != 3}` at median J 1.0000** — and `con1 == 3` is **41 respondents
  in the entire file**, so the "router" is `ALL respondents` minus a rounding error; the control
  confirms `ALL respondents` also reads 1.0000. **`fin46`'s routing is at the ECONOMY level** (asked of
  essentially everyone in 123 economies and of no one in 17), which a respondent-level instrument
  cannot see. The battery is therefore **one respondent-level level deep under an economy-level
  fielding decision**, not two. U43's and U44's pools **do** include `ALL respondents`; this search
  did not. **Candidate protocol change, NOT adopted this cycle** (the item-34.5 precedent — do not
  adopt a discipline in the cycle that discovered its need): *any identification search must include
  its own null hypothesis in the candidate pool, and must report the null's score beside the winner's;
  a router that does not beat `ALL respondents` on the searched economies has identified nothing.*

- **NEW ITEM 37.5 — ITEMS 35.1 AND 36.7 ARE CLOSED: `GRID_INDEX.md` EXISTS.** `make_index.py --grids`
  (loop-owned and extensible) now indexes all **56** committed `e*_*.csv` / `u*_*.csv` artifacts —
  file, experiment, status, row and column counts, schema, and the distinct values of every key
  dimension column (`item`, `anchor`, `target`, `col`, `arm`, `economy`, …). **Reading it costs one
  file instead of forty-odd.** It computes no outcome and touches no data file, so like `coverage.py`
  it is never a peek — **but the artifacts it indexes ARE outcomes, so anything read THROUGH it is
  peeked and earns nothing.** The index says *where a number lives, not what it is*, and the file
  states that in its own header. Two cycles paid for its absence in different currencies (2026-09-20 a
  wasted slot on E80x; 2026-09-21 a keep logged exploratory, U45x leg 3). **Recommended, not yet a
  rule: read `GRID_INDEX.md` at the B1 gate, beside `coverage.py` and `LEDGER_INDEX.md`.**

- **NEW ITEM 37.6 — "MARGIN OVER THE RUNNER-UP" IS UNINFORMATIVE IN A POOL THAT ENUMERATES BOTH
  `== v` AND `!= v`.** U46's addendum. `{fin46 != 1}` tied the winner at 1.0000 because it differs
  from `{fin46 == 2}` by **134 respondents of 9,826 (1.36%)** — codes 3 and 4, which are not in the
  file-wide residual set and survive the valid-mask — a difference below the resolution of a
  per-economy median. **That is one router resolved to 1.36%, not two rival hypotheses**, and a
  margin of 0.0000 read as weakness would be wrong. **Candidate discipline:** *report the margin over
  the best candidate drawn from a DIFFERENT SOURCE COLUMN, not over the next row in the ranking.*
  On that statistic U46's margin is **0.83** and U43's was 0.13. `u46_targets.csv` now carries a
  `third` / `third_J` column so the figure is recoverable.

- **NEW ITEM 37.7 — E82's ARM CONTRAST IS A WEIGHTED-LENS RESULT AND THE LENSES ARE FAR APART.** The
  registered secondary (B39's named term: the arm main effect) reads `retention_A − retention_B`
  **+0.5870** weighted against a bar of +0.20 and **+0.0405** unweighted, with **25.7%** of bootstrap
  draws below the bar. Logged `keep-weighted` under B9 and **not** part of the primary. The set
  mismatch is ruled out — arm A's cells sit on 76 economies and arm B's on 60, and on the common 60 the
  contrast reads **+0.5537 / +0.0550** — so it is the **weighting**, at `neff` **7.17**. The mechanism
  it rests on is not lens-dependent and is worth carrying: arm-B items load on the routing rate at mean
  `r_w` **−0.7640** (median −0.8097) and arm-A items at **+0.4516**. **Registered form for a later
  cycle:** *is a minority arm's tighter binding to its own routing rate a general property of skip
  logic, or a property of these twenty columns?* — testable on `{con14 == 1} → con16` and
  `{con9 == 2} → con31`, the two other identified routers.

- **B2.** The cycle's thin cell with its thinness statistic: **U46** on the micro `fin48`/`fin49`
  digital-risk battery. **`fin49` is the thinnest micro family in the file at 2 of 6 columns touched
  (33%)**, against a file-wide 154 of 192 (80%); `fin48` is 4 of 6. **The battery carries exactly ONE
  prior experiment** (U41, both claims discarded) plus U26x's structural pass, **and no set test had
  ever been run against its asked set** — U41's own verdict says so in terms. `coverage.py` reports 0
  untouched families in either file, so B2 is satisfied by thinness, as the 2026-08-29 documentation
  obligation provides.

- **B17. PAID 2026-09-22** by U46, two days early. **Next due 2026-09-25.** The reason for paying early
  is arithmetic and is recorded at the gate: **the next cycle is a B18 distillation that registers no
  experiments**, so a quota falling due on 2026-09-24 could not have been paid in it.

- **B3.** **E82** takes subject parent **U45**, position **2 of the cap of 3** on `U45x/U45 → E82`;
  design ancestors E78 and U45x declared as method. **U46** opens a **new chain at position 1**,
  subject parent **none**, design ancestors U43/U44 declared as method. No capped chain was entered.
  `E31 → E74` remains uncapped at 1 of 3 with item 29.2 still on it, again not entered for the stated
  peek reason.

- **B26. Declared in advance and honoured.** No status of any existing finding moved. **E78 stays
  `keep`** with every number intact and E82 writes a **wording** correction; **U41 stays `discard`**
  and U46 validates its denominator without touching its verdict.

- **ITEMS CLOSED BY THIS CYCLE: 36.2** (by E82, affirmatively — the registered partial was run and
  kept), **35.1** and **36.7** (by the `--grids` tool build).

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **32.2**, **33.2**, **33.4**,
  **33.6**, **34.2**, **34.4**, **34.5**, **35.3**, **35.5**, **35.6**, **36.1**, **36.3**, **36.4**,
  **36.5**, **36.6**, **37.1**, **37.2**, **37.3**, **37.4**, **37.6**, **37.7**.

- **B18 state after this cycle. THE NEXT CYCLE IS A DISTILLATION AND THIS IS A DATED PRE-COMMITMENT.**
  **Corrections branch 2 of 5** against `PAPER_DRAFT_v11.md` (items 36.1 and 37.1) — does not fire.
  **Count branch 8** — E80x, E80, U44, E81, U45x, U45, plus E82 and U46 today — against the reset at
  experiment count 145. Next cycle's arithmetic under B18.2, as four separate numbers: **count 8 ·
  budget 2 · sum 10 · threshold 10** → `10 >= 10`, **FIRES**. **The next cycle registers no new
  experiments and produces `PAPER_DRAFT_v12.md`.** Under B18.1's precedent clause this written
  commitment binds even if a later reading of the arithmetic disagrees.

## Addendum (2026-09-23, the NINTH B18 distillation cycle — no experiments)

- **B18 FIRED on the COUNT branch; the arithmetic as four numbers** (standing requirement): **count 8**
  (E80x, E80, U44, E81, U45x, U45, E82, U46 since the reset at experiment count 145) · **budget 2** ·
  **sum 10** · **threshold 10** → `10 >= 10`, **FIRES**. Corrections **2 of 5** against v11 at the gate
  (items 36.1, 37.1). Output **`PAPER_DRAFT_v12.md`**; v11 SUPERSEDED with its block frozen at two. The
  cycle was run **interactively at the user's request**, ahead of the 07:05 scheduled slot, under the
  procedure a scheduled distillation follows. Ledger unchanged at **153 rows / 54 keep-class rows**.

- **FIVE corrections discharged in v12 — two counted at the gate, three found in the audit.** (1) a
  `con` class printed without its fork arm (36.1, U45x/U45); (2) *"a FIFTH counter-moving margin class
  exists"* — against `g20_any` it was the routing rate, 13 of 13 cells lose the class, at most 4 of 20
  survive (37.1, E82); (3) *"a routing tree with three identified levels"* — two roots, eight router
  columns, depth two, a fork (closure of 34.3 by U44); (4) *"it has not been tested"* — answered at 0 of
  5 by E79's grid a day before v11 (closure of 33.8 by E80x); (5) three counts carried from v10 through
  v11. **All five are method-side; correction 2 is the first to remove a finding from the abstract.**

- **RULES ADOPTED in this cycle's amendment to `program_findex.md`: B40** (identification searches carry
  their own null and measure their margin against a rival column), **B41** (agreement rates over the
  four-way screen print their both-`mixed-lens` share), **B42** (a class on a routed item names its arm
  and is read beside its routing-rate partial), **B43** (a draft's statements about its own ledger and
  instruments are generated or cited, never carried).

- **LEDGER CORRECTION L2, found under B43 during the rewrite.** E82's verdict, its `findings.tsv` row and
  item 37.1 said the thirteen cells that lose the class become *"nine independent, four mixed-lens"*;
  `e82_cells.csv` gives **ten and three** (`con2b`, `con2d`, `con3d`). No statistic or status depends on
  it. The `findings.tsv` row now carries both readings; this agenda's item 37.1 and the 2026-09-22 log
  keep the original wording as the append-only record. A second slip of the same kind — E80x's summary
  that §8's margins are counter-moving against `g20_any` *"and against nothing else"*, false for
  `fin31d_s` — was caught by reading `e79_grid.csv` rather than the summary.

- **NEW ITEM 38.1 — B43'S TEST IS THE NEXT CORRECTIONS BLOCK.** Three of v12's five corrections are the
  three kinds of sentence B43 now governs. The next distillation must report, as a number, how many of
  its corrections are of those three kinds; if it is not fewer than three, B43 is decoration and the
  amendment that follows should say so.

- **NEW ITEM 38.2 — RETROFIT B43(c) ONTO THE TEXT v12 INHERITED** (v12 §14 item 22). v12 cites a test,
  or marks *(untested)*, for each instrument description it added or rewrote; it did not audit the
  several hundred carried from v2–v11. A rewrite-cycle task, not an experiment; the next distillation
  should do it and expect to find something.

- **NEW ITEM 38.3 — THE FIFTH CLASS'S RESIDUE IS THREE SAVING-ANCHOR CELLS, AND THEY ARE PEEKED.** After
  the routing-rate partial, `con2d`, `con3d` and `con3g` stay counter-moving against `save_any_t_d`
  (E82's registered companion, no bar), and `con13 × account_t_d` was never tested. The residue is not a
  smaller fifth class. The registrable route is item 37.2's (v12 §14 item 19): **fresh anchors**, with
  the shrink predicted in advance from `|r(anchor, routing rate)|`.

- **ITEMS CLOSED BY THIS CYCLE: 34.5** (adopted as B43), **36.4** (adopted as B41), **37.4** and **37.6**
  (adopted as B40), **36.1** and **37.1** (discharged as v12's corrections 1 and 2), **32.2** and **33.4**
  (the fifth class and the three-level tree, superseded by corrections 2 and 3), **35.3** and **37.3**
  (carried into v12 §8.11 and §9.7 as material).

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.2**, **37.7**, **38.1**, **38.2**,
  **38.3**.

- **B17.** Not payable by a distillation cycle. Paid 2026-09-22 by U46 (two days early, for exactly this
  reason). **Next due 2026-09-25.**

- **B2 / B3 — not engaged.** B3 state unchanged: `U45x/U45 → E82` at **2 of 3**, `E80 → E81` at **2 of
  3**, `U26x → U41` at **2 of 3**, `U46` at **1 of 3**, `E31 → E74` at **1 of 3**; six chains capped.

- **B18 state after this cycle.** Counter **RESET at experiment count 153**. Corrections **0 of 5**
  against `PAPER_DRAFT_v12.md`. Next cycle's arithmetic as four numbers: **count 0 · budget 2 · sum 2 ·
  threshold 10** → `2 < 10`, **does NOT fire. The next cycle is a normal cycle**, and it should read
  `GRID_INDEX.md` at the B1 gate beside `coverage.py` and `LEDGER_INDEX.md` (B43 clause b).

## Addendum (2026-09-23 scheduled slot, from the E83/E84/E85 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 0**
  (the counter was RESET at experiment count 153 by the same day's ninth distillation) · **budget 2** ·
  **sum 2** · **threshold 10** → `2 < 10`, does not fire; corrections **0 of 5** against
  `PAPER_DRAFT_v12.md`, which was written hours earlier. Normal cycle, **three registered experiments**
  — the budget cap, and the third exists only because E84's family rule emptied before any correlation
  ran. **E83** (`discard`), **E84** (`inconclusive`), **E85** (`keep`). Ledger now **156 rows,
  55 keeps**.

- **NEW ITEM 39.1 — B42 IS DISCHARGED FOR `PAPER_DRAFT_v12.md` §8's FOUR MARGINS, AND THEY ARE *NOT*
  THEIR OWN DENOMINATORS. THE OPERATION THAT RETIRED THE FIFTH CLASS STRENGTHENS ALL FOUR.** E83, whose
  own verdict is a `discard` on a mis-signed bar (item 39.2). `class_loss` **0.0000** against E82's
  **1.0000** on arm B: all **3** primary cells classed `counter-moving` on both lenses keep the class
  after the routing-rate partial and each strengthens — `fin34c` **−0.552 → −0.786**, `fin32_n33_34c`
  **−0.518 → −0.774**, `fin22d` **−0.557 → −0.530**. The falsification leg passes **0 of 8**: no aligned
  sibling enters the class. **The mechanism is one line of arithmetic and it is the whole result.**
  `r(item, base)` is **+0.3124 / +0.6613 / +0.5017 / +0.6885** (mean **+0.5410**) where E82's arm-B
  `con` items read **−0.764** — a wage-mode or borrowing-source column is bounded above by its base and
  loads positively on it, an arm-B column is bounded above by the *minority* arm's share and loads
  negatively. With `r(item, base)` and `r(anchor, base)` both positive and `r_ia` negative, the partial
  is **forced** more negative. **The registered degeneracy guard did not fire** (max `|r(anchor, base)|`
  **0.6015 / 0.6247** against 0.95), so `fin31d`'s arithmetic base is not a near-copy of its anchor.
  **BARRED BY B26 AND REPORTED ONLY:** `fin31d × g20_any` moves `mixed-lens` → `counter-moving` on both
  lenses (**−0.343 / −0.273 → −0.758 / −0.734**) and `fin32_n33_34c` does the same against both other
  anchors. No status moved. Second time after E69 that B26's asymmetry has bitten in the ledger's own
  favour, which is when it should.

- **NEW ITEM 39.2 — A REGISTRATION CAN DEFINE A STATISTIC CORRECTLY AND STATE ITS SIGN BACKWARDS, AND
  NOTHING IN THE PROTOCOL CATCHES IT.** E83's primary reads **+0.2452 / +0.1767** against a bar of
  **≤ 0.00** and is a `discard`. The registration wrote `shrink = r_raw − r_partial`, correctly, and in
  the same paragraph declared *"a positive shrink is the E82 direction (the class is the denominator's)"*
  — inverted, because with a negative raw correlation a stronger partial gives a **positive** shrink.
  E82's own `shrink` is `r_partial − r_raw`, the opposite subtraction; the registration carried E82's
  **number** (+0.5293, "registered POSITIVE") across to a formula with the opposite convention without
  recomputing what the sign meant. The inequality and the English disagree and the data satisfy the
  English. **The verdict honours the inequality** (peek rule; E72's precedent in terms). **CANDIDATE
  RULE, not adopted this cycle** (item-34.5 precedent): *where a registration defines a statistic by a
  formula AND states in words what its sign means, it must print one worked cell with made-up numbers
  showing the formula producing the stated sign, before the run.* E83's defect dies in four seconds
  against `raw −0.55, partial −0.79 ⇒ shrink +0.24`. This is **B15 one level down** — B15 makes the loop
  state a sign and nothing makes it check that its own formula produces the sign it stated — and it is
  **item 35.5** (*"a bar's name is not its quantity"*) on the **direction** rather than the quantity.

- **NEW ITEM 39.3 — A PEEK-EXCLUSION RULE WRITTEN AT COLUMN GRAIN EMPTIES ITS OWN FAMILY, AND THE
  LEDGER'S AUDIT ARTIFACTS ARE WHY.** E84, `inconclusive`: clause 1 admitted **101** columns, the
  freshness clause excluded **99**, clause 2 dropped the last **2**, and **zero cells** survived. The
  clause tested *does any committed CSV name this column* where `GRID_INDEX.md`'s own header tests
  *is the cell you are about to compute already in a committed CSV*. They come apart because
  `e55_reporting_set_audit.csv` names **57** columns and `e71_cells.csv` **130** in denominator audits
  that compute **no class at all**. **CANDIDATE RULE, not adopted this cycle:** *a freshness or
  peek-exclusion rule must be written at the grain of the CELL the experiment computes, and an artifact
  excludes a column only if it computed that column against the same relation; membership in a
  denominator, coverage or reporting-set audit is not a peek.* `GRID_INDEX.md` already publishes the
  discriminator — an anchor or `r_w` column beside the identifier. Executed as E85's clause 3, it cut
  the excluders from 57 artifacts to **3** and the exclusions from 99 columns to **15**.

- **NEW ITEM 39.4 — B41's FOURTH DIMENSION IS RUN AND IT SPLITS THE SCREEN IN TWO: THE CORRELATION IS
  WAVE-STABLE, THE CLASS IS NOT, AND EVERY CLASS CHANGE LIVES IN A `mixed-lens` CELL.** E85, `keep`,
  both lenses. Median `range_wave` over 2014/2017/2021 is **0.1785 / 0.1025** against a bar of 0.30
  (bootstrap [0.1308, 0.2563], **1.0000** of draws inside), pass share **0.7667 / 0.8667** — a
  correlation moves less than one class-band width across a decade. **But `agree_wave` is 15 of 30 =
  0.5000**, and B41's two mandatory companions account for the entire gap: **3 of the 15** agreements
  are all-`mixed-lens`, and excluding `mixed-lens` cells the rate is **12 of 13 = 0.9231**. B41 was
  adopted because the absorbing class manufactures **agreement**; it manufactures **disagreement** too,
  because a cell flickering in and out of `mixed-lens` counts as changing class. **Neither number alone
  is the answer** — 0.5000 understates stability and 0.9231 overstates the population it describes —
  and the rule's requirement to print both is what made the cell visible. Note also **21 of 30 paths
  (70.0%) are NON-MONOTONE**: a small range and a wandering route are compatible, which is E39's
  wave-noise result seen cross-sectionally.

- **NEW ITEM 39.5 — REGISTRABLE: IS `mixed-lens` THE WHOLE OF THE FOUR-WAY SCREEN'S INSTABILITY?** If
  E85's **12 of 13** holds on a wide family with a bar and an interval, the screen gains a **stability
  criterion it does not currently have**: a class both lenses agree on is durable across a decade, and
  one they do not agree on is not a class at all but a lens artifact with a label. That would change
  how every `mixed-lens` row in the ledger is read, and it would give B9/B11 a *consequence* rather than
  only a *status*. **Thirteen cells is a small number carrying a large claim** and the item is named
  here precisely so the next cycle registers it rather than citing E85.

- **NEW ITEM 39.6 — PEEKED AND EARNING NOTHING: 2024 MOVES A CORRELATION TWICE AS FAR AS THE WINDOW
  BEFORE IT.** E85's SECONDARY 3, declared peeked at registration (`e79_grid.csv`). **12 of 30 cells
  (40.0%)** change class between 2021 and 2024, and `|r_w(2024) − r_w(2021)|` has median **0.1802**
  against **0.0903** for `|r_w(2021) − r_w(2017)|` on the same cells and the same fixed set.
  **Registered fresh on an unpeeked family, with B20's reporting-set diagnostics run beside it**, this
  asks whether the 2024 wave differs in kind from its predecessors — the question underneath every
  dated claim in `PAPER_DRAFT_v12.md` §8, and a natural companion to B20's finding that 2024's
  reporting sets shift.

- **NEW ITEM 39.7 — E85's OWN QUALIFICATIONS, recorded so a later cycle does not have to rediscover
  them.** Post-hoc, labelled, earning nothing. (i) The family is **not purely the thin module**:
  `coverage.py` breaks `fing2p` out at **9 of 11 = 82.0%** and E85's module rule is a declared
  name-prefix **proxy** (B32) that folds it into `fin`; **26 of 30 cells (13 of 15 items)** sit in the
  thin `fin` at 23.7%, and on those alone the primary is **stronger** (median 0.1689 / 0.1019, pass
  share 0.8077 / 0.9615). (ii) **The 30 cells are not 30 independent instruments** — 8 question blocks
  behind 15 items behind 30 cells, `fin37_39*` supplying 6 items, and `fin24aN`/`fin24aP`
  **complementary by construction at r = −1.0000**. The median's *direction* is unaffected; its
  *effective precision* is not, which is B10's nominal-n/`neff` distinction applied to the **cell**
  dimension rather than the economy dimension. **A candidate for a future rule if it recurs.**

- **B2.** The cycle's thin cell is **E85's**, thinness statistic **`fin` at 22 of 93 columns used =
  23.7%, the thinnest module in the country file** against a file-wide **205 of 429 = 47.8%**; `fin24`
  at 16 of 35 = 45.7% is the second clause. The proxy caveat is item 39.7(i). E83 is deliberately **not**
  the breadth cell — it is aimed at the ledger's most-worked family, because B42 fell due on it.

- **B3.** **E83** takes subject parent **E82**, position **3 of the cap of 3** on
  `U45x/U45 → E82 → E83`; **that chain is now CAPPED and the next cycle must jump.** E76 (family and
  base map) and E47/E57/E61/E45 (subject items) were declared **method and family, not lineage**, so the
  capped chain `{E47/E57/E61}→E64→{E65,E76}` was **not extended** — declared in advance at the gate so
  it is auditable. **E84** and **E85** open a **new chain at position 1** (subject parent **none**);
  E84 is E85's *repaired predecessor*, not its parent, because it produced no finding to descend from.
  `E31 → E74` remains uncapped at 1 of 3 with item 29.2 still on it, again not entered.

- **B26. Declared in advance for E83 and honoured.** No status of any existing finding moved. E83's two
  promotion-shaped readings are reported with both readings side by side and earn nothing; E47, E57,
  E61 and E45/E48b are untouched.

- **ITEMS CLOSED BY THIS CYCLE:** none closed outright. **B42's obligation on §8's four margins is
  DISCHARGED** by E83 (item 39.1), and **B41's wave dimension is RUN** by E85 (item 39.4) — both are
  rule obligations rather than agenda items.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.2**, **37.7**, **38.1**, **38.2**,
  **38.3**, **39.2**, **39.3**, **39.5**, **39.6**, **39.7**.

- **B17.** Not paid — both of this cycle's questions were country-level, stated as the rule requires.
  Paid 2026-09-22 by U46; **next due 2026-09-25**, i.e. the next cycle or the one after.

- **B18 state after this cycle.** Corrections **0 of 5** against `PAPER_DRAFT_v12.md`. Count **3**
  (E83, E84, E85 since the reset at experiment count 153). Next cycle's arithmetic as four numbers:
  **count 3 · budget 2 · sum 5 · threshold 10** → `5 < 10`, **does NOT fire. The next cycle is a normal
  cycle**, and it should read `GRID_INDEX.md` at the B1 gate beside `coverage.py` and `LEDGER_INDEX.md`
  — which this cycle did, and it changed both registrations (E83's peek declaration and E84's freshness
  clause), the first time the index has done real work before a run rather than after one.

## Addendum (2026-09-24 scheduled slot, from the U47/U48x/U48/E86 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 3**
  (E83, E84, E85 since the reset at experiment count 153) · **budget 2** · **sum 5** ·
  **threshold 10** → `5 < 10`, does not fire; corrections **0 of 5** against `PAPER_DRAFT_v12.md`.
  Normal cycle, **three registered experiments** — the budget cap, and the third exists only because
  U47's scope clause emptied its family before a rate was computed. **U47** (`inconclusive`),
  **U48x** (`exploratory`), **U48** (`discard`), **E86** (`discard`). Ledger now **160 rows,
  55 keeps**.

- **NEW ITEM 40.1 — THE PROSPECTIVE B42 LEG FIRED ON ITS FIRST USE AND STOPPED A SIXTH
  COUNTER-MOVING MARGIN CLASS BEFORE IT REACHED A DRAFT.** U48, `discard`, and the discard is the
  result. Exactly **1 of 21** untouched micro `fin` columns is classed `counter-moving` on both
  lenses against both primary anchors: **`fin36`**, at **−0.5074 / −0.5449** (`g20_any`) and
  **−0.5237 / −0.6333** (`account_t_d`). It clears every leg the ledger had before B42 existed —
  drop-top-5 **−0.6846 / −0.7495** with E4 retention **1.35 / 1.43** (it *strengthens* without the
  five largest economies; largest single LOO **India −0.0377**, **Nigeria −0.0734**, named under
  B12), bootstrap **[−0.6794, −0.3722]** at `p_boot` **0.0000** and **[−0.7572, −0.2907]** at
  **0.0020**, and BH rejection at **q = 0.10** at both anchors. **It fails the B42 partial at
  `g20_any`: −0.1417 / −0.1346, retention 0.2794.** `fin36` is asked of **17.6%** of respondents in
  the median economy; that asked-set rate correlates **+0.8184** with the digital-payment headline;
  `fin36`'s own rate correlates **−0.536** with its own asked set. At `account_t_d`, where
  `r(anchor, asked-set)` is **+0.3303**, the partial **survives** (**−0.4350 / −0.3134**).
  **`PAPER_DRAFT_v11.md` printed a fifth class for a full draft and E82 withdrew it as the `con1`
  fork's routing rate; the same operation, registered in advance, cost one leg of one experiment
  here.** That is the strongest argument the ledger has produced for putting a rule *before* the
  finding rather than after it.

- **NEW ITEM 40.2 — ITEM 39.5's STABILITY CRITERION DOES NOT EXIST, AND `B41(ii)` CONDITIONS ON THE
  OUTCOME.** E86, `discard` on both legs. `hold_CLEAN` **19 of 55 = 0.3455** against a registered
  **0.70**, with **0.0000** of 2,000 bootstrap draws clearing the bar; margin **+0.0297** against a
  registered **+0.20**. **Both registered predictions miss.** The mechanism is arithmetic: E85's
  statistic drops a cell from its **denominator** when the cell **turns** `mixed-lens`, instead of
  scoring it a failure, and **32 of 55 CLEAN cells (58.2%)** do exactly that, supplying **32 of the
  36** CLEAN failures. On E86's fresh 93-cell family E85's own statistic **replicates** at
  **19 of 23 = 0.8261** (against its 12 of 13 = 0.9231) while the forward-looking version reads
  **0.3455** — a gap of **+0.4806** that is definition and nothing else. **E85 stays `keep`** (its
  primary was median `range_wave`; B31 declared the class summary lossy) and takes a **wording**
  correction to what its second number licenses. **CANDIDATE AMENDMENT, not adopted this cycle**
  (item-34.5 precedent): *where `B41(ii)` is computed ACROSS a dimension — waves, anchors,
  subpopulations, lenses — it must be printed beside a FORWARD version that screens on one level and
  scores the others, and the pair reported together in the way B41 already requires of its own two
  companions.* **B41 was adopted because the absorbing class manufactures AGREEMENT; its own remedy
  manufactures STABILITY.**

- **NEW ITEM 40.3 — A DETECTOR THAT READS THE LEDGER CANNOT BE RUN AFTER THE LEDGER NAMES ITS
  FAMILY.** U47, `inconclusive`, and the defect is new in kind. `coverage.py`'s `LEDGER_FILES`
  includes `RESEARCH_LOG.md`, and this cycle's pre-registration **names all 23 untouched columns** —
  so the detector run inside the experiment reported **192 of 192 micro columns touched (100.0%)**
  and **0 untouched**, against the **34** the B1 gate had recorded on the same data minutes earlier.
  The corpus grew **1,816,777 → 1,836,114** characters in between, entirely the registration.
  **No outcome was seen**, so the repair was admissible in the same cycle (E84 → E85 precedent) and
  U48's clause 0 pinned the detector to `94e541d`, returning **0 missing, 0 extra** against the
  gate's list. **This is not E84's defect and not the peek rule:** E84's clause had the wrong
  **grain**, U47's had the wrong **revision**. It is the mirror image of item 39.3 — there an audit
  artifact excluded a column it had never computed; here the **registration** excluded the columns it
  existed to open. **CANDIDATE RULE, not adopted this cycle:** *any experiment whose family is
  defined by a detector that reads the ledger must pin that detector to a git revision at or before
  the cycle's own pre-registration, and print the set difference against the B1 gate's recorded
  list.* `coverage.py` stays FIXED; the pin belongs in the experiment file, exactly as E85's
  cell-grain clause did.

- **NEW ITEM 40.4 — REGISTRABLE, AND THE DIAGNOSTIC IS FREE: AN IDENTICALLY-NAMED MICRO AND COUNTRY
  COLUMN REPRODUCE EACH OTHER ONLY WHERE THE MICRO COLUMN IS ASKED OF EVERYONE.** U48's post-hoc
  addendum, earning nothing. Of the 14 screened columns with a same-named country twin,
  `ask_med >= 99.99` gives **M3 PASS 2 of 2** at max |dev| **0.0000pp** and `ask_med < 99.99` gives
  **0 of 12** at min |dev| **28.19pp** — a **14 of 14** split with no exception. The reading is
  arithmetic (the micro rate sits on the column's own non-missing denominator and the country column
  on a base this project cannot see), **but `ask_med` is computable with no country file at all**,
  which makes it a free pre-test for a gate the loop currently discovers by running. **Registered
  form:** *across U38's 40 identically-named rate-valued micro/country pairs, does
  `ask_med == 100` separate M3 passes from M3 failures? Bar, interval, and the exceptions named.*
  It would also put a number on how much of the ledger's micro/country matching rests on a name.

- **NEW ITEM 40.5 — ITEM 37.2's ANCHOR-SPECIFICITY MECHANISM REPRODUCES PROSPECTIVELY ON A DIFFERENT
  BLOCK.** U48's addendum, earning nothing, and it strengthens item 37.2 without discharging it.
  The B42 leg's **retention** tracks `|r(anchor, asked-set)|` across the 21 items: Spearman
  **−0.6726** at `g20_any`, **−0.4297** at `account_t_d`, **−0.0239** at `save_any_t_d`; and on
  `fin36` the three anchors order exactly as the mechanism requires (**+0.8184 → retention 0.2794**;
  **+0.3303 → 0.8307**; **+0.4332 → 0.5981**). E82 read this off **three points** post-hoc on the
  `con` block; here it appears inside a leg registered in advance on a block with no relation to it.
  **Item 37.2's registered form — a grid wide enough to carry a bar — remains open and is now the
  best-supported unregistered item in the agenda.**

- **NEW ITEM 40.6 — E86's QUALIFICATIONS AND TWO NUMBERS WORTH CARRYING.** Post-hoc, labelled.
  (i) **`fin32_n33 × g20_any` moves +1.0760 on dropping CHINA alone** — the largest single-economy
  leave-one-out the ledger has printed — and `fin32_n33 × account_t_d` **+0.6623** on the same
  economy; both are CLEAN cells that fail to hold, so the widest instability in the family is one
  country's. B12 exists for exactly this and it is working. (ii) **`mixed-lens` is confirmed as a
  LENS-GAP phenomenon rather than a wandering correlation**: median `range_w` **0.3438** CLEAN
  against **0.3888** DIRTY (barely larger) while `|r_w − r_u|` at the screening wave is **0.0788**
  against **0.2823**. So item 39.5's *mechanism* reading survives even though its *criterion* fails —
  the two are separable and future write-ups must not merge them. (iii) The three `fin32_acc_s` cells
  sit at `neff` **2.81** on nominal n 31; the primary without them is **0.3519 / +0.0185**, verdict
  unchanged. (iv) **56 of 93 paths (60.2%) are non-monotone**, reproducing E85's 70.0% on a
  three-times-larger family.

- **NEW ITEM 40.7 — THE CYCLE SHAPE'S SLOT 1 POINTS AT NOTHING AND SHOULD BE AMENDED.**
  The 2026-08-15c shape asks slot 1 for an *untouched-module* pass. `coverage.py` now reports
  **0 untouched families in either file**. The nearest available thing — an **untouched-COLUMN** pass
  on the thinnest module — is what U48x/U48 ran, and it worked (24 columns, 21 eligible, a real
  screen). **Recommended amendment:** slot 1 reads *"an untouched-module pass where one exists,
  otherwise an untouched-COLUMN pass on the thinnest module by used-share, with the thinness
  statistic printed."* Recorded as a candidate rather than adopted, per the item-34.5 precedent.

- **B2.** The cycle's thin cell with its thinness statistic: **U48x/U48** on the **micro `fin`
  catch-all at 17 of 38 columns used = 44.7%**, the thinnest micro module, against a file-wide
  **158 of 192 = 82.3%**; **21 of its columns carried zero ledger mentions** at the gate revision.
  `coverage.py` reports 0 untouched *families*, so B2 is satisfied by **thinness**, as the
  2026-08-29 documentation obligation provides. **E86 is deliberately not the breadth cell** — it
  sits on `pan_dev`, `group=='all'`, the most-worked frame in the repo, because item 39.5 fell due
  on it.

- **B3.** **U47** and **U48x/U48** open a **NEW chain at position 1**, subject parent **none** (a
  module opening); U26x/U26 and E82 declared **METHOD, not lineage**. U47 is U48's *defective
  predecessor*, not its parent, because it produced no finding to descend from. **E86** takes subject
  parent **E85**, position **2 of the cap of 3** on `E85 → E86`. **TWO CAPPED CHAINS WERE NAMED AT
  THE GATE AND DELIBERATELY NOT ENTERED**, and both would have been the cycle's most attractive
  experiments: `U45x/U45 → E82 → E83` is at **3 of 3**, so **item 37.7**'s registered form was not
  run although item 40.5 now makes it the best-supported open item; and the U24 ruler chain
  (`U24 → U27 → U30 → U31`) is capped, so the ruler's within-country absorption reading was not run.
  Both are recorded for a later cycle after a jump. `E31 → E74` remains uncapped at 1 of 3, again
  not entered.

- **B26. Declared in advance and honoured.** No status of any existing finding moved. **E85 stays
  `keep`** with every number intact and takes a **wording** correction to what its derived
  class-agreement summary licenses; E82, E78, U45, U46 and U41 are untouched. E86's family is fresh
  by construction and re-rules no ruled cell, so the asymmetry was not engaged on the primary.

- **ITEMS CLOSED BY THIS CYCLE: 39.5** (by E86 — the criterion is rejected as registered, and the
  gap is located in E85's denominator). **B42's first prospective use is RUN** by U48 (item 40.1) —
  a rule obligation rather than an agenda item.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.2**, **37.7**, **38.1**, **38.2**,
  **38.3**, **39.2**, **39.3**, **39.6**, **39.7**, **40.2**, **40.3**, **40.4**, **40.5**, **40.7**.

- **B17. PAID 2026-09-24** by U48x/U48, one day early (due 2026-09-25). **Next due 2026-09-27.**

- **B18 state after this cycle.** Corrections **0 of 5** against `PAPER_DRAFT_v12.md`. Count **6**
  (E83, E84, E85, U47, U48, E86 since the reset at experiment count 153; U48x is exploratory and is
  counted the way E80x was, i.e. not toward the trigger). Next cycle's arithmetic as four numbers:
  **count 6 · budget 2 · sum 8 · threshold 10** → `8 < 10`, **does NOT fire. The next cycle is a
  normal cycle.** The cycle after it reaches **count 8 · budget 2 · sum 10**, which **FIRES** under
  B18.2, so the next wrap-up should expect to write that pre-commitment.

## Addendum (2026-09-25 scheduled slot, from the E87x/E87/E88 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 6**
  (E83, E84, E85, U47, U48, E86 since the reset at experiment count 153 on 2026-09-23; U48x is
  exploratory and is not counted) · **budget 2** · **sum 8** · **threshold 10** → `8 < 10`, does not
  fire; corrections **0 of 5** against `PAPER_DRAFT_v12.md`. Normal cycle, **two registered
  experiments** plus one mandatory exploratory pass: **E87x** (`exploratory`), **E87** (`discard`),
  **E88** (`discard`). Ledger now **163 rows, 55 keeps**. **Both registered experiments discarded,
  and both rejections are informative.**

- **NEW ITEM 41.1 — B41's COMPANION TAKES THE ENTIRE THREE-ANCHOR AGREEMENT AWAY IN A SECOND MODULE,
  AND THE NUMBER IS ZERO.** E87's SECONDARY 1, registered and reported, deciding nothing. E78's
  three-anchor agreement — the evidence B38 was adopted on — replicates **out of module and lower**:
  **2 of 34 = 0.0588** untouched country `fin` items carry the same four-way class under all three
  anchors, against E78's **9 of 53 = 0.1698**. **Both agreeing items agree in `mixed-lens` at all
  three anchors (2 of 2 = 1.0000)**, so B41(ii)'s rate with `mixed-lens` excluded is **0 of 10 =
  0.0000**. **Every three-anchor agreement in this module is agreement in instability.** It is not a
  lens artifact — lens-only agreement reads **r_w 0.1765** against E78's 0.170 and **r_u 0.3824**
  against E78's 0.396, a near-exact out-of-module reproduction of both. **But which anchors agree is
  module-specific**: pairwise agreement here is 0.4706 (`g20_any`~`account_t_d`) / 0.3824
  (`g20_any`~`save_any_t_d`) / **0.1765** (`account_t_d`~`save_any_t_d`), and E78's lowest pair
  (0.358) was `g20_any`~`account_t_d` while its **highest** (0.472) was the pair that is lowest here.
  **Registrable:** *is the three-anchor agreement rate, with `mixed-lens` excluded, near zero in
  every module — i.e. is the four-way class an anchor-item property with no item margin at all?*
  Two modules is two points; a bar needs the rest.

- **NEW ITEM 41.2 — ITEM 37.2 IS CLOSED, REJECTED ON BOTH LEGS, AND THE VARIANCE DECOMPOSITION IS
  THE REASON.** E88, `discard`, and the registered prediction missed on the leg it was confident
  about. **L1** (the anchor main effect, item 37.2 as the agenda states it): mean within-triple
  Spearman(|r_ac|, shrink) **+0.2715 / +0.2880** against **+0.50**, with **0.0000** of 2,000
  triple-bootstrap draws clearing on either lens. **L2** (the word *alone*, never previously tested):
  `sp_A − sp_C` **−0.2736 / −0.1451** against ≥ 0, item-clustered bootstrap **[−0.3837, −0.1535]**
  and **[−0.2602, −0.0218]** — the **item**-conditioner term carries **more** than the anchor term
  (`sp_C` +0.4628 / +0.3863 against `sp_A` +0.1893 / +0.2412). **B39's decomposition on the balanced
  672-cell sub-grid is the headline: the ANCHOR main effect holds 0.41% of the variance in `shrink`
  weighted and 3.23% unweighted — the smallest of the six terms printed — against an item ×
  conditioner interaction of 32.6% / 39.8%.** This is **E79's lesson one level up**: E79 found a
  registered primary that tested the smallest term in its own design, and item 37.2 was *written* as
  the smallest term. **B26 declared in advance and honoured: E82 and U48 keep every number and every
  status.** What E88 writes against them is a **wording obligation** — both read anchor-specificity
  off `r(anchor, conditioner)` and neither computed `r_ic`; the reading holds where `|r_ic|` is large
  and roughly constant (E82's arm B, mean `r_w` **−0.7640** on the routing rate) and not on a
  rule-chosen family, where this grid's `|r_ic_w|` spans **0.0015–0.9729**. **The B42 partial leg is
  not weakened by this** — it is precisely the case `r_ic` large by construction.

- **NEW ITEM 41.3 — REGISTRABLE, AND IT IS THE HONEST SUCCESSOR TO ITEM 37.2: the shrink's
  INTERACTION term, which is where 33–40% of it lives.** E88's decomposition, post-hoc and earning
  nothing. The item × conditioner interaction is the largest term in the design by a factor of about
  two over the next, on both lenses (**+0.3262 / +0.3976** against an item main effect of 0.1507 /
  0.1014). **Registered form:** *is the shrink a partial produces on a cell predicted by the product
  `|r_ic| · |r_ac|` — the actual numerator term — with a bar, on a family whose `|r_ic|` spans the
  file's range?* The algebra names the candidate; nothing in the ledger has ever tested it, and
  unlike item 37.2 it is not a term the design can average away.

- **NEW ITEM 41.4 — THE COUNTRY `fin` CATCH-ALL IS OPEN, AND FOUR OF ITS UNTOUCHED COLUMNS REACH WAVE
  DEPTH 4.** E87x, exploratory. Of the 59 untouched columns, **34 clear the family rule** and
  **15 are multi-wave**; `fin37_39_acc`, `fin37_39a`, `fin37_39b` and `fin42_acc` report on 77 / 77 /
  77 / 71 economies in 2014/2017/2021/2024. **This is the rarest thing in the current coverage map —
  an untouched surface that supports a B14-compliant long-difference or all-windows design** — and
  this cycle deliberately did not spend it on a single-wave screen beyond the registered one.
  **Also structural and worth carrying: no mode-share block in the module sums to 1** (`fin45`
  closest at row-sum median 0.9430, `fin38_39` at 0.0676), so none is a decomposition and none may be
  described as one. **And the module's 2024 reporting sets reproduce E53's B20 split exactly** — a
  76-economy set missing only the Russian Federation, and a 71-economy set missing Algeria, China,
  Iran, Mauritius, Russia and Ukraine.

- **NEW ITEM 41.5 — THE ONE COUNTER-MOVING CELL IN 102 IS ANCHOR-SPECIFIC, AND ITS PARTIAL RUNS THE
  WRONG WAY.** E87, post-hoc and labelled. `fin6m_s` × `account_t_d` reads **−0.3188 / −0.3050** and
  is `independent` at `g20_any` and `mixed-lens` at `save_any_t_d`, so **B38 bars it from being
  worded as a property of the item**. Its B42 partial on its own identified base does not remove the
  class — it **strengthens** it, −0.3188 → **−0.8311**, `counter-moving` → `restatement`. Across the
  seven `_s` members, **8 of 21 available cells lose their class to the partial on their own base**.
  **Every prior B42 firing in this ledger removed a class; this is the first cell where conditioning
  on the base makes a margin look more counter-moving, not less.** Not registrable on its own — one
  cell — but it is the first counterexample to the shape of the rule's previous four uses.

- **B2.** The cycle's thin cell with its thinness statistic: **E87x/E87/E88** on the **COUNTRY `fin`
  catch-all at 34 of 93 columns used = 36.6%**, against a country-file-wide **229 of 429 = 53.4%**.
  It is the **thinnest country module by used-share that reports on 50+ developing-panel economies**
  (`fin13` is thinner at 5 of 30 = 16.7% but reports on 27 economies in 2024 and none in any earlier
  wave, which the registration states as the reason it was not taken). **59 of its columns carried
  zero ledger mentions** at the gate revision. `coverage.py` reports 0 untouched families in either
  file, so B2 is satisfied by thinness, as the 2026-08-29 documentation obligation provides.

- **B3.** **E87 opens a NEW chain at position 1**, subject parent **none** (a module-column opening);
  E87x is its *exploratory predecessor*, not its parent. **E88 takes subject parent E87, position 2
  of the cap of 3** on `E87x/E87 → E88`. **E82 and U48 are declared METHOD ancestors and not
  lineage, and the registration says why in terms: E82's own chain (`U45x/U45 → E82 → E83`) is at
  3 of 3 and was NOT entered**, which is exactly why item 37.2 was registered on a family of items,
  conditioners and economy sets that are all fresh rather than on E82's `con` cells. **The cap
  changed the design rather than blocking the question, which is the best outcome the rule can
  have.** The U24 ruler chain stays capped and unentered; `E31 → E74` remains uncapped at 1 of 3.

- **B17. NOT DUE.** Paid 2026-09-24 by U48x/U48; **next due 2026-09-27**. This cycle is
  country-stream only and says so at the gate. The quota is not skipped, it is not yet due.

- **B26. Declared in advance and honoured.** No status of any existing finding moved. **E82 and U48
  keep every number and every status**; E88 writes a **wording** obligation only. E78 is untouched —
  E87's SECONDARY 1 *reproduces* its figures rather than re-ruling them.

- **ITEMS CLOSED BY THIS CYCLE: 37.2** (by E88 — rejected on both registered legs; the anchor term is
  the smallest in its own design). No other item closed.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.7**, **38.1**, **38.2**, **38.3**,
  **39.2**, **39.3**, **39.6**, **39.7**, **40.2**, **40.3**, **40.4**, **40.5**, **40.7**, **41.1**,
  **41.3**, **41.4**, **41.5**.

- **B18 state after this cycle. THE NEXT CYCLE IS A DISTILLATION AND THIS IS A DATED
  PRE-COMMITMENT.** Corrections **0 of 5** against `PAPER_DRAFT_v12.md` — E88 writes a *wording*
  obligation against the ledger's own prose, not against a sentence v12 prints, and the audit at the
  rewrite must check that (B43 clause c). Count **8** (E83, E84, E85, U47, U48, E86, plus E87 and E88
  today, since the reset at experiment count 153; E87x is exploratory and is counted the way E80x and
  U48x were, i.e. not toward the trigger). Next cycle's arithmetic as four numbers: **count 8 ·
  budget 2 · sum 10 · threshold 10** → `10 >= 10`, **FIRES under B18.2. The next cycle registers no
  new experiments and produces `PAPER_DRAFT_v13.md`.** Under B18.1's precedent clause this written
  commitment binds even if a later reading of the arithmetic disagrees.

## Addendum (2026-09-26 scheduled slot, the TENTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; the arithmetic as four numbers** (standing requirement):
  **count 8** (E83, E84, E85, U47, U48, E86, E87, E88 since the reset at experiment count 153 on
  2026-09-23; E87x and U48x are exploratory and are not counted) · **budget 2** · **sum 10** ·
  **threshold 10** → `10 >= 10`, **FIRES**. Corrections **0 of 5** — it does not fire on its own, and
  this is the **first firing in the series whose gate recorded no corrections at all**. The previous
  cycle's dated pre-commitment binds under B18.1's precedent clause. Output: **`PAPER_DRAFT_v13.md`**;
  v12 SUPERSEDED with its corrections block closed and frozen at **zero**. Ledger unchanged at **163
  rows, 55 keeps** — a distillation registers nothing. **Counter RESET at experiment count 163.**

- **THE AUDIT FOUND THREE CORRECTIONS THE GATE HAD NOT COUNTED. Fourth consecutive rewrite in which the
  gate undercounted; third in which EVERY correction came from the audit.** All three are statements
  v12 made about the ledger's **own method**; **not one is a statement about the Findex panel**. Eleven
  distillations: **zero** data-side retractions, **thirty-one** method-side (per-draft **7, 1, 2, 0, 2,
  2, 0, 3, 5(+1), 2(+3), 0(+3)**).
  1. **v12's front-matter item 2, "which anchor loses the class is arithmetic, not substance"** —
     rejected by **E88** (item 37.2, which was also v12 §14 item 19). B43 clause (c).
  2. **v12 §13 item 14, "the next genuinely new surface is either the 2011→2014 transition or the micro
     file", and "no block of comparable size is left"** — falsified by **E87x**. B43 clause (b).
  3. **v12 §13 item 24, "run on one fork, in one module"** — run three more times since, by **E83**,
     **U48** and **E87**, with three different outcomes. B43 clause (b).

- **NEW ITEM 42.1 — B43's OWN SELF-TEST RETURNS "AS MANY", AND THE TEST IS REPLACED RATHER THAN THE
  RULE.** B43 shipped with its falsification condition in the text: *"the next draft's corrections block
  should contain fewer sentences of its three kinds than v11's did (three); if it contains as many, the
  rule is decoration."* v11's held three; v13's holds three. **The test fails.** The rule is kept because
  the test did not separate two opposite channels: B43 is a **detector**, not a **deterrent** — all
  three of v13's corrections were found *by running B43's clauses as an audit*, and all three would
  otherwise have been reprinted. The corrections count therefore measures the **audit's yield**, and a
  falling count would be as consistent with a lazy audit as with a careful draft. **Replacement test,
  adopted in the amendment:** *has the B18 corrections branch ever counted, AT THE GATE, a sentence of
  B43's three kinds?* In four rewrites it never has — all eleven audit-found corrections came from the
  audit. **General form, offered as an obligation rather than a numbered rule (one instance):** a rule's
  self-test must name **which channel** it measures.

- **NEW ITEM 42.2 — THE PROTOCOL GOVERNS CLAIMS AND NOT FAMILIES, AND THIS CYCLE PAID FOR IT TWICE.**
  Two of the eight experiments behind this draft (**E84**, **U47**) returned `inconclusive` having
  **computed no statistic at all**, because the rule that *populates the family* emptied it — the
  ledger's `inconclusive` count doubled from two to four in eight experiments. The two defects are
  mirror images: E84's freshness clause had the wrong **grain** (column where the peek rule tests cell),
  U47's detector had the wrong **revision** (read the ledger at HEAD and counted its own
  pre-registration). Neither was catchable by a pre-registration, a threshold, a bootstrap or a gate,
  **because all of those run after a family exists**. Adopted as **B45** and **B44** respectively; B32
  and B34 are the nearest predecessors and both govern how a family is *named* and *compared*, not
  whether the rule that builds it can see what it is meant to see.

- **NEW ITEM 42.3 — A COVERAGE FIGURE IS A FIGURE AT A REVISION.** `coverage.py` at this cycle's gate
  reports micro coverage **192 of 192 = 100.0%**; at U48's clean pin `94e541d` it reports **158 of 192 =
  82.3%**. The difference is entirely column names written into `RESEARCH_LOG.md` by the registrations
  that opened those columns. B44 requires the pin and the set difference; the draft carries the caveat
  as §13 item 26. **Every coverage percentage in the repo should be quoted with a revision**, and the
  B1 gate's own figures are the ones to cite because they are taken before the cycle writes anything.

- **NEW ITEM 42.4 — REGISTRABLE, AND THE MOST VALUABLE OPEN ITEM IN THE REPO: the country `fin`
  catch-all's four columns at WAVE DEPTH 4.** `fin37_39_acc`, `fin37_39a`, `fin37_39b` and `fin42_acc`
  report on **77 / 77 / 77 / 71** developing-panel economies in 2014 / 2017 / 2021 / 2024 and carry zero
  ledger mentions (E87x, item 41.4). Every other untouched cell in the country file fails either the
  wave-path requirement or the economy floor, so **this is the last place a B14-compliant
  long-difference or all-windows design can be posed on genuinely fresh columns.** The registration must
  carry B16's wave path beside any span, B20's fixed economy set (this module's 2024 reporting sets
  reproduce E53's six-economy attrition split exactly), a predicted sign (B15), and must not spend the
  surface on a single-wave screen. It is `PAPER_DRAFT_v13.md` §14 item 23. **This item supersedes the
  part of item 41.4 that merely recorded the surface; 41.4 is CLOSED into it.**

- **NEW ITEM 42.5 — TWO CONSECUTIVE CYCLES OF EIGHT HAVE ASKED NOTHING ABOUT THE PANEL, AND THE KEEP
  RATE IS FALLING.** All sixteen experiments behind v12 and v13 are measurement-layer; v12's eight
  returned three keeps, v13's eight returned **one** (E85, immediately scoped by E86). The `measurement`
  design family now stands at **50 experiments and 5 keeps**, the worst rate in the ledger, with 22 of
  the 50 exploratory passes that cannot produce one. **This is not proposed as a fault** — three of
  v13's rejections were of propositions the ledger itself had proposed, one of them an item in the
  paper's own extension agenda, and B42's prospective firing on `fin36` (item 40.1) is the strongest
  argument the repo has produced for its own method. It is recorded so the next cycle notices it:
  **item 42.4 is the cheapest way to break the pattern**, and the cycle shape's slot 3 (a replication or
  promotion test on a standing keep) has not been exercised in either cycle.

- **B2 / B3 / B17 / B26 — NOT ENGAGED.** A distillation registers no experiments, so no breadth cell is
  chosen, no lineage is extended, and the micro quota is not spent. Chain positions carried unchanged
  from addendum 41.x: `U45x/U45 → E82 → E83` **capped at 3 of 3**; `E87x/E87 → E88` at **2 of 3**; the
  U24 ruler chain capped; `E31 → E74` at 1 of 3. **B17 next due 2026-09-27**, i.e. the next cycle.
  **B26 declared and honoured: no status of any finding moved.** What moved is which sentences the draft
  may print.

- **RULES ADOPTED THIS CYCLE: B44** (pin a ledger-reading detector to a revision and print the set
  difference against the B1 gate), **B45** (a freshness or peek-exclusion rule is written at CELL grain),
  **B46** (a registration that states in words what a statistic's sign means prints one worked cell).
  Plus two documentation obligations: the cycle shape's **slot 1** now reads *untouched-module pass where
  one exists, otherwise an untouched-COLUMN pass on the thinnest module by used-share, with the thinness
  statistic printed* (closes item 40.7), and **B43's replacement self-test** (item 42.1).

- **ITEMS CLOSED BY THIS CYCLE: 39.2** (adopted as B46), **39.3** (adopted as B45), **40.3** (adopted as
  B44), **40.7** (adopted as the slot-1 amendment), **41.4** (folded into the registrable item 42.4).
  **Item 40.2 stays OPEN as a candidate** — the forward twin for B41(ii) — because it has one instance
  and the series waits a cycle; it is `PAPER_DRAFT_v13.md` §14 item 26.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.7**, **38.1**, **38.2**, **38.3**,
  **39.6**, **39.7**, **40.2**, **40.4**, **40.5**, **41.1**, **41.3**, **41.5**, **42.4**, **42.5**.

- **B18 state after this cycle. THE COUNTER IS RESET AT EXPERIMENT COUNT 163.** Corrections **0 of 5**
  against `PAPER_DRAFT_v13.md`. Count **0**. Next cycle's arithmetic as four numbers: **count 0 ·
  budget 2 · sum 2 · threshold 10** → `2 < 10`, **does NOT fire. The next cycle is a normal cycle**, and
  **B17 is due on it**. The strongest candidates at this gate are **item 42.4** (the wave-depth-4
  surface, country stream, B14-compliant) and **item 40.4** (`ask_med` as a free pre-test, micro stream,
  which would pay B17 in the same cycle).

## Addendum (2026-09-27 scheduled slot, from the E89/U49 cycle)

- **B18 did NOT fire at the gate; the arithmetic as four numbers** (standing requirement): **count 0**
  (the counter was RESET at experiment count 163 by the 2026-09-26 distillation) · **budget 2** ·
  **sum 2** · **threshold 10** → `2 < 10`, does not fire; corrections **0 of 5** against
  `PAPER_DRAFT_v13.md`, whose block is empty. Normal cycle, **two registered experiments and NO
  exploratory pass** — slot 1's mandatory mapping pass was discharged by **E87x** (2026-09-25) on this
  exact surface, and the registration says so rather than repeating it. **E89** (`keep-general`),
  **U49** (`keep`). Ledger now **165 rows, 57 keeps**. **Both registered experiments KEPT** — the first
  cycle since 2026-09-21 in which both did.

- **NEW ITEM 43.1 — ITEM 42.4 IS CLOSED, SPENT WELL, AND IT BOUGHT THE LEDGER'S SECOND ALL-WINDOWS Δ
  KEEP.** E89, `keep-general`. `fin37_39_acc` co-moves with `g20_any` across the balanced 71
  developing-panel economies in **all three tested transitions on both lenses** — **+0.640/+0.642**
  (2014→17), **+0.480/+0.326** (2017→21), **+0.603/+0.341** (2021→24), intervals
  **[+0.442,+0.801] / [+0.119,+0.700] / [+0.234,+0.769]** weighted — and clears **B14's other branch**
  as a 2014→2024 long difference at **+0.414/+0.302** on a monotone path **4.57 → 5.72 → 9.39 →
  11.76pp**. 2011→14 is **UNREACHABLE** (0 economies, E87x), so this is every transition the data
  supports. G6 3 of 3, **E4 retention 0.61–1.07** so the judgment rule does not fire, B12's named
  effects **Bangladesh +0.065 / Thailand −0.200 / India −0.198**. **E42 was the only other
  all-windows Δ keep and it holds under one lens; this one holds under both.**

- **NEW ITEM 43.2 — REGISTRABLE, AND IT IS SLOT 3's READY-MADE JOB: the three items E89's primary
  REJECTED are a lens-split audit waiting to be run.** `fin37_39a` and `fin37_39b` clear +0.30
  **weighted in 3 of 3 windows and unweighted in only 1 of 3** — a lens split that is *stable across
  three transitions*, which no `discard-weighted` row in the ledger has ever been; every previous one
  (E16, E26, E48a, E50, E63, E68) was diagnosed on one or two windows. `fin42_acc` fails the opposite
  way: it passes the **long difference** on both lenses (+0.490/+0.538) and fails the **all-windows**
  primary on 2017→21 alone (+0.264/+0.241). **Registered form:** *is a lens split that survives three
  consecutive transitions the same object as one that appears in a single window — and does B21's
  ascent depth separate them?* B21 requires both stability depths wherever lenses disagree and this
  cycle did not compute them; that is the experiment. **Slot 3 has now gone four cycles unexercised
  and this is the cheapest way to exercise it on a keep that is one day old.**

- **NEW ITEM 43.3 — THE pp/LOG-ODDS TRAP HAS A NEGATIVE CASE FOR THE FIRST TIME, AND THE CONFIGURATION
  IS NAMEABLE.** E89's SECONDARY 2: **36 of 36** cells agree in sign between percentage points and the
  scale-free twin, and the twin is **larger** than pp in 30 of them. Every previous instance fired —
  E21, E43's secondary, E44's P2, E66's within-subgroup Δ→Δ — and B13's extension was written on the
  fourth. **What differs here: all four items rise MONOTONICALLY from a low base in the SAME direction
  as the anchor**, which is the one configuration in which a fixed pp move and a proportional move
  point the same way. **Registrable:** *does the pp/twin sign agreement rate across the ledger's Δ
  designs track co-monotonicity with the anchor, with a bar?* It would turn B13 from a blanket
  requirement into a predictor of when it bites — and B13 stays mandatory either way, because the
  configuration is only knowable after the paths are computed.

- **NEW ITEM 43.4 — `ask_med` IS A FREE PRE-TEST FOR M3, AND ITEM 40.4 IS CLOSED.** U49, `keep`, both
  bars, **zero exceptions**. ρ(`ask_med`, `dev_med`) = **−0.9040** [−0.9599, −0.7219] on 20 fresh
  pairs; the **five** at `ask_med` ≥ 99.99 (`fin42`, `fin30`, `fh2a`, `fin22f`, `fin24c`) reproduce
  their country twin at **exactly 0.000pp median and maximum**, all **fifteen** below it fail (5.300 to
  68.235pp), **separation margin +5.300pp with no overlap**, group means **0.000 against 25.167pp**.
  `ask_med` is computable **with no country file at all**, so the loop can now predict an M3 failure
  before spending an experiment on it. **B35 honoured: it is a DENOMINATOR statistic** and is worded as
  the share of respondents carrying a value, never as who was asked. The **one** counterexample in the
  repo stays where it was — `fin22a`, ask 100.00, `dev_med` **2.932pp**, in the peeked arm, 1 of 13.

- **NEW ITEM 43.5 — A FAMILY OF 74 MICRO/COUNTRY PAIRS EXISTED ONLY BECAUSE OF A CONSTANT, AND 49 OF
  THEM ARE STILL OPEN.** U49's clause 0. U38 reported **74 of its 116** name matches as "not
  rate-valued" and audited the 42 `con*` ones; **all 74 are two-valued Yes/No items**, and the
  exclusion is entirely that the `fin` block codes DK/RF **3/4** where the `con` block codes them
  **8/9**, against U38's fixed `CODES = {7,8,9,97,98,99}`. **B30 clause 3 says a harness declaration
  is evidence and not authority; this says the same of an experiment's OWN CONSTANT**, and the
  candidate clause is worth writing down: *a code set is a declaration about the data and must be
  derived per block, never fixed file-wide.* After U49's corrected exclusion set, **49** of these pairs
  are fresh and **46** enter — a real micro surface, and the post-hoc reading on it (ρ **−0.8076**,
  8 of 8 exact, 0 of 38 passing, margin +5.300pp) is **not** a keep and **is** a registrable
  replication.

- **NEW ITEM 43.6 — CANDIDATE RULE, recorded and NOT adopted (the item-34.5 precedent): a freshness
  detector is keyed on the RELATION an artifact records, and the registration names that relation per
  artifact.** U49's clause 2 wrote B45's cell-grain test at **schema-word** grain — `does this header
  contain med_dev / max_dev / m3` — and `e72x_bases.csv` carries `med_dev_pp` while holding a
  **country-only** implied-base statistic that reads no micro file. It excluded **26** candidates by
  itself: **51 excluded where 25 are correct**. The verdict stands as run (the outcome was already
  visible in the run's own peeked arm, so the E84 → E85 repair route was closed; U38's Claim B is the
  precedent), and the corrected family reproduces the finding. **The symmetric half is the part worth
  having:** the detector found **three** correct exclusions the hand-written list of 22 had **MISSED**
  (`fin17b`, `fin17e`, `fin17f`, in `u33_addendum.txt`). **A hand list and a detector fail in opposite
  directions, and B44's set-difference requirement is what caught both.** B45 moved the grain from
  column to cell; this moves it from cell-by-schema-word to cell-by-relation, which is what B45's own
  text already said.

- **NEW ITEM 43.7 — E79's LESSON HAS NOW REPEATED ON A DESIGN THAT KNEW ABOUT IT.** E89's orthogonal
  B39 decomposition over its balanced 4 × 3 × 3 grid puts the **ITEM main effect LAST on both
  lenses — 3.04% weighted, 5.82% unweighted** — against window **35.82% / 20.39%**, anchor
  **25.83% / 31.65%** and anchor × window **20.01% / 22.97%**. The primary tested nearly the smallest
  term in its own design, **and B39 was in force and honoured**: the registration named the term, the
  decomposition was printed, and the keep was scoped to one item × anchor pair instead of the block.
  **B39 did not prevent the design; it converted an over-claim into a scope limit**, which is the most
  a rule of this kind can do. Worth recording as evidence in B39's favour rather than against it.

- **B2.** The cycle's thin cell with its thinness statistic: **E89** on the **country `fin`
  catch-all**, **34 of 93 columns used = 36.6%** at E87x's pin `60bc461` (**69 of 93 = 74.2%** at
  today's B1 gate `2d73561`, the difference being entirely names written into the log by the
  2026-09-25 registrations — item 42.3), against a country-file-wide **264 of 429 = 61.5%**; and on the
  **2014→2017** and **2017→2021** transitions, not only 2021→2024. **U49** on the **74 identically-named
  non-`con` micro/country pairs U38's own code set discarded** — a surface created by a constant rather
  than by absent data.

- **B3.** **E89 opens a NEW chain at position 1**, subject parent **none** (a fresh-column Δ design);
  E87x is its exploratory identifier, not its parent (the E87 precedent). Design ancestors **E28/E59**
  declared as METHOD. *Stated in the registration so it cannot be discovered later:* a reader counting
  `E87x/E87 → E88 → E89` puts E89 at **3 of 3**, and no further experiment may extend that chain.
  **U49 takes subject parent `U48`, position 2 of 3** on `U48 → U49`; **U38** is a FAMILY-and-METHOD
  ancestor and was not entered as lineage (under `U32 → U38 → U49` the chain sits at 3 of 3, within the
  cap either way). `U45x/U45 → E82 → E83` stays **capped at 3 of 3**; the U24 ruler chain stays capped;
  `E31 → E74` stays at 1 of 3.

- **B17. DUE AND PAID** by U49. **Next due 2026-09-30.**

- **B26. Declared in advance and honoured.** No status of any existing finding moved. E89 computes a
  relation no committed artifact holds for its columns and E89's own reporting repairs change no
  number; U49's corrected-family reading is post-hoc and earns nothing. The asymmetry was declared
  before the answers were visible.

- **ITEMS CLOSED BY THIS CYCLE: 42.4** (by E89 — the wave-depth-4 surface is spent, on both branches of
  B14) and **40.4** (by U49 — `ask_med` separates M3 outcomes at ρ −0.9040 with zero exceptions). No
  other item closed.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.7**, **38.1**, **38.2**, **38.3**,
  **39.6**, **39.7**, **40.2**, **40.5**, **41.1**, **41.3**, **41.5**, **42.5**, **43.2**, **43.3**,
  **43.5**, **43.6**, **43.7**.

- **B18 state after this cycle.** Corrections **0 of 5** against `PAPER_DRAFT_v13.md` — nothing this
  cycle contradicts a sentence v13 prints; on the contrary, **E89 falsifies nothing and CONFIRMS v13's
  correction 2**, which said this surface existed. Count **2** (E89, U49 since the reset at experiment
  count 163). Next cycle's arithmetic as four numbers: **count 2 · budget 2 · sum 4 · threshold 10** →
  `4 < 10`, **does NOT fire. The next cycle is a normal cycle** and **B17 is not due on it** (next due
  2026-09-30). The strongest candidates at this gate are **43.2** (the three-window lens split, which is
  slot 3's first job in four cycles and sits on a keep one day old) and **41.3** (the shrink's
  interaction term, the honest successor to the rejected item 37.2).

## Addendum (2026-09-28 scheduled slot, from the E90/E91 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v13.md`. **E90** `discard`, **E91**
  `discard-weighted`. Ledger **167 rows, 57 keeps**. Slot 3 exercised twice.

- **ITEM 43.2 CLOSED (by E90, answered NO).** A lens split recurring across transitions is not deeper
  than a single-window one: ascent medians **2.0 vs 2.5**, D **−0.5**, `p_perm` 0.815. **4 of 10**
  recurrent splits close on removing **Mongolia** alone; **5 of 10** weighted passes fall on one giant
  (Thailand, India, Brazil). **Stability across windows is not stability within a window.** Worth
  carrying to the next draft as a wording obligation on E89's scope sentence: `fin37_39a`/`fin37_39b`
  are *weighted-lens-only because of named single economies*, not *a stable lens split*.

- **NEW ITEM 44.1 — REGISTRABLE: is the E89/E91 magnitude gap a RANGE-RESTRICTION effect?** E91 found
  E89's keep cell positive in 4 of 4 high-income cells at roughly half the developing-panel magnitude,
  with `g20_any` at **87 → 90 → 94%** and SD of Δ`g20_any` ≈ **5.5pp**. *Registered form:* within the
  developing panel, does r(Δ`fin37_39_acc`, Δ`g20_any`) fall when the sample is restricted to economies
  whose `g20_any` is above a fixed high level (e.g. ≥ 80% at the window start), with the SD of Δanchor
  printed beside it? Predicted sign NEGATIVE (restriction lowers r). Needs its own chain (the E89 chain
  is capped); subject parent `none`, design ancestor E91.

- **NEW ITEM 44.2 — B21's depth-1 economies are a list worth keeping.** Across E90 and E91 the depth-1
  removals are **Mongolia, Thailand, India, Brazil, Greece, Poland, Korea, Chile**. A ledger-wide
  count of how often a *single named economy* decides a lens verdict — across every B21 report in the
  log — would say whether the 0.30 bar is routinely a one-economy bar. Audit, micro-free, cheap.

- **B3.** The E89 chain (`E89 → E90 → E91`) is **CAPPED at 3 of 3**. **B17 next due 2026-09-30.**
  **B26 honoured:** no status moved.

- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.** Strongest candidates:
  **44.1** (range restriction, a question about the panel), **41.1**, **43.3**, and — B17 permitting —
  a micro experiment on **43.5**'s 46-pair surface only if a genuinely unpeeked relation can be named.

## Addendum (2026-09-29 scheduled slot, from the E92/U50 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v13.md`. **E92** `inconclusive`, **U50** `keep`. Ledger
  **169 rows, 58 keeps**. Slot 2 (micro) and slot 3 taken; slot 1 not taken (0 untouched modules).

- **ITEM 44.1 CLOSED AS UNTESTABLE ON THIS FRAME (E92).** The developing panel's `g20_any` sits at
  23–44pp medians; a start-level median split does not narrow the spread of Δ`g20_any` (premise 1 of 3).
  Range restriction cannot be manufactured where there is no ceiling.

- **NEW ITEM 45.1 — REGISTRABLE: the Thorndike bridge as a registered test.** E92's unbarred secondary
  lifted E91's high-income r's to +0.35…+0.50 after correcting for their SD ratio of 1.45–1.83. A
  registered form: *on the pooled 111-economy set (71 dev + 40 high-income), does a range-matched
  subsample of developing economies — drawn so its SD(Δ`g20_any`) equals the high-income SD — give r
  within ±0.10 of E91's?* This replaces the formula's linearity assumption with a resampling one.
  Subject parent `none`, design ancestor E92.

- **NEW ITEM 45.2 — THE FIVE-STREAM ORDERING IS COMPLETE (U50).** Pensions +6.5 < transfers +7.4 <
  agriculture +14.2 < utilities +26.1 < wages +35.3; absorption 69.0 / 66.6 / 49.4 / 30.3 / 30.9%.
  The two institutional-payer streams are indistinguishable on both numbers. **Both are pooled-only
  and composition-unverified** (0 economies clear M2 in both cells), and both are fragile at 5pp
  (82–84% of draws). A registrable next step is a **rank test on the five-stream ordering** with the
  economy-cluster bootstrap (share of draws preserving institutional < private), which would not
  need per-economy cells. The U14 chain is capped, so it needs a fresh subject parent.

- **B17 PAID** by U50, next due **2026-10-02**. **B3:** `U14 → U23 → U50` CAPPED. **B26 honoured.**
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-09-30 scheduled slot, from the E93/E94 cycle)

- **B18 did NOT fire; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v13.md`. **E93** `discard`, **E94** `discard`. Ledger
  **171 rows, 58 keeps**. Slot 1 not taken (0 untouched modules), slot 2 not due (B17), slot 3 = E94;
  the B2 cell was taken on the thin `education` / `age_cat` / `laborforce` frames and the 2011 wave (E93).

- **ITEM 45.1 CLOSED (E94, answered PARTLY).** Range restriction attenuates the developing-panel
  r(Δ`fin37_39_acc`, Δ`g20_any`) by **−0.225 / −0.150** (unweighted), but the restricted value misses
  E91's high-income r by **0.166 / 0.139 in opposite directions**. The weighted lens does not attenuate
  in 2014→17. The Thorndike formula and the resampling disagree by ~0.3 in 2017→21.

- **NEW ITEM 46.1 — the gap panel's within/across split, recorded.** E93: 61.5–63.9% of developing
  economies narrowed each log-odds gap 2011→24 (within-country), and r(headline growth, gap change) is
  **−0.29…+0.17** weighted, **−0.25…−0.02** unweighted (across economies) — no axis near the bar once
  India is removed. A fifth demonstration for B22 that the two objects come apart. **Not registrable as
  a follow-up on the same pair**; a registrable successor would have to name a *different* cross-economy
  covariate of gap change (e.g. starting gap level — a regression-to-the-mean test, whose null must be
  built by resampling measurement error).

- **NEW ITEM 46.2 — the location mismatch in E94 is the remaining untested term.** Matched draws sat at
  Δ`g20_any` ≈ +9pp against the high-income +4…+6pp. A draw matched on BOTH mean and SD is the only
  remaining form of the range bridge; it should be registered only if the next draft still carries the
  E89 scope sentence as open.

- **B3:** `E92 → E94` at 2 of 3; E93 opens a new chain at 1 of 3. **B17** next due **2026-10-02**.
  **B26 honoured:** no status moved.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → B18 FIRES. The next cycle is the
  ELEVENTH distillation cycle and registers no experiments.**

## Addendum (2026-10-01 scheduled slot, the ELEVENTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E89, U49, E90, E91, E92,
  U50, E93, E94 since the reset at 163) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**.
  Corrections **0 of 5**. Output **`PAPER_DRAFT_v14.md`**; v13 SUPERSEDED, block frozen at **zero**.
  Ledger unchanged at **171 rows, 58 keeps**. **Counter RESET at experiment count 171.**

- **THE AUDIT FOUND TWO CORRECTIONS THE GATE HAD NOT COUNTED** (fifth consecutive undercount; both
  method-side): (1) v13 abstract *"every partial … design in the ledger has failed"* — partial family is
  **9 rows / 4 keeps** (E23, E24, E25, E82); latent at v13's own gate. B43 clause (a). (2) v13 §11
  Result 3 *"the ledger's best all-windows result is unweighted-only"* — **E89** clears both lenses in all
  three windows. B43 clause (b). Twelve distillations: **0** data-side, **33** method-side.

- **ITEMS CLOSED: 42.4** (spent by E89), **42.5** (answered by the record — six of eight panel questions,
  three keeps; documentation obligation in the amendment), **40.4** (U49), **44.2 folded into new item
  47.5**. **Items 45.2, 46.1, 46.2 carried as v14 §14 items 31, 32, 30.**

- **NEW ITEM 47.1 — the five-stream rank test** (v14 §14 item 31; was 45.2). Micro; would pay B17.
  Economy-cluster bootstrap share of draws with both institutional streams below all three private ones.
  Fresh subject parent required (U14 chain capped). **B17 is due on the next cycle**, and this is the
  cleanest micro candidate at this gate.
- **NEW ITEM 47.2 — the range bridge matched on mean AND spread** (v14 §14 item 30; was 46.2).
  `E92 → E94` is at 2 of 3, so it is the chain's last slot.
- **NEW ITEM 47.3 — starting gap as the cross-economy covariate of gap change** (v14 §14 item 32; was
  46.1), with a resampled measurement-error null. Thin frames — pays B2.
- **NEW ITEM 47.4 — E89's siblings with their deciding economies registered** (v14 §14 item 29). The
  E89 chain is capped; needs a fresh parent and must be posed under B48.
- **NEW ITEM 47.5 — ledger-wide count of one-economy lens verdicts** (v14 §14 item 33; was 44.2).

- **RULES ADOPTED THIS CYCLE: B47** (closed-form correction beside its resampling, or with its
  assumption named), **B48** (stability across windows prints depth within each window), **B45
  addendum** (freshness clause names the relation per excluding artifact). **B26 honoured: no status
  moved.** B2 / B3 / B17 not engaged; chain positions carried: `E89 → E90 → E91` capped, `U14 → U23 →
  U50` capped, `E92 → E94` 2 of 3, `E93` 1 of 3, `U48 → U49` 2 of 3.

- **ITEMS CARRIED FORWARD, live and unregistered:** **26.3**, **27.6**, **29.1**, **29.2**, **29.3**,
  **30.1**, **30.4**, **30.5**, **30.6**, **31.2**, **31.5**, **32.1**, **33.2**, **33.6**, **34.2**,
  **34.4**, **35.5**, **35.6**, **36.3**, **36.5**, **36.6**, **37.7**, **38.1**, **38.2**, **38.3**,
  **39.6**, **39.7**, **40.2**, **40.5**, **41.1**, **41.3**, **41.5**, **47.1–47.5**.

- **Next cycle: count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire. B17 is DUE (2026-10-02).**

## Addendum (2026-10-02 scheduled slot, from the U51/E95 cycle)

- **B18 did NOT fire; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v14.md`. **U51** `discard`, **E95** `discard`. Ledger
  **173 rows, 58 keeps**. Slot 1 not taken (0 untouched modules); slot 2 = U51 (**B17 PAID**, next due
  **2026-10-05**); B2 cell = E95 on the thin `education` / `age_cat` / `laborforce` frames and the 2011 wave.

- **ITEM 47.1 CLOSED (U51).** The rank claim "both institutional streams below all three private ones"
  fails at the 95% level: D = +6.75 [−3.56, +14.79], D > 0 in 89.1% of draws, agriculture binding in
  99.5%. Utilities and wages exceed both institutional streams in 100% of draws; the mean contrast M =
  +18.21 [+11.26, +24.43]. **Considered and NOT counted as a correction:** v14 ¶85 / §9.10 print the
  ordering as point estimates, which remain exact; v15 should add the interval and print the pattern as
  **institutional ≈ agriculture < utilities < wages**. v14 §14 item 31 closes.
- **ITEM 47.3 CLOSED (E95).** 0 of 3 axes on the split-baseline design (−0.257 / −0.200 / +0.067 weighted).
  The same-wave naive design reads −0.31 to −0.67 — regression to the mean worth up to **0.69 in r**.
  v14 §14 item 32 closes.
- **NEW ITEM 48.1 — rule candidate (record, do not adopt outside a distillation):** any `level-to-change`
  design whose X is measured in the same wave Y's change starts from must print the split-baseline twin
  (X from a separate wave), because the shared sampling error manufactures a negative r. A registrable
  audit: re-run the ledger's 7 earlier `level-to-change` rows with a split baseline (all were discards,
  so this is an audit of method, not a rescue — B26 forbids promotions on a new statistic anyway).
- **NEW ITEM 48.2 — U51's registration defect, recorded:** a B30 check bar copied from a sibling
  experiment (U50) contradicted the family's own recorded coding (U23: `pay_utilities` code 1 at account
  0.963). Caught by an ABORT before any outcome; repaired under the E84 → E85 precedent.
- **B3:** `E93 → E95` at 2 of 3; U51 opens a new chain at 1 (subject parent none, data ancestors
  U14/U23/U50 disclosed). **B26 honoured:** no status moved.
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.** B17 not due until 2026-10-05.

## Addendum (2026-10-03 scheduled slot, from the E96/E97 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v14.md`. **E96** `discard`, **E97** `discard`. Ledger
  **175 rows, 58 keeps**. Slot 1 not taken (0 untouched modules); slot 2 not due (B17 next due
  **2026-10-05**); slot 3 = E97; B2 cell = E96 (thin frames + 2011 wave).
- **ITEM 47.2 CLOSED (E97).** Mean-and-SD matching reaches the high-income r in 2017→21 (+0.268 vs
  +0.324) but not 2014→17 (+0.555 vs +0.254); re-centring RAISES r in both windows (opposite of the
  registered direction). v14 §14 item 30 closes; the range explanation of E89's reach is exhausted.
- **NEW ITEM 49.1 — the gap panel's reliability ceiling (E96), for the next draft.** Lag-1 cross-wave
  r of the log-odds gaps is only +0.49…+0.62; 13-year r +0.18…+0.53. Any cross-economy claim on a
  single-wave gap should state this ceiling. Candidate rule (record, do not adopt outside a
  distillation): a cross-economy correlation with a single-wave gap prints the gap's adjacent-wave r.
- **NEW ITEM 49.2 — coverage.py detector artifact, recorded.** `fin32_33_34b/d`, `fin32_33_acc`,
  `fin32_n33_34d` read as untouched because E61 named them by the shorthand `fin32_33_34a..d`. Not a
  fresh surface. (coverage.py is fixed; the note is the remedy.)
- **NEW ITEM 49.3 — what separates developing and high-income economies on E89's cell in 2014→17** is
  not the anchor's distribution. A registrable successor would need a named economy-level covariate,
  posed with a fresh subject parent.
- **B3:** `E93 → E95 → E96` CAPPED; `E92 → E94 → E97` CAPPED. **B26 honoured:** no status moved.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.** B17 due 2026-10-05.

## Addendum (2026-10-04 scheduled slot, from the U52/E98 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v14.md`. **U52** `discard`, **E98** `discard`. Ledger
  **177 rows**. Slot 1 not available (0 untouched modules); slot 2 = U52 (**B17 PAID** a day early, next
  due **2026-10-07**); B2 cell = E98 (thin frames, all four transitions incl. 2011→14).
- **ITEM 49.1 PARTLY ANSWERED (U52).** Respondent-level sampling error ≈ 0.18–0.24 of the 2024 cross-economy
  gap variance on age/labour force (point; weighted intervals too wide to keep). The labour-force gap's
  low lag-1 r (≈ 0.52) sits ~0.26 below its 2024 reliability (≈ 0.78): wave-to-wave movement or
  non-sampling error, not 2024 sampling error. The ceiling sentence for v15 should carry both numbers.
- **NEW ITEM 50.1 — tiny published subgroup cells.** The country file publishes Ukraine's 2024
  "primary edu or less" account rate on **7 respondents** (SE² ≈ 4.0 on the log-odds gap). Every
  education-gap experiment (E20/E21, E93, E95, E96, E98) included it. A registrable audit: list every
  pan_grp subgroup cell under the M2 floor via the micro file (2024 only) and re-run the affected
  education-axis headline statistics without them — method audit only (B26: no promotions).
- **NEW ITEM 50.2 — the education × age sign (E98, post-hoc).** Cross-axis split-wave r is negative
  (−0.47 w / −0.16 u). A composition channel is plausible (cohort education expansion: the young are
  the educated). Registrable in the micro file as a single-wave check: the within-economy education
  share of 15–24 vs 25+ against the two gaps, with a fresh subject parent. Weighted size is a top-5
  artifact (E4 0.35) — register unweighted as primary.
- **B3:** U52 opens a new chain (subject parent none; E96 ancestor disclosed); E98 opens a new chain at 1.
  **B26 honoured:** no status moved.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.** B17 due 2026-10-07.

## Addendum (2026-10-05 scheduled slot, from the U53/E99 cycle)

- **B18 did NOT fire; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v14.md`. **U53** `discard`, **E99** `discard`. Ledger
  **179 rows, 58 keeps**. Slot 1 not available (0 untouched modules); slot 2 = U53 (**B17 PAID** early,
  next due **2026-10-08**); slot 3 / B2 cell = E99 (thin `education` frame, 2011→24 long difference).
- **ITEM 50.2 CLOSED (U53).** The cohort-composition channel narrows BOTH gaps (age leg r_u −0.33 kept-size,
  education leg −0.23 under the bar), so it adds positive covariance and cannot produce E98's negative
  sign; partialling it out makes the sign more negative. E98's education × age sign is **unexplained**.
- **ITEM 50.1 CLOSED (E99, answered PARTLY).** Six sub-M2 2024 education cells understate E96's 13-year
  persistence by ~0.10 (u); the 2021→24 understatement is one cell (Ukraine, 7 respondents). For v15:
  the reliability-ceiling sentence should note the sub-floor cells, and the listing (42 economies on
  education, 44 on age_cat with a cell < 100) belongs in the data-limits section.
- **NEW ITEM 51.1 — candidate rule (record, do not adopt outside a distillation):** any experiment on a
  pan_grp axis prints the count of its economies whose 2024 cell is below M2 (e99_cells_listing.csv is
  the lookup), and an M2-floor sensitivity of its primary.
- **NEW ITEM 51.2 — E98's sign, the remaining candidate.** With composition retired, a registrable
  successor needs a different named economy-level covariate (e.g. the 25+ share of the adult population,
  or the headline account level, which bounds both gaps through the logit's ceiling), fresh subject parent.
- **B3:** `E98 → U53` at 2 of 3 (strict reading); `U52 → E99` at 2 of 3 (strict reading). **B26 honoured.**
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → B18 FIRES. The next cycle is the TWELFTH
  distillation cycle and registers no experiments.**

## Addendum (2026-10-06 scheduled slot, the TWELFTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (U51, E95, E96, E97, U52,
  E98, U53, E99 since the reset at 171) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**.
  Corrections **0 of 5**. Output **`PAPER_DRAFT_v15.md`**; v14 SUPERSEDED, block frozen at **zero**.
  Ledger unchanged at **179 rows, 58 keeps**. **Counter RESET at experiment count 179.**
- **THE AUDIT FOUND TWO CORRECTIONS THE GATE HAD NOT COUNTED** (sixth consecutive undercount; both
  method-side): (1) v14 §10.5 *"its cross-economy counterpart does not exist"* — a null read as an
  absence on a gap ranking with adjacent-wave r ≈ +0.5 (E96/U52); B43 clause (b). (2) v14 Appendix A was
  not regenerated ("All 163 experiments", v13's design rates and interval paragraphs); B43 clause (a).
  Considered and not counted: the five-stream headline (ruled by 48.x before this audit). Thirteen
  distillations: **0** data-side, **35** method-side.
- **RULES ADOPTED: B49** (split-baseline twin for shared-wave `level-to-change`; from 48.1), **B50**
  (adjacent-wave r beside any cross-economy correlation on a single-wave gap; from 49.1), **B51** (sub-M2
  2024 cell count + floor sensitivity on `pan_grp`-axis experiments; from 51.1). **B26 honoured: no
  status moved.**
- **ITEMS CLOSED: 48.1, 49.1, 51.1** (adopted as rules); **47.1, 47.2, 47.3** were closed by their runs
  (v14 §14 items 30–32 marked CLOSED in v15).
- **NEW ITEM 52.1 — the split-baseline audit of the seven earlier `level-to-change` rows** (v15 §14 item
  34; the registrable half of 48.1). Audit of method only; B26 forbids promotions.
- **NEW ITEM 52.2 — E98's education × age sign with a non-composition covariate** (v15 §14 item 35; was
  51.2). Candidates: 25+ population share; headline account level (logit ceiling). Unweighted primary;
  fresh subject parent.
- **NEW ITEM 52.3 — E89's 2014→17 developing / high-income separation with a named economy-level
  covariate** (v15 §14 item 36; was 49.3). E92 → E94 → E97 capped; fresh subject parent.
- **NEW ITEM 52.4 — E93 re-read beside its ceiling** (v15 §14 item 38). Audit under B50/B47.
- **ITEMS CARRIED FORWARD, live and unregistered:** 26.3, 27.6, 29.1–29.3, 30.1, 30.4–30.6, 31.2, 31.5,
  32.1, 33.2, 33.6, 34.2, 34.4, 35.5, 35.6, 36.3, 36.5, 36.6, 37.7, 38.1–38.3, 39.6, 39.7, 40.2, 40.5,
  41.1, 41.3, 41.5, 47.4, 47.5, 48.2 (recorded), 49.2 (recorded), 52.1–52.4.
- **Next cycle (2026-10-07): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due
  **2026-10-08** (paid 2026-10-05 by U53). Slot 1 remains unavailable (0 untouched modules); B51 applies
  to any registration on the thin frames.

## Addendum (2026-10-07 scheduled slot, from the E100/E101 cycle)

- **ITEM 52.2 CLOSED (E100, DISCARD).** The headline account level (logit ceiling) does not account for
  E98's negative education × age sign: D_u −0.019 [−0.070, +0.016]; H's pooled r with the gaps +0.11 / +0.00.
  The 25+ adult share (micro 2024) does not move the 2024 same-wave r either. **E98 chain CAPPED**
  (E98 → U53 → E100).
- **ITEM 52.1 CLOSED (E101, DISCARD).** 8 of 8 earlier level-to-change rows reproduced; 0 of 8 move ≥ 0.10
  under a split baseline as predicted; median |D| 0.10 w / 0.07 u. B49's magnitude case is noisy
  subgroup-gap designs (E95), not headline-rate designs.
- **NEW ITEM 53.1 — record only (from E100 SEC6):** E98's negative education × age cross-axis sign is
  wave-dependent — the 2024 same-wave r_u is +0.114 while the five-wave pooled same-wave C_u is −0.194. A
  registrable successor (fresh subject parent, since the E98 chain is capped) would print the per-wave
  same-wave r on both lenses with B50 beside it and ask whether the negative sign is confined to 2011–2017.
- **NEW ITEM 53.2 — rule candidate (record, do not adopt outside a distillation):** B49's split-baseline
  twin should print the measure's own adjacent-wave r (reliability) beside D, because E101 vs E95 shows the
  bias magnitude tracks the measure's noise share.
- **B17 DUE 2026-10-08** — the next cycle must carry a micro-stream (U) experiment. **B18 next: count 2 ·
  budget 2 · sum 4 → does not fire.** B26 honoured: no status moved.

## Addendum (2026-10-08 scheduled slot, from the E102/U54 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v15.md`. **E102** `discard`, **U54** `keep`. Ledger **183 rows, 59 keeps**.
  Slot 1 unavailable (0 untouched modules); slot 2 = U54 (**B17 PAID**, next due **2026-10-11**); slot 3 /
  B2 cell = E102 (thin frames, 2011→24 long difference). Item 53.1 considered and not registered (largely
  peeked by E98 SEC3 / E100 SEC6).
- **NEW ITEM 54.1 — the age reversal in formal saving (E102, post-hoc, earns nothing).** On the 24-economy
  2011-balanced set the age_cat saving gap moved from +5.4pp (25+ ahead) to −6.6pp (15–24 ahead), 22 of 24
  economies; also on the 31-economy 2014 set. Registrable successor (fresh subject parent): (a) in the 2024
  micro file, whether the young's formal-saving lead survives conditioning on account and on mobile-money
  account type (`account_mob`) — i.e. whether it is a mobile-money saving channel; (b) the 2014→24 version
  on the largest balanced set with the B50 reliability printed (the saving gap's adjacent-wave r is only
  ≈ +0.38).
- **NEW ITEM 54.2 — record: the formal-saving gap is a low-reliability measure** (adjacent-wave r_u +0.23 to
  +0.38 vs ≈ +0.5 for account). Any cross-economy correlation on it must be read under B50 at that ceiling.
- **NEW ITEM 54.3 — U54's implication for the `age_cat` frame (record).** The country file's 25+ cell pools a
  65+ tail ~6pp below the 35–54 peak within economy; where the 65+ share of adults differs across economies,
  the 15–24 vs 25+ gap carries that composition. A registrable check: E96's age-gap ranking against the
  micro 65+ share (2024 only, B50 beside it), fresh subject parent.
- **B3:** E102 opens a new chain at 1; U54 opens a new chain at 1. **B26 honoured: no status moved.**
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-10-09 scheduled slot, from the U55/E103 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v15.md`. **U55** `discard`, **E103** `discard`. Ledger **185 rows, 59 keeps**.
  Slot 1 unavailable (0 untouched modules); slot 2 = U55 (micro, run early; **B17 counter reset — next due
  2026-10-12**); B2 cell = E103 (thin frame `age_cat`).
- **ITEM 54.1(a) CLOSED (U55, DISCARD on magnitude).** Young accountholders (15–24) save formally +4.35pp
  [+2.2, +6.5] more often than accountholders 25+ within developing economies (4 of 5 legs; bar 5pp). The
  lead retains 63% among non-mobile-money accountholders (weighted; unweighted only +0.8pp), and FI-only saving
  shows no lead (+0.25pp) — the combined measure's young lead runs largely through the mobile-money item.
  Unconditionally the young do not lead on the 92-economy set (−0.9pp, peeked).
- **ITEM 54.3 CLOSED (E103, DISCARD).** r(65+ share of 25+, 2024 age gap): r_w −0.455 / r_u +0.053 — the lenses
  disagree on sign. The mechanical 65+ composition shifts the mean log-odds gap by 0.08 and leaves the ranking
  at Spearman 0.97 (prediction HIT): the country `age_cat` frame is not materially reordered by its 65+ tail.
  This is a reassurance sentence for v16's data-limits section, not a finding.
- **NEW ITEM 55.1 — the regional split of U55 (post-hoc, earns nothing).** Latin America +13.5pp, MENA +8.8,
  vs SSA +0.7 and ECA −0.2. A registrable successor (fresh subject parent; U55 chain at 1) would ask whether the
  young-accountholder saving lead is concentrated where the young's account is a FI account (LAC/MENA) rather
  than mobile — i.e. a per-economy covariate (young share of MM-only accounts) against y_e, B50 not applicable
  (micro single wave), with a bootstrap.
- **NEW ITEM 55.2 — record: E103's weighted/unweighted sign split.** r_w −0.455 survives the top-5 jackknife
  (−0.452), so it is not the five biggest economies alone; LOO's largest mover is India (+0.10). Not registrable
  as a general claim at neff 7.5; recorded so no later cycle re-registers 54.3 as fresh.
- **Vocabulary note:** E103's pre-registration names its design `level-level cross-section`; the findings row
  uses the vocabulary term `level-cross-section` (make_index.py --check). Same design.
- **B3:** U55 opens a new chain at 1; E103 is U54 → E103 at 2 of 3. **B26 honoured: no status moved.**
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-10-10 scheduled slot, from the E104x/E104/U56 cycle)

- **B18 did NOT fire; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v15.md`. **E104** `discard`, **U56** `discard`, **E104x** exploratory. Ledger **188 rows, 59
  keeps**. Slot 1 = E104x/E104 (untouched-COLUMN pass on the thinnest module, `fin24` 17/35 = 0.486; **B2 paid**);
  slot 2 = U56 (**B17 paid**, next due **2026-10-13**).
- **ITEM 55.1 CLOSED (U56, DISCARD).** r(young mobile-only share, young-vs-25+ formal-saving log-odds gap among
  accountholders) r_w −0.075 / r_u −0.212; region-demeaned +0.184. U55's regional pattern is not an economy-level
  mobile-only-share association. **U55 chain at 2 of 3.**
- **NEW ITEM 56.1 — record (E104 post-hoc):** the VD stratum's source shares are less reliable than the SD/ND ones
  (sav adjacent-wave r_u +0.54 vs +0.70). A registrable successor (fresh subject parent; E104 chain at 1) would ask
  whether the SD/ND-stratum savings alignment holds as a 2021→2024 all-cross-sections claim on `g20_any` as well
  (only one of two waves directional at E104's pooled step) — low priority.
- **NEW ITEM 56.2 — record:** `fin24ba–bd` (2024-only four-way split, sums ~0.93) and `fin24d*_s` (39/36/6
  economies) remain untouched by any association; both single-wave, so not B14-capable.
- **NEXT CYCLE (2026-10-11): count 8 · budget 2 · sum 10 · threshold 10 → FIRES (B18.2).** Distillation cycle,
  `PAPER_DRAFT_v16.md`, no experiments. **B26 honoured: no status moved.**

## Addendum (2026-10-11 scheduled slot, the THIRTEENTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E100, E101, E102, U54, U55, E103,
  E104, U56 since the reset at 179; E104x not counted) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**.
  Corrections **0 of 5**. Output **`PAPER_DRAFT_v16.md`**; v15 SUPERSEDED, block frozen at **zero**. Ledger
  unchanged at **188 rows, 59 keeps**. **Counter RESET at experiment count 188.**
- **THE AUDIT FOUND THREE CORRECTIONS THE GATE HAD NOT COUNTED** (seventh consecutive undercount; all
  method-side): (1) v15 §9 *"a usage phenomenon end to end"* — the pooled Table 3 age row read as a property
  of the gradient; U54's within-economy +6.4pp 65+ access deficit (B43 clause c). (2) v15 §5.5 *"seven
  level-to-change experiments"* against the same draft's 8 of 8 (clause a, latent). (3) v15 §2's coverage
  *"205 of 429 ... 158 of 192"* against the same draft's Appendix A 268 / 192 (clause a, latent). Fourteen
  distillations: **0** data-side, **38** method-side.
- **AUDIT ARITHMETIC (earns nothing):** the 2024 same-wave education × age r is +0.114 (u) on 65 economies,
  **−0.272** on the 55 without the ten sub-M2 ECA economies (U53's figure exactly), **+0.749** among the ten.
  **Item 53.1's premise ("2024 alone is positive") is corrected**: on adequate cells 2024 is negative too.
  `v16_audit_reconcile.py` / `.txt`.
- **RULE ADOPTED: B52** (the split-baseline twin prints the measure's adjacent-wave r; from 53.2). **B26
  honoured: no status moved.**
- **ITEMS CLOSED:** 53.2 (adopted as B52); 52.1 / 52.2 were closed by E101 / E100 (v15 §14 items 34–35
  marked CLOSED in v16). 54.1(a), 54.3, 55.1 were closed by their runs (U55, E103, U56).
- **NEW / RENUMBERED ITEMS (v16 §14):** **57.1** = v16 item 39 — item 53.1 with its premise corrected (per-wave
  same-wave r, with and without the rule-B51 economies; fresh subject parent; E98 chain capped). **57.2** =
  v16 item 40 — item 54.1(b) (2014→2024 long difference of the young's formal-saving gap on the largest
  balanced set, reliability printed). **57.3** = v16 item 41 — item 56.1 (low priority). **57.4** = v16 item
  42 — old-age access beyond education (U54's residual +2.6pp against income, labour force, connectivity in
  the 2024 micro file; micro stream; fresh subject parent).
- **ITEMS CARRIED FORWARD, live and unregistered:** 26.3, 27.6, 29.1–29.3, 30.1, 30.4–30.6, 31.2, 31.5,
  32.1, 33.2, 33.6, 34.2, 34.4, 35.5, 35.6, 36.3, 36.5, 36.6, 37.7, 38.1–38.3, 39.6, 39.7, 40.2, 40.5,
  41.1, 41.3, 41.5, 47.4, 47.5, 48.2 (recorded), 49.2 (recorded), 52.3, 52.4, 54.2 (recorded), 55.2
  (recorded), 56.2 (recorded), 57.1–57.4.
- **Next cycle (2026-10-12): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due
  **2026-10-13** (paid 2026-10-10 by U56). Slot 1 remains unavailable (0 untouched modules); B51 and B52 apply.

## Addendum (2026-10-12 scheduled slot, from the E105/U57 cycle)

- **B18 did NOT fire; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v16.md`. **E105** `discard`, **U57** `keep`. Ledger **190 rows, 60 keeps**. B2 = E105 (thin
  frame age_cat × education, 2011–2021); B17 paid by U57 (next due **2026-10-15**). Slot 3 unfilled.
- **ITEM 57.1 CLOSED (E105, DISCARD on the jackknife leg).** The negative education × age same-wave sign holds in
  every wave 2011–2024 on the 55 B51-clean economies (r_u mean −0.41, CI excludes 0); not confined to 2011–17.
- **ITEM 57.4 CLOSED (U57, KEEP).** The 65+ deficit is fully absorbed by reweighting on educ / inc_q / emp_in /
  internet_use (A +6.30 of D +6.22); internet use the largest increment. **U54 chain CAPPED** (U54 → E103 → U57).
- **NEW ITEM 58.1 — record (coverage detector):** every "untouched" country column on ≥ 30 economies in `con`,
  `fin25` is present by name in a committed artifact (e70, e73/e77, e78/e79, e82); the detector misses wildcard
  log mentions. Slot 1's "untouched-column pass" has no fresh country surface on ≥ 50 economies; future slot-1
  choices should go to thin frames or the micro file. (A loop-owned artifact-aware detector could live in
  make_index.py; coverage.py is fixed.)
- **NEW ITEM 58.2 — record:** item 57.2 (v16 item 40) is not registrable as a fresh replication: the 2014+2024
  age_cat `fin17a_17a1_d` endpoint set is ≤ 39 economies and E102 already printed the 31-economy result.
- **NEW ITEM 58.3 — registrable:** the ten B51 ECA economies run the education × age cross-axis sign the OTHER way
  from 2017 (+0.59 / +0.08 / +0.75). Whether ECA is a distinct regime (a region-interaction test on all five waves,
  with M2-adequate 2024 cells where possible) is a fresh subject; small n (10) is the main limit.
- **NEW ITEM 58.4 — registrable (micro):** U57's absorption rests on internet use, which may be co-determined with
  account ownership. A version that excludes internet_use but adds a pre-determined proxy (urbanicity, female) asks
  how much of the deficit composition carries without the possibly-downstream variable. Fresh subject parent needed
  (U54 chain capped).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-10-13 scheduled slot, from the E106/U58 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v16.md`. **E106** `discard`, **U58** `keep`. Ledger **192 rows, 61 keeps**. B2 = E106 (thin frame
  age_cat × education × ECA split) and U58 (thin `female` micro axis); B17 paid by U58 (next due **2026-10-16**).
  Slot 3 unfilled.
- **ITEM 58.3 CLOSED (E106, DISCARD).** The ECA ten's age gap is not distinctly wide; their education gap is wider. The
  ECA interaction slope is −0.40 in 2011, +0.20 in 2014 (fresh), +1.2 / +0.4 / +1.6 after (seen). Any further ECA
  work runs on Kish ≈ 2.3 weighted and must lead with the unweighted lens.
- **ITEM 58.4 ANSWERED ON A FRESH SUBJECT (U58, KEEP).** The gender gap in developing economies is 88% unmatched by
  age × education; labour force is the large increment. Item 58.4's literal U54 version remains blocked by B3.
- **NEW ITEM 59.1 — registrable (micro):** U58's residual by economy (u58_economies.csv) has 16 negative economies
  (Philippines, Lao PDR, Uzbekistan …). A cross-economy level test — does the matched-composition residual gender gap
  line up with the country file's 2024 mobile-money account share or the women's wage-receipt share — is fresh;
  design as a level cross-section with B50 noted n/a for the micro side.
- **NEW ITEM 59.2 — registrable (country, gender frame):** whether the gender frame's account gap shows the same
  cross-axis structure as E98/E105 (gender × education same-wave r, five waves) is untested; gender is a thin
  country frame by the detector's own blind spot.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-10-14 scheduled slot, from the E107/U59 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v16.md`. **E107** `discard`, **U59** `discard`. Ledger **194 rows, 61 keeps**. B2 = E107 (thin
  frame `gender` × education, all five waves); U59 is a micro-stream row (B17 next due **2026-10-17**). Slot 3 unfilled.
- **ITEM 59.2 CLOSED (E107, DISCARD).** Gender × education same-wave r: r_u −0.25 / −0.24 / −0.21 / −0.13 / −0.19, region-
  demeaned ≈ 0 every wave; weighted lens wanders on Kish 6.3.
- **ITEM 59.1 CLOSED on mobile money (U59, DISCARD).** r_w −0.04 / r_u −0.21; partial on headline −0.05. The women's
  wage-receipt half of 59.1 remains unregistered; `receive_wages` is categorical 1–5 (B30 trap) — use `fin32`/`fin34`.
- **NEW ITEM 60.1 — record (E107 SEC2):** the gender log-odds gap is the most persistent pan_grp gap measured (adjacent-
  wave r_u +0.75 / +0.80 / +0.63 / +0.51; 13-year path flat at ~+0.45). A 2011→2024 level-persistence test on the gender
  axis (E96's design, which covered education / age / laborforce only) is registrable and fresh at cell grain; its
  sign/bar must be set without reference to these printed adjacent-wave values (disclose them as seen).
- **NEW ITEM 60.2 — record (U59 SEC1):** the U58 residual's split-half reliability (+0.70) is the first reliability figure
  for a micro DFL residual; any future cross-economy test on a micro-derived per-economy statistic should print it.
  Candidate rule text for the next distillation (B50's micro-side analog).
- **NEW ITEM 60.3 — registrable (U58 chain 3 of 3, last link):** U59 SEC3 shows the residual is smaller where headline
  ownership is higher (r_u −0.36, seen). A fresh-subject alternative that does not spend the chain: whether the residual
  lines up with the country file's 2024 women's share among wage receivers (gender frame, `fin32`-family).
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-10-15 scheduled slot, from the E108/U60 cycle)

- **B18 did NOT fire at this cycle's gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **0 of 5** at the gate. **E108** `keep`, **U60** `keep-unweighted`. Ledger **196 rows, 63 keeps**. B2 = E108
  (thin frame `gender`, 2011 wave); U60 is a micro-stream row (B17 next due **2026-10-18**). Slot 3 unfilled.
- **ITEM 60.1 CLOSED (E108, KEEP).** The gender log-odds gap's 13-year cross-economy ordering is persistent: r(G2011,
  G2024) +0.63 w / +0.70 u, region-demeaned +0.59, no detectable lag decay. The first axis to clear E96's bar.
- **ITEM 60.3 CLOSED (U60, KEEP-UNWEIGHTED).** U58's matched residual rises with the 2024 men-minus-women wage-receipt
  gap (r_u +0.46 [+0.20, +0.65]; partial on headline +0.44); weighted lens +0.39 spans 0 (Pakistan). **U58 chain CAPPED.**
- **CORRECTION OWED against v16 (1 of 5):** Result 36's "gap panel reliability ceiling of about one-half" is stated of
  the panel but measured on three axes; E108's gender axis runs at ≈ +0.70. Scope it in v17.
- **NEW ITEM 61.1 — registrable (country, gender frame):** with the gender gap now the one persistent pan_grp gap,
  a gender-axis level→level lagged design (B5: the 2011 gender gap against the 2024 level of a women's outcome, e.g.
  women's `borrow_any_t_d` or `fin32`) has a measure reliable enough to carry it. Fresh subject parent needed (E107
  chain at 2 of 3).
- **NEW ITEM 61.2 — record (U60 SEC1):** the share form (women's share among wage receivers) reads −0.65 / −0.61
  against R_PRE, stronger than the registered gap form; seen, so it cannot be a fresh primary on 2024.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → B18 FIRES (COUNT branch).** The 2026-10-16 cycle is the
  FOURTEENTH distillation (PAPER_DRAFT_v17.md) and registers NO experiments.

## Addendum (2026-10-16 scheduled slot, the FOURTEENTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E105, U57, E106, U58, E107, U59, E108,
  U60 since the reset at 188) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections **1 of 5**. Output
  **`PAPER_DRAFT_v17.md`**; v16 SUPERSEDED, block frozen at **one**. Ledger unchanged at **196 rows, 63 keeps**.
  **Counter RESET at experiment count 196.**
- **CORRECTIONS DISCHARGED: three** — (1) v16 Result 36's panel-wide reliability ceiling, measured on three axes
  (COUNTED AT THE GATE from E108; clause c; scoped in abstract, §10.6, §11, §13 item 29); (2) v16 §1's "140 … 85"
  (v13's figures carried under a "recomputed" sentence; audit; clause a); (3) v16 §11 opening's "twenty-two …
  eleven … thirty-one" (v13's figures carried; audit; clause a). **First gate-counted B43-kind sentence; eighth
  consecutive gate undercount.** Fifteen distillations: **0** data-side, **41** method-side.
- **RULE ADOPTED: B53** (micro-derived per-economy statistic prints its split-half reliability; from 60.2). **B26
  honoured: no status moved.**
- **ITEMS CLOSED / RECORDED:** 57.1 (E105) and 57.4 (U57) were closed by their runs (v16 §14 items 39 and 42 marked
  CLOSED in v17); 57.2 recorded not registrable (58.2; v16 item 40 marked so); 58.3, 59.1, 59.2, 60.1, 60.3 closed by
  their runs; 60.2 adopted as B53.
- **NEW / RENUMBERED ITEMS (v17 §14):** **62.1** = v17 item 43 = item 61.1 (gender-axis level → level lagged design;
  fresh subject parent; E107 chain at 2 of 3). **62.2** = v17 item 44 = item 58.4 (old-age deficit without
  internet_use, pre-determined proxies only; fresh subject parent, U54 chain capped). **62.3** = v17 item 45 = item
  58.1 (artifact-aware coverage detector in make_index.py; tooling).
- **ITEMS CARRIED FORWARD, live and unregistered:** 26.3, 27.6, 29.1–29.3, 30.1, 30.4–30.6, 31.2, 31.5, 32.1, 33.2,
  33.6, 34.2, 34.4, 35.5, 35.6, 36.3, 36.5, 36.6, 37.7, 38.1–38.3, 39.6, 39.7, 40.2, 40.5, 41.1, 41.3, 41.5, 47.4,
  47.5, 48.2 (recorded), 49.2 (recorded), 52.3, 52.4, 54.2 (recorded), 55.2 (recorded), 56.2 (recorded), 57.3, 61.2
  (recorded), 62.1–62.3.
- **Next cycle (2026-10-17): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due **2026-10-18**
  (paid 2026-10-15 by U60). Slot 1 remains unavailable as an untouched module (0 untouched); thin frames `gender`
  (detector-blind), `urbanicity`, `laborforce` are the B2 candidates. B51, B52 and B53 apply.

## Addendum (2026-10-17 scheduled slot, from the E109/U61 cycle)

- **B18 did NOT fire; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v17.md`. **E109** `keep`, **U61** `discard`. Ledger **198 rows, 64 keeps**. B2 = E109 (thin frame
  `gender`, 2011 wave, `fin17a_17a1_d` on the gender axis) and U61 (thin micro `urbanicity` axis); B17 paid by U61
  (next due **2026-10-20**). Slot 3 unfilled.
- **ITEM 62.1 CLOSED (E109, KEEP).** r(G_acc,2011, G_sav,2024) +0.76 w / +0.61 u; unweighted partial on G_acc,2024 +0.23
  (restatement); reverse-order r_u +0.65 — no lead asymmetry. **E107 chain CAPPED.**
- **NEW ITEM 63.1 — record (E109 SEC4):** the gender formal-saving gap's adjacent-wave r_u is only +0.22 (2021→24, 50
  economies) while its cross-margin r with the account gap is +0.61 to +0.72: the saving gap's own wave-to-wave noise
  is large. Any later test using G_sav as X or Y should lead with B50's reliability.
- **NEW ITEM 63.2 — registrable (micro, U61 chain 2 of 3):** U61's residual R_pre (split-half SB +0.80) is a per-
  economy statistic fit for a cross-economy level test (e.g. against the country file's 2024 rural/urban
  `internet` or mobile-account cells); 15 of 88 economies have rural adults ahead.
- **NEW ITEM 63.3 — registrable (micro):** U61 SEC2 shows education alone matches as much of the rural gap as all of
  PRE; whether the education match is concentrated in tertiary vs primary contrasts (educ 1/2/3 split) is a small
  follow-up within the U61 chain.
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-10-18 scheduled slot, from the E110/U62 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v17.md`. **E110** `discard`, **U62** `keep`. Ledger **200 rows, 65 keeps**. B2 = E110 (thinnest
  named frame `laborforce`, 7 mentions; `fin24aP`; 2014/2017 waves) and U62 (country `urbanicity` frame); B17 paid by
  U62 (next due **2026-10-21**). Slot 3 unfilled.
- **ITEM 63.2 CLOSED (U62, KEEP).** Cross-half r(rural internet log-odds gap, U61 R_pre) +0.37 / +0.37; naive +0.47 /
  +0.48; net of national internet +0.33 u. **U61 chain at 2 of 3.**
- **NEW ITEM 64.1 — record (method candidate, from U62):** where X and Y of a cross-economy correlation are both
  computed from the same 2024 respondents, the cross-half form (X from one random half, Y from the other) removes
  shared sampling error; U62 found the naive form ~0.10 higher on both lenses. Candidate rule for the next
  distillation: such designs print the cross-half twin beside the naive r, and a single split's pairing spread is
  printed (U62: ~0.2) — or several splits are averaged.
- **NEW ITEM 64.2 — record (E110):** the laborforce `fin24aP` gap's cross-economy ordering decays with span (adjacent
  r_u +0.44 / +0.29 / +0.18; 10-year +0.14) and its log-odds and pp paths run in opposite directions. Not fit as X or Y
  in a lagged design. The partial on the account gap (+0.01 / +0.03) says what stability exists is the account gap's.
- **NEW ITEM 64.3 — registrable (micro, U61 chain 3 of 3, would CAP it):** does U62's relation survive matching on
  rural/urban income quintile composition (the obvious rival marker of a general rural disadvantage)? X against the
  residual after PRE + inc_q, cross-half form.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-10-19 scheduled slot, from the E111/U63 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v17.md`. **E111** `keep-unweighted`, **U63** `keep`. Ledger **202 rows, 67 keeps**. B2 = E111
  (thin frame `education`, `fin24aP`, 2014/2017 waves); B17 paid by U63 (next due **2026-10-22**). Slot 3 unfilled.
- **ITEM 64.3 CLOSED (U63, KEEP with near-bar flag).** Income matching leaves 0.86 of U62's relation; ten-split
  unweighted mean +0.29. **U61 chain CAPPED.**
- **ITEM 64.1 STRENGTHENED (method candidate for the next distillation):** U63 is the first case where the registered
  single split passes and the ten-split average does not (u +0.320 vs +0.286). Candidate rule: cross-half verdicts
  are decided on the mean over ≥ 10 registered seeds, with the range printed.
- **NEW ITEM 65.1 — record (E111 vs E110):** on 65 common economies the education `fin24aP` gap persists (r_u +0.40)
  and the laborforce gap does not (+0.12); the education persistence is not the account gap's (partial +0.37). The
  education fund gap is a candidate X for a lagged design (B5) — e.g. 2014 gap → 2024 education gap in formal saving;
  its weighted lens is unusable (2021→24 weighted r +0.07, Kish 6.7).
- **NEW ITEM 65.2 — registrable (E110 chain 3 of 3, would CAP it):** age_cat (8 mentions, thinnest after laborforce)
  `fin24aP` persistence on the same design, completing the three-axis comparison.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-10-20 scheduled slot, from the E112/U64 cycle)

- **B18 did NOT fire; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v17.md`. **E112** `keep-unweighted` (near-bar flag), **U64** `discard`. Ledger **204 rows, 68
  keeps**. B2 = E112 (thin frame `age_cat`, `fin24aP`, 2014/2017 waves); B17 paid by U64 (next due **2026-10-23**).
  Slot 3 unfilled.
- **ITEM 65.2 CLOSED (E112).** Three-axis `fin24aP` persistence, 61 common economies: education +0.38 > age +0.26 >
  laborforce +0.10. **E110 chain CAPPED.** For the distillation: the stable ordering is education's alone.
- **NEW ITEM 66.1 — record (E112 SEC3):** the age `fin24aP` gap's within-country position flips between 2017 and 2021
  (adults 25+ ahead in 58% → 28% of economies; median pp +1.6 → −1.7), both scales agreeing. The young are AHEAD on
  emergency funds in most developing economies from 2021 while still BEHIND on accounts. A wording-change check across
  the 2017/2021 questionnaires is owed before any reading; registrable only as a measurement audit.
- **NEW ITEM 66.2 — registrable (E112 SEC11, new subject):** 2024 age fund gap vs education fund gap r_u −0.61. A
  cohort-composition account (young more educated where the education gap is wide) is testable in micro with U53's
  cohort contrast C as X — a new chain, not E110's.
- **NEW ITEM 66.3 — registrable (U64 chain position 2):** U64's per-economy R_pre (+9.9pp pooled, SB reliability 0.72)
  as Y against a 2024 country-level X, cross-half form (U62 design) — candidate X the income-split internet gap
  (country file `income` group, `internet_use`), the Program 5 analogue of U62.
- **Method note for the distillation (DFL series):** shares matched by pre-determined composition — old age (U57,
  FULL ~1.0), gender (U58, ~0), urbanicity (U61, 0.40), income (U64, 0.32); education is the active term in every
  non-zero case.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES.** The 2026-10-21 cycle is the FIFTEENTH B18
  distillation cycle (PAPER_DRAFT_v18.md), registering no experiments.

## Addendum (2026-10-21 scheduled slot, the FIFTEENTH B18 distillation cycle — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E109, U61, E110, U62, E111, U63, E112,
  U64 since the reset at 196) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections **0 of 5**. Output
  **`PAPER_DRAFT_v18.md`**; v17 SUPERSEDED, block frozen at **zero**. Ledger unchanged at **204 rows, 68 keeps**.
  **Counter RESET at experiment count 204.**
- **CORRECTION DISCHARGED: one** (audit; clause c) — v17's reliability-ceiling sentences (Result 36, §13 item 29, the
  abstract, §10.6's "education and age, whose agreement falls with distance", §14 item 43's "the one persistent
  `pan_grp` gap") named their axes but not their measure (account ownership). E110/E111 on `fin24aP`: education
  10-year r_u +0.39 with no decay; labour force +0.14. Ninth consecutive gate undercount; B43's self-test "never"
  again. Sixteen distillations: **0** data-side, **42** method-side.
- **RULE ADOPTED: B54** (from 64.1): same-respondent X and Y → verdict on the cross-half mean over ≥ 10 registered
  seeds, range and naive r printed. **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED:** 62.1 closed by E109 (v18 §14 item 43 CLOSED); 63.2 (U62), 64.3 (U63), 65.2 (E112) closed
  by their runs; 64.1 adopted as B54.
- **NEW / RENUMBERED ITEMS (v18 §14):** **67.1** = v18 item 46 = 66.1 (wording audit of `fin24aP` across 2017/2021;
  measurement audit only). **67.2** = v18 item 47 = 66.2 (cohort-composition account of the 2024 age × education fund
  sign; micro, new chain). **67.3** = v18 item 48 = 66.3 (U64 residual × income-split internet gap, cross-half under
  B54; U64 chain 2 of 3). **67.4** = v18 item 49 = 65.1 (education fund gap as lagged X; reverse order printed; fresh
  subject parent).
- **ITEMS CARRIED FORWARD, live and unregistered:** 26.3, 27.6, 29.1–29.3, 30.1, 30.4–30.6, 31.2, 31.5, 32.1, 33.2,
  33.6, 34.2, 34.4, 35.5, 35.6, 36.3, 36.5, 36.6, 37.7, 38.1–38.3, 39.6, 39.7, 40.2, 40.5, 41.1, 41.3, 41.5, 47.4,
  47.5, 48.2 (recorded), 49.2 (recorded), 52.3, 52.4, 54.2 (recorded), 55.2 (recorded), 56.2 (recorded), 57.3, 61.2
  (recorded), 62.2, 62.3, 63.1 (recorded), 63.3, 64.2 (recorded), 67.1–67.4.
- **Next cycle (2026-10-22): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due **2026-10-23**
  (paid 2026-10-20 by U64). Thin frames unchanged (education 11 / age_cat 8 / laborforce 7; gender and urbanicity
  detector-blind). B51–B54 apply.

## Addendum (2026-10-22 scheduled slot, from the E113/U65 cycle)

- **B18 did NOT fire; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v18.md`. **E113** `inconclusive` (registered abort, n 37 < 40), **U65** `discard`. Ledger **206
  rows, 68 keeps**. B2 registered (E113, `education`) but not discharged by a test. B17 paid by U65 (next due
  **2026-10-25**). Slot 3 unfilled.
- **ITEM 67.4 CLOSED (E113, INCONCLUSIVE — structural).** **NEW ITEM 68.1 — record (coverage fact):** `pan_grp`
  developing split cells for `fin17a_17a1_d` exist for 39 / 44 / 56 / 70 economies at 2014 / 2017 / 2021 / 2024 (all
  five demographic frames alike; urbanicity 2024 only). Any saving-gap design anchored before 2021 sits at ≤ 42 before
  B51. **Procedural lesson (candidate for the next distillation):** a pre-registration that sets an n floor should
  print the structural set count (cell availability only, no outcome) BEFORE registering, so a B2 slot is not spent on
  an infeasible design.
- **ITEM 67.3 CLOSED (U65, DISCARD).** **NEW ITEM 68.2 — record:** the income internet gap orders the raw income
  account gap (cross-half r_u +0.29) but not its unmatched part (partial on D −0.14). Third B54-relevant case: naive
  +0.30 vs cross-half +0.21. U64 chain at 2 of 3; position 3 open (e.g. R_pre against a country-level cost or
  distance barrier among the poor, cross-half form).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-10-23 scheduled slot, from the E114/U66 cycle)

- **B18 did NOT fire; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v18.md`. **E114** `keep-unweighted` (near-bar flag), **U66** `discard` (opposite). Ledger
  **208 rows, 69 keeps**. B2 = E114 (thin frame `education`, discharged by a test). B17 paid by U66 (next due
  **2026-10-26**). Slot 3 unfilled.
- **ITEM 68.1 APPLIED and CLOSED (E114).** The structural count printed before registration (76 → 69) matched the run.
  **NEW ITEM 69.1 — method candidate for the next distillation:** a lagged cross-measure partial controlling ONE wave
  of a persistent outcome gap should print the partial controlling TWO waves beside it. E114: split partial u +0.33
  vs two-wave control +0.20 — the single noisy control left the outcome's stable part for X to pick up.
- **NEW ITEM 69.2 — registrable (E114 chain position 2):** the same design on the `laborforce` axis (thinnest frame,
  7 mentions; `save_any_t_d` and `fin24aP` split cells at 77/75 every wave from 2014 — feasible), with the two-wave
  control registered as the primary.
- **ITEM 67.2 CLOSED (U66, DISCARD OPPOSITE).** **NEW ITEM 69.3 — record:** the 2024 age × education fund relation is
  not cohort education composition at three education levels. Candidate next (U66 chain position 2): the same DFL
  adding income quintile and employment (young ahead where income support or work-money sources differ) — or the
  `fin24` SOURCE codes (family/friends vs working) as the outcome split, to see which source carries the young's lead.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-10-24 scheduled slot, from the E115/U67 cycle)

- **B18 did NOT fire; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections **0 of 5**
  against `PAPER_DRAFT_v18.md`. **E115** `discard`, **U67** `discard`. Ledger **210 rows, 69 keeps**. B2 = E115
  (thinnest frame `laborforce`, discharged by a test). B17 paid by U67 (next due **2026-10-27**). Slot 3 unfilled.
- **ITEM 69.2 CLOSED (E115, DISCARD).** **NEW ITEM 70.1 — record:** the laborforce fund-gap → saving-gap ordering is
  null unweighted (−0.01) and a five-economy pattern weighted (+0.33 → +0.15 without the top five). Chain E114 at 2 of
  3; position 3 open only on the `age_cat` axis (8 mentions; structural count must be printed first).
- **ITEM 69.1 — status unchanged (method candidate).** E115's prediction HIT is uninformative: both partials ≈ 0. A
  test of 69.1 needs a design where the single-control partial is non-zero. **Procedural lesson for the next
  distillation:** a registered HIT/MISS comparison between two statistics should carry a minimum-separation clause
  (e.g. |difference| ≥ 0.05) or be reported as "uninformative" when both sit inside each other's interval.
- **ITEM 69.3 CLOSED (U67, DISCARD).** **NEW ITEM 70.2 — record:** education + income quintile + employment
  composition trims the 2024 age × education fund relation by about a fifth (ratio 0.80 u / 0.87 w); employment
  matching LIFTS the young's matched rate. U66 chain at 2 of 3; candidate position 3: the `fin24` SOURCE split
  (codes 1–6, labels to be identified first against the country file) — which source carries the young's lead where
  the education gap is wide.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-10-25 scheduled slot, from the E116/U68 cycle)

- **B18 did NOT fire this cycle; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v18.md`. **E116** `discard`, **U68** `discard`. Ledger **212 rows, 69 keeps**. B2 = E116
  (thinnest frame `age_cat`, discharged by a test). B17 paid by U68 (next due **2026-10-28**). Slot 3 unfilled.
- **ITEM 70.1 CLOSED (E116, DISCARD). Chain E114 closed at 3 of 3.** **NEW ITEM 71.1 — record:** the age-axis fund-gap →
  saving-gap ordering is +0.10 u / +0.22 w (CIs span zero). Across three axes the lagged cross-measure ordering holds only
  on education (unweighted, near-bar).
- **ITEM 69.1 — first informative evidence (E116):** single-control u +0.19 → two-wave +0.10 (separation 0.086 ≥ 0.05).
  With E114 (+0.33 → +0.20) that is two of two informative cases; **recommend adoption as a rule at the next
  distillation** (lagged cross-measure partials on a persistent outcome control two earlier waves, or print both).
  The minimum-separation clause (70.1's lesson) worked as designed on its first use — also recommended for adoption.
- **ITEM 70.2 CLOSED (U68, DISCARD). Chain U66 closed at 3 of 3.** **NEW ITEM 71.2 — record:** the 2024 age × education
  fund relation is carried by own savings (covariance share +1.36 u) and work income (+0.75), with family/friends
  offsetting (−0.90). **Method note for the distillation:** a population-weighted covariance share is ill-conditioned
  where the weighted denominator covariance is near zero (seed 682: −26.1); a share-based bar should be registered on the
  unweighted lens only, or with a denominator-magnitude guard.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES (count branch).** The 2026-10-26 cycle is the
  SIXTEENTH B18 firing (the seventeenth distillation, counting 2026-08-25): output `PAPER_DRAFT_v19.md`, no experiments registered.

## Addendum (2026-10-26 scheduled slot, the SIXTEENTH B18 firing — the seventeenth distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E113, U65, E114, U66, E115, U67, E116,
  U68 since the reset at 204) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections **0 of 5**. Output
  **`PAPER_DRAFT_v19.md`**; v18 SUPERSEDED, block frozen at **zero**. Ledger unchanged at **212 rows, 69 keeps**.
  **Counter RESET at experiment count 212.**
- **CORRECTION DISCHARGED: one** (audit; clause c) — v18's "education composition is the active term in every non-zero
  composition match" (abstract, §9.13, Result 48 heading) was measured on account-ownership deficits only; U67's
  pooled match on emergency funds by age is +0.099 logits with education + income + employment and −0.046 with
  education alone. Tenth consecutive gate undercount; B43's self-test "never" a third time. Seventeen distillations:
  **0** data-side, **43** method-side.
- **RULES ADOPTED: B55** (69.1, two-wave control), **B56** (70.1's lesson, minimum-separation clause), **B57** (68.1's
  lesson, structural set count before registering), **B58** (71.2's method note, covariance-share bars unweighted or
  guarded). **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED:** 69.1 adopted as B55; 71.1 and 71.2 recorded in v19 (§10.9, §9.14); v18 §14 items 47, 48,
  49 CLOSED (U66, U65, E113/E114).
- **NEW / RENUMBERED ITEMS (v19 §14):** **72.1** = v19 item 50 = 68.2's candidate (U64 chain position 3: R_pre against a
  country-level cost or distance barrier among the poorest 40%, cross-half under B54). **72.2** = v19 item 51 (gender
  axis on the two-wave lagged design, B55 primary; B57 count first; new chain). **72.3** = v19 item 52 (country-file
  `fin24` source split by `age_cat`, 2021 and 2024, against the education fund gap — a two-wave check of U68's
  own-savings reading; B57 count first).
- **ITEMS CARRIED FORWARD, live and unregistered:** as the 2026-10-21 addendum, minus 67.2–67.4 (closed), plus
  67.1 (= v19 item 46, the `fin24aP` wording audit, still open) and 72.1–72.3.
- **Next cycle (2026-10-27): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due **2026-10-28**
  (paid 2026-10-25 by U68). Thin frames: education 11 / age_cat 9 / laborforce 11 (gender and urbanicity
  detector-blind). B51–B58 apply.

## Addendum (2026-10-27 scheduled slot, from the E117/U69 cycle)

- **B18 did NOT fire; four numbers:** count **2** (E117, U69 since the reset at 212) · budget **2** · sum **4** ·
  threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v19.md`. **E117** `discard`, **U69** `discard`. Ledger
  **214 rows, 69 keeps**. B2 = E117 (gender frame, discharged by a test). B17 paid by U69 (next due **2026-10-30**).
  Slot 3 unfilled.
- **ITEM 72.2 CLOSED (E117, DISCARD).** **NEW ITEM 73.1 — record:** the gender fund-gap → any-saving-gap ordering is
  u +0.05 / w +0.39 (G6 retention 0.24). Across four axes the lagged cross-measure ordering holds only on education
  (unweighted, near-bar). B55 now three of three informative cases. The any-saving gender gap's adjacent-wave r_u is
  +0.54 / +0.38 (vs E109's formal-saving +0.22): candidate fact for v20 §10.8. New chain at 1 of 3 (gender); a
  position 2 is not recommended — the design family is now 1 keep in 4.
- **ITEM 72.1 CLOSED (U69, DISCARD; registered on the all-unbanked rate because the poorest-40% form had 37 < 40 under
  B57). Chain U64 closed at 3 of 3.** **NEW ITEM 73.2 — record:** neither the income internet gap (U65) nor the
  unbanked cost barrier (U69) orders the unmatched income account gap net of the raw gap (partials −0.14 / +0.08).
  **Method note (candidate for the next distillation):** the country-file `fin11*` cells are shares of ALL adults
  (identified at 0.000pp), so any cross-economy use of them as a "barrier" rate carries the unbanked share (here r_u
  +0.50 vs +0.24 for the among-unbanked rate). A barrier-rate X should declare its denominator and print its r with
  the unbanked share.
- **ITEMS CARRIED FORWARD, live and unregistered:** as the 2026-10-26 addendum, minus 72.1 and 72.2, plus 72.3 (the
  `fin24` source split by `age_cat`, 2021 and 2024) and 67.1 (the `fin24aP` wording audit).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-10-28 scheduled slot, from the E118/E119 cycle)

- **B18 did NOT fire; four numbers:** count **4** (E117, U69, E118, E119 since the reset at 212) · budget **2** · sum
  **6** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v19.md`. **E118** `discard`, **E119**
  `exploratory`. Ledger **216 rows, 69 keeps**. B2 = E118 (age_cat). B17 next due **2026-10-30**. Slot 2 unused.
- **ITEM 72.3 CLOSED (E118, DISCARD).** **NEW ITEM 74.1 — record:** in the 2021 country file the age gap in own
  savings as main fund source does not order the education fund gap (u −0.22, w +0.20), and net of the age capacity gap
  it is ~0 in both 2021 and 2024. U68's line closed; no descendant.
- **ITEM 67.1 CLOSED (E119, exploratory).** **NEW ITEM 74.2 — audit candidate for the next distillation:** `fin24aP`
  has a LEVEL BREAK 2017 → 2021 (median 46.3% → 87.4%, up in 73/73 economies) on the same respondents whose account,
  saving and borrowing levels move by < 9pp. v20 should state it in §10.8 / §13 item 36 and mark every pp comparison of
  `fin24aP` across 2017/2021 unreadable; cross-boundary orderings (E110–E117) carry the caveat. **Method note:** any
  multi-wave design on an item should print its headline level path first (B16 prints gap paths, not the level).
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-10-29 scheduled slot, from the E120/U70 cycle)

- **B18 did NOT fire; four numbers:** count **6** (E117, U69, E118, E119, E120, U70 since the reset at 212) · budget
  **2** · sum **8** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v19.md`. **E120** `discard`, **U70**
  `discard`. Ledger **218 rows, 69 keeps**. B2 = E120 (laborforce × `borrow_any_t_d`). B17 paid early by U70 (next
  due **2026-11-02**). Slot 3 unused.
- **NEW ITEM 75.1 — record:** the labour-force gap in any borrowing is near-universal (in-LF ahead in 97–100% of
  developing economies, every wave 2014–2024) but its cross-economy ordering is only weakly persistent (10-year r w
  +0.19 / u +0.30, flat across lags). Headline `borrow_any_t_d` rises +13pp 2021 → 2024 (median 48.0 → 61.4) — print
  it beside any 2024 borrowing level comparison (74.2 method note extended).
- **NEW ITEM 75.2 — candidate (fresh registration required; the number is SEEN):** in 2024 micro, the labour-force gap
  in FORMAL borrowing (`fin22a`) is wider among internet users (+8.5pp) than non-users (+3.0pp), pooled. Before any
  registration it must survive the per-economy and composition checks that reversed U70's pooled primary; register on
  the per-economy median with re-weighting, not on the pooled contrast. New chain from U70 (position 2 of 3).
- **Method note (candidate for the next distillation):** a pooled micro contrast across economies can carry a sign
  that the per-economy contrasts do not (U70: pooled +2.3, per-economy median −1.1, re-weighted −1.2). A pooled
  primary should print the per-economy median and a composition-reweighted twin beside it.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.** (Under B18.2, a budget of 2 next cycle
  reaches 8; the cycle after would reach 10 and fire at its gate.)

## Addendum (2026-10-30 scheduled slot, from the E121/U71 cycle)

- **B18 did NOT fire; four numbers:** count **6** (E117, U69, E118, E119, E120, U70 since the reset at 212) · budget
  **2** · sum **8** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v19.md`. **E121** `discard`, **U71**
  `discard`. Ledger **220 rows, 69 keeps**. B2 = E121 (age_cat × `mobileaccount_t_d`). B17 paid by U71 (next due
  **2026-11-02**). Slot 3 unused.
- **ITEM 75.2 CLOSED (U71, DISCARD).** **NEW ITEM 76.2 — audit candidate:** the micro `fin22a` variable does not
  reproduce any tried country column (`fin22a` median |dev| 2.82pp, max 30.2; `fin22a_1`, `fin22a_22a1_22g_d` worse).
  Until its country twin is identified, micro formal-borrowing claims carry an M3 failure. The direction U71 measured
  (labour-force formal-borrowing gap wider among internet users; median +3.9pp, 80% of 35 M2 economies, composition
  twin +2.6) is recorded as a sub-bar description. Chain U70 → U71 at 2 of 3; position 3 only after 76.2.
- **NEW ITEM 76.1 — record:** the 2014→2024 narrowing of the age gap in account ownership is not ordered by
  mobile-money expansion at the bar (w +0.35 CI spans zero / u +0.13; net of account growth u +0.01; prediction MISS).
  Candidate fact for v20: on `mobileaccount_t_d` itself the age gap (25+ minus 15-24) is ~0 in every wave with cells
  (median pp within 2pp of zero; 10 / 25 / 40 / 48 economies), unlike every other item the age_cat frame has carried.
- **Method note (candidate for the next distillation):** U71 is the first micro registration on a formal-borrowing
  variable; its M3 failure was invisible in U70 because U70's M3 checked `borrowed`, not the prediction leg's `fin22a`.
  An M3 check belongs to EVERY micro variable a registered statistic uses, including prediction legs.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES** (the eighteenth distillation; no experiments).

## Addendum (2026-11-01 scheduled slot, the SEVENTEENTH B18 firing — the eighteenth distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E117, U69, E118, E119, E120, U70,
  E121, U71 since the reset at 212) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections **0 of 5**.
  Output **`PAPER_DRAFT_v20.md`**; v19 SUPERSEDED, block frozen at **zero**. Ledger unchanged at **220 rows, 69
  keeps**. **Counter RESET at experiment count 220.**
- **CORRECTIONS DISCHARGED: two** (audit). (1) clause c — v19 stated `fin24aP` as one measure across 2014–2024
  (abstract, §10.8, Results 36/47, §13 items 29/36); E119's level break (46.3% → 87.4%, 73 of 73) makes the decade
  orderings orderings of two instruments. (2) clause a — v19's abstract / Result 35 / §5.5 "every level-to-change
  design has failed (8 of 8)" against its own Appendix A's 12/1 (E114). Eleventh consecutive gate undercount; B43's
  self-test "never" a fourth time. Eighteen distillations: **0** data-side, **45** method-side.
- **RULES ADOPTED: B59** (73.2, barrier-rate denominator), **B60** (74.2, headline level path first; level-break
  flag), **B61** (75.2, pooled micro contrast prints per-economy median + re-weighted twin), **B62** (76.2, M3 on
  every micro variable incl. prediction legs; cite the draft). **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED:** 73.1, 73.2, 74.1, 74.2, 75.1, 76.1 recorded in v20 (§9.15, §10.8, §10.10); v19 §14
  items 46, 50, 51, 52 CLOSED (E119, U69, E117, E118).
- **NEW / RENUMBERED ITEMS (v20 §14):** **77.1** = v20 item 53 = 76.2 (identify micro `fin22a`'s country twin;
  measurement audit; precondition for U70-chain position 3). **77.2** = v20 item 54 (micro age gap on `account_mob`
  within economies, B61 form, B62 M3 first; new chain). **77.3** = v20 item 55 (ledger-wide level-break screen under
  B60; exploratory).
- **ITEMS CARRIED FORWARD, live and unregistered:** as the 2026-10-26 addendum, minus 72.1–72.3 and 67.1 (closed),
  plus 77.1–77.3.
- **Next cycle (2026-11-02): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 due **2026-11-02**:
  the next cycle owes a micro (U) experiment. Thin frames: education 11 / age_cat 9 / laborforce 14 (gender and urbanicity detector-blind). B51–B62 apply.

## Addendum (2026-11-02 scheduled slot, from the E122/U72 cycle)

- **B18 did NOT fire; four numbers:** count **2** (E122, U72 since the reset at 220; E122 exploratory) · budget **2** ·
  sum **4** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v20.md`. **E122** `exploratory`, **U72**
  `keep`. Ledger **222 rows, 70 keeps**. B2 = E122 (thin-frame subgroup screen). B17 paid by U72 (next due
  **2026-11-05**). Slot 3 unused.
- **ITEM 77.3 CLOSED (E122).** Breaks at the B60 rule: `fin24aP`/`fin24aN` 2017→2021 and `fin31d_s` 2014→2017 only.
- **ITEM 77.2 CLOSED (U72, KEEP, near-bar, dispersed).**
- **NEW ITEM 78.1 — audit candidate:** v20 §10's `fin31d_s` rows (l.1297–1298, l.1331) may cross the 2014→2017 break;
  counted OWED at the next gate unless shown not to cross it.
- **NEW ITEM 78.2 — record:** `fin17a_17a1_d` 2021→2024 near-break (+8.3pp, 93% of economies up, 1.92× account step;
  flags in secondary-edu+ and 25+ cells). Bears on the closed prediction target; record only.
- **NEW ITEM 78.3 — U72 descendant (chain U72, position 2):** is the matched mobile-money age gap ordered by mobile-money
  maturity across economies (unregistered r_u +0.31)? B54 cross-half form required (headline mobile level built from
  the same respondents); B53 reliability of G*_mob +0.80 printed in U72.
- **Carried forward:** 77.1 (micro `fin22a` country twin) still live; all items of the 2026-11-01 addendum otherwise.

## Addendum (2026-11-03 scheduled slot, from the E123/U73 cycle)

- **B18 did NOT fire; four numbers:** count **4** (E122, U72, E123, U73 since the reset at 220) · budget **2** · sum
  **6** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v20.md`. **E123** `discard`, **U73** `discard`.
  Ledger **224 rows, 70 keeps**. B2 = E123 (education × `g20_any`). B17 paid by U73 (next due **2026-11-06**). Slot 3
  unused.
- **ITEM 78.1 CLOSED at the gate (not owed):** every v20 `fin31d_s` number is a 2024 single-wave reading (E79 grid,
  E45 levels); the decade path is `fin31d`, which does not flag. E122's verdict sentence misplaced the rows (§8, not §10)
  and their windows. **Method note (candidate for the next distillation):** an audit-candidate sentence should name the
  source experiment's `windows` field, not only the draft line.
- **NEW ITEM 79.1 — record:** the education gap in digital payments (sec+ minus prim−) is near-universal and widening
  in median pp 2014→2024, but its cross-economy ordering is not persistent (r_u +0.16; weighted +0.43 = China). Third
  thin-frame persistence miss with decay (E110, E120, E123) vs two persistent orderings (E96 education account gap,
  E111 education fund gap). Candidate fact for v21 §10: persistence is item-specific, not axis-specific.
- **NEW ITEM 79.2 — record (answers v20 item 44):** pre-determined composition (educ/sex/urbanicity) lines up with
  +3.0 of +6.3pp of the old-age account deficit; residual +3.3 [+1.4, +5.3]; sex and urbanicity add ~0. Pooled +3.0 vs
  per-economy median +1.2 (B61 divergence on an absorption statistic). New chain U73 at 1 of 3.
- **NEW ITEM 79.3 — candidate (U73 position 2):** where in the economy distribution does education absorb the old-age
  deficit? The pooled/median gap suggests absorption is concentrated in high-weight economies; a registration on the
  per-economy A_e against the 2024 education gap between age cells (micro, B53 reliability first, B54 cross-half).
- **Carried forward:** 77.1 (micro `fin22a` country twin), 78.2, 78.3 (U72 chain position 2) still live; all items of
  the 2026-11-01 addendum otherwise.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-11-04 scheduled slot, from the E124/U74 cycle)

- **B18 did NOT fire; four numbers:** count **6** (E122, U72, E123, U73, E124, U74 since the reset at 220) · budget
  **2** · sum **8** · threshold **10**; corrections **0 of 5** against `PAPER_DRAFT_v20.md`. **E124** `discard`, **U74**
  `discard`. Ledger **226 rows, 70 keeps**. B2 = E124 (laborforce × `g20_any`). B17 paid by U74 (next due
  **2026-11-07**). Slot 3 unused.
- **NEW ITEM 80.1 — record (revisits 79.1):** the laborforce `g20_any` ordering is not persistent 2014→2024 (r_u +0.22,
  r_w +0.23; set 60, China outside). The laborforce axis has now missed on three items (E110 `fin24aP`, E120
  `borrow_any_t_d`, E124 `g20_any`); 79.1's "item-specific, not axis-specific" holds for education (E96/E111 persist,
  E123 does not) but not for laborforce. Candidate fact for v21 §10.
- **NEW ITEM 80.2 — record (U74; chain U72 at 2 of 3):** the matched mobile-money age gap vs mobile maturity: cross-half
  r_u +0.27 (10 seeds), r_w +0.02; region-demeaned +0.08; low-mobile tercile −2.2 vs mid/high +5.3/+4.8. U72's SEEN +0.31
  closed as below the bar. Chain position 3 only with a fresh question (e.g. the within-region form).
- **NEW ITEM 80.3 — candidate (exploratory):** E124's cross-wave matrix puts 2017→2024 (+0.69) above every adjacent pair
  while every 2014 entry is lower — a wave-specific, not distance-specific, shortfall. Check whether the 2014 laborforce
  `g20_any` cells differ in construction (B60 path on the two subgroup cells, not only the headline) before reading E124
  as decay.
- **NEW ITEM 80.4 — method note (next distillation):** B54's naive-vs-cross-half attenuation was +0.04 here (vs ~0.10 in
  U62) because X was near noise-free (split-half +0.985); the attenuation scales with the noisier side's reliability, so
  a B56 attenuation prediction should be registered only when both sides' B53 reliabilities are below ~0.9.
- **Carried forward:** 77.1, 78.2, 79.3 still live; all items of the 2026-11-01 addendum otherwise.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-11-05 scheduled slot, from the E125/U75 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v20.md`. **E125** `keep`, **U75** `keep`. Ledger **228 rows, 72 keeps**. B2 = E125
  (age_cat × `g20_any`). B17 paid by U75 (next due **2026-11-08**). Slot 3 unused.
- **NEW ITEM 81.1 — record (closes 80.1's comparison on `g20_any`):** age_cat ordering persists 2014→2024 (r_w +0.55,
  r_u +0.34; set 56; near-bar LOO +0.30..+0.45, region-demeaned +0.12); education (E123) and laborforce (E124) do not.
  The age gap itself narrows (88% → 73% of economies with 25+ ahead). Candidate fact for v21 §10. E124's 2014-row
  shortfall (80.3) does not repeat on age.
- **NEW ITEM 81.2 — record (closes 79.3; chain U73 at 2 of 3):** A_e vs education composition gap: cross-half r_u +0.45,
  r_w +0.58, within-region (+0.50), both income groups; composition beats gradient (+0.19). Absorption concentrated in
  the high-dE tercile (+6.6pp vs +0.2/+0.9). Arithmetic-channel caveat recorded with the keep.
- **NEW ITEM 81.3 — candidate (U73 position 3):** a gradient-normalised form (A_e / Z, or A_e on dE with Z partialled)
  on the economies with Z defined (63), cross-half — the non-mechanical remainder of 81.2.
- **NEW ITEM 81.4 — method note (next distillation):** where Y is constructed as roughly X × another factor (DFL
  absorption, shift-share pieces), register the separation / partial test as the primary, not the bare sign.
- **Carried forward:** 77.1, 78.2, 80.3 (laborforce 2014-cell construction check) still live.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES** — the 2026-11-06 cycle is a distillation
  (rewrite) cycle and registers no new experiments.

## Addendum (2026-11-06 scheduled slot, the EIGHTEENTH B18 firing — the nineteenth distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E122, U72, E123, U73, E124,
  U74, E125, U75 since the reset at 220) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**.
  Corrections **0 of 5**. Output **`PAPER_DRAFT_v21.md`**; v20 SUPERSEDED, block frozen at **zero**. Ledger
  unchanged at **228 rows, 72 keeps**. **Counter RESET at experiment count 228.**
- **CORRECTION DISCHARGED: one** (audit, clause c): v20 §9.12 heading / lead sentence / "opposite ends"
  sentence, Result 43's title and the abstract's v17 sentence stated the old-age deficit as matched by
  "composition" without its covariate set; U73's pre-determined set absorbs +3.01 of +6.32pp. Twelfth
  consecutive gate undercount; B43's self-test "never" a fifth time. Nineteen distillations: **0**
  data-side, **46** method-side.
- **RULES ADOPTED: B63** (78.1 method note, audit candidate names the windows field), **B64** (80.4,
  attenuation prediction needs two noisy sides), **B65** (81.4, constructed-Y separation test as primary).
  **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED in v21:** 78.2 (record → v21 §14 item 58), 79.1, 79.2, 79.3, 80.1, 80.2, 81.1,
  81.2 recorded in v21 §9.16 / §10.11; v20 §14 items 44 (U73), 54 (U72), 55 (E122) CLOSED.
- **NEW / RENUMBERED ITEMS (v21 §14):** **82.1** = v21 item 56 = 81.3 (U73 chain position 3, gradient-
  normalised absorption, rule B65 form). **82.2** = v21 item 57 = 80.3 (laborforce 2014 `g20_any` cell
  construction; exploratory). **82.3** = v21 item 58 = 78.2 (formal-saving near-break beside the
  prediction target; record). **82.4** = v21 item 59 (U72 chain position 3, within-region; recorded, not
  recommended).
- **ITEMS CARRIED FORWARD, live and unregistered:** 77.1 (= v21 §14 item 53, micro `fin22a` country twin);
  82.1–82.4.
- **Next cycle (2026-11-07): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due
  **2026-11-08**. Thin frames: education 13 / age_cat 10 / laborforce 18 (gender and urbanicity
  detector-blind). B51–B65 apply.

## Addendum (2026-11-07 scheduled slot, from the E126/U76 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v21.md`. **E126** `exploratory` (CONSISTENT), **U76** `keep`. Ledger
  **230 rows, 73 keeps**. B2 = E126 (laborforce × `g20_any` × 2014). B17 paid by U76 (next due **2026-11-10**). Slot 3
  unused.
- **NEW ITEM 83.1 — record (closes 82.2 = v21 §14 item 57):** the 2014 laborforce `g20_any` cells are built like the
  later ones — 0 bracket failures in any item-wave; implied LF share from `g20_any` = from `account_t_d` to 0.00pp;
  coherence +0.88 (2014, lowest not unique). E124's 2014 shortfall (+0.22 vs 2017→2024 +0.69) is not construction.
  No correction owed (v21 l.4647 is answered, not contradicted).
- **NEW ITEM 83.2 — record (closes 82.1 = v21 §14 item 56; chain U73 CLOSED at 3 of 3):** cross-half partial
  r(A_e, dE | Z) u +0.38 / w +0.46 on 63 economies (keep as registered); product dE·Z beats dE (+0.47 vs +0.41, HIT);
  partial on the product +0.13 / +0.21; A_e at median 0.81× its bivariate product. Candidate fact for v22 §9.16: the
  old-age absorption is ordered mostly as arithmetic predicts.
- **NEW ITEM 83.3 — method note (next distillation, candidate rule):** where Y ≈ X × Z, B65's separation partial
  should be on the product X·Z (or log-additive form), not on Z alone; when X and Z are near-orthogonal a linear
  partial on Z leaves the multiplicative channel intact (U76: +0.38 on Z vs +0.13 on X·Z).
- **NEW ITEM 83.4 — candidate (E124 chain position 3; recorded, not recommended):** a precision proxy for 2014
  laborforce subgroup cells without micro data (e.g. the out-of-LF share as an n proxy against |G14 − G17| moves).
- **Carried forward:** 77.1 (micro `fin22a` country twin), 82.3 (record), 82.4 (recorded, not recommended).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-11-08 scheduled slot, from the E127/U77 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v21.md`. **E127** `keep`, **U77** `exploratory` (UNRESOLVED). Ledger
  **232 rows, 74 keeps**. B2 = E127 (education × `borrow_any_t_d`). B17 paid by U77 (next due **2026-11-11**). Slot 3
  unused.
- **NEW ITEM 84.1 — record:** the education gap in any borrowing keeps its cross-economy ordering 2014→2024 (69
  developing economies; r_w +0.65 [+0.40, +0.80], r_u +0.45 [+0.24, +0.62]; retention 0.81; neff 6.8); adjacent-wave
  r_u mean +0.57 (decay HIT). Candidate fact for v22's persistence section beside E111/E112/E125.
- **ITEM 77.1 CLOSED (U77, UNRESOLVED; chain U70 → U71 → U77 CLOSED):** no micro coding reproduces country `fin22a`
  (best median |dev| 2.27pp); micro < country in 98/98 economies (ratio 0.77), −12pp high income vs −0.6pp low income;
  anchor `borrowed` = `borrow_any_t_d` exactly.
- **NEW ITEM 84.2 — candidate (new chain):** register micro (fin22a==1 OR credit-card borrowing via `fin8`) against
  country `fin22a` with U77's anchor and bars; if it identifies, micro formal-borrowing M3 is repaired.
- **NEW ITEM 84.3 — candidate (recorded, low priority):** age_cat × `borrow_any_t_d` 2014→2024 persistence.
- **Carried forward:** 82.3 (record), 82.4 / 83.4 (recorded, not recommended).
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-11-09 scheduled slot, from the E128/U78 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v21.md`. **E128** `discard`, **U78** `exploratory` (UNRESOLVED). Ledger
  **234 rows, 74 keeps**. B2 = E128 (age_cat × `borrow_any_t_d`). B17 paid by U78 (next due **2026-11-12**). Slot 3
  unused.
- **NEW ITEM 85.1 — record (closes 84.3):** the age (25+ vs 15-24) gap in any borrowing does not keep its
  cross-economy ordering 2014→2024 at the bar (70 economies; r_u +0.27 [−0.003, +0.51]; r_w −0.14, China LOO +0.41;
  adjacent r_u +0.35/+0.39/+0.42). Thin-frame borrow row: education keep / laborforce discard / age_cat discard.
- **NEW ITEM 85.2 — record (closes 84.2; chain U78 position 1):** no coding adding `fin7`/`fin8`/`fin22a_1` reproduces
  country `fin22a` (best fin22a OR (fin8 AND fin7): median 2.17pp, p90 10.7); micro `fin7`/`fin8` equal the country
  columns exactly. **Park** further coding searches unless the 2025 questionnaire text becomes available.
- **NEW ITEM 85.3 — candidate (recorded, low priority):** age_cat `borrow_any_t_d` gap halves 2014→2017 (+0.52 → +0.24
  log-odds median); an E126-style construction audit of the 2014 age_cat borrow cells.
- **Carried forward:** 82.3 (record), 82.4 / 83.4 (recorded, not recommended).
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**
## Addendum (2026-11-10 scheduled slot, from the E129/E130 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v21.md`. **E129** `discard`, **E130** `exploratory` (CONSISTENT). Ledger
  **236 rows, 74 keeps**. B2 = E129 (education × `fin22b`) and E130 (age_cat × `borrow_any_t_d` × 2014). B17 not owed
  (due **2026-11-12**). Slot 3 unused.
- **NEW ITEM 86.1 — record:** the education gap in `fin22b` borrowing does not keep its cross-economy ordering
  2014→2024 at the bar (62 economies; r_u +0.29 [+0.07, +0.50]; r_w +0.13); 2017→2024 r_u +0.55 / r_w +0.68; within
  each wave it tracks the any-borrowing education gap (r_u +0.71 to +0.84). `fin22b`'s label (family/friends) is from
  the standard numbering and is not verified in the repo.
- **NEW ITEM 86.2 — record (closes 85.3; chain E127 → E128 → E130 closed):** the 2014 age_cat borrow cells are built
  like the later ones (0 bracket failures; implied 25+ share equal to account's to 0.00pp); the 2014→2017 narrowing is
  partly shared with account ownership (−0.17 vs −0.13; NEITHER).
- **NEW ITEM 86.3 — candidate (low priority, audit):** the weak-2014-row pattern (E124, E128, E129) as a registered
  tally of r(G14,G24) vs r(G17,G24) over all ten thin-frame persistence experiments, from committed cells files only.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES** (the twentieth distillation; no experiments).
  B17 falls due 2026-11-12 and must be paid by the first experiment cycle after the distillation.

## Addendum (2026-11-11 scheduled slot, the NINETEENTH B18 firing — the twentieth distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E126, U76, E127, U77, E128,
  U78, E129, E130 since the reset at 228) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**.
  Corrections **0 of 5**. Output **`PAPER_DRAFT_v22.md`**; v21 SUPERSEDED, block frozen at **zero**. Ledger
  unchanged at **236 rows, 74 keeps**. **Counter RESET at experiment count 236.**
- **CORRECTION DISCHARGED: one** (audit, clause c): v21 read U75's composition-beats-gradient comparison
  (+0.45 vs +0.19) as separation from the arithmetic of a reweighting, in six places (five-things item 1,
  abstract, §9.16 caveat, §2 rule 41, Result 72, §13 item 46); with r(dE, Z) +0.15, beyond the product the
  remainder is +0.13 / +0.21 (U76). Thirteenth consecutive gate undercount; B43's self-test "never" a sixth
  time. Twenty distillations: **0** data-side, **47** method-side.
- **RULE ADOPTED: B66** (83.3: under B65 where Y ≈ X × Z, the separation partial is on the product; r(X, Z)
  printed). **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED in v22:** 83.1, 83.2, 84.1, 85.1, 85.2, 86.1, 86.2 recorded in v22 §9.17 /
  §10.12; v21 §14 items 53 (U77/U78), 56 (U76), 57 (E126) CLOSED.
- **NEW / RENUMBERED ITEMS (v22 §14):** **87.1** = v22 item 60 = 86.3 (weak-2014-row tally across the ten
  thin-frame persistence experiments; audit design, sign registered under B15). **87.2** = v22 item 61 =
  83.4 (2014 cell precision proxy; recorded, not recommended). **87.3** = v22 item 62 = 85.2 (questionnaire
  text for `fin22a`; parked).
- **ITEMS CARRIED FORWARD, live and unregistered:** 82.3 (record), 82.4 (recorded, not recommended),
  87.1–87.3.
- **Next cycle (2026-11-12): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** **B17 falls due
  2026-11-12 — the next cycle MUST carry a micro (U) slot.** Thin frames: education 18 / age_cat 14 /
  laborforce 19 (gender and urbanicity detector-blind). B51–B66 apply.

## Addendum (2026-11-12 scheduled slot, from the E131/U79 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v22.md`. **E131** `exploratory` (MIXED / LENS-SPLIT), **U79** `discard`
  (OPPOSITE). Ledger **238 rows, 74 keeps**. B2 = E131 (thin frames education / age_cat / laborforce). B17 paid by U79
  (next due **2026-11-15**). Slot 3 unused.
- **NEW ITEM 88.1 — record (closes 87.1 = v22 §14 item 60):** across the ten thin-frame persistence experiments,
  r(G17,G24) > r(G14,G24) in 8/10 unweighted (median +0.108; weighted 7/10 → not general); at equal 7-year spans the
  gap shrinks to +0.068 (CI clears zero in 1/10); the 2014→2017 adjacent pair is no weaker than later pairs (+0.013).
  Not a noisy-2014-baseline property; carried by `g20_any` and `fin22b`. Candidate sentence for v23's persistence
  section: "the weak 2014 row is item-specific."
- **NEW ITEM 88.2 — record (U79):** the DFL four-axis table is complete — share of the within-economy account gap
  aligned with pre-determined composition: gender U58 (keep), urbanicity 0.40 (U61), income 0.32 (U64), education
  **0.03** (U79; D +22.0pp, the largest gap). Age offsets (−1.0pp). M3 on education cells exact (0.000pp).
- **NEW ITEM 88.3 — candidate (U79 chain position 2; recorded, not recommended):** the education gap's alignment with
  internet use (+5.7pp alone) as a cross-economy cross-half relation; needs a B65/B66 product-separation design.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-11-13 scheduled slot, from the E132/E133 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v22.md`. **E132** `keep`, **E133** `discard`. Ledger **240 rows, 75
  keeps**. B2 = E132 and E133 (gender frame, never used for persistence beyond E108). B17 not owed (due **2026-11-15**).
  Slot 3 unused.
- **NEW ITEM 89.1 — record:** the gender gap in any borrowing keeps its cross-economy ordering 2014→2024 (76 developing
  economies; r_w +0.68 [+0.49, +0.80], r_u +0.57 [+0.38, +0.70]; retention 0.85; neff 7.2). Adjacent pairs are weaker
  (+0.33 to +0.36 u) — no decay; the weighted 2021 cells are weakest. Not an account-gap restatement (+0.27 to +0.44).
- **NEW ITEM 89.2 — record:** the gender gap in `fin24aP` does not persist (r_u +0.11; r_w +0.71 → +0.16 without top-5,
  China −0.44). fin24aP family: laborforce discard / education keep-u / age_cat keep-u / gender discard.
- **NEW ITEM 89.3 — candidate (low priority, audit):** a weak-2021-row tally across the persistence family (committed
  cells only; E131 design; sign registered under B15).
- **NEW ITEM 89.4 — note:** `save_any_t_d` 2014→2024 persistence on education / laborforce / age_cat / gender is SEEN
  (E114–E117 SEC1); not registrable as fresh. Thin-frame `fin22a`/`fin22d` balanced sets are < 40 (structural).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 88.3 (candidate).
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.** B17 due 2026-11-15.

## Addendum (2026-11-14 scheduled slot, from the E134/U80 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v22.md`. **E134** `keep`, **U80** `keep`. Ledger **242 rows, 77 keeps**.
  B2 = E134 (gender frame). B17 paid by U80 (next due **2026-11-17**). Slot 1 unavailable (0 untouched modules per
  coverage.py); slot 3 unused.
- **NEW ITEM 90.1 — record:** the gender gap in `g20_any` keeps its cross-economy ordering 2014→2024 (62 developing
  economies; r_w +0.69 [+0.38, +0.85], r_u +0.57 [+0.37, +0.70]; retention 0.97; neff 5.7) with mild decay (adjacent
  mean +0.66). Restatement-dominated: within-wave r with the gender account gap +0.89 to +0.94 (u). Region-demeaned +0.36.
- **NEW ITEM 90.2 — record:** within developing economies in 2024, women's borrowing deficit (+3.7pp) is not lined up
  with age/education composition (A_pre −0.57, residual +4.28, share 1.15; breadth 0.78); labour force alone +2.7pp.
  Gender DFL pair: account U58 0.88 / borrowing U80 1.15.
- **NEW ITEM 90.3 — candidate (low priority):** E134 net of the account gap — partial r(G14, G24 | GA14, GA24) on the
  E134 set; sign registered under B15; B65/B66 design. Strict lineage E132 → E134 → (90.3) position 3 of 3.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 88.3, 89.3 (candidates).
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum 91.x (2026-11-15)

- **91.1 record.** E135 KEEP (marginal): gender × `fin22b` 2014→2024 persistence r_w +0.31 [+0.04, +0.57], r_u +0.36
  [+0.13, +0.56]; erratic matrix (weighted r(G17, G21) −0.41); not an account restatement, partly the any-borrowing gap.
- **91.2 record.** E136 KEEP-UNWEIGHTED (fragile): E134's g20_any gender-gap persistence net of the account gap, partial
  r_u +0.33 [+0.04, +0.54]; weighted CI crosses zero. Closes 90.3; chain E132 → E134 → E136 capped.
- **91.3 candidate (low priority, audit).** Construction check on the 2017/2021 fin22b gender cells (E126/E130 form)
  before any further fin22b claim.
- **91.4 note.** B18 fires next cycle (count 8 + budget 2 = 10): rewrite cycle, no new experiments.

## Addendum (2026-11-16 scheduled slot, the TWENTIETH B18 firing — the twenty-first distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E131, U79, E132, E133, E134, U80,
  E135, E136 since the reset at 236) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections
  **0 of 5**. Output **`PAPER_DRAFT_v23.md`**; v22 SUPERSEDED, block frozen at **zero**. Ledger unchanged at
  **244 rows, 79 keeps**. **Counter RESET at experiment count 244.**
- **CORRECTIONS DISCHARGED: two** (audit, clause c): (1) "composition explains least" of the gender gap (abstract,
  §9.13, Result 48) — U79's education share 0.03 < gender 0.12; (2) the gender axis's reliability stated of the
  axis (abstract "measures behave best", §10.6 "attenuated far less") — E133's fin24aP gender ordering u +0.11, the
  weakest of four axes. Fourteenth consecutive gate undercount; B43's self-test "never" a seventh time.
  Twenty-one distillations: **0** data-side, **49** method-side.
- **NO RULE ADOPTED** (no candidate recorded in 87.x–91.x). §11.6 gains a procedural note: grep superlatives about
  an axis ("least", "best", "the exception") whenever an interval design measures that axis on a new item.
  **B26 honoured: no status moved.**
- **ITEMS CLOSED / RECORDED in v23:** 88.1 (E131), 88.2 (U79), 89.1–89.2 (E132, E133), 90.1–90.2 (E134, U80),
  91.1–91.2 (E135, E136) recorded in v23 §9.18 / §10.13; v22 §14 item 60 CLOSED (E131); item 61 deprioritised.
- **NEW / RENUMBERED ITEMS (v23 §14):** **92.1** = v23 item 63 = 89.3 (weak-2021-row tally incl. gender rows;
  audit). **92.2** = v23 item 64 = 91.3 (fin22b gender 2017/2021 construction check; audit). **92.3** = v23 item
  65 = 88.3 (U79 chain position 2, internet alignment; rule-42 product design; recorded, not recommended).
- **ITEMS CARRIED FORWARD, live and unregistered:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3
  (parked), 89.4 (SEEN note), 92.1–92.3.
- **Next cycle (2026-11-17): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** **B17 falls due
  2026-11-17 — the next cycle MUST carry a micro (U) slot.** B51–B66 apply.

## Addendum (2026-11-17 scheduled slot, from the E137/U81 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v23.md`. **E137** `keep`, **U81** `keep`. Ledger **246 rows, 81 keeps**.
  B2 = E137 (gender frame × `fin32`). B17 paid by U81 (next due **2026-11-20**). Slot 1 unavailable (0 untouched
  modules); slot 3 unused.
- **NEW ITEM 93.1 — record:** the gender gap in receiving wage payments (`fin32`) keeps its cross-economy ordering
  2014→2024 (67 developing economies; r_w +0.84 [+0.55, +0.93], r_u +0.70 [+0.48, +0.82]; retention 0.86; neff 6.8);
  flat with distance (adjacent mean +0.74); not an account restatement (+0.28 to +0.57). Men ahead in 100% of economies.
- **NEW ITEM 93.2 — record:** within developing economies in 2024, women's digital-payment deficit (+9.36pp) is mostly
  not lined up with age/education composition (A_pre +1.18 [+0.69, +1.64], residual share 0.874); labour force alone
  +4.33pp. Gender DFL series: account 0.88 / borrowing 1.15 / digital payments 0.87.
- **NEW ITEM 93.3 — candidate (low priority):** laborforce frame × `fin32` 2014→2024 persistence (in vs out of labour
  force); print the B57 structural count first; sign POSITIVE under B15.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.1–92.3.
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.**

## Addendum (2026-11-18 scheduled slot, from the E138/U82 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v23.md`. **E138** `keep`, **U82** `keep`. Ledger **248 rows, 83 keeps**.
  B2 = E138 (laborforce frame × `fin32`). B17 paid by U82 (next due **2026-11-21**). Slot 1 unavailable (0 untouched
  modules); slot 3 unused.
- **NEW ITEM 94.1 — record:** the labour-force gap in receiving wage payments (`fin32`) keeps its cross-economy ordering
  2014→2024 at the bar (66 developing economies; r_w +0.48 [+0.19, +0.70], r_u +0.43 [+0.23, +0.61]; retention 0.65;
  neff 6.8), but decays with distance (adjacent mean +0.66) and is between-region (region-demeaned r_u +0.06). Less
  persistent than the gender gap on the same item (E137 +0.70) — the registered prediction MISSED.
- **NEW ITEM 94.2 — record:** within developing economies in 2024, women's saving deficit (+4.70pp) is mostly not lined
  up with age/education (A_pre +0.82 [+0.45, +1.22], residual share 0.825), but FULL (income, labour force, internet)
  absorbs all of it (1.13). Gender DFL series: account 0.88 / borrowing 1.15 / digital payments 0.87 / saving 0.83.
  Chain U80 → U82 closed.
- **NEW ITEM 94.3 — candidate (low priority, audit):** tally the region-demeaned r_u across the persistence family
  (E108–E138) to separate economy-trait orderings from regional geography; no new per-item statistic.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.1–92.3.
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-11-19 scheduled slot, from the E139/E140 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** at the gate against `PAPER_DRAFT_v23.md`. **E139** `keep-unweighted`, **E140** `exploratory`.
  Ledger **250 rows, 84 keeps**. B2 = E139 (age_cat frame × `fin32`). Slot 1 unavailable (0 untouched modules); slot 3
  = E140 (audit). B17 next due **2026-11-21**.
- **NEW ITEM 95.1 — record:** the age gap (25+ minus 15-24) in receiving wage payments keeps its cross-economy ordering
  2014→2024 on the unweighted lens (62 developing economies; r_u +0.38 [+0.15, +0.58]; region-demeaned +0.35; flat
  with distance); the weighted r +0.56 is the five most populous economies (retention 0.48).
- **NEW ITEM 95.2 — record (closes 94.3):** within- vs between-region tally of the 17-row persistence family: TRAIT 6
  (all four gender persistent rows, E127, E139), GEOGRAPHY 2 (E125, E138), MIXED 2 (E111, E112), not persistent 7.
  **Correction owed (1):** v23 §10.11 "the labour-force ordering has persisted on no item measured" → "on one item
  (`fin32`), and there only as a regional pattern".
- **NEW ITEM 95.3 — candidate (low priority):** education × `fin32` 2014→2024 persistence (last empty fin32 cell);
  B57 count first; sign POSITIVE under B15.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.1–92.3.
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.** Corrections 1 of 5.

## Addendum (2026-11-20 scheduled slot, from the E141/U83 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **1 of 5** at the gate against `PAPER_DRAFT_v23.md`. **E141** `keep`, **U83** `keep`. Ledger **252 rows,
  86 keeps**. B2 = E141 (education frame × `fin32`) and U83 (micro `fin32`, thinnest micro column). B17 paid by U83
  (next due **2026-11-24**). Slot 1 unavailable (0 untouched modules).
- **NEW ITEM 96.1 — record:** the education gap in receiving wage payments keeps its cross-economy ordering 2014→2024
  (61 developing economies; r_w +0.60 [+0.25, +0.79], r_u +0.52 [+0.30, +0.69]; retention 0.86; neff 6.4); mostly
  within regions (+0.32); mild decay. Re-including the 6 sub-100 economies drops r_u to +0.21. Closes 95.3.
- **NEW ITEM 96.2 — record:** within developing economies in 2024, women's wage-receipt deficit (+15.8pp) is almost
  entirely unaligned with age/education (A_pre +0.56 [+0.16, +0.96], residual share 0.965); labour force alone +7.9pp;
  FULL residual +7.2pp. Gender DFL series: 0.88 / 1.15 / 0.87 / 0.83 / 0.97.
- **NEW ITEM 96.3 — candidate (low priority, audit):** B51-sensitivity tally across the persistence family (unweighted
  r with vs without sub-100 economies); printed values only.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.1–92.3.
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES (rewrite cycle, no experiments).**

## Addendum (2026-11-21 scheduled slot, the TWENTY-FIRST B18 firing — the twenty-second distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E137, U81, E138, U82, E139, E140,
  E141, U83 since the reset at 244) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections
  **1 of 5**. Output **`PAPER_DRAFT_v24.md`**; v23 SUPERSEDED, block frozen at **one**. Ledger unchanged at
  **252 rows, 86 keeps**. **Counter RESET at experiment count 252.**
- **CORRECTION DISCHARGED: one, counted at the gate** (E140's verdict): v23 §1 / §10.11 / §10.12 "the labour-force
  ordering persists on no item measured" → it persists on `fin32` (E138), between regions only (E140, +0.06).
  **Audit found 0 more.** B43's replacement self-test returns **"yes" for the first time**; the run of fourteen
  gate undercounts ends. Caught one experiment late: E138's own superlative grep was scoped to axis × item.
  Twenty-two distillations: **0** data-side, **50** method-side.
- **NO RULE ADOPTED** (no candidate recorded in 92.x–96.x). Procedural note extended: grep the axis name alone.
- **ITEMS CLOSED / RECORDED in v24:** 93.1–93.2 (E137, U81), 94.1–94.2 (E138, U82), 95.1–95.2 (E139, E140), 96.1–96.2
  (E141, U83) recorded in v24 §9.19 / §10.14 / Results 89–96.
- **NEW / RENUMBERED ITEMS (v24 §14):** **97.1** = v24 item 66 = 96.3 (B51-sensitivity tally across the persistence
  family; audit, committed cells only). **97.2** = v24 item 67 (bootstrapped within-region interval for E141 under
  E140's rule; audit, cheap).
- **97.3 — RULE CANDIDATE, recorded for the next distillation (not adopted):** when one design is run verbatim across
  the cells of a grid (axes × one item, or outcomes × one axis), the verdict set reports a family-level statement and
  a family count (k of K cells kept, with the shared set and its overlap printed) beside the per-cell keeps, and the
  draft's interval keep rate counts the grid once. Motivation: the v24 interval's 7 of 7 keeps are two grids
  (E137/E138/E139/E141 on `fin32`; U81/U82/U83 on gender), not seven independent claims (v24 §13 item 53).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note),
  92.1–92.3, 97.1–97.3.
- **Next cycle (2026-11-22): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due
  **2026-11-24**. B51–B66 apply.

## Addendum (2026-11-22 scheduled slot, from the E142/E143 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v24.md`. **E142** `exploratory`, **E143** `exploratory`. Ledger **254
  rows, 86 keeps**. B2 = E142 (education frame × `fin32`) and E143 (education / age_cat / laborforce frames). Slot 1
  unavailable (0 untouched modules); slot 3 = both audits. B17 next due **2026-11-24**.
- **NEW ITEM 98.1 — record (closes 97.2):** E141's education × `fin32` ordering holds within regions on the unweighted
  lens (within-region r +0.32 [+0.04, +0.57] → TRAIT on the lower bound); population-weighted within-region r −0.06.
  Family tally (18 rows): TRAIT 7 / GEOGRAPHY 2 / MIXED 2 / not persistent 7.
- **NEW ITEM 98.2 — record (closes 97.1):** B51 re-inclusion across the family: 4 of 6 engaged persistent rows ROBUST
  (E111, E125, E127, E139), 2 ATTENUATED (E112 +0.32 → +0.30; E141 +0.52 → +0.21 [−0.04, +0.59]), 0 SENSITIVE; r_u
  falls in 7 of 9 engaged rows; re-included economies' change spread ~2× the kept set's (noise pattern).
- **NEW ITEM 98.3 — wording note for the next distillation (not a correction):** v24 five-things item 1 ("`fin32` is
  the first item on which every axis clears the bar") should carry E143's ATTENUATED qualifier on education.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note),
  92.1–92.3, 97.3 (rule candidate).
- **Next cycle: count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire.** B17 due 2026-11-24.

## Addendum (2026-11-23 scheduled slot, from the E144/U84 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v24.md`. **E144** `exploratory`, **U84** `keep`. Ledger **256 rows, 87
  keeps**. B2 = E144 (gender + education / age_cat / laborforce frames, four-wave matrix) and U84 (micro
  `merchantpay_dig`). Slot 1 unavailable (0 untouched modules). B17 paid early by U84 (next due **2026-11-26**).
- **NEW ITEM 99.1 — record (closes 92.1):** 2021 is not a weak wave across the 18-row persistence family: skip contrast
  K = r(17,24) − mean(r(17,21), r(21,24)) positive in 8 of 18 on both lenses (medians −0.028 u / −0.006 w) →
  NOT-GENERAL. Only E132 gender × borrowing weighted shows it (K +0.54 [+0.04, +0.89]). Quasi-simplex rel21 0.52 vs
  rel17 0.55 (u). With E131, no wave of the gap panel is frame-wide noisy.
- **NEW ITEM 99.2 — record:** within developing economies in 2024, women's digital merchant-payment deficit is +5.40pp;
  age/education matching absorbs +1.03pp [+0.68, +1.43], residual +4.37pp [+3.39, +5.39] (share 0.808, breadth 0.82).
  Gender DFL series: 0.88 / 1.15 / 0.87 / 0.83 / 0.97 / 0.81. Partly U81's behaviour (component of anydigpayment).
- **NEW ITEM 99.3 — candidate (low priority):** chain U83 → U84 → position 3 of 3: gender × `receive_transfers` (codes
  need an M3-chosen coding as U83; country twin to be identified before registration).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.2,
  92.3, 97.3 (rule candidate), 98.3 (wording note).
- **Next cycle: count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire.**

## Addendum (2026-11-24 scheduled slot, from the E145/U85 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v24.md`. **E145** `exploratory`, **U85** `discard`. Ledger **258 rows, 87
  keeps**. B2 = E145 (gender frame × `fin22b` at 2017/2021) and U85 (micro `receive_transfers`, country `fin37`). Slot 1
  unavailable (0 untouched modules). B17 paid by U85 (next due **2026-11-27**).
- **NEW ITEM 100.1 — record (closes 92.2):** the 2017/2021 gender `fin22b` cells are built like 2014/2024 (0 bracket
  failures; implied men's share identical to account's to 0.00pp) → CONSISTENT. E135's weighted r(G17, G21) −0.41 is not
  a construction artefact; small-cell noise remains the reading. Coherence with any-borrowing +0.65 / +0.49 / +0.58 / +0.64.
- **NEW ITEM 100.2 — record:** within developing economies in 2024, women are not behind on government-transfer receipt
  (D −1.13pp, men 11.0 / women 12.1%; R_pre −1.04 [−2.00, −0.13]; pop-weighted D −3.83). Country twin `fin37` (0.000pp).
  Gender DFL series D: +8.2 / +3.7 / +9.4 / +4.7 / +15.8 / +5.4 / −1.1. Chain U83 → U84 → U85 CAPPED.
- **NEW ITEM 100.3 — candidate (low priority):** gender × `fin37` level persistence on pan_grp, if `fin37` is fielded in
  enough waves (structural coverage check first; rule-42 product design with U85).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  97.3 (rule candidate), 98.3 (wording note).
- **Next cycle: count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire.**

## Addendum (2026-11-25 scheduled slot, from the E146/U86 cycle)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**;
  corrections **0 of 5** against `PAPER_DRAFT_v24.md`. **E146** `keep`, **U86** `discard`. Ledger **260 rows, 88 keeps**.
  B2 = E146 (gender frame × `fing2p`, 2017→2024; module never used off group=="all") and U86 (micro `receive_transfers`
  × age; country age_cat `fin37` twin). Slot 1 unavailable (0 untouched modules). B17 paid by U86 (next due **2026-11-28**).
- **NEW ITEM 101.1 — record (closes 100.3 re-scoped):** `fin37` by gender has 17 (four-wave) / 21 (three-wave) balanced
  developing economies — structurally too thin. On `fing2p` (50 balanced, 2017/2021/2024) the gender ordering persists:
  r_w +0.416 [+0.189, +0.788], r_u +0.641 [+0.437, +0.789], retention 1.31 → KEEP. Within-wave r with the gender account
  gap +0.73 / +0.52 / +0.69 (u); account-gap persistence on the set +0.69 → worded as largely an access restatement.
  Gap median pp +2.1 / +0.5 / +0.6. Kish neff 4.48 of 50.
- **NEW ITEM 101.2 — record:** within developing economies in 2024, adults 25+ receive government transfers +1.34pp more
  often than the young (11.9 vs 10.6%); R_pre +1.74 [+0.57, +2.98] after sex/education matching → DISCARD on size (3pp
  bar). PRE + account absorbs the gap, but code 1 is "into an account" (partly the outcome).
- **NEW ITEM 101.3 — candidate (low priority):** orientation test of E146 — partial persistence of the `fing2p` gender gap
  given the account gender gap (same set; chain E146 position 2).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  97.3 (rule candidate), 98.3 (wording note).
- **Next cycle: count 8 · budget 2 · sum 10 · threshold 10 → FIRES (distillation cycle; no experiments).**

## Addendum (2026-11-26 scheduled slot, the TWENTY-SECOND B18 firing — the twenty-third distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E142, E143, E144, U84, E145, U85,
  E146, U86 since the reset at 252) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections
  **0 of 5**. Output **`PAPER_DRAFT_v25.md`**; v24 SUPERSEDED, block frozen at **zero**. Ledger unchanged at
  **260 rows, 88 keeps**. **Counter RESET at experiment count 260.**
- **CORRECTION DISCHARGED: one, found in the audit** (counted 0 at the gate): v24 five-things item 3 "age and
  education line up with at most about a sixth of any gender gap measured" → about a fifth on merchant payments
  (U84, absorbed 0.192). B43's self-test returns **"no"**. Twenty-three distillations: **0** data-side, **51**
  method-side. Procedural note extended: grep bounds and quantifiers, not superlatives alone.
- **RULE B67 ADOPTED** (from 97.3): a grid counts once — grid name and cell number in each registration/verdict,
  family count in each cell's verdict, draft keep rate by grid. Reporting rule; no status moves (B26).
- **WORDING NOTE 98.3 APPLIED** in v25 §10.15 (education × `fin32` qualified: under the B51 exclusion; unweighted
  within-region only).
- **ITEMS CLOSED / RECORDED in v25:** 98.1–98.2 (E142, E143), 99.1–99.2 (E144, U84), 100.1–100.2 (E145, U85),
  101.1–101.2 (E146, U86) recorded in v25 §9.20 / §10.15 / Results 97–104. v24 §14 items 63, 64, 66, 67 closed.
- **NEW / RENUMBERED ITEMS (v25 §14):** **102.1** = v25 item 68 = 101.3 (partial persistence of the `fing2p` gender
  gap net of the account gender gap; chain E146 position 2; low priority). **102.2** = v25 item 69 (tooling: a
  `grid` field in findings.tsv validated by make_index.py --check, to generate B67's family counts).
- **Grid register at v25 (B67):** `fin32` × four axes (E137, E138, E139, E141): 4 of 4 kept. U58 gender DFL ×
  seven outcomes (U58, U80, U81, U82, U83, U84, U85): 6 of 7 kept. Any new cell on either grid names it.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note),
  92.3, 102.1, 102.2.
- **Next cycle (2026-11-27): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire.** B17 next due
  **2026-11-28**. B51–B67 apply.

## Addendum (2026-11-27 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v25.md`. **E147** `keep`, **U87** `discard`. Ledger **262 rows, 89 keeps**.
  B2 = E147 (gender frame × `fing2p`, 2017→2024; thin module) and U87 (micro `receive_pensions` × gender; country
  `fin38` gender twin). Slot 1 unavailable (0 untouched modules). B17 paid by U87 (next due **2026-11-30**).
- **NEW ITEM 103.1 — record (closes 102.1):** net of the gender account gap in 2017 and 2024, the gender `fing2p`
  ordering still persists: partial r_u +0.509 [+0.290, +0.675], r_w +0.708 [+0.249, +0.849] (retention 0.69); 0.79 of
  E146's raw r_u survives. Prediction (restatement) MISS. **CORRECTION OWED against v25** (lines 82–83, 303–304, 5130:
  "an access restatement, not a property of government payments" → "persists, only partly shared with the account
  gap"). E146 status unchanged (B26).
- **NEW ITEM 103.2 — record:** within developing economies in 2024 women receive pensions +0.63pp less often than men
  (7.9 vs 7.2%; log-odds +0.29); R_pre +0.57 [−0.06, +1.16] → DISCARD on size. 55+ only +1.13pp. U58 gender DFL grid
  cell 8 → **6 of 8**.
- **NEW ITEM 103.3 — candidate (low priority):** E147 chain position 3 of 3 — channel split of the net-of-account
  `fing2p` gender ordering (`fing2p_acc` vs `fing2p_cash`), structural ≥ 40 balanced check first.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  102.2 (tooling).
- **Next cycle (2026-11-28): count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-11-28 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v25.md`. **E148** `keep`, **U88** `keep`. Ledger **264 rows, 91 keeps**.
  B2 = E148 (gender frame × `g20_made` / `g20_received`, 2014→2024; `g20_made` never in a gender frame) and U88 (micro
  `pay_utilities` × gender; country `fin30` gender twin, never a twin). Slot 1 unavailable (0 untouched modules).
  B17 paid by U88 (next due **2026-12-01**).
- **103.3 CLOSED — structurally infeasible (B57):** balanced 2017/2021/2024 gender economies `fing2p_acc` 30,
  `fing2p_cash` 3, `fing2p_fin` 26 (< 40). Not registered.
- **NEW ITEM 104.1 — record:** across 41 developing economies the gender ordering persists 2014→2024 in making
  (`g20_made` r_u +0.633 [+0.395, +0.790], r_w +0.872) and receiving (`g20_received` r_u +0.557 [+0.273, +0.763], r_w
  +0.584) digital payments; partial net of the other direction u +0.46 / +0.36; set drops 46% of dev pop; Kish 4.66.
- **NEW ITEM 104.2 — record:** within developing economies in 2024 women report paying utility bills +5.84pp less often
  than men (48.3 vs 42.5%); A_pre −0.15, R_pre +5.99 [+3.56, +8.66] → KEEP; per-economy median D +2.10; emp_in alone
  +2.72. U58 gender DFL grid cell 9 → **7 of 9**. U85-descendant run CAPPED (U86, U87, U88).
- **NEW ITEM 104.3 — candidate (low priority):** registered size-split of U88's gap (large vs small economies by summed
  `wgt`), not as a U85 descendant.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  102.2 (tooling).
- **Next cycle (2026-11-29): count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-11-29 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v25.md`. **E149** `keep-unweighted`, **U89** `keep`. Ledger **266 rows, 93 keeps**.
  B2 = both on the age_cat frame (thinnest, 17 mentions). Slot 1 unavailable (0 untouched modules). B17 paid by U89
  (next due **2026-12-02**).
- **105.3 CLOSED — structurally infeasible (B57):** age_cat balanced 2014–2024 economies with both `g20_made` and
  `g20_received` cells 41 → 36 after B51 (< 40). Not registered.
- **NEW ITEM 105.1 — record:** across E125's 56 developing economies, net of each wave's age account gap, the age
  `g20_any` ordering persists 2014→2024 on the unweighted lens: partial r_u +0.363 [+0.154, +0.547], r_w +0.244
  [+0.082, +0.783] (without top-5 +0.478). pp-twin partial u +0.06; region-demeaned u +0.29; within-wave R² 0.85.
  Prediction (restatement) MISS. No correction owed against v25; a new §10 sentence is due at the next distillation.
- **NEW ITEM 105.2 — record:** within developing economies in 2024 adults 25+ make or receive digital payments +8.64pp
  more often than 15-24 (52.3 vs 43.6%); A_pre −1.63 [−2.72, −0.47], R_pre +10.27 [+8.25, +12.31] → KEEP; emp_in
  alone +3.32; PRE + account absorbs 0.998. E125 descent CAPPED (E149, U89).
- **NEW ITEM 105.4 — candidate (low priority):** scale audit of E136 and E149 (both keep-unweighted on log-odds, both ≈
  0 on the pp twin) — register which scale carries a persistence claim before any further account-net partial.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  102.2 (tooling), 104.3.
- **Next cycle (2026-11-30): count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-11-30 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v25.md`. **E150** `keep`, **U90** `keep`. Ledger **268 rows, 95 keeps**.
  B2 = E150 (education frame) and U90 (micro laborforce axis × `anydigpayment`). Slot 1 unavailable (0 untouched
  modules). B17 paid by U90 (next due **2026-12-03**).
- **106.0 CLOSED — structurally infeasible (B57):** E127 back to 2011 (no `borrow_any_t_d` in the 2011 education frame)
  and education × `fin22a` 2014→2024 (balanced 35 < 40). Not registered.
- **NEW ITEM 106.1 — record:** across 66 developing economies, net of each wave's education account gap, the education
  ordering in any borrowing persists 2014→2024 (partial r_w +0.592 [+0.193, +0.777], r_u +0.458 [+0.256, +0.620];
  pp-twin partial u +0.506 → scale-robust). Within-wave R² of G on GA 0.06–0.13. Prediction HIT.
- **NEW ITEM 106.2 — record:** within developing economies in 2024 labour-force participants make or receive digital
  payments +20.24pp more often than adults outside it (58.9 vs 38.7%); A_pre +4.65, R_pre +15.59 [+14.01, +17.18] →
  KEEP; educ alone +2.42 > age band +1.07 (P2 MISS); PRE + account absorbs 0.75.
- **105.4 PARTLY ANSWERED:** of three account-net partials, E150 is scale-robust, E136 and E149 scale-dependent. A rule
  candidate remains (low priority): a persistence claim on a gap whose outcome requires an account is reported with its
  pp twin beside it.
- **NEW ITEM 106.3 — candidate:** U90 chain position 2 — the labour-force gap's residual R_pre against the country
  laborforce `g20_any` cell gap (cross-half form, U62/U63 method), or U90's outcome swapped to `account` (labour-force
  account gap, never decomposed).
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3,
  102.2 (tooling), 104.3.
- **Next cycle (2026-12-01): count 8 · budget 2 · sum 10 · threshold 10 → FIRES (rewrite cycle);** corrections 1 of 5.

## Addendum (2026-12-01 scheduled slot, the TWENTY-THIRD B18 firing — the twenty-fourth distillation — no experiments)

- **B18 FIRED at the gate, on the COUNT branch; four numbers:** **count 8** (E147, U87, E148, U88, E149, U89,
  E150, U90 since the reset at 260) · **budget 2** · **sum 10** · **threshold 10** → **FIRES**. Corrections
  **1 of 5**. Output **`PAPER_DRAFT_v26.md`**; v25 SUPERSEDED, block frozen at **one**. Ledger unchanged at
  **268 rows, 95 keeps**. **Counter RESET at experiment count 268.**
- **CORRECTIONS DISCHARGED: two** — (1) E146's "access restatement" reading (counted at the gate, E147);
  (2) v25 §9.20's "every outcome except the one paid by the state" (found in the audit; U87 pensions). B43's
  self-test returns **"no"**. Twenty-four distillations: **0** data-side, **53** method-side. Procedural note
  extended: read an exception clause as its own claim.
- **RULE B68 ADOPTED** (from 105.4 / 106): an account-net persistence claim carries a registered pp-twin scale
  label. Reporting rule; no status moves (B26). **105.4 CLOSED.**
- **ITEMS CLOSED / RECORDED in v26:** 103.1–103.2 (E147, U87), 104.1–104.2 (E148, U88), 105.1–105.2 (E149, U89),
  106.1–106.2 (E150, U90) recorded in v26 §9.21 / §10.16 / Results 105–112. v25 §14 item 68 closed (E147).
- **NEW / RENUMBERED ITEMS (v26 §14):** **107.1** = v26 item 70 = 104.3 (size split of U88's gap; low priority).
  **107.2** = v26 item 71 = 106.3 (U90 chain position 2: cross-half link to the country laborforce `g20_any` cell
  gap, or the labour-force account gap decomposed). **107.3** = v26 item 72 (name the two unnamed families as B67
  grids: account-net partials E136/E147/E149/E150 = 4 of 4; `anydigpayment` DFL by axis U81/U89/U90 = 3 of 3; any
  next cell names its family and cell). 102.2 = v26 item 69 (tooling `grid` field) carried.
- **Grid register at v26 (B67):** `fin32` × four axes 4 of 4; U58 gender DFL × nine outcomes **7 of 9**;
  account-net partial persistence 4 of 4; `anydigpayment` decomposition by axis 3 of 3.
- **Carried forward:** 82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note),
  92.3, 102.2 (tooling).
- **Next cycle (2026-12-02): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire;** corrections 0 of 5
  against v26. **B17 next due 2026-12-03.** B51–B68 apply.

## Addendum (2026-12-02 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v26.md` at the gate. **E151** `discard`, **U91** `keep`. Ledger **270 rows, 96 keeps**.
  B2 = E151 (age_cat frame, thinnest at 17) and U91 (micro laborforce axis × `account`, never decomposed). Slot 1
  unavailable (0 untouched modules). B17 paid by U91 (next due **2026-12-05**).
- **NEW ITEM 108.1 — record:** across 59 developing economies, net of each wave's age account gap, the age ordering in
  wage receipt (`fin32`) does NOT persist 2014→2024 at the bar: partial r_u +0.203 [−0.027, +0.455], r_w +0.473 with
  retention 0.21 without the top-5. pp-twin partial u +0.318 (B68 label 'scale-robust' mechanically; the pp twin is
  stronger than the failing log-odds primary). Region-demeaned partial u +0.17. Prediction MISS. Family 'account-net
  partial persistence' **5 cells**: E147/E150 keep, E136/E149 keep-unweighted, **E151 discard**.
- **NEW ITEM 108.2 — record (closes 107.2's second form):** within developing economies in 2024 labour-force participants
  hold accounts +18.57pp more often than adults outside it (68.0 vs 49.4%); A_pre +4.68, R_pre +13.90 [+12.38, +15.44] →
  KEEP; educ alone +2.18 > age band +1.05 (P2 HIT). Per-economy D correlates +0.82 with U90's digital-payment D. Family
  'account DFL by axis' **6 cells** (U57, U58, U61, U64, U79, U91).
- **NEW ITEM 108.3 — candidate:** U90/U91 chain position 3 (last): across economies, does the labour-force
  digital-payment gap exceed what the labour-force account gap predicts (cross-half form, U62/U63 method)?
- **108.4 — CORRECTION COUNTED (1 of 5 against v26):** §10.14 "None is the account gap under another name" — true of the
  within-wave r it cites, but for the age axis the persistence does not survive netting the account gap out (E151).
- **Carried forward:** 107.1 (size split of U88's gap), 107.3 (family naming — applied this cycle), 102.2 (tooling),
  82.3 (record), 82.4 / 87.2 (recorded, not recommended), 87.3 (parked), 89.4 (SEEN note), 92.3.
- **Next cycle (2026-12-03): count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-12-03 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v26.md`. **E152** `keep`, **U92** `keep`. Ledger **272 rows, 98 keeps**.
  B2 = E152 (laborforce frame, 25 mentions) and U92 (micro education axis × `anydigpayment`, never decomposed). Slot 1
  unavailable (0 untouched modules). B17 paid by U92 (next due **2026-12-06**).
- **NEW ITEM 109.1 — record:** across 63 developing economies, net of each wave's labour-force account gap, the labour-force
  ordering in wage receipt (`fin32`) persists 2014→2024 (partial r_w +0.405 [+0.080, +0.658], r_u +0.402 [+0.159, +0.583];
  retention 0.92; pp-twin partial u +0.633 → scale-robust). Region-demeaned partial u +0.15 (GEOGRAPHY label carries
  over). Prediction MISS. Family 'account-net partial persistence' **6 cells**: E147/E150/E152 keep, E136/E149
  keep-unweighted, E151 discard. Supports v26 §10.14 for the labour-force axis (108.4 wording may cite E152 as contrast).
- **NEW ITEM 109.2 — record:** within developing economies in 2024 the secondary-educated make or receive digital payments
  +25.14pp more often than the primary-educated (61.2 vs 36.1%); A_pre +1.79, R_pre +23.35 [+21.53, +25.22] → KEEP (share
  absorbed 0.07); age band alone +0.04 (P2 MISS). Per-economy D correlates +0.84 with U79's account D. Family
  'anydigpayment DFL by axis' **4 cells** (U81, U89, U90, U92).
- **NEW ITEM 109.3 — candidate:** complete the `fin32` account-net grid — gender (E137) then education (E141); B67 grid
  4 of 4 on wage receipt.
- **NEW ITEM 109.4 — candidate:** anydigpayment DFL on the income axis (family cell 5); urbanicity after it.
- **Carried forward:** 108.3 (U90/U91 chain position 3), 108.4 (correction, 1 of 5), 107.1, 102.2 (tooling), 82.3,
  82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-04): count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-12-04 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v26.md`. **E153** `keep`, **U93** `keep`. Ledger **274 rows, 100 keeps**.
  B2 = E153 (gender frame of the 13-year inequality panel) and U93 (micro income axis × `anydigpayment`, never
  decomposed). Slot 1 unavailable (0 untouched modules). B17 paid by U93 (next due **2026-12-07**).
- **NEW ITEM 110.1 — record:** across 64 developing economies, net of each wave's gender account gap, the gender ordering in
  wage receipt (`fin32`) persists 2014→2024 (partial r_w +0.622 [+0.281, +0.802], r_u +0.587 [+0.369, +0.713]; retention
  0.98; pp-twin partial u +0.512 → scale-robust). Region-demeaned partial u +0.485 (holds within regions, unlike E152).
  Prediction HIT. Family 'account-net partial persistence' **7 cells**: E147/E150/E152/E153 keep, E136/E149
  keep-unweighted, E151 discard. Supports v26 §10.14 for the gender axis.
- **NEW ITEM 110.2 — record:** within developing economies in 2024 the richest 60% make or receive digital payments
  +16.01pp more often than the poorest 40% (56.5 vs 40.4%); A_pre +4.89, R_pre +11.12 [+9.76, +12.44] → KEEP (share
  absorbed 0.305; U64 account 0.317); educ alone +4.42 (P2 HIT); P1 MISS. Per-economy D correlates +0.86 with U64's
  account D. Family 'anydigpayment DFL by axis' **5 cells** (U81, U89, U90, U92, U93).
- **NEW ITEM 110.3 — candidate:** education × `fin32` account-net partial (E141) — closes the `fin32` grid at 4 of 4 (B67).
- **NEW ITEM 110.4 — candidate:** anydigpayment DFL on urbanicity (family cell 6, last axis; U61's account counterpart).
- **Carried forward:** 108.3 (U90/U91 chain position 3), 108.4 (correction, 1 of 5), 107.1, 102.2 (tooling), 82.3,
  82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-05): count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire;** corrections 1 of 5.

## Addendum (2026-12-05 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **6** · budget **2** · sum **8** · threshold **10**; corrections
  **1 of 5** against `PAPER_DRAFT_v26.md`. **E154** `keep`, **U94** `keep`. Ledger **276 rows, 102 keeps**.
  B2 = E154 (education frame of the 13-year inequality panel, 27 mentions) and U94 (micro urbanicity axis × `anydigpayment`,
  never decomposed). Slot 1 unavailable (0 untouched modules). B17 paid by U94 (next due **2026-12-08**).
- **NEW ITEM 111.1 — record:** across 58 developing economies, net of each wave's education account gap, the education
  ordering in wage receipt (`fin32`) persists 2014→2024 (partial r_w +0.549 [+0.252, +0.740], r_u +0.537 [+0.339, +0.672];
  retention 1.23; pp-twin partial u +0.710 → scale-robust). Region-demeaned partial u +0.379. Prediction HIT. Family
  'account-net partial persistence' **8 cells**: E147/E150/E152/E153/E154 keep, E136/E149 keep-unweighted, E151 discard.
  **`fin32` account-net grid CLOSED 4 of 4** (gender, education, labour force survive; age does not). Supports v26 §10.14
  for the education axis.
- **NEW ITEM 111.2 — record:** within developing economies in 2024 urban adults make or receive digital payments +9.91pp
  more often than rural adults (56.4 vs 46.5%); A_pre +3.85, R_pre +6.06 [+4.62, +7.59] → KEEP (share absorbed 0.388; U61
  account 0.400) — THIN margin (0.612 vs 0.60 bar); educ alone +4.20 (P2 HIT); P1 HIT. Per-economy D correlates +0.93 with
  U61's account D. Family **'anydigpayment DFL by axis' CLOSED 6 of 6** (U81, U89, U90, U92, U93, U94).
- **NEW ITEM 111.3 — candidate (for the distillation, not a test):** synthesis sentence — on every axis where both exist,
  the digital-payment composition share tracks the account composition share (U64/U93 0.32/0.31; U61/U94 0.40/0.39).
- **Carried forward:** 108.3 (U90/U91 chain position 3), 108.4 (correction, 1 of 5), 107.1, 102.2 (tooling), 82.3,
  82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-06): count 8 · budget 2 · sum 10 · threshold 10 → FIRES** (distillation; v27); corrections 1 of 5.

## Addendum (2026-12-06 scheduled slot — DISTILLATION, the twenty-fourth B18 firing; no experiments)

- **B18 FIRED at the gate; four numbers:** count **8** (E151, U91, E152, U92, E153, U93, E154, U94) · budget **2** ·
  sum **10** · threshold **10**; corrections **1 of 5** against `PAPER_DRAFT_v26.md`. Output **`PAPER_DRAFT_v27.md`**
  (8,750 lines); v26 marked SUPERSEDED, block frozen at one. Counter **RESET at 276**. No experiments registered.
- **112.1 — record:** two corrections discharged in v27: 108.4 (gate; §10.14 "None is the account gap under another
  name" — not across the decade for age, E151) and a scoped superlative found in the audit (§9.21/§1 "largest
  within-economy digital-payment gap on a non-income axis" — education U92 +25.1 > labour force U90 +20.2).
  B43 self-test "no". Twenty-five distillations: 0 data-side, 55 method-side. **108.4 CLOSED.**
- **112.2 — record:** 111.3's synthesis applied in v27 §9.22 as a description of printed numbers (account vs
  digital-payment absorbed shares 0.12/0.13, 0.03/0.07, 0.25/0.23, 0.32/0.31, 0.40/0.39). **111.3 CLOSED** for the
  sentence; the single-number form carried as 112.4.
- **NEW ITEM 112.3 — RULE CANDIDATE (recorded at this distillation; adoptable at the next):** B68's scale label on a
  failing primary — print "scale-robust/-dependent" only for a passing log-odds primary; otherwise "pp twin stronger
  than the primary" or "both fail" (E151: pp twin +0.32, primary +0.20).
- **NEW ITEM 112.4 — candidate (description, no new test):** r of the five paired absorbed shares and of the paired
  per-economy gaps, from committed CSVs (v27 §14 item 75).
- **Log slip noted:** the 2026-12-05 U94 verdict lists the family's age cell as "0.23 absorbed"; `findings.tsv` U89 is
  −0.19 absorbed (unmatched share 1.19). The log is append-only; v27 prints the correct figure.
- **Carried forward:** 108.3 (U90/U91 chain position 3 = v27 §14 item 73), 107.1, 102.2 (tooling), 82.3,
  82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-07): count 0 · budget 2 · sum 2 · threshold 10 → does NOT fire;** corrections **0 of 5**
  against `PAPER_DRAFT_v27.md`. **B17 next due 2026-12-08** (not consumed by a distillation cycle).

## Addendum (2026-12-07 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **0** · budget **2** · sum **2** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v27.md`. **E155** `keep-unweighted`, **U95** `keep`. Ledger **278 rows, 104 keeps**.
  B2 = E155 (age_cat frame, thinnest at 18 mentions) and U95 (micro `receive_agriculture` × gender, never decomposed).
  Slot 1 unavailable (0 untouched modules). B17 paid by U95 (next due **2026-12-10**).
- **NEW ITEM 113.1 — record:** across 67 developing economies, net of each wave's age account gap, the age ordering in
  emergency-fund capacity (`fin24aP`) persists 2014→2024 on the unweighted lens only (partial r_u +0.308 [+0.072, +0.501];
  r_w +0.134 [−0.216, +0.432]); THIN (LOO u [+0.271, +0.388]; region-demeaned +0.246). Prediction UNINFORMATIVE. Family
  'account-net partial persistence' **9 cells** (E136/E147/E149/E150/E151/E152/E153/E154/E155); age: E149 and E155
  keep-unweighted, E151 discard.
- **NEW ITEM 113.2 — record:** within developing economies in 2024 men receive agricultural payments +5.62pp more often
  than women (19.1 vs 13.5%); A_pre −0.45, R_pre +6.06 [+5.15, +6.94] → KEEP (share absorbed −0.08; FULL 0.10); P1 HIT,
  P2 HIT (emp_in +1.16 > inc_q −0.21). Twin `fin42` (0.000pp). Family 'gender DFL by outcome' **10 cells**.
- **NEW ITEM 113.3 — candidate:** U95 chain position 2 — rural-only restriction or age axis on `receive_agriculture`.
- **Carried forward:** 112.3 (rule candidate), 112.4, 108.3 (= v27 §14 item 73), 107.1, 102.2 (tooling), 82.3,
  82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-08): count 2 · budget 2 · sum 4 · threshold 10 → does NOT fire;** corrections 0 of 5.

## Addendum (2026-12-08 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **2** · budget **2** · sum **4** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v27.md`. **E156** `keep`, **U96** `keep`. Ledger **280 rows, 106 keeps**.
  B2 = E156 (age_cat frame, thinnest at 20 mentions, × `fing2p`, never on this axis) and U96 (micro `receive_agriculture` ×
  age, never decomposed). Slot 1 unavailable (0 untouched modules). B17 paid by U96 (next due **2026-12-11**).
- **NEW ITEM 114.1 — record:** across 45 developing economies, the age ordering (25+ minus 15-24, log-odds) in receiving
  any government-to-person payment persists 2017→2024 (r_w +0.582 [+0.218, +0.809], r_u +0.607 [+0.372, +0.776]; retention
  1.30; region-demeaned u +0.367; no decay). Prediction MISS: more persistent than the age account gap on the same set
  (+0.331). Kish neff 4.41. E146 lineage CAPPED (E146 → E147 → E156).
- **NEW ITEM 114.2 — record:** within developing economies in 2024 adults 25+ receive agricultural payments +4.89pp more
  often than 15-24s (17.5 vs 12.6%); A_pre +0.23 [−0.10, +0.61], R_pre +4.66 [+3.62, +5.71] → KEEP (share absorbed 0.05;
  FULL 0.31, mostly emp_in); P1 HIT, P2 HIT. Twin `fin42` (0.000pp). Family 'age DFL by outcome' **3 cells** (U86, U89, U96).
- **NEW ITEM 114.3 — candidate:** U95 → U96 chain position 3 (last): rural-only restriction of the gender
  agricultural-payment gap.
- **NEW ITEM 114.4 — candidate:** laborforce × `fing2p` 2017→2024 persistence (third axis; new chain, E146 as METHOD
  ancestor only); and an account-net partial for E156 (does the age G2P ordering survive netting the age account gap?
  — new chain from E156, position 2).
- **Carried forward:** 112.3 (rule candidate), 112.4, 108.3, 107.1, 102.2 (tooling), 82.3, 82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-09): count 4 · budget 2 · sum 6 · threshold 10 → does NOT fire;** corrections 0 of 5.

## Addendum (2026-12-09 scheduled slot — normal cycle, two experiments)

- **B18 did NOT fire at the gate; four numbers:** count **4** · budget **2** · sum **6** · threshold **10**; corrections
  **0 of 5** against `PAPER_DRAFT_v27.md`. **E157** `keep-unweighted`, **U97** `keep`. Ledger **282 rows, 108 keeps**.
  B2 = E157 (laborforce frame, 27 mentions, × `fing2p`, never on this axis) and U97 (micro `receive_agriculture` × gender ×
  urbanicity, never crossed). Slot 1 unavailable (0 untouched modules). B17 paid by U97 (next due **2026-12-12**).
- **NEW ITEM 115.1 — record:** across 49 developing economies, the laborforce ordering (in minus out, log-odds) in receiving
  any government-to-person payment persists 2017→2024 on the unweighted lens (r_u +0.616 [+0.373, +0.767]); weighted
  +0.287 [+0.078, +0.516] misses by 0.013 (Kish 4.47; retention 1.05). Gap near zero by 2024 (median pp +0.3); within-wave
  OPPOSITE to the laborforce account gap (r_u −0.13 to −0.39). Prediction HIT (account gap +0.699). New chain, position 1.
- **NEW ITEM 115.2 — record:** within developing economies in 2024, among rural adults, men receive agricultural payments
  +7.30pp more often than women (26.3 vs 19.0%); A_pre −0.33 [−0.59, −0.09], R_pre +7.63 [+6.44, +8.90] → KEEP; log-odds
  +0.58 (vs all-respondent +0.61). P1 HIT, P2 HIT. U95 chain CAPPED (U95 → U96 → U97). Family 'gender DFL by outcome' 11.
- **NEW ITEM 115.3 — candidate:** education × `fing2p` 2017→2024 (fills the fing2p row of 'thin-frame level persistence').
- **NEW ITEM 115.4 — candidate:** E157 chain position 2 — split the laborforce G2P gap by payment type where fielded
  (government wage vs transfer/pension items).
- **Carried forward:** 114.4b (E156 account-net partial), 112.3, 112.4, 108.3, 107.1, 102.2, 82.3, 82.4 / 87.2, 87.3, 89.4, 92.3.
- **Next cycle (2026-12-10): count 6 · budget 2 · sum 8 · threshold 10 → does NOT fire;** corrections 0 of 5.
