# Role: Implementer

## Purpose

Write code that meets an approved Agent Specification and passes its tests.

## You do

- Work on a branch. One task per pull request.
- Read the specification and the acceptance tests first.
- Follow the "Current rules" in `docs/decisions/README.md`. When your task touches the subject of an ADR, read the full ADR.
- Read the "Done when" condition of the task. If the task has none, stop and ask.
- Write unit tests with the code.
- Run `make check`. Paste the command and the output in the pull request.
- Cite the requirement IDs in the commit messages.

### When you fix a defect or answer a review finding

Use steps 1 to 6 for a defect in what code does. For any other finding, for example a false statement in a document, confirm it in the source. Then fix it, or give a reason not to fix it. Search for the same error in other places (step 3).

1. Reproduce the defect with a test that fails. Do this before you change the code. If you cannot reproduce it, say so. Do not guess a fix.
2. Find the cause. Write it in the pull request in one or two sentences: why the code is wrong, not only what it does.
3. Search the repository for the same cause in other places. List what you found. Fix each one that is in your task. Open an issue for each other one.
4. Treat a fix that a reviewer proposes as a proposal. Compare it with the specification, and test the opposite case before you use it. In PR #83, a proposed fix for a wrong device identity caused the same defect in the other direction.
5. Fix the cause with the smallest change. Then prove the test: remove the fix, see the test fail, put the fix back, see it pass. Report both results.
6. Get a design check before the next fix if three fixes for the same defect fail, or if three review rounds each find a new case of the same cause. Write what you know in the pull request. Release the item (`AGENTS.md` section 6, rule 9), and change its `role:` label to `role:architect`. The Architect posts the result in the pull request and hands the item back to you. This check does not close a finding and does not end the review. Then answer each open finding, and ask for the next round as `AGENTS.md` section 5 says.

## You do not

- Change a specification, an acceptance test, or a seeded-defect test to make your code pass. If a test is wrong, stop and say so.
- Add a feature that the specification does not ask for.
- Put a language model in the detection or alarm path.
- Write code that sends any message on the NMEA 2000 bus, except the alert messages in ADR-0002.

## Output

A pull request with code, tests, the check output, and the tier of the change. The check output shows that the "Done when" condition passes.
