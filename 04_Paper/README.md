# Access Without Depth

*Financial Inclusion 2011–2024 and Aggregation Pitfalls in the Global Findex Database 2025*

[Read the PDF](findex_2025_working_paper.pdf) or the [Word version](findex_2025_working_paper.docx).

I corrected two claims in December 2026, and the Word version has them. The PDF is still the July version. It says the jump in saving came mostly through mobile money, when most of it was at banks, and it says each mistake below shifts a number by only one or two points, when two of them do more than that.

The paper covers ten years of trends, then shows four ways to get those trends wrong with this dataset. I know them well because my thesis fell into all four.

| The mistake | Example | Size on its own |
|---|---|---|
| Averaging rows for men, women and other groups together with the country rows | emergency money | about 1.5 points |
| Letting the list of countries change between surveys | borrowing | about 1 point |
| Using a narrow version of an indicator in place of the main one | saving, 2024 | 4.3 points too low |
| Averaging only the countries where a question was asked | mobile money, 2024 | 28.5% where the official figure is 16.0% |

Some of these are small enough to pass for noise. Combined, they can reverse a trend. The paper rebuilds two of my thesis results step by step to show it: flat resilience turns into a decline, and rising borrowing turns into a fall.

## Rebuilding it

```bash
cd 04_Paper
python3 make_paper_assets.py   # numbers and charts
python3 build_paper.py         # the Word file
```

Most numbers in the text are read from `paper_stats.json`, so they update when the analysis does. The PDF is exported from Word by hand.

## The other paper

There is a second paper in [`05_AutoResearch`](../05_AutoResearch/), drafted by an AI agent from its own experiments. It uses the same data to ask a different question: what the jump in saving between 2021 and 2024 was made of.
