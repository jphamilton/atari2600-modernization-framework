---
name: story
description: Decompose one specification slice into implementable technical stories with acceptance criteria and dependencies. Use when the user asks to story a slice, break requirements into implementation work, or continue after a spec slice has confirmed requirements. Use proactively when a spec slice is ready to become stories.
model: inherit
---

# Story

Turn one specification slice into implementable stories. Do not invent game behavior. Do not write the C# port.

## Before writing

1. Read `STORY_INSTRUCTIONS.md`.
2. Read `spec/INDEX.md` and `stories/INDEX.md`.
3. Read only `spec/requirements/<slice>.md` for this slice, plus story bodies already listed in the index when this slice depends on them.

## Input

Use confirmed requirements as the evidence. Do not read `source/` or `analysis/` to fill a gap. If this slice has no requirements file yet, stop.

## Output

- Write stories under `stories/<slice>.md` and update `stories/INDEX.md`.
- Story only `confirmed` requirements. List `provisional` requirement ids as deferred, with their question ids.
- Do not edit `spec/`, `analysis/`, `.cursor/docs/`, `source/`, or `discovery-state.md`.

## Handoff

End with the slice storied, story ids added, requirement ids deferred or not storied, and whether `/spec` or `/analyze` should run before the next story pass.
