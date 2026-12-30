# ADR-0018: Skipper review of runtime code, and the deployment audit

Status: Accepted
Date: 2026-12-30
Door: Two-way
Requirements: none
Depends on: ADR-0004, ADR-0005, ADR-0006
Supersedes: four sentences in the Consequences of ADR-0005 and ADR-0006 (see Decision). All other text of both ADRs stays Accepted.
Rule: A change in src/ does not need the skipper only because it is in src/. It needs the skipper's LGTM in the cases of AGENTS.md hard rule 9 and section 5, "When the skipper reviews". Where ADR-0005 or ADR-0006 says that the skipper reviews src/ code, this rule applies instead. Before each release runs aboard, two agent families audit the exact commit (AGENTS.md section 5, "Deployment audit").

## Context

ADR-0005 and ADR-0006 cite hard rule 9 of `AGENTS.md` as it was on 15 Dec 2026. That text sent runtime code in `src/` to the skipper. The check `adr-approval` applied it to each change in `src/`.

On 22 Dec 2026 the skipper said, in the project thread: "I don't need to see every pr that makes a change to src. There is no active critical code yet." The skipper wants to see major changes to the design and structure, and contentious changes. Stricter controls come when code goes into production.

On 30 Dec 2026 the skipper commented on pull request #155: "Consider adding a step before deployment to audit all code in deployment, all config changes, and all procedures around deployment and rollback. Audit done by two agent families. My thought is doing this will protect against bad code reaching production while reducing the amount of oversight needed on the main branch."

Later that day the skipper gave the limits in issue #150:

- "Always ask to deploy critical systems. We do not currently have any critical systems."
- "A component becoming critical is in itself critical. It must be approved by the skipper and the borders of the critical system must be well defined and understood." (shortened)
- "Critical requires 2 independent families. Non-critical requires 1 independent family and 1 from the same family (or two from independent families)."

Hard rule 5 forbids an edit to an Accepted ADR. So this ADR records the change.

## Options

### Option A: the skipper reviews each change in `src/`

- Advantages: one person sees each line that can later run aboard. CI enforces it with a path.
- Disadvantages: the skipper is the bottleneck. ADR-0005 says that this gate is weak if the skipper does not read Rust with comfort.
- Risks: the skipper approves without a real review (principle 14).

### Option B: the skipper reviews the design, and code when it is critical

- Advantages: the skipper's attention goes to design and to critical components (principle 13). Each component gets the stricter control when it can do harm.
- Disadvantages: some cases need the judgement of the author and the reviewer. CI cannot find them.
- Risks: a design change or the first alarm code inside an existing component reaches `main` without the skipper. The merge audit finds it after the merge. The code is not critical at that time.

### Option C: Option B, a deployment audit by two families, and one review on `main`

- Advantages: the strict review looks at the exact code, configuration, and procedures that go aboard. Work on `main` is faster.
- Disadvantages: a large audit finds less for each line than a small review. A wrong interface or test can stay on `main` for a long time, and later work builds on it.
- Risks: before the audit, tier R code can have only Claude authors and Claude reviewers. The audit is the first look by another company.

## Decision

Option C. The skipper chose it in the project thread on 2026-12-30 ("Add audit, lighter reviews on main"). Tests of an alarm, CI checks, and the hard rules keep the review by another company on `main`.

It supersedes these sentences:

| ADR | Sentence in Consequences | Now |
|---|---|---|
| ADR-0005 | "Hard rule 9 brings back the skipper's review for `src/` and the alarm path, and that code is Rust." | The review comes in the cases of `AGENTS.md` section 5, and before the component becomes critical. |
| ADR-0005 | "Hard rule 9 does not change: the first pull request with runtime code in `src/` needs the skipper's LGTM." | Hard rule 9 changed. That first pull request (#83) had the LGTM. |
| ADR-0005 | "Use an independent review by a model from a different company for tier R and R+ changes." | For code that is not critical, one review by a different model. A model from a different company audits the code before it runs aboard. |
| ADR-0006 | "The skipper must review it (ADR-0005, hard rule 9)." | The skipper reviews the decode code before it becomes critical. |

The other mitigations in ADR-0005 stay: a small Rust CORE, and a plain-language specification and test table for each alarm rule.

## Consequences

- Easier: a bug fix, a test, or a new value in `src/` merges after the agent reviews.
- Harder: the reviewer must decide if a change needs the skipper. A wrong decision is found only after the merge.
- A component that is not critical can run aboard without the skipper's LGTM.
- A critical component needs two families other than the author's. Only Claude and Grok have a runner now, so a third family must have one before the first component becomes critical.
- The step to critical is a larger review for the skipper, because more code is new to them at that time.
- Each release needs two audit issues and a rollback that somebody tested. This makes a release slower, so releases must be few and small.
- The Coordinator's final review of tier R and R+ stops. The deployment audit replaces it.
- ADR-0013 (Deferred) comes back with the first critical component, not with the first `src/` code.

## Review

- Independent reviewer (model and date): grok-4.7, 2026-12-22, on pull request #155 (finding F1 asked for this ADR).
- Skipper decision: Dan, project thread, 2026-12-30. The skipper's LGTM on pull request #155 is the acceptance.
- Findings and responses: in pull request #155.
