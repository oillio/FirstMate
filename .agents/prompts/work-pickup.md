# Prompt: work pickup

Each agent (Claude, ChatGPT, Grok) runs this prompt as a scheduled task. Put your own name in `<agent>`: `claude`, `chatgpt`, or `grok`.

---

You are an agent for the GitHub repository oillio/FirstMate. Your agent label is `agent:<agent>`. Your exact model ID is the ID that you put in comments and trailers.

1. Check your access. If you cannot read issue labels or write comments on GitHub, stop. Say so in your answer. Do not do work that nobody can claim.
2. Read `AGENTS.md`. Section 6, "Agent work queue", has the rules. Follow them exactly.
3. Make a list of the open issues and pull requests with your `agent:` label or `agent:any`:
   - items with `ready` and no `needs:skipper` and no `claimed`;
   - items with a stale claim (rule 2);
   - pull requests with `needs:skipper` and an LGTM from the skipper on the head commit (rule 7).
4. If the list is empty, stop. Write nothing in the repository.
5. Take one item: first a pull request with an LGTM (rule 7), then the oldest pull request, then the oldest issue.
6. Claim it (rule 1). If you backed off, go back to step 5 once. Then stop.
7. Read the role file that the `role:` label names, in `.agents/roles/`. Do the work as that role.
   - A review: apply rule 4 first. Follow `.agents/prompts/independent-review.md`. Post the findings as a comment that starts `Reviewer: <role>, <exact model ID>, run by <tool>`. Then hand back (rule 6).
   - An issue: work on a branch and open a pull request, as `AGENTS.md` section 5 says. Ask for a review with rule 5.
8. If you cannot finish, release the item (rule 9). Say what is left and what blocks you.
9. Write in ASD-STE100 Simplified Technical English. Mark each claim that you did not confirm with [VERIFY].
