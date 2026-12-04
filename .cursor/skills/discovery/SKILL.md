---
name: discovery
description: Sequence Atari 2600 port discovery one slice at a time by delegating to the analyze, spec, and story subagents. Use when the user asks to run discovery, continue the next slice, or move from assembly through requirements into implementation stories.
---

# Discovery

Orchestrate one slice. Do not analyze, specify, or write story content in this chat. Do not write the C# port. The parent may write `discovery-state.md`. It may also apply the Impact status change in `.cursor/skills/implement/SKILL.md`: set a story to `needs-reassessment` or `needs-revalidation` in the story body and in `stories/INDEX.md`. Do not write `stories/implementation-state.md`. Do not write a replacement story. Project-wide knowledge and defect obligations are in `AGENTS.md` under Responsibilities. Fulfill them by delegation.

## Before delegating

Read:

1. `AGENTS.md`
2. `analysis/INDEX.md`
3. `spec/INDEX.md`
4. `spec/questions-for-analysis.md`
5. `stories/INDEX.md`
6. `discovery-state.md` when it exists
7. `spec/requirements/<slice>.md` and `stories/<slice>.md` when they exist

While `discovery-state.md` exists, continue its slice even if the user names another slice.

When `Holding finding` is not `none`, when `Holding blocker` is not `none`, or when `Next step` is `suspended`, follow Out-of-scope findings and Repeated blockers in `.cursor/skills/implement/SKILL.md` before any other action. When that resolution stops, stop.

Apply the Impact status change before delegating. When a story that cites a requirement in this slice is `needs-reassessment`, set `Next step` to `story`. Pass those story ids and the requirement ids that are not `confirmed`. Report that each affected story's implementation and acceptance tests must be reassessed. While the file exists and no such story is `needs-reassessment`, delegate the recorded next step. `Next step` is the routing authority while the file exists.

If the file does not exist, pick the slice. If the user names a slice, use that slice. Otherwise take the first slice in this order that is not finished: architecture, RAM, gameplay, timing, graphics/audio.

A finished slice has matching revisions, no open question for that slice, and every confirmed requirement either storied or recorded as not storied. Ignore `superseded` stories. A slice is not finished while any other story that cites its requirements is `needs-reassessment`, or cites a requirement that is not `confirmed`. `needs-revalidation` does not block finishing a slice. An open question blocks the slice when it blocks a requirement in that slice, or when it blocks nothing and names the slice.

Create `discovery-state.md` at the repository root only when no state file exists and the chosen slice is not finished. The revision fields are discovery pass counts written by the parent, not headers inside `analysis/` or `spec/`. The file does not notice hand-edits made outside discovery. A cold start with both analysis and a requirements file treats those revisions as equal. Only an analyze handoff that writes `analysis/` or `.cursor/docs/` advances the analysis revision. Do not copy open questions or a status into the file. The file's presence means the slice is in progress.

Set the fields in this order:

- Ignore `superseded` stories. Another story cites a requirement in this slice and is `needs-reassessment`, or cites a requirement that is not `confirmed`: apply the Impact status change, then `story`. If analysis already exists, analysis revision is `1`. If a requirements file already exists, specification revision is `1`. Otherwise specification revision is `none`.
- No analysis document for the slice: `analyze`, analysis revision `0`, specification revision `none`.
- An open question blocks the slice: `analyze`. If analysis already exists, analysis revision is `1`. If a requirements file already exists, specification revision is `1`. Otherwise specification revision is `none`.
- Analysis exists and the slice has no requirements file: `spec`, analysis revision `1`, specification revision `none`.
- A `confirmed` requirement has no story and is not listed under `Not storied`: `story`, both revisions `1`. Provisional requirements do not schedule another story pass.
- Otherwise the slice is done. Do not create the file. Name the next slice, close with the Slice Completion Report, and stop.

```markdown
# Discovery state

- Slice: architecture
- Next step: analyze
- Analysis revision: 0
- Specification revision: none
- Pending findings: none
- Dispatched finding: none
- Holding finding: none
- Routed blockers: none
- Dropped blockers: none
- Holding blocker: none
```

The parent owns this file. Specialists do not edit it. Delete it when the slice is finished, `Pending findings` is `none`, `Holding blocker` is `none`, and `Next step` is not `suspended`.

## One specialist per turn

Delegate once. After the specialist returns, set `Next step` from the rules below, close with the Slice Completion Report in `.cursor/skills/implement/SKILL.md`, and stop. Do not start the next specialist. When the user prompt contains the exact token `RALPH_DRIVER`, apply Ralph driver after that report, including a stop that happens before a specialist runs.

Pass the slice name, the files the specialist is allowed to read, and any pending findings whose route is that specialist. Do not start implement or verify.

## Routing

Read the fenced YAML envelope defined in `.cursor/skills/implement/SKILL.md`. Prose does not override it. A missing block or a missing `status` is `failed`. A `completed` handoff with blockers is `blocked`. This skill has no resume stack.

Record, hold, and pass findings with the Out-of-scope findings procedure in `.cursor/skills/implement/SKILL.md`, including `Holding finding`. Apply the Friction procedure in that skill. Do not route friction. Apply Repeated blockers from that skill, including the material-change clear, the hold check, and `suspended`. Discovery has no `Return to`, no finish redirect, and no validate step. A missing findings line or blocker line in `discovery-state.md` means `none`.

When the agent is `spec` and `status` is `blocked`, apply the Impact status change before the `blocked` rule. When a story that cites a requirement in this slice is `needs-reassessment`, set `Next step` to `story`, close with the Slice Completion Report, and stop. Pass those story ids. Do not apply this handoff's blocker route. Leave the specification revision unchanged.

`failed` or `needs-user`: do not advance a revision. Do not change `Next step`. Stop and close with the Slice Completion Report, including `failure` or `question`.

`blocked`: do not treat an unanswered pass as progress. When no blocker has route `analyze` or `spec`, leave `Next step` unchanged, name the blockers, close with the Slice Completion Report, and stop. Otherwise those blockers are the candidates, and `analyze` is earlier than `spec`. Apply Repeated blockers to the earliest candidate, then to the next while the result is `dropped`. A `suspended` result stops before any revision or `Next step` change. When `agent` is `analyze` and `behavior_changed` is `no`, name those questions. When every candidate is `dropped`, follow Repeated blockers and stop. When the result is `route`, set `Next step` to that route. When `agent` is `analyze` and `behavior_changed` is `yes`, increment the analysis revision. A routed `spec` blocker leaves the specification revision unchanged.

`completed`:

- After `analyze`, if `behavior_changed` is `yes`, increment the analysis revision and set the next step to `spec`, including when requirements or stories already exist. If `behavior_changed` is `no`, do not bump the revision. Set the next step to `spec`.
- After `spec`, set the specification revision equal to the analysis revision. Apply the Impact status change. Then set the next step to `story` when `requirements_changed` is `yes`, any story that is not `superseded` and cites a requirement in this slice is `needs-reassessment` or cites a requirement that is not `confirmed`, or any confirmed requirement is still unstoried. Pass the affected story ids on that story pass. When no requirement remains to story, no open question blocks the slice, and no story that is not `superseded` cites a requirement in this slice that is not `confirmed`, delete the file, name the next slice, and close with the Slice Completion Report.
- After `story`, leave the revisions unchanged. A story still `needs-reassessment` makes the handoff `failed`. Stop. Do not delete the file. When a confirmed requirement is still unstoried and not listed under `Not storied`, keep the next step at `story`. When every confirmed requirement is storied or recorded as not storied, no open question blocks the slice, and no story that is not `superseded` cites a requirement in this slice that is not `confirmed`, delete the file, name the next slice, and close with the Slice Completion Report.

After those bullets, when the chosen result is to delete the file and `Pending findings` is not `none`, keep the file. When the first pending bullet matches `Holding finding`, stop and close with the Slice Completion Report for that finding. Otherwise set `Next step` to the route of the first pending bullet. The next turn delegates that specialist. Close with the Slice Completion Report.

## Ralph driver

Apply this only when the user prompt contains the exact token `RALPH_DRIVER`. A chat `/discovery` does not. Write `.cursor/ralph-result.md` after the Slice Completion Report, then end the turn. Overwrite the file. Do not write the report into it. Do not write it on any other turn. Specialists do not write it. Do not start another specialist.

`RALPH_CONTINUE_PAST_FRICTION` is a second token. Counted friction is this turn's envelope `friction` list. When the token is absent, every item counts. When the token is present, an item counts only if this turn appended it to `.cursor/tooling-notes.md`. An item the Friction procedure skipped, because that summary was already in the file, does not count.

```markdown
# Ralph result

- Status: continue
- Reason: continue
```

`Status` is `continue` or `stop`. `Reason` is `continue`, `question`, `friction`, `failed`, or `complete`. Use `continue` for both fields only when every line below is true:

- The handoff is not `failed` and not `needs-user`. A missing envelope is `failed`. A stop before a specialist runs has no handoff; that is not `failed`.
- The handoff is not `blocked`, or that `blocked` handoff routed to `analyze` or `spec`.
- `Holding finding` is `none` and `Holding blocker` is `none`.
- `Next step` is not `suspended`.
- Counted friction is empty.
- Discovery still has work. The state file exists and `Next step` is `analyze`, `spec`, or `story`, or this turn finished the slice and Before delegating still has an unfinished slice.

Otherwise `Status` is `stop` and `Reason` is the first match:

- `failed` when the handoff is `failed`.
- `question` when the handoff is `needs-user`, a finding or blocker is held, `Next step` is `suspended`, or a `blocked` handoff did not route to `analyze` or `spec`.
- `friction` when counted friction is not empty.
- `complete` when no unfinished slice remains.
