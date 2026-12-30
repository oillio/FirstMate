# First Mate — Roadmap

Status: DRAFT 0.2 (15 Dec 2026). The skipper must ratify this roadmap. This draft does not choose the first project. Section 5 gives the paths. The skipper chooses one.

The requirements are in [requirements/requirements.md](requirements/requirements.md). Decisions are in [decisions/](decisions/). The study of first projects is in [research/first-project-options.md](research/first-project-options.md).

## Changes from DRAFT 0.1

- The pre-boarding plan (0.1, section 2) is finished or closed. Section 3 gives the result. The old week-by-week table is in git history.
- ADR-0005 (languages) is Accepted without the language spike. The spike slice becomes the first Rust CORE build (section 4).
- The roadmap no longer fixes anchor watch (AW) as the first subsystem. The skipper has at least two anchor watches aboard. Section 5 gives four paths from the options study.
- New decisions block later phases: the CORE host (ADR-0014), the user interface (ADR-0015), and the network management messages (ADR-0016). All three are Proposed. Section 6 lists them with the phase that each blocks.

---

## 1. Principles for the plan

- Build and test CORE before any subsystem that depends on it (requirements, section 1). Every path in section 5 keeps this rule.
- Sea time and verification are the bottleneck, not code. Every hour aboard without a bus recording is lost test data.
- The first consumer of CORE shapes CORE. Choose it on purpose (options study, observation 2).
- Each big decision is an ADR. An ADR stays "Proposed" until the skipper accepts it.
- Hard rules go in CI. CI applies to every agent and every person. A prompt line does not.
- Do not claim that CORE is validated until the full alarm bus passes AC-CORE-1 to AC-CORE-7 (options study, observation 4).
- Keep the alarms that are aboard. First Mate adds to them. It does not replace them until its trust criteria pass.

---

## 2. Phases that every path shares

| Phase | Scope | Exit criteria |
|---|---|---|
| 0. Pre-boarding | DRAFT 0.1, section 2 | Section 3 of this document |
| 1. Capture and learn | The recorder runs all the time. Answer Q-01 to Q-14. Bus captures (Q-08). | 30 days of recordings. Equipment questions answered. |
| 2. CORE data plane | Ingest, provenance, source priority, plausibility, staleness, replay with interlock | AC-CORE-4. Fault injection on replayed data. |

Phase 1 starts when the skipper installs the recorder aboard, after the other network components. There is no bench test (decision of 13 Dec 2026).

Phase 2 is tier R. Its major design changes need the skipper's LGTM, and so does the step into production (`AGENTS.md` section 5).

---

## 3. Result of the pre-boarding plan

| Goal in 0.1 | Result |
|---|---|
| The repository is the single source of truth | Done. ADR-0003 Accepted. |
| Any agent can start from `AGENTS.md` | Done. ADR-0004 Accepted. Agent work queue with labels. |
| CI runs on each pull request and blocks a merge on failure | Done. `checks.yml` and `adr-approval.yml`. |
| Decisions that block phase 1 are accepted | Mostly. ADR-0005 to ADR-0008 Accepted. ADR-0009 (licence) is still Proposed. |
| Recorder hardware aboard, bench-tested, with a runbook | Changed. Runbook done (`tools/bus-recorder/RUNBOOK.md`). No bench test: the skipper tests it aboard. Hardware status [ABOARD]. |
| Day-one checklist | Draft (`docs/aboard/day-one-checklist.md`). |
| CORE Agent Specification | Not started. |
| Replay-harness design | Not started. |
| Seeded-defect test stubs | Catalogue only (`eval/seeded-defects/README.md`). No stubs. |
| Language toolchains in CI | Not started. ADR-0005 adds them with the first code in each language. |

---

## 4. Next work that every path needs

The skipper does not need to choose a path for these items. Agents can start them now.

| Item | Output | Tier | Blocked by |
|---|---|---|---|
| CORE Agent Specification | `docs/specs/core.md` | R (document) | Nothing. It names the host and the user interface as open. |
| Replay-harness design (CORE-REC-03, CORE-REC-04) | Design note, no code | M | Nothing |
| Seeded-defect test plan (SD-01 to SD-10) | Test cases in plain language, with inputs and expected results | M | Nothing |
| Interface schema between CORE and other processes (ADR-0005, consequences) | Draft schema format options | M | Nothing. The format is [STACK]. |
| First Rust CORE build: the 0.1 spike slice | Read a public sample capture, decode one PGN, apply a staleness timeout, raise and latch an alarm, pass a seeded-defect test | R | Skipper's LGTM for the alarm part: it is the first code that can raise an alarm (`AGENTS.md` section 5). |
| Rust toolchain in CI | Build, lint (deny `unwrap`, `expect`, `panic` in the alarm path), tests, coverage | M | Comes with the first Rust code |
| Answers to OQ-CORE-2 to OQ-CORE-8 | Requirements 0.6 | — | Skipper |

The first Rust build reads recorded files only. It does not run on the boat, and it needs no host decision.

---

## 5. First consumer of CORE: paths for the skipper

The options study compares six first projects (A to F). These paths come from its section 6. They are not recommendations.

Short names:

- B: bus and sensor health report. No alarm.
- C: energy and charging watch against the baseline. Report first, warnings later.
- D: maintenance tracker with engine hours.
- E: systems alarm watch. This is phase 3 (the full alarm bus) with real rules: bilge, shore power, battery, engine alarm inputs.
- F: logbook and passage record (phase 4).
- A: anchor watch (AW).

### Path 1: Use first

| Order | Phase | Exit criteria |
|---|---|---|
| 1 | Phase 2 with B (health report) | Daily report from real dock data. AC-CORE-4. |
| 2 | C as a report | Daily energy report against the baseline for 30 days |
| 3 | D (maintenance tracker) | One full service cycle in the log |
| 4 | Phase 3 (alarm bus), then E rules | AC-CORE-1 to AC-CORE-6 |
| 5 | Phase 4 (logbook), then AW or HL part 1 | Per the trust criteria |

- Strength: value to the skipper early, from dock data.
- Weakness: the full alarm bus comes late. The process is not tested on tier R alarm code for months.

### Path 2: Validate first

| Order | Phase | Exit criteria |
|---|---|---|
| 1 | Phase 2 with B | AC-CORE-4 |
| 2 | Phase 3 as E (alarm bus with systems rules), in shadow mode | AC-CORE-1 to AC-CORE-6. Staged tests at the dock (bilge float, shore power plug). |
| 3 | C with warnings on the alarm bus | 30 days with no missed staged event |
| 4 | Phase 4 (logbook), then AW or HL part 1 | Per the trust criteria |

- Strength: tests the hardest CORE part early, with safe staged tests at the dock.
- Weakness: tier R work first. Sounder 2 and the hardware watchdog are on the critical path. ADR-0014 must be decided early.

### Path 3: Mixed

| Order | Phase | Exit criteria |
|---|---|---|
| 1 | Phase 2 with B | AC-CORE-4 |
| 2 | C as a report | 30 days of reports |
| 3 | Phase 3 as E, in shadow mode | AC-CORE-1 to AC-CORE-6 |
| 4 | C with warnings | 30 days with no missed staged event |
| 5 | Phase 4, then AW or HL part 1 | Per the trust criteria |

- Strength: value early, then the full alarm bus with dock tests.
- Weakness: longer before any First Mate alarm exists.

### Path 4: Roadmap 0.1 as it was

| Order | Phase | Exit criteria |
|---|---|---|
| 1 | Phase 2 | AC-CORE-4 |
| 2 | Phase 3 (alarm bus) | AC-CORE-1 to AC-CORE-6 |
| 3 | Phase 4 (logbook) | AC-CORE-8 to AC-CORE-13 |
| 4 | Phase 5: AW | AW trust criteria (requirements 5.1) |

- Strength: no change to the plan.
- Weakness: AW eval data comes last (anchored nights). The skipper already has two anchor watches.

### Comparison of the paths

Ratings are the author's judgement, from the options study. Nobody measured them.

| Criterion | Path 1 | Path 2 | Path 3 | Path 4 |
|---|---|---|---|---|
| First value to the skipper | Early (report) | Medium (alarms in shadow) | Early (report) | Late |
| Full alarm bus tested | Late | Early | Medium | Medium |
| First real eval data | Day 1 at the dock | Day 1 at the dock | Day 1 at the dock | First anchored nights |
| Hardware on the critical path early | No | Yes (sounder 2, watchdog, host) | Later | Medium |
| Decisions needed first | ADR-0015 for the report screens | ADR-0014, ADR-0015, OQ-CORE-2, OQ-CORE-4 | ADR-0015, then ADR-0014 | ADR-0014, ADR-0015 |
| Where AW goes | After phase 4 | After phase 4 | After phase 4 | Phase 5 |

### Where AW goes in every path

AW does not disappear. The one AW function with no equivalent aboard is the watch for other vessels that drag toward you (options study, observation 6). It needs the AIS target model from hazard lookout (HL) part 1. So in paths 1 to 3, the AW work can join HL part 1.

---

## 6. Decisions and the phases they block

| Decision | Status | Blocks | Latest point to decide |
|---|---|---|---|
| ADR-0009: licence | Proposed | Publishing code that others receive | Before the first code in `src/` |
| ADR-0014: CORE host | Proposed | CORE running aboard. Wiring of sounder 2 and the watchdog. | Before phase 3 hardware is ordered. Path 2: now. |
| ADR-0015: user interface | Proposed | Any screen. The status page for B or C. | Before the first screen |
| ADR-0016: network management messages (OQ-CORE-1) | Proposed | Any transmission on the bus | Before phase 3 transmits alert messages |
| OQ-CORE-2: definition of "safety alarm" | Open | Phase 3 latch and escalation | Before phase 3 |
| OQ-CORE-4: starting values (watchdog, self-test, silence, age) | Open | Phase 2 staleness, phase 3 | Before phase 2 code |
| OQ-CORE-7: last escalation device with no internet | Open | Phase 3 escalation. Also ADR-0015. | Before phase 3 |
| First-consumer path (section 5) | Open | Order of phases after phase 2 | Before phase 2 ends |

---

## 7. Phases after the first consumer

These phases come after the path in section 5. The order is a draft.

| Phase | Scope | Exit criteria |
|---|---|---|
| HL part 1 | AIS, depth, geofence. Other-vessel drag watch. No radar, no chart look-ahead. | Compare with Axiom alarms |
| MT and FR-CHART | Assets, tasks, chart portfolio (if not in the path) | One season |
| Agent layer | Explain and triage over CORE output. Eval harness. | Eval floors pass. Shadow mode for one season. |
| RN, ST | Advisory | Per Agent Specification |
| Later | HL chart look-ahead, radar, cloud tier, docking assistant (DK) | Each needs its own decision |

AC-CORE-7 (30 nights with the alarm bus armed) runs in parallel with the phases after phase 3. At the dock, those nights can start earlier than anchored nights.

Durations are estimates. The Fable estimate (requirements section 7) is 26 to 40 weeks to code-complete, at 10 to 15 hours a week [VERIFY]. Trust at sea takes one to two seasons.

---

## 8. Questions for the skipper

1. Is the first project mainly for use, or mainly to validate the process and CORE? This selects path 1 or path 2. Path 3 is the middle.
2. Which existing alarm aboard do you trust least? It is a good first rule for E.
3. Do you still plan to buy Zora? It changes the overlap for AW, D, and F.
4. Do you want First Mate to read the Victron system directly, or only what reaches the NMEA 2000 bus? This is a [STACK] question for C.
5. Is the other-vessel drag watch a real need in the anchorages that you plan to use?
6. Do agents start the section 4 items now, before you choose a path?

---

## 9. Risks to this plan

- **Hardware lead time.** Sounder 2, the watchdog, and the CORE host are on the critical path for path 2. If they arrive late, path 2 waits. Paths 1 and 3 can continue with reports.
- **Trust displacement.** A First Mate report or alarm can make the crew trust the existing alarms less, or trust First Mate too early. Keep the existing alarms on. Use shadow mode.
- **Decision load.** Four Proposed ADRs and seven open questions are a lot for one person. Section 6 gives the latest point for each. Decide the two-way doors fast.
- **Internet aboard.** All the agents need internet. Plan agent work for times with a good connection.
- **Scope creep.** Each new idea goes in an issue, not in the current phase.
- **Solo review.** The skipper is the only human gate. Rust in the alarm path makes this gate harder (ADR-0005, consequences). Use the deployment audit by two agent families before production (`AGENTS.md` section 5). This reduces the risk. It does not remove it.
