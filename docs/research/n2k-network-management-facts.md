# NMEA 2000 network management: facts for ADR-0016

Status: DRAFT research input. It chooses nothing. It recommends no option.
Date: 15 Dec 2026. Role: Architect (claude-sonnet-5-5). Issue: #113. Tier: L.
Requirements and ADRs: ADR-0016 (Proposed), ADR-0002, OQ-CORE-1.

Rules for this file:

- Each fact line gives a link. All links were read on 2026-12-15 unless a line says otherwise.
- The NMEA 2000 standard is not public. A fact that only the standard gives stays `[VERIFY]`.
- A claim from a web search summary that I did not read at the source is marked `[VERIFY]`.
- Prices are as listed. A price older than 6 months is marked "old".

## 1. Summary

| # | Finding | Effect on ADR-0016 |
|---|---|---|
| F1 | NMEA publishes a public PGN description list (v3.002, 2024). It says PGN 126993 Heartbeat "shall be transmitted by all NMEA devices". | Option A has no heartbeat. By this text, Option A is not a compliant device. |
| F2 | I found no certified product that turns a contact closure or a serial command into PGN 126983 and 126985. | Option C has no named product. The ADR fact "which products exist" stays open. |
| F3 | The one product found that transmits PGN 126983, Digital Yacht NAVAlert, reads NMEA 2000 data. It has no general contact input. | A First Mate command cannot drive it without First Mate data on the bus. |
| F4 | A 2023 test by Digital Yacht did not get a Raymarine display to show NAVAlert alerts. Raymarine's own page (current revision) says it shows standard alerts. The two sources conflict. | A finding. Not resolved. Only a test on the Axiom aboard settles it `[ABOARD]`. |
| F5 | The Raymarine page that the ADR cites for "administration PGNs on its displays" is the installation guide of a wind transducer. | The ADR text needs a correction. The list is real, but it is for that product. |
| F6 | A canboatjs issue (Oct 2026) reports that an Axiom dropped data from a device with a wrong heartbeat interval. | One report. It shows the Axiom reads PGN 126993. It does not show what happens with no heartbeat. |
| F8 | canboat (from a 2014 NMEA corrigendum) says the heartbeat interval can only be changed with a PGN 126208 Request Group Function, and the Command function "shall not be used" with PGN 126993. | A device with a heartbeat may need to accept a 126208 request. Option B limits 126208 to acknowledge. See section 7. `[VERIFY]` the corrigendum. |
| F9 | Raymarine says alerts that use pre-defined "alert codes" are not supported. | The alert encoder must send user-defined alerts only. See section 7. |
| F7 | NMEA's public list has a "2025 Update" of PGN 126983. Field 14 "Acknowledge Support" becomes reserved. | The alert encoder must follow one version. `[VERIFY]` which version the Axiom expects. |

## 2. PGN table

Source types:

- **NMEA public**: the NMEA public PGN list ([NMEA PGN list, v3.002](https://web.nmea.org/External/WCPages/WCWebContent/webcontentpage.aspx?ContentID=189)). It describes each PGN and its fields. It does not say which PGNs a certified device must support, except where this table quotes it.
- **Vendor manual**: a manual of a certified or shipping product.
- **Library default**: what the open-source NMEA2000 library sends (section 4).
- **canboat**: the canboat database ([canboat.json](https://github.com/canboat/canboat/blob/master/docs/canboat.json), schema 2.9.0, database 10.0.0).

"Required by a public source" means that a public source states "shall" or "must" for a device. "Commonly supported" means that vendor manuals or the library list it.

| PGN | Name | Level of requirement | Source type and link | Note |
|---|---|---|---|---|
| 60928 | ISO Address Claim | Commonly supported. Every device listed below sends it. | NMEA public (field list and role, "used to claim a network address"). Vendor: [Raymarine](https://docs.raymarine.com/87465/en-US/latest/SupportedNMEA2000PGNs-374CE059.html), [Yacht Devices YDAB-01 manual](https://yachtd.com/downloads/ydab01.pdf) appendix E. Library: section 4. | A device cannot send any other PGN before it claims an address. This follows from the library behaviour (section 4). The standard text is `[VERIFY]`. |
| 59904 | ISO Request | Commonly supported (receive and transmit). | NMEA public: "The appropriate response ... is based on the PGN being requested, and whether the receiver supports the requested PGN." Vendor: Raymarine, YDAB-01. | The NMEA text says the response depends on support. It does not say "NACK". |
| 59392 | ISO Acknowledgement | Commonly supported (receive and transmit). | NMEA public: "response to a specific command to indicate compliance or failure". Vendor: Raymarine, YDAB-01. Library: sends it as a NACK for an unsupported ISO Request (section 4). | |
| 126996 | Product Information | Commonly supported. | NMEA public (fields include "NMEA 2000 Certification Level" and "Load Equivalency"). Vendor: Raymarine, YDAB-01. | |
| 126998 | Configuration Information | Commonly supported. | NMEA public. Vendor: Raymarine, YDAB-01. Library: default transmit list. | Not in ADR options A and B. |
| 126464 | PGN List (transmit and receive) | Commonly supported. | NMEA public (two entries: transmit list and receive list). Vendor: Raymarine, YDAB-01 (transmit). | |
| 126993 | Heartbeat | **Required by a public source.** | NMEA public: "This PGN shall be transmitted by all NMEA devices. Reception of this PGN confirms that a device is still present on the network." Default period 60 000 ms: canboat database (`TransmissionInterval 60000`), library (section 4), YDAB-01 note 3. | See finding F1. Whether certification tests it is `[VERIFY]`. The canboat entry adds rules for the interval. See the rows below and finding F8. |
| 126993 (interval rules) | Heartbeat interval change | **Stated by canboat, from an NMEA 2014 corrigendum.** | canboat database, PGN 126993 `Explanation` and `URL` ([archived corrigendum link](https://web.archive.org/web/20170609023206/http://www.nmea.org/Assets/20140102%20nmea-2000-126993%20heartbeat%20pgn%20corrigendum.pdf)). I did not read the corrigendum `[VERIFY]`. | The text says: "The transmission interval can only be changed by using the Request Group Function PGN 126208 with no pairs of request parameters provided." Field 3 may be 1 000 to 60 000 ms. "This PGN cannot be requested by the ISO Request PGN 059904 or Request Group Function PGN 126208." "The Command Group Function PGN 126208 shall not be used with this PGN." |
| 126208 | Group function (request, command, acknowledge) | Commonly supported. | Library comment: "systems should respond" to 126208 (section 4). Vendor: Raymarine (acknowledge: transmit; command and request: receive), YDAB-01. | The library cites an NMEA corrigendum from 2014 (archived link in the source). I did not read it `[VERIFY]`. |
| 126983 | Alert | Application PGN. Not a network management PGN. | NMEA public. Raymarine: [alarm sources](https://docs.raymarine.com/81406/en-US/latest/NMEA2000Alerts-33B254EE.html). | See F7 and F9. Raymarine: "NMEA 2000 alerts that use pre-defined 'alert codes' are NOT supported." The display "will respond to NMEA 2000 alerts using PGN 126984". |
| 126985 | Alert Text | Application PGN. | NMEA public. Raymarine: same page. | |
| 126984 | Alert Response | Application PGN. The display sends it. | NMEA public ("used to control an active Alert"). Raymarine: same page. | First Mate receives it only. |
| 65240 | ISO Commanded Address | Commonly supported (receive). | Vendor: Raymarine, YDAB-01. Library: default receive list. | A device with this PGN can have its address changed by another device. This is a receive path that First Mate must handle `[VERIFY]` for the design. |

What I could not find in a public source: the list of PGNs that a certified device must support, and the certification test plan. Both stay `[VERIFY]`. The NMEA public list names the field "NMEA 2000 Certification Level" in PGN 126996. A Maretron manual states "Level A" for its alarm module ([ALM100 manual](https://www.maretron.com/support/manuals/ALM100UM_1.1.pdf), page "Certifications"). The manual does not define Level A.

## 3. Option C: products

Search scope: public vendor pages and manuals. I searched for a certified device that sends PGN 126983 and 126985, and that has a contact input or a serial command input.

**Result: no product found that has such an input and sends these PGNs.** That does not prove that none exists. The NMEA certified product database was not searched `[VERIFY]`.

| Maker, model | Inputs | Sends alert PGNs (126983, 126985)? | Alert levels and text | Certification | Price | Source |
|---|---|---|---|---|---|---|
| Digital Yacht NAVAlert (ZDIGNALERT) | Reads NMEA 2000 data. Has a switch input for a MOB alarm. No other contact input is stated. | PGN 126983 and 126984 are stated. PGN 126985 is not stated in what I read `[VERIFY]`. | Alert text and levels: not stated in what I read. The user sets "tone and duration" and the action `[VERIFY]` the manual. | Not stated on the pages I read. `[VERIFY]` | UK price, not EU. Listed GBP 250.00 with VAT ("valueAddedTaxIncluded": true), read 2026-12-15. Ex VAT at the UK rate of 20 %: GBP 208.33 (calculated). No EU ex-VAT price found. Old price (2021 introduction, older than 6 months): SRP GBP 240, EUR 300, USD 360, VAT status not stated. | [Product page](https://digitalyacht.co.uk/product/navalert/), [2021 introduction](https://digitalyacht.net/wp-content/uploads/2023/12/NAVAlert-Product-Introduction-Information.pdf), [Digital Yacht blog, 12 Feb 2025](https://digitalyacht.net/2025/02/12/nmea-2000-alert-system) |
| Digital Yacht NAVAlarm | Receives alerts (PGN 126983). It is a sounder. | No. It receives. | Sounder tones. | Not stated. | UK price. Listed GBP 155.00 (read 2026-12-15, product page). VAT status not read. If it includes 20 % VAT: GBP 129.17 ex VAT (calculated) `[VERIFY]`. | [Blog, 12 Feb 2025](https://digitalyacht.net/2025/02/12/nmea-2000-alert-system), [NAVAlert page](https://digitalyacht.co.uk/product/navalert/) |
| Maretron ALM100 | None. It is an annunciator. | Not in what I read. It is an output device. | 32 tone patterns. | "NMEA 2000 Standard: Level A" | Not read. | [ALM100 manual](https://www.maretron.com/support/manuals/ALM100UM_1.1.pdf) |
| Yacht Devices YDAB-01 | One external button. It also receives binary switch messages (PGN 127501, 127502). | No. It sends PGN 127501 and MOB messages (PGN 127233, 129038, 129802). Its appendix E lists no PGN 126983. | 28 sound channels in digital switching mode. | Not stated in what I read. | Not read. | [YDAB-01 manual](https://yachtd.com/downloads/ydab01.pdf) |
| Raymarine YachtSense DCS, Trigentic | Digital switching systems. | Raymarine calls their alerts "proprietary configured". They use PGN 126986 in a proprietary way. They are not the standard PGN 126983 path. | Not read. | Not read. | Not read. | [Raymarine alarm sources](https://docs.raymarine.com/81406/en-US/latest/NMEA2000Alerts-33B254EE.html) |

Candidates that I saw only in search result summaries. I did not read their sources. All stay `[VERIFY]`:

- Warwick Control electric propulsion gateway lists PGN 126983 and 126985 ([page](https://nmea2000.warwickcontrol.com/electric-propulsion-gateway/)). It is a propulsion gateway, not a contact input device.
- Elco NMEA 2000 gateway lists PGN 126983 ([page](https://www.elcomotoryachts.com/shop/batteries-accessories/battery-monitors/elco-nmea-2000-gateway/)). Same limit.
- Maretron SIM100 and IPG100 may send alert text. A GitHub pull request in a Signal K fork says it was tested with alert text from both ([PR 37](https://github.com/dirkwa/signalk-server/pull/37)). I could not read that page.

Facts about the market:

- Panbo, 22 Jun 2023, republishing an essay by the chief technical officer of Digital Yacht: "With the exception of Garmin, none of the large MFD manufacturers support the Alert PGNs and only a few manufacturers are building products that transmit or receive these Alerts" ([Panbo](https://panbo.com/nmea-2000-network-alert-pgns-seem-great-so-why-are-they-hardly-used/)). The date is older than 6 months. It predates the Raymarine page revision that I read.
- The same essay says that Digital Yacht could not get a Raymarine LightHouse V4 display to receive alerts from its NAVAlert.

## 4. Open-source stack defaults (what Option B looks like)

Source: the NMEA2000 library by Timo Lappalainen, file `src/NMEA2000.cpp`, master branch, read 2026-12-15 at commit `eecaea5` ([repository](https://github.com/ttlappalainen/NMEA2000), [file](https://github.com/ttlappalainen/NMEA2000/blob/master/src/NMEA2000.cpp)). A second source, with the same facts for a port of the library: [yachtd.com nmea2000 module](https://www.yachtd.com/products/python_gateway/mod_nmea2000.html). I did not read it in full. Line numbers below refer to the file at that commit.

| Behaviour | What the library does | Where |
|---|---|---|
| Default transmit PGN list | 59392, 59904, 60928, 126208, 126464, 126993, 126996, 126998 (and transport PGNs 60160, 60416). The macro `N2K_NO_HEARTBEAT_SUPPORT` removes 126993. The macro `N2K_NO_GROUP_FUNCTION_SUPPORT` removes 126208. | `DefTransmitMessages`, lines 172 to 190 |
| Default receive PGN list | 59392, 59904, 60928, 65240, 126208 (and transport PGNs) | `DefReceiveMessages`, lines 206 to 218 |
| Address claim | Sends PGN 60928 (broadcast) when it starts. Another device with a lower NAME wins a conflict. The library then claims the next address. It does not answer queries during the claim. | `StartAddressClaim`, `HandleISOAddressClaim`, `RespondISORequest` |
| Heartbeat | Default period 60 000 ms (`DefaultHeartbeatInterval`, `NMEA2000.h` line 824). Offset 10 000 ms. The maximum period is 655 320 ms. Priority 7. The sequence counter goes from 0 to 252. | `SetHeartbeatIntervalAndOffset`, `SendHeartbeat`, line 1292 |
| ISO Request answers | For 60928, 126464, 126996 and 126998 it sends the data. For any other PGN, it asks a user handler. If there is none, or the handler returns false, it sends a NACK (PGN 59392, control byte 1) to the requester. It sends the NACK only for an addressed request, never for a broadcast request. | `RespondISORequest`, lines 2341 to 2380 |
| Product information | Sent when requested. Also sent on start. Config information, if not set, gets a NACK (PGN 59392, control byte 1). | `SendProductInformation`, line 2266 |
| Group function (PGN 126208) | A built-in handler answers a request or command for a PGN with an acknowledge in PGN 126208. For a PGN that the device does not transmit, it answers "PGN not supported". Comment in source: a corrigendum from NMEA "defines that systems should respond". | `tNMEA2000::RespondGroupFunction`, `NMEA2000.cpp` line 2403. Default handlers: `N2kGroupFunction.cpp` (not read in full) `[VERIFY]` |
| Changelog | A fix: a group function request to turn off heartbeat did not send a NACK. | [Library changelog](https://ttlappalainen.github.io/NMEA2000/changes.html), via search result. I did not read the full page `[VERIFY]` |

What this shows for Option B:

- A "well-behaved" device in this library sends 8 administration PGNs and receives 5. Option B in the ADR is a subset: it has no 126998 and no receive of 65240.
- The library answers requests it does not support with a NACK, but only if addressed. Option A (no 59392) would stay silent.
- The library sends 126208 in its default build. In Option B, the ADR limits 126208 to the acknowledge function code. The library does this inside one handler. It shows that a PGN 126208 acknowledge for an unsupported request is part of normal use. `[VERIFY]` that no request or command is sent by the library on its own. I did not read the whole file.

## 5. Chart plotter behaviour without a heartbeat

What a vendor or test report states:

| Source | Statement | Date | What it means |
|---|---|---|---|
| NMEA public list | Heartbeat "confirms that a device is still present on the network" and "may also be used to maintain an address to NAME association table within the receiving device". | 2024 (v3.002) | The standard names the purpose. It does not state a plotter timeout. |
| [canboatjs issue 527](https://github.com/canboat/canboatjs/issues/527) (read by a web fetch summary, not as a raw page) | The reporter says an Axiom dropped battery values "and they come back". The device sent a heartbeat period of 6 s, not 60 s, because of an encoding fault. The reporter thinks the Axiom timed the device out. After a fix, the dropouts stopped. The fix is in canboatjs 4.0.0-beta.1 and later. | Opened and closed 19 Oct 2026 | One user's report. The cause is the reporter's belief. It shows a display that uses the heartbeat. It does not show what the Axiom does when a device sends no heartbeat. |
| Garmin, Raymarine, Actisense | No statement found that a plotter drops or flags a device with no heartbeat. | | `[VERIFY]` `[ABOARD]` |

Conclusion for this file: no public source says that a plotter drops or flags a device with no heartbeat. One report shows a display reacting to a wrong heartbeat value.

## 6. Findings that conflict with the ADR

Rule from issue 113: when a source conflicts with the ADR, write both. Do not choose.

| # | ADR-0016 says | Source says | Source |
|---|---|---|---|
| C1 | "Raymarine lists these administration PGNs on its displays" with a link to document 87465. | The page is in "RSW-Wired Short Arm Smart Wind Transducer Installation Instructions", Rev 6. The list is for that product. It also says "Support for some PGNs may be restricted to a specific application." | [Raymarine 87465](https://docs.raymarine.com/87465/en-US/latest/SupportedNMEA2000PGNs-374CE059.html) |
| C2 | Option A: a display or tool may drop a device with no heartbeat `[VERIFY]`. The list of options treats a heartbeat as optional. | The NMEA public list says the heartbeat "shall be transmitted by all NMEA devices". | NMEA PGN list |
| C3 | LightHouse "requires v4.8.164 or later" to show alerts. | Raymarine says this on the same page (alarm sources, Rev 31). Digital Yacht reports in 2023 that its NAVAlert alerts did not reach a LightHouse V4 display. A Panbo comment by Ben Ellison (22 Jan 2024) says: "Raymarine is purportedly adding full Alert PGN support to its MFD software." This puts the 2023 test before that work (context from the review; I did not read the comment). A Raymarine forum reply, found in a search summary, says Axiom does not use PGN 126983 to 126988. I did not read it `[VERIFY]`. | [Raymarine](https://docs.raymarine.com/81406/en-US/latest/NMEA2000Alerts-33B254EE.html), [Panbo](https://panbo.com/nmea-2000-network-alert-pgns-seem-great-so-why-are-they-hardly-used/) |
| C4 | ADR: alert PGNs "126983 and 126985"; the display answers with 126984. | The ADR is correct for Raymarine. The NMEA public list has a "2025 Update" for PGN 126983 and 126984. In 126983, field 14 "Acknowledge Support" is reserved in the update. The ADR does not name a version. | NMEA PGN list |
| C5 | "A device that ignores a group function request is not fully compliant `[VERIFY]`". | The library comments that the NMEA corrigendum "defines that systems should respond". Same claim, not confirmed from the corrigendum. | Library source (section 4) |

## 7. What changes in the ADR-0016 comparison

This section lists effects. It does not choose an option.

| Criterion in the ADR | Option A: Minimum | Option B: Full set | Option C: Certified device | Option D: A, then B | Option E: No transmit |
|---|---|---|---|---|---|
| "Device looks compliant to others" | The NMEA text says a heartbeat is required (F1, C2). Option A lacks it. "Partly" may be too kind. | Option B has the heartbeat. It lacks 126998. The library sends 126998 by default. | No product found that fits (F2, F3). The rating "Yes" has no named device behind it. | Same as A, then B. | Not applicable. |
| "First Mate code that writes to the bus" | Unchanged. | Unchanged. The library sends 126208 acknowledges inside one handler (section 4). | "None", only if a device exists. Today, none is found. | Unchanged. | Unchanged. |
| "Keeps the Axiom alarm path" | The alert PGNs are in use on the Raymarine page. A 2023 test failed with another product (C3). Test aboard. | Same. | NAVAlert reads bus data. It does not accept a contact (F3). A driver would need to put data on the bus, which is what Option C avoids. | Same as A. | No. |
| "Risk of a command sent by a defect" | Unchanged. | The library acknowledges group function requests in one handler. It does not remove the need for a seeded-defect test. | None in code. | Unchanged. | None. |
| "Extra hardware" | No. | No. | Yes. A named product with contact input is `[VERIFY]`. | No. | No. |

Other effects:

- The ADR "Facts" section cites one Raymarine page for display behaviour. Use the page for the alert behaviour (document 81406). Do not use document 87465 as a display list (C1).
- A heartbeat gets a "shall" in the NMEA text. The ADR treats it as optional in Option A. The skipper can read C2 before the choice.
- Option B and PGN 126993 (F8): canboat says the heartbeat interval changes only through a 126208 Request Group Function with no request parameters. A device that sends a heartbeat may need to accept that request. Option B limits 126208 to the acknowledge function code. That limit may not cover this request. Options: refuse it with an acknowledge (NACK), or accept it in the transmit module. This is a decision for the ADR. The corrigendum text is `[VERIFY]`. Raymarine lists 126208 acknowledge as transmit and request as receive (section 2).
- Alert encoder (F9): Raymarine does not show alerts that use pre-defined alert codes. The encoder needs to send user-defined alerts (my reading of the Raymarine text) `[VERIFY]`. The alert text then carries the meaning. This changes how alerts are specified for ADR-0002 and OQ-CORE-1.
- The alert encoder must follow one version of PGN 126983 (F7, C4). This is a design input for the transmit module `[VERIFY]`.
- Test plan input `[ABOARD]`: (1) Send PGN 126983 and 126985 from a test device and check the Axiom. (2) Check that the Axiom lists a device with and without a heartbeat. Both tests need a transmit device on the bench, with the Axiom on a separate test network, not the boat bus.

## 8. What I did not check

- The NMEA certified product database, and NMEA certification documents. Both are behind NMEA membership.
- The NAVAlert user manual gives inputs, alert levels, texts, and PGN 126985. The reviewer read it (17 pages): it says NAVAlert can "generate an NMEA 2000 Alert PGN" and names no PGN number. I did not read it.
- The Raymarine forum thread on PGN 126983 to 126988. The link returned an error. I know it only from a search summary.
- The 2014 NMEA corrigendum for PGN 126208.
- Garmin PGN pages. A Garmin page for one display series loaded and lists the PGNs. I did not parse the transmit and receive columns.
- The full text of the library changelog.
