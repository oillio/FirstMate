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
| Auditor | Scheduled merge audit, docs, ADR index, traceability, sync of copies | Change requirements content. Fix or revert a merge. |

The skipper is the only human. In the planning phase, the skipper accepts ADRs and reads the audit findings. Agents merge after an independent review (`AGENTS.md` section 5).

## 2. Which tool for which work (candidate)

| Work | First choice | Second choice | Why |
|---|---|---|---|
| Daily build work in the repository | Claude Code (desktop app or CLI) | Codex CLI (ChatGPT) | Runs commands, tests, and git on the local clone |
| Independent review of a major change (`AGENTS.md` section 5) | ChatGPT (Codex CLI) or Grok | The other one | A different company trains a different model. It makes different errors. |
| Independent review of a larger change | A different Claude model | ChatGPT or Grok | Different models make different errors |
| Independent review of a minor change | A new session in a different role | Any | A new session has no memory of the work |
| Hard design questions and one-way-door ADRs | Fable (limited access) | Claude Opus | Use limited access where the stakes are highest. Fable 5.2 has extra cybersecurity safeguards. Use it for design text, not for bus-protocol code or bus-flood tests. |
| Research with current web sources | Claude, Grok | ChatGPT | Compare two sources for important facts |
| Exploratory design chat | claude.ai Project "First Mate" | Any | Results go into the repository by pull request |

## 3. How to run a review by another company's model

A cloud session (Claude Code on the web, a claude.ai project thread) can run Claude models only.

1. The author writes the review request in the pull request: the link, the tier, the requirement IDs, and the text of `.agents/prompts/independent-review.md`. For a new round, it also links the earlier findings and responses.
2. Run it with one of these:
   - The scheduled work-pickup task of ChatGPT or Grok. Label the pull request `ready`, `role:verifier`, and `agent:chatgpt` or `agent:grok` (`AGENTS.md` section 6).
   - Codex CLI on the Mac, in the repository folder. It reads `AGENTS.md`. Ask: "Review pull request #N. Follow .agents/prompts/independent-review.md." [VERIFY] Codex CLI is installed (issue #10).
   - ChatGPT or Grok in a chat. Paste the request. The repository is public, so a model with web access can read the pull request. Otherwise paste the diff.
3. Post the result in the pull request. Start it with `Reviewer: Verifier, <exact model ID>, run by <person or tool>`.

## 4. Rules for all agents

- Start every session from `AGENTS.md`.
- Short tasks. Do not keep state in a long chat. Read state from the repository.
- Report the commands you ran and their output. Do not report a result that you did not see.
- A finding from a reviewer goes in the pull request, not only in a chat.
- The task has a "Done when" condition that a command can check. An agent's statement that it is done is not evidence.
- See [guardrails.md](guardrails.md) for the checks and their limits.
