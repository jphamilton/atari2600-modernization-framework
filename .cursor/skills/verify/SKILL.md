---
name: verify
description: Audit the Atari 2600 port against requirement ids and write the game verification report. Use when the user asks to verify, run /verify, or asks whether the port covers the requirements.
---

# Verify

Orchestrate one verification pass. Do not classify requirement ids in this chat. Do not edit `verification/report.md`. Do not write the C# port, tests, stories, analysis, platform documents, requirements, or a review. Project-wide knowledge and defect obligations are in `AGENTS.md` under Responsibilities. This pass records them in the verification report and does not delegate a follow-up specialist.

## Before delegating

Read:

1. `AGENTS.md`
2. `VERIFY_INSTRUCTIONS.md`
3. `spec/INDEX.md`
4. `stories/INDEX.md`
5. `.cursor/skills/verify/SKILL.md`

Delete the generated `TestResults` directory, then run this once from the repository root:

`dotnet test --results-directory TestResults --logger trx`

Do not set `LogFileName`. One shared file name is overwritten when more than one test assembly runs.

Pass the run defined in `VERIFY_INSTRUCTIONS.md`:

- `did not run`, and the reason, when the command cannot execute, the build fails, or it writes no `*.trx` file.
- `ran`, the process exit code, and every `*.trx` path, when it writes at least one `*.trx` file. Pass those paths when the exit code is non-zero.

Do not reduce the run to the names of failing tests. Do not classify the results. Do not start implement.

## One specialist per turn

Delegate `verify` once. Pass the run and the files `VERIFY_INSTRUCTIONS.md` allows that agent to read. The specialist reads the TRX files and does not run `dotnet test`.

After the specialist returns, apply the Friction procedure in `.cursor/skills/implement/SKILL.md`. Do not route friction. Close with the Slice Completion Report in that skill and stop. Do not start another specialist. Do not change story status. Do not route a blocker into analyze, spec, story, code, or test in this turn.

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
findings: []
friction: []
```

`findings` lists discoveries that do not prevent the report from being written. The verify specialist copies them into the report. A missing `findings` key means there are none.

`completed` means the report was written and no defect was found. Coverage below 100 percent stays `completed`. `blocked` means the report was written and each blocker is a defect. The usual summary reports the Requirements, Verified, and Coverage lines from `verification/report.md`, then the blocker summaries, then each Findings entry with its route. Then append the Slice Completion Report. Do not mark stories done, do not record the findings in `discovery-state.md` or `stories/implementation-state.md`, and do not continue into implement or discovery. A later run picks up a finding from the report when the user points that run at it.
