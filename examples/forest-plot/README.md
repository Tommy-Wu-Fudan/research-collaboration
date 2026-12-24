# Read the ends of a forest plot

The chart asks how often people answered a survey within 30 days of receiving an email invitation compared with a letter. All counts are synthetic. Each site has two independent groups, one invitation per person and complete follow-up. The chart shows site-specific estimates without pooling.

![Response risk ratios for email versus letter. Site B extends below 0.5, C above 2 and D beyond both limits. Neither group responded at E. The table below gives the full intervals.](forest.svg)

| Site | Email responses / invitations | Letter responses / invitations | Risk ratio (95% CI) | What the plot should show |
| --- | ---: | ---: | --- | --- |
| A | 48/160 | 45/180 | 1.20 (0.85–1.70) | Two end caps |
| B | 28/160 | 53/180 | 0.59 (0.40–0.89) | Left arrow |
| C | 60/150 | 40/160 | 1.60 (1.15–2.23) | Right arrow |
| D | 12/150 | 12/150 | 1.00 (0.46–2.15) | Arrows at both ends |
| E | 0/100 | 0/100 | Not estimable | Show the reason and leave the plotting area empty |

## Rebuild the plot

Run these commands from the repository root with Python 3.10 or later. They use only the standard library. Choose an empty output directory. The script writes `intervals.csv` and `forest.svg` there.

```sh
python examples/forest-plot/plot.py --out-dir proof
python skills/scientific-figure-workflow/scripts/check_intervals.py proof/intervals.csv --effect-scale ratio --displayed-null 1 --axis log --xlim 0.5 2
python skills/scientific-figure-workflow/scripts/check_svg_handoff.py examples/forest-plot/forest.svg proof/forest.svg
python -B -m unittest discover -s tests -p test_forest_plot.py -v
```

The [plotting script](plot.py) reads [counts.csv](counts.csv). Without `--out-dir`, it regenerates the two example outputs beside the script. The [interval table](intervals.csv) retains the limits before two-decimal label formatting. The window check should flag lines 3, 4 and 5 for review and count four estimates and one unavailable result. A passing table check still requires inspection of each flagged row. The SVG comparison checks its linked name and description. The [tests](../../tests/test_forest_plot.py) separately read coordinates, row labels, counts and arrow directions.

## Recalculate a row

At Site A the response proportions are 48/160 = 0.30 and 45/180 = 0.25. Dividing the email proportion by the letter proportion gives 1.20. Reversing the groups would invert the ratio.

For email responses `a` out of `n` and letter responses `b` out of `m`, this example uses an unadjusted risk ratio and a normal approximation on the natural log scale.

```text
RR = (a / n) / (b / m)
SE = sqrt(1/a - 1/n + 1/b - 1/m)
95% limits = exp(log(RR) ± 1.959964 × SE)
```

Both proportions at Site E are zero, so the ratio is undefined. The script reports the reason and leaves the numeric fields blank. It stops for other zero cells. It never adds a continuity correction. The approximation is an illustration for these counts. Sparse data, paired observations, clustering and adjusted models require their own analysis decisions. For a real study, take estimates and intervals from the approved analysis.

## Audit the exported marks

The axis spans 0.5 to 2. A ratio of 1 sits midway because the axis uses logarithmic spacing. In this SVG the ticks at 1 and 2 sit at x = 492 and 624. Read the actual ticks again after a resize or conversion. For a horizontal position `x`, recover the ratio with `2 ** ((x - x1) / (x2 - x1))`, where `x1` and `x2` denote those tick positions.

- At Site B the left tip sits at the tick for 0.5. The printed lower limit remains 0.40. The tip tells the reader which way the interval continues.
- At Site D the point sits at 1 while both limits extend out of view. A fixed range lets us demonstrate two arrows. For a study, try a wider axis first.
- As a boundary test, take a point of 0.75 with limits 0.25 and 2.00. Only the left end exceeds the window. Check the direction of the arrow in the saved file and make sure the line stays out of the label column.

The example uses short site codes and a fixed layout. Review different labels, fonts and column widths at the intended size. The measurements above apply to this figure. The [version notes](../../CHANGELOG.md) document how the same boundary case rendered in two R packages.
