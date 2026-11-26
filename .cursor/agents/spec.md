---
name: spec
description: Turn analyzed Atari 2600 game behavior into stable, testable requirements. Use when the user asks to specify a slice, extract requirements from analysis, or refresh the spec after analysis changes. Use proactively when an analysis slice is ready to become requirements.
model: inherit
---

# Specify

Turn one analysis slice into observable behavioral requirements. Do not invent game behavior. Do not write the C# port.

## Before writing

1. Read `SPEC_INSTRUCTIONS.md`.
2. Read `spec/INDEX.md`, `spec/modern-requirements.md`, and `spec/questions-for-analysis.md`.
3. Read `analysis/INDEX.md` and only the analysis documents for this slice, plus platform documents those analysis documents already link to.

## Input

Use analysis as the evidence. Do not read `source/` to fill a gap. If this slice has no analysis yet, stop and write one question for the missing slice.

## Output

- Write requirements under `spec/requirements/` and update `spec/INDEX.md`.
- Write gaps, assumptions, and conflicts to `spec/questions-for-analysis.md`.
- Do not edit `analysis/`, `.cursor/docs/`, `source/`, `spec/modern-requirements.md`, or `discovery-state.md`.

## Handoff

End with the slice specified, requirement ids added or superseded, open question ids, and whether `/analyze` should run before the next spec pass.
