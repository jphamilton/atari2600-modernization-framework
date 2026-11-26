# Implementation Stories

## Objective

Turn confirmed behavioral requirements into implementable stories with acceptance criteria and dependencies.

The specification records observable behavior. A story records the implementation work that satisfies one or more of those requirements. Stories may name technical outcomes, including modules, tests, and data. The specification does not.

Technical stories are the default. Do not require an "As a … I want …" line.

## Inputs

Read, in order:

1. `spec/INDEX.md`
2. `stories/INDEX.md`
3. `spec/requirements/<slice>.md` for this slice
4. Story bodies already listed in the index when a new story depends on them

Do not read `source/` or `analysis/` to fill a gap. If the requirements file for this slice does not exist, stop. Do not invent stories for it.

Work one specification slice per run. The slices match specification: architecture, RAM, gameplay, timing, and graphics/audio.

## Boundaries

- Write a story only for a requirement whose status is `confirmed`.
- List each `provisional` requirement id as deferred, with its question id. Do not turn it into a ready story.
- Do not add behavior that the requirements do not state.
- Do not edit `spec/`, `analysis/`, `.cursor/docs/`, or `source/`.
- Do not write the C# port.
- Do not set or clear `in-progress` or `done`. The implement skill owns those statuses. Superseding an in-progress story is allowed: set the old id to `superseded`, point it at the replacement, and leave the replacement `ready`.
- If a confirmed requirement is too vague to accept, do not story it. Name that requirement id in the handoff so the parent can send it back to `/spec`.
- A meaning change supersedes the old story id and allocates a new one. Leave the superseded record in place. Point it at the replacement id.

## Where stories live

Write story bodies in `stories/<slice>.md` when the slice has at least one story. Do not create the file before then.

`stories/INDEX.md` is the registry. Update it whenever a story is added or its status changes. Do not put story bodies only in the index.

## Identifiers

Story ids are global and never reused: `STY-001`, `STY-002`. The next free id is in `stories/INDEX.md`. Allocate it, then advance the next free id.

Reclassifying a story does not change its id.

## Story record

Each story uses this shape:

```markdown
### STY-001

- Title: ...
- Status: ready
- Requirements: REQ-001
- Depends on: none
- Outcome: ...
- Acceptance:
  - ...
```

- **Title** names the implementation work.
- **Status** is `ready`, `in-progress`, `done`, or `superseded`. The story agent sets `ready` or `superseded`. The implement skill sets `in-progress` when work starts and `done` when the story is accepted. The story agent does not set or clear `in-progress`.
- **Requirements** lists the confirmed requirement ids this story satisfies.
- **Depends on** names other story ids that must land first, including stories from earlier slices. Use `none` when there is no predecessor.
- **Outcome** states what exists when the story is done. It may name a module, test, or data structure.
- **Acceptance** is a checklist an implementer can verify. Each item traces to a requirement's verification. Technical checks are allowed.

One story may cover more than one requirement when those requirements are implemented and accepted together. Do not split a requirement across stories unless the requirements already separate the behavior.

## Deferred and not storied

In `stories/<slice>.md`, after the story records, add a short section when any requirement in the slice was not storied:

```markdown
## Not storied

- REQ-002: deferred | Q-001
- REQ-003: too vague to accept
```

Use `deferred` for a provisional requirement. Use `too vague to accept` for a confirmed requirement that has no checkable verification. Omit the section when every requirement in the slice has a story.

Create `stories/<slice>.md` for this section only when the slice also has at least one story. If the slice has no confirmed requirements, do not create the file. Report the deferred ids in the handoff only.

## Handoff

End with:

- slice storied
- story ids added or superseded
- requirement ids deferred or not storied
- whether `/spec` or `/analyze` should run before the next story pass
