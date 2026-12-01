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

Who may update each index, and who may change the documentation routing in this file, is defined under Responsibilities.

## Responsibilities

This section is the authority for specialist boundaries, documentation ownership, and out-of-scope findings. Other rules and instructions point here. Project-wide obligations do not give an agent permission to work outside the responsibilities below.

### Specialists

| Specialist | Responsibility | Writes |
| --- | --- | --- |
| Analyze | Game-specific analysis and reusable Atari 2600 knowledge | `analysis/`, `.cursor/docs/` |
| Spec | Behavioral requirements and questions for analysis | `spec/requirements/`, `spec/INDEX.md`, `spec/questions-for-analysis.md` |
| Story | Technical stories, acceptance criteria, and dependencies | `stories/<slice>.md`, and story records in `stories/INDEX.md` |
| Code | Production implementation | `src/<game>/`, and `src/Atari2600/` when the story extracts a documented platform rule |
| Test | Acceptance tests and regression tests | `tests/<game>.Tests/`, `tests/Atari2600.Tests/` |
| Review | Independent evaluation and defect reporting | nothing |
| Verify | Requirement traceability report | `verification/report.md` |

The discovery, implement, and verify parents orchestrate. They delegate, route, keep workflow state, and decide completion. They write `discovery-state.md` or `stories/implementation-state.md`, and the story statuses their skills already assign. They may append `.cursor/tooling-notes.md`. Specialists do not write it. Friction is not an out-of-scope finding. They do not write specialist artifacts.

### Indexes and documentation routing

- `analysis/INDEX.md`, `.cursor/docs/INDEX.md`, and cross-references inside those trees: analyze, when a document there is created, renamed, removed, or corrected.
- `spec/INDEX.md`: spec.
- `stories/INDEX.md`: story, for records and for status `ready` or `superseded`. The discovery and implement parents, for status `needs-reassessment`, `needs-revalidation`, `in-progress`, or `done` only.
- Documentation routing in this file: edit it when the workflow instructions themselves change. Specialists do not edit it. Discovery, implement, and verify do not edit it during a slice or story.
- `spec/modern-requirements.md`: the user.
- `.cursor/rules/`: unchanged during discovery, implementation, and verification.

### Out-of-scope findings

A specialist reports every discovery, defect, inconsistency, or knowledge gap outside the artifacts it writes. It includes the route (the specialist in the table that owns the fix), the evidence that specialist needs, and an id when a requirement, question, or story is already known. It records whether the report prevents the current turn from being completed correctly by the list it uses:

- `blockers` prevent completion. `status` is `blocked`.
- `findings` do not prevent completion. `status` may be `completed`.

The discovering specialist leaves the other artifact unchanged.

The orchestrator keeps every unresolved report until the owning specialist completes it. Blocking reports use the existing blocker route on that handoff. When that same blocker recurs and its evidence and the relevant artifacts are unchanged, the orchestrator suspends the route and asks whether to dispatch it again or drop it. Non-blocking reports stay pending while the story or slice continues. Implement delegates each pending report before marking the story done. Discovery delegates each pending report before finishing the slice. Each delegation is the one specialist for that turn. When that specialist completes and returns the same report, the orchestrator holds it and asks whether to dispatch it again or drop it. The story or slice stays unfinished until the user answers.

The verify parent does not delegate a follow-up specialist. The verify specialist records non-blocking reports in `verification/report.md`. The parent names the route when it reports the handoff. A later discovery or implement run picks up a report from that file when the user points the run at it.

A specialist whose delegation includes a report routed to it resolves that report in the artifacts it writes, or returns the report again with the evidence attached.

### Examples

1. Code can finish the story and also finds undocumented hardware behavior. It adds a finding routed to `analyze` and leaves `analysis/` and `.cursor/docs/` unchanged. Implement keeps the finding pending through test and review, then delegates `analyze` before marking the story done.
2. Test finds a production defect. It adds a blocker routed to `code`, leaves `src/` unchanged, and leaves the assertion unchanged when the assertion matches the confirmed requirement.
3. Review finds that a requirement rests on a wrong reading of the assembly. It adds a blocker routed to `analyze` and leaves every artifact unchanged. When the requirement misstates analysis that already matches the assembly, the blocker route is `spec`.
4. Analyze corrects platform knowledge that can invalidate a requirement. It writes the knowledge in `analysis/` or `.cursor/docs/` and adds a finding routed to `spec`. It leaves `spec/` unchanged. The following spec delegation receives the finding.
5. Any specialist finds reusable knowledge that does not prevent its assigned work. It adds a finding and finishes that work. The orchestrator delegates the owning specialist later and does not add that write to the discovering specialist's turn.

## Phases

- **Analyze** — use the `analyze` subagent (`/analyze`) to reverse-engineer `source/` into `analysis/` and `.cursor/docs/`. When `spec/questions-for-analysis.md` has open questions, `/analyze` answers those from `source/` and still does not edit `spec/`.
- **Specify** — use the `spec` subagent (`/spec`) to turn one analysis slice into requirements. It writes gaps to `spec/questions-for-analysis.md` and does not edit `analysis/` or `.cursor/docs/`.
- **Story** — use the `story` subagent (`/story`) to turn one specification slice into implementable stories. It writes `stories/` and does not edit `spec/`, `analysis/`, or `.cursor/docs/`.
- **Discovery** — the parent agent follows `.cursor/skills/discovery/SKILL.md` (`/discovery`). It sequences analyze, spec, and story one slice at a time. It records the active slice, the next step, and pending out-of-scope findings in `discovery-state.md`. It does not write analysis, spec, or story content. It delegates each pending finding before finishing the slice. A repeated blocker suspends its route until the user dispatches it again or drops it. When a cited requirement is no longer confirmed, the parent marks those stories `needs-reassessment` and a story pass reassesses them before the slice is finished. The same scan marks `done` and `in-progress` transitive dependents `needs-revalidation`. That status does not block finishing the slice.
- **Implement** — the parent agent follows `.cursor/skills/implement/SKILL.md` (`/implement`). A playtest report is an implement entry (`/defect`): the parent records it and review classifies the route before any story is reopened. One `/implement` delegates one specialist at a time and continues a clean happy path — `code`, `test`, `review`, then `dotnet format`, `dotnet build`, and `dotnet test`, then finish — for up to three stories. The story already active counts as one. It returns when the next step is `analyze`, `spec`, `story`, `classify`, or `suspended`, and on a hold, `needs-user`, `failed`, a blocker, a failed review, or a handoff that appends a finding. A blocked `code` or `test` handoff routes to that blocker and resumes the blocked agent on a later `/implement`, unless that repeated blocker is suspended. It does not start the next happy-path step when the handoff is not a clean happy path. A 6502 or hardware misunderstanding returns to `analyze` before any code change. When a cited requirement is no longer confirmed, the parent marks those stories `needs-reassessment` and a story pass reassesses them before implementation continues. `done` and `in-progress` stories that depend on them, transitively, become `needs-revalidation`. After the predecessor replacement is done, or the predecessor is superseded with no replacement, review checks those dependents before a new ready story starts. Review accept restores `done` without a new story id. After review accepts, the parent runs `dotnet format`, `dotnet build`, and `dotnet test`. A validation test failure returns to `review` for classification. The confirmed requirement is the authority for that classification. On a pass with no pending finding, the parent confirms a lesson routed through analyze is already recorded, marks the story done, and the run's report includes that story. A pending finding is recorded and the run returns before the story is marked done. The parent does not write that lesson. Game code and tests live in the game library and its test project. Shared platform code and tests live in `src/Atari2600` and `tests/Atari2600.Tests`, created only when a story extracts that behavior. The parent does not implement, test, or review.
- **Verify** — the parent agent follows `.cursor/skills/verify/SKILL.md` (`/verify`). It runs only when asked, including while stories are still `ready`. The parent runs `dotnet test` once, writes TRX results, passes those files, and delegates the `verify` subagent. The subagent writes `verification/report.md` and classifies every requirement id that is not `superseded` from executed outcomes. It does not edit code, tests, `spec/`, `stories/`, `analysis/`, or `.cursor/docs/`. Coverage below 100 percent is a completed report. A failing test, a test that does not assert the requirement verification, a live citation of a superseded requirement, acceptance criteria that do not match a confirmed requirement, a requirement that does not match its analysis, and a verified analysis finding with no requirement are blockers. The parent does not classify rows and does not delegate a follow-up specialist. Out-of-scope findings remain in the verification report. An empty implement queue does not start verify.
