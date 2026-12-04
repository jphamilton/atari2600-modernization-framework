---
name: implement
description: Sequence Atari 2600 port implementation by delegating to the code, test, and review subagents, or back to analyze, spec, or story. One /implement continues a clean happy path for up to three stories. Use when the user asks to implement, continue the next story, run /implement, or report a playtest defect with /defect.
---

# Implement

Orchestrate the happy path for up to three stories, or one playtest defect. Do not write the C# port, tests, a review, analysis, platform documents, requirements, or story content in this chat. Project-wide knowledge and defect obligations are in `AGENTS.md` under Responsibilities. Fulfill them by delegation. The parent records a playtest report and does not decide its cause.

Delegate one specialist at a time. Record the next step after each handoff. Continue a clean happy path in this invocation, as Happy path defines. Return to the user when that section says to stop.

## Before delegating

At the start of every turn, read the files below. Resolve a held finding, a held blocker, or `Next step: suspended` with Out-of-scope findings and Repeated blockers before any other action. When that resolution stops, stop. Otherwise run the Impact scan before selecting a story, delegating, validating, or finishing.

Read:

1. `AGENTS.md`
2. `spec/INDEX.md`
3. `stories/INDEX.md`
4. `stories/implementation-state.md` when it exists
5. The active story body in `stories/<slice>.md`, and any other story body the scan marks

When the user invokes `/defect`, or `Next step` is `classify`, follow Defect intake. That subsection delegates or stops. Do not apply the selection below.

When `Defect` is not empty and `Next step` is `analyze` or `spec`, delegate that specialist. Pass the defect text. Do not apply the selection below. Do not delegate `story` first.

When any story is `needs-reassessment`, delegate `story` this turn. Pass every story id with that status and the requirement ids that are not `confirmed`. When `Defect` is not empty, pass that text. Do not choose another story. Do not validate or finish.

Otherwise, if the state file names an active story that is `in-progress`, every requirement it cites is `confirmed`, and its dependencies are satisfied, continue that story at its recorded next step. Do not interrupt it for `needs-revalidation`.

Otherwise, if the active story is `needs-revalidation`, it is eligible for review, and its recorded next step is `validate` or `finish`, do that step. Do not delegate `review` again.

Otherwise, before selecting a new `ready` story, take the lowest `needs-revalidation` id that is eligible for review. Compare ids by numeric value. Delegate `review`. Pass the story id, the requirement ids it cites, and each predecessor: follow `Depends on` through `Superseded by` and pass the predecessor id and the replacement id when `Superseded by` is not `none`. Do not set the story to `in-progress`. Point the state file at that story with `Next step: review`. When no state file exists, write one. When a different story was active and is still `in-progress`, set that previous story back to `ready`.

A `needs-revalidation` story is eligible for review when every dependency, following `Superseded by`, is `done` and every requirement that story cites is `confirmed`, or the chain ends at `Superseded by: none`. It is not eligible while a followed story is `needs-reassessment`, `needs-revalidation`, `ready`, or `in-progress`. `Superseded by: none` still leaves the dependent `needs-revalidation`; there is no replacement story to hang the check on.

Otherwise, if the state file names an active story, that story is not `superseded`, and it is not `needs-revalidation`, continue that story. If the user names a story and no story is active, use the named story when it is `ready` and its dependencies are satisfied. If no story is active, the active story is `superseded`, or the active story is `needs-revalidation` and it is not eligible for review, take the lowest `STY-` id with status `ready` whose dependencies are satisfied. Compare ids by numeric value. Leave the `needs-revalidation` story in that status.

A dependency of `none` is satisfied. Any other dependency is satisfied only when that story is `done` and every requirement it cites is `confirmed`. `needs-reassessment` and `needs-revalidation` are not satisfied. When the dependency is `superseded`, read `Superseded by` in that story's body and follow it until the story is not superseded. `Superseded by: none` is not satisfied. The story that is not superseded must be `done`, and every requirement it cites must be `confirmed`.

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
- Routed blockers: none
- Dropped blockers: none
- Holding blocker: none
- Return to:
- Defect:
- Defect story:
- Defect requirement:
```

The parent owns this file and those status fields, including the change to `needs-reassessment` or `needs-revalidation`. Specialists do not edit them. `Resume` is a comma-separated stack. The first name is the head. Empty means nothing is waiting. A missing `Validation failure` is empty. A missing `Defect`, `Defect story`, or `Defect requirement` line means empty. `Defect` is one line, the observed behavior and the expected behavior, with line breaks replaced by spaces. `Defect story` and `Defect requirement` are ids the user named, or empty. A classify file may leave `Story` empty until review names one.

## Impact

Run this scan before delegating, and again after a `completed` or `blocked` `spec` handoff, before the happy path. It is idempotent.

Read `spec/INDEX.md` and `stories/INDEX.md`. A story is affected when any requirement it cites is missing, `provisional`, or `superseded`. When its status is `ready`, `in-progress`, or `done`, set `needs-reassessment` in the story body and in `stories/INDEX.md`. Do not write a replacement story. Report the affected requirement ids, the affected story ids, and that each affected story's implementation and acceptance tests must be reassessed.

Then find every other story whose `Depends on` names a `needs-reassessment` story or a `needs-revalidation` story. When the named id is `superseded`, follow `Superseded by` and treat a match on the followed id as a match. Repeat through the stories just matched. Use only declared `Depends on` edges. Do not infer coupling from code. When the dependent is `done` or `in-progress` and every requirement it cites is still `confirmed`, set `needs-revalidation` in the story body and in `stories/INDEX.md`. Leave `ready` and `superseded` stories unchanged. Do not supersede a `needs-revalidation` story, and do not send it to the story agent. Report each `needs-revalidation` id and the predecessor id that caused it.

Discovery applies only these status changes. It does not write `stories/implementation-state.md`. It does not delegate `review`. `needs-revalidation` does not block finishing a slice.

When this skill's scan marks a story `needs-reassessment`, or any story is `needs-reassessment`:

- When `Next step` is `classify`, leave it. Classification names the route. Skip the rest of this list.
- When `Defect` is not empty and `Next step` is `analyze` or `spec`, leave `Next step`. Skip the rest of this list.
- Clear `Resume`.
- Set `Next step` to `story`.
- Keep the state file when a story is active. The active id remains until the story pass supersedes it.
- When no state file exists, write one for the lowest `needs-reassessment` id with `Next step: story`. Do not set that story to `in-progress`.
- Do not validate, finish, or delegate `code`, `test`, or `review`.

A scan that only marks `needs-revalidation` does not set `Next step` to `story`. The story agent clears `needs-reassessment` by superseding the story. It does not clear `needs-revalidation`. `requirements_changed: yes` still routes `spec` to `story`. The scan is the authority when a requirement is no longer `confirmed` and no new id was allocated. A `needs-revalidation` story keeps its id and its acceptance criteria until review accepts it and finish restores `done`.

## Happy path

Delegate one specialist at a time. Do not merge the code, test, and review agents. After each specialist returns, and after `validate` or `finish`, write `stories/implementation-state.md` before the next delegation. Then apply the rules below. A crashed run resumes at the recorded step. The story cap is not stored in the state file.

Pass the story id, the requirement ids it names, the finding text when a review routed here, the files that specialist may read, and any out-of-scope findings defined below whose route is that specialist. When `Validation failure` is set, pass it with the acceptance `review` delegation and do not classify it. When delegating `review` for classify, pass `Classify`, the `Defect` line, `Defect story`, and `Defect requirement`. Do not pass `Validation failure`. When delegating `story` for `needs-reassessment`, pass every story id with that status. When delegating `review` for `needs-revalidation`, pass each changed predecessor id and its replacement id, as the selection rule describes.

When `Next step` is `classify`, the one delegation this invocation is the `review` that Defect intake names, then stop. When `Next step` is `validate` or `finish`, do that step in this chat. Do not delegate a specialist for that step. When `Next step` is `suspended`, stop and close with the Slice Completion Report. Do not delegate.

A run enters at most three stories. When the user prompt contains the exact token `RALPH_DRIVER`, the cap is one story. The story already active at the start counts as one, including a story continued at `review`, `validate`, or `finish`. A story also counts as entered when this run starts it or delegates `review` for a `needs-revalidation` story. Before each delegation, follow Before delegating, including the Impact scan.

Continue in this invocation only when all of these are true:

- The handoff was `completed` with no blockers, or `validate` passed, or `finish` marked the story done.
- This handoff appended no finding. A finding does not change the route. Record the happy-path next step, then stop. The next `/implement` picks up there.
- The chosen next step is `code`, `test`, `review`, `validate`, or `finish`.
- That step does not enter a story past the cap. `validate` and `finish` for a story already entered still run at the cap.

Review accepts before the next story starts. After Finish marks a story done, select the next story with the existing rules. An eligible `needs-revalidation` review comes before a new `ready` story. Start that story only while this run has entered fewer stories than the cap and the gates above are clear.

This section overrides a stop whose only effect is to return to the user between those happy-path steps. It does not override a hold, a finding, a blocker, a failed review, `classify`, `suspended`, `needs-user`, or `failed`. Any other chosen next step returns to the user, including `analyze`, `spec`, `story`, and `classify`. Defect intake, a held finding, a held blocker, and `suspended` stop the run. Do not append the Slice Completion Report until the run returns to the user.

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
friction: []
```

`route` is `analyze`, `spec`, `story`, `code`, or `test`. A `review` blocker may also use `parent` for an environment or tooling failure. No other agent uses `parent`. `id` and `evidence` are optional. `question` is set only for `needs-user`. `failure` is set only for `failed`.

`findings` lists discoveries that do not prevent this handoff from completing. Each item has `route`, `summary`, `evidence`, and optional `id`. A missing `findings` key means there are none. A `completed` handoff may include findings. A `completed` handoff with blockers is still `blocked`.

`friction` lists workflow friction from this turn. It is not a finding and not a blocker. A missing `friction` key means none. Each item has `kind`, `summary`, `suggestion`, and `evidence`. `kind` is `missing-tool` or `repeated-work`. `summary`, `suggestion`, and `evidence` stay on one line each and contain no `|`.

- `missing-tool`: this turn needed a command, binary, or script that was absent or not documented.
- `repeated-work`: this turn repeated the same Atari-specific manual procedure, and a small repository script would do that procedure.

A game-behavior gap stays a finding or a blocker. One calculation, slow reading, and ordinary search do not count. The Friction section is how the parent records the list.

`analyze` sets `behavior_changed` to `yes` only when it wrote `analysis/` or `.cursor/docs/`. `spec` sets `requirements_changed` to `yes` when requirement ids were added or superseded. An open question is a blocker whose route is `analyze`. `story` sets `acceptance_changed` to `yes` when story ids were added or superseded or acceptance criteria changed, and sets `superseded_by` to the active story's replacement when that story was superseded. The parent re-reads both indexes after `story` and does not trust `superseded_by` alone when more than one story was reassessed. `review` accepts with `completed` and no blockers. Each review defect is a blocker and keeps its evidence.

`code`, `test`, and `review` set `story`. `analyze`, `spec`, and `story` set `slice`, and set `story` when this skill delegated a story.

The parent chooses the next step from `status` and the blocker routes. The specialist does not name it.

## Slice Completion Report

Write the usual summary of what was done, then append this report in the same chat message. Do not replace that summary. Do not paste the specialist YAML. Do not write the report to a file, a state field, or a commit. The parent does not run git. The specialist does not name the next step.

During an implement run, append this report once, when the run returns to the user. Do not append it after an intermediate happy-path specialist, `validate`, or `finish`. A stop that returns still appends it, including a hold, a repeated blocker, `needs-user`, and `failed`. List each story the run entered, what that story completed, and why the run stopped: the story cap, a gate, or no eligible story. When the user prompt contains the exact token `RALPH_DRIVER`, apply Ralph driver after that report. A direct `/analyze`, `/spec`, or `/story` turn applies the post-handoff rules in `.cursor/skills/discovery/SKILL.md` before the report. A direct `/code`, `/test`, or `/review` turn applies the post-handoff rules in this skill before the report. A direct `/verify` turn applies `.cursor/skills/verify/SKILL.md`. The state file and the next step then match.

```markdown
## Slice Completion Report

**Architecture analysis — REQ-014, REQ-026, REQ-066**

- Port B is a hardwired input; only SWACNT's power-on value stays unknown.
- Shield-clear byte starts at 99, then carry-sensitive SBC #18 per empty row, and clears at 143.
- A reset picture still draws the shot countdown already stored.
- A landing step leaves the march countdown equal to the speed loaded before speed is stored as zero.

**Commit:** Correct the architecture rules for port direction, shield clear, reset pictures, and landing countdowns.

**Next step:** `/spec` for the architecture slice. Record Q-007, Q-008, and Q-009, and reassess REQ-014, REQ-026, and REQ-066.
```

The lines above show the shape. Write this turn's facts.

- **Title.** The slice, or `STY-###` plus the story title during implement. Include every requirement id the turn cited, changed, or routed. Omit ids the turn did not touch.
- **Completed.** Terse one-liners of what this turn completed. When the turn wrote nothing, one line saying nothing was written.
- **Commit.** One or two sentences, focused on why. `Nothing to commit.` when the turn wrote no files.
- **Next step.** The command to type, plus the slice or story id. Examples: `/spec` for architecture; `/story` for architecture; `/implement` on `STY-001`; `/discovery` for the next unfinished slice; `/verify` only when the user asked to audit. Verify does not dispatch a follow-up. A blocked verify names `verification/report.md` and says a later run picks up a finding when the user points that run at it. A finished story names the next eligible story. A filed defect names `/implement` and the route review returned. A hold, a repeated blocker, `needs-user`, or `failed` names the question to answer, not a specialist command.
- **Friction.** When this turn's friction list is non-empty, add this section after **Next step**. One bullet per item: kind, summary, and suggestion. Omit the section when the list is empty.

Findings stay in the prose. The next-step line names them again only when they change that step. Friction does not change the next step.

## Friction

Apply this when the envelope is read, before routing. Discovery and verify apply it too. Friction does not change `status`, the route, revisions, or `Next step`. Do not copy it into `Pending findings`. Do not create the suggested script and do not start a specialist to write it. The specialist does not write `.cursor/tooling-notes.md`.

When the list is non-empty, append each item to `.cursor/tooling-notes.md`. Create the file, with the heading `# Tooling notes`, when it is missing. Skip an item whose summary is already in the file. The notes file is not the Slice Completion Report. Each bullet is one line, with no `|` inside `summary`, `suggestion`, or `evidence`:

`- slice: timing | agent: analyze | kind: repeated-work | summary: ... | suggestion: ... | evidence: ...`

Use the envelope's `slice` and `agent`. Leave `slice` empty when the envelope leaves it empty.

```yaml
friction:
  - kind: repeated-work
    summary: Summed the same 6502 listing path by hand.
    suggestion: A listing summer that takes a from-label, a to-label, and a WSYNC beam position.
    evidence: Three upper-border paths counted from tools/dasm/space-invaders.lst.
```

## Out-of-scope findings

Follow Responsibilities in `AGENTS.md`. This section is the implement record. A missing `Pending findings`, `Dispatched finding`, or `Holding finding` line means `none`. A missing `Return to` line means empty.

A pending finding is one bullet, with no `|` inside `summary` or `evidence`:

`- route: analyze | id: | summary: ... | evidence: ...`

`Pending findings: none` means the list is empty.

When `Holding finding` is not `none`, stop and close with the Slice Completion Report before delegating. Dispatch it only when the user explicitly says to dispatch that finding: clear `Holding finding` and set `Next step` to its route. Drop it only when the user explicitly says to drop that finding: clear `Holding finding` and remove the matching pending bullet.

Before delegating a specialist, pass every pending bullet whose route is that specialist. When `Dispatched finding` is `none`, set it to those bullets. When it is already set, pass it and leave it in place. Leave the pending bullets in place until that specialist returns `completed`.

After reading the envelope, before the happy path:

1. When `Dispatched finding` is not `none` and `status` is `completed`, remove each pending bullet with the same route and summary. Set `Dispatched finding` to `none`.
2. When `Dispatched finding` is not `none` and `status` is not `completed`, set `Dispatched finding` to `none`. When a blocker has the same route and summary as a pending bullet, remove that bullet. Leave every other pending bullet in place.
3. Append every handoff finding to `Pending findings`. Skip a finding whose route and summary match a pending bullet. Do not store blockers here. Repeated blockers records them. Do not store route `parent` as a finding. Do not store friction here.
4. When a finding appended in step 3 has the same route and summary as a bullet removed in step 1, set `Holding finding` to that bullet.

Findings do not change the blocker route or the happy path. Apply Routing, then apply the finish redirect at the end of that section. Discovery uses the holding check, the delegation pass, and steps 1–4. It does not use this finish redirect.

## Repeated blockers

This section is the escape for a blocker route that is no longer making progress. Discovery uses it too. A missing `Routed blockers`, `Dropped blockers`, or `Holding blocker` line means `none`.

A blocker identity is one bullet, with no `|` inside `summary` or `evidence`. Keep `summary` and `evidence` on that one line:

`- route: analyze | id: | summary: ... | evidence: ...`

`id` may be empty. Implement review may use route `parent`. Each list holds one bullet per identity. `none` means the list is empty. `Holding blocker` is one bullet or `none`.

The same blocker is the same `route` and `summary` when the evidence is not materially different. Evidence is materially different when it adds or removes a fact, a path, a requirement id, a story id, or a symptom. Restating those facts is the same evidence. Timestamps and repeated diagnostics in command output are the same evidence.

A material artifact change clears `Routed blockers` and `Dropped blockers`. It leaves `Holding blocker` as it is. Any of these is a material artifact change:

- `behavior_changed` is `yes`
- `requirements_changed` is `yes`
- `acceptance_changed` is `yes`
- `files_changed` lists a file
- validate records a pass, or a failure whose text is materially different from the stored `Validation failure`

Clear the lists when the envelope is read, before choosing a route. Validate compares the new failure text before it overwrites `Validation failure`. When that line is set, compare with it. When it is empty, compare with the evidence of a `Routed blockers` bullet that has the same failure summary. The same evidence is not a material artifact change. The first failure, with an empty line and no such bullet, is a new route.

When `Holding blocker` is not `none`, stop before selecting a story, delegating, validating, or finishing. Report that blocker and ask whether to dispatch it again or drop it. Close with the Slice Completion Report.

- Dispatch only when the user explicitly says to dispatch that blocker. Remove it from `Holding blocker`, `Routed blockers`, and `Dropped blockers`. A validate identity uses its route as `Next step` and applies the validate status change. Any other implement blocker applies the route effects in Routing, using the current `Next step` as the blocked agent when that name is `code`, `test`, or `review`. Discovery sets `Next step` to the route and does not apply those implement effects. Route `parent` sets `Next step` to `validate`. Then continue this turn from Before delegating. The one-specialist stop applies to a specialist who just returned, so this user turn still delegates, validates, or finishes.
- Drop only when the user explicitly says to drop that blocker. Clear `Holding blocker`, remove the matching routed bullet, append the identity to `Dropped blockers`, set `Next step` to `suspended`, and stop. The story or slice stays unfinished.

When `Next step` is `suspended`, stop and close with the Slice Completion Report, including `Dropped blockers`. Dispatch a dropped blocker with the same dispatch rule. Naming a step is an explicit user instruction: implement accepts `analyze`, `spec`, `story`, `code`, `test`, `review`, `classify`, `validate`, or `finish`; discovery accepts `analyze`, `spec`, or `story`. Naming the held route dispatches it. Naming another step clears `Holding blocker`, leaves `Dropped blockers` in place, sets `Next step` to that name, and continues this turn.

Apply the following to one candidate after the material-change clear:

- `dropped` when `Dropped blockers` already holds that blocker. Skip it.
- `suspended` when `Routed blockers` already holds that blocker. Set `Holding blocker` to the stored bullet. Leave `Next step`, `Resume`, revisions, and story status unchanged. Stop, ask, and close with the Slice Completion Report.
- `route` otherwise. When `Routed blockers` holds the same route and summary and the evidence is materially different, replace that bullet. Otherwise append the identity. The caller then applies the route effects.

When every candidate is `dropped`, set `Next step` to `suspended` and stop.

Validate builds a candidate before it changes `Next step` from a failure:

- A missing solution or a format failure: route `code`, summary `format failure`.
- A build failure whose error paths are all under `tests/`: route `review`, summary `test build failure`.
- Any other build failure: route `code`, summary `build failure`.
- A test failure: route `review`, summary `test failure`.

The evidence is the text that step would store in `Validation failure`. A `route` result then applies the validate assignments below. A pass clears `Validation failure` and both lists, then sets the next step to `finish`.

## Defect

`/defect` records a playtest report and asks review to classify it. Classify is not acceptance. The parent does not choose `analyze`, `spec`, `code`, or `test`.

### Intake

Follow this subsection from Before delegating. Do not apply Classify handoff here.

When the user invokes `/defect` and `Next step` is already `classify`, replace `Defect`, `Defect story`, and `Defect requirement` from this report. Leave `Story` and every story status unchanged.

Otherwise, when the user invokes `/defect`:

- When `Holding finding` is not `none`, `Holding blocker` is not `none`, `Next step` is `suspended`, any story is `needs-reassessment`, any story is `in-progress`, or the active story is `needs-revalidation` and `Next step` is `validate` or `finish`: stop. Name that obligation. Do not write a defect. Do not delegate.
- Otherwise write `stories/implementation-state.md` from the template in Before delegating. Leave `Story` empty. Set `Next step` to `classify`. Write the three defect lines. Leave every story status unchanged.

When `Next step` is `classify` and `Defect` is empty, stop and ask for the observed behavior and the expected behavior. Do not delegate.

When this subsection did not stop, delegate `review` once. Pass `Classify`, the `Defect` line, `Defect story`, and `Defect requirement`. Do not pass `Validation failure`. Do not ask review to accept a story.

### Classify handoff

Follow this subsection from Routing, after Friction and Out-of-scope findings. The acceptance path that sends `review` to `validate` does not apply.

A `completed` handoff is `failed`. Classify never accepts. On `needs-user` or `failed`, leave `Next step` as `classify` and stop with `question` or `failure`.

A `blocked` handoff with a count of blockers other than one is `failed`. Stop. Leave `Next step` as `classify`. A route of `story` or `parent` is `failed`. Stop.

Apply Repeated blockers to that one candidate. Then:

- `analyze` or `spec`: set `Next step` to that route. Leave every story status unchanged. When the route is `analyze`, set `Routed through analyze` to `yes` and copy the summary into `Analyze note`. Pass the defect text, and the blocker `id` when it is set, with the later delegation.
- `code` or `test`: the blocker `id` is the story id. When `id` is missing, or that story is missing or `superseded`, stop. The handoff is `failed`. Leave story statuses unchanged. When a requirement that story cites is not `confirmed`, leave its status unchanged, set `Next step` to `story`, and stop. Otherwise point `Story` at that id. When the story is `done` or `needs-revalidation`, set it to `in-progress` in the story body and in `stories/INDEX.md`. When it is `ready` and its dependencies are satisfied, set it to `in-progress` the same way. When it is `ready` and a dependency is not satisfied, stop. The handoff is `failed`. Leave it `ready`. When it is `in-progress`, keep it. Set `Next step` to the route. Leave the rest of the state file in place. Do not push `Resume`.

Then stop. The next turn uses that route. An `analyze` or `spec` correction still follows Routing through `story` before `code`. The Impact scan still marks dependents `needs-revalidation`.

## Routing

Apply the envelope before the happy path. Clear `Routed blockers` and `Dropped blockers` when the handoff is a material artifact change. A `completed` handoff with blockers is `blocked`.

When `Next step` is `classify`, apply Classify handoff and stop. Do not apply the bullets below.

When the agent is `spec` and `status` is `completed` or `blocked`, run the Impact scan before the bullets below. When any story is `needs-reassessment`, clear `Resume`, set `Next step` to `story`, and stop. Do not apply this handoff's blocker route.

- `needs-user` or `failed`: leave `Next step` unchanged. Stop and close with the Slice Completion Report, including `question` or `failure`.
- `blocked`: do not take the happy path. Order candidates with route `parent` first, then `analyze`, `spec`, `story`, `code`, and `test`. Only `review` may use route `parent`. Apply Repeated blockers to the earliest candidate, then to the next earliest while the result is `dropped`. A `suspended` result stops before any route effect. When every candidate is `dropped`, follow Repeated blockers and stop.
- A `route` result for `parent` sets `Next step` to `validate`. Do not push `Resume`. Do not clear `Validation failure`. Report the summary, close with the Slice Completion Report, and stop.
- A `route` result for any other route applies the rest of these effects. When the blocked agent is `review`, clear `Validation failure`. When the blocked agent is `review`, the story is `needs-revalidation`, and the route is `code` or `test`, set the story to `in-progress` in the story body and in `stories/INDEX.md`. The implementation or tests no longer meet its still-confirmed requirements. When the route is `story`, set the story to `needs-reassessment`. Acceptance no longer matches those requirements, and the story agent supersedes `needs-reassessment` only. Pass every blocker with the chosen route. When the route is `analyze`, set `Routed through analyze` to `yes` and copy the summary into `Analyze note`. A 6502 or hardware misunderstanding routes to `analyze`. Do not send it to `code`. When the blocked agent is `code` or `test`, prepend that agent to `Resume` unless it is already the head. Then set `Next step` to the route.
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
- When the next step is `code`, select the story the state file will name. If the active story is still `in-progress`, every requirement it cites is `confirmed`, and its dependencies are satisfied, keep it. Otherwise, when a `needs-revalidation` story is eligible for review, set `Next step` to `review` for the lowest eligible id. Do not select it for `code`. Otherwise take the lowest `ready` id whose dependencies are satisfied. A `superseded` story does not stay active, including when its replacement is waiting on dependencies. A `needs-revalidation` story is not a `ready` candidate. Point the state file at the selected story. When the selected story is `ready`, start it. When a different story is selected and the previous story is still `in-progress`, set the previous story back to `ready`. Leave a previous `needs-revalidation` story in that status. When no story qualifies, stop and name the blocker.

When `analyze`, `spec`, or `story` would go to `review` and `Resume` is not empty, pop the head and go there instead. When `Resume` is empty and `Return to` is `finish`, set `Next step` to `finish` instead. Keep `Resume` when the step above is downstream work and is not the head. Leave `Return to` as `finish` until the story is marked done.

When a completed `code` or `test` agent's happy path is the head of `Resume`, pop it and take that step.

`Resume` is empty before `review` or `validate`. When it is not, stop and close with the Slice Completion Report for the broken stack. Do not review and do not validate.

When the chosen next step is `finish` and this section did not already stop, and `Pending findings` is not `none`, set `Return to` to `finish`. When the first pending bullet matches `Holding finding`, stop and close with the Slice Completion Report for that finding. Do not mark the story done. Otherwise set `Next step` to the route of the first pending bullet and stop. Do not mark the story done. The next turn delegates that specialist. Skip this redirect after `needs-user`, `failed`, or an earlier stop in this section.

## Validate

Run this step only when `Next step` is `validate`. Run the Impact scan first. When it sets `Next step` to `story`, stop and close with the Slice Completion Report. When `Resume` is not empty, stop and close with the Slice Completion Report for the broken stack. Do not validate.

From the repository root, in order:

1. `dotnet format`
2. `dotnet build`
3. `dotnet test`

Record pass or failure. Leave an `in-progress` story `in-progress`. Leave a `needs-revalidation` story `needs-revalidation`. Do not classify a failure in this chat. Apply Repeated blockers to a failure before changing `Next step`. Store the failure text in `Validation failure` only when the result is `route`. The assignments below apply only on `route`.

- A missing solution or a format failure sets the next step to `code`.
- A build failure whose error paths are all under `tests/` sets the next step to `review`.
- Any other build failure sets the next step to `code`.
- When the story is `needs-revalidation` and this step sets the next step to `code`, set the story to `in-progress` in the story body and in `stories/INDEX.md`.
- A test failure sets the next step to `review`.
- All three passing clears `Validation failure`, `Routed blockers`, and `Dropped blockers`, and sets the next step to `finish`.

Stop after recording the next step. When Happy path continues, do not append the report and do not return to the user. Otherwise close with the Slice Completion Report.

## Finish

Every stop in this section closes with the Slice Completion Report, unless Happy path continues to another story. Run this step only when `Next step` is `finish`. Run the Impact scan first. When it sets `Next step` to `story`, stop. Do not mark the story `done`. When the scan sets this story to `needs-revalidation`, stop. Do not mark it `done`.

When `Pending findings` is not `none`, set `Return to` to `finish`. When the first pending bullet matches `Holding finding`, stop and close with the Slice Completion Report for that finding. Do not mark the story done. Otherwise set `Next step` to the route of the first pending bullet and stop. Do not mark the story done. Do not write the finding. The next turn delegates that specialist.

When `Routed through analyze` is `yes`, confirm the corrected fact is in `analysis/` or `.cursor/docs/` and that both indexes were updated. When that lesson is missing, set the next step to `analyze` and stop. Do not write the lesson in this chat.

Mark the story `done` only when every requirement it cites is still `confirmed`. When one is not, set `Next step` to `story` and stop. Do not mark it `done`.

Then:

- Set the story to `done` in the story body and in `stories/INDEX.md`.
- Delete `stories/implementation-state.md`.
- Report the story id and title, files changed, command results, requirement ids covered, outstanding issues, and the next story to review or start. Name the lowest eligible `needs-revalidation` story when one exists. Otherwise name the next `ready` story whose dependencies are now satisfied. When Happy path continues to that story, do not append the report yet. Otherwise append the Slice Completion Report.

## Projects

The game library and its test project take their name from the story outcome. When a game library already exists, use it. When the story does not name a project and no game library exists, stop and ask. Do not take the name from the repository folder.

Game behavior lives in `src/<game>/`. Story acceptance tests and this game's regressions live in `tests/<game>.Tests/`.

`src/Atari2600` and `tests/Atari2600.Tests` follow the same portability rule as `.cursor/docs/`: they can be copied to another port unchanged. They hold shared observable platform rules that game code calls. `Atari2600` does not reference the game library. Create both projects only on the story that extracts that platform behavior, and only when a platform document already describes it. A regression of this game stays in the game test project.

Follow `.cursor/rules/target-stack.mdc` for the target framework, nullable reference types, the test template, and the game framework. Add projects to the solution at the repository root, named for the game library.

## Ralph driver

Apply this only when the user prompt contains the exact token `RALPH_DRIVER`. A chat `/implement` does not. The story cap in Happy path is one story for this prompt. Write `.cursor/ralph-result.md` after the Slice Completion Report, then end the turn. Overwrite the file. Do not write the report into it. Do not write it on any other turn. Specialists do not write it. Do not start another story.

`RALPH_CONTINUE_PAST_FRICTION` is a second token. Counted friction is this turn's envelope `friction` list. When the token is absent, every item counts. When the token is present, an item counts only if this turn appended it to `.cursor/tooling-notes.md`. An item the Friction procedure skipped, because that summary was already in the file, does not count.

```markdown
# Ralph result

- Status: continue
- Reason: continue
```

`Status` is `continue` or `stop`. `Reason` is `continue`, `question`, `friction`, `failed`, or `complete`. Use `continue` for both fields only when every line below is true:

- The handoff is not `failed` and not `needs-user`. A missing envelope is `failed`. A stop before a specialist runs has no handoff; that is not `failed`.
- This turn did not ask the user a question. A missing game-library name is a question. An empty defect at `classify` is a question.
- `Holding finding` is `none` and `Holding blocker` is `none`.
- `Next step` is not `suspended`.
- Counted friction is empty.
- Implement still has work. The state file exists and `Next step` is `code`, `test`, `review`, `validate`, `finish`, `analyze`, `spec`, `story`, or `classify` with a non-empty `Defect`, or this turn marked the story done and Before delegating would select another story.

Otherwise `Status` is `stop` and `Reason` is the first match:

- `failed` when the handoff is `failed`.
- `question` when the handoff is `needs-user`, this turn asked the user a question, a finding or blocker is held, or `Next step` is `suspended`.
- `friction` when counted friction is not empty.
- `complete` when no story qualifies.
