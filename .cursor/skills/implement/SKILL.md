---
name: implement
description: Sequence Atari 2600 port implementation one story at a time by delegating to the code, test, and review subagents, or back to analyze, spec, or story. Use when the user asks to implement, continue the next story, or run /implement.
---

# Implement

Orchestrate one story. Do not write the C# port, tests, or a review in this chat. Delegate one specialist, record the next step, and stop.

## Before delegating

Read:

1. `AGENTS.md`
2. `stories/INDEX.md`
3. `stories/implementation-state.md` when it exists
4. The active story body in `stories/<slice>.md`

If the state file names an active story, continue that story. Otherwise take the lowest `STY-` id with status `ready` whose dependencies are satisfied. Compare ids by numeric value. A dependency of `none` is satisfied. Every other dependency must have status `done`. When a dependency is `superseded`, follow its replacement until the story is not superseded, and that story must be `done`.

If the user names a story and no story is active, use the named story when it is `ready` and its dependencies are satisfied. If a story is already active, continue that story.

If no story qualifies, stop and name the blocker. Do not start verify.

When starting a story, set its status to `in-progress` in the story body and in `stories/INDEX.md`, then write `stories/implementation-state.md`:

```markdown
# Implementation state

- Story: STY-001
- Next step: code
- Resume:
- Routed through analyze: no
- Analyze note:
```

The parent owns this file and those status fields. Specialists do not edit them. `Resume` is a comma-separated stack. The first name is the head. Empty means nothing is waiting.

## One specialist per turn

Delegate once. After the specialist returns, set `Next step` from the rules below, report the handoff, and stop. Do not start the next specialist.

Pass the story id, the requirement ids it names, the finding text when a review routed here, and the files that specialist may read.

When `Next step` is `validate` or `finish`, do that step in this chat. Do not also delegate.

## Handoff envelope

Read the fenced YAML block at the end of the specialist reply. Prose does not override it. A missing block or a missing `status` is `failed`.

`status` is `completed`, `blocked`, `needs-user`, or `failed`.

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
```

`route` is `analyze`, `spec`, `story`, `code`, or `test`. `id` and `evidence` are optional. `question` is set only for `needs-user`. `failure` is set only for `failed`.

`analyze` sets `behavior_changed` to `yes` only when it wrote `analysis/` or `.cursor/docs/`. `spec` sets `requirements_changed` to `yes` when requirement ids were added or superseded. An open question is a blocker whose route is `analyze`. `story` sets `acceptance_changed` to `yes` when story ids were added or superseded or acceptance criteria changed, and sets `superseded_by` to the replacement id when the active story was superseded. `review` accepts with `completed` and no blockers. Each finding is a blocker and keeps its evidence.

`code`, `test`, and `review` set `story`. `analyze`, `spec`, and `story` set `slice`, and set `story` when this skill delegated a story.

The parent chooses the next step from `status` and the blocker routes. The specialist does not name it.

## Routing

Apply the envelope before the happy path. A `completed` handoff with blockers is `blocked`.

- `needs-user` or `failed`: leave `Next step` unchanged. Stop and report `question` or `failure`.
- `blocked`: do not take the happy path. Choose the earliest blocker route: `analyze`, `spec`, `story`, `code`, `test`. Pass every blocker with that route. When that route is `analyze`, set `Routed through analyze` to `yes` and copy the summary into `Analyze note`. A 6502 or hardware misunderstanding routes to `analyze`. Do not send it to `code`.
- When `code` or `test` is blocked, prepend that agent to `Resume` unless it is already the head. Then set `Next step` to the route.
- Do not prepend `review`. Review findings return toward review through the rules below. Leave `Resume` unchanged.

Pop the head of `Resume` when the step you would take is that name.

On `completed` with no blockers:

- `code` goes to `test`.
- `test` goes to `review`.
- `review` goes to `validate`.
- `analyze` goes to `spec` when `behavior_changed` is `yes`. Otherwise it would go to `review`.
- `spec` goes to `story` when `requirements_changed` is `yes`. Otherwise it would go to `review`.
- `story` goes to `code` when `acceptance_changed` is `yes` or `superseded_by` names a story. When the active story was superseded, point the state file at the replacement and do not mark the old id `done`. Otherwise it would go to `review`.

When `analyze`, `spec`, or `story` would go to `review` and `Resume` is not empty, pop the head and go there instead. Keep `Resume` when the step above is downstream work and is not the head.

When a completed `code` or `test` agent's happy path is the head of `Resume`, pop it and take that step.

`Resume` is empty before `review` or `validate`. When it is not, stop and report the broken stack. Do not review and do not validate.

## Validate

Run this step only when `Next step` is `validate`. When `Resume` is not empty, stop and report the broken stack. Do not validate.

From the repository root, in order:

1. `dotnet format`
2. `dotnet build`
3. `dotnet test`

Record pass or failure. Leave the story `in-progress`.

- A missing solution, a format failure, or a build failure sets the next step to `code`.
- A test failure sets the next step to `test`.
- All three passing sets the next step to `finish`.

Stop after recording the next step.

## Finish

Run this step only when `Next step` is `finish`.

When `Routed through analyze` is `yes`, confirm the corrected fact is in `analysis/` or `.cursor/docs/` and that both indexes were updated. When that lesson is missing, set the next step to `analyze` and stop. Do not write the lesson in this chat.

Then:

- Set the story to `done` in the story body and in `stories/INDEX.md`.
- Delete `stories/implementation-state.md`.
- Report the story id and title, files changed, command results, requirement ids covered, outstanding issues, and the next ready story whose dependencies are now satisfied.

## Projects

The game library and its test project take their name from the story outcome. When a game library already exists, use it. When the story does not name a project and no game library exists, stop and ask. Do not take the name from the repository folder.

Game behavior lives in `src/<game>/`. Story acceptance tests and this game's regressions live in `tests/<game>.Tests/`.

`src/Atari2600` and `tests/Atari2600.Tests` follow the same portability rule as `.cursor/docs/`: they can be copied to another port unchanged. They hold shared observable platform rules that game code calls. `Atari2600` does not reference the game library. Create both projects only on the story that extracts that platform behavior, and only when a platform document already describes it. A regression of this game stays in the game test project.

Target .NET 9. Keep nullable reference types enabled. Add projects to the solution at the repository root, named for the game library.
