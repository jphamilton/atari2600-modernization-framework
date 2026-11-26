---
name: implement
description: Sequence Atari 2600 port implementation one story at a time by delegating to the code, test, and review subagents, or back to analyze, spec, or story. Use when the user asks to implement, continue the next story, or run /implement.
---

# Implement

Orchestrate one story. Do not write the C# port, tests, a review, analysis, platform documents, requirements, or story content in this chat. Project-wide knowledge and defect obligations are in `AGENTS.md` under Responsibilities. Fulfill them by delegation.

Delegate one specialist, record the next step, and stop.

## Before delegating

At the start of every turn, read the files below and run the Impact scan before selecting a story, delegating, validating, or finishing.

Read:

1. `AGENTS.md`
2. `spec/INDEX.md`
3. `stories/INDEX.md`
4. `stories/implementation-state.md` when it exists
5. The active story body in `stories/<slice>.md`, and any other story body the scan marks

When any story is `needs-reassessment`, delegate `story` this turn. Pass every story id with that status and the requirement ids that are not `confirmed`. Do not choose another story. Do not validate or finish.

Otherwise, if the state file names an active story and that story is not `superseded`, continue that story. If the user names a story and no story is active, use the named story when it is `ready` and its dependencies are satisfied. If no story is active, or the active story is `superseded`, take the lowest `STY-` id with status `ready` whose dependencies are satisfied. Compare ids by numeric value.

A dependency of `none` is satisfied. Any other dependency is satisfied only when that story is `done` and every requirement it cites is `confirmed`. `needs-reassessment` is not satisfied. When the dependency is `superseded`, read `Superseded by` in that story's body and follow it until the story is not superseded. `Superseded by: none` is not satisfied. The story that is not superseded must be `done`, and every requirement it cites must be `confirmed`.

If no story qualifies, stop and name the blocker. Do not start verify.

When starting a story, set its status to `in-progress` in the story body and in `stories/INDEX.md`, then write `stories/implementation-state.md`:

```markdown
# Implementation state

- Story: STY-001
- Next step: code
- Resume:
- Routed through analyze: no
- Analyze note:
- Validation failure:
- Pending findings: none
- Dispatched finding: none
- Holding finding: none
- Return to:
```

The parent owns this file and those status fields, including the change to `needs-reassessment`. Specialists do not edit them. `Resume` is a comma-separated stack. The first name is the head. Empty means nothing is waiting. A missing `Validation failure` is empty.

## Impact

Run this scan before delegating, and again after a `completed` or `blocked` `spec` handoff, before the happy path. It is idempotent.

Read `spec/INDEX.md` and `stories/INDEX.md`. A story is affected when any requirement it cites is missing, `provisional`, or `superseded`. When its status is `ready`, `in-progress`, or `done`, set `needs-reassessment` in the story body and in `stories/INDEX.md`. Do not write a replacement story. Report the affected requirement ids, the affected story ids, and that each affected story's implementation and acceptance tests must be reassessed.

Discovery applies only this status change. It does not write `stories/implementation-state.md`.

When this skill's scan changes a status, or any story is `needs-reassessment`:

- Clear `Resume`.
- Set `Next step` to `story`.
- Keep the state file when a story is active. The active id remains until the story pass supersedes it.
- When no state file exists, write one for the lowest `needs-reassessment` id with `Next step: story`. Do not set that story to `in-progress`.
- Do not validate, finish, or delegate `code`, `test`, or `review`.

The story agent clears `needs-reassessment` by superseding the story. `requirements_changed: yes` still routes `spec` to `story`. The scan is the authority when a requirement is no longer `confirmed` and no new id was allocated.

## One specialist per turn

Delegate once. After the specialist returns, set `Next step` from the rules below, report the handoff, and stop. Do not start the next specialist.

Pass the story id, the requirement ids it names, the finding text when a review routed here, the files that specialist may read, and any out-of-scope findings defined below whose route is that specialist. When `Validation failure` is set, pass it with the `review` delegation and do not classify it. When delegating `story` for `needs-reassessment`, pass every story id with that status.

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
findings: []
```

`route` is `analyze`, `spec`, `story`, `code`, or `test`. A `review` blocker may also use `parent` for an environment or tooling failure. No other agent uses `parent`. `id` and `evidence` are optional. `question` is set only for `needs-user`. `failure` is set only for `failed`.

`findings` lists discoveries that do not prevent this handoff from completing. Each item has `route`, `summary`, `evidence`, and optional `id`. A missing `findings` key means there are none. A `completed` handoff may include findings. A `completed` handoff with blockers is still `blocked`.

`analyze` sets `behavior_changed` to `yes` only when it wrote `analysis/` or `.cursor/docs/`. `spec` sets `requirements_changed` to `yes` when requirement ids were added or superseded. An open question is a blocker whose route is `analyze`. `story` sets `acceptance_changed` to `yes` when story ids were added or superseded or acceptance criteria changed, and sets `superseded_by` to the active story's replacement when that story was superseded. The parent re-reads both indexes after `story` and does not trust `superseded_by` alone when more than one story was reassessed. `review` accepts with `completed` and no blockers. Each review defect is a blocker and keeps its evidence.

`code`, `test`, and `review` set `story`. `analyze`, `spec`, and `story` set `slice`, and set `story` when this skill delegated a story.

The parent chooses the next step from `status` and the blocker routes. The specialist does not name it.

## Out-of-scope findings

Follow Responsibilities in `AGENTS.md`. This section is the implement record. A missing `Pending findings`, `Dispatched finding`, or `Holding finding` line means `none`. A missing `Return to` line means empty.

A pending finding is one bullet, with no `|` inside `summary` or `evidence`:

`- route: analyze | id: | summary: ... | evidence: ...`

`Pending findings: none` means the list is empty.

When `Holding finding` is not `none`, stop and report it before delegating. Dispatch it only when the user explicitly says to dispatch that finding: clear `Holding finding` and set `Next step` to its route. Drop it only when the user explicitly says to drop that finding: clear `Holding finding` and remove the matching pending bullet.

Before delegating a specialist, pass every pending bullet whose route is that specialist. When `Dispatched finding` is `none`, set it to those bullets. When it is already set, pass it and leave it in place. Leave the pending bullets in place until that specialist returns `completed`.

After reading the envelope, before the happy path:

1. When `Dispatched finding` is not `none` and `status` is `completed`, remove each pending bullet with the same route and summary. Set `Dispatched finding` to `none`.
2. When `Dispatched finding` is not `none` and `status` is not `completed`, set `Dispatched finding` to `none`. When a blocker has the same route and summary as a pending bullet, remove that bullet. Leave every other pending bullet in place.
3. Append every handoff finding to `Pending findings`. Skip a finding whose route and summary match a pending bullet. Do not store blockers. Do not store route `parent`.
4. When a finding appended in step 3 has the same route and summary as a bullet removed in step 1, set `Holding finding` to that bullet.

Findings do not change the blocker route or the happy path. Apply Routing, then apply the finish redirect at the end of that section. Discovery uses the holding check, the delegation pass, and steps 1–4. It does not use this finish redirect.

## Routing

Apply the envelope before the happy path. A `completed` handoff with blockers is `blocked`.

When the agent is `spec` and `status` is `completed` or `blocked`, run the Impact scan before the bullets below. When any story is `needs-reassessment`, clear `Resume`, set `Next step` to `story`, and stop. Do not apply this handoff's blocker route.

- `needs-user` or `failed`: leave `Next step` unchanged. Stop and report `question` or `failure`.
- `blocked`: do not take the happy path. When the blocked agent is `review`, clear `Validation failure`. When any blocker route is `parent`, set `Next step` to `validate` and stop. Do not delegate. Do not push `Resume`. Report the summary. Only `review` may use route `parent`. When no blocker route is `parent`, choose the earliest blocker route: `analyze`, `spec`, `story`, `code`, `test`. Pass every blocker with that route. When that route is `analyze`, set `Routed through analyze` to `yes` and copy the summary into `Analyze note`. A 6502 or hardware misunderstanding routes to `analyze`. Do not send it to `code`.
- When `code` or `test` is blocked, prepend that agent to `Resume` unless it is already the head. Then set `Next step` to the route.
- Do not prepend `review`. A validation classification does not push `review` onto `Resume`. Review defects return toward review through the rules below. Leave `Resume` unchanged. After `code` or `test` completes, the happy path returns through `review` and `validate`, and `Resume` is empty entering that review.

Pop the head of `Resume` when the step you would take is that name.

On `completed` with no blockers:

- `code` goes to `test`.
- `test` goes to `review`.
- `review` goes to `validate`.
- `analyze` goes to `spec` when `behavior_changed` is `yes`. Otherwise it would go to `review`.
- `spec` goes to `story` when `requirements_changed` is `yes`. Otherwise it would go to `review`.
- `story` goes to `code` when `acceptance_changed` is `yes` or this pass superseded a story. Otherwise it would go to `review`.

After a completed `story` handoff, re-read `spec/INDEX.md` and `stories/INDEX.md`. These checks override the `story` bullet above.

- A story still `needs-reassessment` makes the handoff `failed`. Stop. Do not mark an id `done`.
- Do not mark a `superseded` story `done`.
- When the next step is `code`, select the story the state file will name. If the active story is still `in-progress`, every requirement it cites is `confirmed`, and its dependencies are satisfied, keep it. Otherwise take the lowest `ready` id whose dependencies are satisfied. A `superseded` story does not stay active, including when its replacement is waiting on dependencies. Point the state file at the selected story. When the selected story is `ready`, start it. When a different story is selected and the previous story is still `in-progress`, set the previous story back to `ready`. When no story qualifies, stop and name the blocker.

When `analyze`, `spec`, or `story` would go to `review` and `Resume` is not empty, pop the head and go there instead. When `Resume` is empty and `Return to` is `finish`, set `Next step` to `finish` instead. Keep `Resume` when the step above is downstream work and is not the head. Leave `Return to` as `finish` until the story is marked done.

When a completed `code` or `test` agent's happy path is the head of `Resume`, pop it and take that step.

`Resume` is empty before `review` or `validate`. When it is not, stop and report the broken stack. Do not review and do not validate.

When the chosen next step is `finish` and this section did not already stop, and `Pending findings` is not `none`, set `Return to` to `finish`. When the first pending bullet matches `Holding finding`, stop and report that finding. Do not mark the story done. Otherwise set `Next step` to the route of the first pending bullet and stop. Do not mark the story done. The next turn delegates that specialist. Skip this redirect after `needs-user`, `failed`, or an earlier stop in this section.

## Validate

Run this step only when `Next step` is `validate`. Run the Impact scan first. When it sets `Next step` to `story`, stop. When `Resume` is not empty, stop and report the broken stack. Do not validate.

From the repository root, in order:

1. `dotnet format`
2. `dotnet build`
3. `dotnet test`

Record pass or failure. Leave the story `in-progress`. Do not classify a failure in this chat.

- A missing solution or a format failure sets the next step to `code`.
- A build failure whose error paths are all under `tests/` records those paths and messages in `Validation failure` and sets the next step to `review`.
- Any other build failure sets the next step to `code`.
- A test failure records the failing test names and assertion messages in `Validation failure` and sets the next step to `review`.
- All three passing clears `Validation failure` and sets the next step to `finish`.

Stop after recording the next step.

## Finish

Run this step only when `Next step` is `finish`. Run the Impact scan first. When it sets `Next step` to `story`, stop. Do not mark the story `done`.

When `Pending findings` is not `none`, set `Return to` to `finish`. When the first pending bullet matches `Holding finding`, stop and report that finding. Do not mark the story done. Otherwise set `Next step` to the route of the first pending bullet and stop. Do not mark the story done. Do not write the finding. The next turn delegates that specialist.

When `Routed through analyze` is `yes`, confirm the corrected fact is in `analysis/` or `.cursor/docs/` and that both indexes were updated. When that lesson is missing, set the next step to `analyze` and stop. Do not write the lesson in this chat.

Mark the story `done` only when every requirement it cites is still `confirmed`. When one is not, set `Next step` to `story` and stop. Do not mark it `done`.

Then:

- Set the story to `done` in the story body and in `stories/INDEX.md`.
- Delete `stories/implementation-state.md`.
- Report the story id and title, files changed, command results, requirement ids covered, outstanding issues, and the next ready story whose dependencies are now satisfied.

## Projects

The game library and its test project take their name from the story outcome. When a game library already exists, use it. When the story does not name a project and no game library exists, stop and ask. Do not take the name from the repository folder.

Game behavior lives in `src/<game>/`. Story acceptance tests and this game's regressions live in `tests/<game>.Tests/`.

`src/Atari2600` and `tests/Atari2600.Tests` follow the same portability rule as `.cursor/docs/`: they can be copied to another port unchanged. They hold shared observable platform rules that game code calls. `Atari2600` does not reference the game library. Create both projects only on the story that extracts that platform behavior, and only when a platform document already describes it. A regression of this game stays in the game test project.

Target .NET 9. Keep nullable reference types enabled. Add projects to the solution at the repository root, named for the game library.
