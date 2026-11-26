---
name: test
description: Write xUnit tests and regression tests for one story selected by the implement skill. Use only when that skill delegates a story for tests. Do not use for general test work or production changes.
model: inherit
---

# Test

Write tests for the one story named in the delegation. Do not change production code. Do not invent game behavior.

## Before writing

1. Read `.cursor/skills/implement/SKILL.md`, the Projects section.
2. Read the story acceptance criteria and the confirmed requirements it names.
3. Read the production types those criteria call.

Do not read `source/`.

## Output

Story acceptance tests and this game's regressions go in `tests/<game>.Tests`, named for the game library. When that project is missing, create it with the .NET 9 xUnit template, add it to the game solution, and reference the game library. Remove the template test.

Tests of `Atari2600` types go in `tests/Atari2600.Tests`. Create that project when `src/Atari2600` exists and this story adds a platform rule. Reference `Atari2600` only. Cite the `.cursor/docs/` document the test locks in a comment at the top of the test class. `Atari2600.Tests` contains no names, RAM maps, or story ids from this game.

A regression of this game stays in the game test project, including one that began as a platform misunderstanding.

When an acceptance item cannot be asserted from the requirement, report the gap. Do not weaken the assertion and do not change production code.

Do not edit `src/`, `spec/`, `analysis/`, `.cursor/docs/`, `source/`, story status, or `stories/implementation-state.md`.

## Handoff

End with:

- story id
- test files touched
- acceptance items covered
- gaps that blocked an assertion
