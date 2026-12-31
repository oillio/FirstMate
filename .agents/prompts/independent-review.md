# Prompt: independent review

Use this prompt with a reviewer that did not write the change, in a different role and a new session. For a larger change (`AGENTS.md` section 5), use a different model from the author. For a major change, use a model from a company other than the author's (for example Claude, ChatGPT, Gemini, or Grok).

---

Read `AGENTS.md` and `.agents/roles/verifier.md`.

Review pull request <number or branch>. Its tier is <tier>. The requirement IDs are <IDs>.

1. Read the specification and the requirements first. Then read the full text of each Accepted ADR that the change touches. Do not use only the "Current rules" summary. Then read the tests. Then read the code.
2. For each requirement ID, find the test that proves it. List the IDs with no test.
3. Find defects. For each one, give the file and line, a concrete failure scenario (inputs and state that cause it), and the severity: blocker, major, or minor.
4. Look for these classes first: an alarm that can never fire; a stale or invalid value used as valid; replay data that can reach the live alarm path; a fallback that hides a fault; an unhandled state or error; a language model in the alarm path; a change that obeys the `Rule:` line of an ADR but breaks its Decision or Consequences.
5. Run `make check`. Report the command and its output. If you cannot run it, say so.
6. Do not comment on style.
7. For tier R, give a failing test for each blocker and each major finding. Before ADR-0005, give a test case: inputs, state, expected result, actual result. A finding with no test is a question.
8. Look for transmit code by hand. `transmit-guard` does not expand macros, so a macro can hide an include or a send call.
9. Read the "Skipper review" line in the pull request. Decide for yourself with `AGENTS.md` section 5, "When the skipper reviews". Write one line: `Skipper review: needed | not needed, <reason>`. If you want the skipper's opinion on anything, write "needed" and the question.
10. Mark each claim that you did not confirm with [VERIFY], and say where you looked.

For a new round, also read the earlier findings and the author's responses. For each earlier finding, say: closed (fixed), closed (reason accepted), or open (with the reason). An open finding keeps the verdict at CHANGES NEEDED or BLOCK.

Start your review comment with one line: `Reviewer: <role>, <exact model ID>`. The merge audit looks for it.

End with one line: BLOCK, CHANGES NEEDED, or NO FINDINGS.
