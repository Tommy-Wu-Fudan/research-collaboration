# How the two panels share a row

A discovery heatmap invites scanning across traits. A forest plot asks the reader to find a particular estimate and assess its uncertainty. Our design puts one feature name between the two tasks. Only the replication trait gets a frame. The same coordinate map drives each tile, label, interval and point, including rows that need a second line of text.

## A controlled comparison

We rendered two versions of the [synthetic example](README.md) using the same 14 features, six traits, study sizes, interval estimates, ±0.40 scale and 1,145 × 828 canvas.

| Reading task | Layout and command options | Trade-off in the rendered example |
| --- | --- | --- |
| Look up any numeric coefficient | `--layout labels-first --numbers` | All values are next to their peers. The eye must cross the entire matrix to match a feature name to an interval. The SVG contains 160 text elements. |
| Compare one trait across cohorts | Default `bridge` layout | The names move next to the forest. The 94 text elements include full replication intervals and the target column. For an exact value in a different column, consult the table or numeric version. |

The feature-name anchor moves from x = 135 to x = 572. The forest begins at x = 713. That reduces the horizontal distance from the anchor to the plot from 578 to 141 units. This is a geometric observation. We did not measure reading speed or preference.

Use the default for a focused comparison and the numeric version for supplementary lookup. Avoid a circular arrangement when labels and confidence intervals need to line up one by one. The template follows an explicit biological order, independent of effect size and statistical evidence.

## Color, spacing and notation

- The original **Tide** palette interpolates from teal `#006678` through ivory `#F9F8F4` at zero to red `#B33322`. The original **Dusk** alternative uses `#524494`, `#F8F7F3` and `#AA4B04`. A single absolute limit applies across rows. There is no per-feature recoloring.
- Neutral ink `#142C41` keeps all replication estimates on equal footing. The zero line is a position reference. Every marker has the same area. A darker cell conveys a larger absolute coefficient, never stronger statistical evidence.
- The matrix uses a 68-unit pitch with an extra 8 units between trait domains. A 10-unit gap separates molecular layers. Written group names accompany the side strips. A 36-unit row can expand as a unit to fit a label.
- The signs remain legible in simulated grayscale even when equal-magnitude colors converge. NM and NE have written codes on a separate gray fill. If magnitude matters in monochrome, use `--numbers`. The display does not assign meaning to statistically nonsignificant or untested results by fading them.

## What we learned from published figures

We examined the published figures, legends and relevant methods. The three linked author scripts were inspected statically. These are design references. The template and its data are original.

1. [Zhou et al., Nature Communications (2026), Fig. 5](https://www.nature.com/articles/s41467-025-67533-7/figures/5). Three survival panels establish a common subtype key. A network and pathway heatmap provide context. In panel f, two blocks of three columns lead to a shared protein label strip and a forest plot. The [author script](https://github.com/guomics-lab/MTC/blob/9be55acd41fd9082a3d9fcc43ac2667aa7132cfa/MTC_drug_screen_chhcodeCheck.Rmd#L218-L269) obtains the final clustered row order and looks up model results. We adopted the shared labels and two-tier header. Their expression Z scores and log-transformed hazard ratios need distinct scales. Our example deliberately uses a single coefficient definition.
2. [Stinson et al., Nature Communications (2026), Fig. 4a–d](https://www.nature.com/articles/s41467-026-68415-2/figures/4). Twenty-seven protein rows link categorical and continuous trait panels. The [author code](https://github.com/sarastinson/olink_holbaek/blob/ca9c682d2dd46a9e38abc6e982c9ca3348d768dc/scripts/olink_holbaek_analyses.Rmd#L1223-L1278) groups columns by outcome class. We borrowed the variable block widths with equal cell sizes. The odds ratios and linear coefficients in that study should stay on separate scales.
3. [Karjalainen et al., Nature (2024), Fig. 2a–c](https://www.nature.com/articles/s41586-024-07148-y/figures/2). A shared label strip links correlation and variant-effect patterns. The grouped intervals use distinguishable shapes. The rescaling within variants supports pattern comparison. Applying it here would hide magnitude differences across features.
4. [Li et al., Nature Communications (2023), Fig. 3g](https://www.nature.com/articles/s41467-023-36462-8/figures/3). A prespecified protein order connects expression and survival panels in the [plotting script](https://github.com/lishenglilab/AEG_Proteomics/blob/c912009e05722f9008dc1b1e967de50fd80d5254/3.%20Proteomics-based%20subtyping%20of%20AEG%20tumors/Plotting.R#L176-L192). We retained explicit ordering and gave estimates and intervals their own columns.
5. [Yang et al., Nature Communications (2026), Fig. 2i–j](https://www.nature.com/articles/s41467-026-68748-y/figures/2). Adjacent module plots begin with different modules. Separate orders can serve separate questions. Here a reader must follow the same feature across both panels, so the two views must share a key.

## Why we join before drawing

We tested two libraries on the same four synthetic IDs. In [ComplexHeatmap 2.31.1](https://github.com/jokergoo/ComplexHeatmap/blob/931d04cbe54b11baf1538e977f42cf7185371391/R/HeatmapList-draw_component.R#L667-L671), a custom interval annotation used the main matrix's slice indexes. In [Marsilea](https://github.com/Marsilea-viz/marsilea/blob/293de2657b4d42b6eb9439899dbdea4ee0db58f2/src/marsilea/plotter/forest.py#L60-L139), the native forest plot accepted the estimate, lower and upper columns. We also studied its [multi-omics example](https://github.com/Marsilea-viz/marsilea/blob/293de2657b4d42b6eb9439899dbdea4ee0db58f2/docs/examples/Gallery/plot_sc_multiomics.py#L45-L131).

When we reversed the companion table and supplied its values by position, both test drawings looked aligned but all four pairs were wrong. Matching the IDs first restored all four in both trials. The experiment tests how we supplied the data. It does not imply a fault in either library. Neither package is needed to run this template.
