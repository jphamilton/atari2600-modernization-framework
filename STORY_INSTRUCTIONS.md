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
- Report a requirement, analysis, or platform defect under Responsibilities in `AGENTS.md`. A requirement defect routes to `spec`. An analysis or platform defect routes to `analyze`.
- Do not write the C# port.
- Do not set or clear `in-progress`, `needs-reassessment`, `needs-revalidation`, or `done`. The implement skill owns those statuses. The parent sets `needs-reassessment`. Clear it only by superseding the story. The parent sets `needs-revalidation`. Do not set, clear, or supersede it.
- Supersede every `needs-reassessment` story the parent names. Also supersede every `needs-reassessment` story that cites a requirement from this slice, including a story whose body is in another slice file. Leave every `needs-revalidation` story unchanged.
- If a confirmed requirement is too vague to accept, do not story it. Name that requirement id in the handoff so the parent can send it back to `/spec`.
- A meaning change supersedes the old story id and allocates a new one. Leave the superseded record in place. Set `Superseded by` to the replacement id.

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
- Superseded by: none
- Requirements: REQ-001
- Depends on: none
- Outcome: ...
- Acceptance:
  - ...
```

- **Title** names the implementation work.
- **Status** is `ready`, `in-progress`, `needs-reassessment`, `needs-revalidation`, `done`, or `superseded`. The story agent sets `ready` or `superseded`. The parent sets `needs-reassessment` when a cited requirement is not `confirmed`. The parent sets `needs-revalidation` when a `done` or `in-progress` story depends on a story whose requirements are no longer confirmed. The implement skill sets `in-progress` when work starts and `done` when the story is accepted. The story agent does not set or clear `in-progress`, `needs-reassessment`, `needs-revalidation`, or `done`.
- **Superseded by** is `none` unless this story is `superseded`. Then it is the replacement story id, or `none` when no `confirmed` requirement replaces the work.
- **Requirements** lists the confirmed requirement ids this story satisfies.
- **Depends on** names other story ids that must land first, including stories from earlier slices. Use `none` when there is no predecessor. A replacement story depends on the replacements of the stories its predecessor depended on.
- **Outcome** states what exists when the story is done. It may name a module, test, or data structure. When the story replaces a superseded story, the outcome names that story and reassesses its implementation and acceptance tests.
- **Acceptance** is a checklist an implementer can verify. Each item traces to a requirement's verification. Technical checks are allowed.

One story may cover more than one requirement when those requirements are implemented and accepted together. Do not split a requirement across stories unless the requirements already separate the behavior.

## Reassessment

Resolve every `needs-reassessment` story in this pass. Do not leave that story `done`, `ready`, `in-progress`, or `needs-reassessment`. Do not change a `needs-revalidation` story.

Set each of those stories to `superseded`. When a `confirmed` requirement replaces the invalidated one, allocate a new `ready` story that cites the confirmed requirements this work still satisfies, including that replacement. A requirement that is still `confirmed` does not become unstoried because its previous story was superseded. When the replacement requirement is not `confirmed`, set `Superseded by` to `none` and record the requirement under `Not storied`.

The new story's outcome names the superseded story. Code and test reassess that implementation and those acceptance tests.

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
- `needs-reassessment` story ids resolved
- requirement ids deferred or not storied
- whether `/spec` or `/analyze` should run before the next story pass
