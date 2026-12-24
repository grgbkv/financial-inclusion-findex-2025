# The analysis

[`financial-inclusion-findex-2025.ipynb`](financial-inclusion-findex-2025.ipynb) goes from the raw World Bank file to every headline number in this repo. GitHub shows it with its charts, so you can read it without running anything.

To run it yourself:

```bash
pip install -r ../requirements.txt
jupyter notebook financial-inclusion-findex-2025.ipynb
```

## What happens in it

1. Country rows are separated from the World Bank's own totals, and late 2022 interviews are counted with the 2021 survey.
2. I keep the 117 economies that appear in all five surveys. They cover 96.5% of the adults surveyed.
3. Averages are weighted by adult population, the way the World Bank does it.
4. Each main series is plotted next to the World Bank's published figure. Account ownership stays within 1.5 points of it, and the other headline series within about 2.
5. Gaps in the data are handled in the open. Mobile money, for example, is only surveyed where it exists. Averaging just those countries puts the world at 28.5% in 2024, while the official figure is 16.0%. Russia has no 2024 data for payments, saving, borrowing or emergency money; leaving it out of 2021 as well changes those figures by less than a point.
6. Section 7 lists the five mistakes in my thesis, with the wrong number, the corrected one and the cause.

## The five mistakes, briefly

| | My thesis said | Corrected |
|---|---|---|
| Mobile money, world, 2024 | 29.9% | 17.0% |
| Able to raise emergency money, 2021 → 2024 | falling, 57.2% → 52.7% | flat, 54.7% → 54.5% |
| Formal borrowing, 2021 → 2024 | falling, 27.0% → 21.3% | rising slightly, 22.6% → 23.2% |
| Formal saving | a gentle rise, 4.8 points | a jump of 13.7 points between 2021 and 2024 |
| Digital payments, high-income | a drop from 92% to 72% | no usable 2024 figure |

They come down to two habits: averaging rows that should have been filtered out, and letting the list of countries change between surveys. Comparing my numbers with the World Bank's published ones would have caught all five, which is why that check now comes first.

The original thesis notebook isn't in the repo. The charts used elsewhere on GitHub are drawn separately, in [`03_Outputs`](../03_Outputs/).
