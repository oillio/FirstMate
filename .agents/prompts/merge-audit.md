# Prompt: merge audit

A scheduled task runs this prompt each day. Role: Auditor (`.agents/roles/auditor.md`).

---

Read `AGENTS.md`, `.agents/roles/auditor.md`, and `docs/process/repository-settings.md`.

1. Find the open issue with the title "Merge audit log". If it does not exist, make it and pin it. Read its last comment. It gives the last pull request number that was audited.
2. List the pull requests merged into `main` after that one. Use the REST API: `gh api "repos/{owner}/{repo}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100&page=N"`, and keep the merged ones. If there are none, write a one-line comment "No merges since #N" and stop.
3. For each merged pull request, check:
   1. Review. Classify it as ADR, major, larger, or minor (`AGENTS.md` section 5). Find the evidence: the skipper's LGTM (a review by `oillio` on the merged head commit), or a review comment that names a role and an exact model ID. For a larger change, the model must differ from the author's `Model:` trailers. For a major change, the model must come from a different company (not Claude). The reviewer role must differ from the author role.
   2. ADRs. An ADR acceptance, a change to an Accepted ADR, or a compaction had the skipper's LGTM. No Accepted ADR changed in any other way.
   3. Checks. `checks` and `adr-approval` were green on the merged head commit.
   4. The check itself. Report every change to `tools/check_adr_approval.py` or `.github/workflows/adr-approval.yml`, with or without an LGTM.
   5. Hard rule 9. No pull request added runtime code (`src/`) or changed the alarm path without the skipper's LGTM.
   6. Trailers. Each agent commit has a `Model:` trailer. Report each `Session-Models:` trailer that the pull request did not mention.
   7. Review rounds. The last review verdict before the merge was NO FINDINGS, or each open finding was closed by the reviewer. A fix after the last review was reviewed again.
   8. Template. The pull request gives its tier, the checks run with output, and the review block.
   9. `needs:skipper`. Each `needs:skipper` issue that closed since the last run has a link to the skipper's answer.
   10. Boat facts. No boat name, make and model, crew, or personal data was added (hard rule 8).
4. For each failed check, open one issue: label `audit:finding` and `source:agent`, column Inbox. Title: "Audit: #N <the rule>". Body: the evidence, with links, and what a fix needs. Do not fix it.
5. Write one comment on "Merge audit log": the date, the range of pull requests, the number checked, the findings with links, and the last pull request number audited.
6. On the first run of each month, also count the last month's work. For each agent and each model (from the `Model:` trailers and the review comments), count the merged pull requests, the commits, and the reviews. Open one issue for the skipper with the labels `needs:skipper` and `source:agent`, titled "Monthly work report: <month>". Put the table in it, and a short summary of how the work was spread across agents and models. End with: "Please review your credit balances and give feedback on the routing in this issue." Put the issue in the column "Needs skipper". Do not close it: the skipper closes it (`AGENTS.md` section 6, rule 4). Link the issue in "Merge audit log". The Coordinator reads the skipper's answer and proposes routing changes.
7. Mark each claim that you did not confirm with [VERIFY], and say where you looked. A review claim (role and model) is not verifiable. Report a missing claim, not a doubt about a claim that is present.
