# Agent Specification: CORE (data plane, alarm bus, recorder, logbook, paper record)

Status: DRAFT
Tier: R
Owner role: Architect
Requirements: CORE-DP-01 to CORE-DP-18, CORE-REC-01 to CORE-REC-06, CORE-VS-01 to CORE-VS-04, CORE-AB-01 to CORE-AB-18, CORE-OUT-01 to CORE-OUT-02, CORE-LOG-01 to CORE-LOG-08, CORE-PL-01 to CORE-PL-03, CORE-PRN-01 to CORE-PRN-30, AC-CORE-1 to AC-CORE-13
ADRs: ADR-0002, ADR-0005, ADR-0006, ADR-0007, ADR-0008, ADR-0011
Source: requirements v0.5, section 3. Accepted ADRs as of 15 Dec 2026.

## 0. How to read this specification

- This specification tests the Agent Specification format ([README.md](README.md)). The format is a candidate (principles, item 16). If a section of the template does not fit CORE, this file says so.
- CORE has no language model in it. "Agent Specification" is the name of the format. For CORE, section 6 gives the limits on the agent layer that reads CORE. Section 9 gives the Silent Drift signals of CORE itself.
- "Tier: R" below is the stakes tier of the CORE subsystem. The pull request that adds this file is tier M, because it adds documentation only and changes no requirement, ADR, or code.
- The requirements in section 3 of the requirements document are the source. This file does not repeat their text. It says how the parts fit, which part owns each requirement, and how each failure is found.
- New items in this file have local IDs: `AC-CS-n` for new acceptance criteria, `OQ-CS-n` for new open questions. They are proposals. They are not requirements until a requirements pull request adds them.
- Tags: [STACK] depends on an open stack decision. [VERIFY] depends on a fact that nobody has confirmed. [ABOARD] only the skipper can answer it on the boat.
- Every number in this file that is not in an Accepted ADR or in the requirements is a candidate. Each one has [VERIFY].

Decisions that bind this specification:

| ADR | What it sets for CORE |
|---|---|
| ADR-0002 | The only permitted transmission is NMEA 2000 alert messages. One switch turns off all bus transmission. A transmit failure must not stop or delay the local alarm. |
| ADR-0005 | Critical CORE is Rust. Signal K plugins are TypeScript. All other code is Python, except the user interface. No TypeScript or Python in the alarm path. |
| ADR-0006 | CORE decodes raw CAN frames itself with the `canboat` crate at a pinned version. Signal K runs beside CORE, never in the alarm path, never with a transmit path. |
| ADR-0007 | Raw bus data is recorded as SocketCAN `candump` log files. Replay uses the same files. |
| ADR-0008 | The recorder host is a Raspberry Pi with a CAN HAT and an SSD. The CORE host is not chosen. |
| ADR-0011 | Vessel facts go in the private vessel profile. CORE reads them. They are not in this repository. |

Open decisions that this specification depends on: the CORE host [STACK], the user interface language [STACK], the interface schema format [STACK], and the allowlist conflict OQ-CORE-1.

## 1. Purpose

CORE is the deterministic base of First Mate. It reads the NMEA 2000 bus, gives each value its provenance, and decides if each value is valid, stale, or invalid. It keeps the vessel state. It owns every alarm: it raises, latches, escalates, and sounds it. It records the raw bus, writes the logbook, and prints the paper record.

CORE must answer one question at all times: "Can the boat wake me?" (CORE-AB-06). Anchor watch (AW) and hazard lookout (HL) are rules that run on CORE. They fail if CORE fails. Thus CORE has the highest stakes in the current scope.

## 2. Authority

### 2.1 What CORE can do by itself

- Read the bus on a read-only path, and decode it (CORE-DP-16).
- Flag a value as stale or invalid, and change to the next source in the priority list, with an audible warning (CORE-DP-04 to CORE-DP-10).
- Raise, latch, escalate, and sound an alarm (CORE-AB-02 to CORE-AB-04).
- Transmit NMEA 2000 alert messages, within the limits of ADR-0002 (CORE-AB-15, CORE-DP-17).
- Write the logbook and the raw recording (CORE-LOG-01, CORE-REC-01).
- Print the scheduled packs and the event fix records (CORE-PRN-10 to CORE-PRN-12).
- Run its self-tests and show the result (CORE-AB-06, CORE-AB-07).

### 2.2 What needs a person

| Action | Who | Requirement |
|---|---|---|
| Acknowledge an alarm | A crew member. CORE records who. | CORE-AB-02, CORE-PL-02 |
| Silence an alarm, for a limited time only | A crew member | CORE-AB-08 |
| Confirm a change of vessel state | Skipper | CORE-VS-03 |
| Change a source priority order | Skipper | CORE-DP-08 |
| Block a source | Skipper | CORE-DP-03 |
| Change an alarm setting, a calibration offset, or a geometry value | Skipper | CORE-AB-12, CORE-DP-11, CORE-DP-12 |
| Turn off all bus transmission | Skipper. CORE logs the change. | ADR-0002 |
| Turn off scheduled printing | Skipper. CORE logs it and shows it on the status. | CORE-PRN-15 |
| Install, pin, or roll back an update | Skipper. Never underway without consent. | CORE-PL-01 |
| Start replay | A crew member. CORE shows the replay banner. | CORE-REC-05 |

### 2.3 What CORE must never do

- Transmit any message that is not on the allowlist in code (ADR-0002, CORE-DP-17). This includes commands to the engines, the autopilot, switches, and the radar.
- Let a language model, a Signal K plugin, or other third-party software decide, clear, silence, or acknowledge an alarm (CORE-AB-13, CORE-AB-18).
- Let replay data reach the live alarm bus (CORE-REC-04).
- Show a stale or invalid value as valid (CORE-DP-09, CORE-DP-10).
- Use a hidden default for a missing geometry value (CORE-DP-13).
- Clear a safety alarm by itself, or silence it until it clears (CORE-AB-02, CORE-AB-08).
- Change or delete a log entry (CORE-LOG-02).
- Fail over to another source with no sound (CORE-DP-07).

### 2.4 Door type of each action

| Action | Door | Reason |
|---|---|---|
| Read, decode, flag, log | Two-way | No effect outside First Mate. A defect is found in replay and fixed. |
| Sound an alarm | Two-way | A false alarm costs sleep. A missed alarm is the real risk. |
| Source failover | Two-way | CORE returns to the preferred source after a stable period (CORE-DP-06). |
| Transmit an alert message on the bus | One-way | A shared safety bus. Other devices act on it. ADR-0002. |
| Write a log entry | One-way by design | The log is append-only. A correction is a new entry. |
| Install an update | Two-way only with a tested rollback | CORE-PL-01 |

## 3. Structure

This section is not in the template. CORE has many parts, and the inputs and outputs of section 4 and section 5 depend on where the boundaries are.

### 3.1 Parts

| Part | Job | Language | Requirements |
|---|---|---|---|
| P1 Bus reader | Opens the CAN interface read-only. Reads raw frames with a receive time. | Rust | CORE-DP-01, CORE-DP-16 |
| P2 Decoder and identity table | Decodes frames with the pinned `canboat` crate. Joins fast-packet frames. Maps each bus address to the announced identity (NAME) from the address claim. | Rust | CORE-DP-02, CORE-DP-03, CORE-DP-15 |
| P3 Value store | Adds provenance, calibration, plausibility, and age to each value. Selects the source from the priority list. Switches coupled values together. | Rust | CORE-DP-02, CORE-DP-04 to CORE-DP-14, CORE-DP-18 |
| P4 Vessel state | Keeps the vessel state. Detects a probable change and asks the skipper. | Rust | CORE-VS-01 to CORE-VS-04 |
| P5 Rule engine | Runs each armed rule. Each rule declares its inputs. Raises a sensor-loss alarm for each lost, stale, or invalid input. | Rust | CORE-AB-10, CORE-VS-02 |
| P6 Alarm bus | Latch, escalation, silence, sound policy, grouping. Keeps alarm state across a restart in its own alarm-state journal (B9). Drives sounder 1. Sends the heartbeat to the watchdog only after a full processing cycle (B8). Watches the print service (B10). | Rust | CORE-AB-01 to CORE-AB-14, CORE-AB-16 to CORE-AB-18, CORE-PRN-18 |
| P7 Transmitter | The one part that can transmit, on its own CAN interface (B4a). Allowlist in code, rate limit, one off switch. Its own thread or process. P6 gives it messages through a bounded queue and never waits for it (B4). | Rust, in a separate module that the transmit guard covers | CORE-AB-15, CORE-DP-17, ADR-0002 |
| P8 Logbook | Append-only stream of typed events, with a correlation ID on each alarm event. Trips and stops. Export. | Rust for writes (ADR-0005). Export can be Python. | CORE-LOG-01 to CORE-LOG-08, CORE-AB-14 |
| P9 Recorder | Writes raw frames to `candump` files. Separate from the CORE process, so a CORE fault does not stop the recording. | `candump` writes the files. Recorder control (rotation, storage levels, health) is Rust (ADR-0005). | CORE-REC-01, CORE-REC-02, CORE-REC-06, ADR-0007 |
| P10 Replay source | Feeds recorded files to P2 in place of P1. Sets the replay flag on each value. | Rust | CORE-REC-03 to CORE-REC-05 |
| P11 Print service | Reads the log stream. Builds and prints the packs. Reports printer health and each print result to P6. It is an input source only. P6 detects its silence (B10). | Python by ADR-0005 (not critical CORE). See OQ-CS-3. | CORE-PRN-01 to CORE-PRN-21, CORE-PRN-30 |
| P12 Watchdog and sounder 2 | Hardware that sounds when the heartbeat from P6 stops. Not in the CORE process and not on the CORE power path [VERIFY]. | Hardware | CORE-AB-04, CORE-AB-05 |
| P13 Supervisor | Starts CORE. Restarts it after a crash, and after a hang: it reads the same live progress signal that drives the heartbeat to P12 (B8), and restarts live CORE when the signal stops for longer than its limit [VERIFY]. Logs each gap. A replay process does not feed this signal. | Operating system service [STACK] | ADR-0005 (Rust panic), CORE-AB-05 |
| P14 Interface | One versioned, language-neutral schema for all data that leaves CORE or enters it. | Schema format [STACK] | ADR-0005 |
| P15 Comparison check | Compares CORE values with Signal K values for the same source and time. Logs each difference as a finding. Not an alarm input. | Python (not critical CORE). Reads P14 and Signal K only. | ADR-0006 |

P1 to P10 are critical CORE (ADR-0005). P12 is hardware. They run in one Rust process or in a small set of Rust processes [STACK]. The agent layer, Signal K, the user interface, the print service, and the comparison check run in other processes.

Requirements that no software part owns:

- CORE-AB-16 (remote alerts): later work. P6 gives an output for it through P14. It must never be the only path.
- CORE-OUT-02 (deliberate action for actuation): no part actuates now. It is an input for DK.
- CORE-PL-03 (no internet, no vendor cloud): applies to every part. No part P1 to P15 needs internet to do its job.
- CORE-PRN-22 to CORE-PRN-29: printer hardware, media, location, and crew procedure. They are out of scope for the software parts. CORE-PRN-30 (e-paper display) is a P11 output [STACK].

### 3.2 Data flow

```text
  NMEA 2000 bus
     |  (listen-only)            (transmit-capable, P7 only)
     v                                  ^
  P1 Bus reader ---- or ---- P10 Replay source (candump files, replay flag)
     |
  P2 Decoder + identity table
     |
  P3 Value store (provenance, age, plausibility, priority)
     |
  P4 Vessel state --> P5 Rule engine --> P6 Alarm bus --> sounder 1
                                            |  |  |
                     heartbeat -> P12 ------+  |  +--> P7 Transmitter --> bus
                                               v
                                         P8 Logbook --> P11 Print service
                                               |
                                    P14 Interface (read-only out)
                                               |
                         agent layer, user interface, P15 comparison
```

### 3.3 Boundary rules

- B1. Data leaves CORE through P14 only. P14 is read-only for every consumer.
- B2. Only these requests enter CORE through P14: acknowledge, silence, confirm vessel state, and skipper settings (section 2.2). Each request carries the person and the device. CORE logs each one.
- B3. The agent layer can send no request in B2, except a proposal of a vessel state change. The proposal needs the skipper's confirmation (CORE-VS-03).
- B4. P7 is the only part with a transmit-capable socket. Every other part, and every other First Mate component, uses a read-only path (CORE-DP-16, CORE-DP-17). P6 puts each alert message in a bounded queue and does not wait. P7 reads the queue on its own thread or process. The queue keeps one entry for each alarm ID. A new state of an alarm replaces its old entry, so the queue always holds the latest state of each alarm. When the queue has no free entry for a new alarm ID, P7 drops the entry with the lowest level and logs it. It never drops an alarm or emergency entry for a lower level. The queue size is [VERIFY]. A slow or failed transmission never delays the local alarm (ADR-0002).
- B4a. P7 has its own CAN interface. P1 uses a listen-only CAN interface. This is the only design in this file that meets CORE-DP-16 as written. One shared, transmit-capable interface for P1 and P7 does not meet CORE-DP-16, whatever a test shows. A shared interface needs a requirements pull request that changes CORE-DP-16 first (OQ-CS-2). The transmit code is in its own module, and the transmit guard (ADR-0002) covers that module.
- B5. Signal K is not an input to P3. Its data can go to P15 only. A difference is a finding, not an alarm input (ADR-0006). P15 finds a decoder defect only when Signal K decodes the raw frames itself (OQ-CS-8).
- B6. An alarm from third-party software enters P6 as an input event only. P6 owns its latch, escalation, silence, and sound (CORE-AB-18).
- B7. The replay interlock is structural. A CORE process starts in one mode: live or replay. A replay process does not open the sounder, the transmit socket, the live alarm-state journal, or the heartbeat output to P12. It does not feed the progress signal that P13 reads for live CORE. This is the proposal for CORE-REC-04. See OQ-CS-1.
- B8. Heartbeat from progress, not from a timer. Only a live process sends the heartbeat to P12. P6 of a live process sends a heartbeat to P12 only when one full cycle is complete in the period: P1 delivered frames or reported bus silence, P3 updated the ages, P5 evaluated each armed rule, and P6 processed the result. Frames from P10 do not count as progress for P12, and they do not feed the live progress signal of P13. A replay process can keep a progress signal for its own cycle. That signal stays inside the replay process. A hang or a deadlock in any of P1 to P6 of the live process stops the heartbeat. Then P12 sounds sounder 2. The period is [VERIFY] (OQ-CORE-4).
- B9. Alarm state has its own store. P6 writes each alarm state change to a small append-only alarm-state journal, on reserved storage that the recorder and the log cannot fill [STACK]. The journal has a size bound. At fixed points, P6 writes a snapshot of the current state of all alarms to a new journal file. Then it starts the new journal after the snapshot, and moves the old file to the log storage. If the move fails, for example when the log storage is full (AC-CS-12), the old file stays on the reserved storage. The journal bound counts that file, and the bound alarm covers it. P6 does not delete the file until the move works. The bound and the snapshot points are [VERIFY], for example every N entries and at each start. The bound must hold the snapshot of the largest expected alarm set plus a storm of changes [VERIFY]. A journal at its bound raises an alarm. Grouping (CORE-AB-11) does not reduce the entries, because each alarm keeps its own state. P6 starts the sound first. The sound never waits for a write. A failed journal write raises its own alarm, and the first alarm keeps sounding. At start, P6 rebuilds alarm state from the newest complete snapshot and the entries after it. An old file that is still on the reserved storage does not change the rebuild. The log gets a copy of each change for the audit. The journal wins if the two differ. See OQ-CS-4.
- B10. P6 watches the print service. P11 sends a status report at a fixed interval, and a result for each print. P6 knows the print schedule from the vessel state (CORE-PRN-11). No report from P11 within its interval, or no result for a scheduled print, raises the latched warning of CORE-PRN-18 in P6. P6 needs no help from P11 to do this. The interval is [VERIFY].

### 3.4 Rust rules for critical CORE

These rules come from ADR-0005. The exact lint set comes with the first CORE code.

- No `unwrap`, `expect`, or `panic` in P1 to P8 and P10. CI denies them with lints.
- `unsafe` code only in a short, reviewed list (for example the CAN socket).
- Every enum of states (vessel state, alarm state, value quality) has an exhaustive `match`. No catch-all arm in the alarm path.
- The `canboat` crate version is pinned. An update comes only in a reviewed pull request with a replay test on recorded data (ADR-0006).

## 4. Inputs

The maximum age and the plausibility range of most values depend on the vessel and its sensors. Those values go in the vessel profile (ADR-0011). CORE holds only the physical limits and the rule that derives a default. A rule must not arm while a value that it needs has no maximum age or range (CORE-DP-13 applies by analogy).

Candidate rule for a maximum age (OQ-CORE-4): three times the nominal transmit interval of the source PGN, and never less than 2 seconds [VERIFY]. The skipper can set a value for each value type in the vessel profile.

| Input | Source | Maximum age | Plausibility range | Behaviour when stale or invalid |
|---|---|---|---|---|
| Raw CAN frames | P1 (live) or P10 (replay) | Bus silence for more than 5 s is a fault [VERIFY] | Valid CAN frame; known PGN | No frames: sensor-loss alarm for every armed rule (CORE-AB-10). Unknown PGN: log and ignore. |
| Address claim (NAME) | Bus | Not applicable | Unique NAME | No NAME yet: reject the values of that address (CORE-DP-15). Two devices with one NAME: warning [VERIFY]. |
| Position, COG, SOG, GNSS time (one coupled group) | GNSS receivers, in priority order | Candidate rule above [VERIFY] | Latitude -90 to 90, longitude -180 to 180. SOG and position jump limits from the vessel profile [VERIFY]. | Stale or invalid: switch the whole group to the next source (CORE-DP-05), with an audible warning (CORE-DP-07). No source left: sensor-loss alarm. |
| Heading | Compass sources, in priority order | Candidate rule above [VERIFY] | 0 to 360 degrees | As position. |
| Depth | Depth sources, in priority order | Candidate rule above [VERIFY] | Range from the vessel profile. A fixed value from a source with no transducer is invalid (CORE-DP-09 example) [VERIFY: detection method]. | Flag. Sensor-loss alarm when a rule uses it. |
| Wind, barometer, battery state of charge, tank levels | Instruments, battery monitor, tank senders | Candidate rule above [VERIFY] | Ranges from the vessel profile | Flag. Sensor-loss alarm when a rule uses it. |
| AIS targets | AIS transceiver | Per target class [VERIFY] | Valid MMSI form; position as above | Drop the stale target from rules, and log it. A flood: OQ-CORE-3. |
| Monotonic clock | Host | Not applicable | Never goes back | Used for every age (CORE-DP-18). |
| System clock (UTC) | GNSS time or NTP | Not applicable | Difference from GNSS time below a limit [VERIFY] | Log each change of system time (CORE-DP-18). Flag a value whose sensor time and receive time differ by more than the limit. |
| Vessel geometry | Vessel profile | Not applicable | Present, positive, physical | A rule that needs a missing value does not arm, and CORE shows why (CORE-DP-13). |
| Skipper settings: priority lists, blocked sources, alarm settings, calibration | User interface through P14 | Not applicable | Schema-valid | Reject an invalid setting, and keep the old one. Confirm a valid change on screen at once (CORE-AB-12). |
| Acknowledge and silence requests | User interface through P14 | Not applicable | From a known device and role | Log who and when (CORE-PL-02). |
| Third-party alarms | Signal K or other software | Not applicable | Schema-valid | Input event to P6 only (CORE-AB-18). |
| Recorded files | `candump` files (ADR-0007) | Not applicable | Valid file; side file with clock state | Replay mode only (B7). |
| Printer status | Printer | Status poll interval [VERIFY] | Known status values | A fault or no answer: latched warning (CORE-PRN-18). |
| Host health: storage, temperature, heartbeat | Host and P12 | Not applicable | Limits [VERIFY] | Warning or alarm at three storage levels (CORE-REC-06). |

## 5. Outputs

| Output | Consumer | Alarm level | Stops when input is stale? |
|---|---|---|---|
| Values with provenance and quality flags | User interface, agent layer, comparison check, through P14 | Not an alarm | No. A stale value goes out with its flag. A consumer must not show it as valid (CORE-DP-10). |
| Alarm events and alarm state | User interface, agent layer, log, P7, P11 | Information, warning, alarm, emergency (CORE-AB-01) | No. A stale input raises an alarm (CORE-OUT-01). |
| Sounder 1 | Crew | Set by sound policy (CORE-AB-09) | No |
| Heartbeat | P12 watchdog | Not applicable | Stops when P6 stops. That is its purpose. |
| NMEA 2000 alert messages | Chart plotter and other displays on the bus | Mapped from the CORE level [VERIFY: mapping to the alert types] | No. Rate-limited. Off switch (ADR-0002). |
| "Can the boat wake me?" status | User interface | Each failed path is an alarm on the remaining paths (CORE-AB-07) | No |
| Vessel state and state-change proposals | User interface, every rule | Not an alarm | No |
| Log events | Display, print, audit, agent layer (CORE-LOG-01) | Not applicable | No. The log records the flags. |
| Raw recordings | Replay, tests, evals | Not applicable | No |
| Paper packs | Crew binder | Print faults: latched warning (CORE-PRN-18) | A stale value prints with its flag or as a blank with the reason (CORE-PRN-05) |
| Exports: PDF, CSV, GPX | Skipper | Not applicable | Not applicable |
| Data values to other equipment | None now | Not applicable | Yes (CORE-OUT-01). CORE sends no data values now. ADR-0002 permits alert messages only. |

## 6. Logic split

- Deterministic code owns: all decode, provenance, flags, source selection, vessel state, every rule, every alarm and its latch, escalation, silence and sound, every transmission, every log entry, every print, every self-test.
- The agent layer can: read values, alarms, and the log through P14. Explain an alarm. Suggest a probable root cause for a group of alarms (CORE-AB-11). Propose a vessel state change for the skipper to confirm (CORE-VS-03). Write text with the "generated" label (CORE-LOG-05).
- The agent layer must not: acknowledge, silence, clear, raise, or group away an alarm. Change a setting, a priority, or the vessel state. Write a sensor reading that CORE did not record (CORE-LOG-04). Put text in a fix record (CORE-PRN-09). Run in the CORE process.
- Every alarm test passes with the agent layer off (CORE-AB-13, AC-CORE-5).

## 7. Failure modes

| Failure | Effect | Detection | Response |
|---|---|---|---|
| CAN interface stops, or the bus goes "bus off" | No new values | Bus silence timer; CAN error counters | Sensor-loss alarm for each armed rule (CORE-AB-10). Log. |
| A bus device restarts and claims a new address | Values move to a new address | Address claim tracking in P2 | Map by NAME, not address (CORE-DP-03). No gap in identity. |
| A second device claims an address whose holder still sends | Two devices send at one address; values jump | A fresh value from the holder at the time of the claim, and no new claim of the holder (assumption E1, issue 99) | Mark the address ambiguous. Reject each value, with its own counter. Only evidence ends it: "cannot claim" or a move by one device, or a new claim of the holder (CORE-DP-03). A silent holder loses the address after the contest window. |
| Values arrive before the address claim | Source unknown | P2 has no NAME for the address | Reject the values (CORE-DP-15). |
| A source floods the bus | P1 or P2 overload; other values are late | Frame rate for each source above a threshold [VERIFY] | OQ-CORE-3. Never drop a source that an armed rule uses without an alarm. |
| GNSS source stops or jumps | Wrong position | Age and plausibility in P3 | Switch the coupled group (CORE-DP-05). Audible warning (CORE-DP-07). |
| Sources flap between good and bad | Many failovers | Failover count in a period | Return to the preferred source only after the stable period (CORE-DP-06). Log each failover. |
| System clock jumps | A stale value looks fresh | P3 uses the monotonic clock only (CORE-DP-18) | Log the change. Flag values with a large sensor time difference. |
| Decoder defect or a `canboat` crate change | Wrong values | Replay tests on recorded data; the Signal K comparison check | Pin the crate. Update only through a reviewed pull request (ADR-0006). |
| Hang, deadlock, or stalled queue in P1 to P6 of live CORE | No rule runs. No alarm can fire. The process stays alive. | The live progress heartbeat stops, because it needs a full cycle of P1 to P6 (B8). P12 and P13 both read it. A replay process cannot keep this heartbeat alive. | P12 sounds sounder 2. P13 stops and restarts live CORE on the missing progress signal, not on process exit. CORE logs the gap. |
| Rust panic or crash in CORE | All CORE stops | P13 supervisor; P12 watchdog | P12 sounds sounder 2. P13 restarts CORE. CORE logs the gap. Alarm state comes back (CORE-AB-17). |
| Alarm-state journal is damaged at restart | Alarms lost | Integrity check at start [STACK] | Raise an alarm. Treat every armed rule as unknown until its inputs are fresh. |
| Alarm-state journal write fails | An alarm may not come back after a restart | Write error in P6 | The first alarm keeps sounding. Raise a separate alarm (B9). |
| Host power loss | All CORE stops | P12 on its own power [VERIFY] | Sounder 2 within the watchdog time (AC-CORE-2). |
| Sounder 1 fails | No local sound from the host | Self-test at start and at a fixed interval (CORE-AB-07) | Alarm on the remaining paths. Status shows the fault (CORE-AB-06). |
| Watchdog or sounder 2 fails | No path when the host stops | Self-test [VERIFY: method for a hardware path] | Alarm on the remaining paths. |
| Alert transmission fails | The chart plotter does not show the alarm | P7 send error, or no echo on the bus [VERIFY] | Log it. The local alarm continues with no delay (ADR-0002). |
| P7 sends too much, or its transmissions do not complete | Bus load; a full transmit queue | Rate limit and queue level in P7 | Drop the oldest message and log it. P6 never waits for P7 (B4). |
| Signal K or another program transmits | Unknown messages on the bus | Read-only path test (CORE-DP-16); unknown NAME on the bus from the First Mate host [VERIFY] | Hard rule 2. Fix the configuration. Not a CORE runtime response. |
| Replay leaks into live | False or missed alarms. A replay process can hide a stopped live CORE from P12 and P13. | B7 structure; AC-CORE-4; AC-CS-15 | Structural. A replay process cannot reach the sounder, the transmitter, the heartbeat output to P12, or the live progress signal of P13. |
| Wrong vessel state | A rule is off when it must be on | State shown with the rules it turns off (CORE-VS-04) | The agent and the rules cannot change state alone (CORE-VS-03). |
| Missing geometry value | A rule cannot work | P5 arm check | The rule does not arm. CORE shows why (CORE-DP-13). |
| Inert configuration: a setting is saved but no rule uses it | An alarm never fires | AC-CORE-1 fault injection; seeded defect SD-01 | Each armed rule declares its inputs. A test exercises each one. |
| A new display starts with sound off | Missed alarm | Seeded defect SD-03 | Sound policy is central (CORE-AB-09). |
| Language model or agent layer down | No explanations | Agent health in the status | No effect on alarms (CORE-AB-13). |
| Third-party software clears an alarm | Alarm lost | B6 | P6 ignores a clear from outside (CORE-AB-18). |
| Storage fills, or the SSD fails | Recording and log stop | Three storage levels; write errors (CORE-REC-06) | Warnings, then an alarm. The alarm path does not need a log write to sound. Alarm state stays in its reserved journal (B9). An SSD failure can remove the journal too [VERIFY: storage design, OQ-CS-4]. |
| Print service (P11) crashes or hangs | No printer state, no prints. The crew trusts an old binder. | P6 sees no P11 report, or no result for a scheduled print (B10) | Latched warning from P6 (CORE-PRN-18). |
| Printer fault, no paper, no printer | No paper record | Printer status; missed scheduled print | Latched warning (CORE-PRN-18). No effect on alarms (CORE-PRN-16, AC-CORE-9). |
| An update breaks CORE | Any of the above | Verify before install; replay tests | Pin and roll back (CORE-PL-01). No install underway without consent. |

## 8. Evals and floors

CORE has no model. Its evals are deterministic tests. A failure is a defect, not a drop in a score. So this file proposes a floor of 100% for each deterministic suite. The requirements set 100% only for AC-CORE-1. The other floors are proposals [VERIFY] until the skipper answers OQ-CORE-8.

| Eval | Data set | Floor | Frozen? |
|---|---|---|---|
| Fault injection: stop, stale, implausible for each input of each armed rule (AC-CORE-1) | Generated cases from the rule input declarations | 100% | Grows with each rule. A case is never removed without the skipper. |
| Seeded-defect suite (AC-CORE-6) | SD-01 to SD-10, the cases that apply to CORE | 100% | Yes |
| Replay regression | Cuts from the raw recordings (`eval/`), labelled with the source file | 100% match to the stored expected events | Yes, per crate version. A change needs a reviewed pull request. |
| Replay interlock (AC-CORE-4) | Replay with a live alarm bus present | 100%: no replayed value reaches it | Yes |
| Model off (AC-CORE-5) | All alarm tests with the agent layer off | 100% | Yes |
| Restart persistence (AC-CS-3, AC-CS-12, AC-CS-13) | Each alarm state, then a restart; also with full storage | 100% | Yes |
| Hang detection (AC-CS-10) | A stall injected in each of P1 to P6 | 100% | Yes |
| Transmit allowlist, isolation, and queue (AC-CS-2, AC-CS-14) | Every code path of P7; a blocked transmit | 100%: no message outside the allowlist, no delay to the local alarm | Yes |
| 30 nights aboard (AC-CORE-7) | Live use with the alarm bus armed | Zero missed events. False-alarm limit: OQ-CORE-5 [VERIFY]. | Not applicable |

## 9. Silent Drift signals

CORE can drift too. A sounder can stop. A source can go quiet. A rule can become inert. The signals below go in the log and in a weekly summary [VERIFY: period].

- Online proxy metrics:
  - Self-test result and age for each alarm path (CORE-AB-06, CORE-AB-07).
  - Count of stale and invalid values, by source, each day.
  - Count of failovers, by value group, each day.
  - Count of values rejected for no NAME (CORE-DP-15).
  - Difference rate between CORE values and Signal K values (ADR-0006). A rise is a finding.
  - Frames per hour in the recorder, against a baseline for each vessel state [VERIFY].
  - Print success rate, and the age of the last print of each pack (CORE-PRN-20).
  - Time from alarm to acknowledgement.
- Override rate:
  - Silences per alarm type each night, and acknowledgements with no action.
  - Changes to alarm settings, and source blocks.
  - A rising rate means that the crew trusts an alarm less. Review it before AW and HL build on CORE.
- Shadow-mode plan:
  1. Replay only: CORE runs on recorded files. No sounder. Evals in section 8 pass.
  2. Live shadow: CORE runs on the live bus. It logs alarms and shows them, but it is not yet the crew's alarm path. The existing alarms on the boat stay in use. Compare each CORE alarm with them.
  3. Armed: CORE alarms sound. AC-CORE-7 (30 nights) starts.
  - The skipper decides each step. The plan applies to each new rule, also for AW and HL.

## 10. Acceptance criteria

From the requirements: AC-CORE-1 to AC-CORE-13. They apply as written.

Proposed new criteria. Each needs a requirements pull request before it binds.

- AC-CS-1. Read-only proof: for each First Mate component that only reads, run the test in `tools/bus-recorder/RUNBOOK.md` part 4. No frame from it reaches the bus (CORE-DP-16).
- AC-CS-2. Transmit allowlist: a test drives every P7 code path. P7 sends only allowlisted messages. With the off switch set, P7 sends nothing, and the local alarm still sounds. With the transmit path blocked (for example no node acknowledges), the local alarm sounds with no added delay [VERIFY: delay limit] (ADR-0002, CORE-DP-17).
- AC-CS-3. Restart: for each alarm state (active, silenced, cleared not acknowledged), stop CORE and start it again. Each alarm comes back in the same state (CORE-AB-17).
- AC-CS-4. Clock jump: move the system time forward and back by one hour while values flow. No stale value becomes fresh. CORE logs each change (CORE-DP-18).
- AC-CS-5. Coupled failover: stop the preferred GNSS source. Position, COG, SOG, and GNSS time all switch to one source together, with an audible warning (CORE-DP-05, CORE-DP-07).
- AC-CS-6. Third-party clear: a third-party alarm raises a CORE alarm. The third party then clears it. The CORE alarm stays latched until a person acknowledges it (CORE-AB-18).
- AC-CS-7. No NAME: values from an address with no address claim do not reach P3 (CORE-DP-15).
- AC-CS-8. Lints: CI fails on `unwrap`, `expect`, or `panic` in the alarm path, and on `unsafe` outside the reviewed list (ADR-0005).
- AC-CS-9. Replay flag: in replay, the flag reaches every display, log entry, print, and agent output (CORE-REC-03). No fix record prints (CORE-PRN-06).
- AC-CS-10. Hang: stop progress in each of P1 to P6 in turn, with the process still alive. The heartbeat stops, and sounder 2 sounds within the watchdog time. P13 restarts CORE, and the alarm state comes back (B8, B9, CORE-AB-05).
- AC-CS-11. Print service silent: stop P11. P6 raises the latched print warning within the report interval [VERIFY] (B10, CORE-PRN-18).
- AC-CS-12. Full storage: fill the log and recorder storage, then raise an alarm and restart CORE. The alarm sounds at once and comes back after the restart (B9, CORE-AB-17).
- AC-CS-13. Journal bound: raise and clear one alarm many times, past the snapshot point. The journal stays inside its bound. After a restart, each alarm comes back in its latest state (B9).
- AC-CS-14. Transmit queue: fill the P7 queue with lower-level entries, then raise an emergency. The emergency entry stays in the queue. A new state of one alarm replaces its old entry (B4).
- AC-CS-15. Replay heartbeat, in two parts. Part 1: hold live CORE stopped, so that P13 cannot start it. Run a replay process on the same host. The replay process completes its cycles for the full watchdog time. Sounder 2 sounds within the watchdog time [VERIFY] (B7, B8, CORE-AB-04, CORE-AB-05, OQ-CORE-4). Part 2: P13 runs. Stall live CORE with the process alive, while the replay process runs. The replay process completes its cycles for longer than the restart limit of P13 [VERIFY]. P13 restarts live CORE within that limit, while the replay process is still running.

## 11. Build order

This maps the parts to the roadmap phases. It is a proposal for the roadmap review.

| Phase (roadmap) | Parts | Evidence |
|---|---|---|
| Thin slice (roadmap section 2) | P10, P2, P3, P5, P6 on recorded files: one value, one staleness rule, one latched alarm | Replay test of a latched sensor-loss alarm |
| 2. CORE data plane | P1, P2, P3, P10, P13 | AC-CS-1, AC-CS-4, AC-CS-5, AC-CS-7 |
| 3. CORE alarm bus | P4, P5, P6, P12, P7 (after OQ-CORE-1) | AC-CORE-1 to AC-CORE-6, AC-CS-2, AC-CS-3, AC-CS-6, AC-CS-8, AC-CS-10, AC-CS-12 to AC-CS-15 |
| 4. CORE logbook and paper record | P8, P11, P15 | AC-CORE-8 to AC-CORE-13, AC-CS-9, AC-CS-11 |

WARNING: The first code that can raise an alarm needs the skipper's LGTM (`AGENTS.md` section 5). So does CORE before it becomes critical, and each change to it after that.

## 12. Open questions

Open questions from the requirements that block parts of this specification:

| Question | Blocks |
|---|---|
| OQ-CORE-1: allowlist and address-claim messages | P7. CORE cannot transmit until a new ADR settles it. |
| OQ-CORE-2: definition of "safety alarm" | P6 latch, escalation, and silence rules |
| OQ-CORE-3: flood threshold and response | P1 and P2 protection |
| OQ-CORE-4: watchdog time, self-test interval, maximum silence, maximum ages | P3, P6, P12. This file proposes a rule for maximum ages (section 4). |
| OQ-CORE-5: pass limits for 30 nights | AC-CORE-7 |
| OQ-CORE-7: last escalation step with no internet | P6 escalation |
| OQ-CORE-8: floors for CORE | Section 8 proposes 100% for deterministic suites. |

New questions from this specification. Decision: skipper, unless marked [STACK].

- OQ-CS-1. Is the structural interlock in B7 (one mode for each process start) the design for CORE-REC-04? Recommendation: yes. A flag that a running process checks is weaker, because a defect can skip the check.
- OQ-CS-2. Does P7 use a second CAN interface, or the same interface as P1? This file uses a second interface (B4a), because only that meets CORE-DP-16 as written. It costs one more device. A shared interface needs a change to CORE-DP-16 in a requirements pull request first. Recommendation: a second interface. [STACK] It depends on the CORE host.
- OQ-CS-3. ADR-0005 does not list the print service as critical CORE, so it is Python. The fix record holds positions, and SD-04 (western longitude printed as south) is a print defect. Recommendation: P8 produces the fix record content in Rust, with its hemisphere letters. P11 only lays it out and prints it.
- OQ-CS-4. Where does the alarm state live across a restart (CORE-AB-17)? Recommendation: a small append-only alarm-state journal on reserved storage (B9). The log keeps a copy for the audit, and the journal wins if they differ. A rebuild from the log alone fails when the log storage is full. Open: a second storage device for the journal, so that one SSD failure does not remove both [STACK].
- OQ-CS-5. Must the alarm path sound when storage is full? Recommendation: yes. P6 sounds first and writes the journal after (B9). A journal write failure is a separate alarm. This works with OQ-CS-4 because the journal has reserved space.
- OQ-CS-6. Which hardware is P12 (watchdog and sounder 2), and what powers it? [STACK] [ABOARD] It must not share a single point of failure with the host power.
- OQ-CS-7. How does P7 map the four CORE levels to the NMEA 2000 alert types and priorities? [VERIFY] Confirm what the chart plotter shows and sounds for each (ADR-0002, [ABOARD] test).
- OQ-CS-8. How does Signal K get data: a listen-only CAN interface, the recorder files, or a feed from P14? [STACK] (ADR-0006). A feed from P14 removes the independence of P15: Signal K then shows CORE values, and the check finds no decoder defect. Recommendation: a listen-only interface or the recorder files.
- OQ-CS-9. Is the candidate rule for maximum ages in section 4 (three times the nominal interval, minimum 2 seconds) a good starting point? [VERIFY] Check the nominal intervals of the PGNs on the bus with the first captures.
- OQ-CS-10. Are the parts in section 3.1 one Rust process or several? Recommendation: one process for P1 to P6 and P8 first, with P7 on its own thread or process (B4), and P9, P11, and P15 separate. Split later only for a measured reason (principles, item 15).
