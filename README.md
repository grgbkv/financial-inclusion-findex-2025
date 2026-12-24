# Financial inclusion, 2011–2024

I wrote my bachelor's thesis on financial inclusion, then rebuilt the analysis from scratch and found five mistakes in it. Two of them got the direction of a trend wrong: the thesis showed borrowing falling when it was rising, and people's ability to handle an emergency getting worse when it was flat. This repo is the rebuilt version, and what came after.

The data is the World Bank's Global Findex 2025. Every few years since 2011, it has asked adults around the world whether they have an account, how they pay, save and borrow, and whether they could find money in an emergency.

<picture><source media="(prefers-color-scheme: dark)" srcset="03_Outputs/figures/dark/fig2_regional_account.png"><img alt="Account ownership by region, 2011–2024" src="03_Outputs/figures/fig2_regional_account.png"></picture>

## What I found

In 2011, 51% of the world's adults had an account. By 2024 it was 79%. South Asia went from 33% to 78%, and Sub-Saharan Africa from 24% to 60%.

In developing economies, people also began to use accounts for more. Digital payments grew from 35% of adults in 2014 to 61% in 2024. Formal saving stayed between 18% and 24% for ten years, then jumped to 38% in the latest survey.

<picture><source media="(prefers-color-scheme: dark)" srcset="03_Outputs/figures/dark/fig6_saving_borrowing.png"><img alt="Formal saving and borrowing in developing economies" src="03_Outputs/figures/fig6_saving_borrowing.png"></picture>

The number that hasn't moved is emergency money. About 55% of adults in developing economies could raise it in 2021, and about 55% could in 2024. (The World Bank's own estimate is up two points, to 56%.)

The gap between men and women in account ownership has more than halved, from 8.8 points to 4.0. The gap between richer and poorer adults is wider, at 10.5 points, and it has grown since 2021.

## How I checked it

- I follow the same 117 economies through all five surveys, so trends aren't driven by a changing list of countries.
- The dataset includes the World Bank's own totals, and I plot them next to mine. For account ownership we never differ by more than 1.5 points.
- Where data is missing, the line stops. Only 5 of the 40 high-income economies I follow have digital-payment data for 2024. My thesis plotted those five as if they were the whole group, and it looked like a collapse.

The [paper](04_Paper/) explains the four ways this dataset makes it easy to get a trend wrong, using my own thesis as the example.

## Then I handed the data to an AI agent

From July to December 2026, an AI agent (Claude) worked on this dataset on a daily schedule. I chose the topic and the data, set the rules, changed them along the way and reviewed the results. The agent wrote the code, ran the experiments and drafted a second paper.

The main rule was to write down the test and the pass mark before seeing the answer, and to log the result either way. Out of 282 experiments, 108 passed and 132 failed. The rest were exploratory or inconclusive.

<picture><source media="(prefers-color-scheme: dark)" srcset="03_Outputs/figures/dark/ledger_outcomes.png"><img alt="282 experiments: 108 kept, 132 discarded, 6 inconclusive, 36 exploratory" src="03_Outputs/figures/ledger_outcomes.png"></picture>

It taught me to distrust a result that has only worked once. In August the agent had six patterns it considered general. When it retested them under a stricter standard, one held up in full.

It could also only find patterns, never causes, so I closed it in December. A second version is running now and asks causal questions, such as whether the gap between men and women closes after a country changes its credit laws. I'll add it here once the results have held up.

## Where things are

| Folder | What's inside |
|---|---|
| [`02_Notebooks`](02_Notebooks/) | The full analysis in one notebook, including the five thesis mistakes (section 7) |
| [`04_Paper`](04_Paper/) | *Access Without Depth*, the finished paper ([PDF](04_Paper/findex_2025_working_paper.pdf)) |
| [`05_AutoResearch`](05_AutoResearch/) | The AI agent's rules, experiments, log and paper |
| [`03_Outputs`](03_Outputs/) | All 13 charts and the code that draws them |
| [`01_Data`](01_Data/) | The World Bank country file, and what to know before using it |

To run the analysis:

```bash
pip install -r requirements.txt
jupyter notebook 02_Notebooks/financial-inclusion-findex-2025.ipynb
```

## Source

Klapper, L., Singer, D., Starita, L., & Norris, A. (2025). *The Global Findex Database 2025: Connectivity and Financial Inclusion in the Digital Economy.* World Bank. [worldbank.org/globalfindex](https://www.worldbank.org/en/publication/globalfindex)

The individual survey answers are licensed for research and can't be shared, so they aren't in this repo.
