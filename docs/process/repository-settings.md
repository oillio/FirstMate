# Repository settings

Status: DRAFT. Added 13 Dec 2026. The one-time setup that made these settings is at the git tag `setup-complete` (file `SETUP.md`).

This page lists the GitHub settings that the process depends on. The merge audit reads it. Only the skipper can change these settings: the agent account has Write access, not Admin.

## Accounts

| Account | Who | Access |
|---|---|---|
| `oillio` | The skipper | Owner, Admin. On the ruleset bypass list. Its LGTM is the only one that `adr-approval` accepts (user ID 205051). |
| `firstmate-crew` | All agents | Write. Opens, reviews, and merges pull requests. Cannot change settings. |

## Ruleset on `main` ("AI Controls active")

| Setting | Value |
|---|---|
| Require a pull request before merging | On. Required approvals: 0. Code-owner review: OFF. |
| Required status checks | `checks`, `adr-approval` |
| Block force pushes | On |
| Restrict deletions | On |
| Bypass list | `oillio` only |

`CODEOWNERS` names the skipper for `docs/decisions/` only. GitHub then asks for the skipper's review on ADR pull requests. The ruleset does not require it. `adr-approval` requires the LGTM where it is needed.

## Actions policy ("Settings → Actions → Policies")

Since 2 Dec 2026, GitHub blocks `pull_request_target` in public repositories by default. The check `adr-approval` needs it.

| Setting | Value |
|---|---|
| Target | Workflow files that match `adr-approval.yml` |
| Restrict events | On. The default events, plus `pull_request_target` |
| Enforcement | Active (not "Evaluate") |

Tested 13 Dec 2026 with PR #54: `adr-approval` ran and failed an ADR acceptance with no LGTM, as intended.

## Board

The GitHub Project "First Mate" ([ADR-0010](../decisions/0010-review-queue-on-github.md)). Project workflows: auto-add issues and pull requests, item closed to Done, pull request merged to Done.

## Labels

`type:task`, `type:adr`, `type:approval`, `type:aboard`, `needs:skipper`, `source:agent`, `audit:finding`, `tier:L`, `tier:M`, `tier:R`.

Agent work queue (`AGENTS.md` section 6): `agent:claude`, `agent:chatgpt`, `agent:gemini`, `agent:grok`, `agent:any`, `model:opus`, `model:sonnet`, `model:fable`, `role:coordinator`, `role:architect`, `role:implementer`, `role:verifier`, `role:domain-reviewer`, `role:auditor`, `ready`, `claimed`, `in-review`, `final-review`.

## Scheduled tasks

| Task | Schedule | Prompt |
|---|---|---|
| Merge audit | Daily | [.agents/prompts/merge-audit.md](../../.agents/prompts/merge-audit.md) |
| Work pickup, one task for each agent that the skipper sets up | Set by the skipper in each tool | [.agents/prompts/work-pickup.md](../../.agents/prompts/work-pickup.md) |
