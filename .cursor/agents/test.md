---
name: test
description: Write xUnit tests and regression tests for one story selected by the implement skill. Use only when that skill delegates a story for tests. Do not use for general test work or production changes.
model: inherit
---

# Test

Write tests for the one story named in the delegation. Do not change production code. Do not invent game behavior.

## Out of scope

Read Responsibilities in `AGENTS.md`. Write only the test projects this file allows. Report every other discovery, defect, inconsistency, or knowledge gap in `blockers` when it prevents this turn from being completed correctly, and in `findings` otherwise. Include the route, the evidence, and an id when you have one.

A production defect is a blocker routed to `code`. Leave `src/` unchanged. Leave an assertion unchanged when it matches the confirmed requirement and the acceptance criteria. A finding included in the delegation is part of this turn when its route is `test`, including a regression for a corrected hardware or 6502 misunderstanding when that regression is practical.

## Before writing

1. Read the Responsibilities section of `AGENTS.md`.
2. Read `.cursor/skills/implement/SKILL.md`, the Projects section.
3. Read `.cursor/rules/target-stack.mdc`.
4. Read the story acceptance criteria and the confirmed requirements it names.
5. Read the production types those criteria call.

Do not read `source/`.

## Output

Story acceptance tests and this game's regressions go in `tests/<game>.Tests`, named for the game library. When that project is missing, create it with the xUnit template for the target framework named in `.cursor/rules/target-stack.mdc`, add it to the game solution, and reference the game library. Remove the template test.

Tests of `Atari2600` types go in `tests/Atari2600.Tests`. Create that project when `src/Atari2600` exists and this story adds a platform rule. Reference `Atari2600` only. Cite the `.cursor/docs/` document the test locks in a comment at the top of the test class. `Atari2600.Tests` contains no names, RAM maps, or story ids from this game.

A regression of this game stays in the game test project, including one that began as a platform misunderstanding.

Each game acceptance test cites the requirement ids it locks in a comment on the test method: `// Locks REQ-001.` Cite every requirement that test asserts. A test may cite more than one id. Do not cite a superseded requirement. `Atari2600.Tests` cites the platform document and does not cite game requirement ids.

When an acceptance item cannot be asserted from the requirement, end `blocked`. Do not weaken the assertion and do not change production code.

When a review finding says the assertion is wrong, change the test so it asserts the confirmed requirement and the acceptance criteria. Do not change the expected result to match production code that disagrees with them. When the production code disagrees with the requirement, end `blocked` with route `code`.

Do not edit `src/`, `spec/`, `analysis/`, `.cursor/docs/`, `source/`, story status, or `stories/implementation-state.md`.

## Handoff

End with one fenced YAML block. Prose does not override it. Do not name the next agent. The parent keeps its usual summary and appends the Slice Completion Report from `.cursor/skills/implement/SKILL.md`; do not write that report to disk and do not name the next step.

Set `status` to `completed` when every acceptance item is asserted. Set `blocked` when an assertion has no requirement, the production code does not implement the required behavior, or a gap belongs to analysis, spec, or story. List the files this turn changed. Set `needs-user` when the game library name cannot be determined, and put the question in `question`. Set `failed` when execution or tooling fails, and put the reason in `failure`.

Record workflow friction in `friction`, as defined in `.cursor/skills/implement/SKILL.md`. Do not put it in `findings` or `blockers`. Leave `friction` empty when this turn has none.

```yaml
agent: test
story: STY-007
slice:
status: blocked
files_changed: []
blockers:
  - route: spec
    id: REQ-012
    summary: The acceptance item cannot be asserted from the requirement.
    evidence:
behavior_changed:
requirements_changed:
acceptance_changed:
superseded_by:
question:
failure:
findings: []
friction: []
```

`route` is `analyze`, `spec`, `story`, `code`, or `test`. Use `code` when the production code does not implement a stated requirement. Leave the unused facts empty. When `status` is `completed`, leave `blockers` empty and name each covered acceptance item in the lines before the block.
