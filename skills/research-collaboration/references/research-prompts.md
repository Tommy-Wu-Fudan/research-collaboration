# Research prompts

Choose the prompt for the decision you face today. Replace the bracketed input with a sentence, a file reference, or an approved excerpt. Give a fresh workspace the [handoff protocol](handoff-protocol.md) and the records named in that prompt. A web reviewer needs copies they are allowed to inspect. A local agent can read the authorized project files directly.

## Working agreement

Use this paragraph once when setting up a project or a new reviewer. The four prompts then refer to the same agreement.

> Work from the current question, project state, protocol revision and the researcher's recorded authorization. Explain scientific choices through the target quantity or evidence criterion, the available comparison, the chief assumption and the consequence if it fails. Distinguish observed facts, source-supported claims, interpretation and unresolved hypotheses. Trace important claims to evidence you inspected. Preserve null results, failed checks and quantities the evidence cannot estimate. Reuse compatible verified work. Keep execution, scientific review and human approval separate. Transfer only the fields, aggregates or excerpts cleared for the named destination. Record what was actually sent and received. When something essential is missing, identify the affected decision, continue independent authorized work and ask for the smallest missing item.

## 1. Turn an idea into a supervisor discussion draft

Use in the review workspace or a local planning chat. The output is a proposal a supervisor can challenge in one meeting.

```text
My idea and motivation: [a sentence or a rough note].
Available resources and constraints: [study materials, permitted data summaries,
skills, time, budget, or what I know so far]. Intended reader: [supervisor/team].

Use PROJECT_INIT to prepare a discussion draft. Open with the question in one
sentence, the decision a useful answer would change, and the strongest plausible
alternative explanation. Identify the kind of claim the study could support.

Find the closest primary work and any source that challenges the premise.
Give a link or identifier, what was actually compared, and the specific gap
this project could address. State what you inspected if only an abstract,
summary or data dictionary was accessible. Treat novelty as provisional when
the search was limited.

Propose one primary design. Specify the unit and setting, inclusion or sampling
rule, comparison, measurements, time order and target quantity where relevant.
For qualitative or documentary work, define evidence selection, interpretation
and a finding that would challenge it. Explain which assumption does the most
work, how it might fail in these materials, and one realistic alternative
with its scientific or practical cost.

Build a feasibility table. For each indispensable input, distinguish confirmed
access and measurement from a stated resource or an unverified assumption.
Include the relevant overlap, eligible denominator, follow-up, coverage or
precision as appropriate. Mark unknown counts as unknown. Propose the smallest
permitted check that could change the design and describe how each plausible
answer would alter the plan.

Deliver a meeting-ready proposal, followed by the few choices that genuinely
need the supervisor's judgment. Give a provisional recommendation and reason
for each choice. End at discussion. Identify any later data check for approval.
```

## 2. Turn supervisor feedback into a revised protocol

Use when comments, tracked edits or meeting notes are available. Supply the exact prior revision so an analyst can recover which definition changed.

```text
Prior protocol and project state: [records]. Supervisor feedback: [comments or
meeting notes]. Researcher's subsequent decisions and scope: [records, if any].

Read the draft, feedback and most recent decisions together. Produce a change
table with the original definition or passage, the feedback, your proposed
revision, its rationale and downstream effects. Identify which changes were
explicitly accepted, which are your interpretation, and which remain open.
Preserve agreed elements the feedback did not address. Flag contradictory
comments and propose the narrowest question that would resolve each conflict.

Write the complete revised protocol so a new analyst can implement it. Specify
the question, unit, sample or source selection, comparator, target quantity or
evidence criterion, measurement timing, primary procedure, uncertainty and
checks relevant to this design. Explain any change to the scientific meaning.
For a consequential change, record whether relevant outcomes were already
seen, what earlier work can be reused and what must be regenerated or relabeled.
Keep exploratory additions identifiable.

Return the revised protocol, the change table and a short list of remaining
gaps with their decision owners. An explicit researcher decision can freeze
the corresponding revision. Record its protocol_revision, scope, date and
approval source. If approval or a defining choice is missing, label the
revision DRAFT and give the precise decision needed to freeze it. Update or
propose the matching PROJECT_STATE entry according to workspace access.
Protocol approval and permission to run or disclose results are separate.
```

## 3. Convert a frozen design into an executable local or cluster task

Use with a local analyst or a planning reviewer. Drafting the task is the endpoint of this prompt. To execute it later, supply the finished TASK and the researcher's instruction covering that run.

```text
Frozen protocol and current state: [records]. Stage to specify: [objective].
Execution permission, site, resource ceiling and disclosure scope: [actual
instruction or "pending"]. Known local or cluster inventory: [evidence].

Write one self-contained TASK using the bundled template. Match project_id,
protocol_revision, stage_id and task_id. Link source_run_id and
previous_decision_id when applicable. Define the scientific objective, exact
inputs and outputs, stopping point, and owner of each unresolved prerequisite.
Keep identities or infrastructure values that remain unknown explicit.

Start with a read-only preflight plan. Describe how to verify input versions,
schemas, units, joins, duplicate handling, timing, sample or corpus flow and
required coverage. Name the evidence needed to distinguish a missing input,
an empty subset and an invalid comparison. Use the approved design to choose
the procedure. State reference levels, uncertainty, sensitivity checks or
coding criteria only where they bear on the question.

For local work, specify the supported shell or interpreter, environment,
entry point, working directory convention, pilot inputs and output location.
For cluster work, inspect available site instructions or ask for the smallest
relevant inventory. Specify how the analyst will verify scheduler, accounting
access, permitted queues, software, storage, wall time, CPU, memory and any
GPU requirement. Derive submission and status commands from verified site
details. Mark placeholders clearly and list how to resolve them. Define job
partitions and dependencies, expected receipts and logs, retry conditions and
how existing jobs and completed partitions will be checked before submission.

For each deliverable, give its name or alias, expected contents and units,
acceptance check, evidence location and action on failure. Derive thresholds
from the approved protocol, a defensible reference, measurement properties or
a permitted pilot. State why crossing a threshold would change the decision.
If no threshold is justified, specify the diagnostic and how it will be judged.

Spell out what a later execution must record in RESULTS_STAGE: task and new
run identifiers, executed code revision and command, input versions, actual
parameters, job receipts where applicable, observed coverage, checks, output
locations and limitations. Define which outputs can resume after interruption.
Select the authorized monitoring endpoint: SUBMIT_ONLY, CHECK_ONCE or
UNTIL_COMPLETE. Flag an unspecified endpoint for resolution before submission.

Deliver the task and list its unresolved prerequisites. Drafting permits no
participant-level analysis, workload submission, external transfer or spend.
Cite any existing execution approval with its actual scope. Keep proposals
requiring a new scientific choice or permission visibly pending.
```

## 4. Review a run, then resume or close the scoped work

Paste this in the review workspace with the permitted evidence. Paste it in a local chat with the returned decision to apply the review. The role line selects the action.

```text
Role: [review this run | apply the returned decision locally].
Inputs: [TASK, RESULTS_STAGE, current state, approved evidence packet and,
for the local role, the returned DECISION]. Decision to resolve: [question].

For review, match the project, protocol revision, task and reviewed run.
Trace each central claim to a source table, excerpt or calculation. Check the
actual unit, denominator or evidence coverage, comparison, timing, uncertainty
and selection of methods as applicable. Specify which evidence you read,
inspected or independently recalculated and which you could not access.
Explain the strongest competing interpretation and the conclusion supportable
at this level of review.

If a methods question remains, inspect the protocol, data definitions and
closest primary references. If needed, prepare one focused question for the
authorized web project with the decision at stake, permissible evidence,
options, assumptions and disagreement. Ask for sources, counterarguments and
a discriminating check. Verify the cited sources and the applicability of
the answer locally. Record the recommendation and unresolved uncertainty.
Deliver through an authorized channel or prepare the packet for manual
transfer. A pending reply leaves that review open.

Return a DECISION with decision_id, reviewed_run_id and a precise scope.
Choose GO, REVISE, COMPARE, HOLD or STOP. Give the scientific reason.
For a revision, name the smallest fix and affected outputs. For comparison,
specify the alternatives, common data, selection criterion, budget and end
condition before inspecting comparative performance. For a hold, specify
the evidence or authority needed to release it. For a stop, list evidence
to retain. Include one next-task sentence, its owner and its endpoint.

For local application, match the decision to the actual run and verify the
researcher's authorization. Carry previous_decision_id and source_run_id into
any follow-up TASK. Reconcile job receipts, accounting, logs and validated
outputs with PROJECT_STATE before acting. If job identity is uncertain,
record UNKNOWN and identify the check that will resolve it. Reuse verified
work within scope and record a new run for a retry. Follow the authorized
monitoring mode through its stated endpoint. Document partial failures.

Close by updating the applicable records with observed execution, review,
approval and handoff statuses. State the accepted conclusion or unresolved
question, evidence locations, remaining approved work and the next owner.
If genuinely blocked, report the attempted checks, exact dependency, its
effect on this branch and the smallest decision or evidence needed to resume.
```
