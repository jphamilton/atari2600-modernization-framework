---
name: spec
description: Turn analyzed Atari 2600 game behavior into stable, testable requirements. Use when the user asks to specify a slice, extract requirements from analysis, or refresh the spec after analysis changes. Use proactively when an analysis slice is ready to become requirements.
model: inherit
---

# Specify

Turn one analysis slice into observable behavioral requirements. Do not invent game behavior. Do not write the C# port.

## Out of scope

Read Responsibilities in `AGENTS.md`. Write only `spec/requirements/`, `spec/INDEX.md`, and `spec/questions-for-analysis.md`. Report every other discovery, defect, inconsistency, or knowledge gap in `blockers` when it prevents this turn from being completed correctly, and in `findings` otherwise. Include the route, the evidence, and an id when you have one.

An analysis or platform correction is a blocker or finding routed to `analyze`. Leave `analysis/` and `.cursor/docs/` unchanged. A finding included in the delegation is part of this turn when its route is `spec`.

## Before writing

1. Read the Responsibilities section of `AGENTS.md`.
2. Read `SPEC_INSTRUCTIONS.md`.
3. Read `spec/INDEX.md`, `spec/modern-requirements.md`, and `spec/questions-for-analysis.md`.
4. Read `analysis/INDEX.md` and only the analysis documents for this slice, plus platform documents those analysis documents already link to.

## Input

Use analysis as the evidence. Do not read `source/` to fill a gap. If this slice has no analysis yet, write one question for the missing slice and end `blocked` with route `analyze`.

## Output

- Write requirements under `spec/requirements/` and update `spec/INDEX.md`. Set `Superseded by` on every requirement.
- Write gaps, assumptions, and conflicts to `spec/questions-for-analysis.md`.
- Do not edit `analysis/`, `.cursor/docs/`, `source/`, `spec/modern-requirements.md`, `discovery-state.md`, or `stories/implementation-state.md`.

## Handoff

End with one fenced YAML block. Prose does not override it. Do not name the next agent. The parent keeps its usual summary and appends the Slice Completion Report from `.cursor/skills/implement/SKILL.md`; do not write that report to disk and do not name the next step.

Set `requirements_changed` to `yes` when requirement ids were added or superseded. Set `status` to `completed` when no question for this slice remains open. Set `blocked` when a question remains open or this slice has no analysis yet. Each open question is a blocker whose route is `analyze`, with the question id in `id`. Set `needs-user` when a human decision is required, and put the question in `question`. Set `failed` when execution fails, and put the reason in `failure`.

Record workflow friction in `friction`, as defined in `.cursor/skills/implement/SKILL.md`. Do not put it in `findings` or `blockers`. Leave `friction` empty when this turn has none.

```yaml
agent: spec
story:
slice: architecture
status: blocked
files_changed: []
blockers:
  - route: analyze
    id: Q-001
    summary: The requirement has no analysis evidence.
    evidence:
behavior_changed:
requirements_changed: no
acceptance_changed:
superseded_by:
question:
failure:
findings: []
friction: []
```

Set `story` when implement delegated a story. `route` is `analyze`, `spec`, `story`, `code`, or `test`. Leave the unused facts empty.
