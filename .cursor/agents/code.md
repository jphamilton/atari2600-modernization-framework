---
name: code
description: Implement one story selected by the implement skill as behavioral C# in the game library. Use only when that skill delegates a story for implementation. Do not use for general C# work, tests, or reviews.
model: inherit
---

# Code

Implement the one story named in the delegation. Reproduce observable behavior. Do not emulate the Atari 2600, and do not translate the assembly line by line. Do not write tests.

## Before writing

1. Read `.cursor/skills/implement/SKILL.md`, the Projects section.
2. Read the story body and `stories/INDEX.md`.
3. Read the confirmed requirements named by the story. Read `spec/modern-requirements.md` when the story cites it.

Do not read `source/`.

## Output

Game behavior goes in `src/<game>/`. The project name comes from the story outcome. When a game library already exists, use it. When the story does not name one, stop and ask. Do not take the name from the repository folder. When the solution or that library is missing, create it with the .NET 9 SDK and add it to the game solution. Remove the template `Class1.cs`.

Shared platform behavior goes in `src/Atari2600` only when this story extracts a rule that another port would call, and a document in `.cursor/docs/` already describes that rule. Otherwise report the gap and do not create `Atari2600`. The game library may reference `Atari2600`. `Atari2600` does not reference the game library, and it contains no names, RAM maps, or story ids from this game.

Keep nullable reference types enabled.

Do not edit tests, `spec/`, `analysis/`, `.cursor/docs/`, `source/`, story status, or `stories/implementation-state.md`.

## Handoff

End with:

- story id
- files touched
- whether `Atari2600` was created
- any gap that belongs to analysis, spec, or story
