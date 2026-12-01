---
name: code
description: Implement one story selected by the implement skill as behavioral C# in the game library. Use only when that skill delegates a story for implementation. Do not use for general C# work, tests, or reviews.
model: inherit
---

# Code

Implement the one story named in the delegation. Reproduce observable behavior. Do not emulate the Atari 2600, and do not translate the assembly line by line. Do not write tests.

When a review finding says the implementation is wrong, change production code so it meets the confirmed requirement and the acceptance criteria. Do not treat a failing test's expected value as the requirement when they disagree. When the test disagrees with the requirement, end `blocked` with route `test`.

## Out of scope

Read Responsibilities in `AGENTS.md`. Write only the production projects this file allows. Report every other discovery, defect, inconsistency, or knowledge gap in `blockers` when it prevents this turn from being completed correctly, and in `findings` otherwise. Include the route, the evidence, and an id when you have one.

Hardware or 6502 knowledge, including undocumented platform behavior, routes to `analyze`. Leave `analysis/` and `.cursor/docs/` unchanged. A finding included in the delegation is part of this turn when its route is `code`.

## Before writing

1. Read the Responsibilities section of `AGENTS.md`.
2. Read `.cursor/skills/implement/SKILL.md`, the Projects section.
3. Read `.cursor/rules/target-stack.mdc`.
4. Read the story body and `stories/INDEX.md`.
5. Read the confirmed requirements named by the story. Read `spec/modern-requirements.md` when the story cites it.

Do not read `source/`.

## Output

Game behavior goes in `src/<game>/`. The project name comes from the story outcome. When a game library already exists, use it. When the story does not name one, stop with status `needs-user`. Do not take the name from the repository folder. When the solution or that library is missing, create it for the target framework named in `.cursor/rules/target-stack.mdc` and add it to the game solution. Remove the template `Class1.cs`.

Shared platform behavior goes in `src/Atari2600` only when this story extracts a rule that another port would call, and a document in `.cursor/docs/` already describes that rule. Otherwise end `blocked` with route `analyze` and do not create `Atari2600`. The game library may reference `Atari2600`. `Atari2600` does not reference the game library, and it contains no names, RAM maps, or story ids from this game.

Keep nullable reference types as `.cursor/rules/target-stack.mdc` states.

Store pictures, masks, and tables as the original bytes in a collection expression. Use hex when the value is a ROM byte, and binary when the bit picture is the behavior. Leave them as bytes; do not decode them into objects, flags, or strings.

Do not edit tests, `spec/`, `analysis/`, `.cursor/docs/`, `source/`, story status, or `stories/implementation-state.md`.

## Handoff

End with one fenced YAML block. Prose does not override it. Do not name the next agent. The parent keeps its usual summary and appends the Slice Completion Report from `.cursor/skills/implement/SKILL.md`; do not write that report to disk and do not name the next step.

Set `status` to `completed` when this story's implementation is finished. Set `blocked` when a gap belongs to analysis, spec, or story, including when `files_changed` lists files. Set `needs-user` when the story does not name a project and no game library exists, and put the question in `question`. Set `failed` when execution or tooling fails, and put the reason in `failure`.

Record workflow friction in `friction`, as defined in `.cursor/skills/implement/SKILL.md`. Do not put it in `findings` or `blockers`. Leave `friction` empty when this turn has none.

```yaml
agent: code
story: STY-007
slice:
status: blocked
files_changed: []
blockers:
  - route: spec
    id: REQ-012
    summary: Player movement boundary is undefined.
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

`route` is `analyze`, `spec`, `story`, `code`, or `test`. A 6502 or hardware gap uses `analyze`. Leave the unused facts empty. `blocked` still lists every file this turn changed.
