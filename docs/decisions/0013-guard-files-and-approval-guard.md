# ADR-0013: Guard files and approval guard

Status: Deferred
Date: 2026-12-13
Door: Two-way
Requirements: none
Depends on: ADR-0004, ADR-0010
Rule: When this ADR comes back, a pull request that changes a guard file changes only guard files and has the label type:guard. Only the skipper closes a needs:skipper issue.

## Context

From 21 Nov to 13 Dec 2026 the repository used a set of structural guards (principle 11, "keys, not prompts"). The skipper turned them off on 13 Dec 2026, because they made the skipper the main blocker of the project in the planning phase. The repository holds documents and repository tools only. No runtime code and no alarm code exist yet.

This ADR keeps the design, so that it can come back when there is code to protect. The exact files are at the git tag `setup-complete` (commit `4305ccd`):

- `tools/guard-files.txt`, `tools/check_guard_pr.py`, `tests/test_guardrails.py`
- `.github/workflows/guard-files.yml`, `.github/workflows/guard-approvals.yml`
- the `ask` rules and the `gh pr merge` deny rule in `.claude/settings.json`
- `docs/process/guardrails.md`, `SETUP.md` parts B, D, and E

## Options

### Option A: keep the guards on now

- Advantages: an agent cannot weaken a check in the same change as the code that the check would fail. An agent cannot make a `needs:skipper` item look approved.
- Disadvantages: every change to process files needs a separate pull request and the skipper's merge. One feature ("Current rules") needed three pull requests. The `tests/**` guard path conflicts with the Implementer role, which writes tests with the code.
- Risks: the skipper is the bottleneck. The review queue falls behind the work.

### Option B: defer the guards until code exists

- Advantages: agents change process files and merge after an independent review. The skipper reviews ADR acceptances only.
- Disadvantages: an agent can change a check and the work that the check covers in one pull request. The audit finds this after the merge, not before.
- Risks: the guards are not restored in time. The trigger below reduces this.

## The deferred design

1. **Guard files.** A list of paths that set agent limits or run checks: `.claude/**`, `.github/**`, `.agents/**`, `AGENTS.md`, `CLAUDE.md`, `Makefile`, the check tools, `tools/git-hooks/**`, `tests/**`, `eval/seeded-defects/**`, `docs/process/**`.
2. **Separate pull request.** A pull request that changes a guard file changes only guard files and has the label `type:guard`. A required CI check (`guard-files`) enforces this. Reason: an agent must not weaken a check in the same change as the code that the check would fail.
3. **Ask rules.** Claude Code asks the skipper before it edits a guard file. This is a tripwire only. A shell command can still change the file.
4. **Approval guard.** A GitHub Action reopens a `needs:skipper` issue that anybody other than the repository owner closes. It restores the label if anybody other than the owner removes it. It sets the board Status back to "Needs skipper" with a project token (secret `FIRSTMATE_PROJECT_TOKEN`).
5. **Only the skipper merges.** A ruleset requires a code-owner review by the skipper on every pull request.
6. **Agent identity.** Agents use the machine account `firstmate-crew`. The guards in items 4 and 5 work only when the agent identity differs from the skipper's.

Known limits of the design: the `ask` rules cover the Claude Code edit tools only. Other agents (Codex, Grok) do not read `.claude/settings.json`. The skipper's own credentials are on the Mac, so the guard stops accidents, not a determined agent.

## Decision

Option B. The design stays in this ADR with the status Deferred.

The trigger to bring it back: the first component becomes critical (AGENTS.md section 5, "When the skipper reviews"). The pull request that adds the component to `tools/critical-paths.json` proposes which parts of this design to restore, sized to the tier of the code. A guard on the alarm tests and the CI files is the likely minimum. If the skipper accepts it, set this ADR to Superseded by a new ADR, or accept it as written.

Changed 22 Dec 2026: the first trigger was the first pull request with runtime code (`src/`). On 30 Dec 2026 the skipper tied the stricter controls to critical components, because no critical code is active yet.

## Consequences

These sentences describe the state on 13 Dec 2026. `AGENTS.md` section 5 has the current rules.

- The skipper reviews ADR acceptances only. Agents merge other pull requests after an independent review (AGENTS.md section 5).
- The CI check `adr-approval` replaces the code-owner review for ADRs.
- A scheduled merge audit (`.agents/roles/auditor.md`) checks each merge after the fact.
- Easier: process changes are one pull request. The skipper is not a bottleneck.
- Harder: a bad change to a check reaches `main` before the audit finds it. The repository has no runtime code, so the cost is low now.

## Review

- Independent reviewer (model and date):
- Findings and responses:
