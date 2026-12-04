# How to use this Cursor workflow

This repository ports an Atari 2600 game by reproducing observable behavior in C#. It also keeps a knowledge base that can move to the next 2600 port unchanged.

The work is split across specialized Cursor agents. A parent agent sequences them. Each specialist writes only its own artifacts. You advance the port by asking for the next discovery slice, the next implementation story, a playtest defect, or a verification pass. One specialist runs per turn, then the parent stops and reports.

`README.md` is the executive summary. This file is the operating manual. The binding rules live in [`AGENTS.md`](AGENTS.md).

## What you are building

| Layer | Lives in | What it is |
| --- | --- | --- |
| Assembly | `source/` | Commented 6502 for this game. Analysis stops if this tree is missing. |
| Analysis | `analysis/` | Game-specific behavior, data, and state. |
| Platform knowledge | `.cursor/docs/` | Reusable Atari 2600 facts, written so another game project can take the folder as-is. |
| Requirements | `spec/` | Testable behavior traced to analysis. |
| Stories | `stories/` | Implementable work traced to confirmed requirements. |
| Game code | `src/<game>/` | Behavioral C# for this game. The name comes from the story, not the repository folder. |
| Game tests | `tests/<game>.Tests/` | Acceptance tests and regressions for this game. |
| Shared platform code | `src/Atari2600/` | Observable platform rules any port can call. Created only when a story extracts a documented rule. |
| Platform tests | `tests/Atari2600.Tests/` | Tests of that shared library. Each test cites the platform document it locks. |
| Traceability report | `verification/report.md` | Which requirement ids the executed tests cover. |

Analysis and platform documents stay the evidence. The specification does not replace them. When game behavior depends on a platform rule, the game document links to `.cursor/docs/`. It does not copy the rule in.

The port is behavioral. It does not emulate the console, and it does not translate the assembly line by line.

## The pipeline

Discovery turns assembly into stories, one slice at a time. Implement turns one ready story into code, tests, and a review. Verify audits requirement coverage whenever you ask, including while stories are still waiting.

```mermaid
flowchart LR
    subgraph evidence [Evidence]
        SRC[source/]
        AN[analysis/]
        DOC[.cursor/docs/]
    end

    subgraph contract [Contract]
        SPEC[spec/]
        STY[stories/]
    end

    subgraph product [Product]
        CODE[src/]
        TEST[tests/]
    end

    subgraph audit [Audit]
        RPT[verification/report.md]
    end

    SRC --> AN
    SRC --> DOC
    AN --> SPEC
    DOC --> SPEC
    SPEC --> STY
    STY --> CODE
    STY --> TEST
    SPEC --> RPT
    TEST --> RPT
```

Slices are finished in this order when you do not name one:

1. architecture
2. RAM
3. gameplay
4. timing
5. graphics/audio

A slice is finished when its analysis and specification revisions match, no open question blocks it, and every confirmed requirement is either storied or recorded as not storied. Superseded stories do not count.

## Who does what

Three parent skills orchestrate. Seven specialists write. The parent in the chat you are looking at delegates one specialist, updates workflow state, and stops. It does not analyze, specify, write stories, implement, test, or review.

```mermaid
flowchart TB
    YOU[You]

    YOU --> DISC["/discovery"]
    YOU --> IMP["/implement"]
    YOU --> VER["/verify"]

    DISC --> A[analyze]
    DISC --> S[spec]
    DISC --> ST[story]

    IMP --> A
    IMP --> S
    IMP --> ST
    IMP --> C[code]
    IMP --> T[test]
    IMP --> R[review]
    IMP --> VLD[validate in the parent chat]
    IMP --> FIN[finish in the parent chat]

    VER --> DOT["dotnet test writes TRX"]
    DOT --> VF[verify]
```

| Role | Kind | Invocation | Writes |
| --- | --- | --- | --- |
| Discovery | Parent | `/discovery` | `discovery-state.md`, and story statuses `needs-reassessment` or `needs-revalidation` |
| Implement | Parent | `/implement`, `/defect` | `stories/implementation-state.md`, and story statuses its skill already assigns |
| Verify | Parent | `/verify` | nothing; it runs `dotnet test` and delegates |
| Analyze | Specialist | `/analyze`, or a parent | `analysis/`, `.cursor/docs/` |
| Spec | Specialist | `/spec`, or a parent | `spec/requirements/`, `spec/INDEX.md`, `spec/questions-for-analysis.md` |
| Story | Specialist | `/story`, or a parent | `stories/<slice>.md`, and story records in `stories/INDEX.md` |
| Code | Specialist | parent only | `src/<game>/`, and `src/Atari2600/` when the story extracts a documented platform rule |
| Test | Specialist | parent only | `tests/<game>.Tests/`, `tests/Atari2600.Tests/` |
| Review | Specialist | parent only | nothing |
| Verify | Specialist | parent only | `verification/report.md` |

Code, test, and review run only when implement delegates them. Calling them on their own skips the state machine that keeps requirements, stories, and defects in order.

Index ownership is narrower than the table above:

| Index or file | Who updates it |
| --- | --- |
| `analysis/INDEX.md`, `.cursor/docs/INDEX.md` | analyze, when a document there is created, renamed, removed, or corrected |
| `spec/INDEX.md` | spec |
| `stories/INDEX.md` records, and status `ready` or `superseded` | story |
| `stories/INDEX.md` status `needs-reassessment`, `needs-revalidation`, `in-progress`, or `done` | discovery and implement |
| `spec/modern-requirements.md` | you |
| `AGENTS.md` routing | only when the workflow instructions themselves change |
| `.cursor/rules/` | left unchanged during discovery, implementation, and verification |

## How a turn works

You send one instruction. The parent reads the indexes and the state file, picks the single next specialist, and delegates. The specialist returns a YAML handoff. The parent records the next step and stops. The next thing you say starts the following specialist.

```mermaid
sequenceDiagram
    actor You
    participant Parent
    participant Specialist

    You->>Parent: /implement
    Parent->>Parent: Read indexes and state
    Parent->>Specialist: One delegation
    Specialist->>Specialist: Write only owned files
    Specialist-->>Parent: YAML handoff
    Parent->>Parent: Set the next step
    Parent-->>You: Handoff report, then stop
```

That stop is the point. A discovery slice is analyze, then spec, then story, and each of those is its own turn. An implementation story is code, then test, then review, then validate, then finish, and each of those is its own turn. Until done, later in this file, is a terminal script that repeats those turns until the phase is finished or the agent has to ask you something.

### Prompts that match the skills

| You want | Say this |
| --- | --- |
| Start or continue the active discovery slice | `/discovery` |
| Force a named slice on a cold start | `/discovery` for the gameplay slice |
| Continue the active story | `/implement` |
| Start a named ready story when none is active | `/implement` STY-014 |
| Report a playtest bug | `/defect` and what you saw, and what you expected |
| Audit requirement coverage | `/verify` |
| Analyze outside the sequencer | `/analyze` |
| Specify one slice outside the sequencer | `/spec` for the RAM slice |
| Story one slice outside the sequencer | `/story` for the RAM slice |
| Answer a held finding or blocker | dispatch that finding, or drop that blocker |
| Leave a suspended story on a named step | `/implement` and name `code`, `test`, `review`, `validate`, or `finish` |

While `discovery-state.md` exists, discovery continues that slice even if you name another one.

Prefer the parents. `/analyze`, `/spec`, and `/story` exist for a slice you want to drive by hand. They still obey the same write boundaries.

### What you own

`spec/modern-requirements.md` is the list of approved changes to original behavior. Agents do not invent those. If the port should differ from the cartridge, write it there first.

When a route is suspended, the parent asks whether to dispatch that finding or blocker again or drop it. The slice or story stays unfinished until you answer. "Dispatch that blocker" and "drop that finding" are the explicit answers. Naming a legal next step is also an explicit instruction.

## Until done

`/discovery` and `/implement` in chat still do one step and stop. The until-done script is the manager that starts the next step for you. Run it from a terminal at the repository root.

```text
./scripts/ralph.ps1 discovery
./scripts/ralph.ps1 implement
./scripts/ralph.ps1 discovery -MaxSteps 50
./scripts/ralph.ps1 implement -ContinuePastFriction
```

Each step is a new agent with an empty context. The previous conversation is discarded. The state files are the memory, so the next agent resumes where the last one stopped. Discovery hires one specialist per agent. Implement finishes at most one story per agent, then the script hires a new agent for the next story.

The script stops when:

- The agent asks you something. That includes a held finding, a held blocker, and a suspended route. Answer in a normal Cursor chat, for example "dispatch that blocker", then run the script again.
- The step reports friction. The note is in the script output and in `.cursor/tooling-notes.md`. Friction does not change the next step, so the next run would stop on the same note. `-ContinuePastFriction` ignores friction already in that file for the first step only. New friction still stops.
- The step fails, the agent run errors, or the state file does not change. Fix the failure or run the script again. It resumes from the state file.
- Discovery has no unfinished slice, or implement has no eligible story.
- The run reaches 30 steps. That cap is a seatbelt. Pass `-MaxSteps` to raise it. Ctrl+C stops the script. The last finished step is already on disk.

The script needs Node.js 22 or newer and `CURSOR_API_KEY`, a Cursor user API key from the dashboard Integrations page. The first run installs the small runner under `scripts/ralph/`. Pass `-Model` when you want a model other than `auto`.

## Discovery

Discovery reads `AGENTS.md`, the indexes, open questions, and `discovery-state.md` when it exists. It creates that file at the repository root only for an unfinished slice:

```markdown
# Discovery state

- Slice: architecture
- Next step: analyze
- Analysis revision: 0
- Specification revision: none
- Pending findings: none
- Dispatched finding: none
- Holding finding: none
- Routed blockers: none
- Dropped blockers: none
- Holding blocker: none
```

The parent deletes the file when the slice is finished, pending findings are clear, nothing is held, and the next step is not suspended.

```mermaid
stateDiagram-v2
    [*] --> analyze: no analysis, or an open question blocks the slice
    analyze --> spec: handoff completed
    spec --> story: requirements changed, a story must be reassessed, or a confirmed requirement is unstoried
    spec --> done: nothing left to story and nothing blocks the slice
    story --> story: a confirmed requirement is still unstoried
    story --> done: every confirmed requirement is storied or recorded as not storied
    done --> [*]: state file deleted, next slice named
```

Revision numbers are discovery pass counts. They are not headers inside `analysis/` or `spec/`. Only an analyze handoff that writes `analysis/` or `.cursor/docs/` advances the analysis revision. A spec handoff then sets the specification revision equal to that analysis revision.

An open question in `spec/questions-for-analysis.md` goes back to analyze. Analyze answers it from `source/` and still does not edit `spec/`.

Procedure files, when you want the specialist's own checklist:

| Phase | Procedure |
| --- | --- |
| Analyze | `ANALYSIS_INSTRUCTIONS.md` |
| Specify | `SPEC_INSTRUCTIONS.md` |
| Story | `STORY_INSTRUCTIONS.md` |
| Verify | `VERIFY_INSTRUCTIONS.md` |

## Implement

Implement takes one story. On a cold start it picks the lowest `STY-` id that is `ready` and whose dependencies are satisfied. If you name a story and none is active, it uses that story on the same terms.

Starting a story sets it to `in-progress` and writes `stories/implementation-state.md`. The parent owns that file. Specialists leave it alone.

### Happy path

```mermaid
flowchart LR
    code --> test --> review --> validate --> finish
    finish --> done[story marked done]
```

Validate runs in the parent chat, in order: `dotnet format`, `dotnet build`, `dotnet test`. Finish marks the story `done` in the story body and in `stories/INDEX.md`, deletes the state file, and names the next story. The parent does that only when every cited requirement is still `confirmed`.

A validation failure is not classified in the parent chat. It returns to review when tests fail, and to code when the build or format fails. Review decides against the confirmed requirement.

### Story status

| Status | Meaning |
| --- | --- |
| `ready` | Dependencies are the only gate. Implement may start it. |
| `in-progress` | The state file points here. Continue at `Next step`. |
| `done` | Review accepted and validate passed. |
| `superseded` | A replacement story carries the work. Ignored by discovery finish checks. |
| `needs-reassessment` | A cited requirement is missing, provisional, or superseded. The next turn is a story pass. |
| `needs-revalidation` | A dependency was reassessed. The story keeps its id until review accepts it again. |

Dependencies use `Depends on`. A dependency of `none` is satisfied. Any other dependency is satisfied when that story is `done` and every requirement it cites is `confirmed`. A superseded dependency is followed through `Superseded by` until the live story is reached. `Superseded by: none` is not satisfied.

### When the evidence moves

If analyze changes behavior, the next step is spec. If spec adds or supersedes requirement ids, the next step is story. If story changes acceptance criteria or supersedes the active story, the next step is code. If those upstream agents change nothing, implement returns to review, or back to whoever was waiting on the resume stack.

A 6502 or hardware misunderstanding goes to analyze before any code change. The parent records that route and, before marking the story done, confirms the corrected fact is already in `analysis/` or `.cursor/docs/`.

```mermaid
flowchart TD
    DEFECT[Defect in a hardware or 6502 reading]
    DEFECT --> AN[analyze corrects the documents]
    AN --> SP[spec corrects requirements the new evidence invalidates]
    SP --> ST[story corrects acceptance criteria]
    ST --> CD[code corrects the implementation]
    CD --> TS[test adds a regression when practical]
```

Each box is a separate delegation. The specialist that notices the defect reports it and leaves every other artifact unchanged.

### Playtest defects

`/defect` is how you report a bug after playing. Say what you saw and what you expected. A story id or a requirement id is optional.

The parent writes that report into `stories/implementation-state.md` and asks review to classify it. Review does not accept a story on that pass. It returns one route: `analyze` when no confirmed requirement covers what you saw, or the observation may contradict the assembly; `spec` when the analysis is already right and the requirement is wrong; `code` when a confirmed requirement is right and the implementation misses it; `test` when the implementation already matches and the regression is missing. A vague report, or a change the original game does not do, comes back as a question. Approved modern behavior belongs in `spec/modern-requirements.md`, which you edit.

A `done` story becomes `in-progress` only after review names it and sends the route to `code` or `test`. An analysis or specification correction still goes through story before code. `/implement` continues the recorded route.

## Verify

Verify runs only when you ask. An empty implement queue does not start it.

The parent deletes `TestResults`, runs this once from the repository root, and passes the TRX files to the verify specialist:

```text
dotnet test --results-directory TestResults --logger trx
```

The specialist reads those files. It does not run the tests again. It rewrites `verification/report.md` and classifies every requirement id that is not `superseded`.

Coverage under 100 percent is still a completed report. These are blockers, recorded in the report:

- a failing test
- a test that does not assert the requirement's verification
- a live citation of a superseded requirement
- acceptance criteria that do not match a confirmed requirement
- a requirement that does not match its analysis
- a verified analysis finding with no requirement

Verify does not edit code, tests, spec, stories, analysis, or platform docs, and it does not delegate the next specialist. A later discovery or implement run picks up a finding from the report when you point that run at it.

## Handoffs

Every specialist ends with a fenced YAML block. Prose does not override it. A missing block, or a missing `status`, is a failed turn. A `completed` handoff that still lists blockers is `blocked`.

```yaml
agent: code
story: STY-007
slice:
status: blocked
files_changed: []
blockers:
  - route: spec
    id: REQ-012
    summary: Player movement boundary is undefined.
    evidence:
behavior_changed:
requirements_changed:
acceptance_changed:
superseded_by:
question:
failure:
findings: []
```

| Field | Meaning |
| --- | --- |
| `status` | `completed`, `blocked`, `needs-user`, or `failed` |
| `blockers` | The turn cannot finish until this route runs. `status` is `blocked`. |
| `findings` | Out-of-scope discoveries that do not stop this turn. |
| `behavior_changed` | `yes` only when analyze wrote `analysis/` or `.cursor/docs/` |
| `requirements_changed` | `yes` when spec added or superseded requirement ids |
| `acceptance_changed` | `yes` when story added or superseded ids, or changed acceptance criteria |
| `question` | Set only for `needs-user` |
| `failure` | Set only for `failed` |

`route` is `analyze`, `spec`, `story`, `code`, or `test`. Review may also use `parent` for an environment or tooling failure. That route sends implement back to validate.

## Findings and blockers

A specialist that sees a problem outside the files it is allowed to write reports it and leaves the other artifact alone. The parent keeps the report until the owning specialist completes it.

| Kind | Effect | Where it waits |
| --- | --- | --- |
| Blocker | The handoff is `blocked`. The parent routes to the owner. | `Routed blockers` |
| Finding | The handoff may still be `completed`. The parent keeps it pending. | `Pending findings` |
| Repeated blocker | Same route and summary, evidence unchanged. The parent suspends and asks you. | `Holding blocker` |
| Repeated finding | The owner returned the same report. The parent holds it and asks you. | `Holding finding` |

Implement drains pending findings before it marks a story done. Discovery drains them before it finishes a slice. Each of those is one specialist per turn.

Worked examples, in the same order `AGENTS.md` uses:

1. Code finishes the story and also finds undocumented hardware behavior. It files a finding routed to analyze and leaves `analysis/` and `.cursor/docs/` unchanged. Implement carries the finding through test and review, then delegates analyze before marking the story done.
2. Test finds a production defect. It files a blocker routed to code, leaves `src/` unchanged, and leaves the assertion unchanged when the assertion matches the confirmed requirement.
3. Review finds that a requirement rests on a wrong reading of the assembly. It files a blocker routed to analyze and leaves every artifact unchanged. When the requirement misstates analysis that already matches the assembly, the route is spec.
4. Analyze corrects platform knowledge that can invalidate a requirement. It writes the knowledge and files a finding routed to spec. The following spec delegation receives that finding.
5. Any specialist can finish its own work and still file a finding. The parent delegates the owner later. The discovering turn does not take on that write.

## Target stack

Named only in `.cursor/rules/target-stack.mdc`:

| Choice | Value |
| --- | --- |
| Framework | `net10.0` |
| Nullable reference types | enabled |
| Tests | xUnit |
| Game host | MonoGame DesktopGL, added when a story adds a host |
| Libraries | behavioral class libraries until that host exists |
| Tests | headless |

`src/Atari2600` does not reference the game library. Game regressions stay in the game test project.

## DASM

The timing slice counts real program counters, so it needs DASM. The folder `tools/dasm/` is already in the repository. The assembler and the two headers are not.

From the repository root, run:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File tools\fetch-dasm.ps1
```

That downloads one pinned release and leaves `dasm.exe`, `vcs.h`, and `macro.h` side by side in `tools/dasm/`. You can place those three files there yourself instead. Listings and binaries written into that folder stay uncommitted.

The assemble command and the cycle count are in `.cursor/docs/border-deadline.md`.

## Where the instructions live

| You want the rule for | Read |
| --- | --- |
| Who may write what | `AGENTS.md` |
| Slice sequencing | `.cursor/skills/discovery/SKILL.md` |
| Story sequencing | `.cursor/skills/implement/SKILL.md` |
| Coverage audit | `.cursor/skills/verify/SKILL.md` |
| Specialist behavior | `.cursor/agents/*.md` |
| Defects fixed at the cause | `.cursor/rules/learning-from-defects.mdc` |
| Knowledge that transfers to the next port | `.cursor/rules/knowledge-maintenance.mdc` |
| Framework and test stack | `.cursor/rules/target-stack.mdc` |
| DASM, the listing, and the border count | `.cursor/docs/border-deadline.md` |

The skills are the procedure. This file is the map.
