# Game Verification

## Objective

Classify every requirement id and write the game verification report.

The report answers which requirement ids the port demonstrates. It is a traceability matrix. It is not a story review and it does not judge code architecture.

Review checks one story. Verification checks the set of requirement ids.

## Inputs

Read, in order:

1. `spec/INDEX.md`
2. `spec/questions-for-analysis.md`
3. `spec/requirements/<slice>.md` for every slice that exists
4. `stories/INDEX.md`
5. `stories/<slice>.md` for every slice that exists
6. Game tests under `tests/<game>.Tests`
7. `tests/Atari2600.Tests` when that project exists, only to detect game requirement ids cited there
8. `analysis/INDEX.md` and the analysis documents the index lists
9. The run outcome and every TRX path the parent passed with the delegation. Read each TRX file.

A game test cites a requirement when a comment on that test contains the id, written `REQ-` plus digits, as in `// Locks REQ-001.`

Do not read `source/`. Do not run `dotnet test`. Do not edit code, tests, `spec/`, `stories/`, `analysis/`, `.cursor/docs/`, or story status. Write only `verification/report.md`. Replace that file on each run.

## Executed results

The parent passes `ran` or `did not run`. On `ran`, it passes the process exit code and every `*.trx` path from that run. Read those files. Exit code 0 is not an executed pass.

A `UnitTestResult` belongs to a source test when `testName`, with any parameter list removed, is `{namespace}.{class}.{method}`. Every row for that method counts. One skipped theory case keeps that test from executed and passed.

- **Executed and passed.** The outcome is `Passed`, and the test has at least one such row.
- **Failing outcome.** The outcome is `Failed`, `Error`, `Timeout`, or `Aborted`.
- **Not executed.** The test has no matching row, or a matching row has any other outcome, including `NotExecuted`.

## Denominator

The denominator is every requirement whose status is not `superseded`.

Coverage is the verified count divided by the denominator, expressed as the nearest whole percent. Round half up. When the denominator is 0, coverage is 0%.

Superseded ids are excluded from the denominator, the status counts, and the matrix. List them under `Superseded`. A superseded id is not verified.

## One row per requirement

Apply the first matching class. Each requirement in the denominator has one row. The verification cell is one of `Passed`, `Untested`, `Failed`, `Mismatch`, `Missing`, or `Blocked`.

The story cell lists every story that cites the requirement and is not `superseded`, comma-separated. Use `None` when no such story exists.

1. **Blocked by analysis.** Status is `provisional`, or an open question in `spec/questions-for-analysis.md` names this id after `blocks`. Verification cell: `Blocked`.
2. **Not implemented.** Status is `confirmed`, and either any citing story is `needs-reassessment` or `needs-revalidation`, or no citing story is `done` or `in-progress`. A `needs-reassessment` or `needs-revalidation` story does not count as `done`. Verification cell: `Missing`.
3. **Failed.** A citing game test has a failing outcome in this run. Verification cell: `Failed`. This row counts as implemented, not verified. The blocker names that `testName` and the `Output/ErrorInfo/Message`.
4. **Mismatch.** A test cites the id, no citing test has a failing outcome in this run, and a citing test does not assert that requirement's Verification text. Verification cell: `Mismatch`. This row counts as implemented, not verified.
5. **Passed.** Status is `confirmed`, a `done` story cites the id, every citing game test executed and passed, and at least one of those tests asserts the Verification text. Verification cell: `Passed`. This is the only verified row. An `in-progress` or `needs-revalidation` story cannot be Passed. A citing test with no result, or a result whose outcome is not `Passed`, is not Passed.
6. **Untested.** A `done` or `in-progress` story cites the id, and the Passed conditions are not met. Verification cell: `Untested`. This row counts as implemented, not verified. No citing test, a skipped test, and a test absent from this run are Untested.

When the run is `did not run`, do not use `Passed` or `Failed`. Judge `Mismatch` from the test text. Every other test-eligible row is `Untested`.

Passed uses game tests under `tests/<game>.Tests` only. A game requirement id cited from `tests/Atari2600.Tests` stays the blocker named under Defects.

Status counts:

- **Verified** is the number of `Passed` rows.
- **Implemented, not verified** is the number of `Untested`, `Failed`, and `Mismatch` rows.
- **Not implemented** is the number of `Missing` rows.
- **Blocked by analysis** is the number of `Blocked` rows.

The Requirements total is the sum of those four counts.

## Interactions

Under `Interactions`, list a pair only when one requirement's Verification text names another requirement id and no test cites both ids. Name the two ids. An interaction gap is a report row, not a blocker.

## Completeness

Under `Not passed`, list every confirmed requirement whose verification cell is not `Passed`, with that cell.

Under `Analysis not specified`, list each verified finding in `analysis/` that no requirement cites. A verified finding is a statement the analysis document labels as a verified fact and ties to an assembly label or address. A requirement cites it when that requirement's Analysis field is that document and its Evidence is that label or address. When the finding cites no label or address, a requirement cites it when its Analysis field is that document and its Statement describes the same behavior. Record the document, the label or address, and one line from the finding. Do not invent a requirement.

## Defects

An incomplete port is still a completed report. `Missing` and `Blocked` rows are expected while stories and analysis are open. They are not blockers.

Emit one blocker per root cause:

- A citing test failed, or a citing test does not assert the Verification text. Route `code` when the implementation does not meet the confirmed requirement. Route `test` when the assertion does not match the confirmed requirement or the acceptance criteria.
- An acceptance item on a `done` or `in-progress` story does not match a confirmed requirement it cites. Route `story`.
- A requirement's Statement does not match its linked analysis document. Route `spec`.
- Two analysis documents disagree about the 6502 or the hardware, and a live requirement depends on that disagreement. Route `analyze`. Do not open `source/` to decide which document is wrong.
- A story that is not `superseded` cites a `superseded` requirement. Route `story`.
- A test cites a `superseded` requirement, or a test in `tests/Atari2600.Tests` cites a game requirement id. Route `test`.
- A verified analysis finding has no citing requirement. Route `spec`.

`completed` means the report was written and no blocker was emitted. Coverage below 100 percent stays `completed`. `blocked` means the report was written and at least one blocker was emitted.

A discovery that is not a defect in the list above, including reusable platform knowledge or a game-specific gap that blocks nothing in this report, goes under Findings and in the handoff `findings` list. Each item has a route, a summary, and evidence. The route is the specialist in `AGENTS.md` that owns the fix. Do not edit the artifact that would resolve it.

## Suite result

The parent deletes the generated `TestResults` directory, then runs `dotnet test --results-directory TestResults --logger trx` once from the repository root. The parent does not set `LogFileName`. The verify agent does not run the command again.

The parent passes one of:

- `did not run`, and the reason, when the command cannot execute, the build fails, or the command writes no `*.trx` file.
- `ran`, the process exit code, and every `*.trx` path, when the command writes at least one `*.trx` file. The parent passes those paths when the exit code is non-zero.

Sum `ResultSummary` counters across those files. `passed` is the `passed` counter. `failed` is the sum of `failed`, `error`, `timeout`, and `aborted`. `not executed` is the sum of the other outcome counters, excluding `total` and `executed`.

Under `Citing tests not executed`, name each game test that cites a live requirement and did not execute. Mark it `absent` or name the outcome.

When any test remains on that list that a Failed or Mismatch blocker does not already name, add one Findings entry routed to `test`. The evidence is that remaining list. Copy the entry to the handoff `findings` list.

## Report

Write `verification/report.md` in this shape. Use `None` for an empty list. Keep superseded ids out of the matrix.

```markdown
# Game verification report

- Requirements: 0
- Verified: 0
- Coverage: 0%

| Status | Count |
| --- | --- |
| Verified | 0 |
| Implemented, not verified | 0 |
| Not implemented | 0 |
| Blocked by analysis | 0 |

| Requirement | Story | Verification |
| --- | --- | --- |
| REQ-001 | STY-001 | Passed |

## Superseded

- None

## Interactions

- None

## Not passed

- None

## Analysis not specified

- None

## Findings

- None

## Suite

- Run: did not run
- Detail: no trx file
- Results: None
- Counters: passed 0, failed 0, not executed 0
- Citing tests not executed:
  - None
```
