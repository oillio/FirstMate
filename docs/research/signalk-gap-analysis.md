# Signal K gap analysis for CORE

Status: DRAFT. Research input for ADR-0006 (data plane) and ADR-0005 (languages). This study chooses nothing. The skipper decides.
Author: Architect role, claude-opus-5-5, 13 Dec 2026.

## 1. Question

Which CORE requirements can First Mate get from Signal K and its plugins today? Which must First Mate build?

The answer is evidence for the open stack decision. It does not choose an option in ADR-0006.

## 2. Method

1. I read the CORE requirements (`docs/requirements/requirements.md`, section 3).
2. I downloaded the current packages from the npm registry on 13 Dec 2026, and read their documentation and code. Table 2.1 gives the versions.
3. I searched the npm registry for plugins that match each requirement. Table 2.2 gives the plugins that I read.
4. For each requirement, I gave one result from the scale in section 2.3.

I did not run Signal K. I did not test on a bus. A result that comes from documentation only has the tag [VERIFY]. A test aboard or a bench test with recorded data can confirm it.

### 2.1 Versions checked

| Package | Version | Release date | Role |
|---|---|---|---|
| signalk-server | 2.38.0 | 26 Nov 2026 | The server |
| @canboat/canboatjs | 3.20.0 | 29 May 2026 | NMEA 2000 decode, CAN interface |
| @signalk/n2k-signalk | 4.7.0 | 26 Jul 2026 | NMEA 2000 to Signal K mapping |
| signalk-to-nmea2000 | 2.24.0 | 30 Jan 2026 | Signal K to NMEA 2000, including alert PGNs |

Signal K releases often. The server had eight releases from 8 Sep to 26 Nov 2026 (npm registry). Results in this study can change with the next release.

### 2.2 Plugins read

| Plugin | Version and date | What it does |
|---|---|---|
| signalk-anchoralarm-plugin | 2.0.1, May 2026 | Own-boat drag alarm, bow offset, no-position alarm |
| @signalk/collision-alerts | 0.11.1, Dec 2026 | CPA and TCPA alarms for AIS, radar, and camera targets |
| signalk-dead-mans-switch | 0.6.4, Oct 2026 | Watch check-in that escalates its own alarm |
| signalk-notification-player | 3.0.2, Dec 2026 | Sound and speech on the host or on a browser |
| signalk-alarm-silencer | 1.8.2, Jun 2025 | Silence and clear by PUT request |
| @signalk/calibration | 1.3.3, Nov 2024 | Calibration curve for each path and source |
| @meri-imperiumi/signalk-autostate | 0.6.4, Oct 2026 | Sets the vessel state from movement and engines |
| @meri-imperiumi/signalk-logbook | 0.15.1, Nov 2026 | Semi-automatic logbook in daily YAML files |
| signalk-parquet, signalk-to-influxdb2 | Oct and Sep 2026 | History storage behind the History API |
| signalk-push-notifications | 2.6.0, May 2026 | Push to one iOS app, local and remote |

### 2.3 Result scale

| Result | Meaning |
|---|---|
| REUSE | Signal K or a maintained plugin meets the requirement. First Mate must still test it. |
| PARTIAL | Signal K gives a part. The table names the gap. |
| BUILD | I found nothing that meets the requirement. First Mate must build it. |
| CONFLICT | Signal K behaviour works against the requirement. First Mate must build it, and must also stop or detect the Signal K behaviour. |

### 2.4 Terms

A Signal K `notification` is the Signal K object for an alarm. This study writes the name in code format to keep it apart from the CORE term "alarm". `$source` is the Signal K field that names the source of a value.

## 3. Summary

Signal K gives a good input layer. It decodes NMEA 2000 and NMEA 0183. It identifies devices by CAN Name. It has source priority, a new stale-data monitor, and a large set of integrations and displays.

Signal K does not give the safety core of CORE. These items are BUILD or CONFLICT. Three groups also hold one PARTIAL row (CORE-DP-05, CORE-DP-09, CORE-AB-09), as section 4 shows:

- Alarm latch, escalation, sounders, heartbeat watchdog, self-test, and the "Can the boat wake me?" status (CORE-AB-02 to CORE-AB-09; only CORE-AB-09 is PARTIAL).
- Provenance with sensor time, quality flags, and a replay flag (CORE-DP-02, CORE-REC-03).
- The replay interlock (CORE-REC-04).
- A warning on source failover, a stable period before return, and coupled source switching (CORE-DP-05 to CORE-DP-07; only CORE-DP-05 is PARTIAL).
- Plausibility ranges that make a value invalid (CORE-DP-09, PARTIAL: `meta.zones` gives part of it).
- An append-only log (CORE-LOG-02, CORE-LOG-03).

Count of results over the 54 rows in section 4. The CORE-PRN group (30 requirements) counts as one row:

| Result | Count |
|---|---|
| REUSE | 6 |
| PARTIAL | 21 |
| BUILD | 18 |
| CONFLICT | 9 |

Consequence: in every ADR-0006 option, First Mate builds most of the alarm bus and the provenance rules. Signal K can save work on decode, device identity, integrations, and displays. It does not save work on the parts that wake the crew.

## 4. Requirement by requirement

### 4.1 Data plane (CORE-DP)

| ID | Short requirement | Result | What Signal K gives | Gap |
|---|---|---|---|---|
| CORE-DP-01 | Own bus connection | REUSE | canboatjs reads a CAN interface, Actisense, Yacht Devices, and iKonvert gateways (canboatjs README). | None for decode. See section 5.1 for the transmit risk. |
| CORE-DP-02 | Provenance on each value | CONFLICT | Each update has one `$source` and one `timestamp`. | For NMEA 2000, the `timestamp` is the receive time. canboatjs sets it with `new Date()` when a frame arrives (`canbus.js`, `simpleCan.js`). There is no field for sensor time. There are no quality flags and no replay flag. The setting `overrideTimestampWithNow` can replace all timestamps with the server time. This matches the Zora teardown: Zora discards sender time. It is a Signal K design limit, not only a Zora limit. |
| CORE-DP-03 | Identity by announced identity; block a source | REUSE | `$source` for NMEA 2000 is the CAN Name from the ISO Address Claim, for example `can0.c0788c00e7e04312` (Source Priority doc). A source can be turned off for each path. | Before the Address Claim arrives, the server can use the bus address as a placeholder (same doc). Over a Yacht Devices UDP gateway, frames can carry the gateway address, not the sender (Device Management doc, "Known limitation"). First Mate must reject values with a placeholder identity. |
| CORE-DP-04 | Priority list and timeout | PARTIAL | Source Priority ranks sources in groups. Each lower rank has a "Fallback after" time in milliseconds. | Meets the basic rule. The timer is per path [VERIFY]. |
| CORE-DP-05 | Coupled values switch together | PARTIAL | A group ranks sources across all shared paths. | The docs do not say that the paths switch at the same time. If one receiver stops only COG, COG can come from a second receiver while position stays on the first [VERIFY]. |
| CORE-DP-06 | Return to preferred source after a stable period | CONFLICT | None. | The docs say the preferred source "immediately resumes winning" after any silence. A source that flaps makes the value flap. |
| CORE-DP-07 | Audible warning on failover | BUILD | None found. `notifications.*` paths bypass source priority, but no failover `notification` is in the docs. | Silent failover is the default [VERIFY]. |
| CORE-DP-08 | No change to the skipper's priority order | REUSE | The order is a user setting. I found no automatic change. | Plugins can write config. Lock config access (section 5.4). |
| CORE-DP-09 | Plausibility range makes a value invalid | PARTIAL | `meta.zones` sets ranges. The server raises a `notification` when the value enters a zone (`zones.js`). | A zone does not mark the value invalid. Displays and plugins still get the value as valid. A depth of 504 m stays a depth. |
| CORE-DP-10 | Maximum age; stale value not used as valid | PARTIAL | Stale Data Detection: per path and per source. A silent value becomes `null` with `state.timedOut: true`. `meta.timeout` can be fixed or "auto". | Off by default (`enforceDataTimeouts: false`). Default timeout 60 s. A plugin that reads the last value from its own cache does not see the `null`. First Mate must turn it on and test each armed rule. |
| CORE-DP-11 | Calibration offset; log each change | PARTIAL | @signalk/calibration: a curve for each path and source. | Last release Nov 2024. No log of calibration changes found. |
| CORE-DP-12 | Vessel geometry | PARTIAL | The data model has `design.draft`, `design.airHeight`, and GNSS antenna `fromBow` and `fromCenter`. The anchor alarm uses them. | No fields found for sounder-to-keel offset, bow roller height, chain length, or bridle length [VERIFY]. First Mate can add custom paths. |
| CORE-DP-13 | No hidden default for geometry | BUILD | None. | Each consumer plugin decides what to do with a missing value. First Mate must check each plugin that it uses [VERIFY]. |
| CORE-DP-14 | Flood protection | BUILD | Backpressure protects slow clients on the output side (Connection Backpressure doc). | No input flood protection found [VERIFY]. |

### 4.2 Recorder and replay (CORE-REC)

| ID | Short requirement | Result | What Signal K gives | Gap |
|---|---|---|---|---|
| CORE-REC-01 | Continuous raw recording | PARTIAL | Data Logging writes raw input to hourly files, with a timestamp on each message. Playback uses a "File Stream" connection. | Turn on for each connection; it needs a restart. The First Mate recorder (`tools/bus-recorder/`) already does this without Signal K. |
| CORE-REC-02 | Recorded data is test input | PARTIAL | Playback of recorded files. | No test harness. First Mate builds it. |
| CORE-REC-03 | Replay flag on every value | BUILD | None. | Playback values enter the same pipeline as live values. Nothing marks them. |
| CORE-REC-04 | Replay and live never feed alarms together | CONFLICT | None. | A live connection and a File Stream connection can run at the same time. Both feed the same paths and the same alarm logic. |
| CORE-REC-05 | Replay banner on every screen | BUILD | None. | |
| CORE-REC-06 | Storage warnings and alarm | BUILD | None found in the server. | signalk-raspberry-pi-monitoring had its last release in 2018. |

### 4.3 Vessel state (CORE-VS)

| ID | Short requirement | Result | What Signal K gives | Gap |
|---|---|---|---|---|
| CORE-VS-01 | Deterministic vessel state | PARTIAL | `navigation.state` is in the data model. The autostate plugin sets it. | The plugin has fewer states than CORE-VS-01: anchored, moored, sailing, motoring. [VERIFY] Looked at: plugin README only, not the code. |
| CORE-VS-02 | State selects the alarm profile | PARTIAL | Some plugins read `navigation.state`, for example @signalk/collision-alerts. | Each plugin decides by itself. There is no central profile. |
| CORE-VS-03 | Detect and ask; no change without the skipper | CONFLICT | The autostate plugin changes the state by itself. Example: less than 100 m in 10 minutes sets "moored". | First Mate must not use it as the state owner. |
| CORE-VS-04 | No silent turn-off of a safety rule | CONFLICT | @signalk/collision-alerts has settings "No alarms" when moored and when at anchor. Its README says that a boat that drags onto you then "raises nothing". | This is the same defect class as Zora "docked" (SD catalogue, section 5.7). A wrong state from autostate can turn off collision alarms. |

### 4.4 Alarm bus (CORE-AB)

| ID | Short requirement | Result | What Signal K gives | Gap |
|---|---|---|---|---|
| CORE-AB-01 | Four levels | REUSE | States `alert`, `warn`, `alarm`, `emergency`, plus `normal` and `nominal` (Notifications API). | Map CORE levels to these states. |
| CORE-AB-02 | Latch until acknowledged | CONFLICT | The Notification Manager has acknowledge and silence. | A `notification` from a plugin or a zone goes to `normal` when its source sends `normal`. The alarm then goes away with no acknowledgement (`alarm.js`, `syncFromNotificationUpdate`; `zones.js`). The manager deletes `normal` alarms after a clean interval. Alarms are in memory only, so a restart loses them. This is the Zora drag alarm defect. |
| CORE-AB-03 | Escalation on a timer | BUILD | Core: none. signalk-dead-mans-switch escalates its own check-in alarm only. | |
| CORE-AB-04 | Two independent sounders | BUILD | Signal K makes no sound. Clients or signalk-notification-player make sound. | Sounder 2 must be independent of the host, so it cannot be Signal K. |
| CORE-AB-05 | Hardware watchdog on the host heartbeat | BUILD | None. | Outside Signal K by design. |
| CORE-AB-06 | "Can the boat wake me?" status | BUILD | None. | |
| CORE-AB-07 | Sounder self-test | BUILD | None. | |
| CORE-AB-08 | Maximum silence time | CONFLICT | Silence removes `sound` until the state changes. There is no time limit. | `emergency` cannot be silenced, which is good. `alarm` can be silenced with no limit. |
| CORE-AB-09 | Central sound policy | PARTIAL | `method` (`visual`, `sound`) is in the server. | Each client plays sound by its own rules. A browser reload can change it [VERIFY]. |
| CORE-AB-10 | Input loss raises its own alarm | PARTIAL | With Stale Data Detection on, a timed-out value is `null`. A zone or plugin can then raise "sensor lost" (Stale Data Detection doc). | Off by default. No rule declares its inputs. Each plugin decides. |
| CORE-AB-11 | Group alarms; never hide a safety alarm | BUILD | None. | |
| CORE-AB-12 | Setting change takes effect at once | PARTIAL | Many plugin settings apply on save. | Some settings need a restart, for example Data Logging. Check each one [VERIFY]. |
| CORE-AB-13 | Alarms work without the agent layer | REUSE | Signal K has no language model in its alarm path. | Some plugins call a language model, for example signalk-openrouter-companion. Keep them out of the alarm path. |
| CORE-AB-14 | Alarm log with correlation ID and input provenance | PARTIAL | Each managed alarm has an ID. The logbook plugin logs alarms when raised and cleared. | No record of the input values and their provenance. |
| CORE-AB-15 | NMEA 2000 alert messages | PARTIAL | signalk-to-nmea2000 sends PGN 126983 and 126985 from `notifications.*`. The server docs say Raymarine Axiom shows them and the A8061 buzzer sounds them [VERIFY] (Anchor Alarm guide). | The same plugin can also send many other PGNs, including the proprietary Raymarine alarm PGN 65288. ADR-0002 permits only standard alert messages. See section 5.1. |
| CORE-AB-16 | Remote alerts not the only path | PARTIAL | Push, Pushover, SMS, and Slack plugins exist. | Push to a phone is not a safe primary path. The server's own Anchor Alarm guide says so. |

### 4.5 Output safety, log, and platform

| ID | Short requirement | Result | What Signal K gives | Gap |
|---|---|---|---|---|
| CORE-OUT-01 | Output stops on stale input | PARTIAL | Stale Data Detection gives `null` downstream. | Each output plugin decides what to do with `null` [VERIFY]. |
| CORE-OUT-02 | Deliberate action for actuation | BUILD | None. | Signal K has an Autopilot API and switching plugins that actuate. They are out of scope (hard rule 2). |
| CORE-LOG-01 | One typed event stream | PARTIAL | The delta stream is one stream. | It holds values, not typed log events. |
| CORE-LOG-02 | Append-only log | CONFLICT | The logbook plugin has an "Editing an entry" screen. Entries are YAML files, one file per day. | An edit changes the file in place. |
| CORE-LOG-03 | Edit must not change time, position, readings | CONFLICT | Same plugin. | Same gap [VERIFY] which fields the editor permits. |
| CORE-LOG-04 | No readings in back-dated entries | BUILD | None found. | |
| CORE-LOG-05 | "Generated" label on agent text | BUILD | None. | |
| CORE-LOG-06 | One trip or stop record for each moment | PARTIAL | The logbook writes start and end of a trip from autostate. | Depends on autostate. See CORE-VS-03. |
| CORE-LOG-07 | Anchoring record | PARTIAL | The anchor alarm plugin keeps the anchor position, radius, and rode length. | No scope at low and high water, no tide source. |
| CORE-LOG-08 | PDF, CSV, GPX export | BUILD | Tracks plugin and History API give data. | No export found in the plugins read [VERIFY]. |
| CORE-PL-01 | Verified updates, pin, roll back | BUILD | The Admin UI updates the server and plugins from npm with one click. | No signature check, no pin, and no roll back in the docs. A plugin update is separate from a server update. |
| CORE-PL-02 | Record who acknowledged | PARTIAL | `acknowledgedAt` is in the alarm status. | No user field found [VERIFY]. |
| CORE-PL-03 | Works fully offline | REUSE | The server runs on the boat with no cloud. | Some plugins need internet, for example push and map tiles. |
| CORE-PRN-01 to CORE-PRN-30 | Paper record | BUILD | No print plugin found. | Signal K can be a data input to the print path only. |

## 5. Safety findings

These findings apply to every option in ADR-0006 that runs Signal K on the boat.

### 5.1 Signal K can transmit on the bus

WARNING: Signal K is not a passive listener by default.

- On a direct CAN interface, canboatjs starts a bus device. It claims an address, sends ISO requests, and answers requests for product information (`n2kDevice.js`, PGNs 60928, 59904, 126996, 126464).
- The Admin UI can send PGN 126208 to change device, battery, and DC instances on other devices. The protocol has no acknowledgement (Device Management doc).
- signalk-to-nmea2000 can send many PGN types, including proprietary alarm PGNs.
- The Autopilot API and switching plugins can send commands.

Hard rule 2 and ADR-0002 permit only standard alert messages. So Signal K must run on a read-only path: a listen-only CAN interface, a receive-only gateway, or the recorder files. On a listen-only interface, Signal K cannot send alert messages. Then the CORE-AB-15 path must come from First Mate's own code.

This affects the ADR-0006 recommendation "Start Signal K on the first day aboard". That recommendation is sound only on a read-only path.

### 5.2 Alarms clear by themselves and do not survive a restart

A plugin or zone `notification` goes back to `normal` when the condition clears. Nobody needs to acknowledge it. The server keeps alarms in memory only. These are the two defects that CORE-AB-02 was written to stop. An alarm bus inside Signal K (Option A) must replace the Notification Manager behaviour, not configure it.

### 5.3 Silent failure modes

- Source failover makes no sound and no `notification` [VERIFY].
- Stale Data Detection is off by default. With it off, the last value stays on every display.
- A zone flags a range, but the value stays valid.
- The receive time looks like a sensor time. A delayed frame looks fresh.

Each of these lets a display show a confident value that is wrong. This is the Silent Drift risk in requirements section 3.9.

### 5.4 Update and security exposure

- The server had eight releases from 8 Sep to 26 Nov 2026. Plugins update on their own schedule.
- The CVE list for Signal K shows 14 entries published from Jan to Nov 2026 (cve.report). The fixes include authentication, access request, and App Store issues. The Victron community called 2.34.0 a critical security update.
- Security is off on a new install. The Security doc says that an unsecured server gives admin rights to anyone on the network, and plugins run code on the server.

A plugin runs in the server process with full access. A fault or a bad update in any plugin can stop the whole server. In Option A, that stops the alarm path. In Option B, First Mate must detect it as a data-loss fault (CORE-AB-10).

### 5.5 Plugins with safety settings that turn rules off

@signalk/collision-alerts can turn off all alarms at anchor and at the berth. The autostate plugin sets that state by itself. Together they can turn off collision alarms with no action from the crew. First Mate must not depend on this pair for a safety rule.

## 6. What First Mate can reuse

| Area | Reuse | Condition |
|---|---|---|
| NMEA 2000 decode | canboatjs and n2k-signalk (or the canboat PGN database direct) | Read-only path (section 5.1) |
| Device identity | CAN Name as `$source`; Source Discovery; instance conflict detection | Reject placeholder identity |
| Stale detection | Stale Data Detection as a second check | Turn it on. CORE still owns its own maximum age. |
| Integrations | Victron, NMEA 0183, BLE, weather, charts | Non-safety use, or input with First Mate checks |
| Displays and history | Freeboard-SK, KIP, History API, parquet, InfluxDB | Non-safety use. Displays do not replace CORE-AB sounders. |
| AIS collision logic | @signalk/collision-alerts as a reference or a second opinion | Not as the CORE alarm owner (section 5.5) |
| Anchor drag logic | signalk-anchoralarm-plugin as a reference | Not as the CORE alarm owner (section 5.2) |
| Recorded playback | File Stream playback for development | Never with a live connection on the same server |

## 7. Effect on the ADR-0006 options

This section gives evidence. It does not choose.

| Option | Effect of this study |
|---|---|
| A: CORE as Signal K plugins | The BUILD and CONFLICT items stay. First Mate must also override the Notification Manager and control the transmit paths inside a server that it does not control. The update and plugin risks (section 5.4) are in the alarm path. |
| B: Signal K as input adapter | Reuses decode and identity. CORE adds provenance, but it cannot recover sensor time that Signal K discarded. CORE must read raw frames or accept receive time. Signal K needs a read-only path. |
| C: Own decoder with the canboat PGN database | Full provenance from the first byte. More decode code. Integrations are separate work. |
| D: C for CORE, Signal K beside it | CORE path as in C. Signal K for displays and integrations on a read-only path. Needs a comparison check between the two decoders. |

The study answers two [VERIFY] items in ADR-0006:

- Signal K keeps one timestamp per update. For NMEA 2000 it is the receive time. There is no per-value quality field. The loss of sender time in Zora is a Signal K design limit.
- canboat and canboatjs are active. canboatjs 3.20.0 and the server 2.38.0 were current on 13 Dec 2026.

### 7.1 Addendum, 15 Dec 2026: canboat Rust crate

canboat now publishes a Rust crate, `canboat`, on crates.io. Licence Apache-2.0. Version 10.0.0 of 17 Nov 2026. First published 23 Sep 2026. Versions 8 to 10 came out in two months. The effort estimate for ADR-0006 says that it decodes and encodes about 650 PGNs [VERIFY]. With ADR-0005 (Rust for CORE), this crate makes Options C and D much less work. ADR-0005 also rules out Option A. The skipper chose Option D (ADR-0006).

## 8. Open items

- Test source failover with recorded data. Does Signal K raise any `notification`? Do coupled paths switch together? (CORE-DP-05, CORE-DP-07)
- Test Stale Data Detection with recorded data. Measure the time from silence to `null` for each path.
- Confirm which PGNs the Axiom shows and sounds (ADR-0002 [VERIFY], [ABOARD]).
- Check the logbook editor: which fields can a person change?
- Check each plugin that First Mate may use for hidden defaults (CORE-DP-13).

## 9. Sources

All accessed 13 Dec 2026, except where a date is given.

- crates.io: `canboat` crate, versions and licence. https://crates.io/crates/canboat (accessed 15 Dec 2026)

- npm registry: signalk-server 2.38.0, @canboat/canboatjs 3.20.0, @signalk/n2k-signalk 4.7.0, signalk-to-nmea2000 2.24.0, and the plugins in table 2.2. https://registry.npmjs.org/
- signalk-server 2.38.0 documentation, in the package (`docs/dist`): Source Priority, Stale Data Detection, NMEA 2000 Device Management, Data Logging, Anchor Alarm guide, Notifications API, History API, Connection Backpressure, Updating your Installation, Security. Online copy: https://demo.signalk.org/documentation/
- signalk-server 2.38.0 code: `dist/api/notifications/alarm.js`, `dist/api/notifications/notificationManager.js`, `dist/zones.js`, `dist/index.js`.
- canboatjs 3.20.0 code: `dist/canbus.js`, `dist/simpleCan.js`, `dist/n2kDevice.js`.
- n2k-signalk 4.7.0 code: `dist/n2kMapper.js`.
- signalk-to-nmea2000 2.24.0 code: `conversions/notifications.js`, `conversions/raymarineAlarms.js`.
- Plugin READMEs from the npm registry: @signalk/collision-alerts, signalk-anchoralarm-plugin, signalk-dead-mans-switch, signalk-alarm-silencer, @signalk/calibration, @meri-imperiumi/signalk-autostate, @meri-imperiumi/signalk-logbook, signalk-notification-player.
- CVE list for Signal K: https://cve.report/vendor/signalk
- Victron community, "Urgent update request Venus OS: SignalK Server - critical security update 2.34.0", 18 Oct 2026: https://community.victronenergy.com/t/urgent-update-request-venus-os-signalk-server-critical-security-update-2-34-0/64114
