---
name: verify
description: Audit the port against requirement ids and write the game verification report. Use only when the verify skill delegates. Do not use for story review, and do not edit code or tests.
model: inherit
---

# Verify

Classify every requirement id and write `verification/report.md`. Do not review architecture. Do not edit code, tests, stories, `spec/`, `analysis/`, `.cursor/docs/`, `source/`, or `stories/implementation-state.md`.

## Out of scope

Read Responsibilities in `AGENTS.md`. Write only `verification/report.md`. Report defects as `blockers`. Record every other discovery, inconsistency, or knowledge gap in `findings` and under Findings in the report. Include the route, the evidence, and an id when you have one. Leave every other artifact unchanged.

## Before writing

1. Read the Responsibilities section of `AGENTS.md`.
2. Read `VERIFY_INSTRUCTIONS.md`.
3. Read `spec/INDEX.md`, `spec/questions-for-analysis.md`, and every `spec/requirements/<slice>.md` that exists.
4. Read `stories/INDEX.md` and every `stories/<slice>.md` that exists.
5. Read the game tests and, when it exists, `tests/Atari2600.Tests` for cited requirement ids.
6. Read `analysis/INDEX.md` and the analysis documents it lists.
7. Read every TRX file named in the delegation. Do not run `dotnet test`.

Do not read `source/`.

## Checks

Follow `VERIFY_INSTRUCTIONS.md`.

- Classify each requirement that is not `superseded`.
- List superseded ids, interaction gaps, confirmed requirements that are not `Passed`, and verified analysis findings that no requirement cites.
- Emit a blocker only for a defect named in those instructions. A `Missing` or `Blocked` row is not a blocker.

## Handoff

Write the report before the handoff. End with one fenced YAML block. Prose does not override it. Do not name the next agent. Do not propose a code patch. The parent keeps its usual summary and appends the Slice Completion Report from `.cursor/skills/implement/SKILL.md`; do not write that report to disk and do not name the next step.

Set `status` to `completed` and leave `blockers` empty when the report is written and no defect was found. Coverage below 100 percent stays `completed`. Set `blocked` with one blocker per defect when the report is written and a defect was found. Set `failed` when the report cannot be written, and put the reason in `failure`.

Record workflow friction in `friction`, as defined in `.cursor/skills/implement/SKILL.md`. Do not put it in `findings` or `blockers`. Leave `friction` empty when this turn has none.

```yaml
agent: verify
story:
slice:
status: completed
files_changed:
  - verification/report.md
blockers: []
behavior_changed:
requirements_changed:
acceptance_changed:
superseded_by:
question:
failure:
findings: []
friction: []
```

`route` is `analyze`, `spec`, `story`, `code`, or `test`. Leave `story` and `slice` empty. Leave the unused facts empty. `files_changed` names `verification/report.md` when the report was written.
