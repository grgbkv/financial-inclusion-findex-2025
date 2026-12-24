# The AI agent's experiments

From July to December 2026, an AI agent (Claude) ran experiments on the Findex data on a daily schedule. I chose the topic and the data, set the rules, changed them along the way and reviewed the results. The agent proposed the experiments, wrote and ran the code, kept the log and drafted the paper.

It's finished. The final count is 282 experiments: 108 passed, 132 failed, 6 were inconclusive and 36 were exploratory, meaning they could not count as findings.

## Where to start

| If you want | Open |
|---|---|
| one line per experiment | [`LEDGER_INDEX.md`](LEDGER_INDEX.md), or [`findings.tsv`](findings.tsv) as data |
| the paper | [`PAPER_DRAFT_v27.pdf`](PAPER_DRAFT_v27.pdf) or [Markdown](PAPER_DRAFT_v27.md) |
| the rules | [`program_findex.md`](program_findex.md) |
| the full story of one experiment | search its ID, for example `E27`, in [`RESEARCH_LOG.md`](RESEARCH_LOG.md) |

A warning about the paper: it runs to 173 pages and reads more like a lab notebook than an article. The abstract is the useful part.

## The rules

1. Write down the question, the test and the pass mark before looking at the answer, and commit them to git before running anything.
2. All data goes through two files, `harness.py` for countries and `micro.py` for individual answers. The agent couldn't edit them during a run, so it couldn't skip the checks built into them.
3. A result is kept only if it passes its own mark and those checks. One of them removes the largest countries to see whether the result survives.
4. Failures are logged as carefully as successes.
5. Nothing here is a claim about cause and effect.

New rules were added whenever something went wrong, each with a note on what had happened. By the end there were 68, which was too many. The next version has 16.

## What it found

**Most of the jump in saving was new saving.** Formal saving in developing economies rose 13.7 points between 2021 and 2024, and total saving rose 10.6. If people had only moved money from informal savings into accounts, total saving would have stayed flat.

**Accounts go with using the system more than with coping with a shock.** Better-educated and richer adults make more digital payments. Taking account ownership into consideration explains more than half of those gaps (57% and 60%). For the same gaps in being able to raise emergency money, it explains 9% and 4%.

## What I learned from it

**Test everything twice.** In August the agent had six patterns it treated as general. Under a stricter standard, one held up in full, three held up partly and two depended on a single period. In another group of experiments, which tried to predict change from starting levels, only 1 of 14 passed.

<picture><source media="(prefers-color-scheme: dark)" srcset="../03_Outputs/figures/dark/ledger_designs.png"><img alt="Experiments kept, by type of design" src="../03_Outputs/figures/ledger_designs.png"></picture>

**Big countries can drown out everyone else.** When a comparison across about 70 economies is weighted by population, India and China count for so much that it carries roughly as much information as seven equal countries would. In one check of 33 results, 26 looked solid if you counted every country and 1 did if you used that more honest number. So each result is reported both ways, weighted and unweighted.

<picture><source media="(prefers-color-scheme: dark)" srcset="../03_Outputs/figures/dark/ledger_neff.png"><img alt="Number of economies compared with the effective number after weighting" src="../03_Outputs/figures/ledger_neff.png"></picture>

**Check who stopped answering.** Six economies took part in 2024 but have no data for some questions they had answered in 2021. That alone moves 29% of the 2021–2024 changes the agent checked by two points or more, and it reversed the latest trend in two results that had already passed.

## Why I stopped it

It could show that two things move together, never that one causes the other. A second version has been running since December. It works with dated events, such as changes in credit laws or the age at which pensions start, and it has to say what each causal claim depends on. I'll add it here when the results have held up.

## Files

```
experiments/        one script per experiment
runs/               the output of each run
archive/            earlier drafts of the paper
harness.py          country data and checks (fixed)
micro.py            individual answers and checks (fixed)
make_index.py       builds LEDGER_INDEX.md from findings.tsv
RESEARCH_AGENDA.md  what the agent planned to do next, and why
```

The scripts were written for a flatter folder layout, before I sorted them into `experiments/` and `runs/`, so their paths need adjusting to run again.

The individual survey answers aren't included, because their licence doesn't allow it. You can get them from the [World Bank Microdata Library](https://microdata.worldbank.org/catalog/7860). Everything here is totals and averages.
