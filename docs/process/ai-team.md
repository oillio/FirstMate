# AI team

Status: DRAFT.

## 1. Roles

Each role is a file in `.agents/roles/`. Any agent can take any role. A role is a set of instructions and limits, not a model.

| Role | Does | Does not |
|---|---|---|
| Architect | Requirements, specifications, ADR drafts, design notes | Write production code. Accept ADRs. |
| Implementer | Code and unit tests on a branch, to a specification | Change specifications or acceptance tests |
| Verifier | Acceptance tests, seeded-defect tests, independent code review | Review code that it wrote |
| Domain Reviewer | Seamanship, COLREGs, NMEA 2000, marine standards review | Approve code changes alone |
| Auditor | Scheduled merge audit, deployment audit, docs, ADR index, traceability, sync of copies | Change requirements content. Fix or revert a merge. |
| Coordinator | Plans and routes work, owns `AGENTS.md` and the architecture. Claude Opus only. | Review its own work. Accept ADRs. |

The skipper is the only human. The skipper accepts ADRs, reviews the cases in `AGENTS.md` section 5, "When the skipper reviews", and reads the audit findings. Agents merge all other changes after an independent review (`AGENTS.md` section 5).

## 2. Model routing

The skipper approved this routing in the project chat on 13 Dec 2026 ("LGTM"). Aims: use the credits of every account well, give each agent broad input across the repository, and keep Claude Opus in control of quality.

| Agent and model | Labels | Work |
|---|---|---|
| Claude Opus | `agent:claude`, `model:opus` | Coordinator (`.agents/roles/coordinator.md`): plans, labels issues, owns `AGENTS.md` and the architecture. Writes little itself. |
| Claude Sonnet | `agent:claude`, `model:sonnet` | The default worker. Tier L and M builds, docs, tests, the Auditor, reviews of minor changes, and reviews of larger changes when the author was not Sonnet. Most of the volume. |
| Fable | `agent:claude`, `model:fable` | Rare. Hard spikes, one-way-door ADRs, and deep reviews of the whole process. The Coordinator decides when. Fable runs in a separate account. The skipper starts it by hand with `.agents/prompts/fable-session.md`. Use it for design text, not for bus-protocol code or bus-flood tests. |
| ChatGPT | `agent:chatgpt` or `agent:any` | Outside reviews of major changes. Self-contained builds labelled `agent:any`. |
| Gemini | `agent:gemini` or `agent:any` | The same as ChatGPT. |
| Grok | `agent:grok` or `agent:any` | The same as ChatGPT. Also research with current web sources. |

An `agent:claude` issue with no `model:` label goes to Sonnet.

Rotation, for broad input:

- Outside reviews of major changes rotate between the outside agents that have a runner (table below). The Coordinator picks the agent that did its last review the longest time ago.
- Each month, the Coordinator opens one read-only "architecture review" issue for each outside agent. Each issue covers one area that the agent has not reviewed yet. The result is a comment with findings, not a pull request.
- The independent-review rules in `AGENTS.md` section 5 still apply. The rotation never makes a reviewer the same model as the author.

One runner for each agent label, with one exception. Two scheduled tasks with the same `agent:` label race on the claim rule. So the two Claude pickup tasks (Sonnet and Opus) start at least 2 hours apart, and each run stops after 90 minutes (`AGENTS.md` section 6, rule 10). The skipper runs one pickup task for each agent label:

| Agent label | Runner |
|---|---|
| `agent:claude` | Two Claude Code scheduled tasks, one Sonnet and one Opus, at least 2 hours apart [VERIFY] The skipper sets the schedule outside the repository |
| `agent:grok` | Cursor project with a Grok model (the skipper confirmed it on PR 56, 13 Dec 2026) |
| `agent:chatgpt` | Not set up yet [VERIFY] |
| `agent:gemini` | Not set up yet [VERIFY]. Plan (skipper, 30 Dec 2026): a cloud automation in Google Antigravity, with a Gemini Pro model. It uses a token of the agent account with the scope `repo`, so that it can read the private repositories of the project for context (skipper, 31 Dec 2026). It writes only in this repository, and it never copies private data into it (`AGENTS.md` hard rule 8). The token can also write to the private repositories: the prompt and the audits limit this, not the token. Never use the skipper's account: an LGTM from that account is an approval. Do not install the Antigravity GitHub App: it also signs in as the repository owner, and it asks for write access to administration, secrets, and workflows. Antigravity cuts an instruction file after 24,000 bytes, so its prompt must tell it to read all of `AGENTS.md`. Do not send work to it before the skipper confirms the runner and it passes a process test. |

The runner must use a model of the company that the label names. Otherwise the company check in `AGENTS.md` section 6, rule 4, is false. Cursor and Google Antigravity can also run models of other companies. Set one fixed model of the correct company. Do not use an automatic model choice.

Credits: nobody in the repository can see a credit balance. The merge audit counts the work of each agent and model once a month (`.agents/prompts/merge-audit.md`). The skipper adjusts the routing from that count and from the balances that only the skipper can see.

## 3. How to run a review by another company's model

A cloud session (Claude Code on the web, a claude.ai project thread) can run Claude models only.

1. The author writes the review request in the pull request: the link, the tier, the requirement IDs, and the text of `.agents/prompts/independent-review.md`. For a new round, it also links the earlier findings and responses.
2. Run it with one of these:
   - The scheduled work-pickup task of ChatGPT, Gemini, or Grok. Label the pull request `ready`, `role:verifier`, and `agent:chatgpt`, `agent:gemini`, or `agent:grok` (`AGENTS.md` section 6).
   - Codex CLI on the Mac, in the repository folder. It reads `AGENTS.md`. Ask: "Review pull request #N. Follow .agents/prompts/independent-review.md." [VERIFY] Codex CLI is installed (issue #10).
   - ChatGPT, Gemini, or Grok in a chat. Paste the request. The repository is public, so a model with web access can read the pull request. Otherwise paste the diff.
3. Post the result in the pull request. Start it with `Reviewer: Verifier, <exact model ID>, run by <person or tool>`.

## 4. Rules for all agents

- Start every session from `AGENTS.md`.
- Short tasks. Do not keep state in a long chat. Read state from the repository.
- Report the commands you ran and their output. Do not report a result that you did not see.
- A finding from a reviewer goes in the pull request, not only in a chat.
- The task has a "Done when" condition that a command can check. An agent's statement that it is done is not evidence.
- See [guardrails.md](guardrails.md) for the checks and their limits.
