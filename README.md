# Research Collaboration

Two independently installable Agent Skills for researchers who plan a study with ChatGPT, run the analysis with Codex, and bring the evidence back for review. **Research Collaboration** connects a question to the task, approval, and run behind the result. **Scientific Figure Workflow** connects a plotted mark or diagram arrow to the evidence that supports it.

[Install a skill](#install) · [Start a study](#start-a-study) · [Review a figure](#review-a-figure) · [Copy a prompt](skills/research-collaboration/references/research-prompts.md) · [Version notes](CHANGELOG.md)

[![A researcher authorizes the scope. A web reviewer writes a task, a local analyst returns checked results, and a review decision guides the next task.](assets/workflow.png)](assets/workflow.svg)

## What a review can catch

Two sites report **11 events**. Their study includes **200 eligible participants**, of whom **145 have both measurements**. A script divides 11 by 200, exits successfully, and reports **5.50%**. The research question asks about the paired group. Looking at the site counts, the reviewer requests a correction. The next run reports **11/145 = 7.59%**. The other 55 participants have no event count in the supplied table.

The example uses two rows of synthetic data. You can inspect the original calculation, reproduce the correction with Python, and follow the decision that accepted it. [Run the denominator audit](examples/denominator-audit/README.md).

## Install

From the folder for your study, run the command for the skill you need. Run both to use them together. The skills CLI requires Node.js 22.20 or later. [CLI installation reference](https://github.com/vercel-labs/skills#install-a-skill).

```sh
npx skills add Tommy-Wu-Fudan/research-collaboration --skill research-collaboration -a codex
```

```sh
npx skills add Tommy-Wu-Fudan/research-collaboration --skill scientific-figure-workflow -a codex
```

For a manual install, copy the entire chosen folder from [skills](skills) into `.agents/skills/` inside your study project. Preserve the subdirectories. In Codex, invoke `$research-collaboration` or `$scientific-figure-workflow`. [Codex skill documentation](https://developers.openai.com/codex/skills/).

## Review a figure

### Follow a signal across cohorts

Which features have an estimate for the same trait in an independent cohort? **Omics Bridge** aligns a discovery heatmap, one shared feature label and a replication forest plot. Follow the framed liver fat column to the right. Bile acid B has a discovery estimate but no replication measurement. The missing row stays in view.

![Synthetic profiles across 14 features and six traits. The liver fat estimate for transporter D is −0.28 in discovery and −0.23 in replication, with a 95% interval from −0.30 to −0.16.](skills/scientific-figure-workflow/templates/omics-bridge/preview.svg)

[Run the installed template](skills/scientific-figure-workflow/templates/omics-bridge/README.md) · [Compare layouts and study five published figures](skills/scientific-figure-workflow/templates/omics-bridge/DESIGN.md)

### Check the denominator

A figure can be numerically correct and still answer the wrong question. The synthetic study below has two distinct denominators: **145/200** describes measurement coverage, while **11/145** describes events among paired participants. The coverage chart makes the first quantity visible and supplies the input table and plotting script for an independent check.

![Paired measurement coverage was 76.67% at Site A (92 of 120), 66.25% at Site B (53 of 80), and 72.50% overall (145 of 200).](examples/denominator-audit/coverage.svg)

Ask Codex: `$scientific-figure-workflow Check this figure against its source table. Name the denominator for each bar, verify its endpoint and label, then inspect readability at the intended width.` The same skill supports diagram and graphical-abstract reviews, including checks on arrow direction, evidence status, and editable output.

[Reproduce the coverage figure](examples/denominator-audit/README.md#hand-off-a-figure-for-review) · [Check the last SVG export](examples/denominator-audit/README.md#check-the-last-export) · [Read the figure skill](skills/scientific-figure-workflow/SKILL.md)

### Which way should the arrow point?

In this synthetic forest plot, Site B's lower limit falls below the axis, Site C's upper limit exceeds it, and Site D's interval crosses both edges. Site E has no responses in either group, so there is no risk ratio to plot.

![Email versus letter response risk ratios. A 1.20, B 0.59 with a left arrow, C 1.60 with a right arrow, D 1.00 with two arrows. Site E is not estimable.](examples/forest-plot/forest.svg)

[Rebuild the plot from counts](examples/forest-plot/README.md) · [Check an axis window](skills/scientific-figure-workflow/SKILL.md#check-a-forest-plot-against-its-axis)

## Start a study

**1. Set up the web reviewer once.** Create a ChatGPT Project for the study. Paste the [web reviewer instructions](skills/research-collaboration/references/web-project-instructions.md) into its project instructions. Add the [handoff protocol](skills/research-collaboration/references/handoff-protocol.md) and the five blank Markdown files in [templates](skills/research-collaboration/templates) as project sources. The reviewer uses the material you share with that project. Local files and cluster outputs travel in an explicit handoff.

**2. Bring a question to your supervisor.** Start a chat in that web project and replace the bracketed text below. The full prompt library includes a separate instruction for incorporating your supervisor's feedback. [Four reusable prompts](skills/research-collaboration/references/research-prompts.md).

```text
My study idea is [question]. I have access to [data and resources].
Prepare a supervisor discussion draft. Identify the population, the comparison,
the quantity we want to estimate, the closest prior work, and a plausible
alternative explanation. What is the smallest feasibility check that would
change the design? List the decisions my supervisor and I need to make.
```

**3. Give the agreed design to Codex.** Open your study folder in Codex and point it to the actual files. The following instruction ends with an analysis plan you can inspect.

```text
$research-collaboration
Read [revised study design] and [supervisor feedback]. Write the first TASK.
Identify approved inputs, the analysis population, local or cluster resources,
the expected output, acceptance checks, and where this stage stops.
This request authorizes planning only. List the exact action I could approve next.
```

**4. Run and review one stage.** When ready, authorize the specific task, data, resources, and endpoint in Codex. Take the completed `RESULTS_STAGE` and the shareable evidence to the web project. Ask the reviewer to identify the run, trace the main claim to its source, and record a `DECISION`. Bring the decision back to Codex with the latest `PROJECT_STATE` when resuming. Participant records and credentials stay in their approved environment.

## Choose the right record

| What you are doing | Record | What a colleague should be able to tell |
| --- | --- | --- |
| Discussing an idea | [PROJECT_INIT](skills/research-collaboration/templates/PROJECT_INIT.md) | What would the study answer, and what observation would change the design? |
| Opening a new chat or resuming a cluster job | [PROJECT_STATE](skills/research-collaboration/templates/PROJECT_STATE.md) | Which protocol, task, run, and approval are current? |
| Preparing one stage | [TASK](skills/research-collaboration/templates/TASK.md) | What can the analyst do, with which inputs, and how will the result be checked? |
| Returning evidence | [RESULTS_STAGE](skills/research-collaboration/templates/RESULTS_STAGE.md) | What actually ran, what was the denominator, and which checks passed or failed? |
| Accepting, correcting, comparing, pausing, or closing | [DECISION](skills/research-collaboration/templates/DECISION.md) | Which run did the reviewer inspect, what conclusion is supported, and what happens next? |

A stage can finish computing while its scientific review is still open. The protocol tracks execution, scientific review, and human approval separately. It also defines how to handle an unresolved methods question, a stale decision, and an already-running cluster job. [Read the handoff protocol](skills/research-collaboration/references/handoff-protocol.md).

## Design references

The repository uses the Agent Skills format, with a short entry point and detailed references loaded for the task at hand. The task-oriented navigation and worked example draw on how academic skill libraries introduce their tools to new researchers. [Agent Skills specification](https://agentskills.io/specification) · [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) · [Kalaris Research Agent Skills](https://github.com/KalarisLabs/research-agent-skills) · [Orchestra Research Skills](https://github.com/Orchestra-Research/AI-Research-SKILLs).
