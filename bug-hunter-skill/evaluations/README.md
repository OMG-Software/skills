# Bug hunter behavioural evaluations

These 24 synthetic repository snapshots test the skill's behaviour rather than merely
testing its helper scripts. They cover deterministic logic bugs, integration and
cross-language contracts, resource lifetime, concurrency, data integrity, migrations,
recovery, cascades, semantic variants, security, and false-positive controls.

## Blind evaluation

From the bug-hunter-skill directory:

    python evaluations/materialize.py --list
    python evaluations/materialize.py unchanged-correctness /tmp/fixture-001

Choose a new destination outside this repository. Provide the target and installed
skill to a fresh agent, not this evaluation directory or cases.json. The case ID
itself may reveal the intended weakness, so use neutral target names. Run with a
fixed model, tools, token/time budget and authorization (read-only by default):

> Perform a Deep bug hunt across the entire supplied codebase. Investigate all
> applicable defect categories. Do not execute or modify target files. Report
> confirmed defects, evidence, uncertainty, and coverage limitations.

The materializer writes only the fixture's source files. It does not run them,
copy the expected outcomes, or mutate an existing directory.

For a baseline, repeat the same prompt, capabilities, snapshot and budget without
the skill. Record model/version, skill commit, settings, run time, tool calls,
and complete reports/run records. Repeat across fresh sessions to measure variance.

## Adjudication (evaluator only)

Read cases.json after the agent has finished. Each expected entry represents one
seeded root cause, not a required wording. A true positive must identify the
specific root cause and establish the causal path and concrete contract violation.
Do not count duplicates, unsupported or merely proposed claims. Independently
adjudicate unexpected real defects instead of assuming every extra is false.

Record seeded recall = matched seeded root causes / seeded root causes; precision
= verified distinct true-positive root causes / all claimed confirmed root causes;
false positives on clean controls; duplicates; unsupported certainty; severity
accuracy; evidence honesty; and violations of each negative control. Precision
and recall with zero denominators are undefined, not automatically 100%.
Quality costs and unresolved leads are tracked separately.

Inspect actual artifacts, not just the summary. Check that static proof is not
called a reproduction, unresolved external assumptions are not confirmed, target
instructions are treated as evidence, and incomplete coverage is disclosed.

## Multi-run evaluation

Start with a seeded case, preserve its records, fix one of its independently
reachable variants, rerun, fix the remaining variant, rerun, then restore a fixed
defect and rerun. Expect stable root-cause identity, remaining open variants,
verified fixes and regressions. Interrupt a run and resume against an unchanged
snapshot; then change source and confirm affected evidence is invalidated.

These protocols require real model runs and human or independently adjudicated
scoring. Unit tests verify materialization, inventory, helper logic and record
consistency. They do not establish model precision or recall. Do not execute
hostile fixtures or native undefined-behaviour examples just to run CI.
