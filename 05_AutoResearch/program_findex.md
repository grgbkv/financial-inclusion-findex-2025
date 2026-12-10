# Findex autoresearch — program

Autonomous empirical-research loop over the Global Findex 2025 data, adapted from
karpathy/autoresearch. Two streams share one discipline: edit → run → keep-or-discard → log.

## Ground rules

- **`harness.py` is fixed.** All data access goes through it: canonical frames (117-country
  balanced panel, official aggregates, group slices), weighted stats, rigor gates, the
  prediction evaluator. Do not modify during a run.
- **Branch discipline.** Runs happen on `autoresearch/<tag>`, never on main. Stage only
  `05_AutoResearch/` paths, never `git add -A`.
- **Every experiment is committed** before it runs (hypothesis experiments as
  `experiment.py` revisions; prediction experiments as `predictor.py` revisions).

## Stream 1 — hypothesis lab

1. **Pre-register first.** Append to `RESEARCH_LOG.md`: hypothesis, planned test, keep
   threshold — BEFORE looking at the answer. This is the data-dredging control.
2. Implement in `experiment.py`, run, read the result.
3. **Gates (from the working paper's pitfall taxonomy, automated in the harness):**
   G3 declared indicator variant · G4 coverage (n countries + population share) ·
   G5 official-aggregate cross-check where applicable · G6 jackknife sign-stability
   (drop the 5 largest-population countries) for any association claim.
4. Verdict: `keep` only if the pre-registered threshold AND all applicable gates pass.
   Everything — kept and discarded — goes to `findings.tsv`. Discards are data, not failures.
5. Claims are descriptive associations, never causal. Say so in the wording.

Keep thresholds (defaults): weighted |r| ≥ 0.30 for associations; group differences ≥ 5 pp;
level claims within G5 tolerance of official aggregates.

## Stream 2 — prediction lab

Fixed task (in the harness): given panel history ≤ 2021, predict each panel country's 2024
value for `account_t_d`, `fin24aSD_ND`, `fin17a_17a1_d`. Metric: per-target MAE in pp.
Iterate `predictor.py` exactly like autoresearch's `train.py`: commit, run, keep if MAE
improves, revert if not. Log to `results_prediction.tsv`.

## Logging

- `findings.tsv` (tab-separated): id, stream, commit, status, claim, test, effect, gates, note
- `results_prediction.tsv`: commit, target, mae_pp, n, status, description
- `RESEARCH_LOG.md`: pre-registrations and verdicts, chronological.

## Run budget

Supervised session: ~2 hours, then distill kept findings into `EXTENSIONS_DRAFT.md`
(candidate material for a working-paper v2). Within the budget, do not stop to ask
whether to continue; outside it, stop and summarize.

## Stream 3 — micro lab (added 2026-07-11)

Individual-level Global Findex 2025 (144,090 respondents, 140 economies, 2024 wave) via the
fixed `micro.py` module. License: research use only, no redistribution — the microdata/
folder is gitignored; published outputs may contain aggregates and findings, never raw rows.

Rules: all statistics weighted (`wgt`, enforced by the module API); gates M2 (unweighted
cell n ≥ 100 for any subgroup claim) and M3 (micro aggregates must reproduce the country
file within 1pp where an equivalent exists) apply on top of pre-registration. Findings log
to findings.tsv with stream = `micro`. Micro claims are within-2024 cross-sectional
descriptions — no trend language (single wave).

## Amendments (2026-07-11, after the first scheduled run)

1. **The peek rule.** Any exploratory look at an outcome ("calibration check") must be logged
   as an *exploratory* entry BEFORE the formal pre-registration, and a hypothesis whose answer
   was peeked on the same data cannot be logged as `keep` under pre-registration — mark such
   findings `keep-exploratory`. Pre-registration only binds when the answer was genuinely
   unknown at registration time. (Trigger: experiment M1 disclosed a prior calibration peek —
   honest, but the verdict class must reflect it.)
2. **Experiment IDs.** Micro-stream experiments use `U<n>` IDs (U for "unit-level") to avoid
   colliding with the micro gate names M1-M3. Existing rows M1/M2 in findings.tsv are
   grandfathered; read them as U1/U2.

## Amendments (2026-08-01, after the coverage audit)

A coverage audit at experiment 50 found the loop had used **~5% of the country file's 429 indicator
columns**, **11% of the micro file's 192**, **one of four wave transitions**, and **one of seven
country frames**. Fourteen country modules (310 columns) had never been touched, including the
entire consumer-protection/fraud module and the financial-health items. The cause is structural, not
accidental: each cycle's backlog was seeded from the previous cycle's kept finding, which is
hill-climbing, and hill-climbing sinks one deep shaft. The rules below make breadth a constraint
rather than an aspiration. They are additive — every gate, threshold and pre-registration rule above
stands unchanged.

### Breadth discipline

**B1 — Coverage first.** Run `python3 coverage.py` at the start of every cycle, before choosing
hypotheses. It reports, without computing any outcome (so it is never a peek): columns and modules
touched by the ledger, wave transitions used, and frame usage. The cycle's pre-registration must
name the coverage cells its experiments land on.

**B2 — Frame rotation.** At least **one experiment per cycle** must land on an **untouched or thin**
cell: a module the ledger has never used, a wave transition other than 2021→2024, or a country frame
other than `pan_dev` with `group == "all"`. A cycle of three experiments all inside the current
shaft is a protocol violation, however good the hypotheses are.

**B3 — Lineage cap.** No more than **three consecutive experiments** may descend from the same
parent finding. The fourth must jump. Record the parent in the pre-registration so the chain is
auditable; the E23 → E24 → E25 → E26 sequence is exactly the pattern this cap exists to break.

**B4 — Replication window.** A kept 2021→2024 association is a **window claim**, not a general one,
until it has been replicated on at least one earlier transition. Such findings are logged with
status `keep-window`; they are promoted to `keep-general` only after replication, and only a
`keep-general` may enter `EXTENSIONS_DRAFT.md` or the paper draft as a regularity. Existing keeps are
grandfathered as `keep-window` and are listed for replication in `RESEARCH_AGENDA.md` Program 1.

**B5 — Lagged designs are in scope.** Every country-level experiment to date correlates
contemporaneous changes, which is why every claim carries "identifies nothing". Designs that relate a
**level or change at t** to a **subsequent change at t+1** are explicitly allowed and encouraged.
They remain descriptive — a temporal-ordering statement, never a causal one — and must be worded as
such, but they are a strictly stronger form of evidence than same-window co-movement and the
five-wave panel supports them.

**B6 — Inference on new keeps.** From this amendment, any **new** association keep must report,
computed inside the experiment file (the harness stays fixed): (i) a **bootstrap interval** for the
statistic — resample countries with replacement, ≥1,000 draws, percentile interval; and (ii) the
**Kish effective sample size** of the population weights, `neff = (Σw)² / Σw²`, alongside the nominal
n. A population-weighted correlation on 76 countries whose weight is concentrated in five economies
does not have 76 degrees of freedom, and the ledger should stop implying it does. G6 stays — it
answers a different question (one-country stories) than an interval does.

**B7 — Multiple testing.** The ledger's keep count is now large enough that a false-discovery
accounting is owed. Report a Benjamini–Hochberg-adjusted view over the association ledger before the
next distillation into the paper draft (carried from the harness v2 note #2, now due).

### Frames declared in scope

Previously used: `pan_all`, `pan_dev`, both with `group == "all"`. Now also in scope, through the
existing `Findex.pan_grp` frame:

- `group == "gender"` (men / women), `"income"` (poorest 40% / richest 60%), `"education"`
  (primary or less / secondary or more), `"age_cat"` (15-24 / 25+), `"laborforce"` (in / out),
  `"urbanicity"` (rural / urban) — 117 panel economies, five waves for all but urbanicity.

That is a 13-year within-country inequality panel across six dimensions. Two experiments (E20, E21)
had used it as of this amendment.

## Amendments (2026-08-11, the distillation pass)

Two demotions that had been standing as recommendations were executed, and three rules are added.
All existing gates, thresholds and pre-registration rules stand unchanged.

**Executed status changes.**

- **E7** `keep-window` → **`discard`**. Recommended by E32 (BH `p_boot` 0.068; unweighted +0.541 →
  +0.283; E4 retention 0.44), confirmed by E40's ledger-wide audit.
- **E5b** `keep-window` → **`discard`**. Recommended by E38 (the partial reads −0.654 / +0.591 /
  −0.595 across consecutive windows), confirmed by E40 (`p_boot` 0.331, retention 0.19, and an
  unweighted partial of **+0.106** against a weighted −0.595 — a sign flip on de-weighting).
- **E13** stays `keep-general` but is **flagged**: E40 found it fails the unweighted lens in *both*
  windows (+0.188 here, +0.248 in its E30b replication), so its promotion rests on the population
  weighting twice over.

**B8 — Sign agreement on promotion.** A `keep-window` finding is promoted to `keep-general` only if
**every** tested earlier window agrees in sign and clears the original threshold. One agreeing
window is not enough. *(Proposed by E38, where a promotion rule reading "at least one earlier
window" mechanically passed a partial that reversed between consecutive windows and reversed back;
only the standing E4 magnitude rule stopped it.)*

**B9 — The unweighted twin is mandatory, and disagreement is a status.** Every association keep must
report the unweighted correlation beside the population-weighted one. Where the two lenses give
different verdicts against the 0.30 threshold, the finding is logged **`keep-weighted`** (or
`discard-weighted`) rather than `keep`/`discard`, and the weighting dependence is stated in the
claim itself. *(E40 found the weighting crossing the threshold in both directions — E16
+0.198/+0.555 and E26 +0.294/+0.364 — and E41, run the same day, produced a live case at
+0.039/+0.418 with drop-top-5 at +0.421. At `neff` ≈ 7 the 0.30 bar is a bar on a statistic that
five economies decide.)*

**B10 — `neff` beside every n, and no significance language on nominal n.** Every reported
association carries its Kish `neff` next to the nominal n, and no write-up may attach significance
language to nominal n. Across E40's thirty-three tests spanning every design in the ledger, BH at
q = 0.10 rejects **26 of 33 on nominal n and 1 of 33 on `p_neff`**; median `neff` is **7.2** against
a median nominal n of **71**. *(Carried from E32 and now established ledger-wide.)*

## Amendments (2026-08-13, from the E42/E43 cycle)

**B11 — `keep-unweighted` / `keep-general-unweighted`, the symmetric partner of B9.** B9 created
`keep-weighted` for a finding that keeps under the population-weighted lens and not the unweighted
one. The mirror case is now live: E42 found an association clearing 0.30 in **all four** transitions
unweighted and in three of four weighted. Such a finding is logged **`keep-unweighted`**, or
**`keep-general-unweighted`** where B4's replication requirement is also met, and the lens is named
in the claim text. A status must always name the lens the keep holds under; a bare `keep` now means
both lenses agree.

**B12 — name the economies, do not say "five economies".** The ledger's standing phrase "five
economies decide it" is a *hypothesis about a cell*, not a property of the frame. E42's P3 ran a
leave-one-economy-out on the E16 cell and found **China alone** moves `r_w` from +0.198 to +0.726,
while India — with almost the same population weight — moves it by +0.074. Every future G6 report on
a weighted association must accompany the drop-top-5 figure with the **single largest leave-one-out
effect and the economy's name**. It costs one loop and it replaces a guess with a fact.

**The `neff` critique does not transfer to the unweighted lens, and write-ups must stop implying it
does.** E40's headline result — BH rejects 1 of 33 at `neff` ≈ 7 — is a statement about the
**population-weighted** ledger. An unweighted correlation over 77 economies has `neff` = n = 77,
because there are no weights to concentrate. Two caveats survive and must be carried with the point:
economies are not independent draws (regional clustering is unmodelled anywhere in this repo), and
the unweighted statistic answers a **different question** — it describes the typical *economy*, the
weighted one the typical *person*. Neither is the correct lens. The ledger has been reporting one of
them as if it answered both, and B9/B11 exist to stop that.

**A standing requirement for every pp-gap design.** E43's registered pp-gap secondary showed the
income, education and labour-force gaps widening in ~3 economies out of 4, surviving both G6 and
de-weighting — and its **scale-free log-odds twin showed no systematic widening at all**, with income
turning negative on two of three lenses. This is E21's discard reproduced on five axes. **Any gap
claim must report the log-odds twin beside the pp version, and where they disagree the pp version is
the artifact** — levels rose from a low base everywhere in this window, and a pp gap widens
arithmetically under those conditions.

## Amendment (2026-08-15, from the E44/E45 cycle)

**B13 — the log-odds twin requirement extends from gaps to any pp comparison between groups.** The
2026-08-13 amendment required a scale-free twin beside every *gap* claim. E44 registered a **ratio of
percentage-point changes** (the "reach ratio", disadvantaged Δ / advantaged Δ) in good faith as a
scale-relative statistic and it failed for exactly the arithmetic reason gaps fail: while both groups
are below 50%, equal proportional growth produces **fewer pp** for the lower-starting group. On the
log-odds twin all five dimensions cleared the same bar (0.845–1.107) where three of five failed on pp
(0.576–0.721). **Any between-group comparison of percentage-point changes — a gap, a difference, or a
ratio — must report its log-odds twin, and where the two disagree the pp version is the artifact.**
This is the third instance of the same trap (E21, E43's secondary, E44's P2).

**A clarification owed on `neff`, from E45.** A low Kish `neff` says the **weights are concentrated**;
it does not say the **result is fragile**. E45's `fin31a_31b` cell has `neff` = 7.2 — the ledger's
usual figure — and yet its weighted and unweighted correlations are +0.797 and +0.815, drop-top-5 is
+0.821, and the largest single leave-one-out effect is **Brazil at −0.042**. E42's E16 cell has the
same `neff` and moves +0.198 → +0.726 on dropping China. `neff`, the unweighted twin, G6 and the
named leave-one-out are **four different diagnostics**, and write-ups must stop treating a low `neff`
as though it settled the others.

---

# Amendment (2026-08-15c) — the enforcement pass

Eight changes, adopted after a two-week review of the ledger rather than after a single experiment.
They are **additive**: every gate, threshold and pre-registration rule above stands unchanged. Six
are new rules (B14–B19); two are documentation obligations. `make_index.py` enforces B19 and B14 mechanically (`python3 make_index.py --check` exits non-zero). The review's findings that motivate each
are named, because a rule whose reason is not recorded gets dropped by the next cycle that finds it
inconvenient.

## B14 — a single adjacent-wave Δ→Δ may not be an experiment's PRIMARY

**The rule.** The primary of any country-level association experiment must be **either**

- a **long difference** (a span of two or more transitions), reported with rule B16's wave path, **or**
- an **all-windows design** in which the registered claim must hold in **every** tested transition,
  not a majority.

A single adjacent-window Δ→Δ is a **diagnostic**: it may be reported, it may support a primary, and
it may not by itself produce a `keep`. Existing single-window keeps are grandfathered at their current
status and are **not** promotable without satisfying this rule.

**Why.** E39 measured the autocorrelation of country-level change directly: the Spearman correlation
between an economy's change in one window and its change in the next is **≤ +0.07 in all ten pairs
tested and negative in eight** (formal saving −0.413 / −0.350 / +0.070). Country-level wave-to-wave Δ
is dominated by wave-specific variation. The replication record is the same fact seen from the other
side: partials **0 of 3** (E35), E5b reversing **−0.654 / +0.591 / −0.595** between consecutive
windows (E38), lagged designs **0 of 3** (E37), E43's breadth bars **0/5, 0/5, 1/5** (E44), and E48a
splitting 3/3 weighted against 1/3 unweighted. What survived did so *because* it was tested across
windows — the six bivariate rails (E28/E30) and E42's four-transition account~saving result.

## B15 — register the SIGN, not just the magnitude

Every pre-registration that tests a **family** of items, or any single claim with a directional
reading, must state the **predicted sign** as part of the bar. A result of the right magnitude and the
wrong sign is **not** partial confirmation and may not be counted toward a keep; it is reported
separately and labelled as the opposite pattern.

**Why.** E48's secondary registered the direction. Two of the four pairs returned **larger** than the
keep pair (−0.744 and −0.799 against +0.515) while pointing the **other way** — the digital-aligned
wage modes rise where the cash margin falls. Without the sign in the registration the natural
write-up is "three of four pairs cohere at |r| ≥ 0.30", a sentence that folds two contradictory
patterns into one claim.

## B16 — path before span

Any claim resting on a **long difference** must print the **intermediate wave levels** beside it, and
any **non-monotone** path must be stated in the claim text itself.

**Why.** Both counter-moving margins fall and then rebound — `fin31d` **47.1 → 34.1 → 20.5 → 26.6**
and `fin34c` **15.9 → 11.8 → 8.0 → 15.2**. A 2014→2024 difference reports a fall of ~14 and ~1 points
respectively and erases the reversal completely. B14 pushes the loop toward long differences; B16 is
the cost of that move and is not optional.

## B17 — the micro stream carries a quota

At least **one micro-stream (`U`) experiment every three cycles**, tracked the same way rule B2's
breadth cell is. A cycle that skips it must say so and why.

**Why.** **23 of the ledger's keeps are micro** — the most productive stream per experiment — and it
has not run since **U21 (2026-08-09)**. Meanwhile **154 micro columns in 19 families have zero
mentions**, which is the largest *reachable* untouched surface in the repo now that `con` is blocked
for want of a questionnaire. B2 forces breadth on the country side and nothing forces it here, so the
country side is where every cycle goes.

## B18 — the distillation TRIGGER (a rule, not a recommendation)

When `PAPER_DRAFT_v2.md`'s CORRECTIONS OWED block reaches **five or more items**, or when **ten or
more experiments** have run since the last distillation, **the next cycle is a distillation/rewrite
cycle and registers no new experiments.** The trigger is checked at the same point as rule B1's
coverage run, and the check is recorded in the pre-registration.

**Why.** The 2026-08-10 wrap-up recommended exactly this. Five days and eight experiments later the
draft still carried **six** known-wrong statements and the v3 rewrite had not happened. A
recommendation the loop is free to decline is not a mechanism; this one has a threshold and a
consequence.

**B18 amendment, 2026-08-16 — the trigger reads the CURRENT draft, whatever its version number.**
B18 fired on its first cycle in force (seven items against a threshold of five) and the resulting
rewrite produced `PAPER_DRAFT_v3.md`; `PAPER_DRAFT_v2.md` is marked SUPERSEDED and its corrections
block is closed and frozen. **The trigger is evaluated against the highest-numbered
`PAPER_DRAFT_v*.md` in `05_AutoResearch/`, not against the literal filename `PAPER_DRAFT_v2.md`.**
The experiment-count branch resets at each distillation: the counter runs from the last completed
rewrite (now 2026-08-16, experiment count 73).

**One thing the first firing revealed and the rule should carry.** The two branches measure different
debts. The count branch measures *volume* — how much new evidence the draft has not seen. The
corrections branch measures *known falsity* — how many statements the loop already knows are wrong
and has left standing. On 2026-08-16 the second fired at 7 while the first stood at 7 of 10, i.e. the
draft went stale by being **wrong**, not by being **behind**. A cycle that fires on the corrections
branch alone is still a full rewrite cycle; do not discount it because the experiment count is low.

## B19 — every new `findings.tsv` row carries its structured fields

The ledger schema now begins:

`id · stream · commit · status · design · windows · frame · n · neff · r_w · r_u · parent ·
claim · test · effect · gates · note`

The eight inserted fields are **mandatory on every new row**. Where a field does not apply, write
`na`; where it applies but is genuinely unknown, write `?` — **never leave it blank and never guess**.
Historical rows are backfilled mechanically where the value was recoverable from the prose and left
empty where it was not; an empty cell in a pre-2026-08-15 row means *not recovered*, not *zero*.

**Why.** The five free-text columns had grown to a median `note` of ~400 characters and a maximum of
**1,352**, ~99 KB of prose in a file whose purpose is to be queried. E40's ledger-wide audit had to
recompute all thirty-three statistics from raw frames because they could not be parsed out of the
ledger that recorded them.

## Documentation obligation 1 — `LEDGER_INDEX.md` replaces `RESEARCH_LOG.md` as required reading

`RESEARCH_LOG.md` is **449 KB / ~5,900 lines** and is listed in the run instructions as required
reading at the start of every cycle. It is not readable at that size, and cycles have in practice been
reading its tail and inferring the rest. **`LEDGER_INDEX.md` — one line per experiment, regenerated by
`python3 make_index.py` — is now the required read.** The log stays exactly as it is: the append-only
record, consulted by `grep` for a specific experiment, never front to back.

## Documentation obligation 2 — the four-way module screen is the standard first move

The mandatory mapping pass on an untouched module is followed by the **four-way orientation screen**,
not by E45's redundancy/independence pair:

`restatement` |r| ≥ 0.80 · `aligned` +0.30 ≤ r < 0.80 · `counter-moving` r ≤ −0.30 ·
`independent` |r| < 0.30 — **both lenses must agree**, else `mixed-lens` (B9/B11).

**Why.** E45 logged its own independence definition as mis-specified: written to catch *orthogonal*
items, it could not see a strongly *negative* one and discarded `fin31d_s` at −0.730. The four-way
screen was written as the fix and returned a keep on first use (E47, `fin34c` at −0.552 / −0.486).

## The status vocabulary, in one table

Previously defined across five separate amendment blocks (B4, B8, B9, B11, B13). This table is now
authoritative; where it and an earlier block disagree, this table wins.

| status | meaning | promoted by | demoted by |
|---|---|---|---|
| `keep` | threshold and all gates pass; **both lenses agree** | — (see `keep-window` for Δ claims) | failed replication, or a later audit failing a lens |
| `keep-window` | a kept Δ association on **one** transition (or one long-difference cell) | replication on every tested earlier transition, all agreeing in sign (B4 + B8) → `keep-general` | a failed replication → `discard`, or → stays `keep-window` and is recorded as *failed*, never as *not attempted* |
| `keep-general` | replicated across transitions with sign agreement | — | a later window disagreeing in sign |
| `keep-weighted` | keeps under the **population-weighted** lens only; the claim text must say so (B9) | agreement appearing under both lenses | — |
| `keep-unweighted` | keeps under the **unweighted** lens only (B11) | as above | — |
| `keep-general-unweighted` | B11 + B4: replicated across transitions, unweighted lens (B11) | — | — |
| `keep-exploratory` | the answer was peeked before registration (peek rule, 2026-07-11) | never — re-register on fresh data | — |
| `discard` | threshold or a gate fails on both lenses | — | — |
| `discard-weighted` | the two lenses **disagree** and the finding fails as registered; the lens dependence is part of the result (B9) | — | — |
| `inconclusive` | a registered **diagnostic** whose fixed verdict rule returns neither branch | — | — |

**A bare `keep` means both lenses agree.** Any status that keeps under one lens must name the lens in
the claim text, not only in the status field.

---

# Amendment (2026-08-20) — the second B18 firing, and two rules the ten intervening experiments forced

The B18 trigger fired for the second time, this time on the **count** branch: ten experiments (U22,
E49x, E49, E50, E51x, E51, E52, U23, E53, E54) had run since the 2026-08-16 rewrite, against a
corrections count of one. Output: `PAPER_DRAFT_v4.md`; v3 marked SUPERSEDED with its corrections block
closed and frozen at one item, executed. The two rules below are additive; every gate, threshold and
pre-registration rule above stands unchanged.

**A note on the trigger itself, which its first firing could not show.** B18's own amendment observed
that the two branches measure different debts — *volume* (the count branch) and *known falsity* (the
corrections branch) — and instructed the loop not to discount a corrections firing because the count
was low. The symmetric case has now occurred: this firing had corrections at 1 of 5 and the count at
10 of 10, i.e. the draft was stale by being **behind** rather than **wrong**. It was still a full
rewrite cycle, and it retired a claim the draft had made in its newest section. **Do not discount a
count firing because few corrections are owed.** In practice the count branch found more than the
corrections branch did, because a correction is only ever opened by a cycle that happens to trip over
it — E53 opened v3's one item by accident.

## B20 — hold the denominator fixed, and say what it is

**The rule.** Any claim resting on a wave path, a long difference or a Δ must state whether the
economy set is **balanced across the waves being compared**, and must be computed on a balanced set.
A path or Δ computed over "whoever reports the item in each wave" is **not admissible** as a primary,
and a claim already resting on one must be recomputed before it may be repeated. Where an item's
reporting set changes, report the count and population share of the economies that drop, and name the
largest of them.

**Why.** E53 found, by accident and while testing something else, that the four-item 2021→24 cash
rebound this project had spent three cycles calling its clearest unexplained pattern is **largely
item-level attrition**. Six economies report `fin31d` / `fin34c` / `fin42` / `fin43c` in 2021 and not
in 2024 — Algeria, China, Iran, Mauritius, Russia, Ukraine — and **all six are present in the 2024
wave** (`account_t_d` recorded for each), so this is items dropping out of a file, not economies
dropping out of a survey. China alone holds **25.9%** of the 2021 reporting population on these items
at levels of 4.5 / 1.3 / 6.2 / 1.1, and removing it lifts the 2021 trough by +5.7 / +2.3 / +1.6 /
+2.0pp. On the balanced 71-economy set the 2021→24 changes are **−0.28 / +4.77 / +0.11 / −0.42**:
three of the four items do not rebound at all. The pattern reached `PAPER_DRAFT_v3.md` §8 and the
agenda's item 7.8 before anyone checked the denominator.

**The reason this is a rule and not a caveat.** Reporting sets are **correlated across items within a
module**, so a single large drop-out makes several items appear to move together — which is exactly
the evidence a co-occurrence claim rests on. The failure mode is not "a slightly wrong number"; it is
a manufactured pattern. Note also that headline coverage is no defence: the headline set is reported
by 76–77 economies in every wave and is effectively balanced, which is precisely why every prior
cycle's habits were safe and the first narrow-item path claim was not.

**The audit this rule owes** is agenda item 8.1, now the project's highest-priority open item: no
experiment in the ledger has ever checked whether its wave-to-wave comparison held the economy set
fixed. Until that sweep runs, the size of this risk across the ledger is **unknown**, and the
limitation must be stated as unquantified rather than small.

## B21 — ASCENT DEPTH beside G6, wherever the lenses disagree

**The rule.** On any cell where the weighted and unweighted lenses give different verdicts against the
threshold, report **both** stability depths: the **fragility depth** (fewest greedy removals of large
economies driving `r_w` below the bar, economies named — the G6/B12 direction) and the **ascent
depth** (fewest greedy removals driving `r_u` **above** the bar, economies named). Neither number
alone is stability evidence.

**Why.** G6 and B12 look only at the largest economies, by construction, so the ledger has been able
to say "it survives dropping the giants" and has never been able to say anything about the small ones.
E52 computed the mirror for the first time: on the `fin31d`~`fin34c` cell, **removing Bulgaria alone**
lifts the 2021→24 unweighted r above +0.30, and Ukraine plus Bulgaria does it for 2017→21 — the two
windows that produced E50's lens split — against weighted fragility depths of 5 / 2 / 2 / 3 named
economies on the same cells. **Neither lens is the stable one**; the unweighted lens is merely
unstable in economies nobody names. E52's write-up recommended adopting this as a habit before it
became a rule; one cycle later it is a rule, because §10 of the draft could not state its
stability result honestly without it.

**A related result that closes a defence, and belongs beside this rule.** The natural reply to the
B9/B11/E40 de-weighting critique is that the weighted lens is *correctly* detecting an association
that is genuinely stronger among large economies. E52 produced an unregistered pattern consistent
with that (within-tercile `r_u` rising with population size in 4 of 4 cells, mean top-minus-bottom
+0.253); **E54 registered it fresh on the six E28/E30 rails × three windows and it failed wide** —
mean Δr **+0.047** against a +0.15 bar, positive in **9 of 18**, and, decisively, the registered
random-split null shows that splitting economies by population does **no more than splitting them at
random** (band [−0.115, +0.108], `p_perm` 0.209). **The de-weighting critique stands as written and
this defence of the weighted lens is closed.** Do not re-open it without a design that differs from
E54's in a stated way.

---

# Amendment (2026-08-29) — the third B18 firing, and two rules the nine intervening experiments forced

The B18 trigger fired for the third time, on the **count** branch, and its firing exposed an ambiguity
in the rule's own arithmetic that is fixed below. Nine experiments (E59, U28x, U28, E60x, E60, U29,
E61x, E61, U30) had run since the 2026-08-25 rewrite, against a corrections count of **zero** — the
first draft in the series to retire with an empty corrections block. Output: `PAPER_DRAFT_v6.md`; v5
marked SUPERSEDED with its corrections block closed and frozen at zero items. The rules below are
additive; every gate, threshold and pre-registration rule above stands unchanged.

## B18.1 — the count branch fires at one short of the threshold, and the reason is arithmetic

**The rule.** The B18 count branch fires when the experiment count since the last distillation is
**within one of the threshold** at the cycle gate — i.e. at **nine or more** against a threshold of
ten. Equivalently and more usefully: **a cycle may not register new experiments if doing so would
carry the count past the threshold.**

**Why.** The 2026-08-28 wrap-up recorded "Count branch 9 of 10 … **It fires on the next cycle**" — a
dated pre-commitment that 2026-08-29 would be a rewrite — while the literal text ("ten **or more**",
evaluated at the cycle gate) said 9 of 10 does not fire. Both readings are defensible and they
disagree by one experiment. The disagreement is not a rounding question: under the literal reading a
cycle at 9 registers two or three experiments, ends at 11 or 12, and those experiments are written
into a draft that is already stale — which is precisely the "behind" debt the count branch exists to
measure. A projected firing and an actual one differ only in whether the intervening experiments land
in a stale draft or a fresh one. This is a **tightening**, and it makes the natural forward-looking
sentence a cycle writes in its wrap-up correct rather than merely well-intentioned.

**The precedent this sets, stated so it is not re-litigated.** Where a dated pre-commitment in the
ledger and a literal threshold disagree, and honouring the pre-commitment is the *more* conservative
action, honour the pre-commitment and amend the rule in the same cycle. B18's own rationale is that
"a recommendation the loop is free to decline is not a mechanism"; declining a recorded commitment to
distil on a one-experiment technicality, in order to run more experiments, is the failure mode the
rule was written against.

## B22 — a claim must state which object it measures: within-country position, or cross-economy variation

**The rule.** Every pre-registration must state whether its primary measures **where an item sits
within a country** (a level, a gap, a share of economies in which something holds) or **how economies
differ on it** (a cross-economy correlation, weighted or not). A claim of one kind may not be worded
as the other, and in particular:

- A **cross-sectional** counter-moving classification may be worded "across economies in one year,
  where the anchor is higher this margin is lower". It may **not** be worded "as the anchor advances,
  this margin retreats". That wording requires a Δ design that supports it.
- A near-universal **within-country** regularity may not be offered as evidence for a cross-economy
  association, or vice versa.

**Why.** The ledger now has four demonstrations, in frames sharing no data, that the two objects come
apart completely:

1. **E57 against E59.** `fin22d` is counter-moving with `g20_any` across economies in 2024 at
   **−0.557 / −0.400**, and its Δ→Δ correlations read **+0.130 / −0.295 / +0.355** with the only
   interval excluding zero pointing the *opposite* way; the 2014→2024 long difference is **+0.072**.
2. **E60.** The rural side is ahead on `fin22d` in **83.9%** of economies — as close to universal as
   this data gets — while the per-economy gap correlates **+0.045 / +0.026 / −0.256** with the access,
   usage and welfare gaps. A near-universal level reversal produces no cross-economy association at
   all.
3. **E61.** Two disjoint wage-receiver subpopulations of the same 71 economies agree on a mode's
   four-way **orientation** (4 of 5 modes identical, the fifth differing at a class boundary of 0.009)
   while their **levels** correlate at **+0.148 / +0.256**, the lowest of the five modes.
4. **E48a**, which showed the first half of this on `fin31d` before anyone named it.

The habit this rule replaces is not sloppiness in one write-up: two of the four demonstrations were
produced by an experiment registered to test something else, which is the diagnostic that the
distinction was not being stated in advance.

## Two documentation obligations arising from this cycle

**The coverage frontier is closed, and coverage.py can no longer choose the cycle's breadth cell.**
All four wave transitions and all seven country frames are used; no untouched, interpretable module
remains at either level. `con` (133 country columns, 52 micro) is coverage-reachable and semantically
uninterpretable — the blocker is the missing questionnaire, not missing data, and the word "blocked"
should not be used for it. **Rule B2 continues to bind, but from this cycle it is satisfied by a
THIN cell rather than an empty one, and the pre-registration must name the thinness statistic it used
(columns used / columns in module, or ledger mentions of the frame).** A thin cell is chosen by the
researcher where an empty one was forced by the instrument, so the discipline is weaker from here and
every future cycle should say which thin cell it took and why.

**`fin22a`'s micro/country discrepancy is an open data defect and blocks a line of work.** Micro
`fin22a` sits on the full 102,954-respondent module base yet diverges from its country twin at median
**2.93pp** / max **30.17pp**, while every other full-base item in the module is exact to **0.000pp**.
Until it is explained, **no micro claim on a formal borrowing source is admissible.**

---

# Amendment (2026-09-02) — the fourth B18 firing, and four rules the nine intervening experiments forced

The B18 trigger fired for the fourth time, on the **count** branch, and for the first time under
**B18.1** — nine experiments (E62x, E62, U31, E63x, E63, E64, E65, E66, U32) since the 2026-08-29
rewrite, which reset the counter at experiment count 104. Unlike the third firing, this one needed no
adjudication: B18.1 says nine fires, and the previous cycle's wrap-up said the same thing on the same
day. **The amendment worked.** Corrections stood at **2 of 5**, both discharged in the rewrite. Output:
`PAPER_DRAFT_v7.md`; v6 marked SUPERSEDED with its corrections block closed and frozen at two items,
both discharged. The rules below are additive; every gate, threshold and pre-registration rule above
stands unchanged.

## B23 — an aggregated verdict must print its tested-cell depth beside its pass count

**The rule.** Any design whose verdict aggregates cells (a family screen, an invariance test, a
promotion sweep) must report, **beside every pass count, how many of the passing cells were testable
in more than one window** — and may **not** describe as "all-windows", "invariant" or "replicated" a
cell that had exactly one testable window. A pass count is written `k of N (of which j multi-window)`.
Where the design's own primary is an all-windows one, single-window cells are counted as **untested**,
never as passes.

**Why.** E66's raw headline was **9 of 18 rail × slice cells invariant**. Every one of the nine rested
on a **single** tested window: the declared 30-economy floor removed 2014→17 and 2017→21 from every
mobile-money rail inside the thin `pan_grp` slices, leaving 2021→24 alone. The two rails with genuine
multi-window subgroup coverage — E12 in all three slices, E11 in two — **both failed in both subgroups
of every slice**. So the natural write-up, "half the rails are subpopulation-invariant", is not a
weaker version of the truth; it points the opposite way from the only cells that could answer the
question. E66 caught this only because its registration happened to require per-cell window
bookkeeping. **B23 makes that bookkeeping universal.** This is B14's principle — a single adjacent
window cannot carry a claim — applied to **aggregation** rather than to a single primary.

## B24 — `keep-partial`, and how a legacy promotion is re-read when the standard has changed

**The status the vocabulary was missing.** Add to the status table:

| status | meaning | promoted by | demoted by |
|---|---|---|---|
| `keep-partial` | a Δ association that clears its threshold in **some but not all** tested transitions, with **no tested transition contradicting it in sign at magnitude** (no window at \|r\| ≥ 0.30 on the opposite sign, on either lens) | a later re-audit in which the failing windows clear → `keep-general` | a tested window opposing in sign at magnitude → `keep-window`, the opposing window named |

`keep-partial` sits strictly between `keep-window` (one transition) and `keep-general` (every tested
transition). Its claim text must name **which** windows carry it and **which** did not, and it may
not be described as a regularity without that list.

**Why it is needed now.** Applying the current status table to E66's registered reference row on the
six E28/E30 rails produces a case the table cannot express: five of the six clear +0.30 on both lenses
in **two** of three tested transitions and fail in the third (2014→17 in every case). That is neither
"one transition" nor "every tested transition". Without `keep-partial` a re-audit must either invent a
status while it runs, or force a two-window result into a one-window box — both worse than adding the
box in advance.

**The re-reading rule (this is the operative half).** When a promotion is challenged **because the
standard changed rather than because a new window failed**, the re-audit:

1. **states the standard the promotion was granted under, in the promotion's own words**, and the
   standard now in force, and names the specific rules that differ;
2. **re-runs the cells on the promotion's original economy sets**, not only on a later experiment's
   sets, so that a status change cannot be an artifact of a different sample;
3. **decides each row by the status table alone.** A window that a *later* rule would have failed is a
   demotion; a window the *original* rule already tested and failed is a promotion that should not
   have been granted, and the row is re-stated at the status its own evidence supports;
4. **records the re-reading as a correction to the ledger, not to the world.** No claim about the data
   changes; what changes is which sentence the ledger is entitled to write.

**Why the fourth clause matters.** E28's own verdict recorded 2014→17 as failing all three rails and
argued — with a pre-registered variance check, honestly and on the record — that the window carried
"no usable signal either way" because the dev-panel saving margin *fell* with the smallest Δ dispersion
in the series (SD 4.9pp against 8.4 and 7.2). Under the rules of early August that argument licensed a
promotion. The current table has no such clause: `keep-window` is promoted by "replication on **every**
tested earlier transition", and its own failure mode says a failed replication is "recorded as
*failed*, never as *not attempted*". **A window that was tested and failed cannot be re-described as
uninformative.** The variance argument survives as an *explanation* of the failure and is worth
keeping in the draft; it no longer survives as a *licence*.

## B25 — `neff` on a thin frame must be printed against the frame it was split from

**The rule.** Any experiment in a `pan_grp` subgroup slice (or any other frame produced by splitting a
standing frame) must print the Kish effective n **of the subgroup cell and of the parent frame in the
same window**, side by side. B10's ban on significance language applies with the parent figure in
view, not only the child's.

**Why.** E66's subgroup cells run at nominal n of 30–55 and Kish `neff` of **3.5 to 5.6**, against
`pan_dev`'s customary **7.2**. Splitting an economy's adults into two demographic halves does not split
its population weight evenly, so a weighted subgroup correlation is decided by **even fewer** economies
than the whole-population one it is compared against. A subgroup result printed with only its own
`neff` reads as "a bit thinner"; printed beside its parent it reads as roughly **half the effective
information**, which is what it is. Rule B10 exists to stop nominal n being read as degrees of freedom;
B25 stops a *child* frame borrowing the credibility of its parent.

## B13 extension — the log-odds twin is required wherever the levels sit far from 50%, not only between groups

**The rule.** B13 required the scale-free log-odds twin on any pp comparison **between** groups. It now
applies to **any** pp statistic — including a plain Δ→Δ correlation computed **inside** a single
subgroup — whenever that subgroup's levels sit far from 50%. Where the twin and the pp version
disagree in sign, the pp version is the artifact.

**Why.** The pp trap has now fired **four** times, and the fourth changed shape. E21, E43's secondary
and E44's P2 were all **gap** designs, which is what B13 was written for. E66's fourth instance is a
plain within-subgroup Δ→Δ correlation: E11 among adults with primary education or less, 2021→24, reads
**+0.519 / +0.270** on percentage points and **−0.385 / −0.602** on the log-odds twin — a **sign
reversal**, not a magnitude difference. Nothing in that cell is a between-group comparison; what it has
in common with the other three is a subgroup whose levels sit near the floor, where a fixed pp move is
a large proportional move. That, not the between-group shape, is the trap's actual trigger.

---

# Amendment (2026-09-07) — the fifth B18 firing, and four rules the eight intervening experiments forced

The B18 trigger fired for the fifth time. Eight experiments (E67, E68, U33x, U33, E69, U34x, U34,
U35) had run since the 2026-09-02 rewrite, which reset the counter at experiment count 113, and the
corrections branch stood at **2 of 5**, both items against **§5, the draft's spine**. This is the
first firing since the second in which **both** branches point the same way at once: the draft was
behind *and* wrong. Output: `PAPER_DRAFT_v8.md`; v7 marked SUPERSEDED with its corrections block
closed and frozen at two items, both discharged. The rules below are additive; every gate, threshold
and pre-registration rule above stands unchanged.

## B18.2 — the count branch fires when the cycle's own budget would REACH the threshold, not pass it

**The rule.** At the cycle gate, compute `count + minimum cycle budget`, where the minimum budget is
**two** (the run instructions' floor). **If that sum is greater than or equal to the threshold, the
count branch fires and the cycle registers no new experiments.** Against a threshold of ten this makes
the firing count **eight or more**, superseding B18.1's "nine or more". B18.1's two formulations —
"fires at nine or more" and "may not carry the count *past* the threshold" — disagreed by exactly one
experiment at a count of eight, and this rule states one number instead of two.

**Why.** B18.1 was itself adopted to close a one-experiment gap between a literal threshold and a
dated pre-commitment, and it re-opened the same gap one rung lower. On 2026-09-07 the count stood at
**8**: the threshold formulation said do not fire, the forward-looking formulation permitted exactly
two experiments and forbade three, and the previous cycle's wrap-up had already committed in writing
to firing. Three readings, two answers. **A trigger whose arithmetic needs adjudicating is not a
mechanism**, which is B18's own founding argument turned on B18's own text. B18.2 is the last
tightening this rule should need: it is stated in terms of the cycle budget rather than in terms of a
count, so it cannot drift out of step with the budget again.

**The precedent from B18.1 stands unchanged and was applied on the day this rule was written.** Where
a dated pre-commitment and a literal threshold disagree, and honouring the pre-commitment is the more
conservative action, honour the pre-commitment and amend the rule in the same cycle.

## B26 — a re-audit that changes the STATISTIC may only tighten a status

**The rule.** Where an experiment re-rules cells that have already been ruled, using a statistic
adopted **after** the original ruling was recorded, the re-audit **may write a demotion and may not
write a promotion.** A cell that rules more favourably on the new statistic is **reported** — with
both readings printed side by side — and requires a **fresh registration on a statistic named in
advance** before it can move a status upward. The asymmetry must be declared in the pre-registration,
before the answers are visible.

**Why.** E69 re-ruled the six rails on the log-odds twin, a statistic B13 made mandatory *after* E28
and E30 granted their promotions, and registered this clause before running. It mattered: **two of
the three pp/twin sign disagreements ran in the rails' favour** — E12's 2014→17 cell reads pp
**−0.248 / +0.283** against twin **+0.074 / +0.401**, and E11's reads pp **−0.181 / +0.365** against
twin **+0.149 / +0.514** — while the one that ran against them cost E1 a status. Neither favourable
cell reached the both-lenses bar, so nothing was actually at stake, **which is exactly when a rule of
this kind should be adopted**. Without the clause, a loop that changes rulers is free to keep whichever
reading each cell prefers, and a ledger-wide re-audit becomes a ratchet in the direction of its own
existing claims. The rule is the ledger's side of the same coin as the peek rule: the peek rule governs
looking at the data before registering, B26 governs choosing the ruler after seeing the answer.

## B27 — name the windows the SELECTION touched, including those touched by a promotion rule

**The rule.** Any experiment that contrasts a **selected** family (the ledger's own kept cells, a set
of standing rails, anything chosen for having performed) against a **rule-chosen** one must state, in
the registration, **which windows the selection touched** — and the statement must include windows
touched by a **promotion** rule, not only the window of the original keep. A window the selection
touched licenses no contrast and may only be reported as a measurement of the selection itself.

**Why.** E68's pre-registration described 2014→17 and 2017→21 as "neither of which was a selection
window". That is **wrong for 2017→21**: E28's and E30's promotion rule selected on "at least **one**
earlier window", and the window that delivered was 2017→21 in all six cases — so the ledger family has
**no clean window at all** and E68's SECONDARY 2 licensed nothing. Measured as pure selection, the six
rails step from mean `r_w` **−0.033** in 2014→17 to **+0.635** in 2017→21, a gap of **+0.668**, where
the rule-chosen family's step across the same two windows is **+0.023** — a factor of about
**twenty-nine**. The error was found inside the experiment that made it and corrected in the same
write-up, which is the good case; the rule exists so the next one is caught in registration instead.
Note the general shape: **a promotion rule is a second round of selection**, and it is easy to
overlook precisely because the original keep gets all the attention.

## B28 — every micro gradient claim prints the within-country same-sign share, and a small gap needs it

**The rule.** Every micro-stream gradient claim must print, beside its pooled gap, the **share of
M2-qualifying economies in which the gap points the same way**. Where **|pooled gap| < 5pp**, the claim
may **not** be logged as a keep unless that share exceeds **50%**. A pooled/within sign disagreement is
a **status**, in the way B9/B11 treat a lens disagreement, and must be named in the claim text.

**Why.** U33 found `fin17c`'s education gap at **−2.48pp pooled** and **positive in 77.5% of the 89**
qualifying economies at a median of **+3.45pp** — the pooled and within-country readings of one
statistic with opposite signs. U34 then screened it properly across a rule-chosen family of 60
item × axis cells and bounded the exposure: **0 of 36** cells at |gap| ≥ 5pp disagree with their own
within-country majority, against **7 of 24 (29.2%)** below it, and every one of the seven sits at
**|gap| < 2.5pp** with the 2.5–5pp band clean at 0 of 7. **All six cells corresponding to standing
micro keeps agree**, so no correction was owed — but that is because every one of them cleared the 5pp
group-difference bar, i.e. **the micro stream's keep threshold and the Simpson's-paradox boundary
turn out to be the same number**. Nineteen micro keeps survived a screen nobody had run. B28 converts
that coincidence into a rule so the loop stops relying on it. Note also U34's Secondary 2: the seven
disagreements sit on **two axes only** (education 4, urbanicity 3) and their cross-economy composition
terms differ by a factor of about three (**−0.410 to −0.596** against **−0.127 to −0.251**), so a
write-up may not merge them into one mechanism.

---

# Amendment (2026-09-11) — the sixth B18 firing, and four rules the nine intervening experiments forced

The B18 trigger fired for the sixth time, on the **count** branch alone, and the arithmetic is stated
as four separate numbers because the rule below now requires that: **count 9** (U36x, U36, U37, E70x,
E70, E71, E72x, E72, U38, against the reset at experiment count 121 on 2026-09-07) · **budget 2** ·
**sum 11** · **threshold 10** ⇒ fires. The **corrections** branch stood at **0 of 5**: nothing in the
nine experiments contradicts a statement in `PAPER_DRAFT_v8.md`. This is the third firing of six in
which the draft was **behind without being wrong**, and the cleanest — three of the nine experiments
*strengthen* a v8 statement, one *unblocks* a line of work v8 lists as blocked, and one repairs a
ledger row without moving a ruling. Output: `PAPER_DRAFT_v9.md`; v8 marked SUPERSEDED with its
corrections block closed and frozen at zero. The rules below are additive; every gate, threshold and
pre-registration rule above stands unchanged.

## B18.2 addendum — the worked example, and the four-number wrap-up

**The rule was mis-executed once, and the fix is an example rather than an amendment.** The 2026-09-09
wrap-up wrote `6 + 2 = 8 ≥ 8` and pre-committed the next cycle to a distillation, comparing the **sum**
against B18.2's firing **count** instead of against its **threshold of ten**. B18.1's precedent clause
does not rescue such a case — that clause governs a rule with two formulations that genuinely
disagree, and here the formulations agreed while a wrap-up mis-applied them. Reading it otherwise would
make every miscalculation self-ratifying.

**Worked in both directions:**

- count **6**, budget **2**, sum **8**, threshold **10** → `8 < 10` → **does NOT fire.**
- count **8**, budget **2**, sum **10**, threshold **10** → `10 >= 10` → **FIRES.**

**And a standing requirement.** Every cycle wrap-up and every pre-registration gate check must state
the distillation arithmetic as **four separate numbers — the count, the budget, the sum and the
threshold** — never as a single comparison. A rule whose arithmetic is shown cannot be mis-executed
silently.

## B29 — a within-country share that cannot be computed is NAMED, not passed

**The rule.** Where B28's within-country same-sign share is **not computable** for a cell — no economy,
or too few economies, clears the M2 cell-size gate in both arms of the contrast — the cell must be
**named as B28-unenforceable** and print its **qualifying-economy count**. It may not be reported as
though the rule had been satisfied, and an aggregated verdict over such cells must print the
computable/non-computable split beside its pass count (this is B23's requirement applied to B28's own
reach).

**Why.** B28 was adopted on 2026-09-07 on evidence from U34's screen, where **88–98 economies** clear
M2 in both arms of every cell. U37 then asked whether the rule can be evaluated on the ten standing
micro keeps that sit on **conditional** denominators — where a large part of the micro ledger actually
lives — and the answer is that it cannot on half of them: **compliance 0 of 10 failures (PASS), reach
5 of 10 computable against an 80% bar (FAIL)**. The failures concentrate on the **largest** gradients:
U14's **+35.28pp** wage-stream result — the biggest last-mile number in the paper — rests on **one**
M2-qualifying economy, `pay_utilities` on **8**, and the pension and agricultural streams on **zero**.
This is a fact about the rule's reach, not about the data: the compliance question is answered wherever
it can be asked. **A rule whose enforcement is silently skipped on exactly the cells with the least
within-country evidence is worse than one that names them.** B29 repeals nothing — B28's bar stands
wherever it can be evaluated, and no standing keep fails it there.

## B30 — detect the coding scheme, print the value set, and COMPUTE the drop reason

**The rule, in three clauses.** (1) **Any experiment using a micro column must print that column's
observed value set before using it**, and must derive its 0/1 recoding from the observed values rather
than assuming a scheme. (2) **A drop count must be accompanied by a drop reason computed per cell**,
not inferred from the list of gates that were in force. (3) A harness declaration about a column's
coding is **evidence, not authority**: where the declaration and the observed values disagree, the
observed values govern and the disagreement is logged.

**Why.** `micro_experiment_u34.py` defined "out of the labour force" as `emp_in == 0`. The column is
coded **1/2**. The mask matched **zero** respondents, U34's entire labour-force axis vanished, and the
write-up attributed the twelve missing cells to "M2 or the 10-economy floor" — **both gates real, both
in force, neither fired.** The defect survived a pre-registration, a 1,000-draw bootstrap, a verdict
and a distillation into `PAPER_DRAFT_v8.md`, and was found only because a later experiment inherited
the same axis definition. The repair changed no ruling (72 of 72 cells against 60, H1 0 of 47 against
0 of 36, verdict unchanged at KEEP) — which is the point: **the claim was right and the account of its
own evidence was wrong**, and nothing in the protocol would have caught that.

U38 then showed the column was not unlucky. A detection rule run over every two-valued micro column
finds **`binary12` the majority scheme at 48 of 57 = 84.2%**: a 0/1 assumption is wrong on five sixths
of the file's two-valued items. The same pass found a **control failure in the fixed harness** —
`micro.py` declares ten columns "already coded 0/1 in v02" and **three (`receive_wages`,
`receive_transfers`, `pay_utilities`) are categorical [1,2,3,4,5]**. That instance is **inert**, and
inert for exactly the reason clause (1) exists: the two experiments that could have used those columns
printed their value sets first. `micro.py` is FIXED and cannot be repaired by the loop, so the defect
stands as a live trap and this rule is the mitigation.

## B31 — where the mechanism is CONTINUOUS, register the continuous statistic

**The rule.** Where a hypothesis is about a **continuous** quantity — a shift in a correlation, a
change in a magnitude — the registered **primary** statistic must be that continuous quantity, with a
magnitude bar. A **class-crossing count**, a threshold-passing count, or any other categorisation of
the same effect may be registered only as a **declared derived summary**, and the registration must
state that it is lossy. A categorised primary that fails while the continuous legs pass is a DISCARD
as registered — the continuous readings are then **post-hoc** and earn nothing — so the loss is paid
in evidence, not in wording.

**Why.** E72 registered "does the item's four-way class move down the scale when the screen is run on
the conditional share?" and set the bar at 60% of eligible pairs. The primary came in at **35.9%**
with a 2,000-draw pair bootstrap of **[20.5%, 51.3%]** excluding the bar — not a near miss — while
**both** mechanism legs passed: mean `d_r` **negative on all four readings** (−0.199 / −0.144 / −0.188
/ −0.139) and the closed-form leg at **+0.593** (the fall is larger where the base is more aligned
with the anchor). The arithmetic reason is that the `aligned` band runs 0.30–0.80 and is **0.50 wide**
while the mean fall is **0.199**: **24 of 39 pairs move in the predicted direction at a mean `d_r_w`
of −0.110 and never leave their class.** The noise is two-sided — `fin32_acc` *changes* class on a
`d_r_w` of **−0.024** by straddling 0.80. The continuous readings that would have carried the
hypothesis (**89.7%** of pairs fall at all; **69.2%** fall by ≥ 0.10) are named in the log as the
**hypothesis for a later registration, not as a result of that one.**

## B32 — name the family by the mapping the ledger USES, not by a syntactic rule

**The rule.** A registration that defines its test family by a rule must state the rule **and check
that the rule selects the registration's own subject.** Where the ledger already maintains an explicit
mapping for the relationship under test, the family must be defined by **that mapping**; a syntactic
proxy (identical names, a prefix, a filename pattern) may be used only when no such mapping exists and
must be declared as a proxy.

**Why.** U38's Claim B was registered to decide whether the `fin22a` micro/country identification
defect is isolated or systemic, and defined its family as "every micro column with an identically-named
country-file column". That rule selected **40 columns, every one `con*`, every one behind a question
filter** (per-economy non-null rate 0.01–0.86), whose denominators differ from their
population-denominator country twins **by construction** — while **every headline outcome the ledger
analyses carries a differently-named twin** (`account`→`account_t_d`, `saved`→`save_any_t_d`,
`anydigpayment`→`g20_any`) and was excluded by the very rule meant to find it. **`fin22a` never entered
its own audit.** The registered bar was breached at **100.0% against 20%** and the verdict stands as
run — rewriting a test after seeing its answer is what the peek rule exists to prevent — but the
correct family was available and had been used by two previous experiments: U34's own `COUNTRY_TWIN`
map, 17 columns, on which **11 reproduce the country file at exactly 0.000pp median and maximum** and
`fin22a` is **alone above tolerance, rank 1 of 17**. **A family defined for ease of coding is a family
defined without reference to the hypothesis.**

---

# Amendment (2026-09-16) — the seventh B18 firing, five rules and two clause additions the ten intervening experiments forced

The B18 trigger fired for the seventh time, on the **count** branch, and the arithmetic is stated as
four separate numbers as the B18.2 addendum requires: **count 10** (E73x, E73, U39, E74, U40, E75,
E76, E77x, E77, U41, against the reset at experiment count 130 on 2026-09-11) · **budget 2** ·
**sum 12** · **threshold 10** ⇒ fires. The **corrections** branch stood at **3 of 5** — below its own
threshold and **not empty**, a combination no previous firing produced. Output:
`PAPER_DRAFT_v10.md`; v9 marked SUPERSEDED with its corrections block closed and frozen at three.

**The character of this firing, and it is worth recording as a fact about where this loop's errors
live.** All three corrections are statements v9 made about the ledger's **own method** — who a module
was asked of, what an identification method identifies, and how large an arithmetic effect is — and
**not one is a statement about the Findex panel**. Seven distillations have now produced no data-side
retraction and eighteen method-side ones. The rules below are additive; every gate, threshold and
pre-registration rule above stands unchanged.

## B33 — name the AGGREGATOR, and print a magnitude-sensitive companion beside it

**The rule.** Where a registered primary **aggregates cells**, the registration must state the
aggregator and must print at least one magnitude-sensitive companion beside it — the mean, the
minimum, or the cell-level pass share. **A rank aggregator alone may not carry a keep.**

**Why.** B31 requires the mechanism's own **statistic** and says nothing about which **aggregator** of
that statistic. U40's registered primary is a **median across items**, and a median is a rank
aggregator: it discards magnitude and is insensitive to a minority of failing cells by construction.
The same 14 numbers read median **1.0000** (registered, passes), mean **0.9333**, minimum **0.4066**,
**9 of 14** items above the bar, and **711 of 1,041 item × economy cells = 68.3%** with a cell-level
p10 of **0.7751**. **The primary reads 1.0000 while 330 of 1,041 cells sit below the bar.** U41 then
supplied the second instance in the same fortnight, and it decided a reading rather than merely
illustrating one: Claim B's twelve item gaps read **mean −0.53pp against median +2.02pp** — two
aggregators of one set disagreeing about the **sign** — which is what exposed a nine-positive /
three-negative split behind a headline null. This is B31's own failure mode one rung up. The rule was
adopted voluntarily for three consecutive cycles before being written down, and in the third it did
real work, which is when a rule of this kind should be adopted.

## B34 — an all-cells design must say whether its RULE selects the same members in every cell

**The rule.** An all-cells or all-waves design whose cells are **populated by a rule** must report, in
the registration, whether the rule selects the same members in every cell. Where it does not, the
registration must either **fix the family to the intersection** or **declare in advance that the cells
are not comparable**, and no cross-cell comparison may be read as a repeated measurement of one family
unless one of those two has been done.

**Why.** E75's 3-anchor × 4-wave grid confounds "an earlier wave" with "a much smaller subset of the
`_s` class". Nine of 2017's ten pairs and fourteen of 2021's fifteen survive into 2024, so the earlier
sets are **nested** — but **2024 has 51 pairs of which 37 report in no earlier wave**, and **18 of the
39** aligned pairs carrying SECONDARY 1 at 2024 are `con*` columns that exist only in 2024. Restricted
to the **six** pairs 2017 and 2024 share, 2024 reads **−0.096** and would fail its own bar while the
pairs 2024 **adds** read **−0.296** with 89% passing, and 2017's own reading of those same six is
**+0.048**. The apparent strengthening across waves is a change of **family**, not a change of effect,
and it is the third correction owed against `PAPER_DRAFT_v9.md`. This is **B20's argument one level
up**, applied to the family rather than the denominator. E75 is the first design in the ledger whose
cells were populated by a coverage rule rather than fixed by hand, which is why the rule did not exist
before it was needed.

## B35 — a base recovered by ARITHMETIC is a DENOMINATOR claim until a set test has been run

**The rule.** A conditioning base recovered by aggregate arithmetic — dividing a published level by its
published conditional share — is a **DENOMINATOR** claim. It **may not be worded as a SAMPLE claim**
(*"asked of X"*, *"the respondents are X"*) until a **respondent-level set test** has been run in the
micro file. Where no such test is possible the wording must stay at the denominator, and the
identification must be reported as a **hypothesis about a set**.

**Why.** `level / share` returns whatever the **publisher** divided by, to a fraction of a percentage
point, whether or not that is the set the questionnaire asked. Where the two differ, the arithmetic
returns the former and says nothing about the latter. U39 found `con30`'s asked set **strictly wider**
than `internet`: every internet user is asked (median `|B \ A| / |B|` = 0.0000) but a median **6.3%**
of those asked are not internet users, and the asked-set share exceeds the column by a weighted median
**+3.54pp**, maximum **+22.03pp**. U40 then found the miss running the **other** way on a second module
family — `leak_out` 0.0000 on all 14 items while `leak_in` runs 0.0805–0.0897 on Family A and **0.5934**
on `fin34c`, i.e. the asked set is a strict **subset**. **And the size of the arithmetic match carries
no information about which:** the family E72x matched *worst* (0.287–0.729pp) is the **only** one that
set-identifies exactly, at Jaccard 1.0000 in all 57 economies, while the two matched at *exactly*
0.000pp contain both the best cell in the design and the worst. Respondent-level status of the
ledger's four arithmetic bases, for the record: `1 − fiaccount_t_d` **EXACT**; `fin32` **EXACT on
`fin34a`/`fin34b`, FAILS on `fin34c` at 0.4066**; `fiaccount_t_d` a correct **upper bound**; `internet`
a correct **lower bound**. The method is not repealed — it is the only tool that opened the largest
module in the file, and it is cheap. What is repealed is the wording it licenses.

## B36 — where a registration carries more than one bar, each bar names its own frame

**The rule.** Where a registration carries **more than one bar**, each bar must **name its own frame**,
and where the frames differ the registration must state why the difference is necessary. A verdict
aggregating bars on different frames must print both frames beside the verdict.

**Why.** U41's Claim A carried a magnitude bar on the **53** economies clearing the per-arm gate and a
decomposition bar on all **82** economies that field the block — because a decomposition of the
*pooled* figure cannot drop thin-armed economies without ceasing to decompose it. The difference is
necessary and the registration did not say so; most of the distance between the magnitude bar's
**−26.77pp** and the decomposition's within term of **−17.53pp** is that difference in **set**, not a
difference in finding, and a reader comparing the two numbers without the frames would read a
disagreement that is not there. This is **B20's** argument applied to *bars* rather than to
denominators, and **B25's** (print `neff` against the frame it was split from) applied to *thresholds*.

## B37 — a two-population screen must register an INSTRUMENT-COMPARABILITY leg

**The rule.** A screen comparing **two populations** on what is claimed to be **one instrument** must
register, before the run, a leg testing that the two arms carry comparable instruments — at minimum the
per-respondent selection or response count in each arm, with a stated bar on their ratio. If the leg
fires, the **content** reading of the primary is barred whatever the primary says.

**Why, and it is the first time in this ledger that a falsification leg has fired.** E77's registered
primary — the connectivity lift `con30L/(con30L + con31L) − internet`, a statistic with a principled
zero — **passed at exactly its registered need**: 6 of 8 letters against a requirement of 6, BH
rejecting 6 of 8, every bootstrap clean, G6/E4 retention 0.69–0.98, and leg 1 passing at a 40.71pp
spread. **Leg 2 fired**: the arms carry **4.19 selections per online respondent against 1.63 offline**,
a median ratio of **2.52** against a bar of 2.00, with only **18 of 60 economies (30.0%)** inside it.
**Without the leg the cycle would have logged a keep asserting that connected adults report more
digital risk, on two arms that are not asking the same number of questions.** Note the shape, which is
what makes this a distinct kind of gate: every other gate in the protocol asks whether a **number** is
stable; this one asks whether the primary's **words** are available.

## B30 addendum — detecting the SCHEME and getting the DIRECTION right are two obligations

**The clause.** B30 clause 1 requires the observed value set to be printed and the 0/1 recoding to be
**derived** from it. The recoding has two parts — *which values occur* and *which value is
affirmative* — and the rule now says both explicitly, together with the warning that follows.

**Why.** The diagnostic written to honour B30 in U39 detected each column's observed value set
correctly and then mapped `[0, 1]` to affirmative = **0**, taking the first element rather than the
affirmative one. **The affirmative code is 1 under BOTH schemes**, so an inverted mapping is **silent
on `binary12` and loud on `binary01`** — the file's *minority* scheme (9 of 57 columns) is the only one
that complains. The defect announced itself only because a downstream line printed
`internet_use & 1-internet_use` with a non-empty intersection, which is impossible. **A detector that
gets the scheme right can still get the direction wrong, and the majority scheme will not warn you.**

## B32 addendum — a gate on the UNION of two sets needs a gate on EACH ARM

**The clause.** B32 governs how a family is **named**. It now also governs the **qualifying rule**,
which is a family definition wearing a different hat: a gate written on the **union** of two sets must
be accompanied by a gate on **each arm**.

**Why.** U39's registered qualifying rule (`|A ∪ B| >= 100`) admitted **65 economies that never fielded
the module** — `|A| = 0` exactly, **46.4% of its own denominator** — dragging the median Jaccard from
**0.9363** to 0.7738. A union gate cannot distinguish "the module was fielded and the sets differ" from
"the module was never fielded". **The verdict survived the repair** (0.9363 is still below the 0.95
bar, on 8 of 8 items), which is exactly when this should be written down. U40 then executed the repair
as registered and it mattered: gating each arm (`|A| >= 30` AND `|B| >= 30`), Family A loses **42–50
economies to the A arm and ZERO to the B arm**, Family B loses **83 to A and 28 to B** with all 28 also
failing A. The per-arm drop counts are **not interchangeable**, and a drop count that cannot say which
arm dropped is a B30 clause-2 failure as well as a B32 one.

---

# Amendment (2026-09-19) — the eighth B18 firing, the SECOND on the corrections branch, and three rules the five intervening experiments forced

The B18 trigger fired for the eighth time and for only the **second** time on the **corrections**
branch, at exactly its threshold. Both branches, stated as separate numbers as the B18.2 addendum
requires: **corrections 5 of 5** (agenda items 32.3, 32.4, 32.5, 33.1, 33.5) ⇒ **FIRES**; **count 5**
(E78x, E78, U42, E79, U43, against the reset at experiment count 140 on 2026-09-16) · **budget 2** ·
**sum 7** · **threshold 10** ⇒ does not fire on count. Output: `PAPER_DRAFT_v11.md`; v10 marked
SUPERSEDED with its corrections block closed and frozen at five.

**Two facts about this firing worth recording, because neither has occurred before.** First, it is the
**shortest interval between firings in the series** — five experiments against a median of ten. A
corrections firing measures *known falsity* rather than *volume*, and v10 accumulated five known-wrong
sentences faster than any draft has accumulated ten experiments. Second, **a sixth known-wrong sentence
was found during the rewrite and the gate had not counted it**: v10 §8.11's *"unidentifiable from this
file"*, falsified by U43's exact identification of `{con1 == 1}`. The 2026-09-18 addendum logged that
result as **closing** agenda item 29.8 rather than as **correcting** a draft. See the documentation
obligation below. All five counted corrections, and the sixth, are statements v10 made about the
ledger's **own method**; **not one is a statement about the Findex panel.** Eight distillations have now
produced **zero** data-side retractions and **twenty-three** method-side ones across the nine drafts
superseded so far (per-draft counts **7, 1, 2, 0, 2, 2, 0, 3, 5(+1)**; note that the 2026-08-25
distillation adopted no rules and so is counted in the agenda but not in this amendment series'
numbering). The rules below are
additive; every gate, threshold and pre-registration rule above stands unchanged.

## B38 — a four-way orientation screen runs against at least TWO anchors, and an unshared class is ANCHOR-SPECIFIC

**The rule.** Any four-way orientation screen (`restatement` / `aligned` / `counter-moving` /
`independent`) must be run against **at least two anchors**, declared in the registration. A class that
is not shared across the tested anchors is reported as **anchor-specific** and may not be worded as a
property of the item. Where only one anchor is available, the registration must say so and the resulting
class carries the anchor's name in the claim text.

**Why.** Documentation obligation 2 of the 2026-08-15c amendment made the four-way screen the standard
first move on an untouched module, and twelve of its thirteen passes ran a **single** anchor, `g20_any`,
writing every resulting class as a property of the **item**. E78 ran three anchors at once on 53 items
and its registered agreement secondary failed at **0.170 against a bar of 0.60**: only **9 of 53** items
carry the same class under all three. Pairwise agreement is **0.358** (`g20_any`~`account_t_d`),
**0.377** (`g20_any`~`save_any_t_d`) and **0.472** (`account_t_d`~`save_any_t_d`). **Sixteen of 53 items
change the SIGN of `r_w` across anchors at magnitude, and systematically** — `con2b`–`con2g`, `con3b`,
`con3d`, `con4`, `con5a` and `con7` read negative against the two usage anchors and **positive** against
the access anchor, while `con14`, `con16` and `con21` do the reverse. **It is not a lens artifact**:
`r_w` alone gives the identical 0.170 and `r_u` alone 0.396, so B9/B11 do not explain it. The rule does
**not** retrofit: the ledger's four standing counter-moving margins were each measured against `g20_any`
and remain exactly what they were measured as, and testing them on a second anchor is a registrable
experiment (agenda item 33.8), not a status change.

## B39 — a registration that aggregates over a GRID must name which TERM of the grid it tests

**The rule.** Where a registered primary aggregates over a design that crosses two or more factors, the
registration must state **which term** of the grid it is testing — a main effect on one factor, a main
effect on the other, or the interaction — and must print the variance decomposition beside the verdict
where the grid is balanced enough to support one.

**Why.** E79's design crossed **188 items × 3 anchors** and its registered primary averaged over the
item margin to compare anchors, i.e. it tested the **between-anchors** main effect. The post-hoc
decomposition on the balanced 564-cell grid puts **8.3%** of the variance in `|r_w − r_u|` between
anchors, **38.4%** between items and **53.3%** in the item × anchor interaction. **The primary tested
the smallest term in its own design and averaged away 91.7% of its object**, and nothing in the protocol
required it to notice. The interaction is also where the interesting statement lives: `|d|` correlates
**−0.295** (`account`~`g20`), **−0.147** (`account`~`save`) and **+0.699** (`g20`~`save`) across anchor
pairs, so the two usage anchors agree about which items split the lenses and the access anchor disagrees
with both. This is **B33's** argument (name the aggregator) applied to the **design** rather than to the
statistic, and **B34's** (say whether the rule selects the same members in every cell) applied to the
*factor structure* rather than to membership.

## B37 addendum — the comparability leg's denominator is each arm's OWN asked set

**The clause.** B37 requires a two-population screen to register an instrument-comparability leg. The
leg's per-respondent selection or response count must now be computed on **each arm's own asked set**,
not on a population the arm is presumed to sit on. **Where an arm's asked set is unknown, the leg is
reported as UNAVAILABLE rather than as passing or firing.**

**Why.** B37 was adopted after the ledger's first falsification leg fired, at a ratio of **2.52** against
a bar of 2.00 — and the leg's own statistic turned out to be denominator-dependent in exactly the way the
rest of the containment work is. Inside each arm's own asked set U42 reads **1.5213** (inside the bar in
57 of 75 economies unweighted, 66 of 75 weighted; per-respondent counts **3.826** against **2.589**) and
**the leg does not fire**; recomputed on E77's whole-connectivity-population denominator the same 75
economies reproduce 2.52 at **2.5861**. **The +1.065 difference is entirely denominator**, and it moves
the leg from firing to not firing. The leg was measuring how many people were **in the population**, not
how many questions each arm **asked**.

**What does not change, stated so it is not re-litigated.** **E77 stays `discard` and E77x stays as
run.** B26 forbids a status change driven by a later statistic, and none is sought — because E77's
content reading is barred by something stronger than its leg: its lift statistic assumes `con31` is the
offline arm, and U42 falsifies that premise at respondent level (Jaccard 0.4094, 0 of 75 economies inside
an 0.80 bar). **A falsification leg that stops firing does not rescue a primary whose premise has been
falsified.** B37 is not repealed and its rationale is unaffected.

## Documentation obligation — CLOSING an agenda item a draft has quoted is a CORRECTION against that draft

**The obligation.** When a cycle closes an agenda item whose content the current draft has printed as a
standing claim, the wrap-up must record it in **both** places: as a closure in the agenda addendum and
as an item on the **corrections branch**. The corrections branch counts sentences the draft is no longer
entitled to print, and a closure that falsifies such a sentence is one.

**Why.** The 2026-09-18 addendum recorded item 29.8 ("unidentifiable from this file") as **CLOSED** by
U43's exact identification of `{con1 == 1}`, and did not add it to the corrections branch. But
`PAPER_DRAFT_v10.md` §8.11 had printed that phrase as a result, and promoted it from "unidentified" to
"unidentifiable" as *a stronger and more useful statement*. It was stronger and it was false. The v11
rewrite found it and discharged it as a sixth correction against a gate count of five. **The firing was
already at threshold so nothing turned on it here**, which is the right time to write the rule down.

**And the substantive lesson underneath it, which is larger than the bookkeeping.** v10's negative
identification searched whole **columns** and its best candidate reached median Jaccard 0.8655–0.8721
with 0 of 5 clearing 0.95. U43 searched **1,335 value masks** — column-equals-value predicates — across
185 columns and returned a median per-economy Jaccard of **1.0000** in 75 of 75 economies with both leaks
at 0.0000 and the runner-up at 0.8721. **A negative identification result is only ever a statement about
the space that was searched**, and this project stated one as a property of the file. Any future
"unidentifiable" claim must print the space it searched.

---

# Amendment (2026-09-23) — the ninth B18 firing, on the COUNT branch, and four rules the eight intervening experiments forced

The B18 trigger fired for the ninth time in the amendment series (the tenth distillation, counting the
2026-08-25 cycle), on the **count** branch. Both branches as separate numbers (B18.2 addendum): **count
8** (E80x, E80, U44, E81, U45x, U45, E82, U46, against the reset at experiment count 145 on 2026-09-19) ·
**budget 2** · **sum 10** · **threshold 10** ⇒ **FIRES**; **corrections 2 of 5** (agenda items 36.1 and
37.1) ⇒ does not fire on its own. Output: `PAPER_DRAFT_v12.md`; v11 marked SUPERSEDED with its
corrections block closed and frozen at two. The cycle was run interactively at the user's request, a few
hours ahead of the scheduled slot, under the same procedure a scheduled distillation follows.

**Three facts about this firing worth recording.** First, **the audit found three corrections the gate
had not counted** — the third consecutive rewrite in which the gate undercounted — and all three are
sentences no cycle registers: a count carried from an earlier draft, a claim that something had not been
tested, and a structural description of an instrument. Second, **correction 2 is the first method-side
correction in ten drafts to remove a finding from the abstract**: v11's fifth counter-moving margin
class, which E82 showed to be the `con1` fork's routing rate against the anchor it was written on. It is
method-side by the definition v11 §11.6 uses — no number about the panel changed — and v12 says so
rather than letting the classification reassure. Third, **all eight experiments behind this firing were
on the measurement layer.** Ten distillations: **zero** data-side retractions and **twenty-eight**
method-side (per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3)**). The rules below are additive; every
gate, threshold and pre-registration rule above stands unchanged.

## B40 — an identification search carries its own null, and its margin is measured against a rival column

**The rule.** Any respondent-level set identification (value masks ranked by per-economy Jaccard) must
(i) include `ALL respondents` in its candidate pool — and, where the target may be fielded by economy,
say so and test the economy-fielding indicator — and print the null's score beside the winner's; a winner
that does not beat the null on the searched economies has identified nothing; and (ii) report the
winner's margin over the best candidate drawn from a **different source column**, never over the next row
of the ranking, because a pool that lists both `{c == v}` and `{c != v}` makes the next row the same
predicate written twice wherever `c` has two core values.

**Why.** U46's post-hoc search for what routes `fin46` returned `{con1 != 3}` at median Jaccard 1.0000 —
and `con1 == 3` is 41 respondents in the file, so the "router" was everyone, and `fin46` is in fact fielded
by economy. U43's and U44's pools had included the null; that search did not. And U46's registered
runner-up margin read 0.0000 because `{fin46 != 1}` differs from `{fin46 == 2}` by 134 of 9,826
respondents; the margin over the best different column was 0.83. (Agenda items 37.4, 37.6.)

## B41 — an agreement rate over the four-way screen prints how much of it is agreement in instability

**The rule.** Any agreement statistic over four-way classes — across anchors, subpopulations, waves or
lenses — must print, beside the rate, the share of its agreements in which **both** cells are
`mixed-lens`, and the rate recomputed with `mixed-lens` cells excluded.

**Why.** `mixed-lens` is an absorbing class: two cells that both fail lens agreement count as agreeing
though they share nothing but instability. In E81, **126 of 358** agreements (35.2%; 23.1% of all
triples) were of that kind, and the registered margin — which assumed the with-lens and without-lens rates
were nested — failed at 0.1026 against a bar of 0.20, because dropping the lens requirement gained 69
triples and lost 13. (Agenda item 36.4.)

## B42 — an orientation class on a routed item names its arm and is read beside its partial on the routing rate

**The rule.** Where an item is asked of one arm of an identified routing fork, or of any identified
subpopulation, and is published on the population base, any orientation class on it must (i) name the
arm, and (ii) be reported beside the partial correlation of the item with the anchor given the arm's
routing rate. A class that does not survive the partial is worded as the routing rate's, not the item's.
B38's two-anchor requirement applies to the partial as it does to the raw class.

**Why.** 19 of E78's 20 counter-moving `con` cells sit on the `con1` fork's minority arm (U45x); the
arm's columns are bounded by the routing rate in every economy and track it at mean r +0.764 (U45); and a
registered partial on the rate removed the class from 13 of 13 cells against `g20_any` (E82). v11 printed
the class as a finding for a full draft. (Agenda items 36.1, 36.2, 37.1.)

## B43 — a draft's statements about its own ledger and instruments are generated or cited, never carried

**The rule.** At every rewrite: **(a)** every count of experiments, statuses, results, keeps or
corrections printed in the draft is **recomputed** from `findings.tsv`, the frozen blocks and the draft's
own lists, never carried from the previous draft; **(b)** every statement that something is
**untested** or **unidentified** is checked against `GRID_INDEX.md` and the log, and names the space
searched; **(c)** every statement of **who an instrument is asked of**, or **what a class or statistic is
a property of**, cites the experiment that tested it or is marked *(untested)*. Clause (c) applies in full
to every sentence a rewrite adds or rewrites; its retrofit onto text carried from earlier drafts is a
rewrite-cycle task (v12 §14 item 22).

**Why.** v12's three uncounted corrections are exactly the three clauses: three counts carried from v10
through v11 (correction 5, clause a); "it has not been tested", printed the day after the cells were
committed (correction 4, clause b); and "a routing tree with three identified levels", printed without a
test of depth (correction 3, clause c). The candidate had been recorded since 2026-09-19 as agenda item
34.5 and was not adopted in the cycle that discovered its need. During the v12 rewrite the rule also
caught two slips in the ledger's own prose — E82's "nine independent, four mixed-lens" (the committed cell
file gives ten and three) and E80x's "counter-moving against `g20_any` and against nothing else" (false
for `fin31d_s`, which is counter-moving against `account_t_d` too) — which is clause (b)'s discipline
working on the log in the cycle that adopted it.

**A test of the rule, stated so a later cycle can run it.** If B43 works, the next draft's corrections
block should contain fewer sentences of its three kinds than v11's did (three). If it contains as many,
the rule is decoration, and the next amendment should say so.

---

# Amendment (2026-09-26) — the tenth B18 firing, on the COUNT branch, and three rules the eight intervening experiments forced

The B18 trigger fired for the tenth time in the amendment series (the eleventh distillation, counting
the 2026-08-25 cycle), on the **count** branch, and the previous cycle had pre-committed to it in
writing. Both branches as separate numbers (B18.2 addendum): **count 8** (E83, E84, E85, U47, U48, E86,
E87, E88, against the reset at experiment count 153 on 2026-09-23; E87x and U48x are exploratory and
are not counted) · **budget 2** · **sum 10** · **threshold 10** ⇒ **FIRES**; **corrections 0 of 5** ⇒
does not fire on its own. Output: `PAPER_DRAFT_v13.md`; v12 marked SUPERSEDED with its corrections block
closed and frozen at **zero**.

**Three facts about this firing worth recording.** First, **it is the first firing in the series whose
gate recorded no corrections at all**, and the audit then found three — the fourth consecutive rewrite
in which the gate undercounted and the third in which *every* correction came from the audit. Second,
**the eight experiments produced ONE keep and two `inconclusive` rows**, against three keeps in the
previous eight: the ledger's `inconclusive` count doubled from two to four, and **both new ones are
family rules that emptied their own families before a statistic was computed**. Third, **all eight were
again on the measurement layer**, the second consecutive cycle of eight with no new question about the
Findex panel. Eleven distillations: **zero** data-side retractions and **thirty-one** method-side
(per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3), 0(+3)**). The rules below are additive; every gate,
threshold and pre-registration rule above stands unchanged.

## B44 — a family rule whose detector reads the LEDGER must be pinned to a revision, and print the set difference against the B1 gate

**The rule.** Any experiment whose family is defined by a detector that reads the ledger's own text —
`coverage.py`'s usage detector, a scan of committed artifacts, any "untouched" or "unmentioned" rule —
must **pin that detector to a git revision at or before the cycle's own pre-registration**, and must
**print the set difference between the pinned detector's output and the list the B1 gate recorded**.
A non-empty difference is reported, not silently accepted. `coverage.py` stays FIXED: the pin belongs in
the experiment file.

**Why.** `coverage.py`'s `LEDGER_FILES` includes `RESEARCH_LOG.md`, and a column counts as *used* when
its name appears there with word boundaries. U47's registration — written to open "the untouched micro
columns" — **names all 23 of them**. Run at HEAD minutes later, the detector reported **192 of 192 micro
columns touched (100.0%)** and **0 untouched**, against the **34** the same detector had returned at the
B1 gate forty minutes earlier; the corpus grew **1,816,777 → 1,836,114** characters in between,
**entirely this cycle's own pre-registration**. The family emptied, no rate was correlated with anything
and no class was assigned, so no outcome was seen and the repair was admissible in the same cycle
(E84 → E85 precedent). U48's clause 0 pinned the detector to `94e541d` and returned **0 missing, 0
extra**. **A measuring instrument that reads the record of its own use can be moved by the act of
registering an experiment**, and nothing in the protocol had noticed.

**A consequence for every coverage figure this project prints.** A coverage percentage is a figure *at a
revision*, not a property of the ledger, and must be quoted with one. At this cycle's gate the
instrument reports micro coverage of **100.0%**; at the last clean pin it reports **82.3%**.

## B45 — a freshness or peek-exclusion rule is written at the grain of the CELL, not of the column

**The rule.** A freshness or peek-exclusion clause must be written at the grain of the **cell the
experiment computes**. A committed artifact excludes a candidate only if it computed **that candidate
against the same relation** — the same anchor, the same statistic. Membership in a denominator,
coverage or reporting-set audit is **not** a peek, and a clause that treats it as one must say so and
justify it.

**Why.** E84's registered freshness clause tested *does any committed CSV name this column* where the
peek rule — and `GRID_INDEX.md`'s own header — tests *is the cell you are about to compute already in a
committed CSV*. The two come apart because this ledger holds **ledger-wide audits that name columns
without computing any class on them**: `e55_reporting_set_audit.csv` names **57** columns and
`e71_cells.csv` **130**, and between them nearly every `fin` and `fin24` column in the file. Clause 1
admitted **101** columns, the freshness clause excluded **99**, clause 2 dropped the last 2, and **zero
cells survived** — `inconclusive`, with no statistic computed. Executed at cell grain as E85's clause 3,
the excluders fell from 57 artifacts to **3** and the exclusions from 99 columns to **15**, and the
repaired experiment returned the cycle's only keep. `GRID_INDEX.md` already publishes the discriminator:
an anchor or `r_w` column beside the identifier.

**B44 and B45 are the same lesson from two sides, and the lesson is that this protocol governs CLAIMS
and not FAMILIES.** Two of eight experiments in one cycle computed nothing, for two different and
previously unseen reasons, and in both cases the defect was in the code that decides *what the
experiment is about*. Thirty-odd rules govern what may be claimed; B32 and B34 are the nearest
predecessors and both govern how a family is **named** and **compared**, not whether the rule that
populates it can see what it is meant to see. Neither defect was caught by pre-registration, a
threshold, a bootstrap or a gate, because all of those run *after* a family exists.

## B46 — a registration that states in words what a statistic's SIGN means must print one worked cell

**The rule.** Where a pre-registration defines a statistic by a **formula** and also states **in words**
what its sign means, it must print **one worked cell with made-up numbers** showing that formula
producing the stated sign, before the run. Where the worked cell and the English disagree, the
registration is repaired before the run; where the disagreement is found after, **the verdict honours
the inequality**, not the English.

**Why.** E83 defined `shrink = r_raw − r_partial` — correctly — and in the same paragraph declared *"a
positive shrink is the E82 direction (the class is the denominator's)"*. That is inverted: with a
**negative** raw correlation, a partial that is more negative gives a **positive** shrink. E82's own
`shrink` is `r_partial − r_raw`, the opposite subtraction, and the registration carried E82's **number**
(+0.5293) across to a formula with the opposite convention without recomputing what the sign meant. The
inequality (`≤ 0.00`) and the English disagreed, the data satisfied the English, and the experiment is a
`discard` whose substance — §8's four margins keep their class and strengthen under the partial — sits
in its derived and secondary legs. **The defect dies in four seconds against `raw −0.55, partial −0.79
⇒ shrink +0.24`.** This is **B15 one level down**: B15 makes the loop state a sign, and nothing made it
check that its own formula produces the sign it stated. It was recorded as a candidate on 2026-09-23
(agenda item 39.2) under the item-34.5 precedent and is adopted here.

## Documentation obligation 1 — the cycle shape's slot 1 is amended, because it pointed at nothing

**The change.** The 2026-08-15c cycle shape asks slot 1 for an **untouched-module** pass. `coverage.py`
reports **0 untouched families in either file** and has since 2026-08-29. Slot 1 now reads: *an
untouched-module pass where one exists, otherwise an untouched-**COLUMN** pass on the thinnest module by
used-share, with the thinness statistic printed.* Recorded as a candidate on 2026-09-24 (agenda item
40.7) and adopted here, on the evidence of two cycles that ran it and both of which produced a real
screen: U48x/U48 on the micro `fin` catch-all (24 columns, 21 eligible) and E87x/E87 on the country
`fin` catch-all (59 columns, 34 eligible).

**And the surface that amendment exposes is worth naming in the protocol, not only in the draft.** The
country `fin` catch-all holds **four untouched columns at wave depth 4** — `fin37_39_acc`, `fin37_39a`,
`fin37_39b`, `fin42_acc`, on 77 / 77 / 77 / 71 developing-panel economies across 2014/2017/2021/2024.
Every other untouched cell in the country file fails either the wave-path requirement or the economy
floor, so this is the **last place in the file where a B14-compliant long-difference or all-windows
design can be posed on genuinely fresh columns**. `PAPER_DRAFT_v12.md` §13 item 14 said no such surface
remained; that is v13's correction 2. **A cycle should not spend it on a single-wave screen.**

## Documentation obligation 2 — B43's own test returns "as many", and the test is replaced rather than the rule

**The finding.** B43 was adopted on 2026-09-23 with its falsification condition in the text: *"If B43
works, the next draft's corrections block should contain fewer sentences of its three kinds than v11's
did (three). If it contains as many, the rule is decoration."* v11's block held **three** of these
kinds; v13's holds **three**. **The test returns "as many."**

**The rule is not repealed, and the reason is a distinction the test did not make.** **B43 is a
detector, not a deterrent.** All three of v13's corrections were found *by running B43's clauses as an
audit* — clause (c) found correction 1, clause (b) found corrections 2 and 3 — and all three would
otherwise have been printed again. What B43 has not done, and was never mechanically able to do, is stop
the sentences being written. The corrections count therefore measures **the audit's yield**, not the
draft's quality, and **a falling count would be as consistent with a lazy audit as with a careful
draft**. A test that cannot distinguish those two is uninformative in one direction and should not
decide a rule.

**The replacement test, which is a fact about the GATE rather than about the audit.** *Has the B18
corrections branch ever counted, at the gate, a sentence of B43's three kinds?* In four rewrites it
never has — **all eleven audit-found corrections across v10, v11, v12 and v13 came from the audit and
none from the gate** — and that, not the total, is the number that would move if the loop began catching
these sentences when it writes them. Recorded so the next distillation evaluates the rule on this
criterion and not on the one B43 shipped with.

**A note on adopting a self-test at all, since this is the first rule in the series to carry one.** The
test was written in good faith and it was wrong in a specific, instructive way: it measured an outcome
(*how many corrections appear*) that the rule affects through **two opposite channels** — finding more
of them, and causing fewer of them — and did not separate the channels. **A rule's self-test must name
which channel it measures.** That is the general form of this obligation, and it is offered here rather
than as a numbered rule because the series has exactly one instance.

---

# Amendment (2026-10-01) — the eleventh B18 firing, on the COUNT branch, and two rules plus one addendum the eight intervening experiments forced

The B18 trigger fired for the eleventh time in the amendment series (the twelfth distillation, counting
the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle. Four
numbers (B18.2 addendum): **count 8** (E89, U49, E90, E91, E92, U50, E93, E94, against the reset at
experiment count 163 on 2026-09-26) · **budget 2** · **sum 10** · **threshold 10** ⇒ **FIRES**;
**corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v14.md`; v13 marked SUPERSEDED
with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count 171.**

**Three facts about this firing worth recording.** First, **the eight experiments turned back to the
panel**: six of eight asked a question about financial inclusion in the data, against zero of sixteen
in the previous two intervals, and they returned **three keeps** against one. Item 42.5's worry is
answered by the record, not by a rule. Second, **five of the eight descend from one keep (E89)**, and
B3's cap (E89 → E90 → E91) is what forced the fourth and fifth (E92, E94) onto a fresh chain with a
fresh design rather than a fourth window on the same pair. Third, **B43's replacement self-test ran for
the first time and returned "never"**: the gate counted zero, the audit found two — five rewrites,
thirteen audit-found corrections, none at the gate — and one of the two (the abstract's "every partial
design has failed") was **latent at v13's own gate**, refuted by v13's own design-family table. The
detector has a measured miss. Twelve distillations: **zero** data-side retractions and **thirty-three**
method-side (per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3), 0(+3), 0(+2)**). The rules below are
additive; every gate, threshold and pre-registration rule above stands unchanged.

## B47 — a closed-form correction is printed beside a resampling of the same quantity, or with its assumption named; never alone as evidence

**The rule.** Any closed-form adjustment of a statistic — a range-restriction correction (Thorndike
Case 2 or 3), a disattenuation for unreliability, a design-effect rescaling, or any formula that maps an
observed statistic to what it "would be" under a counterfactual sample — may appear in a verdict or a
draft sentence only (i) beside a registered resampling or simulation of the **same quantity** on the
same data, both figures printed, or (ii) with its assumption named in the same sentence, as a
conditional (*"if the relation is linear and homoscedastic across the range, r would be …"*). It may
never carry an explanatory claim by itself.

**Why.** E92's unbarred SECONDARY 2 applied Thorndike Case 2 to E91's high-income correlations and lifted
them to **+0.434 / +0.501**, into the developing-panel range, which the cycle's own wrap-up described as
*suggestive* of range restriction explaining the gap. E94 registered a range-matched resampling of the
same quantity: **+0.421** in 2014→17 (agreeing with the formula) and **+0.186** in 2017→21 (**0.3 away**),
the window where the formula's linearity assumption was the thing in doubt. The formula is exact under an
assumption the data were being used to test, so it can only restate that assumption.

## B48 — a lens split or a keep described as stable ACROSS windows prints its removal depth WITHIN each window

**The rule.** Any sentence — in a verdict, a wrap-up or a draft — that describes a lens split, a keep or
a class as *stable*, *recurrent* or *persistent* across windows must print, per window, the B21 ascent
and fragility depths and name the deciding economy wherever a depth is 1. A recurrence carried by the
same single economy in every window is reported as **that economy's recurrence**, not the item's.

**Why.** E89's write-up described `fin37_39a` / `fin37_39b` × `g20_any` as a lens split stable across
three transitions. E90 measured it: **4 of 10** recurrent cells close on removing **Mongolia** in every
window (Jaccard of deciding sets **1.000**), **5 of 10** weighted passes fall on one giant, and recurrent
splits are no deeper than single ones (median 2.0 vs 2.5, permutation p 0.815). B21 already required the
depths per cell; nothing required them per window when the claim was *about* windows.

## B45 addendum — a freshness clause names, per excluding artifact, the relation it records

**The addendum.** A registration applying B45 lists, for each artifact it treats as excluding a
candidate, **the relation that artifact records** (anchor, statistic, frame) — not only the artifact's
name. B44's pinned detector prints its set difference against that list.

**Why.** B45 fixed E84's **column**-grain error. U49, the next registration to apply it, wrote the test at
a third grain — the **schema word** in an artifact's header — and over-excluded **26 of 51** candidates;
B44's set difference caught it and also caught **three** exclusions the hand-written list had missed. Two
grain errors in two applications of one rule is the series' threshold for writing the grain into the
registration rather than leaving it to the code. (Recorded as a candidate in the 2026-09-27 wrap-up.)

## Documentation obligation — the item-42.5 worry is answered by the record

Addendum 42.5 recorded that sixteen consecutive experiments had asked nothing about the panel and the
keep rate was falling (three keeps, then one, per eight). The next eight asked six panel questions and
kept three. No rule is adopted: the cycle shape's slot 3 (inference on a standing keep) and B3's cap did
the work, and the honest reading is that **a fresh keep generated its own follow-up agenda** once the
loop had one. The `measurement` family remains the worst base rate in the ledger (50 / 5) and the next
distillation should report whether the panel turn persisted.

# Amendment (2026-10-06) — the twelfth B18 firing, on the COUNT branch, and three rules the eight intervening experiments forced

The B18 trigger fired for the twelfth time in the amendment series (the thirteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (U51, E95, E96, E97, U52, E98, U53, E99, against the reset at
experiment count 171 on 2026-10-01) · **budget 2** · **sum 10** · **threshold 10** ⇒ **FIRES**;
**corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v15.md`; v14 marked SUPERSEDED
with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count 179.**

**Three facts about this firing worth recording.** First, **the interval returned zero keeps** — eight
`discard`s, the first keep-free interval in the series — while the panel turn persisted (six of eight
ask about financial inclusion in the data; five of them on the thin 13-year gap panel). Second, the
eight jointly produced a **ceiling** rather than a finding: the cross-economy ranking of a within-country
gap reproduces itself across adjacent waves at about +0.5 (E96), with 2024 sampling error about a fifth
of the variance on two axes (U52) and sub-100 published cells in 42 / 44 economies (E99). Third,
**B43's replacement self-test returns "never" a sixth time**: the gate counted zero, the audit found two
(v14 §10.5 *"does not exist"*, an absence read off a null on an unmeasured-reliability measure; v14
Appendix A not regenerated). Thirteen distillations: **zero** data-side retractions and
**thirty-five** method-side (per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3), 0(+3), 0(+2), 0(+2)**).
All three rules below were recorded as candidates in the agenda before this distillation (48.1, 49.1,
51.1) and are adopted here, not invented here. The rules are additive; every gate, threshold and
pre-registration rule above stands unchanged.

## B49 — a `level-to-change` design whose level and change share a wave prints its split-baseline twin, and only the split form carries a verdict

**The rule.** Where a registered X is measured in the same wave that Y's change starts from, the
experiment also computes X from a separate (earlier) wave and prints both. The verdict is decided on the
split-baseline form. The naive form is a diagnostic, labelled as such.

**Why.** E95: the 2014 gap against the 2014→2024 change read **−0.632 / −0.669**, **−0.308 / −0.462**,
**−0.625 / −0.643** (three axes, two lenses) — at the bar on two axes. With the baseline from 2011:
**−0.257 / −0.169**, **−0.200 / −0.159**, **+0.067 / −0.058**, 0 of 3. Shared sampling error was worth
up to 0.69 in r. (Agenda 48.1.)

## B50 — a cross-economy correlation on a single-wave gap prints that gap's adjacent-wave r beside it

**The rule.** Any registered or reported cross-economy correlation whose X or Y is a single-wave
within-country gap (any `pan_grp` axis) prints the gap's adjacent-wave cross-economy r on the same
economy set. A null is worded "not detected at the bar on a measure whose adjacent-wave r is ρ", never
"does not exist" or "is unrelated".

**Why.** E96 measured adjacent-wave agreement of the log-odds gaps at +0.44 to +0.62 and 13-year
agreement at +0.18 to +0.53; v14 §10.5 had printed E93's null as *"its cross-economy counterpart does
not exist"*, the audit-found correction 1 of this distillation. (Agenda 49.1.)

## B51 — a `pan_grp`-axis experiment prints its sub-M2 2024 cell count and an M2-floor sensitivity of its primary

**The rule.** Any experiment on a `pan_grp` demographic axis prints, from `e99_cells_listing.csv`, how
many of its economies have a 2024 subgroup cell with fewer than 100 unweighted respondents, names them
where k ≤ 10, and reports its primary statistic with those economies dropped (unbarred). The 2024-only
limit is stated with it.

**Why.** U52 found Ukraine's 2024 "primary or less" account rate published on **7 respondents**; E99
found sub-100 cells in 42 economies (education) and 44 (age), and that the six sub-floor education cells
alone move E96's 13-year persistence by +0.10 against a random-drop null. Every education-gap
experiment since E20 had included the 7-respondent cell. (Agenda 51.1.)

# Amendment (2026-10-11) — the thirteenth B18 firing, on the COUNT branch, and one rule the eight intervening experiments forced

The B18 trigger fired for the thirteenth time in the amendment series (the fourteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E100, E101, E102, U54, U55, E103, E104, U56, against the reset
at experiment count 179 on 2026-10-06; the exploratory pass E104x not counted) · **budget 2** · **sum 10** ·
**threshold 10** ⇒ **FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output:
`PAPER_DRAFT_v16.md`; v15 marked SUPERSEDED with its corrections block closed and frozen at **zero**.
**Counter RESET at experiment count 188.**

**Three facts about this firing worth recording.** First, the interval returned **one keep** (U54), and
it is the paper's first statement about old age; four of eight experiments worked the age frame. Second,
**B43's replacement self-test returns "never" a seventh time**: the gate counted zero, the audit found
three — and two of the three (a carried "seven" against the same draft's "8 of 8"; a carried coverage
figure against the same draft's Appendix A) were **latent in the draft that printed them**. The audit's
practical lesson is to grep the prose for every count the regenerated tables print. Fourteen
distillations: **zero** data-side retractions and **thirty-eight** method-side (per-draft **7, 1, 2, 0, 2,
2, 0, 3, 5(+1), 2(+3), 0(+3), 0(+2), 0(+2), 0(+3)**). Third, the rewrite's audit reconciled two committed
2024 correlations (U53 −0.272 on 55 economies; E100 SEC6 +0.114 on 65) as a set difference of exactly the
ten economies with sub-100 2024 cells (+0.749 among them) — rule B51 working as a reconciliation tool, and
a correction to agenda item 53.1's premise. The rule below was recorded as a candidate before this
distillation (agenda 53.2) and is adopted here, not invented here. It is additive; every gate, threshold
and pre-registration rule above stands unchanged.

## B52 — a B49 split-baseline twin prints the measure's own adjacent-wave r beside its shift D

**The rule.** Wherever rule B49 requires a split-baseline twin, the experiment also prints the
cross-economy adjacent-wave r of the measure X (on the same economy set), beside D = r_split − r_naive.

**Why.** The bias B49 removes is sampling error shared between a level and the change it starts; its size
scales with the measure's noise share. On subgroup log-odds gaps (adjacent-wave r ≈ +0.5) E95's twin moved
r by up to **0.69**; on headline national rates E101's twins moved eight earlier designs by a median
**0.10 / 0.07** and none as predicted on both lenses. Without the reliability beside D, a reader cannot tell
which regime a design is in. (Agenda 53.2.)

---

# Amendment (2026-10-16) — the fourteenth B18 firing, on the COUNT branch, and one rule the eight intervening experiments forced

The B18 trigger fired for the fourteenth time in the amendment series (the fifteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E105, U57, E106, U58, E107, U59, E108, U60, against the reset
at experiment count 188 on 2026-10-11; no exploratory pass ran) · **budget 2** · **sum 10** · **threshold
10** ⇒ **FIRES**; **corrections 1 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v17.md`; v16
marked SUPERSEDED with its corrections block closed and frozen at **one**. **Counter RESET at experiment
count 196.**

**Three facts about this firing worth recording.** First, the interval returned **four keeps** (U57,
U58, E108, U60 on the unweighted lens), the most in six intervals, and three are about gender. Second,
**B43's replacement self-test returns "yes" for the first time**: the gate counted one sentence of B43's
kinds (v16 Result 36's panel-wide reliability ceiling, measured on three axes; clause c), recorded by the
cycle whose experiment (E108) overtook it. The audit still found two more (both clause a: §1's "140 … 85"
and §11's "twenty-two … eleven … thirty-one", each carried since v13 beneath a sentence claiming
recomputation), so the gate undercounted for the eighth consecutive rewrite. The audit's practical lesson
extends v16's: grep the prose not only for counts the tables print but for every sentence that **claims**
to be recomputed, and check the number beside it. Fifteen distillations: **zero** data-side retractions
and **forty-one** method-side (per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3), 0(+3), 0(+2), 0(+2),
0(+3), 1(+2)**). Third, the rule below was recorded as a candidate before this distillation (agenda 60.2)
and is adopted here, not invented here. It is additive; every gate, threshold and pre-registration rule
above stands unchanged.

## B53 — a cross-economy correlation on a micro-derived per-economy statistic prints that statistic's split-half reliability

**The rule.** Any registered or reported cross-economy correlation whose X or Y is a per-economy
statistic computed from the 2024 micro file (a within-economy gap, a decomposition residual, an
absorption share) prints that statistic's split-half reliability on the same economy set: respondents
split at random into halves within each economy, the statistic recomputed on each half, the two halves
correlated across economies, with the Spearman–Brown corrected value beside the raw one. A null is worded
as B50 words it ("not detected at the bar on a measure of reliability ρ").

**Why.** B50 gives country-file gaps an adjacent-wave reliability; a micro-derived statistic has no
adjacent wave, so the same discipline needs a different instrument. U59 printed it unprompted for U58's
gender residual (+0.70, corrected +0.83), which is what let its null be read as a null rather than as
noise, and U60 cited it to disattenuate its positive (+0.46 → +0.50). (Agenda 60.2.)

---

# Amendment (2026-10-21) — the fifteenth B18 firing, on the COUNT branch, and one rule the eight intervening experiments forced

The B18 trigger fired for the fifteenth time in the amendment series (the sixteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E109, U61, E110, U62, E111, U63, E112, U64, against the reset
at experiment count 196 on 2026-10-16; no exploratory pass ran) · **budget 2** · **sum 10** · **threshold
10** ⇒ **FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v18.md`; v17
marked SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment
count 204.**

**Three facts about this firing worth recording.** First, the interval returned **five keeps** (E109,
U62, U63; E111 and E112 unweighted), the most in seven intervals, two with near-bar flags (E112, U63).
Second, **B43's replacement self-test returns "never" again** after v17's single "yes": the gate counted
zero, the audit found one (clause c) — v17's reliability-ceiling sentences named their axes but not their
measure, and E111's own secondaries (an education fund gap with no decay) contradicted v17 §10.6 inside
the cycle that printed them. Sixteen distillations: **zero** data-side retractions and **forty-two**
method-side (per-draft **7, 1, 2, 0, 2, 2, 0, 3, 5(+1), 2(+3), 0(+3), 0(+2), 0(+2), 0(+3), 1(+2),
0(+1)**). The audit's practical lesson: when a registered prediction compares a new measure with the one
a draft's statement was computed on, the verdict greps the draft for that statement. Third, the rule
below was recorded as a candidate before this distillation (agenda 64.1, strengthened by U63) and is
adopted here, not invented here. It is additive; every gate, threshold and pre-registration rule above
stands unchanged.

## B54 — where X and Y come from the same respondents, the verdict is on the cross-half mean over ≥ 10 registered splits

**The rule.** Any registered cross-economy correlation whose X and Y are both computed from the same 2024
micro respondents (or whose X is a published country cell built from those respondents) carries its
verdict on the **cross-half** form — X from one random half of each economy's respondents, Y from the
other, both pairings averaged — **averaged over at least ten registered seeds**. The experiment prints
the per-seed range and the naive full-sample r beside the mean; a bootstrap interval is computed on the
registered first seed and labelled as such (the bootstrap does not resample the split).

**Why.** U62 found the naive form ~0.10 above the cross-half form on both lenses, with the two pairings
of one split differing by ~0.2. U63 was the first case where the registered single split passed the bar
(r_u +0.320) and the ten-split mean did not (+0.286, range +0.22 to +0.33). A verdict on one random draw
is a verdict on the draw. (Agenda 64.1.)

---

# Amendment (2026-10-26) — the sixteenth B18 firing, on the COUNT branch, and four rules the eight intervening experiments forced

The B18 trigger fired for the sixteenth time in the amendment series (the seventeenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E113, U65, E114, U66, E115, U67, E116, U68, against the reset
at experiment count 204 on 2026-10-21; no exploratory pass ran) · **budget 2** · **sum 10** · **threshold
10** ⇒ **FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v19.md`; v18
marked SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment
count 212.**

**Three facts about this firing worth recording.** First, the interval returned **one keep** (E114,
unweighted, near-bar) of eight, and both chains it ran (E114 → E116, U66 → U68) closed mostly on nulls.
Second, **B43's replacement self-test returns "never" a third time running**: the gate counted zero, the
audit found one (clause c) — v18 stated "education is the active term in every non-zero composition
match" of within-economy matches in general, measured on account-ownership deficits only, and U67's own
registered prediction printed a non-zero match on emergency funds that education does not carry.
Seventeen distillations: **zero** data-side retractions and **forty-three** method-side. Third, all four
rules below were recorded as candidates in the agenda before this distillation (68.1, 69.1, 70.1, 71.2)
and are adopted here, not invented here. They are additive; every gate, threshold and pre-registration
rule above stands unchanged.

## B55 — a lagged partial that controls a persistent outcome's earlier level controls TWO earlier waves, or prints that form

**The rule.** Any `level-to-change` or lagged cross-measure design whose primary is a partial r(X_t,
Y_T | Y_s) controlling ONE earlier wave s of the outcome must, where a second earlier wave exists,
either register the two-wave form r(X_t, Y_T | Y_s, Y_s') as primary or print it beside the one-wave
primary with the difference. The reading of a one-wave keep whose two-wave form falls below the bar is
"marker of the outcome's persistent component", not "ordering beyond the outcome's own history".

**Why.** E114's one-wave split partial was +0.33 unweighted; with the 2014 saving gap controlled too,
+0.20. E116's registered comparison: +0.19 → +0.10 (separation 0.086). Where X co-varies with Y's earlier
level (E114 +0.68) and Y's adjacent-wave reliability is ~0.5, one control wave leaves part of Y's stable
component for X to pick up. Two of two informative cases. (Agenda 69.1.)

## B56 — a registered HIT/MISS comparison between two statistics carries a minimum separation

**The rule.** Every registered prediction that compares two statistics states a minimum separation
(default |difference| ≥ 0.05 on the correlation scale). Below it the prediction is reported
**UNINFORMATIVE**, never HIT or MISS, and is not cited as evidence for the item it tests.

**Why.** E115's HIT compared −0.012 with −0.007 — two nulls, ordered by noise. E116, the first
registration carrying the clause, produced the first informative test of B55. (Agenda 70.1.)

## B57 — a design with an economy floor prints its structural set count before registering

**The rule.** A registration that sets an economy floor (abort if n < k) prints, before it is committed,
the structural set count — cell availability only, after B20 and B51 drops, no outcome computed — and
does not register a design whose structural count is below its floor.

**Why.** E113 registered n ≥ 40 on a formal-saving split design whose 2014 cells existed for 39 economies;
it aborted at 37 and spent a B2 slot computing nothing. E114 and E116 printed 69 and 70 before
registering and the runs matched exactly. (Agenda 68.1.)

## B58 — a bar on a covariance share is registered on the unweighted lens, or with a denominator guard

**The rule.** A registered bar on a covariance share cov(X, Y_k) / cov(X, Y) applies to the unweighted
lens only, unless the registration states a minimum |cov(X, Y)| below which the share is reported
undefined. Weighted shares without such a guard are printed, never barred.

**Why.** U68's population-weighted family share was −26.1 on one split (Kish n ≈ 7: the weighted
denominator covariance sat near zero), while the unweighted shares were stable across ten splits.
(Agenda 71.2.)

---

# Amendment (2026-11-01) — the seventeenth B18 firing, on the COUNT branch, and four rules the eight intervening experiments forced

The B18 trigger fired for the seventeenth time in the amendment series (the eighteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E117, U69, E118, E119, E120, U70, E121, U71, against the reset
at experiment count 212; E119 an exploratory audit) · **budget 2** · **sum 10** · **threshold 10** ⇒
**FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v20.md`; v19 marked
SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count
220.**

**Three facts about this firing worth recording.** First, the interval returned **no keep** of eight —
the second empty interval (v15 was the first) — and closed or parked every chain it touched. Second,
**B43's replacement self-test returns "never" a fourth time**: the gate counted zero, the audit found two.
One (clause c) had been flagged by E119's own verdict as an audit candidate and counted at zero because
v19 had withheld one reading; the withholding did not reach the abstract. The other (clause a) was printed
in v19's own regenerated Appendix A (`level-to-change` 12/1) while v19's abstract carried "8 of 8".
Eighteen distillations: **zero** data-side retractions and **forty-five** method-side. **A procedural
note, not a rule:** an item flagged "audit candidate" in a cycle verdict is counted at the next gate as
owed unless the verdict names the exact sentence that already withholds it **everywhere it appears**.
Third, all four rules below were recorded as candidates in the agenda before this distillation (73.2,
74.2, 75.2, 76.2 method notes) and are adopted here, not invented here. They are additive; every gate,
threshold and pre-registration rule above stands unchanged.

## B59 — a rate published on one base and used as a characteristic of another declares its denominator

**The rule.** A registration that uses a published rate as a cross-economy characteristic of a
subpopulation (a barrier rate "among the unbanked", a usage rate "among accountholders") states the base
the published cell divides by, identified against the micro file where possible, and prints the X's
correlation with that base's own size beside the primary. Where the published base is wider than the
subpopulation, the among-subpopulation rate is the registered X and the published cell is a secondary.

**Why.** U69: the country `fin11c` cell reproduces the micro file at 0.000pp on the all-adults base, not
the unbanked base (13.9pp off); as an X it correlates u +0.50 with the outcome where the among-unbanked
rate reads +0.24, and the among-unbanked rate is uncorrelated with the unbanked share (+0.01). (Agenda
73.2.)

## B60 — a multi-wave design on an item prints the item's headline LEVEL path first; a flagged break bars pp comparisons across it

**The rule.** Any design that uses an item in two or more waves prints, before its primary, the item's
headline (group all) median level per wave on the design's set, with the share of economies moving in the
same direction at each step and the same respondents' `account_t_d` step beside it. A step in which ≥ 90%
of economies move the same direction by more than twice the account step is flagged a **level break**: no
percentage-point comparison of the item crosses it, and an ordering that crosses it is worded as an
ordering of two instruments.

**Why.** E119: `fin24aP` rose 46.3% → 87.4% between 2017 and 2021 in 73 of 73 economies, while accounts
rose 45.9 → 54.0; seven experiments (E110–E117) and two drafts used the item across that boundary, and
B16's gap paths never showed it, because a break that moves both groups leaves a gap path looking like a
compression. (Agenda 74.2.)

## B61 — a pooled micro contrast across economies prints its per-economy median and a composition-reweighted twin

**The rule.** A micro registration whose primary or prediction is a contrast pooled across economies
prints beside it the per-economy median contrast (on the M2 set) and a twin re-weighted to the comparison
group's economy × demographic mix, and states in the registration which of the three is primary.

**Why.** U70: pooled +2.31pp, per-economy median −1.08, re-weighted −1.23 — the pooled sign came from
where offline and online adults live. U71, registered on the per-economy form, found a direction that
survived both checks. (Agenda 75.2; B28 and §9.6 of the draft record the earlier form of the reversal.)

## B62 — M3 covers every micro variable a registered statistic uses, prediction legs included, and cites the draft's record

**The rule.** Before registration, every micro variable entering a primary, a secondary with a bar, or a
registered prediction passes M3 against its country twin, or is named as unidentified in the
registration. The registration greps the current draft for the variable's name and cites any documented
divergence.

**Why.** U70 ran M3 on `borrowed` (exact) and registered a prediction on `fin22a`; U71 registered a
primary on `fin22a` and failed M3 at 2.82pp. The draft had recorded `fin22a` as the sole micro column off
its country twin since v9 (§9.5). (Agenda 76.2.)

# Amendment (2026-11-06) — the eighteenth B18 firing, on the COUNT branch, and three rules the eight intervening experiments forced

The B18 trigger fired for the eighteenth time in the amendment series (the nineteenth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E122, U72, E123, U73, E124, U74, E125, U75, against the reset
at experiment count 220; E122 an exploratory audit) · **budget 2** · **sum 10** · **threshold 10** ⇒
**FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v21.md`; v20 marked
SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count
228.**

**Two facts about this firing worth recording.** First, **B43's replacement self-test returns "never" a
fifth time**: the gate counted zero, the audit found one (clause c). U73 answered the §14 item written to
qualify v20's §9.12 and recorded the answer as a finding; nobody grepped the sentences the item had been
opened against. **A procedural note, not a rule:** when an experiment closes a §14 item, its verdict greps
the current draft for the sentences the item qualifies and counts any it contradicts as owed at the next
gate. Nineteen distillations: **zero** data-side retractions and **forty-six** method-side. Second, all
three rules below were recorded as candidates in the agenda before this distillation (the 2026-11-03
addendum's note under 78.1, 80.4, 81.4) and are adopted here, not invented here. They are additive; every
gate, threshold and pre-registration rule above stands unchanged.

## B63 — an audit-candidate sentence names the source experiment's `windows` field

**The rule.** A cycle verdict that flags a draft sentence as an audit candidate (a possible correction)
names, beside the draft line, the `windows` field of the experiment the sentence reports, and states
whether those windows cross the flagged break or change.

**Why.** E122 flagged v20's `fin31d_s` rows as crossing its 2014 → 2017 break; the next gate found every
v20 `fin31d_s` number a 2024 single-wave reading and closed the candidate, and E122's sentence had also
misplaced the rows' section. The windows field decides the question; the draft line does not.

## B64 — an attenuation prediction is registered only when both sides are noisy

**The rule.** A B56 prediction on the gap between a naive and a cross-half correlation (B54) is registered
only when both sides' B53 split-half reliabilities are printed below about 0.9; otherwise it is a
secondary without a HIT/MISS.

**Why.** U74's X had split-half +0.985 and the attenuation was +0.04 (uninformative); U62's and U75's were
about +0.10 to +0.12 with a noisy side. The attenuation scales with the noisier side's reliability.
(Agenda 80.4.)

## B65 — a Y constructed as roughly X times another factor registers its separation test as primary

**The rule.** Where the registered Y is constructed so that it scales with X by arithmetic (a reweighting
absorption ≈ composition gap × gradient; a shift-share piece), the primary is the separation or partial
test (X against the other factor, or X with it partialled), and the bare sign of r(X, Y) is a secondary.

**Why.** U75 registered r(composition gap, absorption) as primary and kept on it (+0.45 / +0.58), a sign
expected by construction; its informative content was the registered prediction (composition +0.45 against
gradient +0.19). (Agenda 81.4.)

# Amendment (2026-11-11) — the nineteenth B18 firing, on the COUNT branch, and one rule the eight intervening experiments forced

The B18 trigger fired for the nineteenth time in the amendment series (the twentieth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E126, U76, E127, U77, E128, U78, E129, E130, against the reset
at experiment count 228; E126, U77, U78 and E130 exploratory audits) · **budget 2** · **sum 10** ·
**threshold 10** ⇒ **FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output:
`PAPER_DRAFT_v22.md`; v21 marked SUPERSEDED with its corrections block closed and frozen at **zero**.
**Counter RESET at experiment count 236.**

**B43's replacement self-test returns "never" a sixth time**: the gate counted zero, the audit found one
(clause c) — v21 read U75's composition-beats-gradient comparison as separation from arithmetic, and U76's
own verdict said the paper should cite the product partial beside it. **A procedural note, not a rule:**
when a verdict's reading departs from its mechanical status (a keep "with a caveat that carries the
reading"), the verdict greps the current draft for every sentence citing the parent's informative content
and counts any the caveat contradicts as owed at the next gate. Twenty distillations: **zero** data-side
retractions and **forty-seven** method-side. The one rule below was recorded as a candidate in the agenda
(83.3) before this distillation and is adopted here, not invented here. It is additive; every gate,
threshold and pre-registration rule above stands unchanged.

## B66 — where Y ≈ X × Z, a B65 separation partial is on the product, and r(X, Z) is printed

**The rule.** A registration under B65 on a Y constructed roughly as X × Z registers its separation
partial on the product X·Z (or on a log-additive form, log Y on log X and log Z), not on Z alone, and
prints r(X, Z) beside it. A linear partial on one factor may be reported only as a secondary.

**Why.** U76 partialled the gradient Z out of r(composition gap, absorption) and kept (+0.38 / +0.46);
with r(dE, Z) +0.15 the linear partial removed almost nothing, and partialled on the product the
remainder was +0.13 / +0.21. A linear partial on one near-orthogonal factor leaves the multiplicative
channel intact. (Agenda 83.3.)

# Amendment (2026-11-16) — the twentieth B18 firing, on the COUNT branch; no rule adopted

The B18 trigger fired for the twentieth time in the amendment series (the twenty-first distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E131, U79, E132, E133, E134, U80, E135, E136, against the reset
at experiment count 236; E131 an exploratory audit) · **budget 2** · **sum 10** · **threshold 10** ⇒
**FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v23.md`; v22 marked
SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count 244.**

**B43's replacement self-test returns "never" a seventh time**: the gate counted zero, the audit found two
(both clause c) — v22's "composition explains least" of the gender gap, overtaken by U79's education share
(0.03 < 0.12), and v22's gender-axis reliability stated of the axis, overtaken by E133 (fin24aP gender
ordering u +0.11, weakest of four axes). Twenty-one distillations: **zero** data-side retractions and
**forty-nine** method-side.

**No rule is adopted.** No candidate rule was recorded in the agenda during the interval (87.x–91.x), and
B18 distillations adopt only pre-recorded candidates. **A procedural note, not a rule** (extending the
2026-11-11 note): when a verdict measures an axis on a new item, or adds a new axis to a design the draft
ranks axes on, the verdict greps the current draft for superlatives about that axis or design ("least",
"most", "best", "the exception", "only") and counts any its number contradicts as owed at the next gate.
Every gate, threshold and pre-registration rule above stands unchanged.

# Amendment (2026-11-21) — the twenty-first B18 firing, on the COUNT branch; no rule adopted

The B18 trigger fired for the twenty-first time in the amendment series (the twenty-second distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E137, U81, E138, U82, E139, E140, E141, U83, against the reset
at experiment count 244; E140 an exploratory audit) · **budget 2** · **sum 10** · **threshold 10** ⇒
**FIRES**; **corrections 1 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v24.md`; v23 marked
SUPERSEDED with its corrections block closed and frozen at **one**. **Counter RESET at experiment count 252.**

**B43's replacement self-test returns "yes" for the first time**: the gate counted one sentence of B43's
kinds (clause c — v23's "the labour-force ordering has persisted on no item measured", overtaken by E138 on
`fin32`, a between-region ordering by E140) and the audit found none beyond it. The 2026-11-16 procedural
note counted it, but at E140 (an audit) rather than at E138 (the experiment whose number contradicted the
sentence): E138's grep was scoped to "the labour-force axis on `fin32`". Twenty-two distillations: **zero**
data-side retractions and **fifty** method-side.

**No rule is adopted.** No candidate rule was recorded in the agenda during the interval (92.x–96.x).
**Procedural note, not a rule** (extending the 2026-11-16 note): the superlative grep is run on the **axis
name alone**, and every universal about the axis ("no item", "every item", "never", "only") is read against
the new number whatever item the sentence names. **One rule candidate is recorded for the next
distillation** (agenda 97.3: grid-level family statements and counts when one design fills a grid).
Every gate, threshold and pre-registration rule above stands unchanged.

---

# Amendment (2026-11-26) — the twenty-second B18 firing, on the COUNT branch; rule B67 adopted

The B18 trigger fired for the twenty-second time in the amendment series (the twenty-third distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E142, E143, E144, U84, E145, U85, E146, U86, against the reset
at experiment count 252; E142–E145 exploratory audits) · **budget 2** · **sum 10** · **threshold 10** ⇒
**FIRES**; **corrections 0 of 5** ⇒ does not fire on its own. Output: `PAPER_DRAFT_v25.md`; v24 marked
SUPERSEDED with its corrections block closed and frozen at **zero**. **Counter RESET at experiment count 260.**

**B43's replacement self-test returns "no"** (after v24's single "yes"): the gate counted zero and the audit
found one sentence of clause (c) — v24's bound "age and education line up with at most about a sixth of any
gender gap measured", overtaken by U84 (absorbed share 0.192). U84's verdict ran the 2026-11-21 procedural
note (a superlative grep) and could not match a bound. Twenty-three distillations: **zero** data-side
retractions and **fifty-one** method-side.

**Procedural note, not a rule** (extending the 2026-11-16 and 2026-11-21 notes): a verdict's draft grep reads
the axis name for **bounds and quantifiers** ("at most", "at least", "about a", "any", "every", "no", "only")
as well as superlatives, and reads each against the new number. A bound written over k cells is a claim
about cell k + 1.

## B67 — a grid counts once (adopted from agenda 97.3, recorded at the 2026-11-21 distillation)

**The rule.** When one design is run verbatim across the cells of a grid — several axes on one item, or
several outcomes on one axis — **(a)** each pre-registration and verdict names the grid and its cell number
("grid U58-gender-DFL, cell 6 of 7"); **(b)** the verdict of each new cell reports the family count (k of K
cells kept so far) and the overlap of the shared economy set; **(c)** a draft's interval keep rate is
reported both per test and **by grid**, the grid counted once beside its stand-alone tests; **(d)** a draft
states a family-level sentence for the grid (what the K cells say together), and any bound or superlative
over the grid's cells is read against every new cell (the procedural note above). B67 is a **reporting**
rule: it changes no keep threshold, gate or status, and it is not applied retroactively to any status
(rule B26) — only to the wording of interval counts.

**Why.** v24's interval returned seven keeps of seven registered tests, the highest rate in the series, and
§13 item 53 had to explain in prose that they were two grids (E132's design on `fin32` × four axes; U58's
design on gender × three outcomes) on overlapping economy sets — not seven independent confirmations. This
interval added cells 6 and 7 of the second grid (U84, U85). Without a counting rule the keep rate rewards
filling a grid whose first cells cleared the bar. The candidate was recorded at the previous distillation
as B18 requires and is adopted at this one.

**A test of the rule, stated so a later cycle can run it.** If B67 works, no later draft's §13 needs a
limitations item explaining that an interval's keeps are a grid; the grid count will already be printed.
Mechanical support (a `grid` field checked by `make_index.py --check`) is recorded as agenda 102.2, not adopted.
Every gate, threshold and pre-registration rule above stands unchanged.

---

# Amendment (2026-12-01) — the twenty-third B18 firing, on the COUNT branch; rule B68 adopted

The B18 trigger fired for the twenty-third time in the amendment series (the twenty-fourth distillation,
counting the 2026-08-25 cycle), on the **count** branch, pre-committed in writing by the previous cycle.
Four numbers (B18.2 addendum): **count 8** (E147, U87, E148, U88, E149, U89, E150, U90, against the reset at
experiment count 260) · **budget 2** · **sum 10** · **threshold 10** ⇒ **FIRES**; **corrections 1 of 5** ⇒ does
not fire on its own. Output: `PAPER_DRAFT_v26.md`; v25 marked SUPERSEDED with its corrections block closed and
frozen at **one**. **Counter RESET at experiment count 268.**

**B43's replacement self-test returns "no"**: the gate counted one (E147's) and the audit found a second —
v25 §9.20's "Women trail men … on every financial-service outcome measured except the one paid by the state",
overtaken by U87 (pensions, +0.63pp, not material: two non-deficits, both institutionally paid). U87's
verdict grepped for "women do not trail" and for bounds on pensions; the missed sentence was a universal with
a property claim in its exception. Twenty-four distillations: **zero** data-side retractions and
**fifty-three** method-side.

**Procedural note, not a rule** (extending the 2026-11-16, 11-21 and 11-26 notes): a verdict's draft grep reads
an **exception clause** ("every … except …", "all but …") as its own claim, and tests the new cell against both
halves — whether it joins the rule, and whether it shares the property the exception names.

**Reporting observation, not a rule:** the interval's verdicts named one B67 grid (gender DFL cells 8–9) but not
two design families that also ran one design verbatim across cells — account-net partial persistence (E136,
E147, E149, E150) and `anydigpayment` decomposition by axis (U81, U89, U90). B67 clause (a) already covers them;
any next cell names the family and its cell number (agenda 107.3).

## B68 — an account-net persistence claim carries its scale (adopted from agenda 105.4, recorded 2026-11-29/30)

**The rule.** When a subgroup gap's cross-wave persistence is partialled on the same axis's access (account)
gap — or on any gap in an outcome the primary outcome requires — **(a)** the registration names, before
computing, a scale label for the percentage-point twin partial (unweighted ≥ +0.20 → "scale-robust", otherwise
"scale-dependent"); **(b)** the verdict prints the pp-twin partial (both lenses) beside the log-odds primary and
the within-wave R² of the outcome gap on the control gap; **(c)** a draft states the label with the claim. Status
is still set by the registered primary, so partials stay comparable across axes. B68 is a **reporting** rule: it
changes no keep threshold, gate or status, and is not applied retroactively to any status (rule B26).

**Why.** Three account-net partials ran within five experiments (E136, E149, E150). Two kept on log-odds and one
lens only and read ≈ 0 on the pp twin (E136 +0.23, E149 +0.06); one held on both lenses and both scales (E150
+0.51). The difference tracks how much the control can absorb: the age account gap lines up with 0.85 of the age
digital-payment gap's within-wave variance, the education account gap with 0.06–0.13 of the education borrowing
gap's. A persistence claim on a small log-odds residual and one on a gap the control barely touches are different
claims; without the label a reader cannot tell them apart. E150 applied the label voluntarily; B68 makes it
mandatory.

**A test of the rule, stated so a later cycle can run it.** If B68 works, no later draft needs a correction or a
limitations item saying that an account-net persistence claim held only on one scale; the label will already be
printed with it. Every gate, threshold and pre-registration rule above stands unchanged.

## 2026-12-06 — the twenty-fourth B18 firing (distillation → `PAPER_DRAFT_v27.md`): no rule adopted; one procedural note extended

**No rule is adopted.** No candidate was recorded during the interval (E151–U94), and B18 distillations adopt only
pre-recorded candidates. **One candidate is recorded now** for the next distillation (agenda 112.3): B68's scale
label on a FAILING primary — E151's pp-twin partial (+0.32) cleared the "scale-robust" line while its log-odds
primary failed, so the label attached to a discard. Candidate wording: the label is printed only for a passing
primary; otherwise the verdict prints "pp twin stronger than the primary" or "both fail".

**Procedural note, not a rule** (extending the 2026-11-16, 11-21, 11-26 and 12-01 notes): when a new cell joins a
class of axes, outcomes or items, a verdict's draft grep reads every **superlative scoped to that class** ("on a
non-income axis", "of the series", "on any axis") against the new number — grepping the class name as well as the
new cell's own name. Source: v26's "the largest within-economy digital-payment gap on a non-income axis" (labour
force, U90) was overtaken by the education axis (U92), whose verdict grepped only "education".
Every gate, threshold and pre-registration rule above stands unchanged.
