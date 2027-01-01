# CORE test plan

Status: DRAFT
Tier: L
Owner role: Verifier
Follows: [core.md](core.md) as merged on 15 Dec 2026 (section 3.1 parts, section 8 evals, section 10 acceptance criteria, section 11 build order)
Requirements: AC-CORE-1 to AC-CORE-13, CORE-DP, CORE-REC, CORE-AB, CORE-PRN (as the rows cite them)

## 1. How to read this plan

- This plan lists each test that CORE needs. It builds no test and no fixture.
- The plan holds under any first project, because each path builds on CORE.
- The plan follows `core.md`. When `core.md` changes, change the plan to match.
- AC-CS-n criteria are proposals (core.md section 0). They are not requirements. The plan marks each one "proposed". A requirements pull request must add them before they bind.
- A pass condition quotes the requirement or the proposal. A number that no requirement sets has `[VERIFY]`.
- Status "Exists" means that a test in this repository does the job. The row gives its name. Status "Partial" means that a test covers a part of the row. Status "Not written" means no test exists.
- Tags: [STACK] depends on an open stack decision. [VERIFY] depends on a fact that nobody confirmed. [ABOARD] only the skipper can answer it on the boat.
- No test in this plan changes to make code pass (see `eval/seeded-defects/README.md`).

Test kinds:

| Kind | Meaning |
|---|---|
| unit | One part, no bus, no hardware |
| replay | Recorded or synthetic `candump` file in, events out (ADR-0007) |
| fault injection | A test harness stops, delays, or damages an input or a part |
| hardware-in-loop | Real watchdog, sounder, printer, or CAN interface on a bench |
| aboard | Only on the boat, with the crew |

## 2. Test rows: acceptance criteria from the requirements

Source: requirements section 3, AC-CORE-1 to AC-CORE-13.

| ID | Part | Phase | Test kind | Input | Pass condition | Blocked by | Status |
|---|---|---|---|---|---|---|---|
| AC-CORE-1 | P3, P5, P6 | 3 | fault injection | Cases generated from the input declarations of each armed rule. Fixtures: `stale-source`, `out-of-range`, `silent-integration`, `bus-silence`, `stale-each-input`, `implausible-each-input`. Missing: the other input types, see section 5. | "For each input of each armed rule, stop the input, make it stale, and make it implausible. Each case raises the correct alarm. Pass rate: 100%." | OQ-CORE-4 (maximum ages), OQ-CORE-3 | Not written |
| AC-CORE-2 | P6, P12 | 3 | hardware-in-loop | Real P12 and sounder 2. Host power removed. | "Remove host power. Sounder 2 sounds within the watchdog time." The watchdog time is [VERIFY]. | OQ-CORE-4, OQ-CS-6 | Not written |
| AC-CORE-3 | P6 | 3 | unit | Alarm event, then a clear event. No acknowledgement. | "A latched alarm stays after its condition clears, until a person acknowledges it." | OQ-CORE-2 (what is a "safety alarm") | Not written |
| AC-CORE-4 | P10, P2, P6, P7 | 3 | replay | Any fixture, with a live alarm bus present. | "With replay running, no replayed value reaches the live alarm bus." Also: a replay process does not open the sounder, the transmit socket, the live journal, or the heartbeat output to P12 (B7). | OQ-CS-1 | Not written. `pipeline.rs` test `live_origin_is_not_replay` checks the origin flag only. It is not AC-CORE-4 evidence. |
| AC-CORE-5 | P5, P6 | 3 | unit | Every alarm test of this plan, with the agent layer off. | "With the language model off, every alarm test still passes." | none | Not written |
| AC-CORE-6 | P3, P5, P6, P11 | 3 | replay | SD-01 to SD-10, the cases that apply to CORE (section 6). Missing: harnesses for SD-02, SD-03, SD-06, and the standby state of `radar-standby` for SD-10 (section 5). | "Seeded-defect suite (section 5.7) passes." | The missing harnesses and fixture. SD-06 is also [STACK]. | Partial. The data plane parts of SD-04 (`pipeline.rs`) and SD-09 (`replay_fixtures.rs`) are written. No seeded-defect test is complete. |
| AC-CORE-7 | P1 to P8 | 3 | aboard | Live bus, alarm bus armed, 30 nights. | "30 nights of use aboard with the alarm bus armed, with every false alarm and every missed event reviewed." The pass limits are [VERIFY]. core.md section 9 puts it after the shadow-mode steps 1 and 2. | OQ-CORE-5 | Not written |
| AC-CORE-8 | P6, P11 | 4 | hardware-in-loop | Real printer: remove the paper, pull the cable, cut the printer power. Three runs. | "The alarm bus raises a print-fault warning within 60 seconds." | none | Not written |
| AC-CORE-9 | P6, P11 | 4 | fault injection | Blocked print queue and a disconnected printer. Then the whole AC-CORE-1 suite. | "Every alarm test still passes, with no added delay." The delay limit is [VERIFY]. | AC-CORE-1 must exist first | Not written |
| AC-CORE-10 | P8, P11 | 4 | hardware-in-loop | Underway, or replay-to-print test mode. Remove host power. Missing: `replay-to-print`, see section 5. | "The last fix record on paper is not older than the configured fix interval." | none | Not written |
| AC-CORE-11 | P3, P11 | 4 | unit | A stale value, an invalid value, and a replayed value, sent to the print service. Fixtures: `stale-source`, `out-of-range`. Missing: a replay-to-print fixture. | "Each prints with its flag, or does not print. None prints as valid. Replay produces no fix record." | OQ-CS-3 | Not written |
| AC-CORE-12 | P8, P11 | 4 | unit | A seeded passage plan with waypoints in all four hemisphere combinations. Fixture: `western-longitude`. Missing: the plan, see section 5. | "Each printed value matches the plan exactly. A western longitude prints with 'W' (SD-04)." | OQ-CS-3 | Not written |
| AC-CORE-13 | P11, crew | 4 | aboard | Blackout drill: all screens off, paper only. [ABOARD] | "The crew finds the last fix, calculates a dead-reckoning (DR) position and the course to the next waypoint, and finds the distress call script. Time limit: 5 minutes." The limit is [VERIFY]. Repeat each season. | Needs the packs from CORE-PRN-10 to CORE-PRN-12 | Not written |

## 3. Test rows: proposed criteria from core.md section 10

All rows in this section are proposed. None binds until a requirements pull request adds it.

| ID | Part | Phase | Test kind | Input | Pass condition | Blocked by | Status |
|---|---|---|---|---|---|---|---|
| AC-CS-1 (proposed) | P1 | 2 | aboard | Each First Mate component that only reads. Procedure: `tools/bus-recorder/RUNBOOK.md` part 4. [ABOARD] | "No frame from it reaches the bus (CORE-DP-16)." | none | Not written. The procedure exists. No run record exists. |
| AC-CS-2 (proposed) | P7 | 3 | unit, fault injection | Every P7 code path. Off switch set. Transmit path blocked. | P7 "sends only allowlisted messages." With the off switch set, "P7 sends nothing, and the local alarm still sounds." With the path blocked, "the local alarm sounds with no added delay". The delay limit is [VERIFY]. | OQ-CORE-1 (allowlist), OQ-CS-7 | Not written |
| AC-CS-3 (proposed) | P6 | 3 | fault injection | One alarm in each state (active, silenced, cleared not acknowledged). Stop CORE. Start it. | "Each alarm comes back in the same state (CORE-AB-17)." | OQ-CS-4 | Not written |
| AC-CS-4 (proposed) | P3 | 2 | replay | Fixture `clock-jump` (+3600 s, then -7200 s). | "No stale value becomes fresh. CORE logs each change (CORE-DP-18)." | none | Partial. `pipeline.rs` tests `wall_clock_jump_back_does_not_refresh_a_value_dp18` and `stale_value_stays_stale_after_the_log_clock_steps_back_m1` cover the age. `replay_fixtures.rs` test `clock_jump_backward_step_never_makes_a_stale_value_fresh` runs the fixture. No test covers the log entry. |
| AC-CS-5 (proposed) | P3 | 2 | replay | Preferred GNSS source stops. Fixture: `gnss-failover`. | "Position, COG, SOG, and GNSS time all switch to one source together, with an audible warning (CORE-DP-05, CORE-DP-07)." | OQ-CORE-4 | Not written |
| AC-CS-6 (proposed) | P6 | 3 | unit | A third-party alarm, then a clear from the same party. | "The CORE alarm stays latched until a person acknowledges it (CORE-AB-18)." | OQ-CORE-2 | Not written |
| AC-CS-7 (proposed) | P2 | 2 | unit | Values from an address with no address claim. | "Values ... do not reach P3 (CORE-DP-15)." | none | Exists. `src/core/dataplane/tests/pipeline.rs`, `value_before_claim_is_rejected_dp15`. |
| AC-CS-8 (proposed) | CI | 3 | unit | Rust lint run on a sample with `unwrap`, `expect`, `panic`, and `unsafe`. | "CI fails on `unwrap`, `expect`, or `panic` in the alarm path, and on `unsafe` outside the reviewed list (ADR-0005)." | The exact lint set comes with the first CORE code (core.md section 3.4) | Not written |
| AC-CS-9 (proposed) | P10, P8, P11 | 4 | replay | Any fixture, run in replay mode. Check each display, log entry, print, and agent output. | "The flag reaches every display, log entry, print, and agent output (CORE-REC-03). No fix record prints (CORE-PRN-06)." | OQ-CS-1 | Partial. `pipeline.rs` test `live_origin_is_not_replay` and `replay_fixtures.rs` test `all_values_carry_the_replay_flag` cover P2 and P3 only. |
| AC-CS-10 (proposed) | P1 to P6, P12, P13 | 3 | fault injection, hardware-in-loop | A stall in each of P1 to P6 in turn. The process stays alive. | "The heartbeat stops, and sounder 2 sounds within the watchdog time. P13 restarts CORE, and the alarm state comes back (B8, B9, CORE-AB-05)." | OQ-CORE-4, OQ-CS-6 | Not written |
| AC-CS-11 (proposed) | P6, P11 | 4 | fault injection | Stop P11. | "P6 raises the latched print warning within the report interval [VERIFY] (B10, CORE-PRN-18)." | OQ-CS-3 | Not written |
| AC-CS-12 (proposed) | P6, P8, P9 | 3 | fault injection | Fill the log and recorder storage. Raise an alarm. Restart CORE. | "The alarm sounds at once and comes back after the restart (B9, CORE-AB-17)." | OQ-CS-4, OQ-CS-5 | Not written |
| AC-CS-13 (proposed) | P6 | 3 | fault injection | One alarm raised and cleared many times, past the snapshot point. Restart. | "The journal stays inside its bound. After a restart, each alarm comes back in its latest state (B9)." The bound is [VERIFY]. | OQ-CS-4 | Not written |
| AC-CS-14 (proposed) | P6, P7 | 3 | unit | The P7 queue filled with lower-level entries. Then one emergency. | "The emergency entry stays in the queue. A new state of one alarm replaces its old entry (B4)." The queue size is [VERIFY]. | OQ-CORE-1 | Not written |
| AC-CS-15 (proposed) | P10, P12, P13 | 3 | hardware-in-loop | Part 1: hold live CORE stopped, so that P13 cannot start it. A replay process runs on the same host and completes its cycles for the full watchdog time. Part 2: P13 runs. Stall live CORE with the process alive. The replay process runs and completes its cycles for longer than the restart limit of P13 [VERIFY]. | Part 1: "Sounder 2 sounds within the watchdog time [VERIFY] (OQ-CORE-4)." Part 2: "P13 restarts live CORE within its restart limit [VERIFY], while the replay process is still running. Replay progress does not count as live CORE progress (B7, B8)." | OQ-CORE-4, OQ-CS-6 | Not written. The test needs P12. It is not part of issue 165. |

## 4. Test rows: evals from core.md section 8

An eval is a suite. It reuses the rows above. The floor is the pass rate in `core.md`. Only the AC-CORE-1 floor of 100% comes from a requirement. All other floors are proposals [VERIFY] until the skipper answers OQ-CORE-8.

| ID | Part | Phase | Test kind | Input | Pass condition | Blocked by | Status |
|---|---|---|---|---|---|---|---|
| Eval: fault injection | P3, P5, P6 | 3 | fault injection | Generated cases (same as AC-CORE-1). | Floor 100%. No case is removed without the skipper. | OQ-CORE-4 | Not written |
| Eval: seeded defects | P3, P5, P6, P11 | 3 | replay | SD-01 to SD-10, the cases that apply to CORE (section 6). | Floor 100%. Frozen. | The missing harnesses and fixture of AC-CORE-6. SD-06 is also [STACK]. | Partial. The data plane parts of SD-04 (`pipeline.rs`) and SD-09 (`replay_fixtures.rs`) are written. No seeded-defect test is complete. |
| Eval: replay regression | P2, P3, P10 | Thin slice | replay | Cuts of raw recordings in `eval/`, with stored expected events. Today only synthetic fixtures exist in `eval/fixtures/`. | Floor: "100% match to the stored expected events". Frozen for each crate version. | The first real captures [ABOARD] (RUNBOOK part 8) | Partial. `replay_fixtures.rs` replays all 17 synthetic fixtures and compares each one with a stored summary in `eval/fixtures/expected/`. A summary holds counts and states, not each value. It records the current behaviour, and `clock-jump` includes a known defect (CORE-DP-18). It is not an independent expected result. No real capture exists. |
| Eval: replay interlock | P10, P2, P6, P7 | 3 | replay | Replay with a live alarm bus present (same as AC-CORE-4). | Floor 100%: "no replayed value reaches it". | OQ-CS-1 | Not written |
| Eval: model off | P5, P6 | 3 | unit | All alarm tests, agent layer off (same as AC-CORE-5). | Floor 100%. | none | Not written |
| Eval: restart persistence | P6 | 3 | fault injection | AC-CS-3, AC-CS-12, AC-CS-13. | Floor 100%. | OQ-CS-4 | Not written |
| Eval: hang detection | P1 to P6, P12, P13 | 3 | fault injection | AC-CS-10. | Floor 100%. | OQ-CORE-4, OQ-CS-6 | Not written |
| Eval: transmit allowlist | P7 | 3 | unit, fault injection | AC-CS-2, AC-CS-14. | Floor 100%: "no message outside the allowlist, no delay to the local alarm". | OQ-CORE-1 | Not written |
| Eval: 30 nights | all | 3 | aboard | Same as AC-CORE-7. | "Zero missed events." The false-alarm limit is [VERIFY]. | OQ-CORE-5 | Not written |

## 5. Fixtures that are missing

Do not build these fixtures in the pull request that adds this plan. Fixtures that were built later move to the list of existing fixtures. A fixture in `eval/fixtures/` is a `candump` file and a `.json` file. `tools/gen_fixtures.py` makes the synthetic ones. Fixtures that are not a bus recording are harness inputs, and the line says so.

Existing fixtures: `baseline`, `ais-flood`, `bus-silence`, `clock-jump`, `duplicate-source`, `flood`, `gnss-failover`, `gnss-jump`, `gps-single-bad-fix`, `implausible-each-input` (wind and SOG only), `no-name-source`, `out-of-range`, `radar-standby` (claim and heartbeat, no target data: canboat has no radar status PGN), `silent-integration`, `stale-each-input` (wind and SOG only), `stale-source`, `western-longitude`. All are synthetic. The wind and SOG frame layouts follow the public canboat description [VERIFY] against the decoder (ADR-0006).

| Missing fixture | Fault it needs | Rows that need it |
|---|---|---|
| `bus-off` | CAN error counters rise, then the interface goes "bus off". This may need a harness, not a file. | AC-CORE-1 |
| `stale-each-input` and `implausible-each-input` (rest) | One stale and one implausible case for the input types in core.md section 4 that the built fixtures do not cover: position, heading, battery, tank, AIS. The built fixtures cover wind, SOG (and depth, in `stale-source` and `out-of-range`). | AC-CORE-1 |
| `gnss-failover-stable-period` | Two GNSS sources. The preferred one stops, returns, and stays stable for the full period of CORE-DP-06 (default 3 minutes). `gnss-failover` is 60 s long and cannot test this. | CORE-DP-06 |
| `radar-standby` (standby state) | A radar that reports standby. Needs a radar status PGN and Q-10 `[ABOARD]`. The built fixture has the claim and heartbeats. | SD-10 |
| `replay-to-print` | A short recording with stale, invalid, and replayed values, and a stored expected print result | AC-CORE-10, AC-CORE-11, AC-CS-9 |
| `passage-plan-four-hemispheres` | A seeded plan with waypoints in N/S and E/W combinations. A harness input, not a bus recording. | AC-CORE-12, SD-04 |
| `alarm-state-set` | A set of alarms in each state, for restart and journal tests. A harness input. | AC-CS-3, AC-CS-12, AC-CS-13 |
| `third-party-alarm` | A third-party alarm event and a clear event. A harness input. | AC-CS-6 |
| `real-capture-*` | Real recordings from the boat, with a side file for the clock state. [ABOARD] RUNBOOK part 8. | Eval: replay regression, and the closure of every synthetic fixture claim |

## 6. Seeded defects: SD-01 to SD-10

Source: `eval/seeded-defects/README.md`. The catalogue marks SD-01 to SD-03, SD-05, SD-06, and SD-10 "Not written". The data plane parts of SD-04 and SD-09 are written. No seeded-defect test is complete.

| SD | Defect | CORE rows | Input | Note |
|---|---|---|---|---|
| SD-01 | Alarm levels are saved but never checked | AC-CORE-1, AC-CORE-6, Eval: seeded defects | Generated cases | The inert-configuration test of core.md section 7. |
| SD-02 | Scheduled notices are created but never shown | AC-CORE-6, AC-CORE-8, AC-CS-11 | Missing: a scheduled-notice harness | Part P6 and P11. |
| SD-03 | A new display starts with all sounds off | AC-CORE-6 | Missing: a harness that adds a new display | Sound policy is central (CORE-AB-09). |
| SD-04 | A western longitude is read as south | AC-CORE-12, AC-CORE-6 | `western-longitude`, `passage-plan-four-hemispheres` | The decode part is tested in `pipeline.rs`. The print part is not written. See OQ-CS-3. |
| SD-05 | One bad GPS fix triggers the drag alarm | AC-CORE-6 (CORE part only: the fix is flagged or filtered) | `gps-single-bad-fix` | The drag alarm is an AW rule. The AW plan owns the rest. |
| SD-06 | Drag alarm delivery stops after an update | AC-CORE-6, AC-CS-3 | Missing: an update-and-roll-back harness | CORE-PL-01, CORE-AB-07. The test needs a CORE build and an update path. [STACK] |
| SD-07 | A command is accepted but not executed | None | None | Out of scope (future DK). CORE sends no command (hard rule 2). |
| SD-08 | A command executes in the wrong direction | None | None | Out of scope (future DK). |
| SD-09 | An integration fails with no values and no error | AC-CORE-1, AC-CORE-6 | `silent-integration` | CORE-AB-10, CORE-DP-10. The data plane part is tested in `replay_fixtures.rs`. The alarm part is not written. |
| SD-10 | A radar in standby guards nothing and raises nothing | AC-CORE-1, AC-CORE-6 | `radar-standby` (claim and heartbeat) | CORE-AB-10. |

## 7. Tests that need the boat

Rows with test kind "aboard" or "hardware-in-loop". A hardware-in-loop test can run on a bench, if the hardware exists.

| Row | Kind | What it needs |
|---|---|---|
| AC-CORE-2 | hardware-in-loop | P12 and sounder 2 [STACK] [ABOARD] (OQ-CS-6) |
| AC-CORE-7 | aboard | 30 nights of live use. Needs shadow-mode steps 1 and 2 first (core.md section 9). |
| AC-CORE-8 | hardware-in-loop | The printer: no paper, cable out, power off |
| AC-CORE-10 | hardware-in-loop | The printer, or replay-to-print test mode, and a power cut |
| AC-CORE-13 | aboard | The crew, the paper packs, and a timer. Repeat each season. |
| AC-CS-1 | aboard | The CAN interface and the live bus. Procedure: `tools/bus-recorder/RUNBOOK.md` part 4. |
| AC-CS-10 | hardware-in-loop | P12 and sounder 2 for the "sounds within the watchdog time" part. The stall part runs on a bench. |
| AC-CS-15 | hardware-in-loop | P12 and sounder 2. Part 1: live CORE held stopped. Part 2: P13 runs, live CORE stalled, replay process runs longer than the P13 restart limit. |
| Eval: hang detection | hardware-in-loop | Same as AC-CS-10 |
| Eval: 30 nights | aboard | Same as AC-CORE-7 |
| Eval: replay regression (real data) | aboard | Real captures: RUNBOOK part 8 |
| SD-10 (real radar case) | aboard | A real radar in standby [ABOARD] [VERIFY] |
| AC-CS-2 (message mapping) | aboard | A chart plotter that shows each alert type (OQ-CS-7) [ABOARD] |

## 8. Tests that exist today

State on 22 Dec 2026. A test counts as "exists" only when it is on `main`. No open pull request adds a `src/` test on this date.

| Test | Covers | Rows it supports |
|---|---|---|
| `src/core/dataplane/tests/pipeline.rs` (41 tests, mostly synthetic `candump` text, P2 and P3) | Full provenance, address claim and contest (N1, M2), ambiguous address with a live holder (#99), canonical NAME form, blocked source, plausibility, staleness, clock jump (M1), fast-packet join, bad-frame counters (M4), "not available" sentinel, position with its sign, heading with its reference | AC-CS-4 (part), AC-CS-7, AC-CS-9 (part), SD-04 (data plane part), CORE-DP-02, CORE-DP-03, CORE-DP-09, CORE-DP-10, CORE-DP-15, CORE-DP-18, CORE-PRN-08 (part) |
| `src/core/dataplane/tests/replay_fixtures.rs` (11 tests, the 17 synthetic fixtures, P2 and P3) | Each fixture against its stored summary, the replay flag, no flagged or stale value is usable, stale source, silent integration, out of range, clock jump, duplicate source | Eval: replay regression (synthetic part), AC-CS-4 (part), AC-CS-9 (part), SD-09 (data plane part), CORE-REC-03 (part), CORE-DP-03, CORE-DP-09, CORE-DP-10, CORE-DP-15, CORE-DP-18 (part) |
| Unit tests in `src/core/dataplane/src/` (54 tests) | `candump` reader, claim table, clock, limits, measurement, provenance | The same CORE-DP rows as `pipeline.rs` |
| `tests/test_gen_fixtures.py` | The fixture generator and the fixture metadata | The fixtures in section 5. It tests the fixture, not CORE. |
| `tests/test_capture_profile.py`, `tests/test_cut_capture.py` | The capture tools `tools/capture_profile.py` and `tools/cut_capture.py` | None. They support the real-capture fixtures and the week 1 analysis. |
| `tests/test_check_docs.py`, `tests/test_adr_approval.py`, `tests/test_model_trailer.py`, `tests/test_stop_hook.py` | Repository tools | None. They do not test CORE. |
| `tests/test_transmit_guard.py` | The ADR-0002 transmit guard | Hard rule 2. It tests the repository guard, not CORE. |

The data plane parts of SD-04 and SD-09 are on `main`. No seeded-defect test is complete. No test exists for P1 (the read-only bus path has no test and no code), P4 to P8, P11, or P15. P5, P6, and P7 have no code.

## 9. Findings

- F1. `core.md` section 11 does not give a phase to AC-CORE-7 or to the 30-night eval. This plan uses phase 3 and notes that shadow-mode steps 1 and 2 come first. The owner of `core.md` must confirm.
- F2. CORE-REC-02 ("Recorded data is the main test input") and CORE-PL-02 are statements. A test cannot check them (audit 2026-12-13). This plan has no row for them. The "Eval: replay regression" row uses recorded data.
- F3. Resolved in #97. `replay_fixtures.rs` reads every fixture in `eval/fixtures/` and fails when a fixture has no stored summary. `pipeline.rs` still builds most of its own synthetic frames.
- F4. Resolved in #98 (review round 2). core.md section 11 lists AC-CORE-4 in phase 3 only. Phase 2 has no alarm bus, sounder, transmit socket or journal, so it cannot prove "no replayed value reaches the live alarm bus". Phase 2 keeps two partial checks: `all_values_carry_the_replay_flag` (the replay flag on each value of each fixture) and `live_origin_is_not_replay` (no replay flag on a live value). They are evidence for CORE-REC-03 and AC-CS-9, not for AC-CORE-4.
- F5. No requirement and no spec disagree. No issue is needed for a conflict.
