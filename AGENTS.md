# Atari 2600 porting

This repository is a behavioral C# port of an Atari 2600 game, and a place to accumulate knowledge that transfers to other 2600 ports.

Reproduce observable game behavior. Do not emulate the console, and do not translate the assembly line by line.

## Layout

- `source/` — commented 6502 assembly for this game. Analysis stops if this tree is missing.
- `analysis/` — game-specific behavior, data, and state. Index: `analysis/INDEX.md`.
- `.cursor/docs/` — reusable Atari 2600 knowledge, written so it can move to another game project unchanged. Index: `.cursor/docs/INDEX.md`.
- `spec/` — testable behavioral requirements traced to analysis. Index: `spec/INDEX.md`. Approved changes to original behavior: `spec/modern-requirements.md`. Gaps sent back to analysis: `spec/questions-for-analysis.md`.
- `stories/` — implementable stories traced to confirmed requirements. Index: `stories/INDEX.md`.
- `ANALYSIS_INSTRUCTIONS.md` — the analysis procedure. Read it before analyzing.
- `SPEC_INSTRUCTIONS.md` — the specification procedure. Read it before specifying.
- `STORY_INSTRUCTIONS.md` — the story procedure. Read it before writing stories.

When game behavior depends on platform behavior, link to the platform document. Do not copy it into `analysis/`.

Analysis and platform documents remain the evidence. The specification does not replace them.

## Phases

- **Analyze** — use the `analyze` subagent (`/analyze`) to reverse-engineer `source/` into `analysis/` and `.cursor/docs/`. When `spec/questions-for-analysis.md` has open questions, `/analyze` answers those from `source/` and still does not edit `spec/`.
- **Specify** — use the `spec` subagent (`/spec`) to turn one analysis slice into requirements. It writes gaps to `spec/questions-for-analysis.md` and does not edit `analysis/` or `.cursor/docs/`.
- **Story** — use the `story` subagent (`/story`) to turn one specification slice into implementable stories. It writes `stories/` and does not edit `spec/`, `analysis/`, or `.cursor/docs/`.
- **Discovery** — the parent agent follows `.cursor/skills/discovery/SKILL.md` (`/discovery`). It sequences analyze, spec, and story one slice at a time. It does not write those artifacts itself.
- **Implement** — not defined yet.
- **Verify** — not defined yet. It will check requirement ids.
