# Research Collaboration

An Agent Skill for researchers who design a study with ChatGPT, run the analysis with Codex, and bring the evidence back for review. Each handoff records the question, the scope the researcher approved, and the exact run behind the result.

[Install the skill](#install) · [Start a study](#start-a-study) · [Try the worked example](examples/denominator-audit/README.md) · [Copy a prompt](skills/research-collaboration/references/research-prompts.md)

[![A researcher authorizes the scope. A web reviewer writes a task, a local analyst returns checked results, and a review decision guides the next task.](assets/workflow.png)](assets/workflow.svg)

## What a review can catch

Two sites report **11 events**. Their study includes **200 eligible participants**, of whom **145 have both measurements**. A script divides 11 by 200, exits successfully, and reports **5.50%**. The research question asks about the paired group. Looking at the site counts, the reviewer requests a correction. The next run reports **11/145 = 7.59%**. The other 55 participants have no event count in the supplied table.

The example uses two rows of synthetic data. You can inspect the original calculation, reproduce the correction with Python, and follow the decision that accepted it. [Run the denominator audit](examples/denominator-audit/README.md).

## Install

From the folder for your study, run the following command. The skills CLI requires Node.js 22.20 or later. [CLI installation reference](https://github.com/vercel-labs/skills#install-a-skill).

```sh
npx skills add Tommy-Wu-Fudan/research-collaboration --skill research-collaboration -a codex
```

For a manual install, download the repository and copy the entire [research-collaboration skill directory](skills/research-collaboration) to `.agents/skills/research-collaboration/` inside your study project. Preserve its `references`, `templates`, and `agents` directories. In Codex, invoke `$research-collaboration`. [Codex skill documentation](https://developers.openai.com/codex/skills/).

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
