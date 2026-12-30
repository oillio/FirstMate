# Prompt: deployment audit

Use this prompt before a release runs aboard. The rules are in `AGENTS.md` section 5, "Deployment audit". Two auditors from two agent families each do this audit in a new session.

## The release issue must give

The author fills in this list in the release issue. If an item is missing, the auditor asks for it in the audit issue, removes `claimed`, does not add `ready`, and stops. The author adds `ready` when the item is there.

- The component, its class (critical or not critical), and the full commit ID on `main`.
- The last deployed commit, or "first release".
- The paths of the component: its code, shared crates, lock files, and release configuration.
- The specification and the requirement IDs.
- The install procedure, the rollback procedure, and the test procedure for the crew.
- The evidence: test results, replay results, and the record of a rollback that somebody did on the boat computer or a copy of it.
- For external software: the installed version, the new version, and links to the release notes.
- The known risks.

Vessel configuration is private (hard rule 8). Do not put its values in the issue or in a finding. Name the file and its commit in the vessel repository.

---

Read `AGENTS.md`, `.agents/roles/auditor.md`, the release issue, and your audit issue. Do not read the audit issue of the other family before you post your findings.

1. Check out the exact commit. Run `make check`, and the tests of the component. Report each command and its output. If you cannot run one, say so.
2. Read the specification and the requirements. Then read the code. First release: read all of it. Later release: read each change since the last deployed commit, and the code that it touches. List the files that you read.
3. Look for the defect classes in `.agents/prompts/independent-review.md`, step 4. Also look for defects between parts: two changes that are each correct, but wrong together.
4. For each requirement ID, find the test that proves it. Read the test. Say if the test can pass when the code is wrong.
5. Check the configuration. Each setting has code that uses it, and a check for a wrong value.
6. Check the dependencies. Each version is pinned. List the versions that changed. Search for known security defects in them.
   For external software, do only this step: read all release notes from the installed version to the new version. Look for a changed default, a changed data format, a removed function, and a new way to transmit on the bus. If you find a possible problem, give the research that is necessary before the deployment.
7. Check the install and rollback procedures. Find what happens when power fails in the middle of a step. Check that a rollback keeps the newer log entries (CORE-LOG-02) and the active alarms (CORE-AB-17). Check that the old version can read the data that the new version wrote. Check that rollback of a critical component works with no internet.
8. Check that the crew test procedure finds a dead alarm path.
9. For each finding, give the file and line or the step, a concrete failure scenario, and the severity: blocker, major, or minor.
10. Mark each claim that you did not confirm with [VERIFY], and say where you looked.

If you cannot finish in one run, post the findings and the list of files that you finished. Then release the issue. The next run continues from that list.

After a fix, audit the changes between the commit that you audited and the new commit. For each earlier finding, say: closed (fixed), closed (reason accepted), or open.

Start your comment with one line: `Deployment audit: <exact model ID>, commit <full commit ID>`.

End with one line: BLOCK, CHANGES NEEDED, or NO FINDINGS. With NO FINDINGS, the commit ID in the first line is the only commit that you passed. Then follow `AGENTS.md` section 5, "Deployment audit", step 6: close the audit issue, or give it back to the author.
