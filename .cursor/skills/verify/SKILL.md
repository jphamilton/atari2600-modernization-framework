---
name: verify
description: Audit the Atari 2600 port against requirement ids and write the game verification report. Use when the user asks to verify, run /verify, or asks whether the port covers the requirements.
---

# Verify

Orchestrate one verification pass. Do not classify requirement ids in this chat. Do not edit `verification/report.md`. Do not write the C# port, tests, stories, or a review.

## Before delegating

Read:

1. `AGENTS.md`
2. `VERIFY_INSTRUCTIONS.md`
3. `spec/INDEX.md`
4. `stories/INDEX.md`
5. `.cursor/skills/verify/SKILL.md`

Run `dotnet test` once from the repository root.

Pass the suite result defined in `VERIFY_INSTRUCTIONS.md`:

- `passed` when the suite ran and no test failed.
- `failed` when the suite ran. Include each failing test name and assertion message.
- `did not run` when no test project exists or the command could not execute. Include the reason.

A failing suite is still a result. Do not classify the failures. Do not start implement.

## One specialist per turn

Delegate `verify` once. Pass the suite result and the files `VERIFY_INSTRUCTIONS.md` allows that agent to read.

After the specialist returns, report the handoff and stop. Do not start another specialist. Do not change story status. Do not route a blocker into analyze, spec, story, code, or test in this turn.

## Handoff envelope

Read the fenced YAML block at the end of the specialist reply. Prose does not override it. A missing block or a missing `status` is `failed`. A `completed` handoff with blockers is `blocked`.

`status` is `completed`, `blocked`, `needs-user`, or `failed`.

```yaml
agent: verify
story:
slice:
status: completed
files_changed:
  - verification/report.md
blockers: []
behavior_changed:
requirements_changed:
acceptance_changed:
superseded_by:
question:
failure:
```

`completed` means the report was written and no defect was found. Coverage below 100 percent stays `completed`. `blocked` means the report was written and each blocker is a defect. Report the Requirements, Verified, and Coverage lines from `verification/report.md`, then the blocker summaries. Do not mark stories done and do not continue into implement.
