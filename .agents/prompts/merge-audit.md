# Prompt: merge audit

A scheduled task runs this prompt each day. Role: Auditor (`.agents/roles/auditor.md`).

---

Read `AGENTS.md`, `.agents/roles/auditor.md`, and `docs/process/repository-settings.md`.

1. Find the open issue with the title "Merge audit log". If it does not exist, make it and pin it. Read its last comment. It gives the last pull request number that was audited.
2. List the pull requests merged into `main` after that one. Use the REST API: `gh api "repos/{owner}/{repo}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100&page=N"`, and keep the merged ones. If there are none, do only the check of release issues (end of step 3), write a one-line comment "No merges since #N" with the result, and stop.
3. For each merged pull request, check:
   1. Review. Classify it as ADR, major, larger, or minor (`AGENTS.md` section 5). Find the evidence: the skipper's LGTM (a review by `oillio` on the merged head commit), or a review comment that names a role and an exact model ID. For a larger change, the model must differ from the author's `Model:` trailers. For a major change, the model must come from a different company (not Claude). The reviewer role must differ from the author role.
   2. ADRs. An ADR acceptance, a change to an Accepted ADR, or a compaction had the skipper's LGTM. No Accepted ADR changed in any other way.
   3. Checks. `checks` and `adr-approval` were green on the merged head commit.
   4. The check itself. Report every change to `tools/check_adr_approval.py` or `.github/workflows/adr-approval.yml`, with or without an LGTM.
   5. Hard rule 9 and section 5, "When the skipper reviews". No critical code (`tools/critical-paths.json`) changed without the skipper's LGTM. A pull request that added a path to that list links its release issue. For each pull request that changed `src/`: the author and the reviewer both gave a "Skipper review" line. If one of them said "needed", the skipper's LGTM or written answer is there. Read the diff. Report a major design or structure change (`AGENTS.md` section 5) that did not go to the skipper.
   6. Trailers. Each agent commit has a `Model:` trailer. Report each `Session-Models:` trailer that the pull request did not mention.
   7. Review rounds. The last review verdict before the merge was NO FINDINGS, or each open finding was closed by the reviewer. A fix after the last review was reviewed again.
   8. Template. The pull request gives its tier, the checks run with output, and the review block.
   9. `needs:skipper`. Each `needs:skipper` issue that closed since the last run has a link to the skipper's answer.
   10. Boat facts. No boat name, make and model, crew, or personal data was added (hard rule 8).
   11. Claims and races. For each merged pull request and its linked issue, look for these four signals (`AGENTS.md` section 6, rules 1 and 2):
       1. Unclaimed work. An agent commit, or a review, after the last hand-back or release (rule 6 or rule 9), with no `Claimed:`, `Resumed:`, or `Taken over:` comment of that model ID between that hand-back or release and the commit.
       2. Two workers. Two `Claimed:` or `Resumed:` comments in the same claim window, and no `Backed off` comment. A claim window runs from a claim comment to the next `Released:` comment, hand-back, review request, or close. A `Resumed:` of the same model family is not a hit when it comes 2 hours or more after the last activity of the claim (`work-pickup.md` section 2). A `Taken over:` comment is not a hit when the claim was stale (rule 2).
       3. Two sessions. Consecutive agent commits with different `Claude-Session:` trailers, less than 2 hours apart, and no hand-back between them. A `Released:`, `Resumed:`, `Claimed:`, or `Taken over:` comment between the two commits counts as a hand-back. Skip a commit that has no `Claude-Session:` trailer, for example a merge commit. Only Claude commits carry this trailer, and not each Claude commit has it [VERIFY: looked at `AGENTS.md`, the git hook, and commits in `main`]. So this signal works for Claude only.
       4. Duplicate work. Two commits that answer the same review finding, or two review comments for the same round.

       Limits: this check reads merged pull requests only. An open item with a race is not in scope. Write each hit in the "Merge audit log" comment (step 5). Open an `audit:finding` issue (step 4) only when the same kind of hit appears twice in 7 days. Read the "Merge audit log" comments of the last 7 days to find earlier hits.
   Also read each issue with a title that starts `Release:` and that somebody closed since the last run. It links two deployment audits by the families that `AGENTS.md` section 5, "Deployment audit", needs. Both give NO FINDINGS on the installed commit. A critical release has the skipper's approval. Do this also when there are no new merges.
4. For each failed check, open one issue: label `audit:finding` and `source:agent`, column Inbox. Title: "Audit: #N <the rule>". Body: the evidence, with links, and what a fix needs. Do not fix it.
5. Write one comment on "Merge audit log": the date, the range of pull requests, the number checked, the findings with links, one line for each merged pull request that changed `src/` without the skipper's LGTM (link and what changed), and the last pull request number audited.
6. On the first run of each month, also count the last month's work. For each agent and each model (from the `Model:` trailers and the review comments), count the merged pull requests, the commits, and the reviews. Open one issue for the skipper with the labels `needs:skipper` and `source:agent`, titled "Monthly work report: <month>". Put the table in it, and a short summary of how the work was spread across agents and models. End with: "Please review your credit balances and give feedback on the routing in this issue." Put the issue in the column "Needs skipper". Do not close it: the skipper closes it (`AGENTS.md` section 6, rule 4). Link the issue in "Merge audit log". The Coordinator reads the skipper's answer and proposes routing changes.
7. Mark each claim that you did not confirm with [VERIFY], and say where you looked. A review claim (role and model) is not verifiable. Report a missing claim, not a doubt about a claim that is present.
