# Behavioral Specification

## Objective

Turn analysis findings into stable, testable requirements for observable game behavior.

Analysis is the evidence. The specification does not replace it. Platform knowledge stays in `.cursor/docs/`. Game-specific evidence stays in `analysis/`.

The specification records what an observer can check. It does not record how a C# port is structured.

## Inputs

Read, in order:

1. `spec/INDEX.md`
2. `spec/modern-requirements.md`
3. `spec/questions-for-analysis.md`
4. `analysis/INDEX.md`
5. The analysis documents for this slice, and any platform documents those analysis documents already link to

Do not read `source/` to fill a gap. If the analysis is missing, assumed, or in conflict, write a question.

Work one analysis slice per run. The slices match analysis: architecture, RAM, gameplay, timing, and graphics/audio.

If that slice has no analysis document yet, stop. Write one question that names the missing slice. Do not invent requirements for it.

## Boundaries

- One observable behavior per requirement.
- Keep numbers, timing, and edge cases only when the analysis already states them.
- Do not add game rules that the analysis does not state.
- Do not name C# types, class layout, or other implementation structure.
- Do not choose a winner when findings conflict. Record the conflict and write a question.
- Do not turn an assumption into a confirmed requirement.
- Do not change original behavior unless `spec/modern-requirements.md` lists an entry that authorizes that change.
- Do not add, remove, or reinterpret entries in `spec/modern-requirements.md`. Only the user edits that file. An empty file means the specification matches original behavior.
- Report an analysis or platform defect under Responsibilities in `AGENTS.md`. Leave `analysis/` and `.cursor/docs/` unchanged. An open gap stays a question in `spec/questions-for-analysis.md`.

## Where requirements live

Write requirement bodies in `spec/requirements/<slice>.md` when the slice has at least one requirement. Do not create the file before then.

`spec/INDEX.md` is the registry. Update it whenever a requirement is added or its status changes. Do not put requirement bodies only in the index.

## Identifiers

Requirement ids are global and never reused: `REQ-001`, `REQ-002`. The next free id is in `spec/INDEX.md`. Allocate it, then advance the next free id.

Reclassifying a requirement does not change its id.

A change to the meaning of a requirement supersedes the old id and allocates a new one. Leave the superseded record in place. Set `Superseded by` to the replacement requirement id, or `none` when there is no replacement requirement.

Question ids are global and never reused: `Q-001`, `Q-002`. The next free question id is in `spec/questions-for-analysis.md`.

## Requirement record

Each requirement uses this shape:

```markdown
### REQ-001

- Area: gameplay
- Status: confirmed
- Superseded by: none
- Statement: ...
- Verification: ...
- Analysis: analysis/<file>.md
- Evidence: <label or address cited by the analysis, or "none cited">
- Analysis label: verified
- Question: none
- Modern requirement: none
```

- **Area** names the slice the behavior belongs to.
- **Status** is `confirmed`, `provisional`, or `superseded`.
- **Superseded by** is `none` unless this requirement is `superseded`. Then it is the replacement requirement id, or `none` when there is no replacement requirement.
- **Statement** is one observable behavior.
- **Verification** says how an observer would check it. It does not name an implementation.
- **Analysis** is the supporting analysis document.
- **Evidence** repeats the assembly label or address the analysis already cited.
- **Analysis label** is `verified` or `assumed`, matching the analysis.
- **Question** is a question id when this requirement is blocked or provisional. Otherwise `none`.
- **Modern requirement** is a `MOD-xxx` id when an approved modern requirement authorizes a change. Otherwise `none`.

`confirmed` is allowed only when the cited analysis marks the finding verified.

When the only support is an assumption, status is `provisional` and the record cites a question id.

## Conflicts and gaps

Record a conflict on each affected requirement and add one open question that names both sides. Do not resolve it in the specification.

Missing behavior, including an edge case the analysis does not cover, becomes an open question. It does not become a requirement until the analysis states it.

A requirement may cite a platform document only when the analysis already says that hardware behavior changes observable game behavior.

## Questions for analysis

Add questions under `Open` in `spec/questions-for-analysis.md`:

```markdown
- Q-001: <what analysis must establish> | blocks REQ-001 | gap: <missing, assumed, or conflicting finding>
```

Use `blocks none` when no requirement exists yet.

Move a question to `Answered` only on a later spec run, after the analysis covers the gap. Note the analysis document that covers it. Do not delete answered questions.

The spec agent does not edit `analysis/`, `.cursor/docs/`, or `source/`. The parent agent sends open questions to the `analyze` subagent. After analysis changes, run spec again on the same slice.

## Modern requirements

Apply a modern requirement only when `spec/modern-requirements.md` contains it. Each entry has an id such as `MOD-001`, the behavior it allows, and the original behavior it replaces.

Cite that id on every requirement whose statement differs from the original game because of it. Also keep a requirement for the original behavior, with status `superseded` and `Superseded by` set to the replacement id, unless the approved entry says not to retain it.

## Handoff

End with:

- slice specified
- requirement ids added or superseded
- open question ids
- whether `/analyze` should run before the next spec pass
