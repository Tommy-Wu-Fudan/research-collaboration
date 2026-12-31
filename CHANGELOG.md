# Version notes

## 1.4.0 · 2027-01-01

### Follow one feature from discovery to replication

[Omics Bridge](skills/scientific-figure-workflow/templates/omics-bridge/README.md) ships inside the scientific figure skill. It turns four summary tables into an editable SVG with layer and domain annotations, signed tiles, a framed trait and a row-aligned forest plot. The [design notes](skills/scientific-figure-workflow/templates/omics-bridge/DESIGN.md) compare two layouts, five papers and two plotting libraries. The example uses synthetic standardized coefficients. It does not estimate effects from participant data.

- **Identity.** Two different input shapes were exercised, including a 14 × 6 example and an 8 × 5 stress test with long labels and an interior target. Shuffling both result tables kept each output unchanged. Missing pairs, duplicate keys and unknown IDs stop the export. Explicit missing states remain visible.
- **Presentation.** We inspected full-width and reduced proofs, including simulations of grayscale, deuteranopia and protanopia. In the compact view, signs preserve direction when hues converge. For exact lookup, keep the numbers or provide the underlying table. Long names can force excessive downscaling. Use short labels with a key or split the figure.
- **Editor.** Illustrator 30.8.2 retained a text edit and a point color change after saving and reopening AI and SVG copies. The 84 tiles, 13 points and 13 intervals were individually selectable. Its SVG export lost the linked name and description. Use the generated original for the web and recheck editor exports separately.

Run `python -B -m unittest discover -s tests -v` at the repository root. The browser, R, Python plotting-library and Illustrator observations are separate checks.

## 1.3.0 · 2026-12-25

### Check both ends of a forest plot

The [figure skill](skills/scientific-figure-workflow/SKILL.md#check-a-forest-plot-against-its-axis) now checks a proposed axis window with the optional `--xlim MIN MAX` argument to [check_intervals.py](skills/scientific-figure-workflow/scripts/check_intervals.py). Existing commands still work. A partial interval prompts review of the affected end. An invisible point, a hidden reference or an interval with no usable span inside the window calls for a wider axis. A point outside its interval prompts a source and method check. The input table stays unchanged.

The [new example](examples/forest-plot/README.md) takes synthetic survey counts through risk ratios, interval estimates and a standalone SVG. The [result handoff](skills/research-collaboration/templates/RESULTS_STAGE.md) records which limits extend beyond the plot and how the final file was checked.

### How we tested the convention

We drew the same 14 synthetic cases in R 4.4.3 using two fixed revisions and measured the resulting PDFs. On a log axis from 0.5 to 2, we examined a point of 0.75 and an interval of 0.25 to 2.00. The lower end crosses the left edge. The upper end lands exactly on the right edge.

- [forestploter 1.2.0](https://github.com/adayim/forestploter/blob/0e04d9dc911867328ab4271f2a69119df4d65565/R/makeci.R#L54-L133) drew a right arrow in this case and extended the line into the label column. The test used raw ratios with a [log axis](https://github.com/adayim/forestploter/blob/0e04d9dc911867328ab4271f2a69119df4d65565/R/draw_forest.R#L392-L397). This observation is specific to that revision and input.
- [metafor 4.8-0](https://github.com/wviechtb/metafor/blob/82030a0b3b12947066b94bb1d4b45eefd325731a/R/forest.default.r#L815-L853) drew the left arrow and kept the line inside the panel. Here the input was on the log scale, with [exponentiated labels](https://github.com/wviechtb/metafor/blob/82030a0b3b12947066b94bb1d4b45eefd325731a/man/forest.default.Rd#L132-L143). Both packages could omit an off-axis point while showing part of its interval. We chose to flag that case before drawing.
- [statsmodels 0.14.0](https://github.com/statsmodels/statsmodels/blob/v0.14.0/statsmodels/stats/contingency_tables.py#L747-L813) provided an independent numerical check of the four estimable rows. All ratios and confidence limits agreed with the exported table to within 0.00000000001. We disabled zero-cell adjustment and kept the fifth row explicitly unavailable.

These projects are optional comparisons. The example and tests run with the Python standard library.

### What was verified

- **Data and geometry.** The tests recover values from the displayed ticks and detect changes to a count, marker, interval, arrow, reference line, row alignment or description. Among the 14 separate window checks, two passed directly, seven prompted review and five stopped because the point or interval would be hidden or would only touch the window.
- **Rendering.** Chrome 159.0.8154.113 displayed the example at widths of 900 and 680 CSS pixels. The 34 text elements stayed within the figure without overlapping one another. We inspected both images and the inline SVG's accessible name and description. Screen-reader speech and printed output were not tested.
- **Editing.** Illustrator 30.8.2 retained a label edit, a changed point fill, 34 editable text elements and eight selectable points and arrowheads across separate AI and SVG reopen checks. The editor's SVG export lost its root title, description, role and both ARIA links. The published SVG comes from the script.

## 1.2.2 · 2026-12-18

### Check what survives the last SVG export

An edited figure can look unchanged while its description gives a different sample size. The [figure skill](skills/scientific-figure-workflow/SKILL.md#compare-the-last-svg-export-with-the-reviewed-copy) now includes a [read-only comparison](skills/scientific-figure-workflow/scripts/check_svg_handoff.py) for the standalone SVG convention in the [coverage example](examples/denominator-audit/README.md#check-the-last-export). Keep the reviewed file, compare the final copy and record the result in [RESULTS_STAGE](skills/research-collaboration/templates/RESULTS_STAGE.md). A mismatch calls for a check against the source table. The tool never writes the old text into the new file.

Two projects informed the test design. Neither is a runtime dependency.

- **SVGO 4.1.0** handles [ID references](https://github.com/svg/svgo/blob/5765cbe4e0a930dca648c6b81d335b1522cd7375/lib/svgo/tools.js#L264-L289), [ID removal](https://github.com/svg/svgo/blob/5765cbe4e0a930dca648c6b81d335b1522cd7375/plugins/cleanupIds.js#L252-L263) and [role retention](https://github.com/svg/svgo/blob/5765cbe4e0a930dca648c6b81d335b1522cd7375/plugins/removeUnknownsAndDefaults.js#L104-L116) separately. We ran five configurations. On this figure, keeping the linked IDs and role preserved the intended structure. Retaining rectangles also preserved the ability to measure the bars directly.
- **axe-core 4.14.1** accepts several ways to name an image in its [SVG rule](https://github.com/dequelabs/axe-core/blob/c3f48c6357ceafa6677492091adbf89a72cad527/lib/rules/svg-img-alt.json#L1-L32). Its [test cases](https://github.com/dequelabs/axe-core/blob/c3f48c6357ceafa6677492091adbf89a72cad527/test/integration/rules/svg-img-alt/svg-img-alt.html#L137-L210) informed our controls. We separately compare the full description, including counts, against the reviewed copy. Alternative naming patterns fall outside this checker.

### What the checks established

- **Browser.** In an offline Chrome 158.0.8127.107 page, the original, five exports and two controls produced identical 680 × 241 screenshots. Removing the title and its name reference triggered the axe rule. Changing only "92 of 120" to "9 of 120" in the description passed that rule. In a separate control, Chrome exposed 290 of 400 in place of 145 of 200 even though the percentage stayed at 72.50%. We did not test screen-reader speech or perform a full accessibility audit.
- **Editor.** In Illustrator 29.8.10, a disposable SVG retained a changed bar color, all three widths and 17 editable text values after reopening. The comparison caught the loss of the root title, description, role and both references. The sample distributed here still comes from the plotting script.
- **Regression tests.** Run `python -B -m unittest discover -s tests -v`. The tests include broken links, duplicate IDs, changed counts, a damaged baseline and coordinated ID renaming. They also demonstrate why an unchanged description cannot certify a changed graphic.

## 1.2.1 · 2026-12-11

### Keep the chart and its text alternative in sync

In 1.2.0, changing the input counts changed the bars and visible labels while the standalone SVG kept a generic description. The title and description were also concatenated into one accessible name. The [coverage example](examples/denominator-audit/README.md#hand-off-a-figure-for-review) now generates a distinct name and a data-derived description. Both README files supply their own image alternatives. The site table includes percentages alongside the counts.

The [figure skill](skills/scientific-figure-workflow/SKILL.md) and [result handoff](skills/research-collaboration/templates/RESULTS_STAGE.md) now ask reviewers to check the file and the embedding page. This update draws on two sources inspected at fixed revisions.

- The [W3C WAI complex image tutorial](https://github.com/w3c/wai-tutorials/blob/ef7a612c0014bd1514bcd7e1d8d5f02fa5ed43d7/content/images/complex.md#L155-L179) pairs a short alternative with a visible, structured account of the data. We retained the table for row and column navigation.
- The [Vega scenegraph implementation](https://github.com/vega/vega/blob/1a07d539998fda0622487a166f8d10a35fa28ce2/packages/vega-scenegraph/src/util/aria.js#L49-L76) takes accessible labels from descriptions supplied by the chart. We derive a single summary from the plotted rows in this small, static example. A dense figure would need a shorter summary and a separate table.

### What the checks established

- **Counts and geometry.** A synthetic input containing 0/5, 0/0 and 3/4 produced 0.00%, an explanation of the undefined percentage, and 75.00%. The pooled value was 3/9 (33.33%). Regression checks catch a stale description independently of a changed bar or visible label. Empty and repeated site labels are rejected after trimming whitespace.
- **Browser delivery.** In Edge 158.0.4370.45, standalone and inline SVGs exposed distinct names and descriptions. External images in locally rendered Markdown exposed the host's alt text. The 680 by 241 pixel proof was visually inspected and matched the 1.2.0 image pixel for pixel. Screen-reader speech was not tested.
- **Editor export.** Illustrator 29.8.10 preserved edits to a label and bar fill in a disposable SVG after reopening. That export lost the root title, description, role and both ARIA references. Check these after the last editor export and restore them against the final data if needed. The distributed SVG comes directly from the plotting script.

Run `python -B -m unittest discover -s tests -v` from the repository root to replay the data and SVG checks. The browser and editor observations were separate checks.

## 1.2.0 · 2026-12-09

### Scientific figures join the research handoff

The new [Scientific Figure Workflow](skills/scientific-figure-workflow/SKILL.md) can be installed on its own. It covers quantitative panels, diagrams and mixed graphical abstracts. The collaboration skill now gives the reviewer a place in [RESULTS_STAGE](skills/research-collaboration/templates/RESULTS_STAGE.md) to find the source run, the rendered proof and the checks actually performed. Existing handoff records continue to use workflow format 1.1.

### What we inspected and changed

| Reference inspected | Finding | Change adopted here |
| --- | --- | --- |
| [Happy Figure, chapter 3](https://github.com/datawhalechina/happy-figure/blob/a2e18636159bd022635994aa8b2420ee5647486d/docs/chapter3/index.md) | The chapter defines groups and their connections before rendering the illustration. | Give every evidence-bearing arrow a source, destination, relationship and evidence status. We checked the existing handoff drawing against the protocol: the task flows from reviewer to local executor, and the results flow back to the reviewer. |
| [Vivid forest plot implementation](https://github.com/yjz211/vivid-illustration-skill/blob/b9d5c1e4f798cbacf77d62b1f48d9e50c8512ab8/catalog/sources/empirical.forest/render.py#L7-L16) and [pooled label](https://github.com/yjz211/vivid-illustration-skill/blob/b9d5c1e4f798cbacf77d62b1f48d9e50c8512ab8/catalog/sources/empirical.forest/render.py#L66-L76) | In this example the sixth interval has reversed endpoints. The pooled label includes literal significance stars. A plausible-looking forest plot can carry both defects through to export. | Add a preflight that identifies reversed limits and checks the no-effect line against the effect scale. Require a source for displayed significance and pooled estimates. |
| [FigMirror reviewer instructions](https://github.com/VILA-Lab/FigMirror/blob/11631cc31a3ff9f39e0db661c8e08eb480489803/.codex/skills/figmirror/references/reviewer.md#L27-L35) and [revision method](https://github.com/VILA-Lab/FigMirror/blob/11631cc31a3ff9f39e0db661c8e08eb480489803/docs/method.md#L48-L62) | Its reviewer examines the whole composition and close-up detail; its revision feedback records features to preserve. | Review the delivered figure at its intended size and inspect dense details separately. Each correction identifies an affected panel, a change, and elements that must stay consistent with the source. |

These observations came from reading the linked revisions. The software checks in this release used independently written code and synthetic inputs.

### Reproduce the checks

- **Coverage.** Generate the [paired measurement chart](examples/denominator-audit/README.md#hand-off-a-figure-for-review) from its two source rows. The pooled bar must end at 72.5% for 145/200. The earlier denominator audit still reports 7.59% for 11/145. Changing a drawn endpoint by two SVG units or changing only the numerator label was detected independently. Rebuilding the unmodified SVG twice produced identical bytes.
- **Editable delivery.** At 680 pixels wide, the three coverage labels and counts were inspected in a rendered proof. Illustrator 30.8.2 opened the SVG with 17 native text frames and nine paths. On a disposable copy we changed the pooled percentage label and the fill of its bar, exported SVG, reopened it, and recovered both edits. The bar width and both site percentages were preserved.
- **Interval input.** Run the [interval checker](skills/scientific-figure-workflow/scripts/check_intervals.py) on an exported table before comparing the rendering with its source. The test inputs cover a reversed interval, a reference line on the wrong effect scale, and a marked non-estimable result. Scientific interpretation and final geometry remain separate review steps.

To replay the [regression tests](tests/test_figure_workflow.py), run this command from the repository root with Python 3:

```sh
python -B -m unittest discover -s tests -v
```
