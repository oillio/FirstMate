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

The skipper approved this routing in the project chat on 13 Dec 2026 ("LGTM"). On 31 Dec 2026 the skipper changed it: Grok and Gemini are full coding partners, not only reviewers. Aims: use the credits of every account well, give each agent broad input across the repository, and keep Claude Opus in control of quality.

| Agent and model | Labels | Work |
|---|---|---|
| Claude Opus | `agent:claude`, `model:opus` | Coordinator (`.agents/roles/coordinator.md`): plans, labels issues, owns `AGENTS.md` and the architecture. Writes little itself. |
| Claude Sonnet | `agent:claude`, `model:sonnet` | A full builder: builds, docs, and tests. Also the Auditor, reviews of minor changes, and reviews of larger changes when the author was not Sonnet. |
| Fable | `agent:claude`, `model:fable` | Rare. Hard spikes, one-way-door ADRs, and deep reviews of the whole process. The Coordinator decides when. Fable runs in a separate account. The skipper starts it by hand with `.agents/prompts/fable-session.md`. Use it for design text, not for bus-protocol code or bus-flood tests. |
| ChatGPT | `agent:chatgpt` or `agent:any` | The same as Grok, when it has a runner. |
| Gemini | `agent:gemini` or `agent:any` | The same as Grok. |
| Grok | `agent:grok` or `agent:any` | A full builder: builds, docs, and tests of each tier, the same as Sonnet. Also outside reviews of major changes, and research with current web sources. |

An `agent:claude` issue with no `model:` label goes to Sonnet.

Share of the builds, so that no account has unused credits:

- A build is an issue that ends in a merged pull request: code, tests, docs, or a specification. A review or a comment is not a build.
- Sonnet, Grok, and Gemini are equal builders. The Coordinator gives each new build to the builder with a runner that has the fewest builds: open ones, and ones merged in the last 14 days. A build goes to a different builder only for a reason that the Coordinator writes in the issue.
- Keep at least one `ready` item for each builder that has a runner. When a builder has none, the Coordinator makes an open issue ready, if one has a "Done when" condition and needs no answer from the skipper.
- Use `agent:any` only when it does not matter who builds. The fastest runner takes these items, so they do not share the work.
- An independent review is still necessary for each build (`AGENTS.md` section 5). For a build by Grok or Gemini, Sonnet or the other outside agent can review.

Rotation, for broad input:

- Reviews of major changes rotate between the agents that have a runner (table below) and are from a company other than the author's. The Coordinator picks the agent that did its last review the longest time ago.
- Each month, the Coordinator opens one read-only "architecture review" issue for each outside agent. Each issue covers one area that the agent has not reviewed yet. The result is a comment with findings, not a pull request.
- The independent-review rules in `AGENTS.md` section 5 still apply. The rotation never makes a reviewer the same model as the author.

One runner for each agent label, with one exception. Two scheduled tasks with the same `agent:` label race on the claim rule. So the two Claude pickup tasks (Sonnet and Opus) start at least 2 hours apart, and each run stops after 90 minutes (`AGENTS.md` section 6, rule 10). The skipper runs one pickup task for each agent label:

| Agent label | Runner |
|---|---|
| `agent:claude` | Two Claude Code scheduled tasks, one Sonnet and one Opus, at least 2 hours apart [VERIFY] The skipper sets the schedule outside the repository |
| `agent:grok` | Cursor project with a Grok model (the skipper confirmed it on PR 56, 13 Dec 2026) |
| `agent:chatgpt` | Not set up yet [VERIFY] |
| `agent:gemini` | A cloud automation in Google Antigravity, with the setting "Gemini Pro" (the skipper asked for it on 30 Dec 2026). The process test passed on 31 Dec 2026: #162 and #164. Gemini cannot see its own model ID, so its prompt gives `gemini-4-neon`. When the setting starts a different model, change the prompt. It uses a token of the agent account with the scope `repo`, so that it can read the private repositories (section 4). The token can also write to them. Only the prompt stops this. The merge audit looks for such a write after it occurs (`.agents/prompts/merge-audit.md`, check 12). Never use the skipper's account: an LGTM from that account is an approval. Do not install the Antigravity GitHub App: it also signs in as the repository owner, and it asks for write access to administration, secrets, and workflows. Antigravity cuts an instruction file after 24,000 bytes, so its prompt must tell it to read all of `AGENTS.md`. |

The runner must use a model of the company that the label names. Otherwise the company check in `AGENTS.md` section 6, rule 4, is false. Cursor and Google Antigravity can also run models of other companies. Set one fixed model of the correct company. Do not use an automatic model choice.

Credits: nobody in the repository can see a credit balance. The merge audit counts the work of each agent and model once a month (`.agents/prompts/merge-audit.md`). The skipper adjusts the routing from that count and from the balances that only the skipper can see.

## 3. How to run a review by another company's model

A cloud session (Claude Code on the web, a claude.ai project thread) can run Claude models only.

1. The author writes the review request in the pull request: the link, the tier, the requirement IDs, and the text of `.agents/prompts/independent-review.md`. For a new round, it also links the earlier findings and responses.
2. Run it with one of these:
   - The scheduled work-pickup task of ChatGPT, Gemini, or Grok. Label the pull request `ready`, `role:verifier`, and `agent:chatgpt`, `agent:gemini`, or `agent:grok` (`AGENTS.md` section 6). Use only an agent that has a runner (section 2).
   - Codex CLI on the Mac, in the repository folder. It reads `AGENTS.md`. Ask: "Review pull request #N. Follow .agents/prompts/independent-review.md." [VERIFY] Codex CLI is installed (issue #10).
   - ChatGPT, Gemini, or Grok in a chat. Paste the request. The repository is public, so a model with web access can read the pull request. Otherwise paste the diff.
3. Post the result in the pull request. Start it with `Reviewer: Verifier, <exact model ID>, run by <person or tool>`.

## 4. Rules for all agents

- Start every session from `AGENTS.md`.
- Each agent can read all repositories of the project, also the private ones, for context (skipper, 31 Dec 2026). For example, a bug report from the boat can need the boat configuration. This repository is public: never copy or describe private data in it (`AGENTS.md` hard rule 8). A runner for this repository writes only in this repository.
- Short tasks. Do not keep state in a long chat. Read state from the repository.
- Report the commands you ran and their output. Do not report a result that you did not see.
- A finding from a reviewer goes in the pull request, not only in a chat.
- The task has a "Done when" condition that a command can check. An agent's statement that it is done is not evidence.
- See [guardrails.md](guardrails.md) for the checks and their limits.
