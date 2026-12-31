---
name: scientific-figure-workflow
description: Design, produce, or revise scientific figures from verified results. Use for a manuscript figure, multi-omics heatmap with aligned forest plot, workflow or mechanism diagram, graphical abstract, or review of a figure against its source.
---

# Scientific Figure Workflow

Start with the sentence the reader should be able to defend after seeing the figure. Identify the intended reader, publication width, deliverable, and source material. Follow the requested endpoint: a design-only request ends with a panel plan; a production request includes the source and the rendered figure.

## Choose a template

For a discovery matrix and a prespecified trait in an independent cohort, use [Omics Bridge](templates/omics-bridge/README.md) when both studies report comparable standardized linear coefficients and each has one known analysis N. [Preview the shared labels and intervals](templates/omics-bridge/preview.svg). For a visual demonstration, run this from the installed skill directory with a new output path.

```sh
python templates/omics-bridge/draw.py --out omics-bridge.svg
```

For a study, map approved summaries to the four documented tables and pass `--input` and both sample sizes with `--n`. Join by immutable feature and trait IDs before ordering. Show an explicit missing record for each unavailable result. Check the final row alignment against the source. Use `--layout labels-first --numbers` for detailed lookup. Use separate units, legends and appropriately labeled panels for different estimands. Never make a second cohort or a significance claim from a second display of the same results.

## Choose a panel and an evidence source

| Panel | Collect before drawing | Verification that matters |
| --- | --- | --- |
| Quantitative | Unit of observation, analysis set, numerator and denominator or estimand, units, uncertainty, source table and run | Match each displayed mark and label to its source. Recheck the scale, interval limits, missing values, and the meaning of the reference line. |
| Process or mechanism | Named entities, direction of each connection, meaning of its arrow and source of the relationship | Trace the reading order. Distinguish the steps actually performed from proposed steps; distinguish an observed association from a mechanistic hypothesis in both the diagram and its legend. |
| Mixed graphical abstract | A plan that identifies quantitative panels, evidence-bearing arrows, and illustrative assets | Generate numbers and positions from authorized results; keep illustrative elements separable so an icon revision cannot alter an estimate or imply fresh evidence. |

Reuse an approved design when the comparison and reading task still fit. If studying a reference figure, record the specific feature worth borrowing, the element to replace, and the scientific reason. Bring your own data, labels, ordering, and statistics. Check the provenance and applicable terms before reusing third-party assets.

## Produce a figure somebody else can check

1. **Map the evidence.** Give each panel a short specification such as `B | coverage | eligible participants at each site | paired / eligible | aggregate.csv, columns site/paired/eligible | horizontal percentage scale`. For a diagram write `source node | verb | destination | evidence or hypothesis`. Mark any detail that its source cannot establish.
2. **Render from the approved inputs.** Keep the data-to-mark code and the editable master. Replace all demonstration values, annotations, group labels and panel letters. Recalculate or trace significance symbols and pooled effects to authorized results if displayed. Preserve unavailable estimates with their meaning. For interval plots, the optional [CSV preflight](scripts/check_intervals.py) detects reversed limits and a mismatched no-effect value on the stated effect scale. Run it on a plotting-table export before drawing; compare the exported figure back to the model output separately.
3. **Review at two sizes.** At the intended publication width, read the figure and legend without zooming. Check which group, comparison, direction and uncertainty the reader can discern. Zoom in on dense areas for clipped intervals, overprinted text, obscured marks and intersections. Make each revision specific: name the panel, observed defect, intended change, and elements the revision must preserve.
4. **Verify the deliverable.** Record which values and coordinates were checked, which rendered file was inspected, at what width, and in which application. When editable delivery is requested, open a copy in the intended editor, select and change a representative label and mark, save, and reopen. Record raster or outline exceptions and font substitutions. A successful SVG parse establishes structure; editor behavior requires the editor check.

### Verify the text alternative where the figure will appear

For a figure shared on the web, give it a short name and a description of the comparison and result. Derive percentages, counts, group labels, and missingness explanations from the same approved rows as the marks. For example, 0 of 5 participants yields 0% coverage. With 0 eligible participants, coverage is undefined. Keep the distinction in the labels and description. For dense plots, summarize the main pattern and point to a disclosure-approved table with clear headers. Apply the same disclosure rules to hidden metadata and visible text.

In a standalone or inline SVG, link the name to its title and the description to its own element. Use unique IDs when placing several SVGs in one document. For an external image, supply alt text in the host document and provide the detailed values nearby. Inspect the delivered page's accessibility tree and check that the user can recover the same quantities after an edit or re-export. Record browser inspection and screen-reader testing separately.

### Compare the last SVG export with the reviewed copy

Keep a reviewed copy before editing or optimizing. For a static, standalone SVG with `role="img"`, one plain-text root `<title>` and one plain-text root `<desc>`, run the [read-only checker](scripts/check_svg_handoff.py) from this skill's folder.

```sh
python scripts/check_svg_handoff.py approved.svg exported.svg
```

The root must expose the figure and link each field by one unique ID using `aria-labelledby` and `aria-describedby`, respectively. Both files must meet this convention. Coordinated ID changes and whitespace differences are fine. A missing link or changed count stops the check. Other naming patterns need a separate review.

On failure, compare the export with the final data. If the figure changed intentionally, review a new baseline. If an export dropped information, regenerate the web copy or repair the export settings. Never blindly paste the old description. A match covers only these fields. Check the visible labels and marks, host page and assistive technology separately.

### Check an interval table

From this skill's folder, run the following on a UTF-8 CSV with columns `label,estimate,lower,upper`. It illustrates raw, nonnegative ratio measures such as hazard ratios displayed on a logarithmic axis.

```sh
python scripts/check_intervals.py intervals.csv --effect-scale ratio --displayed-null 1 --axis log
```

Use `difference` or `log-ratio` with a linear axis and a displayed null of 0 for differences or already logarithmized ratios. Where the method allows a zero boundary for a raw ratio, it can appear on a linear axis. Supply optional columns `status,reason` to retain a `not_estimable` row with three empty numeric fields and its reason. The checker reports a reversed interval without rewriting the table. Inspect the actual export to verify the line, point, limits and any annotation.

### Check a forest plot against its axis

Add `--xlim MIN MAX` when the proposed horizontal bounds are known. Use the units in the table, before transforming or formatting ticks. For raw risk ratios on a log axis spanning 0.5 to 2, run:

```sh
python scripts/check_intervals.py intervals.csv --effect-scale ratio --displayed-null 1 --axis log --xlim 0.5 2
```

1. **Keep the point and reference visible.** This check stops if either is outside the window or if an interval misses the window or only touches it from outside. Widen the axis and rerun. Never move a point onto the border to make it fit.
2. **Read both ends independently.** A `REVIEW` line can accompany a passing table check. For a partial interval, widen the axis or draw an outward arrow at each clipped end and print the full limits beside the row. With a window of 0.5 to 2, the interval 0.25 to 2.00 needs only a left arrow. Use unrounded limits. Check for a point covering an arrow. If the point falls outside its own interval, confirm the source row and interval method before changing anything.
3. **Measure the actual export.** On a log scale, equal ratios span equal distances. Read the tick positions, recover the point and visible endpoints, and inspect arrow tips at final size. Check the complete numeric label and denominators against the source. Distinguish an off-axis estimate from an unavailable one. Keep the latter's reason visible.

## Return the figure

Deliver the source table or approved alias, generating code or design master, figure, and a short verification note. State the supported claim, the source/run, checks completed, any blocked checks, and unresolved limits. In a research handoff, place those items alongside the corresponding `RESULTS_STAGE` run so a reviewer can locate the evidence. Keep restricted data inside its approved environment.

```text
$scientific-figure-workflow
Revise [figure] for [reader and final width]. The result source is [table/run].
Keep [approved comparison and labels]. Check [specific suspected defect].
Return the source, the figure, and what you verified at publication size.
```
