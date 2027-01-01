# ADR-0016: NMEA 2000 network management messages for the alert path

Status: Accepted
Date: 2026-12-15
Door: One-way. First Mate writes to a shared safety bus.
Requirements: DEC-001, CORE-AB-04, CORE-AB-15, CORE-AB-18, CORE-DP-03, CORE-DP-16, OQ-CORE-1
Depends on: ADR-0005, ADR-0006
Supersedes: ADR-0002
Rule: Transmit only the PGNs in the allowlist of this ADR, from one transmit module. Send no PGN 126208, 126984, or 126986. A failure to transmit on the bus must not stop or delay the local alarm.

## Context

ADR-0002 (Accepted) permits First Mate to transmit alarm messages on the NMEA 2000 bus. Two of its limits conflict (requirements audit A-C1, OQ-CORE-1):

1. "First Mate transmits only standard alert messages."
2. "First Mate uses its own device identity on the bus."

A device that transmits on NMEA 2000 must claim an address (ISO Address Claim, PGN 60928). It must answer ISO Requests (PGN 59904) for its address claim and other data. Devices also send Product Information (PGN 126996). These are network management messages, not alert messages. So limit 2 needs messages that limit 1 forbids.

Hard rule 5 forbids an edit to ADR-0002, except the status change that this ADR needs. This ADR is the new decision. It supersedes ADR-0002. It keeps every other limit of ADR-0002.

The skipper chose the PGN list in issue #84 on 15 Dec 2026: "Agree on 2. Create the ADR and LGTM". This ADR records that list. It is in force only after the skipper's LGTM on the acceptance pull request and the merge.

### Facts

- The NMEA 2000 standard is not public. The PGN lists below come from vendor manuals, not from the standard. The list of PGNs that a certified device must support is [VERIFY].
- A Raymarine installation manual for a wind transducer lists these administration PGNs: 59392 ISO Acknowledgement, 59904 ISO Request, 60928 ISO Address Claim, 126208 group function (command, request, acknowledge), 126464 PGN List, 126993 Heartbeat, 126996 Product Information, 126998 Configuration Information ([Raymarine 87465](https://docs.raymarine.com/87465/en-US/latest/SupportedNMEA2000PGNs-374CE059.html)). The page is "RSW-Wired Short Arm Smart Wind Transducer Installation Instructions", Rev 6. It is not a display list. This list is partial: the page also lists 65240 and the transport PGNs. Garmin manuals list a similar set [VERIFY: the Garmin page found during research did not load for the reviewer].
- Raymarine LightHouse shows NMEA 2000 alerts from third-party devices: PGN 126983 (Alert) and PGN 126985 (Alert Text). The display responds with PGN 126984 (Alert Response). Alerts that use pre-defined alert codes are not supported. The page says the display "requires LightHouse v4.8.164 or later" ([Raymarine alarm sources](https://docs.raymarine.com/81406/en-US/latest/NMEA2000Alerts-33B254EE.html)). [VERIFY] Confirm for the software version on the Axiom aboard. [ABOARD] Test it.
- So the alert PGNs that First Mate transmits can be narrower than the ADR-0002 candidate range (126983 to 126988): 126983 and 126985. First Mate receives 126984, and does not send it.
- PGN 126208 is on the forbidden list in `tools/check_docs.py` (a text tripwire). It carries commands and requests, and also the acknowledgement of a command. A device that ignores a group function request is not fully compliant [VERIFY].
- The Signal K gap analysis (PR #62, section 5.1) found that Signal K transmits address claims and instance commands by default on a CAN interface. CORE-DP-16 now requires read-only paths for read-only components.
- Research input `docs/research/n2k-network-management-facts.md` (15 Dec 2026) records facts that sit beside the chosen list. NMEA's public list says PGN 126993 Heartbeat "shall be transmitted by all NMEA devices". The chosen list includes 126993. The same research says a device that ignores a group function request is not fully compliant [VERIFY], and that a heartbeat interval change uses a PGN 126208 request [VERIFY]. The chosen list does not include 126208. A 2023 Digital Yacht test did not get a Raymarine LightHouse V4 display to show NAVAlert alerts. That conflicts with the current Raymarine page (F4, C3). NMEA's public list has a "2025 Update" of PGN 126983. Field 14 "Acknowledge Support" becomes reserved. This ADR does not name a PGN 126983 version (F7, C4). This ADR does not change the skipper's list.

### Points that apply to every option that transmits

- One transmit module owns the transmit path. No other code opens the CAN interface for writes. CI checks this [STACK].
- The receive path stays listen-only (CORE-DP-16). Two CAN channels make this simple: one listen-only, one for transmit. The CORE host decides this (ADR-0014, Proposed).
- A crew acknowledgement on the Axiom arrives as PGN 126984. It is only an input to the alarm bus (CORE-AB-18). The skipper decides if it can acknowledge a First Mate alarm. It must not clear one. Question 3 stays open.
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

### Option F: The list that the skipper agreed in issue #84

Allowlist:

- Alert source only: 126983, 126985, 126987, 126988.
- Network management: 59392, 59904, 60928, 126464, 126993, 126996, 126998.

Not in the list: 126984, 126986, and 126208.

- Advantages: the skipper chose this list. It adds the network management PGNs that an own identity needs. It keeps 126984 and 126986 off the transmit path. It keeps 126208 forbidden, so a defect cannot send a group-function command.
- Disadvantages: the device does not answer PGN 126208. A display or a tool can treat that as a fault [VERIFY]. The list includes 126987 and 126988. Raymarine shows 126983 and 126985 [VERIFY] for the Axiom aboard.
- Risks: a display ignores alerts from a device that does not answer 126208. Only a test aboard shows this [ABOARD]. A later ADR is needed if that test fails.

## Comparison

Ratings are the author's judgement. Nobody measured them.

| Criterion | A: Minimum | B: Full set | C: Certified device | D: A, then B on evidence | E: No transmit | F: Skipper list |
|---|---|---|---|---|---|---|
| First Mate code that writes to the bus | Small | Medium | None | Small, then medium | None | Medium |
| Device looks compliant to others [VERIFY] | Partly | Mostly | Yes | Partly, then mostly | Not applicable | Mostly, without 126208 |
| Risk of a command sent by a defect | Low | Medium (126208) | None in code | Low, then medium | None | Low |
| CI guard change | Allowlist grows | Allowlist grows, 126208 check in code | Hard rule 2 text changes | As A, then as B | Guard becomes "no transmit" | Allowlist grows. 126208 stays forbidden |
| Extra hardware | No | No | Yes | No | No | No |
| Keeps the Axiom alarm path | Yes, if Axiom accepts it [ABOARD] | Yes | Yes, with device limits | Yes | No | Yes, if Axiom accepts it [ABOARD] |

## What a device loses without PGN 126208

Option F does not transmit PGN 126208. A device that does not answer a group function request or command loses these points [VERIFY]:

- It cannot send the "acknowledge" answer that Option B uses to refuse a command.
- It cannot accept a request that changes the heartbeat interval. Research F8 says that change uses PGN 126208 [VERIFY].
- A tool or a display can mark the device as incomplete [VERIFY].

The receive path can still read PGN 126208. This ADR does not permit First Mate to transmit it.

## Points for the decision

The skipper chose Option F in issue #84. The points below stay as the record of the draft. They are not a new choice.

1. The conflict in ADR-0002 must close before any transmit code is written.
2. The real trade is code risk against compliance. Option B puts PGN 126208 in First Mate code. Option F does not.
3. Only a test aboard shows what the Axiom accepts [ABOARD].
4. This ADR must be in force before roadmap phase 3 (the alarm bus) transmits on the bus.

## Questions for the skipper

1. Do you accept PGN 126208 in First Mate code, as an acknowledgement only (Option B)? Answered by the list in #84: 126208 is not in the list.
2. Do you prefer extra hardware (Option C) to any network management code? Answered by the list in #84: First Mate code transmits the listed PGNs.
3. Can an acknowledgement on the Axiom (PGN 126984) acknowledge a First Mate alarm? Or must the crew acknowledge on a First Mate screen? It must never clear a First Mate alarm (CORE-AB-18). This question stays open.
4. Do you keep the Axiom alarm path at all (Option E)? Answered by the list in #84: the alert PGNs stay.

## Decision

Option F. The skipper agreed the list in issue #84 on 15 Dec 2026: [Agree on 2. Create the ADR and LGTM](https://github.com/oillio/FirstMate/issues/84#issuecomment-7744147400).

First Mate may transmit only these PGNs:

- 126983, 126985, 126987, 126988
- 59392, 59904, 60928, 126464, 126993, 126996, 126998

First Mate must not transmit 126984, 126986, or 126208.

Each other limit of ADR-0002 stays:

- First Mate uses its own device identity on the bus. It does not use the identity of another device.
- First Mate limits the transmit rate. [VERIFY] Set the limit after a bus load test.
- One configuration switch turns off all bus transmission. The change goes in the log.
- A failure to transmit on the bus does not stop or delay the local alarm.
- [ABOARD] Test that the Axiom shows and sounds each alarm level.

This ADR is in force only after the skipper's LGTM on the acceptance pull request and the merge.

## Consequences

- ADR-0002 is "Superseded by ADR-0016".
- `tools/transmit-allowlist.json` holds the list in this ADR.
- `tools/check_docs.py`: PGN 126208 stays on the forbidden list. The `LEGACY_RULES` entry for 0002 is no longer the binding rule. The `Rule:` line of this ADR binds.
- Requirements: OQ-CORE-1 closes. Section 2 (DEC-001) points to this ADR.
- Hard rule 2 in `AGENTS.md` points to this ADR. The permitted transmission is the allowlist, not "alert messages" alone.
- The seeded-defect catalogue gets a case when the transmit module exists: the transmit module tries to send a PGN that is not on the allowlist, and the test must see the block.
- Question 3 stays open. Each [VERIFY] and [ABOARD] tag that nobody answered stays.
- `transmit-guard` does not become a required check. The skipper said no in #84.

## Review

- Independent reviewer (model and date): gemini-4-neon, 2027-01-01, on pull request #176.
- Findings and responses, round 1 (head `5d189d9`):
  - Finding 1 (major): active specification and guard files still cited ADR-0002 and open OQ-CORE-1. Fixed in head `26dbc50`.
  - Finding 2 (minor): factual errors and omitted research conflicts in this ADR. Fixed in head `26dbc50`. The PGN list from issue #84 stayed unchanged.
- Round 2 (head `26dbc50`): NO FINDINGS. The later rounds are in pull request #176.
- Skipper decision: issue #84, 15 Dec 2026. The LGTM on the acceptance pull request is the acceptance.
