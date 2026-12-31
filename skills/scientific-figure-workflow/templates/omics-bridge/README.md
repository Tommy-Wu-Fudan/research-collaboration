# Omics Bridge

**Which signals in a discovery matrix have a matching estimate in an independent cohort?** Read along one row. The frame marks the prespecified trait. For the synthetic transporter D, the discovery coefficient for liver fat is −0.28 and the replication coefficient is −0.23 (95% CI −0.30 to −0.16). For bile acid B, the replication cohort did not measure the feature. An empty forest track keeps its place.

![Synthetic profiles of 14 features across six traits, with one shared feature column and 13 replication estimates. Signed tiles distinguish opposite effects in grayscale.](preview.svg)

## Draw the example

From this template directory, use Python 3.10 or later. All four CSVs travel with the installed skill. The script uses only the standard library. Choose a fresh output name in an existing directory.

```sh
python draw.py --out bridge.svg
python draw.py --layout labels-first --numbers --out lookup.svg
```

Both commands use the same data and scale. In the first layout the feature name sits between the highlighted trait and the interval. Other cells show direction with a sign, while color carries magnitude. In the second, start at the feature name and read all six numbers. Use it for detailed lookup. At the same width the second layout has more competing text, but the matrix gives exact two-decimal readings for every estimate.

## Bring approved summaries

This template supports **one continuous effect scale**, expressed as outcome standard deviations per one standard deviation higher feature. Use the same outcome definition, coding direction, comparable standardization and a documented analysis population. Replication requires a separate cohort and one matching trait. Check those conditions against the approved analysis before attaching that label.

Use one known analysis N per cohort for every fitted model, one independent observation per participant and pointwise 95% intervals. For varying sample sizes, clustered observations, a discovery-only study, simultaneous intervals, mixed OR/HR/beta scales or different effect units, adapt the layout and its labels first. Never fill these fields with recruitment totals. Keep the model and multiplicity record in the accompanying methods. This plot does not fit models, test replication or declare significance.

Copy the input structure into your own folder. Supply UTF-8 CSVs with these exact headers and field order. Preserve the approved precision. The example uses invented labels and coefficients to test the display, with no underlying participant data.

| Table | Fields | Meaning |
| --- | --- | --- |
| [features.csv](demo/features.csv) | `id,label,layer` | Unique feature ID, unique display name and omics layer. Rows set the display order. |
| [traits.csv](demo/traits.csv) | `id,label,domain` | Unique trait ID, unique display name and domain. Rows set the column order. |
| [discovery.csv](demo/discovery.csv) | `feature,trait,beta,status` | Every feature–trait pair exactly once. Order is immaterial. |
| [replication.csv](demo/replication.csv) | `feature,trait,beta,lower,upper,status` | One record per feature for a single trait ID from the matrix, in any order. |

Use letters from A to Z, digits, periods, underscores or hyphens for IDs. Keep each layer and domain together. Use `estimated` with finite numeric fields, `not_measured` (NM) or `not_estimable` (NE) with *all* numeric fields blank. Keep a more specific reason in the project record. An absent row is an error. The script also stops if the point falls outside its interval. Check the method before choosing another renderer for a legitimate exception.

In this example command, replace both sample sizes with the actual counts and use your own paths.

```sh
python draw.py --input my_tables --n 2500 900 --limit 0.40 --out profile.svg
```

| Option | Use |
| --- | --- |
| `--layout bridge` or `--layout labels-first` | Move the shared feature names. |
| `--numbers` | Print all available coefficients in the matrix. The signs in the default version encode direction only. |
| `--palette tide` or `--palette dusk` | Choose teal–ivory–red or violet–ivory–ochre. Keep the same palette and limit across related figures. |
| `--limit 0.40` | Set the common half-range for color and forest positions. By default the maximum absolute coefficient or interval endpoint rounds up to the next tenth. All values must fit. |
| `--row-height 36 --cell-width 68 --label-width 148` | Minimum row height, matrix cell width and feature label space in SVG units. Longer labels can increase row height. |
| `--synthetic` | Mark a second test dataset. The bundled demonstration always carries this label. |

Numeric labels use two decimals. Nonzero values that would print as zero stop the export when formatted. The visible bound must have at most two decimals and lie between 0.02 and 9. Use a different precision policy for smaller effects. Prefer meaningful short labels with a separate key over shrinking the entire graphic. Write to a new SVG, keep the four source tables and record all arguments.

## Review the final figure

1. Trace one ID through both cohorts. Reverse the result tables without changing the two indexes. The SVG should stay identical.
2. Read the framed column, the same row's point, both interval ends and their printed numbers. In this example the ticks are −0.40, 0 and +0.40. Recover a value from position using `0.40 × (x − x_zero) / (x_positive − x_zero)`. Use actual tick positions after export.
3. Inspect long labels, line breaks, sign visibility and unavailable rows at final width. The demo is designed for a wide figure. At 180 mm its smallest type is about 6.2 pt. If that is too small, shorten or split the panel. A narrow single column needs a new layout.
4. The SVG contains separate text, rectangles, circles and lines. Keep the script output for web delivery. After editor changes, recheck the marks and linked description, and provide the approved tables near the figure.

[Read the design comparison and sources](DESIGN.md)
