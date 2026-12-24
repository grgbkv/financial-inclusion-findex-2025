# Charts

All 13 charts are drawn by two scripts, each in a light and a dark version. GitHub shows whichever matches your theme.

```bash
python3 03_Outputs/build_figures.py         # 10 charts from the analysis
python3 03_Outputs/build_ledger_figures.py  # 3 charts about the AI agent's experiments
```

| File | What it does |
|---|---|
| `build_figures.py` | draws the analysis charts from `01_Data` |
| `build_ledger_figures.py` | draws the experiment charts from `05_AutoResearch/findings.tsv` |
| `style/findex_style.py` | shared colours, fonts and chart parts |
| `style/validate_palette.py` | checks that a set of colours is readable |
| `figures/`, `figures/dark/` | the finished images |

## How to read them

Hollow diamonds are the World Bank's own published figures, drawn on top of mine so you can see how closely they agree. The dashed grey line is high-income economies, shown as a reference for the other regions.

## Why only three colours

I tested the palette for contrast and for colour blindness before using it:

```bash
python3 03_Outputs/style/validate_palette.py "#2a78d6,#eb6834,#1baf7a" --mode dark --pairs all
```

Two palettes that looked fine to me failed. With four colours, the blue and violet were too close to tell apart on a dark background, and every replacement for the fourth colour failed in one theme or the other. Drawing the World Bank figures in red next to orange failed too. That's how I ended up with three colours, a grey dashed line and diamonds. The green is a little pale on white, so green lines always have a label next to them.

## The paper's charts look different

The charts in `04_Paper/figures_print/` use an older style. The paper's PDF was exported from Word, and I left its charts alone so that the folder matches the PDF.
