# Decision digest for the skipper (15 Dec 2026)

Status: DRAFT. It chooses nothing and recommends nothing (item O19, assumption T2).
Author: Architect role, claude-sonnet-5-5, 16 Dec 2026. Issue: #131. Tier: L.

## How to read this file

- It has six pages. One page for each open decision. Each page is under 30 lines.
- It adds no new fact (assumption T1). Each claim links to a file on `main`, at commit `7f77972`. A line number is the line in that file at that commit.
- A view that an ADR or an open question already holds is quoted and marked "Author's view". It is not a recommendation of this digest.
- A conflict between two sources is written as a finding. Nobody chose a side.
- `[VERIFY]` means that nobody confirmed the claim. `[ABOARD]` means that only the skipper can answer it on the boat.

| # | Decision | Needs from the skipper |
|---|---|---|
| 1 | [ADR-0014 CORE host](#1-adr-0014-core-host) | Choose A to E. Answer four questions. |
| 2 | [ADR-0015 user interface language, OQ-CORE-7](#2-adr-0015-user-interface-language-and-oq-core-7) | Say if a phone must wake you with no internet. |
| 3 | [ADR-0016 network management, OQ-CORE-1](#3-adr-0016-nmea-2000-network-management-and-oq-core-1) | Choose A to E. Answer four questions. |
| 4 | [OQ-CS-8 and #86, Signal K input](#4-oq-cs-8-and-86-signal-k-input) | Choose how Signal K gets frames. |
| 5 | [OQ-CS-6, watchdog and sounder 2](#5-oq-cs-6-watchdog-and-sounder-2) | Say what powers it, and the hardware type. |
| 6 | [#128, real-capture fixtures](#6-128-where-real-capture-fixtures-live) | Choose option 1, 2 or 3. |

## 1. ADR-0014 CORE host

Question: which computer runs CORE? Options: A Raspberry Pi, B industrial box, C two Pi units, D recorder host, E Victron GX ([ADR-0014](../decisions/0014-core-host.md) lines 50 to 88).

What the research changes in the comparison ([core-host-facts.md](core-host-facts.md) section 10, lines 118 to 129):

- Build target. All three industrial boxes use a Raspberry Pi Compute Module 5, so the Rust target is the same as A (F1, line 107). The ADR row 103 says "Maybe".
- Temperature. The ADR says A is "narrower". The sources say A is 0 to 70 °C and the boxes are -25 or -20 to 60 °C. The ADR is true for the cold end only (F2, line 108).
- Cost. The ADR says B costs "3 to 10 times" A. One price exists: about 3 times, before the HAT, supply and SSD. Two of the three boxes have no price (F4, line 110).
- Power. Sources conflict on Pi 5 idle power: 1.8 to 2.75 W (third-party meters) against 4 to 5 W (Raspberry Pi white paper). Nobody chose (F3, line 109).
- Supply. The Waveshare 2-CH CAN HAT takes 5 V. Option A needs a separate DC-DC supply. The ADR is right (F9, line 116).
- Option E. A vendor update overwrites root file system changes. It keeps data-partition packages. The VE.Can 2 port is not isolated (F5, F6, lines 111 and 112).
- Conformal coat. No page shows it for any B box (F8, line 114).
- Update tools. RAUC and Mender work on Pi 5 through community layers. SWUpdate on Pi 5 is unclear (section 6, lines 79 to 86).
- Listen-only CAN works on the MCP2515 driver, for each interface (section 7, lines 88 to 96).

Still `[VERIFY]` (lines 131 to 133): Pi 5 watchdog limit, two box prices, end-of-life dates, x86 boxes, Cerbo GX watchdog and price.
Still `[ABOARD]` ([ADR-0014](../decisions/0014-core-host.md) lines 32 and 119): house voltage (Q-13), where the host goes and how hot it is there. The GX model aboard (Q-04) is `[VERIFY]` (line 84).

Questions for the skipper ([ADR-0014](../decisions/0014-core-host.md) lines 116 to 119):

1. Do you accept a consumer board in the alarm path if sounder 2 and the watchdog are independent?
2. How much do you want to spend on the host and one spare?
3. Do you want one hardware family for the recorder and CORE?
4. Where can the host go at the navigation station?

Author's view, quoted from [ADR-0014](../decisions/0014-core-host.md) lines 109 to 112: D and E conflict with ADR-0008 and ADR-0006. The main choice is A or B. C is a later step on A. Starting on A with a portable Rust target keeps the move to B cheap.

## 2. ADR-0015 user interface language and OQ-CORE-7

Question: which language and platform for the user interface? Options: A TypeScript web app, B Python web app, C mobile app, D Rust fixed display, E web app plus a native companion later ([ADR-0015](../decisions/0015-user-interface-language.md) lines 42 to 80). The hard input is OQ-CORE-7: which device is the last escalation step at anchor with no internet ([requirements.md](../requirements/requirements.md) line 252).

What the research changes ([ui-offline-alerts-facts.md](ui-offline-alerts-facts.md) lines 15 to 22 and 80 to 95):

- iOS web app: Web Push uses Apple's push service, so it needs a route to Apple (F1, F2, lines 28 and 29). A scheduled local web notification has no source on iOS. The Chrome project ended its trial (F6, line 33).
- iOS native app: the Local Push Connectivity API works on a local network with no internet. It needs a named Wi-Fi network and an Apple entitlement (F10 to F12, lines 42 to 44).
- iOS sound on a muted phone: it needs the Critical Alerts entitlement. No Apple page gives the criteria. One forum post reports a refusal for an alarm clock app (F13 to F15, lines 45 to 47).
- Android native app: a foreground service keeps a socket alive. The user must allow it, and phone-maker battery savers can stop it (F21 to F24, F29, lines 58 to 66). ntfy shows a working design with no Firebase (F32, line 74).
- Android sound on a silent phone: it needs an alarm-style channel that the user sets (F26, F27, F31).
- Effect on the ADR: the word "[VERIFY]" in Options C and E becomes two conditions: the iOS entitlements and the Android service (line 90). Option A holds for iOS and is unconfirmed for Android (line 89).
- Not changed: "a web app works offline after first load" stays `[VERIFY]` (line 86).

Still `[VERIFY]` (lines 99 to 101): if Apple gives Critical Alerts to an anchor alarm. A forum report says Android Local Push drops after the router loses internet (line 78). That report is unread at its source. A test on a router with no internet settles both.
Still `[ABOARD]`: which phones and tablets are aboard ([ADR-0015](../decisions/0015-user-interface-language.md) line 108).

Questions for the skipper ([ADR-0015](../decisions/0015-user-interface-language.md) lines 107 to 109):

1. Must a phone in the cabin wake you at anchor with no internet (OQ-CORE-7)?
2. Which devices are aboard: iOS, Android, or a fixed screen?
3. Do you accept TypeScript in the user interface?

Author's view, quoted: OQ-CORE-7 recommends "a device on the boat network, for example a phone in the cabin, that does not need internet" ([requirements.md](../requirements/requirements.md) line 252). [ADR-0015](../decisions/0015-user-interface-language.md) lines 100 to 103: the user interface is not in the alarm path, so choose for speed and review load. A and E leave room for a phone. B saves less than it seems.

## 3. ADR-0016 NMEA 2000 network management and OQ-CORE-1

Question: which network management messages may First Mate transmit? Options: A minimum set, B full set with PGN 126208 as acknowledge only, C certified third-party device, D A now and B on evidence, E no transmission ([ADR-0016](../decisions/0016-nmea2000-network-management.md) lines 42 to 80). OQ-CORE-1 is the same conflict ([requirements.md](../requirements/requirements.md) line 246).

What the research changes ([n2k-network-management-facts.md](n2k-network-management-facts.md) lines 14 to 26, 115 to 146):

- Heartbeat. NMEA's public PGN list says PGN 126993 "shall be transmitted by all NMEA devices". Option A has none (F1, C2, lines 18 and 122). Whether certification tests it is `[VERIFY]` (line 47).
- Plotter behaviour. No public source says a plotter drops a device with no heartbeat. One report shows an Axiom reacting to a wrong heartbeat value (F6, line 113).
- Option C. No certified product found that turns a contact or serial command into PGN 126983 and 126985. The one product that sends 126983, Digital Yacht NAVAlert, reads bus data and has no general contact input (F2, F3, lines 19 and 20).
- Finding F4 (line 21), two sources that conflict. A 2023 Digital Yacht test did not get a Raymarine display to show NAVAlert alerts. Raymarine's current page says its displays show standard alerts. Only a test on the Axiom settles it `[ABOARD]`.
- Option B and PGN 126208. canboat says the heartbeat interval changes only through a 126208 request. Option B allows acknowledge only. It may not cover that request (F8, line 24). The corrigendum text is `[VERIFY]`.
- Alert encoder. Raymarine does not support pre-defined alert codes, so alerts must be user-defined (F9, line 25). The PGN 126983 text has a 2025 update (F7, line 26).
- ADR text to correct. The Raymarine page cited for "administration PGNs on its displays" is for a wind transducer (F5, C1, lines 22 and 121).
- The NMEA2000 library sends 8 administration PGNs by default and answers addressed requests with a NACK (lines 88 to 100).

Still `[VERIFY]` (lines 148 to 155): the certified-device list, the NAVAlert manual, the 2014 corrigendum.
Still `[ABOARD]` (line 146): send PGN 126983 and 126985 to the Axiom, and check a device with and without a heartbeat. Use a bench network, not the boat bus.

Questions for the skipper ([ADR-0016](../decisions/0016-nmea2000-network-management.md) lines 106 to 109): accept PGN 126208 in First Mate code as acknowledge only? Prefer extra hardware to any network management code? May an Axiom acknowledgement (PGN 126984) acknowledge a First Mate alarm? Keep the Axiom alarm path at all?

Author's view, quoted: OQ-CORE-1 recommends a new ADR that adds the network management messages "and nothing more" ([requirements.md](../requirements/requirements.md) line 246). [ADR-0016](../decisions/0016-nmea2000-network-management.md) lines 99 to 102: close the conflict before any transmit code. The ADR can wait until roadmap phase 3.

## 4. OQ-CS-8 and #86, Signal K input

Question: how does the Signal K server get NMEA 2000 data with no way to transmit on the bus? OQ-CS-8 asks for a listen-only interface, the recorder files, or a feed from P14 ([core.md](../specs/core.md) line 346). Issue #86 asks which NMEA 2000 output the Signal K server may have. Its proposed answer is none, with a deploy check ([#86](https://github.com/oillio/FirstMate/issues/86)).

What the research shows ([signalk-read-only-input.md](signalk-read-only-input.md) section 4, lines 109 to 122):

- No setting in canboatjs 3.20.0 turns a direct SocketCAN connection into a receive-only one. The code always starts a device that claims an address (3.1 row 3, 3.3, lines 46 and 91).
- Listen-only SocketCAN (method A): the code still tries to send and ignores the result. The block comes from the kernel (`-EACCES`) and the driver. An older kernel or a driver with no check is `[VERIFY]` (lines 41 to 53).
- File or `candump` pipe (methods C, D, E): no path to a bus in the code. Signal K then does no active discovery (lines 115 to 117, 128 to 133). This reads the code. A bus monitor test is still open (line 91).
- Gateway TCP types (F, G): the code can send. The gateway decides (lines 118 and 119). `socketcand` has a send command and no Signal K input (line 103).
- A feed from P14 (method J): Signal K shows CORE values. P15 then finds no decoder defect ([core.md](../specs/core.md) line 346).
- Plugins that send (3.3 rows 6, 10, 11): the server discovery sends only after an input announces an output. `signalk-to-nmea2000` still emits for each enabled conversion. With no output input, nothing listens. This is a reading of the code (lines 84 to 91).

Still `[VERIFY]` (lines 135 to 144): what `write()` returns on the chosen kernel and adapter; a bus monitor with Signal K on method A; a 24 h device list on method D; the candump3 timestamp (3.2 row 4); the default of each plugin conversion.
Still `[ABOARD]`: none named. The bench tests need the adapter and kernel that go aboard (line 53).

Questions for the skipper:

1. Which method gives Signal K its frames: listen-only interface, a file or pipe, or a gateway?
2. Is the loss of active device discovery and product information acceptable (lines 124 to 133)?
3. For #86: is the answer "no NMEA 2000 output", with a deploy check? ADR-0006 is Accepted, so a change needs a new ADR.

Author's view, quoted from [core.md](../specs/core.md) line 346: "Recommendation: a listen-only interface or the recorder files." The research adds that these two differ: the first relies on the kernel, the second has no send path in the code.

## 5. OQ-CS-6, watchdog and sounder 2

Question: which hardware is P12, and what powers it? It must not share a single point of failure with the host power ([core.md](../specs/core.md) line 344, [ADR-0014](../decisions/0014-core-host.md) line 41).

What the research found ([independent-watchdog-sounder.md](independent-watchdog-sounder.md) section 3):

| Type | Example | Heartbeat input | Own sounder | Marine approval | Source lines |
|---|---|---|---|---|---|
| A: microcontroller board with relay and buzzer | Waveshare RP2350-Relay-6CH | None built in. Own firmware. | Buzzer, no dB value | None listed | 21 to 44 |
| B: watchdog relay | Red Lion 6HBWDOG1 | Yes, 1 to 50 Hz pulse | None. Drives an outside sounder. | ABS, DNV, Lloyd's listed by a distributor `[VERIFY]` | 46 to 71 |
| C: marine alarm panel | Whale BE9005B, Aqualarm, Index C-BE16 | None. Contact input for water sensors. | 92 to 103 dB (Whale), 100 dB (Aqualarm) | None listed | 73 to 97 |

- No product found with both a heartbeat input and a sounder (lines 99 to 101). This is an absence in these searches only.
- Every type needs a backup supply from outside. No page states a backup (lines 29, 56, 81).
- A host watchdog resets the host and alerts nobody. It shares the host power. It cannot pass the pulled-plug test alone (lines 116 to 124, logic not sourced).
- Pi watchdog limit is about 15 s on older boards. Pi 5 is `[VERIFY]` (lines 110 to 112). Red Lion timeout is about 1 s to 200 s `[VERIFY]` (line 62). The time is OQ-CORE-4 (line 129).
- C-BE16 silences itself in 30 s. That may conflict with a continuous sounder 2 (line 97).

Still `[VERIFY]`: most data sheet values, certificates, current draw, sounder level at a distance (lines 28 to 35, 55 to 63).
Still `[ABOARD]` (line 130): the independent supply and the backup battery.

Questions for the skipper (lines 127 to 132):

1. Which independent supply and backup battery power P12?
2. Does sounder 2 need a marine approval?
3. Digest framing, not in the study: do you accept custom firmware (type A) in P12, or a relay plus a separate sounder (B plus C)?

Author's view: none in the file. The study states that its products are examples, not a shortlist (line 17).

## 6. #128 where real-capture fixtures live

Question: where do fixtures cut from a real capture live? This repository is public, and a capture holds the boat position, the own MMSI, serial numbers and notes ([issue #128](https://github.com/oillio/FirstMate/issues/128)). Options in the issue: 1 only in the private vessel repository, 2 public after a scrub, 3 public as is (not recommended).

What changed since the issue (the issue text says the tool writes to `eval/fixtures/` by default):

- PR #124 merged on 16 Dec 2026 as `7f77972`. The tool now has no default output directory. `--out-dir` is required ([cut_capture.py](../../tools/cut_capture.py) lines 13 to 15 and 300).
- Inside a public First Mate checkout, the tool refuses any PGN that is not in an allowlist, unless `--allow-personal-data` is set. It copies no side file text unless `--include-side-file-text` is set (lines 16 to 20, 241, 242, 257, 301 and 302).
- Finding. The allowlist holds PGN 60928, which carries the device NAME. Issue #128 lists 60928 as a vessel fact. The code comment says "see issue 128" (line 64, in the allowlist that starts at line 58). The file header still says the fixture goes to `eval/fixtures/` (line 5). Both are open until the skipper answers.
- The tool is a guard, not a policy. It lets the cut go through with a flag. Option 1 needs a place for the output outside this repository.
- The allowlist is marked `[VERIFY]` against the decoder and the first capture (line 57).
- Synthetic fixtures stay in `eval/fixtures/`, made by `tools/gen_fixtures.py` ([eval/README.md](../../eval/README.md) line 12).

Still `[ABOARD]`: the first real capture, which shows what a real cut holds.

Questions for the skipper:

1. Do real-capture fixtures live only in the private vessel repository (option 1)?
2. If a public fixture is needed later, do you accept option 2, with its own review of each fixture?
3. Is PGN 60928 in the public allowlist acceptable, or must the NAME be scrubbed?

Author's view, quoted from [issue #128](https://github.com/oillio/FirstMate/issues/128): "Option 1 now. Option 2 later, if a public regression fixture is needed, with its own review." Found by claude-opus-5-5, verifier, in the review of #124.
