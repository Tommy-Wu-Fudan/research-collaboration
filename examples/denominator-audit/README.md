# A denominator audit in two runs

A reviewer asks for the observed event proportion **among participants with both measurements**. The initial report divides events in that paired set by everyone eligible. Both inputs are real columns in the same table, so the arithmetic runs cleanly. The review turns on what those columns count.

## Reproduce the check

From the repository root, run:

```sh
python examples/denominator-audit/check.py
```

The [script](check.py) reads the adjacent [synthetic aggregate](aggregate.csv) using the Python standard library. Each row is one distinct site. For this exercise the site populations are disjoint, and events in a fixed observation window are fully counted for paired participants.

| Site | Eligible | Both measurements | Events among paired participants |
| --- | ---: | ---: | ---: |
| A | 120 | 92 | 6 |
| B | 80 | 53 | 5 |
| **Total** | **200** | **145** | **11** |

```text
Eligible: 200; paired: 145; events in paired set: 11
run-01: 11/200 = 5.50% (eligible denominator)
run-02: 11/145 = 7.59% (paired denominator)
Eligible participants outside the paired set: 55
```

## Follow the handoff

Every record below has `workflow_version: "1.1"`, `project_id: paired-audit`, `protocol_revision: demo-1` and `stage_id: G1_FEASIBILITY`. This abridged trace uses the fields from the [handoff protocol](../../skills/research-collaboration/references/handoff-protocol.md). In this fictional exercise, the investigator's `demo-scope` instruction authorizes a local check of this CSV and a correction to its report. It grants no additional data access.

| Record | Identity | Action or evidence |
| --- | --- | --- |
| TASK | `task_id: audit-01` | Compute the paired-set proportion. Preserve the eligible and paired counts so the reviewer can verify the population. |
| RESULTS_STAGE | `task_id: audit-01`, `run_id: run-01` | The first report claims 5.50% for the paired set. Its worksheet used the eligible denominator of 200. |
| DECISION | `task_id: audit-01`, `decision_id: review-01`, `reviewed_run_id: run-01`, `decision: REVISE` | The numerator comprises 11 events in 145 paired participants. Correct just the denominator and the sentence that uses it. The site summaries can be reused. |
| TASK | `task_id: audit-02`, `previous_decision_id: review-01`, `source_run_id: run-01` | Recalculate from the same aggregate, preserving the frozen study question and the first result record. |
| RESULTS_STAGE | `task_id: audit-02`, `run_id: run-02`, `source_run_id: run-01` | The revised report gives 11 / 145 = 7.59%. |
| DECISION | `task_id: audit-02`, `decision_id: review-02`, `reviewed_run_id: run-02`, `decision: GO` | The reviewer independently sums 6 + 5 and 92 + 53. Accept the paired-set calculation and close this audit. |

The final review records `execution_status: TECHNICALLY_COMPLETE`, `scientific_review_status: ACCEPTED`, `human_approval_status: NOT_REQUIRED_WITHIN_SCOPE` and `approval_record: demo-scope`. The **scope of acceptance** is the descriptive proportion for the paired set. The event count for the other 55 eligible participants is unknown. The full eligible population's event proportion therefore cannot be obtained from these data.

## Hand off a figure for review

The same table supports a second question. What share of eligible participants had both measurements? Every bar uses the paired count as its numerator and the eligible count as its denominator. The pooled bar uses the sums across the two disjoint sites.

![Synthetic measurement coverage. Site A has 92 of 120 eligible participants with both measurements, Site B has 53 of 80, and the pooled group has 145 of 200.](coverage.svg)

From the repository root, rebuild the figure with the Python standard library.

```sh
python examples/denominator-audit/plot_coverage.py
```

**What to hand over.** Include the [source CSV](aggregate.csv), [plotting script](plot_coverage.py), [SVG](coverage.svg), and the question above. To try another synthetic input, pass `--input` and a separate `--output` path. The figure's site counts and bar lengths update together.

**What to check.** Recalculate each displayed fraction from the CSV. In the SVG, read the horizontal positions of the 0% and 100% ticks. The distance from zero to the end of each teal bar divided by that full span must equal its unrounded fraction. For the pooled bar, 145/200 places the endpoint at 72.5% of the scale. Reserve 11/145 for the paired group's event proportion. Record any data or layout change in the figure handoff and identify which checks it affects.
