# Deployment and incident plan

Status: DRAFT

This is a plan for the skipper to approve (issue #150). It is not the final procedures, and it is not code. Nothing in it binds an agent until the skipper approves it. The rules in `AGENTS.md` section 5, "Deployment audit", bind now. This plan does not copy them. It adds the steps around them.

## 0. Inputs and words

The inputs are the comments of issue #150, dated 30 Dec 2026. The skipper's two comments win over all others. Then comes the answer to the Grok review (15:26 UTC). Then comes the "Settled" record (15:14 UTC).

| Word | Meaning in this plan |
|---|---|
| install | Put a new version of software, or of release configuration, on a computer aboard |
| rollback | Go back to the version before the install |
| release configuration | Configuration files that ship with a version |
| crew setting | A value that a person changes aboard, for example an anchor alarm radius. It is not a release. |
| critical | As `AGENTS.md` section 5 defines it. No component is critical now. |
| active alarm | An alarm whose condition is still present, also after an acknowledgement |

The safety of the boat rests on the crew and the skipper. The crew decides how much to trust First Mate, and has its own backup for each function.

## 1. What must pass before a release goes to the boat (question 1)

| Step | All releases that need an audit | Critical component, in addition |
|---|---|---|
| Tests | `make check` and all tests of the component pass on the exact commit | Replay regression and seeded defects (`docs/specs/core.md` section 8) |
| Review | The deployment audit of `AGENTS.md` section 5, by two agent families | Neither family is the author's |
| Third-party code | Versions are pinned. A scan finds no open known security defect. | The same |
| External software | Two families read the release notes. A possible problem gets research first. | The same |
| Procedures | Install, rollback, and crew test procedures are in the release issue | The crew does the test procedure after the install |
| Rollback test | Somebody did the rollback on the boat computer, or on a copy of it | The rollback works with no internet |
| Approval | `AGENTS.md` section 5, "Deployment audit", step 7 | The skipper, for each release |

A release that changes a data format must say if the previous version can read the new data. If it cannot, the release issue says "no simple rollback", and the install always needs approval.

A third agent family needs a runner before the first component becomes critical. Only Claude and Grok have a runner now [VERIFY] (pull request #161 adds a third one).

## 2. When an install is permitted (question 2)

Use the first row that applies. A critical component, and the operating system below it, also need the skipper's approval for each install, in each row. This table is for an install only. Section 4 gives the rules for a rollback.

| Situation | Install |
|---|---|
| An alarm is active | No |
| Underway | Ask the crew |
| The agent does not know the vessel state | Ask the crew |
| A critical component exists, First Mate can detect the crew, and no crew is aboard or the crew is asleep | Express approval only |
| A plan to go underway in the next 12 hours is known | Ask, when this is feasible |
| At anchor, on a mooring, or in a marina, and no row above applies | Permitted with no approval |

First Mate does not give the vessel state yet. Until it does, the agent learns the state from the crew, or from a record that the crew wrote and that is still true. Do not guess the state. An agent does not have to know the plan before it installs. It asks only when a plan is known.

At anchor with an armed alarm rule and no active alarm, these rows apply. When the rule belongs to a critical component, the install needs approval.

**An install of a critical component, or of the operating system below it,** also needs all of these:

1. A named person who is awake.
2. That person keeps the watch by means that do not depend on First Mate.
3. That person knows that sounder 2 can sound during the install. Do not silence sounder 2 before the install.
4. The install request gives the expected time, and the step to take if the computer does not come back.

An install of another component on the same computer does not need them. The skipper accepts the risk that such an install stops a critical component (issue #150, 30 Dec, point 5).

The computer that will run CORE is not chosen [STACK] (ADR-0014, Proposed).

## 3. How the crew knows that the alarms work after an install (question 3)

A replay process does not open the sounder (`docs/specs/core.md`, B7). So a replay test cannot show that the boat can wake the crew.

| After | Check | Requirement |
|---|---|---|
| Each install on the computer that runs CORE or another component with an alarm, also when it is not critical | "Can the boat wake me?" shows each alarm path as good | CORE-AB-06 |
| The same | First Mate runs in live mode. No replay banner shows. | CORE-REC-04, CORE-REC-05 |
| The same | Each sounder passes its self-test, and a person hears it | CORE-AB-07 |
| The same | Stop CORE on purpose. Sounder 2 sounds within the watchdog time. Start CORE again. | CORE-AB-05 |
| The same | The installed version is the audited commit | `AGENTS.md`, "Deployment audit", step 8 |
| The same | The system clock agrees with GNSS time. Values are fresh. | CORE-DP-18 |
| The same | Alarm rules, settings, and the vessel profile are the same as before | CORE-AB-12, CORE-AB-17 |
| First install, operating system change, or alarm hardware change | Pulled-plug test | AC-CORE-2 |

An install request for such a computer gives the crew this list as a test procedure. A check of a part that does not exist yet does not apply, and the record names each check that did not run. A check that fails starts a rollback, as section 4 permits.

[VERIFY] No requirement gives a test alarm that goes from a rule to each sounder and display. I looked in requirements section 3 and `docs/specs/core.md`. Follow-up F4 proposes one.

**Open gap.** Boundary rule B7 does not say if a replay process sends the heartbeat to the watchdog. Rule B8 counts frames from the replay source as progress. A replay process that sends the heartbeat would keep sounder 2 silent while no live CORE runs. Follow-up F3.

## 4. Rollback (question 4)

This section is the one place for the rollback rules. An automatic rollback starts when a deterministic health check fails, or a check of section 3 or section 6 fails. Use the first row that applies.

| Situation | A crew member wants it | An agent wants it | Automatic rollback |
|---|---|---|---|
| An alarm is active, also when the install caused it | Permitted. First Mate shows the active alarms and asks for a confirmation. | Request. The crew must approve. | No. Tell the crew. |
| Underway | Permitted | Request. The crew must approve. | No. The crew must approve. |
| The vessel state is not known | Permitted | Request. The crew must approve. | No. Ask the crew. |
| At anchor, on a mooring, or in a marina | Permitted | Permitted | Permitted, within the limits below |

A language model never decides an automatic rollback.

Limits of an automatic rollback:

- One automatic rollback for each install. Then stop, and tell the crew.
- No automatic rollback for a release with "no simple rollback" (section 1). Stop, tell the crew, and give the step in the release issue. A crew member or an agent uses the same step.
- Critical component: an automatic rollback, or a rollback that an agent wants, goes with no approval only in a short check period after the install, while the crew is there [VERIFY: length]. After that, ask. A rollback restarts the alarm path.

Rules for each rollback:

- Each release has a rollback procedure that the crew can find easily (section 5).
- A critical component rolls back with no internet.
- Roll back the software and keep the data. Newer log entries and active alarms stay (CORE-LOG-02, CORE-AB-17).
- A rollback does not bring back an old crew setting or an old vessel profile. Release configuration goes back with its component.
- Restore a backup only as section 6 says.
- A first release has no previous version. Its rollback is to turn the component off.

**Conflict, open.** The skipper permits a rollback that needs internet for a component that is not critical. CORE-PL-03 says that the onboard system works fully without internet. Section 12 proposes the change. Until it merges, keep the previous version on the disk when it fits.

## 5. The update paths (question 5)

| Path | Critical | Install | Rollback |
|---|---|---|---|
| Rust CORE | Not now. The first candidate. | One signed binary at a pinned version [STACK] | The previous binary stays on the disk. One command or button. |
| Python (agents, tools) | No | Locked versions. A new environment for each release. | Change back to the previous environment. It stays on the disk. |
| Signal K server and plugins | No. Never in the alarm path (ADR-0006). | Exact versions. One-click updates are off. | The previous package set |
| Operating system | Yes, when a critical component runs on it | No automatic updates. Two system images [STACK]. | Start the other image |
| Release configuration | As its component | With its component | With its component |
| Crew settings | Not a release | At once (CORE-AB-12) | The previous value |

After each Signal K install, check that the server has no NMEA 2000 output (ADR-0006). ADR-0017 and issue #157 give the deploy check.

**Power loss in the middle of an install.** Install each version beside the previous one. Change to it as the last step, in one operation. After power comes back, read the installed version before you trust First Mate. If it is not the old version or the new version, turn the component off. [VERIFY] No requirement says that First Mate shows its installed version (follow-up F4).

**Turn off a component.** The procedures are in one place: a section "Turn off First Mate" in the paper crew binder [ABOARD: location of the binder]. It works with no internet and with the First Mate computer off. The general template goes in `docs/aboard/`. The completed copy goes in the private vessel repository.

## 6. Alarms, log, and stored data (question 6)

| When | Step |
|---|---|
| Before | Check that no alarm is active. Make a backup, and check that you can read it. Check the free disk space. Record the last log entry and the number of entries. |
| During | Sounder 2 and the watchdog stay on. If the install takes too long, sounder 2 sounds. The log records the gap. |
| After install, and after rollback | Each alarm that is active, or cleared and not acknowledged, comes back in the same state (CORE-AB-17). The log has all its earlier entries, the recorded last entry is there, and the integrity check passes [STACK]. |
| Data check fails after an install | Roll back, as section 4 permits. Keep the damaged copy. |
| Data check fails after a rollback | Stop. Keep the damaged copy, and tell the crew. Restore the backup only when the crew agrees. Keep each newer entry that can be read (CORE-LOG-02). |

The record of 30 Dec lists this recommendation as accepted. The skipper's own words do not name it. Section 13, question 1.

## 7. What a First Mate incident is (question 7)

| Class | Meaning | Examples |
|---|---|---|
| 1 | People or the boat were in danger, or could have been, and First Mate had a part in it | A missed alarm. A wrong position or depth that shows as valid. An alarm path that was dead with no sign. |
| 2 | The crew could not trust or use First Mate, with no immediate danger | A host failure. A failed install or rollback. Lost log data. False alarms that make the crew turn off a rule. A bus message that is not permitted. |
| 3 | A defect with a small effect | One false alarm with a known cause. A wrong suggestion that the crew saw. |

- A near miss has the class of what could have happened.
- Silent drift is an incident when a measured rate goes below its floor, or when the crew finds an error that no check found. It is class 1 for an alarm and class 2 for advice. The floors are not set (OQ-CORE-8).
- An alarm that follows its rule, but that the crew does not need, is not an incident. Record it as tuning data.

## 8. What the crew does first (question 8)

These steps work on paper, with First Mate off. They are drafts for the Domain Reviewer. The crew's own seamanship comes first.

First step for every case: look at the boat and at the water. Make the boat safe. Repair First Mate later.

| Case | First steps |
|---|---|
| First Mate is dead, or sounder 2 sounds | 1. Check the position, the anchor, and the traffic with other means. 2. Check that a person keeps the lookout. At anchor, start an anchor watch. 3. Write the time. 4. Then look at First Mate. |
| An alarm does not stop | 1. Treat the alarm as true until you checked its cause. 2. Acknowledge it. 3. If it continues and there is no danger, turn off the sounder as the binder says. 4. Keep a watch, because that path is now off. |
| The position looks wrong | 1. Do not use First Mate for position. 2. Do not rely on the First Mate functions that use position: the anchor watch, the grounding warnings, and AIS distances. 3. At anchor, keep an anchor watch. 4. Check with a second source that uses a different GNSS receiver. If you do not know the receiver, use depth, bearings, and radar. 5. Write both positions. |
| All screens aboard are dark | The power can be off, and the autopilot too. 1. Underway: go to the helm, check the heading and the autopilot, and look around. At anchor: check that the boat holds. 2. Assume that no First Mate alarm works. 3. Check that a person keeps the lookout. At anchor, start an anchor watch. 4. Use your own instruments. 5. Check the power. |
| You go ashore at anchor | 1. Until remote alerts exist (CORE-AB-16), nobody ashore gets an alarm. 2. Decide on that basis. |
| After an install | 1. Do the checks of sections 3 and 6. 2. If one fails, roll back, or turn the component off. |
| After a rollback | 1. Do the checks of sections 3 and 6. 2. If one fails, turn the component off, and tell the skipper. For data, do the step of section 6. |

## 9. Evidence (question 9)

First Mate keeps these with no action by the crew:

- The raw bus recording, the event log, and each alarm with its input values (CORE-REC-01, CORE-AB-14).
- The versions of all components, the settings, and each change of both.
- Health data: restarts, memory, disk, temperature, supply voltage.
- Agent inputs and outputs, with the model ID.

How the crew saves it:

1. One "Save evidence" action, on the screen and as a button or a simple command [STACK]. It protects 24 hours before to 1 hour after from deletion [VERIFY: period].
2. First Mate does the same before each rollback, and after each crash.
3. If the computer is dead, do not reinstall. Keep the disk as it is. Write the time, the position, and what you saw on paper.
4. Safety comes first. If the crew needs a restart now, the crew restarts. Lost evidence is acceptable.

## 10. From an incident to a fix (question 10), and where records go (question 11)

The person or agent who handles an incident chooses the result from its severity. More than one result is possible:

| Result | Example |
|---|---|
| No action | The cause is outside First Mate |
| Tuning data | A false alarm that followed its rule |
| Issue | A defect that needs a fix |
| Regression test | A replay case. Where real captures can live is open (issue #128). |
| Seeded defect | A new defect class for `eval/seeded-defects/` |
| Requirement change | The requirements did not cover the case |

Each class 1 incident gets a written review. It does not need blame or a fixed method. This starts with the first critical component. The skipper has not accepted this rule in his own words (section 13).

Incident records go in the private vessel repository. Large files go in the boat's private document store, with a link from the record. An anonymised bug report can go in this public repository. Before that, a second agent checks it for position, exact time, names, MMSI, and photos (hard rule 8).

## 11. The web guides

The source is the Engineering plugin of `anthropics/knowledge-work-plugins`, skills `deploy-checklist` and `incident-response`, read on 30 Dec 2026.

### deploy-checklist

| Step in the guide | Decision | Reason |
|---|---|---|
| All tests pass in CI | Keep | Section 1 |
| Code reviewed and approved | Change | Audit by two families. Approval by `AGENTS.md`. |
| No known critical bugs | Keep | The release issue gives the known risks |
| Database migrations tested | Change | Data format check, and "no simple rollback" |
| Feature flags configured | Drop | None exist |
| Rollback plan documented | Change | Documented, tested, and in the crew binder |
| On-call team notified | Change | Ask or tell the crew as section 2 says |
| Deploy to staging and verify | Change | Replay, and a copy of the boat computer |
| Run smoke tests | Change | The checks of section 3, aboard |
| Deploy to production, canary | Change | One boat, so no canary. A component runs non-critical for a period first. |
| Watch error rates for 15 minutes | Change | A short check period, then watch for a longer time. A fault can show only at sea. |
| Verify key user flows | Change | The crew test procedure |
| Confirm metrics are nominal | Change | Health checks and the data check |
| Update release notes | Keep | In the release issue |
| Notify stakeholders | Change | Tell the crew the new version and the rollback step |
| Close related tickets | Keep | Close the release issue |
| Rollback trigger: error rate | Drop | No request traffic to count |
| Rollback trigger: latency | Drop | The same. A deterministic health check replaces both. |
| Rollback trigger: a key flow fails | Keep | Section 4 |

### incident-response

| Step in the guide | Decision | Reason |
|---|---|---|
| Severity SEV1 to SEV4 | Change | Three classes, by danger to people and the boat |
| Response times | Drop | The crew acts when it sees the problem. No service promise exists. |
| Identify affected systems and users | Change | Name the component and the functions that the crew must now do itself |
| Assign roles | Drop | One or two crew |
| Internal status update | Change | A short entry in the incident record |
| Customer communication | Drop | No customers |
| War room and update cadence | Drop | Too large for this project |
| Record the mitigation steps | Keep | Section 10 |
| Keep a timeline | Keep | The log gives most of it |
| Confirm resolution | Keep | Section 3 checks |
| Blameless review | Change | Required for class 1 only (section 13) |
| Rebuild the timeline | Keep | From the log and the recording |
| Five whys | Drop | The method stays free. One chain of causes can hide a second cause. |
| Action items with owners | Change | Issues with a "Done when" condition |
| Restore the service first | Change | Make the boat safe first. Repair First Mate later. |

## 12. Triggers, proposed changes, and follow-up issues

Nothing starts before its trigger (principle 18).

| Procedure | Trigger |
|---|---|
| Release issue, deployment audit, rollback procedure | The first release that `AGENTS.md` says needs an audit |
| Turn-off section in the crew binder | The first install of First Mate software that runs aboard |
| Signal K release note review and output check | The first install of Signal K aboard |
| Backup, and a check of the last entry and the number of entries (section 6) | The first update of a component that stores data |
| Checks of section 3, data check of section 6, crew cases of section 8 | The first install of CORE aboard, also while it is not critical |
| Stricter install rows of section 2, two system images, "Save evidence", class 1 review, third family runner | The first component that becomes critical |
| Express approval when the crew is away or asleep | A critical component exists, and First Mate can detect the crew |
| Incident class and record | The first incident aboard |

The first log project gets only the light steps: a pinned version, a way to stop it, and the previous version. From the first update of a component that stores data, add a backup that you can read, and the check of the last entry and the number of entries.

Proposed changes. Each one needs its own pull request. This plan does not make them.

| Document | Proposed change |
|---|---|
| CORE-PL-03 | Add: "A rollback of a component that is not critical can need internet. A rollback of a critical component must work without internet." |
| CORE-PL-01 and `docs/specs/core.md` section 2.2 | Install: approval as `AGENTS.md` section 5 says, not the skipper for each install. Rollback: any crew member can request it, and an agent can request it. Underway, the crew approves. A deterministic health check can start a rollback that is not underway, within the limits of section 4 of this plan. |

Follow-up issues. This plan does not open them.

| ID | Issue | Trigger |
|---|---|---|
| F1 | Requirements change for CORE-PL-03, CORE-PL-01, and specification section 2.2 | Approval of this plan |
| F2 | Template "Turn off First Mate" and the crew cases of section 8 in `docs/aboard/` | First install aboard |
| F3 | Say in `docs/specs/core.md` that a replay process sends no heartbeat, with a test | Before the first CORE alarm code |
| F4 | Requirements for a test alarm and a shown installed version | First CORE specification change after approval |
| F5 | Deterministic health checks, data check, and the automatic rollback limit | First install of CORE aboard |
| F6 | "Save evidence" action | First critical component |
| F7 | A place for incident records in the private vessel repository | First install aboard |

## 13. Questions for the skipper

1. Do you accept the steps of section 6 (before, during, and after an install)? Recommendation: yes.
2. An alarm is "cleared, not acknowledged". Does it stop an install? Recommendation: no. The install request shows it, and it comes back after the install (CORE-AB-17).
3. Does each class 1 incident need a written review? The record of 30 Dec recommends it, and your own words do not name it. Recommendation: yes, from the first critical component.
4. An alarm is active after an install, and the install possibly caused it. Can an automatic rollback run? Recommendation: no. The alarm already calls the crew, and a rollback restarts the alarm path. The crew decides.
