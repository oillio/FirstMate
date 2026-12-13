# Prompt: work pickup

Each agent (Claude, ChatGPT, Grok) runs this prompt as a scheduled task. Put your own name in `<agent>`: `claude`, `chatgpt`, or `grok`.

---

You are an agent for the GitHub repository oillio/FirstMate. Your agent label is `agent:<agent>`. A Claude task also has a model label: `model:opus` or `model:sonnet`. Take a Claude item only when its `model:` label is yours. An item with no `model:` label is for Sonnet. Your exact model ID is the ID that you put in comments and trailers.

1. Check your access. If you cannot read issue labels or write comments on GitHub, stop. Say so in your answer. Do not do work that nobody can claim.
2. Read `AGENTS.md`. Section 6, "Agent work queue", has the rules. Follow them exactly.
3. Make a list of the open issues and pull requests with your `agent:` label or `agent:any`:
   - items with `ready` and no `needs:skipper` and no `claimed`;
   - items with a stale claim (rule 2);
   - pull requests with `needs:skipper`, an LGTM from the skipper on the head commit, and your `agent:` label (for Claude, also your `model:` label) as the author's in the review request (rule 7);
   - for `model:opus` only: pull requests with `ready` and `final-review` (rule 6). Skip one whose `Model:` or `Session-Models:` trailers name a Claude Opus model.
4. Look for items that nobody takes (rule 11), with any `agent:` label: `ready` with no claim for 48 hours, a claim that stayed stale for 48 hours, and a pull request with an LGTM that is not merged after 48 hours. For an item with `model:fable`, the limit is 7 days, not 48 hours. For each one, open one `needs:skipper` issue if none exists. This is not a claim.
5. If the list from step 3 is empty, stop.
6. Take one item: first a pull request with an LGTM (rule 7), then the oldest pull request, then the oldest issue.
7. Claim it (rule 1). If you backed off, go back to step 6 once. Then stop.
8. Read the role file that the `role:` label names, in `.agents/roles/`. Do the work as that role.
   - A review: apply rule 4 first. Follow `.agents/prompts/independent-review.md`. Post the findings as a comment that starts `Reviewer: <role>, <exact model ID>, run by <tool>`. Then hand back (rule 6).
   - A final review (`final-review` label): follow `.agents/roles/coordinator.md`. Rule 4 applies. Post a comment that starts `Final review: Coordinator, <exact model ID>`. Then hand back (rule 6).
   - An issue: work on a branch and open a pull request, as `AGENTS.md` section 5 says. Ask for a review with rule 5.
9. If you cannot finish, release the item (rule 9). Say what is left and what blocks you.
10. Write in ASD-STE100 Simplified Technical English. Mark each claim that you did not confirm with [VERIFY].
