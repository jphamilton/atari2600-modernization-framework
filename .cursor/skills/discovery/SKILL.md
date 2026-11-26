---
name: discovery
description: Sequence Atari 2600 port discovery one slice at a time by delegating to the analyze, spec, and story subagents. Use when the user asks to run discovery, continue the next slice, or move from assembly through requirements into implementation stories.
---

# Discovery

Orchestrate one slice. Do not analyze, specify, or write stories in this chat. Do not write the C# port. The parent may write only `discovery-state.md`.

## Before delegating

Read:

1. `AGENTS.md`
2. `analysis/INDEX.md`
3. `spec/INDEX.md`
4. `spec/questions-for-analysis.md`
5. `stories/INDEX.md`
6. `discovery-state.md` when it exists
7. `spec/requirements/<slice>.md` and `stories/<slice>.md` when they exist

While `discovery-state.md` exists, continue its slice even if the user names another slice. Delegate the recorded next step. `Next step` is the routing authority while the file exists.

If the file does not exist, pick the slice. If the user names a slice, use that slice. Otherwise take the first slice in this order that is not finished: architecture, RAM, gameplay, timing, graphics/audio.

A finished slice has matching revisions, no open question for that slice, and every confirmed requirement either storied or recorded as not storied. An open question blocks the slice when it blocks a requirement in that slice, or when it blocks nothing and names the slice.

Create `discovery-state.md` at the repository root only when no state file exists and the chosen slice is not finished. The revision fields are discovery pass counts written by the parent, not headers inside `analysis/` or `spec/`. The file does not notice hand-edits made outside discovery. A cold start with both analysis and a requirements file treats those revisions as equal. Only an analyze handoff that writes `analysis/` or `.cursor/docs/` advances the analysis revision. Do not copy open questions or a status into the file. The file's presence means the slice is in progress.

Set the fields in this order:

- No analysis document for the slice: `analyze`, analysis revision `0`, specification revision `none`.
- An open question blocks the slice: `analyze`. If analysis already exists, analysis revision is `1`. If a requirements file already exists, specification revision is `1`. Otherwise specification revision is `none`.
- Analysis exists and the slice has no requirements file: `spec`, analysis revision `1`, specification revision `none`.
- A `confirmed` requirement has no story and is not listed under `Not storied`: `story`, both revisions `1`. Provisional requirements do not schedule another story pass.
- Otherwise the slice is done. Do not create the file. Name the next slice and stop.

```markdown
# Discovery state

- Slice: architecture
- Next step: analyze
- Analysis revision: 0
- Specification revision: none
```

The parent owns this file. Specialists do not edit it. Delete it when the slice is finished.

## One specialist per turn

Delegate once. After the specialist returns, set `Next step` from the rules below, report the handoff, and stop. Do not start the next specialist.

Pass the slice name and the files the specialist is allowed to read. Do not start implement or verify.

## Routing

- After `analyze`, if it wrote analysis or platform docs, increment the analysis revision and set the next step to `spec`, including when requirements or stories already exist. If it wrote nothing and the same questions are still open, do not bump the revision. Leave the file unchanged, stop, and name those questions.
- After `spec`, if it leaves an open question for this slice, leave the specification revision behind and set the next step to `analyze`. Otherwise set the specification revision equal to the analysis revision. Then set the next step to `story` when requirement ids were added or superseded, or any confirmed requirement is still unstoried. When no open question remains and nothing remains to story, delete the file and name the next slice.
- After `story`, leave the revisions unchanged. If the handoff says analyze should run, set the next step to `analyze`. If it says spec should run and does not say analyze, set the next step to `spec`. If the handoff does not send the slice back and a confirmed requirement is still unstoried and not listed under `Not storied`, keep the next step at `story`. If the handoff does not send the slice back and every confirmed requirement is storied or recorded as not storied, delete the file and name the next slice.
