# Handoff protocol

**Workflow version 1.1.** The protocol travels with the skill. Each research project maintains its own state and records. A human researcher can act as reviewer or delegate a review to an AI workspace. Record who performed each check and what they could access.

## What travels between workspaces

| Record | Author | Purpose |
| --- | --- | --- |
| PROJECT_INIT | Researcher and reviewer | State the question, evidence gap, resources and first useful decision. |
| PROJECT_STATE | Local agent or project maintainer | Index the active protocol, permissions, runs, decisions and pending work. |
| TASK | Researcher or reviewer | Describe one executable stage, its evidence requirements and endpoint. |
| RESULTS_STAGE | Local agent | Report what happened during a specific run, including failures and uncertainty. |
| DECISION | Reviewer | Evaluate a specific run and propose a scoped next action. |

Fill copies of the templates in the study workspace. Preserve the history of formal tasks, runs and decisions. Write a new file for each materially revised task, new run and new decision. An editable state file points to the current records. Use project conventions for filenames and directories. Only create records relevant to the request.

## Match identity before taking action

- `workflow_version` identifies this handoff format. `protocol_revision` identifies the study design actually used.
- `project_id` belongs to one project throughout its life. Use `stage_id` to locate work in the study. Common stages are `G0_IDEA`, `G1_FEASIBILITY`, `G2_DESIGN_FREEZE`, `G3_EXECUTION`, `G4_SCIENTIFIC_REVIEW` and `G5_DELIVERY`. Combine stages when a small project warrants it. Preserve the reviewed task's stage separately from the review activity if they differ.
- `task_id` identifies a specific instruction. A results record repeats its task's project, protocol revision, stage and task identifiers. Each execution gets a unique `run_id`. Use `source_run_id` for upstream runs when applicable.
- A review carries its own `decision_id`. Set `reviewed_run_id` to the results record's `run_id`; also match its `project_id`, `protocol_revision` and `task_id`. Record multiple reviewed runs explicitly in the body with the checks and conclusions that apply to each. In a follow-up task, `previous_decision_id` identifies the governing review.
- Some earlier version 1.1 records use `run_id` or `source_run_id` in a decision for the reviewed run, and `decision_id` in a task for the preceding decision. Resolve equivalent fields from their documented meaning and the actual source record. Pause that branch if two fields disagree.
- Set `document_status` to `TEMPLATE` on blanks, `DRAFT` on a proposed document, `ACTIVE` on its current completed version, or `SUPERSEDED` when replaced. Store timestamps with a time zone. An approval record points to an actual researcher's instruction or authorization, including scope.
- On receipt, check the project, current protocol, task, source run, prior decision, completeness and authorized scope. If IDs conflict, identify the mismatch and request the smallest correction. Never relabel another project's result to make it fit. Check for an existing record before executing, applying or sending the same handoff again.

## Track three separate facts

| Field | Valid values | Evidence to retain |
| --- | --- | --- |
| `execution_status` | `NOT_STARTED`, `READY`, `QUEUED`, `RUNNING`, `WAITING_DEPENDENCY`, `FAILED`, `BLOCKED`, `TECHNICALLY_COMPLETE`, `CANCELLED`, `UNKNOWN` | Job and output records, expected partitions, checks actually run and their outcomes. |
| `scientific_review_status` | `NOT_REVIEWED`, `UNDER_REVIEW`, `ACCEPTED`, `REVISION_REQUIRED`, `COMPARISON_REQUIRED`, `INSUFFICIENT_EVIDENCE`, `REJECTED` | The reviewed run, question, evidence inspected, check depth and claim supported. |
| `human_approval_status` | `PENDING`, `APPROVED`, `REJECTED`, `NOT_REQUIRED_WITHIN_SCOPE` | Who authorized which data, actions, cost, disclosures and endpoint. Cite existing authorization for work already in scope. |

Treat a blank record as an unfilled form. Keep outstanding data changes, additional spending, external disclosures and revised scientific definitions with the person who can approve them. Independent authorized work can continue when one branch is held.

## What counts as evidence

1. **Feasibility.** Check the actual analysis unit, time order, data availability, overlap, denominator and outcome count or observation window. Name the comparison these numbers support. Published resource totals and file-header counts alone leave the analytic denominator unresolved.
2. **Execution.** Verify that outputs match the approved inputs, protocol revision and parameters. Compare expected and observed sample flow, partitions, model labels, units, reference groups, uncertainty and the treatment of unavailable estimates. Trace claims to a row, column or reproducible calculation.
3. **Review.** State whether the reviewer read a narrative, inspected a source aggregate, independently recalculated a quantity, or examined underlying data. Disclose evidence gaps and the most plausible alternative explanation. Preserve negative, inconclusive, failed and non-estimable results.
4. **Revisions.** Document the changed definition or implementation, what prompted it, whether anyone had seen relevant outcomes, which downstream artifacts lose validity, and what can be reused. If a comparison needs to distinguish models, pre-specify eligible methods, comparable data, selection rules, budget and stopping criteria. In prediction work, make choices in development data and report any reuse of evaluation data during selection.

## Resolve an open methods question

Start with the approved design, a local data dictionary or aggregate check, and the closest primary methods sources. If reasonable options still lead to different scientific conclusions, send one disclosure-approved question to the review workspace. Include the project and task IDs, the decision at stake, the options and assumptions, the evidence already checked, and what the local environment can actually compute. Ask for the strongest case against the preferred option, the primary sources for key claims, and one check that would distinguish the alternatives.

Verify cited sources and test relevant assumptions locally. Record the recommendation and the evidence that supports its use here. Proceed within existing authorization when that resolves the question. Refer unresolved scientific trade-offs, changes to the agreed design or new permissions to the researcher. Document the effect on the decision if the available data cannot resolve it.

## Five review decisions

| Outcome | When to use it | What the next person needs |
| --- | --- | --- |
| **GO** | Evidence supports the scoped conclusion and the next task is scientifically justified. | The claim accepted, remaining uncertainty, governing approval and next task. |
| **REVISE** | A specific defect or evidence gap can be addressed. | The smallest corrective action and the downstream outputs to recheck. |
| **COMPARE** | A bounded comparison can resolve important uncertainty about a method or design. | Candidate methods, common evaluation domain, rationale, predeclared criteria and resource limits. |
| **HOLD** | A prerequisite, permission, critical source or decision is missing. | The affected branch, condition for release and work that remains authorized. |
| **STOP** | The branch cannot answer the question or further work lacks a scientific justification. | The reason, evidence to retain and implications for the remaining project. |

Record one decision per stated scope. A null association can justify going forward or closing a question. A request to stop a scientific branch leaves destructive actions and job cancellation subject to their applicable authorization.

## Resume, monitor and disclose

For local or cluster work, look up the project, job identifiers, scheduler accounting, logs and actual outputs. If a job's identity or status is unresolved, record `UNKNOWN` and avoid duplicate submission. Reuse verified artifacts only when inputs, definitions, code and parameters still apply.

Use the requested monitoring endpoint: `SUBMIT_ONLY` ends with a verified job receipt; `CHECK_ONCE` reports one inspection and any completed checks; `UNTIL_COMPLETE` follows the authorized job through completion or a genuine blocker. Distinguish a queued job, failed run and completed run with unchecked outputs.

Keep participant records, credentials, restricted paths and sensitive small cells in the approved environment. Prepare a review copy with allowable aggregates or aliases and an explicit statement of what the external reviewer can verify. Record delivery as appropriate: `NOT_SENT`, `SENT_AWAITING_REPLY`, `RECEIVED_INCOMPLETE`, `RECEIVED_UNVERIFIED`, `VERIFIED_AND_RECORDED` or `BLOCKED`. A pending research notification does not supply a review decision. When a transfer is unavailable, provide the prepared packet for a manual handoff.
