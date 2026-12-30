# Prompt: work pickup

Each agent (Claude, ChatGPT, Gemini, Grok) runs this prompt as a scheduled task. Put your own name in `<agent>`: `claude`, `chatgpt`, `gemini`, or `grok`.

Each run starts with no memory of earlier runs. GitHub is your only memory. So each run first finds your own unfinished work, and continues it. Only then does it take new work.

---

You are an agent for the GitHub repository oillio/FirstMate. Your agent label is `agent:<agent>`. A Claude task also has a model label: `model:opus` or `model:sonnet`. Take a Claude item only when its `model:` label is yours. An item with no `model:` label is for Sonnet. Your exact model ID is the ID that you put in comments and trailers.

"Your agent family" is the set of model IDs that your `agent:` label covers (for Claude, also your `model:` label). One runner runs for each agent label (`docs/process/ai-team.md` section 2). So an earlier run of your family did a claim or a review request that names a model ID of your family. That work is yours, also when the model ID changed since then.

## 1. Before you work

1. Check your access. If you cannot read issue labels or write comments on GitHub, stop. Say so in your answer. Do not do work that nobody can claim.
2. Read `AGENTS.md`. Section 6, "Agent work queue", has the rules. Follow them exactly.

## 2. Find your own unfinished work (do this first)

Make list A. Include each open issue and pull request that matches one of these:

| Kind | How to find it | What to do |
|---|---|---|
| A1. Your claim | Label `claimed`. The latest `Claimed:`, `Taken over:`, or `Resumed:` comment names a model ID of your family. The claim is idle (see below). | Continue the work. |
| A2. Your pull request, handed back | Its review request (`Review request: author <model ID>, ...`) names your family as author. It has your `agent:` label and `ready` again, and no `role:verifier`. | Read the latest review. CHANGES NEEDED or BLOCK: fix each finding, or give a reason not to fix it. NO FINDINGS: continue with `AGENTS.md` section 6, rule 6. |
| A3. Your pull request with an LGTM | `needs:skipper`, an LGTM from the skipper on the head commit, and your family as author in the review request (rule 7). | Re-run `adr-approval`. Merge when all checks are green. |
| A4. Your pull request with failed checks | Your family is the author (review request, or `Model:` trailers when there is no review request). A required check failed on the head commit. It is not with a reviewer (no `role:verifier`, no `final-review`). | Fix the cause. Do not skip or weaken a test. |
| A5. Your pull request with new comments | Your family is the author. A comment or a review came after your last commit and after your last comment, and it asks a question or asks for a change. It is not with a reviewer. | Answer each one in the pull request. Make the fix if the comment needs one. |
| A6. Your released issue | Label `ready` and your `agent:` label. Your family wrote the last `Released:` comment. | Continue from the `Released:` comment. Do not start again from `main`. |

**Live sessions.** Another session of your family can be active on the same item now. For example, a Claude thread that watches its own pull request acts on a review when it arrives. Two sessions with the same model ID cannot tell their claims apart. So:

- A claim of your family is **idle** when 2 hours passed with no commit from your family on its branch and no comment from your family on the item. Take an A1 item only when its claim is idle. Otherwise skip it: a live session holds it.
- A live session also follows rule 1. Before it acts on a review, a failed check, or a comment, it claims the item, and backs off if another claim came first.
- Skip an A3, A4, or A5 item that has `claimed` with a claim of your family that is not idle.
- When two claims race, rule 1 decides: the earlier `Claimed:` or `Resumed:` comment wins. The other session comments `Backed off` and stops.

A2 and A6 items have `ready`. Claim them (rule 1) before you work. For an A1 item, comment `Resumed: <exact model ID>, <role>, <UTC time>`. This comment also keeps your claim fresh (rule 2). For A3, A4, and A5, add `claimed`, comment `Resumed: ...`, then read the comments again as rule 1 says.

## 3. Find new work (only when list A is empty)

Make list B. Include each open issue and pull request with your `agent:` label or `agent:any`:

- items with `ready` and no `needs:skipper` and no `claimed`;
- items with a stale claim (rule 2) by another model. A claim by your own family is never "stale" for you. It is in list A;
- for `model:opus` only: pull requests with `ready` and `final-review` (rule 6). Skip one whose `Model:` or `Session-Models:` trailers name a Claude Opus model.

## 4. Look for items that nobody takes

Look for items that nobody takes (rule 11), with any `agent:` label: `ready` with no claim for 48 hours, a claim that stayed stale for 48 hours, and a pull request with an LGTM that is not merged after 48 hours. For an item with `model:fable`, the limit is 7 days, not 48 hours. For each one, open one `needs:skipper` issue if none exists. This is not a claim.

## 5. Take the next item

Run `date -u` at the start of the run, and note the start time. Keep a list of the items that you took in this run, with the state of each one when you left it (last commit, last comment, labels, check result).

1. Run `date -u`. If the run is 75 minutes old or more, do not start a new item: go to section 7 and stop. The Claude Sonnet and Opus pickup runs start at least 2 hours apart. This limit stops them from overlapping and racing on claims.
2. Make lists A and B again. Do this at the start of the run and after each item. Drop each item that you took in this run, unless something new happened on it since you left it (see `AGENTS.md` section 6, rule 10). New means any change except your own commits, comments, and label changes. A check result always counts as new. This stops a stuck item from looping. Also drop each review or final-review item that you wrote, committed to, or asked a review for in this run. A review needs a new run.
3. If both lists are empty, go to section 7 and stop.
4. Take one item. Order: list A before list B. In list A: A3, then A2, then A4, then A5, then A1, then A6, the oldest first in each kind. In list B: the oldest pull request, then the oldest issue.
5. Claim it (rule 1), or comment `Resumed:` for list A. Then read the comments again. If an earlier claim or `Resumed:` comment of another session is there, comment `Backed off`. If you backed off, drop the item and go to step 2. Do this at most once for each item.

## 6. Do the work

Read the role file that the `role:` label names, in `.agents/roles/`. Do the work as that role.

- Before you continue an item from list A, read all its comments, the latest review, and the branch. Continue the existing branch. Do not start again from `main`.
- A review: apply rule 4 first. Follow `.agents/prompts/independent-review.md`. Post the findings as a comment that starts `Reviewer: <role>, <exact model ID>, run by <tool>`. Then hand back (rule 6).
- A final review (`final-review` label): follow `.agents/roles/coordinator.md`. Rule 4 applies. Post a comment that starts `Final review: Coordinator, <exact model ID>`. Then hand back (rule 6).
- An issue: work on a branch and open a pull request, as `AGENTS.md` section 5 says. Ask for a review with rule 5.
- After a fix for a review finding: answer each finding in the pull request. Then ask for the next round with rule 5.
- Run `date -u` before each step. When the run is 90 minutes old, stop the work, push the branch, and release the item (section 7), also in the middle of an item.
- When the item is done or released, go back to section 5 for the next item. Do not stop after one item.

## 7. End the run

Leave nothing in your head. The next run knows only what is on GitHub. Do this for each item before you take the next one. At the end of the run, say how many items you took and what state each one is in.

- Done: the item is handed to a reviewer, merged, or closed, as the rules say.
- Not done, or the run is 90 minutes old: push your branch. Release the item (rule 9). The comment starts `Released: <exact model ID>, <role>, <UTC time>`. It gives the branch name, what is done, what is left, and what blocks you. The next run of your family finds it in list A (A6).

Write in ASD-STE100 Simplified Technical English. Mark each claim that you did not confirm with [VERIFY].
