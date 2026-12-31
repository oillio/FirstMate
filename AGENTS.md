# AGENTS.md

Instructions for every AI agent that works in this repository.

This file is the single source of agent instructions. Tool-specific files (for example `CLAUDE.md`) only point here. Do not copy rules into them.

## 1. What this project is

First Mate is a safety-critical, advisory AI system for a sailing catamaran. A wrong output can put people at sea in danger. Treat reliability, failure modes, and human oversight as first-order concerns.

Current phase: planning. The first runtime code is in `src/`. No component is critical (section 5, "When the skipper reviews"). Languages ([ADR-0005](docs/decisions/0005-implementation-languages.md)): Rust for critical CORE, TypeScript for Signal K plugins, Python for everything else except the user interface. Data plane ([ADR-0006](docs/decisions/0006-data-plane-approach.md)): own Rust decoder, Signal K beside it. The user interface language and the CORE host are not chosen.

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
9. These changes need the skipper's LGTM: a new or removed Agent Specification, a new or removed component in `src/`, a change to the critical list (`tools/critical-paths.json`), and a change to code on that list. The check `adr-approval` enforces this. Section 5, "When the skipper reviews", gives the details, and adds the cases that need the judgement of the author and the reviewer ([ADR-0018](docs/decisions/0018-skipper-review-of-runtime-code.md)).

Read [docs/principles.md](docs/principles.md) before you propose a design change.

## 3. Decision status

- `[STACK]`: depends on a stack decision that is still open (for example the user interface language or the CORE host).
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
| ADR acceptance, a change to an Accepted ADR, a compaction, a change to the `adr-approval` check, the critical list, or the transmit guard | The skipper's LGTM |
| A major design or structure change, a contentious change, a component that becomes critical, or a change to critical code (hard rule 9, and "When the skipper reviews" below) | The skipper's LGTM |
| Major: a change to critical code, a new, changed, or removed test of an alarm, a change to the hard rules (section 2), a change to this "Review and merge" section or to "Deployment audit", or a change to a CI check | An independent review by a different role AND a model from a different company (for example ChatGPT, Gemini, or Grok) |
| Larger: tier M, R, or R+, or a change to `tools/`, `.github/`, `.claude/`, `.agents/`, `AGENTS.md`, `docs/process/`, or the meaning of a requirement, and not major | An independent review by a different role AND a different model. A different Claude model is enough. |
| Minor: tier L and not larger | An independent review by a different role, in a new session |
| Any pull request with the skipper's LGTM | Nothing more. The LGTM replaces the independent review. |

- The skipper's LGTM is a review by the account `oillio`: an "Approve" review, or a review whose text starts with "LGTM". The review must be on the current head commit. A review by the agent account never counts. A later push, also a merge of `main`, needs a new LGTM. A later review by the skipper without "LGTM" replaces the LGTM.
- After the skipper's LGTM, re-run the failed `adr-approval` run: `gh api -X POST repos/{owner}/{repo}/actions/runs/{run_id}/rerun-failed-jobs`. The check does not run again by itself on a review.
- A cloud session cannot run a model from another company. For a major change, ask for the review with the `agent:` label of a company other than the author's (section 6). When the author is Grok or Gemini, Claude is permitted. Use only an agent that has a runner (`docs/process/ai-team.md` section 2). Their scheduled tasks pick it up. If no reviewer claims it in 48 hours, open a `needs:skipper` issue (section 6, rule 11). See `docs/process/ai-team.md` section 3.
- The reviewer uses [.agents/prompts/independent-review.md](.agents/prompts/independent-review.md). It posts its findings in the pull request, with its role and its exact model ID.
- The author answers each finding: a fix, or a reason not to fix it.
- When the verdict is BLOCK or CHANGES NEEDED, the review has not passed. Send the fixes and the reasons back to a reviewer of the same kind for a new round. Repeat until the verdict is NO FINDINGS, or the reviewer accepts each reason. Only the reviewer closes a finding.
- Ask the skipper for an LGTM only after the review passes.
- Code that is not critical needs only this one review, also for tier R and R+. The deployment audit (below) is the strict review before the code runs aboard.
- Then the author merges the pull request with the GitHub API and closes the linked issue.
- You fix your own merge conflicts. Merge `main` into your branch. Never ask the skipper to resolve a conflict.
- Known weakness: all agents use one GitHub account. So the role and the model of a review are a claim that nothing verifies. The scheduled merge audit finds a missing claim, not a false one. The skipper accepts this in the planning phase. A later fix is one GitHub account for each agent family.

### When the skipper reviews

A change in `src/` does not need the skipper only because it is in `src/`. It needs the skipper in these three cases.

**1. A major design or structure change.** The pull request does one of these:

- Adds an Agent Specification, or changes the scope, the authority limits, or the failure behaviour in one.
- Adds, removes, splits, or joins a component or a process, or moves a job from one component to another.
- Changes an interface between components, or the format of stored records, so that old code or old records stop working.
- Adds a language, a framework, or a new external dependency in the decode, alarm, or transmit path.
- Adds the first code that can raise an alarm, or the first code that can transmit.

These are not major: a bug fix, a test, a refactor inside one component, a new value that follows an existing pattern, and code that follows an approved specification.

**2. A contentious change.** One of these is true:

- The author and a reviewer still disagree on a finding after two review rounds.
- The requirements or the ADRs permit two solutions, and the choice changes safety, cost, or what the crew sees.
- The change accepts a known safety risk, or makes a check weaker.
- The author, a reviewer, or the Coordinator wants the skipper's opinion.

**3. Critical code.** A component is critical when the skipper says so, because the crew relies on it for the safety of people or the boat. No component is critical now. A component that is not critical can run aboard without the skipper's LGTM, after its deployment audit (below).

- `tools/critical-paths.json` lists the paths of the critical components. The list is empty now.
- Before a component becomes critical, open a pull request that adds its paths to the list. Include each path that it needs to build and run, for example shared crates and `Cargo.lock`. Give its borders: what is in it, what it needs from outside (for example the operating system), and what can stop it. Link the release issue. Give the test evidence and the open risks. Propose the stricter controls that this component needs. Start with the deferred guards in [ADR-0013](docs/decisions/0013-guard-files-and-approval-guard.md).
- The skipper's LGTM on that pull request makes the component critical. Keep critical components few, small, and simple.
- A component that can transmit on the bus goes on the list before it runs on the bus of the boat.
- Do not tell the crew to rely on a component for safety when it is not on the list.

What CI enforces (hard rule 9): `adr-approval` fails without the skipper's LGTM when a pull request does one of these:

- Adds or removes an Agent Specification: a Markdown file at any depth below `docs/specs/`, except `README.md`, `TEMPLATE.md`, and a test plan (`*-test-plan.md`).
- Adds or removes a component: a `Cargo.toml`, `package.json`, or `pyproject.toml` below `src/`.
- Changes the critical list, or a file at or below a listed path. When the list is not empty, the root `Cargo.toml` and `Cargo.lock` also count as listed. CI does not find a shared crate that is missing from the list. The author and the reviewer check that.

CI cannot find the other cases, for example the first alarm code inside an existing component. They are process rules, not hard rules. For those, the author and the reviewer decide, and the merge audit looks after the merge.

How to ask:

- The author fills in the line "Skipper review" in the pull request template. The reviewer agrees or disagrees in the review. If they disagree, the skipper reviews.
- Finish the independent review first. For a disagreement between the author and a reviewer, do not wait for the review to pass.
- Add `needs:skipper`. Comment `Skipper question:` with the question in plain words, the options, the risk of each option, and your recommendation. The skipper must be able to answer without reading the code.
- For a contentious change, a written answer from the account `oillio` in the pull request is enough. Then follow the answer, remove `needs:skipper`, and continue with the normal review. All other cases need an LGTM.

### Deployment audit

A release needs a deployment audit before it runs aboard, when a person can see or hear its output, or when it can transmit. A recorder that only writes files, and a test whose output goes only to a log, need no audit. The merge audit is different: it runs after each merge, and checks only that the merge followed the rules.

1. **Ask.** The author opens one release issue for each release, also when it is not critical. The title is `Release: <component>, <commit>`. Follow the list in [.agents/prompts/deployment-audit.md](.agents/prompts/deployment-audit.md) for the content. Then the author opens two audit issues that link to it, one for each of two agent families. A family is one company or one open source project, for example Claude, ChatGPT, Gemini, or Grok. The title is `Deployment audit: <component>, <commit>, <family>`. Its "Done when" is: a comment of this family gives NO FINDINGS on the commit. Add `ready`, `role:auditor`, the `agent:` label of the family, and for Claude a `model:` label.
2. **Families.** The author's family is the family that wrote most of the code in the scope.
   - Critical component: two families, and neither is the author's.
   - Other component: one family that is not the author's, and one more, which can be the author's.
3. **Auditors.** Each auditor uses a new session. It posts its own findings before it reads the other audit. In the author's family, use a model that has no `Model:` trailer in the audited code. If each model of the family wrote part of it, use a new session of any of them. Section 6, rule 4, does not apply to a deployment audit. This rule applies.
4. **Scope.** First audit of a component: all its code. Later audits: all changes since the last deployed release, and the code that they touch. Each audit also covers the configuration, the dependency versions, the install procedure, the rollback procedure, and the test procedure for the crew.
5. **External software**, for example Signal K: pin the version. Do not audit its code. Both auditors read the release notes from the installed version to the new version. If one of them finds a possible problem, research it before the deployment. When the software is not critical, this needs no person. The operating system of a computer that runs a critical component is critical too: step 2 and step 7 apply to it as to a critical component.
6. **Findings.** The audit passes when both families give NO FINDINGS on the same commit. Only the auditor closes its finding.
   - NO FINDINGS: the auditor removes `claimed` and closes its audit issue.
   - CHANGES NEEDED or BLOCK: the auditor removes `claimed`, and does not add `ready`. A fix is a normal pull request. Then the author writes the new commit in the release issue and in both audit issues, reopens a closed one, and adds `ready`. Both auditors audit the changes since the commit that they audited.
7. **Approval.**
   - Critical component: each release needs the skipper's approval. The first one is the LGTM on the pull request for the critical list. For a later one, add `needs:skipper` to the release issue, with the changes, the open risks, the crew test procedure, and the rollback procedure.
   - Other component: no approval, except in the cases below.
   - No install when an alarm is active.
   - Ask the crew before an install underway (CORE-PL-01). Also ask when a plan to go underway in the next 12 hours is known.
   - Ask before an install when no crew is aboard, or when the crew is asleep. This starts when a component is critical and First Mate can detect if the crew is aboard.
   - The crew can request a rollback at any time, also during an alarm.
8. **Deploy only the audited commit.** If a file in the audit scope changed after the audited commit, do step 6 first. After the install, write the date, the installed commit, and the result in the release issue, and close it. An agent can close it when the skipper approved the release or when no approval was necessary.

No CI check finds a missing audit. The merge audit looks for release issues, but it cannot see an install that nobody recorded. For a critical component, CI requires the skipper's LGTM for the critical list, and the skipper gives it only when both audits are linked.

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

### Talk through the repository

Put questions, findings, decisions, and status in issues and pull request comments, not in a chat. A chat is not a record (ADR-0003). This is a guideline, not a hard rule. When a chat gives a decision or a fact, copy it into the issue or the pull request, with the date.

### Agent work queue

Each agent (Claude, ChatGPT, Gemini, Grok) can run a scheduled task that looks for work in this repository. The skipper sets up each task. The Coordinator (Claude Opus, `.agents/roles/coordinator.md`) plans the work and sets the labels. Fable has no scheduled task: the skipper starts it by hand with `.agents/prompts/fable-session.md`. They use [.agents/prompts/work-pickup.md](.agents/prompts/work-pickup.md). Labels tell each agent what to do. Each open item for an agent has one label from each group:

| Group | Labels | Meaning |
|---|---|---|
| Who | `agent:claude`, `agent:chatgpt`, `agent:gemini`, `agent:grok`, `agent:any` | The agent that does the work. `agent:any`: the first agent that claims it. |
| Model | `model:opus`, `model:sonnet`, `model:fable` | Only with `agent:claude`. The Claude model that does the work. No label: Sonnet. Routing: `docs/process/ai-team.md` section 2. |
| Role | `role:coordinator`, `role:architect`, `role:implementer`, `role:verifier`, `role:domain-reviewer`, `role:auditor` | The role file in `.agents/roles/` to follow |
| State | `ready`, `claimed`, `in-review` | `ready`: free to claim. `claimed`: an agent works on it. `in-review`: a pull request waits for review. Done: the issue or pull request is closed. |

`needs:skipper` is the skipper's only queue. An item with `needs:skipper` is not agent work. Do not put `ready` on it.

Rules:

1. **Claim.** Before you work, remove `ready`, add `claimed`, and comment `Claimed: <exact model ID>, <role>, <UTC time>`. Then read the comments again. If another `Claimed:` comment came before yours and after the last release, that claim wins. Comment `Backed off`, and stop. This rule also applies to a live session that watches its own pull request: claim before you act on a review, a check result, or a comment. A `Resumed:` comment counts as a claim (`.agents/prompts/work-pickup.md`).
2. **Stale claim.** The claimer is the model ID in the latest `Claimed:` or `Taken over:` comment. All agents use one GitHub account, so the account does not tell you the claimer. A claim is stale when 24 hours passed with no commit whose `Model:` trailer is that model ID, and no comment that gives that model ID. Then any allowed agent can take it over. Comment `Taken over: <model ID>, <role>, <UTC time>. Old claim: <link>`.
3. **Limits.** Take only an item whose `agent:` label names you, or `agent:any`. A Claude agent also takes only an item whose `model:` label names its model (no `model:` label means Sonnet). Skip an item with `needs:skipper`, except with rule 7. Check this again after you claim. Set `Status: Accepted` only when the skipper asked for it in an issue or a comment. Merge only a pull request whose review request (rule 5) names your `agent:` label, and for Claude your `model:` label, as the author's. Never close an item with `needs:skipper`, except with rule 7.
4. **No self-review.** Before you review, read the `Model:` and `Session-Models:` trailers of the pull request. Skip the review if one of them is your exact model ID. For a major change, also skip it if your company made one of those models. If a commit has no trailer, or the trailer says `unknown`, use the author model in the review request. If that is also missing, skip the review and comment why.
5. **Ask for a review.** The author puts `ready`, `role:verifier`, and the `agent:` label of an allowed reviewer (section 5) on the pull request. For a Claude reviewer, the author also puts its `model:` label. For a major change, the reviewer is from a company other than the author's: for a Claude author, `agent:chatgpt`, `agent:gemini`, or `agent:grok`. For an author from another company, `agent:claude` is also permitted. The author removes its own `agent:` and `model:` labels. The author comments `Review request: author <model ID>, <role>, agent:<author's label>, model:<author's label or none>. Kind: major | larger | minor`. All labels in this comment are the labels of the author, not of the reviewer: the reviewer uses them to hand back (rule 6). Example from Grok: `Review request: author grok-4.7, implementer, agent:grok, model:none. Kind: larger`.
6. **Hand back.** After the review, the reviewer removes `claimed`, `role:verifier`, and its `agent:` and `model:` labels. It puts back the author's `role:`, `agent:`, and `model:` labels from the review request, and `ready`.
   - CHANGES NEEDED or BLOCK: the author claims, fixes, answers each finding, and asks for the next round with rule 5.
   - NO FINDINGS: the author claims and merges. If section 5 needs the skipper's LGTM, the author adds `needs:skipper`, removes `claimed`, and comments what the skipper must review.
7. **After the skipper's LGTM.** A pull request with `needs:skipper` and an LGTM on its head commit goes back to the author: the `agent:` and `model:` labels in its review request. Re-run `adr-approval` (section 5). When all checks are green, merge, and remove `needs:skipper`. A new push needs a new LGTM.
8. **Issue to pull request.** When you open a pull request for a claimed issue, put `in-review` on the issue and remove `claimed`. When an item closes, remove its state labels.
9. **Release.** When you stop before the work is done, remove `claimed`, put `ready` back, and comment what is left.
10. **One claim at a time, many items in a run.** Hold one claim at a time. Finish it, or release it. Then make lists A and B again and take the next item. Stop the run when both lists are empty for you, or when the run is 90 minutes old. Never start an item after 75 minutes. At 90 minutes, stop the work and release the item (rule 9), also in the middle of an item. Do not take an item again in the same run when nothing new happened on it since you left it. New means any change after you left it, except your own commits, comments, and label changes. A check result always counts as new. Never review an item that you wrote, committed to, or asked a review for in this run. A review needs a new run. Rules 1 to 9 apply to each item.
11. **Nobody takes it.** Any agent that sees an item with `ready` and no claim for 48 hours, whatever its `agent:` label, opens one `needs:skipper` issue that links the item. First check that no such issue exists. The same applies to a claim that stayed stale (rule 2) for 48 hours, and to a pull request with an LGTM that the author has not merged in 48 hours. For an item with `model:fable`, the limit is 7 days, because the skipper starts each Fable session by hand.

Board columns follow the state labels: `ready` is "Ready", `claimed` is "In progress", `in-review` is "In review". [VERIFY] The board does not move cards on a label change by itself. The agent moves the card when its tools can. The labels are the record.

## 7. Commands

| Command | What it does |
|---|---|
| `make check` | Runs all checks (docs, requirement IDs, ADRs, command guard, unit tests, transmit guard). A Claude Code Stop hook also runs it. |
| `make docs` | Runs the docs checks only |
| `make test` | Runs the unit tests for the repository tools |
| `make guard` | Runs the advisory transmit guard (ADR-0002): fails on bus transmit code outside `tools/transmit-allowlist.json` |
| `make lint` | Runs ruff format check and ruff check for Python. Needs `ruff`. |
| `make adr-index` | Rebuilds the ADR index and the "Current rules" section in `docs/decisions/README.md` |
| `make hooks` | Installs the git hooks. Run once per clone. Needs `jq`. |

The CI workflow `toolchains` checks format, lint, and tests for Rust, TypeScript, and Python by itself when code of that language exists. Rust: `cargo fmt`, `cargo clippy -D warnings`, `cargo test`. TypeScript: the npm scripts `format:check`, `lint`, `typecheck`, `test`. Python: ruff. The workflow `transmit-guard` is advisory: it is not a required check, so read its result before you merge.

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
| `src/` | Runtime code. Not critical until its path is in `tools/critical-paths.json` (hard rule 9). |
| `.agents/` | Role and prompt files for any agent |
