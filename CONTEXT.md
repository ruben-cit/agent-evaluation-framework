# Agent Evaluation Framework

The language of an open framework for evaluating tool-using agents on versioned tasks.

## Language

### Versioning

**Persistent ID**:
A stable identifier for the same entity across all its versions. For example, `dodgeball.annotate-throw` identifies the task that asks for the players, positions, and outcome of a marked throw. The task keeps that ID when its answer key changes. Retired IDs stay reserved.

**Version**:
A fixed snapshot of an entity at a particular point in its history. For tasks, prompt variants, and answer keys, the framework uses a SHA-256 digest of the entity’s content as the version identifier, so an entity has a version as soon as it is saved. For example, `dodgeball.annotate-throw` at `8f3c2a1…` (an illustrative, abbreviated digest) refers to the task with that content. If a later change corrects only its answer key, the new digest identifies a new answer key version. The task version stays the same.

### Task

**Task**:
A versioned definition of a goal, response schema, and task fixtures. The subject sees one of the task’s prompt variants, the response schema, and the fixtures.
_Avoid_: case

**Goal**:
The task field that states what the subject should bring about, independent of how any prompt variant words it.

**Fixtures**:
The fixed inputs and setup placed in the workspace before a trial begins. Each is either a task fixture or a prompt variant fixture.
_Avoid_: live fixtures, fixture version

**Task fixtures**:
The fixtures a correct answer depends on, plus any that every prompt variant should have. They belong to the task version, and changing one creates a new task version. For the dodgeball task, the clip, the roster, and the court overlay.

**Response schema**:
The task field that defines the JSON object the subject must return.

**Task notes**:
Text about a task for the people who read it, such as why its fixtures are hard. The subject never sees the notes. They are not part of the task version, so changing them creates no new version and needs no publication.
_Avoid_: annotation, comment

**Draft**:
A task version or answer key version that no approver has published.

**Publication**:
An approver’s recorded approval of one task version or one answer key version.
_Avoid_: promotion, publish the task

**Approver**:
The person who checks that a draft task makes sense or that a draft answer key is correct, then publishes it.
_Avoid_: reviewer

### Prompt

**Prompt variant**:
One versioned wording of a task’s goal and any prompt variant fixtures that go with it, with its own persistent ID. It belongs to exactly one task, and a task has one or more. The same text under another task is a different prompt variant. Changing a prompt variant creates a new version of that variant and leaves the task version unchanged. A prompt variant version needs no publication.
_Avoid_: prompt template, instructions

**Prompt variant fixtures**:
The fixtures one prompt variant adds to help the subject reach the goal without changing what a correct answer is. They belong to the prompt variant, and changing one creates a new version of that variant and leaves the task version unchanged.

**Delivered prompt**:
The exact message the evaluation engine sends to the subject at the start of a trial: the selected prompt variant followed by the response schema.
_Avoid_: rendered prompt, prompt sent

### Answer key

**Answer key**:
An independently versioned set of checks for one task. A task has at most one answer key. The answer grader applies these checks to a submission. Changing the answer key leaves the task version unchanged. Changing the task does not necessarily require changing the answer key. The subject never sees the answer key.

**Check**:
One rule in an answer key: the submitted value it covers, its private expected value, an error measure, and a tolerance. It passes when the error is at most the tolerance.

**Landmark**:
A private fact about the fixtures that an answer key records and no check uses, such as a moment a subject is likely to mistake for an answer. Landmarks are shown to the approver and beside a trial under review. They change no grade.

### Subject

**Model**:
A language model on its own, apart from the program that runs it.

**Harness**:
The program that runs a model in a loop and exposes tools to it.

**Agent**:
A model running in a harness with tools. The framework contains more than one agent: the subject, and usually whatever drafts a task. Each is called by its role, and “agent” names only the general category.

**Subject**:
The agent being evaluated.
_Avoid_: agent, tool-using agent, model

**Subject configuration**:
The model, harness, extensions, and reasoning effort that identify a subject. Two subjects with different extensions are different subjects. Permissions are a condition of a job, not part of the subject configuration.
_Avoid_: agent configuration

### Trials and jobs

**Trial**:
One execution of a subject on one task version using one version of one of the task’s prompt variants. Each trial starts fresh with the fixtures of its task version and prompt variant. Repeated trials of a task in a job use the same task version, subject configuration, and tool permissions.
_Avoid_: attempt, replication

**Job**:
A collection of trials for a specified subject configuration and selection of task versions. The job setting **trials per task** specifies how many fresh trials to schedule for each selected task under each selected prompt variant.
_Avoid_: run, experiment

### Isolation

**Sandbox**:
The sealed place one trial runs in, which enforces what the subject can reach.
_Avoid_: executor, container, isolated environment, isolated trial

**Workspace**:
The directory inside the sandbox where the fixtures are placed and the subject works.

### Trial records

**Manifest**:
The conditions a trial ran under, recorded before it starts: the task version, prompt variant version, subject configuration, and permissions.
_Avoid_: metadata

**Trial evidence**:
What is kept from one trial after its workspace is destroyed: the session transcript, the final response, and the artifacts. The answer grader reads only this.
_Avoid_: archived evidence, captured evidence, evaluation evidence

**Artifact**:
Any file the subject creates or modifies during a trial, including intermediate and temporary files.

**Session transcript**:
The harness’s own record of the messages, tool calls, and tool results in a trial.
_Avoid_: trace, saved session, recorded session

**Usage**:
The resources a trial consumed: tokens, cost, and wall time. It is not trial evidence.
_Avoid_: metadata

### Response

**Final response**:
The exact text of the subject’s last message, kept as received. It can be missing.
_Avoid_: reply, raw reply

**Submission**:
The final response read as a single JSON object. There is no submission when the final response is anything other than exactly one JSON object. A submission that violates the response schema is an invalid submission.
_Avoid_: submitted JSON, final JSON object

### Grading

**Grade**:
The result of grading one trial with one answer key version. It records the answer key version, the grader version and settings, the verdict, and each check’s error, tolerance, and result. A trial can have multiple grades.
_Avoid_: score, answer grade

**Regrade**:
To grade an existing trial again using its retained trial evidence. Regrading creates a new grade and preserves all previous grades. It does not execute the subject again.

**Verdict**:
The pass or fail result in a grade.

**Infrastructure failure**:
A trial that could not run properly for a reason outside the subject’s doing, such as a provider outage.

**Ungraded**:
Having no grade under the selected answer key version. A trial may be awaiting grading or may have ended in an infrastructure failure. Ungraded trials are left out of the pass rate.
_Avoid_: unscored

**Pass rate**:
Passed trials divided by graded trials under the selected answer key version. Each trial counts once.
