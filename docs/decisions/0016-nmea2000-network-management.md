# ADR-0016: NMEA 2000 network management messages for the alert path

Status: Proposed
Date: 2026-12-15
Door: One-way. First Mate writes to a shared safety bus.
Requirements: DEC-001, CORE-AB-04, CORE-AB-15, CORE-AB-18, CORE-DP-03, CORE-DP-16, OQ-CORE-1
Depends on: ADR-0002, ADR-0005, ADR-0006
Supersedes: ADR-0002, whichever option the skipper accepts. Each option changes the ADR-0002 exception. The skipper's LGTM on the acceptance pull request also sets ADR-0002 to "Superseded by ADR-0016".
Rule: Draft, not in force. It depends on the option. Example for Option B: Transmit only the PGNs in the allowlist of this ADR, from one transmit module. Send PGN 126208 only as an acknowledgement, never as a command or a request.

## Context

ADR-0002 (Accepted) permits First Mate to transmit alarm messages on the NMEA 2000 bus. Two of its limits conflict (requirements audit A-C1, OQ-CORE-1):

1. "First Mate transmits only standard alert messages."
2. "First Mate uses its own device identity on the bus."

A device that transmits on NMEA 2000 must claim an address (ISO Address Claim, PGN 60928). It must answer ISO Requests (PGN 59904) for its address claim and other data. Devices also send Product Information (PGN 126996). These are network management messages, not alert messages. So limit 2 needs messages that limit 1 forbids.

Hard rule 5 forbids an edit to ADR-0002. This ADR is the new decision. If the skipper accepts it, it supersedes ADR-0002. It keeps every other limit of ADR-0002.

This is a draft for the skipper. It chooses nothing.

### Facts

- The NMEA 2000 standard is not public. The PGN lists below come from vendor manuals, not from the standard. The list of PGNs that a certified device must support is [VERIFY].
- Raymarine lists these administration PGNs on its displays: 59392 ISO Acknowledgement, 59904 ISO Request, 60928 ISO Address Claim, 126208 group function (command, request, acknowledge), 126464 PGN List, 126993 Heartbeat, 126996 Product Information, 126998 Configuration Information ([Raymarine supported PGNs](https://docs.raymarine.com/87465/en-US/latest/SupportedNMEA2000PGNs-374CE059.html)). This list is partial: the page also lists 65240 and the transport PGNs. Garmin manuals list a similar set [VERIFY: the Garmin page found during research did not load for the reviewer].
- Raymarine LightHouse shows NMEA 2000 alerts from third-party devices: PGN 126983 (Alert) and PGN 126985 (Alert Text). The display responds with PGN 126984 (Alert Response). Alerts that use pre-defined alert codes are not supported. The page says the display "requires LightHouse v4.8.164 or later" ([Raymarine alarm sources](https://docs.raymarine.com/81406/en-US/latest/NMEA2000Alerts-33B254EE.html)). [VERIFY] Confirm for the software version on the Axiom aboard. [ABOARD] Test it.
- So the alert PGNs that First Mate transmits can be narrower than the ADR-0002 candidate range (126983 to 126988): 126983 and 126985. First Mate receives 126984, and does not send it.
- PGN 126208 is on the forbidden list in `tools/check_docs.py` (a text tripwire). It carries commands and requests, and also the acknowledgement of a command. A device that ignores a group function request is not fully compliant [VERIFY].
- The Signal K gap analysis (PR #62, section 5.1) found that Signal K transmits address claims and instance commands by default on a CAN interface. CORE-DP-16 now requires read-only paths for read-only components.

### Points that apply to every option that transmits

- One transmit module owns the transmit path. No other code opens the CAN interface for writes. CI checks this [STACK].
- The receive path stays listen-only (CORE-DP-16). Two CAN channels make this simple: one listen-only, one for transmit. The CORE host decides this (ADR-0014, Proposed).
- A crew acknowledgement on the Axiom arrives as PGN 126984. It is only an input to the alarm bus (CORE-AB-18). The skipper decides if it can acknowledge a First Mate alarm. It must not clear one. [Open question below.]
- The ADR-0002 limits stay: own device identity, a rate limit [VERIFY: set after a bus load test], one switch that turns off all transmission with a log entry, and a transmit failure never stops or delays the local alarm.

## Options

### Option A: Minimum set from the audit

Allowlist: 126983 and 126985 (alerts), plus 60928 (address claim), answers to 59904 (ISO Request) for 60928 and 126996, and 126996 (Product Information). No other PGN.

- Advantages: the smallest change to ADR-0002. Easy to review. The requirements audit (OQ-CORE-1) recommends it.
- Disadvantages: the device does not answer other requests with a NACK (59392), sends no heartbeat (126993), and gives no PGN list (126464). Some displays or network tools can show it as faulty, or drop it [VERIFY].
- Risks: a display ignores alerts from a device that looks non-compliant. Only a test aboard shows this [ABOARD].

### Option B: Full network management set, acknowledge-only for group functions

Allowlist: Option A, plus 59392 (ISO Acknowledgement, to NACK an unsupported request), 126464 (PGN List), 126993 (Heartbeat), and 126208 only with the "acknowledge" function code, to refuse each command and request.

- Advantages: closest to a well-behaved device [VERIFY]. Other devices and tools see a normal node. A command to First Mate gets a clear "not supported" answer.
- Disadvantages: more transmit code. PGN 126208 must leave the forbidden list, with a narrower check: the function code must be "acknowledge". A text tripwire cannot check a function code. The check must move into the Rust transmit module and its tests.
- Risks: a defect in the 126208 encoder sends a command or a request in place of an acknowledgement. This is the failure that hard rule 2 exists to prevent. It needs a seeded-defect test and a bus capture test.

### Option C: A certified third-party device sends the alerts

First Mate code never transmits on the bus. First Mate drives a certified NMEA 2000 device (for example through a relay contact or a serial link), and that device sends the alerts. The device handles its own address claim and network management [VERIFY: which products exist, and how many alert levels and texts they carry].

- Advantages: no First Mate code writes to the bus. Hard rule 2 holds with no exception in code. The certified device carries the compliance risk.
- Disadvantages: extra hardware and wiring. Alert text and levels can be fixed or few. The device is one more failure point in the Axiom path. A new ADR must also change hard rule 2 text and the CI guard, because the exception moves out of code.
- Risks: the product goes out of production. The relay contact fails, and nothing notices, unless CORE reads back the device state.

### Option D: Option A now, Option B after a bus test

Accept Option A. Add the Option B messages only if a bus capture or an aboard test shows that a display or tool rejects the device.

- Advantages: least code first. Evidence decides the rest.
- Disadvantages: two acceptance steps, each with an LGTM. The test needs the transmit path and the Axiom aboard.
- Risks: the first test passes, but a later display update rejects the device. A test after each Axiom update covers this.

### Option E: No bus transmission

Remove the exception. First Mate becomes fully read-only on the bus. The Axiom alarm path is lost.

- Advantages: no write to the shared safety bus. The simplest rule. No conflict.
- Disadvantages: the crew loses an alarm path that First Mate does not control (ADR-0002 context). This is not one of the two sounders (CORE-AB-04), so the requirements still hold. It reduces redundancy.
- Risks: low for the bus. Medium for alarm coverage.

## Comparison

Ratings are the author's judgement. Nobody measured them.

| Criterion | A: Minimum | B: Full set | C: Certified device | D: A, then B on evidence | E: No transmit |
|---|---|---|---|---|---|
| First Mate code that writes to the bus | Small | Medium | None | Small, then medium | None |
| Device looks compliant to others [VERIFY] | Partly | Mostly | Yes | Partly, then mostly | Not applicable |
| Risk of a command sent by a defect | Low | Medium (126208) | None in code | Low, then medium | None |
| CI guard change | Allowlist grows | Allowlist grows, 126208 check in code | Hard rule 2 text changes | As A, then as B | Guard becomes "no transmit" |
| Extra hardware | No | No | Yes | No | No |
| Keeps the Axiom alarm path | Yes, if Axiom accepts it [ABOARD] | Yes | Yes, with device limits | Yes | No |

## Points for the decision

This ADR makes no recommendation. The skipper chooses. The points below are the author's view. They are not a recommendation, and an option that a point names is not a choice.

1. The conflict in ADR-0002 must close before any transmit code is written. Until then, no option is in force, and the CI tripwire stays as it is.
2. The real trade is code risk against compliance. Option B is more compliant but puts PGN 126208 in First Mate code. Option C removes transmit code but adds hardware.
3. Only a test aboard shows what the Axiom accepts [ABOARD]. Option D uses that test.
4. This ADR does not need to decide soon. The alarm bus works with its two sounders without it. It must be decided before roadmap phase 3 (the alarm bus) transmits on the bus.

## Questions for the skipper

1. Do you accept PGN 126208 in First Mate code, as an acknowledgement only (Option B)?
2. Do you prefer extra hardware (Option C) to any network management code?
3. Can an acknowledgement on the Axiom (PGN 126984) acknowledge a First Mate alarm? Or must the crew acknowledge on a First Mate screen? It must never clear a First Mate alarm (CORE-AB-18).
4. Do you keep the Axiom alarm path at all (Option E)?

## Decision

Open. The skipper decides.

## Consequences

To fill in after the decision.

For every option:

- ADR-0002 becomes "Superseded by ADR-0016" in the acceptance pull request.
- `tools/check_docs.py`: the forbidden list and the `LEGACY_RULES` entry for 0002 change to match the option. That change is in `tools/`, so it is a "larger" change for review (AGENTS.md section 5).
- Requirements: OQ-CORE-1 closes. Section 2 (DEC-001) points to this ADR.

For each option where First Mate code transmits (A, B, D):

- The seeded-defect catalogue gets a case: the transmit module tries to send a PGN that is not on the allowlist, and the test must see the block.

## Review

- Independent reviewer (model and date): not yet.
- Findings and responses: not yet.
