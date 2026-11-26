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
- `VERIFY_INSTRUCTIONS.md` — the verification procedure. Read it before verifying.
- `verification/report.md` — the requirements traceability report. The verify agent replaces it on each run.
- `src/<game>/` — behavioral C# for this game. The implement skill creates it with the first story. The name comes from the story, not the repository folder.
- `tests/<game>.Tests/` — acceptance tests and regressions for this game.
- `src/Atari2600/` — shared observable platform behavior. Created when a story extracts it. It must stay independent of this game, the same rule as `.cursor/docs/`.
- `tests/Atari2600.Tests/` — tests of `Atari2600`. Each test cites the platform document it locks.

When game behavior depends on platform behavior, link to the platform document. Do not copy it into `analysis/`.

Analysis and platform documents remain the evidence. The specification does not replace them.

## Phases

- **Analyze** — use the `analyze` subagent (`/analyze`) to reverse-engineer `source/` into `analysis/` and `.cursor/docs/`. When `spec/questions-for-analysis.md` has open questions, `/analyze` answers those from `source/` and still does not edit `spec/`.
- **Specify** — use the `spec` subagent (`/spec`) to turn one analysis slice into requirements. It writes gaps to `spec/questions-for-analysis.md` and does not edit `analysis/` or `.cursor/docs/`.
- **Story** — use the `story` subagent (`/story`) to turn one specification slice into implementable stories. It writes `stories/` and does not edit `spec/`, `analysis/`, or `.cursor/docs/`.
- **Discovery** — the parent agent follows `.cursor/skills/discovery/SKILL.md` (`/discovery`). It sequences analyze, spec, and story one slice at a time. It records the active slice and next step in `discovery-state.md`. It does not write analysis, spec, or story content. When a cited requirement is no longer confirmed, the parent marks those stories `needs-reassessment` and a story pass reassesses them before the slice is finished.
- **Implement** — the parent agent follows `.cursor/skills/implement/SKILL.md` (`/implement`). It takes one ready story and delegates one specialist per turn: `code`, `test`, `review`, or back to `analyze`, `spec`, or `story` when a finding belongs there. A blocked `code` or `test` handoff routes to that blocker and resumes the blocked agent afterward. The parent does not start the next happy-path specialist. A 6502 or hardware misunderstanding returns to `analyze` before any code change. When a cited requirement is no longer confirmed, the parent marks those stories `needs-reassessment` and a story pass reassesses them before implementation continues. After review accepts, the parent runs `dotnet format`, `dotnet build`, and `dotnet test`. A validation test failure returns to `review` for classification. The confirmed requirement is the authority for that classification. On a pass, the parent checks the knowledge docs, marks the story done, and reports. Game code and tests live in the game library and its test project. Shared platform code and tests live in `src/Atari2600` and `tests/Atari2600.Tests`, created only when a story extracts that behavior. The parent does not implement, test, or review.
- **Verify** — the parent agent follows `.cursor/skills/verify/SKILL.md` (`/verify`). It runs only when asked, including while stories are still `ready`. The parent runs `dotnet test` once and delegates the `verify` subagent. The subagent writes `verification/report.md` and classifies every requirement id that is not `superseded`. It does not edit code, tests, `spec/`, `stories/`, `analysis/`, or `.cursor/docs/`. Coverage below 100 percent is a completed report. A failing test, a test that does not assert the requirement verification, a live citation of a superseded requirement, acceptance criteria that do not match a confirmed requirement, a requirement that does not match its analysis, and a verified analysis finding with no requirement are blockers. The parent does not classify rows. An empty implement queue does not start verify.
