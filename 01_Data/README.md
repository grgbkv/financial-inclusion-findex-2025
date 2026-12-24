# Data

`GlobalFindexDatabase2025.csv` is the World Bank's country file for the Global Findex 2025. It's 15 MB and included here, so everything runs from a fresh clone.

| | |
|---|---|
| Rows | one per economy, survey year and group of people (all adults, women, the poorest 40%, and so on) |
| Surveys | 2011, 2014, 2017, 2021, 2024 |
| Economies | 162 in total, 117 of them in all five surveys |
| Indicators | 429 columns |

## Three things to know before using it

**The World Bank's own totals sit in the same table as the countries.** If you average the column without filtering, you mix world and regional totals into your country average. Country rows are the ones where `regionwb24_hi` is filled in. I separate the totals first and use them later to check my results.

**So do the group rows.** Each country has a row for all adults plus rows for men, women, age groups and more. Keep one group at a time. My thesis didn't, and that was behind two of its mistakes.

**The 2021 survey ran late in 16 economies.** Their rows say 2022. Every script here counts them as 2021, as the World Bank does. If you don't, one survey splits into two and you get a trend that isn't there.

## Please don't move the file

The notebook, the paper, the charts and the experiment code in `05_AutoResearch` all look for it at this exact path.

## What isn't here

The agent in [`05_AutoResearch`](../05_AutoResearch/) also used the individual survey answers from 2024 (144,090 people in 140 economies). They're licensed for research and can't be redistributed, so they have never been in this repo. You can get them from the [World Bank Microdata Library](https://microdata.worldbank.org/catalog/7860).

## Source

Klapper, L., Singer, D., Starita, L., & Norris, A. (2025). *The Global Findex Database 2025: Connectivity and Financial Inclusion in the Digital Economy.* World Bank.
