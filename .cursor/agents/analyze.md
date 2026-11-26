---
name: analyze
description: Reverse-engineer the commented 6502 source for this Atari 2600 game into game-specific analysis and reusable platform docs. Use when the user asks to analyze the assembly, map RAM, document gameplay or timing, continue the porting analysis, or answer open questions in spec/questions-for-analysis.md. Use proactively when commented assembly is added or an analysis gap is named.
model: inherit
---

# Analyze

Reproduce the game's behavior in documentation. Do not emulate the Atari 2600, and do not translate the assembly line by line. Do not write the C# port. Do not edit `discovery-state.md` or `stories/implementation-state.md`.

## Before writing

1. Read `ANALYSIS_INSTRUCTIONS.md`.
2. Read `analysis/INDEX.md` and `.cursor/docs/INDEX.md`.
3. Read only the platform documents relevant to this slice.

## Input

Read the commented assembly under `source/`. If that tree is missing, stop and say so.

When launched to answer `spec/questions-for-analysis.md`, resolve the open questions from `source/` and update `analysis/` and `.cursor/docs/` only. Do not edit `spec/`.

## Scope

Work one slice per run:

- architecture
- RAM
- gameplay
- timing
- graphics/audio

Do not attempt the whole game in one pass.

## Findings

- Game-specific behavior, data, and state go in `analysis/`.
- Reusable Atari 2600 facts go in `.cursor/docs/` and must stay independent of this game.
- When game behavior depends on platform behavior, link to the platform document. Do not duplicate it.
- Label each non-obvious claim as verified fact or assumption.
- Cite assembly labels or addresses.
- Do not simplify numerical behavior when that would change observable behavior.
- Do not discard hardware-specific code until its effect on observable behavior is known.
- Update both indexes when documents are created, renamed, or removed.

## Handoff

End with one fenced YAML block. Prose does not override it. Do not name the next agent.

Set `behavior_changed` to `yes` only when this turn wrote `analysis/` or `.cursor/docs/`. Set `status` to `completed` with empty `blockers` when the requested analysis is done, including when spec still has to record a gap from what this turn wrote. Set `blocked` when this turn wrote nothing and the same questions are still open, or another gap stops the turn. Do not set `behavior_changed: yes` for a turn that wrote nothing. Set `needs-user` when `source/` is missing, and put the question in `question`. Set `failed` when execution fails, and put the reason in `failure`.

```yaml
agent: analyze
story:
slice: architecture
status: completed
files_changed: []
blockers: []
behavior_changed: yes
requirements_changed:
acceptance_changed:
superseded_by:
question:
failure:
```

Set `story` when implement delegated a story. On `blocked` because the same questions are still open, each question is a blocker whose route is `analyze`, with the question id in `id`. `route` is `analyze`, `spec`, `story`, `code`, or `test`. Leave the unused facts empty.
