# ADR-0006: Data plane: Signal K or own decoder

Status: Accepted
Date: 2026-11-21
Door: One-way
Requirements: CORE-DP-01 to CORE-DP-14, CORE-REC-01 to CORE-REC-06
Depends on: ADR-0005, ADR-0007
Issue: #28
Rule: CORE decodes NMEA 2000 itself from raw CAN frames, in Rust, with the canboat crate at a pinned version. Signal K runs beside CORE for displays and integrations only. Never put Signal K in the alarm path, and never let it transmit on the bus.

## Context

CORE needs NMEA 2000 decode, source tracking by announced identity, per-value provenance, source priority, staleness, and plausibility checks.

Signal K is an open-source marine data server. iNav4U Zora ships on Signal K (Zora teardown, source 233). Signal K has a large plugin ecosystem and Victron integration. [VERIFY] Confirm how Signal K keeps sensor time, source identity, and quality per value. The teardown found that Zora discards sender timestamps. It does not say if that is a Signal K limit or a Zora limit.

canboat is an open-source NMEA 2000 decoder with a PGN database. Signal K uses a JavaScript port of it. [VERIFY] Confirm the current state of each project.

## Options

### Option A: Signal K is the data plane, and CORE runs as Signal K plugins

- Advantages: least code. Proven in a shipping product.
- Disadvantages: the alarm path depends on a large server that this project does not control. Updates to Signal K can change behaviour. Provenance may not meet CORE-DP-02.

### Option B: Signal K is an input adapter only. CORE is a separate process.

- Signal K decodes and serves data. CORE reads from it, adds its own provenance, staleness, and priority rules, and owns the alarm bus.
- Advantages: reuse of decode and integrations. CORE stays small and under project control.
- Disadvantages: two processes. CORE depends on Signal K for data, so a Signal K fault is a data-loss fault that CORE must detect (CORE-AB-10).

### Option C: own decoder from raw CAN, with the canboat PGN database

- Advantages: full control of provenance from the first byte. No large dependency in the safety path.
- Disadvantages: more code. Integrations (Victron and others) are separate work.

### Option D: Option C for CORE, and Signal K in parallel for non-safety uses

- Signal K runs beside CORE for dashboards, plugins, and experiments. It is not in the CORE path.
- Advantages: control in the safety path, ecosystem outside it.
- Disadvantages: two decoders that can disagree. Needs a comparison check.

## Findings

From the Signal K gap analysis (`docs/research/signalk-gap-analysis.md`, 13 Dec 2026) and an effort estimate (project chat, 15 Dec 2026):

1. **Option A is not possible.** ADR-0005 puts the alarm path in Rust. A Signal K plugin is TypeScript.
2. **Signal K loses sensor time.** Signal K keeps one timestamp per update. For NMEA 2000 it is the receive time. There is no quality field for each value. So Option B cannot meet CORE-DP-02 unless CORE also reads the raw frames. Signal K playback puts a new time on replayed data, so replay tests in Option B are less deterministic.
3. **Signal K updates are frequent and have security fixes.** The effort estimate counted 8 releases in 3 months and 14 CVEs in 2026 [VERIFY] (sources in the gap analysis, section 9). In Option A or B, each update needs a new test of the data path.
4. **canboat has a Rust crate.** The `canboat` crate on crates.io: Apache-2.0, version 10.0.0 of 17 Nov 2026. It decodes and encodes about 650 PGNs [VERIFY] (the effort estimate; the version, date and licence were checked on crates.io on 15 Dec 2026). It is young: first published 23 Sep 2026, and versions 8 to 10 came out in two months. This makes Options C and D much less work than the context above assumes.
5. **Effort.** Rough ranges in skipper hours, not from a measured baseline [VERIFY]. Scope: the data plane and the alarm bus, up to the acceptance tests AC-CORE-1 to AC-CORE-6.

| Option | Extra hours on top of the common work | Upkeep | Main risks |
|---|---|---|---|
| Common work, all options (alarm latch, escalation, sounders, watchdog, provenance, replay interlock, fault injection) | 100 to 170 h | | |
| A: CORE as Signal K plugins | +20 to 40 h | High | Not possible under ADR-0005. Cannot meet CORE-DP-02 without a fork. Alarms do not survive a restart. |
| B: Signal K as input adapter | +30 to 50 h | Medium | Sensor time lost. Less deterministic replay. CORE must detect a Signal K stall. |
| C: own Rust decoder (canboat crate) | +35 to 60 h | Low | Address-claim table and PGN mapping are project code. Young crate. Each integration (Victron, NMEA 0183, displays) adds about 10 to 25 h. |
| D: C, plus Signal K beside it | C +15 to 30 h | Low to medium | A comparison check between the two decoders. Signal K must not transmit. |

The option changes the total effort by about 15% or less. The large costs are the same in each option.

## Recommendation before the decision

The draft said: start Signal K on the first day aboard to learn the bus, and decide after the first bus captures (Q-08, Q-09). The skipper decided before the captures.

## Decision

Option D. The skipper decided this in the project chat on 2026-12-15: "Add the findings to ADR-6 then chose D".

- CORE reads raw CAN frames and decodes them in Rust with the `canboat` crate (ADR-0005). CORE adds provenance from the first byte (CORE-DP-02).
- Signal K runs beside CORE for displays, history, and integrations (for example Victron and NMEA 0183). It is not in the CORE path.

Reasons:

1. Full provenance from the first byte. Sensor time is kept.
2. Replay tests and live operation use the same code and the same raw `candump` frames that the recorder writes (ADR-0007).
3. No large server that this project does not control is in the alarm path.
4. The Signal K ecosystem gives displays and integrations at low cost.
5. The canboat crate removes most of the decode work that made Options C and D expensive.

## Consequences

What becomes easier:

- CORE-DP-02 provenance and deterministic replay.
- A Signal K update cannot change alarm behaviour.

What becomes harder. These are real costs:

- **Two decoders can disagree.** Add a comparison check between CORE values and Signal K values. A difference is a finding, not an alarm input.
- **Signal K must not transmit.** Signal K and canboatjs can claim an NMEA 2000 address and send PGNs, also the proprietary Raymarine alarm PGN 65288 (gap analysis, section 5.1). Connect Signal K in a listen-only mode, or feed it from CORE or the recorder, never with a transmit path. The exact method is open [STACK]. The recorder runbook already forbids Signal K on the recorder host.
- **Young crate.** Pin the `canboat` crate version. Update it only in a reviewed pull request with a replay test on recorded data. If the crate stops, the fallback is code generated from the canboat PGN database.
- **Project code in the decode path.** The address-claim table, the source identity, and the PGN-to-value mapping are project code in Rust. The skipper must review it (ADR-0005, hard rule 9).
- **Integrations for CORE.** A value that CORE needs from a non-NMEA 2000 source (for example Victron) needs its own CORE adapter with provenance. Signal K data is not a CORE input.
- **Signal K security.** Signal K needs updates for security fixes. Keep it on a path where a fault cannot reach the alarm path (CORE-AB-10, CORE-AB-13).
- The gap analysis open items (source failover, Stale Data Detection timing) now matter only for the Signal K displays, not for CORE.

## Review

- Independent reviewer (model and date): none. The skipper's LGTM replaces the independent review (AGENTS.md section 5).
- Skipper decision: Dan, project chat, 2026-12-15 ("Add the findings to ADR-6 then chose D"). The skipper's LGTM on the pull request is the acceptance.
- Findings and responses: none.
