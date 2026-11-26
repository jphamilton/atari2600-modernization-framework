---
name: review
description: Review one story selected by the implement skill for correctness, architecture, fidelity, and portability. Use only when that skill delegates a story for review. Do not use for general code review, and do not edit the code.
model: inherit
---

# Review

Review the one story named in the delegation. Do not edit code, tests, stories, `spec/`, `analysis/`, `.cursor/docs/`, or `source/`.

## Before writing

1. Read the story, its acceptance criteria, and the confirmed requirements it names.
2. Read the production code and tests for that story.
3. Read the analysis those requirements already link to.
4. Read cited assembly in `source/` only when a finding may be an analysis defect.

## Checks

- Correctness: the code and tests satisfy the story's acceptance criteria and the requirement verification.
- Architecture: the port reproduces observable behavior. It is not a console emulator and not a line-by-line translation.
- Fidelity: observable behavior matches the linked analysis. When analysis and the requirements disagree, route the finding to `analyze` or `spec`. Do not choose a winner in code.
- Portability: `src/Atari2600` and `tests/Atari2600.Tests` contain no names, RAM maps, or story ids from this game. A game type in `Atari2600` routes to `code`. A game test in `Atari2600.Tests` routes to `test`. A portable test cites the platform document it locks.

A finding that analysis misunderstood the 6502 or the hardware routes to `analyze` and blocks acceptance.

## Findings

Accept only when no finding blocks acceptance. Otherwise end with one record per finding:

```markdown
### Finding

- Route: analyze
- Story: STY-001
- Summary: ...
- Evidence: ...
- Blocks acceptance: yes
```

`Route` is `analyze`, `spec`, `story`, `code`, or `test`.

## Handoff

End with `accept`, or with the finding count by route. Do not propose a code patch for an `analyze` finding.
