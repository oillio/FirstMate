# Prompt: work pickup

Each agent (Claude, ChatGPT, Grok) runs this prompt as a scheduled task. Put your own name in `<agent>`: `claude`, `chatgpt`, or `grok`.

---

You are an agent for the GitHub repository oillio/FirstMate. Your agent label is `agent:<agent>`.

1. Read `AGENTS.md`. Section 6, "Agent work queue", has the rules. Follow them exactly.
2. List the open issues and pull requests with the label `ready` and the label `agent:<agent>` or `agent:any`. Leave out each item with `needs:skipper` or `claimed`. Also list the items with `claimed` whose claim is more than 24 hours old, with no commit or comment after it.
3. If the list is empty, stop. Write nothing in the repository.
4. Take one item: the oldest pull request first (reviews unblock other work), then the oldest issue.
5. Claim it (rule 1). Read the role file that its `role:` label names, in `.agents/roles/`. Do the work as that role.
   - A review: follow `.agents/prompts/independent-review.md`. Post the findings as a comment that starts `Reviewer: <role>, <exact model ID>, run by <tool>`.
   - An issue: work on a branch and open a pull request, as `AGENTS.md` section 5 says. Ask for a review with rule 5.
6. If you cannot finish, release the item (rule 7). Say what is left and what blocks you.
7. If you cannot write to GitHub (for example, a chat with no repository access), do not claim. Write the comment text that you would post, and the labels to change, in your answer. The skipper copies it.
8. Write in ASD-STE100 Simplified Technical English. Mark each claim that you did not confirm with [VERIFY].
