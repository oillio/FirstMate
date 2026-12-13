# First project after the recorder: options study

Status: DRAFT. Research input for the roadmap review. This study chooses nothing. The skipper decides.
Author: Architect role, claude-opus-5-5, 13 Dec 2026.

## 1. Question

The roadmap (section 3) puts the anchor watch (AW) in phase 5. It is the first subsystem that uses CORE. The skipper doubts that choice:

- The boat already has at least two anchor watches.
- AW is useful mainly to validate the development process and CORE.
- Another component can give more value in the first months.

This study compares AW with five alternatives. It uses four questions:

1. What value does it give the skipper in the first year?
2. What does equipment aboard already do? What gap stays?
3. How well does it test the development process and CORE?
4. When does it get real data for tests and evals?

The bus recorder (phase 1) is not an option here. It comes first in every path. The skipper sets it up and tests it aboard, after the installation of the other network components. There is no bench test.

## 2. Facts that drive the comparison

### 2.1 What is aboard, or planned

Source: the private vessel repository, 13 Dec 2026. Models are not all confirmed ([ABOARD], Q-01 to Q-07).

| Function | Equipment | Gap that stays |
|---|---|---|
| Anchor watch 1 | Raymarine Axiom, LightHouse anchor mode: swing circle, drag circle, alarm ([LightHouse 4.9 notes](https://www.raymarine.com/en-gb/learning/online-guides/lighthouse-4-9)) | Sounds only at the helm display. Escalation not known [VERIFY]. |
| Anchor watch 2 | PredictWind DataHub with the Anchor Alert app: reads position from the bus, alerts on a phone, also away from the boat ([PredictWind help](https://help.predictwind.com/en/articles/7208392-anchor-alert-app-overview)) | Remote alerts need an internet path from the boat. iOS only [VERIFY]. |
| Anchor watch 3 (planned) | Zora server: anchor watch, automated log, maintenance journal (`docs/research/zora-teardown.md`) | Purchase not confirmed [VERIFY]. The teardown says it is not a safe primary drag alarm. |
| Energy monitoring | Victron Cerbo GX and VRM: live values, history, alarm rules by email and app push ([Victron community](https://community.victronenergy.com/t/alarms-from-batterymonitor-via-cerbo-gx-to-iphone/12605)) | Fixed thresholds only. No comparison against a baseline for each condition [VERIFY]. Push needs internet. Users report pushes that do not arrive [VERIFY]. |
| Boat systems display | Builder monitoring display and digital switching (Scheiber CAN, with an NMEA 2000 gateway) | Data on the bus not known [ABOARD] (Q-09). |
| Maintenance record | Spreadsheet maintenance log. Written maintenance schedules in the vessel repository. | No link to engine hours. No reminders. |
| Bus health | Nothing | No device inventory. No staleness or flood detection. Nobody sees a dead sensor until a display shows dashes. |

Note: no anchor watch aboard watches other boats that drag toward you. That is the one AW function with no equivalent aboard (requirements 5.1).

### 2.2 The data timeline

- The first months aboard are at a dock or in a marina [VERIFY dates in the vessel repository `STATUS.md`].
- Anchored nights start later, probably with the first passages in spring 2027 [VERIFY].
- AW trust criteria need 30 or more anchored nights in 3 or more conditions, and staged drags (requirements 5.1). These cannot start before spring. They take most of a season.
- Shore power, house loads, solar, bilge pumps, and network devices give data every day at the dock.
- Engine data comes only when the engines run. At the dock that is short runs [ABOARD].

Consequence: AW is the option with the slowest eval data. An option that uses dock data gets real evals months earlier.

### 2.3 The skipper's goals that apply

From the vessel repository goals and adopted procedures:

- No generator. Batteries, alternators, and solar supply all energy. Energy is a critical system.
- Reliability and redundancy for critical systems. Know the failure modes.
- Baseline measurements of the boat as built, as the reference for later checks.
- Written procedures with periodic checks against that baseline. Example: a DC-DC charger that holds up a start battery hides a failed alternator. The adopted procedure finds it by hand, monthly, against the commissioning baseline.
- Maintenance schedules in the repository, and a maintenance log.

## 3. The options

### Option A: Anchor watch (AW), as the roadmap has it

Scope: requirements 5.1. Guided anchoring, two circles, drag alarm on the CORE alarm bus, other vessels that drag toward you.

- Value now: low. Two or three watches already cover own-boat drag. The new value is escalation, a second sounder, and other-vessel watch. Other-vessel watch needs AIS on the other boat. Many anchored boats do not transmit AIS. Radar is deferred (requirements 5.2).
- Process and CORE test: high. It uses the data plane, vessel state, the full alarm bus, and the logbook. It is tier R. It exercises the full safety process.
- Data: slow. See 2.2.
- Risk: a fourth watch can make the crew trust the watches less. Each false alarm on one watch teaches the crew to ignore all of them.

### Option B: Bus and sensor health monitor

Scope: an extension of the recorder. A device inventory by announced identity (CORE-DP-03). Age and rate for each source (CORE-DP-10). Plausibility ranges (CORE-DP-09). Flood detection (CORE-DP-14). New, missing, and changed devices. A daily report and a live status page. Information and warning levels only.

- Value now: medium to high. The skipper installs new network devices at the start. This shows at once what each device sends, and what stopped. It answers Q-01 to Q-11 from data. No equipment aboard does this.
- Process and CORE test: medium. It builds most of the data plane and the replay harness. It does not test the alarm bus. Tier L to M.
- Data: from the first day of recording.
- Effort: low. It reuses the recorder and the data plane that phase 2 builds anyway.
- Risk: low. It reports. It does not wake anyone. Silent Drift risk: a source goes stale and the report does not show it. The seeded-defect suite can cover this (SD-09 is the same failure in a commercial product).

### Option C: Energy and charging watch against the baseline

Scope: record the commissioning baseline for each condition (engine RPM, load, temperature). Compare each new reading against it. Detect: alternator output that fell, a start battery held up by a DC-DC charger, idle load that grows, cell spread that grows, solar yield below expectation for the conditions. Daily energy balance. Warnings on the alarm bus. The deterministic rules come from the adopted electrical procedures.

- Value now: high. On a boat with no generator, a charging fault that nobody sees is a real failure mode. The procedures already describe it. The Cerbo and VRM have fixed thresholds. They do not compare against a baseline [VERIFY current VRM features]. This option turns monthly manual checks into a daily automatic check.
- Process and CORE test: high for the data plane, vessel state (engine running or not), logbook, and the warning level of the alarm bus. It does not test the emergency path or the 3 a.m. wake-up. Tier M. Tier R if a rule raises an alarm level.
- Data: from the first day at the dock for loads and solar. Alternator rules need engine runs [ABOARD].
- Dependency: which Victron values reach First Mate, and how. Options: the values that the GX sends on NMEA 2000, or a local network link to the GX [STACK] [VERIFY]. Q-04 applies.
- Effort: medium.
- Risk: the crew can trust it in place of the Cerbo alarms. Keep the Cerbo alarms on. First Mate adds to them. It does not replace them. Silent Drift risk: the baseline changes with season and battery age. A fixed baseline then gives false warnings, or the crew widens the limits until a real fault passes. Rebaseline on a schedule, with the old baseline kept (append-only).

### Option D: Maintenance tracker (MT) with engine hours

Scope: requirements 5.3. Tasks from the written maintenance schedules. Triggers by engine hours, calendar, and date. Engine hours from the bus. Service events in the append-only log. Export to the maintenance log spreadsheet, or replace it.

- Value now: medium. Real value, but a spreadsheet and the written schedules already work. Zora has a maintenance journal, if the skipper buys it.
- Process and CORE test: low to medium. It tests the append-only log and one data plane value (engine hours). Most of the work is records and screens. It tests little of the safety process. Tier L.
- Data: engine hours only if the engine gateway sends them (Q-03) [ABOARD].
- Effort: medium. Records and screens take more time than they look.
- Risk: low. A missed reminder is a late service, not an immediate hazard. SD-02 (notices created but never shown) is the known failure.

### Option E: Systems alarm watch on the CORE alarm bus

Scope: a small set of deterministic rules on the full alarm bus. Candidates: bilge pump cycle rate, high bilge level, house battery low, shore power lost, an engine alarm input, the alternator warning input [ABOARD which inputs exist on the bus]. Latch, escalation, two sounders, watchdog, "Can the boat wake me?" status (CORE-AB-01 to CORE-AB-16).

- Value now: medium to high. Existing alarms sound in one place, or need internet. None latches and escalates to a second sounder. A crew asleep aboard gets a path that works with no internet.
- Process and CORE test: highest of all options. It tests the full alarm bus, the hardware watchdog, and the pulled-plug test (AC-CORE-2). You can stage each event at the dock: lift a bilge float switch, pull the shore power plug. Staged tests are safe and quick. Anchor drags are not.
- Data: from the first day at the dock.
- Effort: medium to high. It needs sounder 2 and the hardware watchdog [STACK].
- Risk: high. This is the alarm path (tier R, hard rule 9). A false alarm at night teaches the crew to silence it. A missed alarm with false confidence is worse than no system. Run it in shadow mode first, next to the existing alarms.

### Option F: Logbook and passage record

Scope: CORE-LOG, trips and stops, vessel state, the fix record, and part of the paper record (CORE-PRN). Optional: the chart portfolio (FR-CHART).

- Value now: medium. The first passages need a log. The flag state rules on the official log are not known (OQ-PRN-2). Zora has an automated log, if the skipper buys it.
- Process and CORE test: medium. It tests the log, vessel state, and the print path. It tests little of the alarm bus.
- Data: real trips only from spring. Replay of recorded data can test it earlier.
- Effort: medium to high. The paper record has many requirements (CORE-PRN-01 to CORE-PRN-30).
- Risk: moderate. A wrong position on paper can mislead a crew in a blackout (SD-04).

## 4. Summary table

Ratings are the author's judgement. They are not measured. Effort is a rough estimate at 10 to 15 hours a week, after the CORE data plane exists [VERIFY]. No source supports these numbers.

| Option | Value to the skipper, year 1 | Overlap with equipment aboard | Process test | CORE parts tested | First real data | Tier | Effort (weeks) |
|---|---|---|---|---|---|---|---|
| A. Anchor watch | Low | High (2 or 3 watches) | High | DP, VS, AB, LOG | Spring 2027 | R | 8 to 12, plus 1 season for trust |
| B. Bus and sensor health | Medium to high | None | Medium | DP, REC | Day 1 | L to M | 2 to 4 |
| C. Energy and charging watch | High | Partial (Cerbo, VRM) | High | DP, VS, LOG, AB (warning) | Day 1 | M (R if alarm level) | 5 to 8 |
| D. Maintenance tracker | Medium | Partial (spreadsheet, Zora) | Low to medium | LOG, DP (one value) | Depends on Q-03 | L | 4 to 6 |
| E. Systems alarm watch | Medium to high | Partial (local alarms) | Highest | DP, AB (full), watchdog | Day 1 | R | 6 to 10 |
| F. Logbook and passage record | Medium | Partial (Zora, Axiom tracks) | Medium | LOG, VS, PRN | Spring 2027 (replay earlier) | M to R | 6 to 10 |

Key: DP = data plane, REC = recorder and replay, VS = vessel state, AB = alarm bus, LOG = logbook, PRN = paper record.

## 5. Observations

1. The skipper's doubt holds up. AW gives the least new value, and its eval data comes last. If its only purpose is to validate the process and CORE, options C and E validate them sooner, with dock data and staged tests.
2. The roadmap builds CORE (phases 2 to 4) before any subsystem. So the real question is which subsystem is the first consumer of CORE. The first consumer shapes the CORE design. An energy or systems consumer gives CORE a different shape than an anchor consumer: more sources, more value types, fewer position rules.
3. Option B is almost free once the recorder and the data plane exist. Every other option needs it. It fits as the first step in any path.
4. No option except E tests the 3 a.m. wake-up path. Do not claim that CORE is validated until the full alarm bus has passed AC-CORE-1 to AC-CORE-7. Options B, C, D, and F do not do that alone.
5. Options C and E risk the crew trusting First Mate in place of existing alarms. Keep the existing alarms on. Run First Mate in shadow mode until its trust criteria pass.
6. The AW function with no equivalent aboard is other-vessel drag watch. It depends on AIS from other boats, and later radar. It fits better after hazard lookout (HL) part 1, which builds the AIS target model.

## 6. Candidate paths (for discussion)

These are the author's suggestions. They are not decisions.

| Path | Order after the recorder | Strength | Weakness |
|---|---|---|---|
| 1. Use first | B, then C (warnings only), then D | Value to the skipper early. Dock data. | The full alarm bus comes late. |
| 2. Validate first | B, then E, then C | Tests the hardest CORE part early, with staged tests. | Tier R work early. Hardware (sounder 2, watchdog) on the critical path. |
| 3. Mixed (author's preference) | B, then C with a minimal alarm bus (latch, one sounder, warning level), then the rest of E | Value and validation together. Each step uses dock data. | C becomes tier R when it raises an alarm level. More process cost early. |
| 4. Roadmap as is | CORE, then A | No change to the plan | Slow data. Low new value. |

In each path, AW moves later. It returns after HL part 1, with other-vessel watch as its main new value.

## 7. Questions for the skipper (roadmap review)

1. Is the first project mainly for use, or mainly to validate the process and CORE? The answer selects path 1 or path 2.
2. Which existing alarm on board do you trust least today? That is a good candidate for the first rule.
3. Do you still plan to buy Zora? It changes the overlap for options A, D, and F.
4. Do you want First Mate to read the Victron system directly, or only what reaches the NMEA 2000 bus? This is a [STACK] question for option C.
5. Is AW other-vessel drag watch a real need in the anchorages you plan to use?

## Sources

- `docs/requirements/requirements.md`, version 0.4.
- `docs/roadmap.md`, DRAFT 0.1.
- `docs/research/zora-teardown.md`.
- The private vessel repository: goals, equipment, status, adopted electrical procedures, baseline checklist (13 Dec 2026).
- Raymarine, What's New in LightHouse 4.9: https://www.raymarine.com/en-gb/learning/online-guides/lighthouse-4-9
- PredictWind, Anchor Alert app overview: https://help.predictwind.com/en/articles/7208392-anchor-alert-app-overview
- Victron community, alarms from a battery monitor through the Cerbo GX: https://community.victronenergy.com/t/alarms-from-batterymonitor-via-cerbo-gx-to-iphone/12605
