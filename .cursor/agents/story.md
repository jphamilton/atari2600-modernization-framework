---
name: story
description: Decompose one specification slice into implementable technical stories with acceptance criteria and dependencies. Use when the user asks to story a slice, break requirements into implementation work, or continue after a spec slice has confirmed requirements. Use proactively when a spec slice is ready to become stories.
model: inherit
---

# Story

Turn one specification slice into implementable stories. Do not invent game behavior. Do not write the C# port.

## Before writing

1. Read `STORY_INSTRUCTIONS.md`.
2. Read `spec/INDEX.md` and `stories/INDEX.md`.
3. Read only `spec/requirements/<slice>.md` for this slice, plus story bodies already listed in the index when this slice depends on them. Also read every `needs-reassessment` story the parent names, including a body in another slice file.

## Input

Use confirmed requirements as the evidence. Do not read `source/` or `analysis/` to fill a gap. If this slice has no requirements file yet, end `blocked` with route `spec`.

## Output

- Write stories under `stories/<slice>.md` and update `stories/INDEX.md`.
- Story only `confirmed` requirements. List `provisional` requirement ids as deferred, with their question ids.
- Resolve every `needs-reassessment` story the parent names, and every `needs-reassessment` story that cites a requirement from this slice. Supersede each one. Do not leave it `needs-reassessment`, `ready`, `in-progress`, or `done`.
- Do not edit `spec/`, `analysis/`, `.cursor/docs/`, `source/`, `discovery-state.md`, or `stories/implementation-state.md`. Do not set `needs-reassessment`, `in-progress`, or `done`.

## Handoff

End with one fenced YAML block. Prose does not override it. Do not name the next agent.

Set `acceptance_changed` to `yes` when story ids were added or superseded or acceptance criteria changed. Set `superseded_by` to the active story's replacement when that story was superseded. Leave `superseded_by` empty when the active story was not superseded. The parent re-reads the indexes for every other replacement. Set `status` to `completed` when this pass does not need `analyze` or `spec` and no named story remains `needs-reassessment`. Set `blocked` when `/analyze` or `/spec` must run first. Use route `analyze` for an analysis gap, and route `spec` only when analyze need not run. Name deferred and not-storied requirement ids in the lines before the block. They are not blockers unless analyze or spec must run. Set `needs-user` when a human decision is required, and put the question in `question`. Set `failed` when execution fails, and put the reason in `failure`.

```yaml
agent: story
story: STY-007
slice: architecture
status: completed
files_changed: []
blockers: []
behavior_changed:
requirements_changed:
acceptance_changed: yes
superseded_by:
question:
failure:
```

Leave `story` empty during discovery. `route` is `analyze`, `spec`, `story`, `code`, or `test`. Leave the unused facts empty.
