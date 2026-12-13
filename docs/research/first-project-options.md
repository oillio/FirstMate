# First project after the recorder: options study

Status: DRAFT. Research input for the roadmap review. This study chooses nothing. The skipper decides.
Author: Architect role, claude-opus-5-5, 13 Dec 2026. Revised after the independent review in PR 59.

## 1. Question

The roadmap (section 3) builds CORE in phases 2 to 4. Then the anchor watch (AW, phase 5) is the first subsystem that uses CORE. The skipper doubts this choice:

- The boat already has at least two anchor watches.
- AW is useful mainly to validate the development process and CORE.
- Another component can give more value in the first months.

So the real question is: which subsystem is the first consumer of CORE? The first consumer shapes the CORE design, and it supplies the first real evals. CORE itself is not optional in any path.

This study compares AW with five alternatives. It uses four questions:

1. What value does it give the skipper in the first year?
2. What does equipment aboard already do? What gap stays?
3. How well does it test the development process and CORE?
4. When does it get real data for tests and evals?

The bus recorder (phase 1) is not an option here. It comes first in every path. The skipper sets it up and tests it aboard, after the installation of the other network components. There is no bench test.

## 2. Facts that drive the comparison

### 2.1 What is aboard, or planned

Source: the private vessel repository, 13 Dec 2026. This table names function and equipment make only. Many items are not confirmed aboard ([ABOARD], Q-01 to Q-07).

| Function | Equipment | Gap that stays |
|---|---|---|
| Anchor watch 1 | Raymarine Axiom, LightHouse anchor mode: swing circle, drag circle, alarm ([LightHouse 4.9 notes](https://www.raymarine.com/en-gb/learning/online-guides/lighthouse-4-9)) | Sounds at the display. Escalation not known [VERIFY]. |
| Anchor watch 2 | PredictWind DataHub with the Anchor Alert app: reads position from the bus, alerts on a phone, also away from the boat ([PredictWind help](https://help.predictwind.com/en/articles/7208392-anchor-alert-app-overview)) | Remote alerts need an internet path from the boat. iOS only [VERIFY]. |
| Anchor watch 3 (planned) | Zora server: anchor watch, automated log, maintenance journal | Purchase not confirmed [VERIFY]. Requirements section 7: Zora is not a safe primary drag alarm (no escalation, server sounder off by default). |
| Energy monitoring | Victron GX device and VRM, planned: live values, history, alarm rules by email and app push ([Victron community](https://community.victronenergy.com/t/alarms-from-batterymonitor-via-cerbo-gx-to-iphone/12605)) | GX model not confirmed [ABOARD] (Q-04). Fixed thresholds only, no comparison against a baseline for each condition [VERIFY]. Push needs internet. Users report pushes that do not arrive [VERIFY]. |
| Boat systems | A monitoring display and digital switching, with a gateway to the bus | What reaches the bus is not known [ABOARD] (Q-09). |
| Maintenance record | A spreadsheet log, and written maintenance schedules | No link to engine hours, and no reminders, as far as the vessel repository shows [VERIFY]. |
| Bus health | No tool found in the vessel repository [VERIFY] | No device inventory. No staleness or flood detection. |

Note: no anchor watch in this table watches other boats that drag toward you. That is the one AW function with no equivalent aboard (requirements 5.1).

### 2.2 The data timeline

- The first months aboard are at a dock or in a marina [VERIFY: vessel repository `STATUS.md`].
- Anchored nights start later, probably in the first cruising season [VERIFY].
- Requirements 5.1 gives candidate AW trust criteria (an estimate, not sourced): 30 or more anchored nights in 3 or more conditions, and staged drags. If the skipper adopts them, they cannot start before the first season.
- Replay of a recorded anchorage with a simulated drag can test AW logic earlier. It does not replace nights at anchor.
- Shore power, house loads, solar, bilge pumps, and network devices give data every day at the dock.
- Engine data comes only when the engines run. At the dock, these are short runs [ABOARD].
- AC-CORE-7 (30 nights with the alarm bus armed) applies to every option that arms a rule on the alarm bus. At the dock, those nights can start sooner than anchored nights.

Consequence: AW gets real eval data last. Options that use dock data get real evals months earlier.

### 2.3 The skipper's goals that apply

From the vessel repository goals and adopted procedures:

- Batteries, alternators, and solar supply all energy. There is no generator. Energy is a critical system.
- Reliability and redundancy for critical systems. Know the failure modes.
- Baseline measurements of the boat as built, as the reference for later checks.
- Written procedures with periodic checks against that baseline. Example: a DC-DC charger can hold up a start battery and hide a failed alternator. The adopted procedure finds this by hand, monthly, against the commissioning baseline.
- Maintenance schedules in the repository, and a maintenance log.

### 2.4 Tier rule for this study

CORE is tier R (`docs/process/development-process.md`). So each option that builds or changes a CORE part is tier R for that part. An option can add a tier L or M part on top. The table in section 4 gives both. Any rule that raises an alarm on the alarm bus needs the full CORE alarm bus: CORE-AB-01 to CORE-AB-16 and AC-CORE-1 to AC-CORE-7. There is no "minimal" alarm bus.

## 3. The options

### Option A: Anchor watch (AW), as the roadmap has it

Scope: requirements 5.1. Guided anchoring, two circles, a drag alarm on the CORE alarm bus, and other vessels that drag toward you.

- Value now: low. Two or three watches already cover own-boat drag. The new value is escalation, a second sounder, and the other-vessel watch. The other-vessel watch needs AIS on the other boat. Many anchored boats do not transmit AIS. Radar is deferred (requirements 5.2).
- Process and CORE test: high. It uses the data plane, vessel state, the full alarm bus, and the logbook. It tests the 3 a.m. wake-up path.
- Data: last. See 2.2.
- Risk: a fourth watch can make the crew trust the watches less. Each false alarm on one watch teaches the crew to ignore all of them.

### Option B: Bus and sensor health monitor

Scope: the CORE data plane and recorder (phases 1 and 2), plus a report on top. The report gives: a device inventory by announced identity (CORE-DP-03), the age and rate of each source (CORE-DP-10), plausibility (CORE-DP-09), flood detection (CORE-DP-14), and new, missing, and changed devices. Output: a daily report and a live status page. It raises no alarm.

- Value now: medium to high. The skipper installs new network devices at the start. This shows at once what each device sends, and what stopped. It helps with Q-03, Q-07, Q-09, Q-10, and Q-11. No equipment aboard does this [VERIFY].
- Process and CORE test: medium. It builds most of the data plane and the replay harness. It does not test the alarm bus.
- Data: from the first day of recording.
- Effort: low on top of phase 2. Phase 2 builds the data plane anyway.
- Risk: low. It reports. It does not wake anyone. Silent Drift risk (requirements 3.9): a source goes stale, and the report does not show it. Seeded defects can cover this. SD-09 is a failure of the same class.

### Option C: Energy and charging watch against the baseline

Scope: record the commissioning baseline for each condition (engine speed, load, temperature). Compare each new reading against it. Detect: alternator output that fell, a start battery that a DC-DC charger holds up, idle load that grows, cell spread that grows, and solar yield that is low for the conditions. Give a daily energy balance. The deterministic rules come from the adopted electrical procedures.

- Value now: high. On a boat with no generator, a charging fault that nobody sees is a real failure mode. The procedures already describe it. The GX device and VRM use fixed thresholds [VERIFY]. This option changes monthly manual checks into a daily automatic check.
- Process and CORE test: high for the data plane, vessel state (engine running or not), and the logbook. As a report, it does not test the alarm bus. If its rules raise warnings on the alarm bus, the full alarm bus must exist first (see 2.4).
- Data: from the first day at the dock for loads and solar. The alternator rules need engine runs [ABOARD].
- Dependency: which Victron values reach First Mate, and how. Options: the values that the GX device sends on NMEA 2000, or a local network link to the GX device [STACK] [VERIFY]. Q-04 applies.
- Effort: medium.
- Risk: the crew can trust it in place of the GX alarms. Keep the GX alarms on. First Mate adds to them. It does not replace them. Silent Drift risk: the baseline changes with season and battery age. A fixed baseline then gives false warnings. Or the crew widens the limits until a real fault passes. Make a new baseline on a schedule, and keep the old baseline (append-only).

### Option D: Maintenance tracker (MT) with engine hours

Scope: requirements 5.3. Tasks from the written maintenance schedules. Triggers by engine hours, calendar, and date. Engine hours from the bus. Service events in the append-only log. Export to the maintenance spreadsheet, or replace it.

- Value now: medium. The value is real, but a spreadsheet and the written schedules already work. Zora has a maintenance journal, if the skipper buys it.
- Process and CORE test: low to medium. It tests the append-only log and one data plane value (engine hours). Most of the work is records and screens. It tests little of the safety process.
- Data: engine hours only if the engine gateway sends them (Q-03) [ABOARD].
- Effort: medium. Records and screens take more time than they seem to.
- Risk: low. A missed reminder causes a late service, not an immediate hazard. SD-02 (notices that are created but never shown) is the known failure.

### Option E: Systems alarm watch (the CORE alarm bus, phase 3, with real rules)

Scope: roadmap phase 3, with a small set of deterministic rules as its first users. Candidates: bilge pump cycle rate, high bilge level, house battery low, shore power lost, an engine alarm input, and the alternator warning input [ABOARD: which inputs reach the bus]. Latch, escalation, two sounders, watchdog, and the "Can the boat wake me?" status (CORE-AB-01 to CORE-AB-16).

- Value now: medium to high. The existing alarms sound in one place, or need internet. None of them latches and escalates to a second sounder [VERIFY]. A crew that sleeps aboard gets a path that works with no internet.
- Process and CORE test: highest, with option A. It tests the full alarm bus, the hardware watchdog, and the pulled-plug test (AC-CORE-2). You can stage each event at the dock: lift a bilge float switch, or pull the shore power plug. Staged tests at the dock are quick and safe. Staged anchor drags are not.
- Data: from the first day at the dock.
- Effort: medium to high. It needs sounder 2 and the hardware watchdog [STACK].
- Risk: high. This is the alarm path (hard rule 9). A false alarm at night teaches the crew to silence it. A missed alarm with false confidence is worse than no system. Run it in shadow mode first, next to the existing alarms.

### Option F: Logbook and passage record (CORE phase 4, with FR-CHART)

Scope: roadmap phase 4. CORE-LOG, trips and stops, vessel state, the fix record, and part of the paper record (CORE-PRN). Optional: the chart portfolio (FR-CHART).

- Value now: medium. The first passages need a log. The flag state rule on the official log is not known (OQ-PRN-2). Zora has an automated log, if the skipper buys it.
- Process and CORE test: medium. It tests the log, vessel state, and the print path. It tests little of the alarm bus.
- Data: real trips only from the first season. Replay of recorded data can test it earlier.
- Effort: medium to high. The paper record has 30 requirements (CORE-PRN-01 to CORE-PRN-30).
- Risk: moderate. A wrong position on paper can mislead a crew in a blackout (SD-04).

## 4. Summary table

Ratings are the author's judgement. They are not measured. Effort counts only the work on top of the roadmap CORE phase that the option needs. It is a rough estimate at 10 to 15 hours a week [VERIFY]. No source supports these numbers.

| Option | Value to the skipper, year 1 | Overlap with equipment aboard | Process test | CORE parts tested | CORE phases needed first | First real data | Tier (CORE part / top part) | Effort on top (weeks) |
|---|---|---|---|---|---|---|---|---|
| A. Anchor watch | Low | High (2 or 3 watches) | High | DP, VS, AB, LOG | 2, 3, 4 | First season (replay earlier) | R / R | 8 to 12, plus a season for trust |
| B. Bus and sensor health | Medium to high | None found | Medium | DP, REC | 2 | Day 1 | R / L | 2 to 4 |
| C. Energy and charging watch | High | Partial (GX device, VRM) | High | DP, VS, LOG | 2 (3 if it raises warnings) | Day 1 | R / M | 5 to 8 |
| D. Maintenance tracker | Medium | Partial (spreadsheet, Zora) | Low to medium | LOG, DP (one value) | 2, 4 | Depends on Q-03 | R / L | 4 to 6 |
| E. Systems alarm watch | Medium to high | Partial (local alarms) | Highest, with A | DP, AB (full), watchdog | 2, 3 (E is phase 3) | Day 1 | R / R | 1 to 3 for the rules (phase 3 itself not counted) |
| F. Logbook and passage record | Medium | Partial (Zora, Axiom tracks) | Medium | LOG, VS, PRN | 2, 4 (F is phase 4) | First season (replay earlier) | R / M | 2 to 4 for FR-CHART (phase 4 itself not counted) |

Key: DP = data plane, REC = recorder and replay, VS = vessel state, AB = alarm bus, LOG = logbook, PRN = paper record.

## 5. Observations

1. If the first project must give value soon, AW is a weak choice. It gives the least new value, and its eval data comes last. If the goal is mainly to validate the process and CORE, options C and E validate them with dock data and staged tests, earlier than AW. If the other-vessel watch is a real need, AW gains value.
2. The first consumer shapes CORE. An energy or systems consumer gives CORE more sources, more value types, and fewer position rules than an anchor consumer.
3. Option B adds little work once phase 2 exists. Every other option uses the same data plane.
4. Only options A and E test the 3 a.m. wake-up path. Do not claim that CORE is validated until the full alarm bus has passed AC-CORE-1 to AC-CORE-7. Options B, C, D, and F do not do that alone.
5. Options C and E risk the crew trusting First Mate in place of the existing alarms. Keep the existing alarms on. Run First Mate in shadow mode until its trust criteria pass.
6. The AW function with no equivalent aboard is the other-vessel drag watch. It depends on AIS from other boats, and later radar. Hazard lookout (HL) part 1 builds the AIS target model. The other-vessel watch can use that model.

## 6. Candidate paths (for discussion)

These are examples to help the review. They are not recommendations and not decisions.

| Path | Order after the recorder | Strength | Weakness |
|---|---|---|---|
| 1. Use first | Phase 2 with B, then C as a report, then D | Value to the skipper early. Dock data. | The full alarm bus comes late. |
| 2. Validate first | Phase 2 with B, then phase 3 as E, then C with warnings | Tests the hardest CORE part early, with staged tests. | Tier R work early. Hardware (sounder 2, watchdog) is on the critical path. |
| 3. Mixed | Phase 2 with B, then C as a report, then phase 3 as E, then C with warnings | Value early. The full alarm bus follows with dock tests. | Longer before any First Mate alarm exists. |
| 4. Roadmap as is | Phases 2 to 4, then A | No change to the plan | Eval data comes last. Low new value. |

In paths 1 to 3, AW moves later. Path 4 keeps it in phase 5.

## 7. Questions for the skipper (roadmap review)

1. Is the first project mainly for use, or mainly to validate the process and CORE? The answer selects path 1 or path 2.
2. Which existing alarm aboard do you trust least today? It is a good candidate for the first rule.
3. Do you still plan to buy Zora? It changes the overlap for options A, D, and F.
4. Do you want First Mate to read the Victron system directly, or only what reaches the NMEA 2000 bus? This is a [STACK] question for option C.
5. Is the other-vessel drag watch a real need in the anchorages that you plan to use?
6. This study names equipment makes and the skipper's energy constraint from the private vessel repository. Can that level of detail stay in this public repository (hard rule 8)?

## Sources

- `docs/requirements/requirements.md`, version 0.4 (sections 1, 3, 5, 6, 7).
- `docs/roadmap.md`, DRAFT 0.1.
- `docs/process/development-process.md` (tiers).
- The private vessel repository: goals, equipment, status, adopted electrical procedures, baseline checklist (13 Dec 2026).
- Raymarine, What's New in LightHouse 4.9: https://www.raymarine.com/en-gb/learning/online-guides/lighthouse-4-9
- PredictWind, Anchor Alert app overview: https://help.predictwind.com/en/articles/7208392-anchor-alert-app-overview
- Victron community, alarms from a battery monitor through the Cerbo GX: https://community.victronenergy.com/t/alarms-from-batterymonitor-via-cerbo-gx-to-iphone/12605
