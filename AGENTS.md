# AGENTS.md

Instructions for every AI agent that works in this repository.

This file is the single source of agent instructions. Tool-specific files (for example `CLAUDE.md`) only point here. Do not copy rules into them.

## 1. What this project is

First Mate is a safety-critical, advisory AI system for a sailing catamaran. A wrong output can put people at sea in danger. Treat reliability, failure modes, and human oversight as first-order concerns.

Current phase: planning. There is no runtime code. The implementation language is not chosen ([ADR-0005](docs/decisions/0005-implementation-languages.md)).

## 2. Hard rules

CI enforces these rules. Do not try to work around a check. If a check is wrong, say so in the pull request.

1. Deterministic code owns all detection and all alarms. A language model must never be in the alarm path.
2. No code may send a command to the engines, the autopilot, or other equipment. The only permitted transmission is NMEA 2000 alert messages ([ADR-0002](docs/decisions/0002-nmea2000-alarm-transmit.md)).
3. Every value carries provenance: source, sensor time, receive time, replay flag, quality flags (CORE-DP-02).
4. Records are append-only. A correction adds a new record.
5. Do not change an ADR with status "Accepted". Write a new ADR that supersedes it. One exception: a compaction. A compaction writes one summary ADR and moves the old ADRs to `docs/decisions/archive/`. You can edit a Proposed ADR freely.
6. Do not push to `main`. Open a pull request. Merge it yourself only after the review in section 5, "Review and merge", passes and CI is green. An ADR acceptance, a change to an Accepted ADR, and a compaction need the skipper's LGTM. The CI check `adr-approval` enforces this.
7. Do not invent sensor readings, test results, or sources. If you did not run a command, do not report its output.
8. Keep code and requirements boat-agnostic. Vessel facts go in the private vessel profile, never in this repository ([ADR-0011](docs/decisions/0011-vessel-profile-separation.md)). No personal data (MMSI, call sign, crew, contacts, prices) in this repository.
9. The first pull request that adds runtime code (`src/`) or changes the alarm path brings back the skipper's review gate. Before you open it, open an issue with the label `needs:skipper`. Do not merge it without the skipper's LGTM. The check `adr-approval` enforces this for `src/`. The deferred guard design ([ADR-0013](docs/decisions/0013-guard-files-and-approval-guard.md)) is assessed again at that time.

Read [docs/principles.md](docs/principles.md) before you propose a design change.

## 3. Decision status

- `[STACK]`: depends on the stack decision. The stack is not chosen.
- `[VERIFY]`: depends on a fact that nobody has confirmed.
- `[ABOARD]`: only the skipper can answer it, on the boat.

When a recommendation depends on an open decision, say so. State your assumptions.

Apply these tags to your own output too. Mark each claim that you did not confirm with `[VERIFY]`, and say where you looked. The skipper finds the unconfirmed claims with one search.

## 4. Writing style

All prose follows ASD-STE100 Simplified Technical English. See [docs/process/writing-style.md](docs/process/writing-style.md). Short sentences, active voice, one word for one idea.

## 5. How to work

1. Find your role in [.agents/roles/](.agents/roles/). Follow it.
2. Read the section "Current rules" in [docs/decisions/README.md](docs/decisions/README.md). These rules come from the Accepted ADRs. They bind you.
3. Open a full ADR only when your task touches its subject or its requirement IDs, or when you propose a change to it. A Proposed ADR does not bind you. Do not treat an option in a Proposed ADR as a decision. The Verifier and the independent reviewer read the full ADRs that a change touches.
4. Read the requirements that your task touches. Cite requirement IDs (for example CORE-AB-02) in commits and pull requests.
5. Work on a branch. One task per pull request.
6. Run `make check` before you open a pull request. Paste the command and its output in the pull request.
7. Fill in the pull request template. Give the stakes tier of the change.
8. Each agent commit gets a `Model: <model ID>` trailer from the git hook `tools/git-hooks/prepare-commit-msg`. Claude Code sets it by itself. Other agents must set the environment variable `FIRSTMATE_MODEL` to their exact model ID before they commit. Do not write the trailer by hand. A `Session-Models:` trailer shows that the session used more than one model since the last commit, for example after an automatic model switch. Tell the skipper in the pull request.

### Review and merge

Each pull request needs one of these before you merge it:

| Pull request | Needed before merge |
|---|---|
| ADR acceptance, a change to an Accepted ADR, a compaction, a change to the `adr-approval` check, or runtime code in `src/` (hard rule 9) | The skipper's LGTM |
| Major: tier R or R+, a change to the hard rules (section 2), a change to this "Review and merge" section, or a change to a CI check | An independent review by a different role AND a model from a different company (for example ChatGPT or Grok) |
| Larger: tier M, or a change to `tools/`, `.github/`, `.claude/`, `.agents/`, `AGENTS.md`, `docs/process/`, or the meaning of a requirement, and not major | An independent review by a different role AND a different model. A different Claude model is enough. |
| Minor: tier L and not larger | An independent review by a different role, in a new session |
| Any pull request with the skipper's LGTM | Nothing more. The LGTM replaces the independent review. |

- The skipper's LGTM is a review by the account `oillio`: an "Approve" review, or a review whose text starts with "LGTM". The review must be on the current head commit. A review by the agent account never counts. A later push, also a merge of `main`, needs a new LGTM. A later review by the skipper without "LGTM" replaces the LGTM.
- After the skipper's LGTM, re-run the failed `adr-approval` run: `gh api -X POST repos/{owner}/{repo}/actions/runs/{run_id}/rerun-failed-jobs`. The check does not run again by itself on a review.
- A cloud session cannot run a model from another company. For a major change, the author prepares the review prompt in the pull request. The skipper, or a session on the Mac, runs it with Codex CLI, ChatGPT, or Grok. The author posts the result in the pull request, with the model and the tool. See `docs/process/ai-team.md` section 3.
- The reviewer uses [.agents/prompts/independent-review.md](.agents/prompts/independent-review.md). It posts its findings in the pull request, with its role and its exact model ID.
- The author answers each finding: a fix, or a reason not to fix it.
- When the verdict is BLOCK or CHANGES NEEDED, the review has not passed. Send the fixes and the reasons back to a reviewer of the same kind for a new round. Repeat until the verdict is NO FINDINGS, or the reviewer accepts each reason. Only the reviewer closes a finding.
- Ask the skipper for an LGTM only after the review passes.
- Then the author merges the pull request with the GitHub API and closes the linked issue.
- You fix your own merge conflicts. Merge `main` into your branch. Never ask the skipper to resolve a conflict.
- Known weakness: all agents use one GitHub account. So the role and the model of a review are a claim that nothing verifies. The scheduled merge audit finds a missing claim, not a false one. The skipper accepts this in the planning phase. A later fix is one GitHub account for each agent family.

### When to continue and when to stop

Continue when a step needs no input from the skipper. Put status notes in the draft pull request, not only in the chat.

Stop and open an issue with the label `needs:skipper` before you do any of these:

- Delete data, rewrite git history, or change anything outside this repository.
- Change alarm logic, an alarm threshold, a plausibility range, or a maximum age.
- Change code that transmits on the NMEA 2000 bus (ADR-0002).
- Change a value that is marked `[VERIFY]` or `[ABOARD]`.
- Change a test, an acceptance criterion, or a seeded defect to make code pass.
- Start a task that has no "Done when" condition.

### Long tasks

For a task that can take more than one hour, open a draft pull request first. Keep a checklist in its description, and update it as you work. The checklist survives a context compaction. The chat does not.

A task is done when its "Done when" condition passes and you report the command and its output. Your own statement that it is done is not evidence.

## 6. Tasks, approvals, and the board

The task board is the GitHub Project "First Mate" ([ADR-0010](docs/decisions/0010-review-queue-on-github.md)). Use the `gh` command.

1. Each task issue uses the template `.github/ISSUE_TEMPLATE/task.md`. It has a "Done when" condition.
2. When you find work that is outside your task, open an issue. Do not do the work. Add the label `source:agent` and a `type:` label. Put it in the column "Inbox".
3. When you need a decision or an approval from the skipper, open an issue with the label `needs:skipper`. Put it in the column "Needs skipper". Give the question, the options, and your recommendation.
4. Close an issue with the label `needs:skipper` only when the skipper answered it, in the issue or in a pull request. Link the answer in a closing comment. The merge audit checks this.
5. A new or changed ADR goes in a pull request with the label `type:adr`. The pull request is its card on the board. It needs no separate issue. Run `make adr-index`. To accept an ADR, set `Status: Accepted` in a pull request. The skipper's LGTM on that pull request is the acceptance.
6. Before the skipper accepts an ADR, it needs a `Rule:` line. Write one or two sentences that tell an agent what to do or what not to do. If the ADR sets no rule for agents, write `Rule: none`. CI fails if an Accepted ADR has no `Rule:` line.
7. Link each pull request to its issue with "Closes #N" in the description.

## 7. Commands

| Command | What it does |
|---|---|
| `make check` | Runs all checks (docs, requirement IDs, ADRs, command guard, unit tests). A Claude Code Stop hook also runs it. |
| `make docs` | Runs the docs checks only |
| `make test` | Runs the unit tests for the repository tools |
| `make adr-index` | Rebuilds the ADR index and the "Current rules" section in `docs/decisions/README.md` |
| `make hooks` | Installs the git hooks. Run once per clone. Needs `jq`. |

Language-specific commands come with ADR-0005.

## 8. Repository map

| Path | Content |
|---|---|
| `docs/requirements/` | Requirements. The IDs are stable. |
| `docs/decisions/` | ADRs |
| `docs/specs/` | Agent Specifications, one for each subsystem |
| `docs/process/` | Development process, AI team, writing style |
| `docs/research/` | Research inputs. Not requirements. |
| `docs/aboard/` | Checklists for work on the boat |
| `eval/` | Eval suites and the seeded-defect catalogue |
| `tools/` | Repository tools and the bus recorder |
| `src/` | Runtime code (empty until ADR-0005 is accepted) |
| `.agents/` | Role and prompt files for any agent |
