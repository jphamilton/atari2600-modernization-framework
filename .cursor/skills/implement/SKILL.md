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
- Routed through analyze: no
- Analyze note:
```

The parent owns this file and those status fields. Specialists do not edit them.

## One specialist per turn

Delegate once. After the specialist returns, set `Next step` from the rules below, report the handoff, and stop. Do not start the next specialist.

Pass the story id, the requirement ids it names, the finding text when a review routed here, and the files that specialist may read.

When `Next step` is `validate` or `finish`, do that step in this chat. Do not also delegate.

## Routing

- After `code`, next step is `test`.
- After `test`, next step is `review`.
- After `review` accepts, next step is `validate`.
- After `review` returns findings, choose the earliest route in this order: `analyze`, `spec`, `story`, `code`, `test`. Pass every finding with that route.

A finding that analysis misunderstood the 6502 or the hardware routes to `analyze`. Do not send that finding to `code`. When the next step becomes `analyze`, set `Routed through analyze` to `yes` and copy the finding summary into `Analyze note`.

- After `analyze`, go to `spec` when the documented observable behavior changed. Go to `review` when the handoff says the documented behavior was already correct.
- After `spec`, go to `analyze` when it leaves an open question. Go to `story` when requirement ids were added or superseded. Go to `review` when requirements are unchanged.
- After `story`, go to `code` when story ids were added or superseded or acceptance changed. If the active story was superseded, point the state file at the replacement and do not mark the old id `done`. Go to `review` when stories are unchanged.

Returning to `code` continues to `test`, then `review`. Returning only to `test` continues to `review`.

Ask `analyze` whether the documented observable behavior changed. Ask `spec` whether requirement ids changed and whether a question is still open. Ask `story` whether acceptance changed and whether the active id was superseded.

## Validate

Run this step only when `Next step` is `validate`. From the repository root, in order:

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
