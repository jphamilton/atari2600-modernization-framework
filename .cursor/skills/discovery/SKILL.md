---
name: discovery
description: Sequence Atari 2600 port discovery one slice at a time by delegating to the analyze, spec, and story subagents. Use when the user asks to run discovery, continue the next slice, or move from assembly through requirements into implementation stories.
---

# Discovery

Orchestrate one slice. Do not analyze, specify, or write stories in this chat. Do not write the C# port.

## Before delegating

Read:

1. `AGENTS.md`
2. `analysis/INDEX.md`
3. `spec/INDEX.md`
4. `spec/questions-for-analysis.md`
5. `stories/INDEX.md`

If the user names a slice, use that slice. Otherwise take the first slice in this order that is not yet storied: architecture, RAM, gameplay, timing, graphics/audio.

## One specialist per turn

Delegate once, then stop after the handoff.

1. Open questions that block this slice go to the `analyze` subagent. Analyze does not edit `spec/`.
2. After analysis changes, delegate the same slice to the `spec` subagent.
3. A slice with analysis and no requirements goes to the `spec` subagent.
4. A slice with confirmed requirements and no stories goes to the `story` subagent.
5. A slice whose confirmed requirements are already storied is done. Name the next slice and stop.

Pass the slice name and the files the specialist is allowed to read. Do not start implement or verify.
