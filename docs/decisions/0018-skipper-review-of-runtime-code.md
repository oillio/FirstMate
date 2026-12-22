# ADR-0018: Skipper review of runtime code

Status: Proposed
Date: 2026-12-22
Door: Two-way
Requirements: none
Depends on: ADR-0004, ADR-0005, ADR-0006
Supersedes: three sentences in the Consequences of ADR-0005 and ADR-0006 (see Decision). All other text of both ADRs stays Accepted.
Rule: A change in src/ does not need the skipper only because it is in src/. It needs the skipper's LGTM in the cases of AGENTS.md hard rule 9 and section 5, "When the skipper reviews". Where ADR-0005 or ADR-0006 says that the skipper reviews src/ code, this rule applies instead.

## Context

ADR-0005 and ADR-0006 cite hard rule 9 of `AGENTS.md` as it was on 15 Dec 2026. That text sent runtime code in `src/` to the skipper. The check `adr-approval` applied it to each change in `src/`.

On 22 Dec 2026 the skipper said, in the project thread: "I don't need to see every pr that makes a change to src. There is no active critical code yet." The skipper wants to see major changes to the design and structure, and contentious changes. Stricter controls come when code goes into production.

Hard rule 5 forbids an edit to an Accepted ADR. So this ADR records the change.

## Options

### Option A: the skipper reviews each change in `src/`

- Advantages: one person sees each line that can later run aboard. CI enforces it with a path.
- Disadvantages: the skipper is the bottleneck. ADR-0005 says that this gate is weak if the skipper does not read Rust with comfort.
- Risks: the skipper approves without a real review (principle 14).

### Option B: the skipper reviews the design, and code from production on

- Advantages: the skipper's attention goes to design and to the step into production (principle 13). Each component gets the stricter control when it can do harm.
- Disadvantages: some cases need the judgement of the author and the reviewer. CI cannot find them.
- Risks: a design change or the first alarm code inside an existing component reaches `main` without the skipper. The merge audit finds it after the merge. The code is not in production at that time.

## Decision

Option B, when the skipper accepts this ADR.

It supersedes these sentences:

| ADR | Sentence in Consequences | Now |
|---|---|---|
| ADR-0005 | "Hard rule 9 brings back the skipper's review for `src/` and the alarm path, and that code is Rust." | The review comes in the cases of `AGENTS.md` section 5, and before production. |
| ADR-0005 | "Hard rule 9 does not change: the first pull request with runtime code in `src/` needs the skipper's LGTM." | Hard rule 9 changed. That first pull request (#83) had the LGTM. |
| ADR-0006 | "The skipper must review it (ADR-0005, hard rule 9)." | The skipper reviews the decode code before it goes into production. |

The mitigations in ADR-0005 stay: a small Rust CORE, a plain-language specification and test table for each alarm rule, and a review by a model from a different company for tier R and R+.

## Consequences

- Easier: a bug fix, a test, or a new value in `src/` merges after the agent reviews.
- Harder: the reviewer must decide if a change needs the skipper. A wrong decision is found only after the merge.
- The step into production is a larger review for the skipper, because more code is new to them at that time.
- ADR-0013 (Deferred) comes back with the first component in production, not with the first `src/` code.

## Review

- Independent reviewer (model and date): grok-4.7, 2026-12-22, on pull request #155 (finding F1 asked for this ADR).
- Findings and responses: in pull request #155.
