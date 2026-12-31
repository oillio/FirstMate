# Guardrails

Status: DRAFT. Rewritten 13 Dec 2026. The first version (21 Nov 2026) is deferred in [ADR-0013](../decisions/0013-guard-files-and-approval-guard.md).

The skipper cannot read every line of agent work. These guardrails keep the most important rules structural (principle 11, "keys, not prompts"), at a cost that fits the planning phase. A control starts when the thing that it protects exists.

## 1. Layers

| Layer | What it does | Enforced by | Strength |
|---|---|---|---|
| `checks` CI check | Runs `make check`: requirement IDs, ADR rules, the command-PGN tripwire, unit tests | GitHub Actions, required status check | Strong |
| `adr-approval` CI check | Fails an ADR acceptance, a change to an Accepted ADR, a change to this check or to the transmit guard, a new or removed specification or component, or a change to critical code (`tools/critical-paths.json`), without the skipper's LGTM | GitHub Actions, required status check. The script runs from the base commit. | Strong. The script and the workflow come from the base branch. |
| Branch ruleset | No direct push to `main`, no force push, no branch delete. Required checks must pass. | GitHub ruleset ([repository-settings.md](repository-settings.md)) | Strong |
| Independent review | A different role reviews each pull request before an agent merges it. A larger change also needs a different model. A major change needs a model from a different company. | `AGENTS.md` section 5, checked by the merge audit | Weak. The role and model are a claim. |
| Merge audit | Checks each merged pull request after the fact. Opens an `audit:finding` issue for each problem. | Scheduled agent task ([.agents/roles/auditor.md](../../.agents/roles/auditor.md)) | Detection only, after the merge |
| Deployment audit | Two agent families audit the exact commit, the configuration, and the install and rollback procedures before a release goes aboard | `AGENTS.md` section 5. For a critical component: the skipper's LGTM on the critical list, with the release issue linked. | Medium. No CI check finds a missing audit, and the family of an auditor is a claim. |
| `deny` rules | Claude Code refuses force push, push to `main`, and hard reset | `.claude/settings.json` | Medium. Tripwire only. |
| Stop hook | When Claude tries to stop with changed files and `make check` fails, Claude continues | `.claude/hooks/stop-check.sh` | Medium. Stops a false "done". |
| `Model:` and `Session-Models:` trailers | Show which model made each commit | Git hook | Detection only |

## 2. Known limits

- `adr-approval` finds a new or removed specification or component. No check can find any other major design change, or a contentious change. The author and the reviewer decide, and the merge audit looks after the merge. A wrong "not needed" can reach `main`.
- `adr-approval` protects only the paths in the critical list and the root Cargo files. It does not find a shared crate that is missing from the list. If somebody deploys code without a deployment audit, or relies on a component that is not on the list, no check stops it.
- `transmit-guard` does not expand macros. For code that is not critical, only the independent review and the deployment audit look for a hidden transmit path in `src/`.
- All agents use one GitHub account (`firstmate-crew`). A false review claim ("a different model reviewed this") is not detectable. The skipper accepts this in the planning phase. A later fix: one account for each agent family, and a check that the reviewer account differs from the author account.
- The `adr-approval` check does not run again by itself after a review. The author agent re-runs it after the skipper's LGTM. A review trigger would take the workflow file from the pull request, so a pull request could replace the check.
- The check fetches the pull request with no credentials. It works only while the repository is public.
- Hooks and `deny` rules are best-effort. Other agents (Codex, Gemini, Grok) do not read `.claude/settings.json`. For them, only CI, the ruleset, and the audit apply.
- The Stop hook lets Claude stop at the second attempt in one turn, to prevent a loop. Claude must then report the failure.
- The skipper's own GitHub credentials are on the Mac. A determined agent on the Mac could use them.

- Tier R code that is not critical gets one review by a different model. That model can be another Claude model with the same blind spots. The deployment audit finds some of these defects later, in a larger and slower review. The skipper chose this on 30 Dec 2026.
- A deployment audit reads much code at one time, so it finds less for each line than a small review. Deploy in small steps. Two families can also make the same error when the specification is wrong. Replay and tests aboard stay necessary.
- Claude, Grok, and Gemini have a runner now ([ai-team.md](ai-team.md) section 2). A critical component needs two families other than the author's. With three runners, that is possible when one family wrote most of the code. When one runner stops, a critical component cannot pass its audit. ChatGPT has no runner yet.
- The agent account can write to the private repositories of the project, and this repository is public. Only the instructions stop an agent that copies private data here, and the daily merge audit finds it only later. A revert does not make the data private again. The skipper accepted the read access on 31 Dec 2026.

## 3. When the controls grow

The controls grow for each component when it becomes critical (`AGENTS.md` section 5, "When the skipper reviews"). The pull request that adds the component to `tools/critical-paths.json` proposes which parts of ADR-0013 to restore. The skipper decided on 22 Dec 2026 that the skipper's review of each `src/` change is not necessary before that.

## 4. Open checks

1. Check the model-switch setting. `.claude/settings.json` has `"switchModelsOnFlag": false`. [VERIFY] Nobody has confirmed this key name. A wrong key is ignored with no error: an inert setting (SD-01). Open `/config` in Claude Code and confirm that the "switch models when a message is flagged" option shows "off" or "ask".
2. [VERIFY] A re-run of a failed `adr-approval` run clears the required check. A test pull request proves it after the merge.
