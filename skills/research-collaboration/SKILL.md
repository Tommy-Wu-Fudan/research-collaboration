---
name: research-collaboration
description: Coordinate research handoffs between a scientific reviewer and a local analysis agent. Use when turning a study idea into a scoped task, preparing results for review, applying a review decision, or resuming a research project across chats and compute environments.
---

# Research Collaboration

A researcher defines the question and grants access. A local agent works with the authorized data. A reviewer examines the evidence for a specific run. Keep a short project record so the next person can recover what was asked, what actually ran, and what the evidence supports.

Use the project's existing layout. Resolve this skill's bundled references and templates relative to this file. Read the [handoff protocol](references/handoff-protocol.md) when preparing, accepting, or resuming a handoff. For a separate ChatGPT project or other review workspace, use the [reviewer instructions](references/web-project-instructions.md).

For a supervisor discussion, a protocol revision, a local or cluster task, or a review and restart, select the corresponding [detailed research prompt](references/research-prompts.md). Adapt the bracketed inputs to the study.

## Choose the action requested

| Request | Action and deliverable |
| --- | --- |
| **Frame an idea** | Use [PROJECT_INIT](templates/PROJECT_INIT.md). Name the scientific question, closest competing explanation, observable comparison, data requirements and smallest feasible check. If the researcher only asked for a discussion draft, deliver that draft. |
| **Connect a project** | Confirm the intended project root and stable project ID. Read existing project instructions and state. Create or update [PROJECT_STATE](templates/PROJECT_STATE.md) in the research workspace, preserving existing records. Set unknowns to `null`. Keep the installed skill directory free of project data. |
| **Plan a stage** | Use [TASK](templates/TASK.md). Specify the study protocol revision, population, inputs, analysis, outputs, authorization and stopping point. Make the task intelligible to someone opening a new chat. A planning request ends with the task document. |
| **Execute or resume** | Match the task to the current project, protocol revision, evidence and actual approval. Check existing outputs, job records and dependencies before scheduling work. Reuse verified artifacts. Preserve failed runs and assign a new run ID when repeating affected work. |
| **Return results** | Use [RESULTS_STAGE](templates/RESULTS_STAGE.md). Record the actual run, sample flow, checks, estimates or counts, uncertainty where appropriate, and unresolved issues. Update the project state. Prepare only the disclosure-approved evidence needed for review. |
| **Review or apply a decision** | Use [DECISION](templates/DECISION.md). Bind the decision to the exact project, scientific protocol, task and reviewed run. Record one scoped outcome: `GO`, `REVISE`, `COMPARE`, `HOLD` or `STOP`. Check the researcher's authorization before implementing its recommendations. |

## Close the handoff

When a stage delivers a figure, record its panel-level claim, source run or table, final width, and checks in RESULTS_STAGE. If the separate `scientific-figure-workflow` skill is available, use it to design or revise the figure. The collaboration handoff can also accept a figure produced by the researcher's existing plotting workflow.

Record execution, scientific review and human authorization separately. A successful program exit needs output checks. Agreement between reviewers needs a source or calculation before it can count as an independent check.

Provide the next person with the files or approved excerpts, the project and run identifiers, and one instruction stating the next action and its endpoint. A web reviewer can assess the material actually supplied to their workspace. Either the researcher transfers the packet or an explicitly authorized tool delivers it. Report delivery and receipt only after observing them.
