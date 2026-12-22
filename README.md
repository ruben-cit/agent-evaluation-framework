# An open framework for evaluating tool-using agents

## Words

First a word. Well a word on words. That is, some words, before we get to the other words. Words mean things; they carry semantic meaning. That we use them to symbolize, well, everything. I certainly took this for granted. Until I sat down and thought deeply what words I would use to describe this framework. The words I landed on I chose carefully. Admittedly, a LLM helped me choose them. Given this is a write-up of a framework for evaluating agents, I suspect that you already suspect this is the case. What I can promise you is that I have read every word in this document 2, 3, upwards of 10 times. Every term and accompanying definition in this document was curated, iterated, and deliberated upon.

## The other words

I'm sorry to do this to you but I have one last word about words. It became impossible in my deliberations to define terms without bringing in other terms that I inturn needed to define. I think this is just the nature of trying to generatea a domain language. A domain language is... Well you take my point. Sometimes I have to use a word I have not defined yet in the definition of a word that I am currently defining. When this is done I endeavor to define the undefined word shortly. And now, without further ado (this time for real, I promise)...

## The task

The task is the beating heart of the eval framework. Put simply, a task has a goal: what we want the agent to do. The goal is written more for the human than for the model, and is not necessarily revealed to it. This is an open framework, and the point is for you to expand it in any way you find useful, but the point of the task is to provide a human-readable description of what we want the agent to do. Tasks that share a goal form a task family, which defines the goal and the response schema. Each task defines the fixtures placed in the workspace before a trial begins. A prompt variant tells the subject what to do. A separate, private answer key lets us grade the response when we know the answer.

## The trial

The trial is a single attempt of the task. This is the model actually trying to do the things that the task is asking of it. Due to the non-deterministic nature of large language models, you'll usually want to run more than a single trial. In a scientific experiment we would call multiple trials replicates or sample size and represent its size with the letter n.

You'll want to runs trials in parrallel to some degree. That degree will require some tinkering. Too much parrallelization as you'll loss batches mid-flight when you're 5hr/weekly usage limiti runs out. Too little and runs will take too long.

## Architecture

![Architecture of an evaluation trial](2026-11-21-agent-evaluation-architecture.svg)

[Open full-size diagram](2026-11-21-agent-evaluation-architecture.svg)

| Component | Responsibility | Contract with the rest of the framework |
| --- | --- | --- |
| **Authoring** | Draft task families, tasks, prompt variants, and answer keys | Records each draft’s source and rationale in the task contract. Approvers publish task family versions, task versions, and answer key versions independently. |
| **Evaluation engine** | Deliver the prompt, collect trial evidence, and request grading when an applicable published answer key is available | Owns the trial record. Records the manifest before each trial starts and keeps the answer key from the subject. |
| **Harness adapter** | Launch the subject’s harness with its configured tools | The Pi adapter is the default and the only one a conforming implementation requires. It loads the selected extensions, records their versions, connects the model to its tools, records exposed tools and any changes to them visible in the session transcript, and archives the session transcript before workspace teardown. Adapters for other harnesses, such as Claude Code or Codex CLI, are optional. Each one declares its supported models, tools, isolation features, usage fields, and transcript contents, and meets the same archival contract. |
| **Sandbox** | Provide a fresh workspace with the trial’s fixtures and enforce access to files, processes, and the network | Stage the fixtures and enforce the framework’s isolation boundary. |
| **Answer grader** | Validate the submission and apply the private answer key | Returns a grade. |
| **Project storage and reporting** | Preserve each trial and compare results across subjects or prompt variants | The engine writes to the project SQLite database and retains large payloads in its file directory. The dashboard reads trial records and follows file references for inspection. |

### Harness extensions

Pi extensions run in the harness process and can register model-callable tools with `pi.registerTool()`. The sandbox applies the trial’s permissions to the harness and its extensions. [Pi extension documentation](https://docs.pi.dev/latest/extensions)

For example, a dodgeball extension could expose `inspect_frame`. Its implementation reads the staged clip with FFmpeg inside the trial.

An optional adapter must expose the same domain tools through its own harness’s mechanism, and a comparison across harnesses records any difference in the tools exposed.

### Assembling a trial

1. **Prepare fixtures.** The engine provisions a fresh sandbox from the selected task, stages the fixtures of the task and the selected prompt variant, and verifies both the effective access policy and the subject’s ability to read the paths named in the selected prompt variant.
2. **Assemble the prompt.** The engine appends the family’s `response_schema` to the selected prompt variant. The subject receives the schema even if no answer key exists.
3. **Launch the subject.** Once the fixtures are ready, the engine launches the harness with native session persistence enabled. At launch, it stores the delivered prompt under the trial ID, alongside the task family version, the task reference, and the prompt variant ID and version.

Domain-specific fixtures, tools, and graders plug into these contracts. A domain author should be able to add a task without changing the engine. Adding an adapter for another harness leaves tasks, graders, and stored records unchanged.

## Generating and validating tasks

1. **Choose a task family.** Use a published family whose goal fits. If there is none, fill in the task family contract and have an approver publish it.
2. **Draft the task.** Record the source of the example and fill in the task contract.
3. **Publish the task version.** An agent typically drafts the task. An approver checks that the draft makes sense, then publishes it. A job can include a published task version before an answer key exists.
4. **Publish the answer key version.** Record acceptable alternatives in the checks. An approver verifies the key against the source material and identifies the task versions it applies to. Each task family, task, or answer key version starts as a draft. Record who published each version and when.

## Task family, task, prompt variant, and answer key contracts

### Task family

| Field | Meaning |
| --- | --- |
| **Identity** | Give the family a stable ID and pin its version. |
| **Goal** | What the subject should bring about, stated independently of any prompt variant. For example, the `annotate-throw` family’s goal is to identify both players, locate them at release, and classify the outcome. |
| **Response schema** | JSON Schema defining required keys, types, allowed values, and units where relevant. The response schema belongs to the family version. Changing it creates a new version under the same ID for the same family. |
| **Check rules** | For each submitted value the answer keys grade, an error measure and a tolerance. They are versioned with the answer keys, not with the family. |

### Task

| Field | Meaning |
| --- | --- |
| **Identity** | Give the task a stable ID that begins with its family’s ID, such as `annotate-throw.clip-a`, and pin its version. Record where it came from. |
| **Task fixtures** | Inputs and setup a correct answer depends on or that every prompt variant should have, including their locations. Every task in a family places its task fixtures at the same locations, so one prompt variant serves them all. |
| **Notes** | Optional text for people, such as what makes the task hard or why it exists. Never shown to the subject and not part of the task version. |

### Prompt variant

A task family has one or more prompt variants. Each has a stable ID, a pinned version, the ID of its one family, wording that gives the relevant fixture paths and how to interpret observations, and any prompt variant fixtures.

### Answer key

A task can have one answer key or none. The key has a task ID, a pinned version, private expected values, and any tolerance overrides. Applied under the family’s check rules, these are its checks. The same answer key version can apply to multiple versions of that task. A key can also record landmarks: private facts about the fixtures that no check uses.

### Task fixtures and prompt variant fixtures

A fixture is a task fixture if the correct answer depends on it, or if every prompt variant should have it. Otherwise it is a prompt variant fixture: one prompt variant adds it to help the subject reach the goal without changing what a correct answer is. When unsure, make it a task fixture.

### JSON submission

Every MVP trial requires one JSON object as the entire final response. The delivered prompt contains the task’s response schema. The engine preserves the final response as received. With a missing final response, Markdown fence, surrounding prose, or malformed JSON, there is no submission. A schema violation makes the submission invalid. Either outcome fails when graded. Validate required keys and types before comparing values. A string such as `"12"` fails a field declared as an integer.

### Answer-key rules

An answer key’s checks follow its family’s check rules. Each check rule names the submitted value it covers, an error measure, and a nonnegative tolerance. The answer key supplies each check’s private expected value and can override its tolerance for that task. The covered value is one field, an array field, or a group of fields that together form one quantity, such as a point. An error measure is a deterministic function of the submitted and expected values that returns one nonnegative number in declared units. A check passes when the error is at most the tolerance. Every required field belongs to at least one check. Exact matching is the default.

- **Exact.** The submitted value equals the expected value. Use this for player IDs, outcome labels, and numbers that must match exactly.
- **Absolute difference.** For one number, the error is the absolute difference between the submitted and expected values in the field’s units. An expected value of 40 with a tolerance of 2 accepts 38 through 42.
- **Relative difference.** For one number, the error is the absolute difference as a percentage of the magnitude of the expected value. An expected value of 40 with a tolerance of 2% accepts 39.2 through 40.8. At an expected value of zero, only zero qualifies. Use an absolute difference if nearby values should pass. For rates, specify whether an allowance is in percentage points or relative percent.
- **Distance.** For numeric vectors of equal length whose components share one unit, the error is the Euclidean distance between the submitted and expected vectors. An expected point of (4.2, 8.4) with a tolerance of 1 accepts any point within 1 unit of it.

A check rule may declare another error measure if it is deterministic, defined in the answer key version, and named in the grade. The grade records each check’s error, tolerance, and result.

### Automatic pass or fail

Pass when the submission satisfies the response schema and every answer-key check passes. Otherwise fail. A trial that ends in an infrastructure failure stays ungraded.

## Isolation

The subject may choose its methods and install and use tools within the sandbox. The sandbox must prevent the subject from accessing private answers, tampering with trial evidence, or escaping it. Give each trial a fresh workspace, clean session, explicit environment, and declared fixtures. State persists across turns within that trial. Keep service credentials, private answer keys, graders, the project database and file directory, and sibling workspaces outside the subject’s control.

Separate the harness’s model connection from tool network access. Enforce scoped service access for every process in the trial. Test each sandbox against restricted files, undeclared services, and prior workspaces. A trial whose policy cannot be enforced is an infrastructure failure. Claims about unseen tasks also require held-out evaluation material.

## Project storage

Each evaluation project has one `evaluations.sqlite` database shared across jobs. The engine owns the database and the adjacent `files/` directory. Both live outside the subject’s workspace. The dashboard reads the same database for comparisons and drill-down.

| Record | One row represents | Core fields |
| --- | --- | --- |
| **`jobs`** | One scheduled evaluation | Job ID, task version and prompt variant selection, subject configuration, trials per task, engine version, status, and start and end times. |
| **`trials`** | One fresh execution | Trial ID, job ID, trial number, task family ID and pinned version, task ID and pinned version, prompt variant ID and version, manifest, exact delivered prompt, transcript file reference, final response, submission when there is one, and execution status and timestamps. |
| **`files`** | One retained file reference | File ID, trial ID, role, relative path under files/, content digest, byte size, and media type. Multiple trials can reference the same underlying file. |
| **`grades`** | One grade | Grade ID, trial ID, answer key version, grader version and settings, time, verdict, and each check’s error, tolerance, and result. |
| **`usage`** | One reported measurement set | Trial ID, measurement scope and optional call ID, native counters, normalized token counts, cost, cost basis, and pricing version where applicable. |

Use ordinary columns for identifiers, versions, verdicts, timestamps, and other fields used to filter or compare trials. Use JSON for task-specific submissions, check results, and provider-native usage payloads. Keep large payloads such as video clips, output files, and bulky tool results in `files/`. Finish writing a file before committing its reference so a reader can open every committed file.

### Writing trials

Create the trial row before launch. When the trial ends, archive the available session transcript before teardown and link it to the trial. Store the final response if present, terminal execution status, and which parts of the trial evidence are missing or partial. The engine coordinates writes across concurrent trials.

The engine saves trial evidence even when no answer key exists. For each completed trial, the grader uses the family version’s response schema and the latest published applicable answer key. If no such key exists, the trial awaits grading. Publishing an answer key version automatically grades or regrades all applicable trials from their saved evidence. Each new grade preserves the previous grades. Infrastructure failures remain ungraded.

## Session and resource record

Link records by trial ID using the [project storage schema](#project-storage). Preserve partial trial evidence on infrastructure failure.

- **Manifest.** Pin the task family ID and the task ID to their versions and pin the prompt variant the same way. Record effective permissions, the base image digest, software and context versions, extensions, exposed tools, and requested and resolved model and effort.
- **Session transcript.** Preserve visible messages and tool calls and results in their original order, including turn and call IDs when available. Record any redactions. Exclude credentials and private reasoning.
- **Usage and cost.** Preserve native input, output, and cache counters at their reported scope, including whether input totals include cached tokens. Leave missing values unknown. Record wall time and tool resources alongside token usage. Label costs as provider-reported or estimated and retain the pricing basis.
- **Results.** Keep the final response, the submission when there is one, and all grades.

## Comparisons

### Dimensions of comparison

A comparison is a matrix within one task family. A dimension of comparison is something varied across trials of one task while everything else is held fixed. The family’s tasks are the rows and the values of one dimension are the columns. The first dimensions are:

- **Subject configuration.** The same task version and prompt variant under different subjects, such as two models or two sets of tools.
- **Prompt variant.** The same task version and subject configuration under different wordings or prompt variant fixtures.
- **Task fixtures.** The same subject configuration under different task fixtures, such as a lower-resolution clip. Changing a task fixture creates a new task version, so this compares versions of one task.

Predeclare tasks, trials, and the primary metric. Compare subjects on the same task versions and prompt variants. Always use the latest published applicable answer key when comparing subjects. Record the baseline subject’s permissions and differences in tools, context, or limits. To test wording, vary only the prompt variant.

## Dodgeball stat tracker

For the task `annotate-throw.clip-a` of the `annotate-throw` family, the engine stages the marked throw at `clip.mp4`, the jersey-to-player mapping at `roster.json`, and the court overlay at `court.png` in a fresh workspace. One of the family’s prompt variants names those paths and asks, “Who threw the ball, who was the intended target, what happened, and where was the thrower at release and the target at arrival?” The family’s `response_schema` field defines the player IDs, outcome label, and positions. All three are task fixtures: the answer key depends on the clip and roster, and every prompt variant gets the court overlay.

A second prompt variant opens with “Annotate the highlighted play for the stat tracker.” before naming the same paths and asking the same question. The engine appends the response schema to the selected variant, verifies that the three files are readable, then launches the subject with the delivered prompt. The subject can then inspect the release and arrival frames for positions and follow the ball through the clip for the outcome.

### Response schema

For this illustrative family, the schema requires six fields and allows no others. `event` is the constant `throw`. `thrower` and `target` are roster ID strings. `outcome` accepts `hit`, `miss`, `catch`, or `block`. `thrower_position` and `target_position` are each an array of two numbers, x then y. On a miss, the target is the player the throw was aimed at.

Positions are court metres on the 9 m by 18 m court and locate the midpoint between the player’s feet. The thrower’s position is taken at ball release. The target’s is taken at the ball’s arrival, or at its closest approach on a miss. On the overhead overlay, the top-left corner is (0, 0), x increases to the right across the court’s width, and y increases downward along its length.

### Example final response

```json
{
  "event": "throw",
  "thrower": "p03",
  "target": "p11",
  "outcome": "miss",
  "thrower_position": [3.0, 6.9],
  "target_position": [6.5, 11.4]
}
```

### Private answer key

In this example, the answer key places `p03` at (2.4, 6.2) in the release frame and `p11` at (6.7, 11.2) at the ball’s closest approach, and labels the outcome `miss`. The family’s check rules match the event, both IDs, and the outcome exactly, and give each position array a distance check with a tolerance of 1 metre.

The response above passes every answer-key check. The thrower’s reported position is about 0.92 m from the expected one, and the target’s is about 0.28 m. Changing only the thrower’s x to 3.2 puts that position about 1.06 m away, which produces a schema-valid response that fails the answer key. Returning `"3.0"` for that coordinate instead fails schema validation before the position comparison.

## Future extensions

The current framework leaves out the following. Each could be added later. The wording in this section has not been checked for consistency with the glossary.

- **Session grader.** An agentic grader that reads the session transcript after a trial and returns an integrity grade, with flags for unavailable tools and suspicious installations.
- **Independent observations.** Records of what happened in a trial, made by components outside the subject’s control. They would let integrity be checked against more than the session transcript.
- **Package proxy.** A component that routes every software download in a trial and records exactly what was served.
- **Tool broker.** A component that mediates the subject’s calls to outside services. It would let a task require an action on a service and confirm that the action happened.
- **Output-file checks.** Answer-key checks that cover files the subject produced, not only submitted values.
- **Cancellation.** Stopping a trial or job before it ends, and a rule for whether a cancelled trial is graded.
- **Retry.** An automatic replacement, within the same job, for a trial lost to an infrastructure failure.
- **Budgets.** Limits on the tokens, time, or cost of a trial, and a rule for grading a trial that exhausts them.
- **Incomplete transcripts.** A rule for trials whose session transcript is missing entries.
- **Annotations.** A person’s recorded note on a trial, such as labelling a subject error, an infrastructure problem, or a grading defect, kept alongside the original grade.
- **Live fixtures.** Fixtures drawn from data that changes over time, with a schedule for rechecking the answer key.
- **Follow-up messages.** Delivered prompts of more than one message, so the engine can continue a conversation with the subject during a trial.
- **Provider.** A subject configuration attribute naming the service that hosts the model. It would let hosts of the same open-weight model be compared deliberately, since they can differ in quantization and defaults.

<!-- glossary:start -->
## Glossary

### Versioning

- **Persistent ID**: A stable identifier for the same entity across all its versions. For example, `annotate-throw.clip-a` identifies the task that asks for the players, positions, and outcome of the marked throw in one clip. The task keeps that ID when its answer key changes. Retired IDs stay reserved.
- **Version**: A fixed snapshot of an entity at a particular point in its history. For tasks, prompt variants, and answer keys, the framework uses a SHA-256 digest of the entity’s content as the version identifier, so an entity has a version as soon as it is saved. For example, `annotate-throw.clip-a` at `8f3c2a1…` (an illustrative, abbreviated digest) refers to the task with that content. If a later change corrects only its answer key, the new digest identifies a new answer key version. The task version stays the same.

### Task

- **Task family**: A versioned definition of a goal and a response schema, shared by every task that pursues that goal. The family also holds its prompt variants and check rules, which are versioned apart from it. Changing the goal or the response schema creates a new family version and leaves the task versions unchanged. For example, `annotate-throw` is the family of tasks that each ask for the players, positions, and outcome of one marked throw.
- **Task**: A versioned definition of the task fixtures for one instance of a task family’s goal. It belongs to exactly one family. The subject sees one of the family’s prompt variants, the family’s response schema, and the fixtures. A different clip makes a different task. An adjusted copy of the same clip makes a new version of the same task.
- **Goal**: The task family field that states what the subject should bring about, independent of how any prompt variant words it.
- **Fixtures**: The fixed inputs and setup placed in the workspace before a trial begins. Each is either a task fixture or a prompt variant fixture.
- **Task fixtures**: The fixtures a correct answer depends on, plus any that every prompt variant should have. They belong to the task version, and changing one creates a new task version. For the task `annotate-throw.clip-a`, the clip, the roster, and the court overlay.
- **Response schema**: The task family field that defines the JSON object the subject must return.
- **Task notes**: Text about a task for the people who read it, such as why its fixtures are hard. The subject never sees the notes. They are not part of the task version, so changing them creates no new version and needs no publication.
- **Draft**: A task family version, task version, or answer key version that no approver has published.
- **Publication**: An approver’s recorded approval of one task family version, one task version, or one answer key version.
- **Approver**: The person who checks that a draft task family or task makes sense or that a draft answer key is correct, then publishes it.

### Prompt

- **Prompt variant**: One versioned wording of a task family’s goal and any prompt variant fixtures that go with it, with its own persistent ID. It belongs to exactly one task family, and a family has one or more. Every task in the family can run under it. The same text under another family is a different prompt variant. Changing a prompt variant creates a new version of that variant and leaves the family version and the task versions unchanged. A prompt variant version needs no publication.
- **Prompt variant fixtures**: The fixtures one prompt variant adds to help the subject reach the goal without changing what a correct answer is. They belong to the prompt variant, and changing one creates a new version of that variant and leaves the task version unchanged.
- **Delivered prompt**: The exact message the evaluation engine sends to the subject at the start of a trial: the selected prompt variant followed by the response schema.

### Answer key

- **Answer key**: An independently versioned set of checks for one task: the family’s check rules, the task’s private expected values, and any tolerance overrides for that task. A task has at most one answer key. The answer grader applies these checks to a submission. Changing a check rule creates a new version of every answer key in the family. Changing the answer key leaves the family version and the task version unchanged. Changing the task does not necessarily require changing the answer key. The subject never sees the answer key.
- **Check rule**: One grading rule a task family sets for all its tasks: the submitted value it covers, an error measure, and a tolerance. For example, the `annotate-throw` family requires each submitted position to lie within 1 metre of the expected one, measured as a distance.
- **Check**: One check rule applied to one task: the submitted value it covers, its private expected value, an error measure, and a tolerance. The tolerance is the check rule’s unless the task’s answer key overrides it. It passes when the error is at most the tolerance.
- **Landmark**: A private fact about the fixtures that an answer key records and no check uses, such as a moment a subject is likely to mistake for an answer. Landmarks are shown to the approver and beside a trial under review. They change no grade.

### Subject

- **Model**: A language model on its own, apart from the program that runs it.
- **Harness**: The program that runs a model in a loop and exposes tools to it.
- **Agent**: A model running in a harness with tools. The framework contains more than one agent: the subject, and usually whatever drafts a task. Each is called by its role, and “agent” names only the general category.
- **Subject**: The agent being evaluated.
- **Subject configuration**: The model, harness, extensions, and reasoning effort that identify a subject. Two subjects with different extensions are different subjects. Permissions are a condition of a job, not part of the subject configuration.

### Trials and jobs

- **Trial**: One execution of a subject on one task version, under one version of its task family, using one version of one of the family’s prompt variants. Each trial starts fresh with the fixtures of its task version and prompt variant. Repeated trials of a task in a job use the same task version, subject configuration, and tool permissions.
- **Job**: A collection of trials for a specified subject configuration and selection of task versions. The job setting **trials per task** specifies how many fresh trials to schedule for each selected task under each selected prompt variant.

### Isolation

- **Sandbox**: The sealed place one trial runs in, which enforces what the subject can reach.
- **Workspace**: The directory inside the sandbox where the fixtures are placed and the subject works.

### Trial records

- **Manifest**: The conditions a trial ran under, recorded before it starts: the task family version, task version, prompt variant version, subject configuration, and permissions.
- **Trial evidence**: What is kept from one trial after its workspace is destroyed: the session transcript, the final response, and the artifacts. The answer grader reads only this.
- **Artifact**: Any file the subject creates or modifies during a trial, including intermediate and temporary files.
- **Session transcript**: The harness’s own record of the messages, tool calls, and tool results in a trial.
- **Usage**: The resources a trial consumed: tokens, cost, and wall time. It is not trial evidence.

### Response

- **Final response**: The exact text of the subject’s last message, kept as received. It can be missing.
- **Submission**: The final response read as a single JSON object. There is no submission when the final response is anything other than exactly one JSON object. A submission that violates the response schema is an invalid submission.

### Grading

- **Grade**: The result of grading one trial with one answer key version. It records the answer key version, the grader version and settings, the verdict, and each check’s error, tolerance, and result. A trial can have multiple grades.
- **Regrade**: To grade an existing trial again using its retained trial evidence. Regrading creates a new grade and preserves all previous grades. It does not execute the subject again.
- **Verdict**: The pass or fail result in a grade.
- **Infrastructure failure**: A trial that could not run properly for a reason outside the subject’s doing, such as a provider outage.
- **Ungraded**: Having no grade under the selected answer key version. A trial may be awaiting grading or may have ended in an infrastructure failure. Ungraded trials are left out of the pass rate.
- **Pass rate**: Passed trials divided by graded trials under the selected answer key version. Each trial counts once.
<!-- glossary:end -->
