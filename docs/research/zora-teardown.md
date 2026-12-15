Source: claude.ai Project "First Mate", doc "Zora taredown", moved December 7th 2026.

iNav4U Zora teardown for First Mate (consolidated, Part 1 of 2)

As of 18 November 2026. Numbers in [brackets] are source codes. Guide URLs are on the inventory headings. Part 2 carries the full source list.

Checked again on 15 December 2026 against a text snapshot of the live guide (219 pages, fetched 2026-12-15, kept in the private vessel repository). The section "Changes found on 15 December 2026" below lists what changed. Lines that changed carry the tag [Dec 2026]. A claim whose source text is no longer on the live page carries the tag [not in Dec 2026 guide]. It was true of the November page, and the current page does not confirm it.

Changes found on 15 December 2026
The hazard rule is now documented [245]. Underway at 0.5 kn or more, Zora checks the charts ahead for the warn time (twice the alarm time; alarm 2 to 10 minutes, default 5). Range 0.1 to 3 NM, 10° each side. Keel margin 0 to 3 m, default 0.5 m, at chart datum with no tide. One notification at a time. It clears after 30 seconds with nothing ahead, or at once below 0.5 kn.
The alarm model changed in 3.37.4. The MUTE button for notifications is gone. You acknowledge a notification, per screen, and the acknowledgement survives a reload. The banner shows emergencies only [10].
Login is now enforced. A browser that has not logged in sees only the login screen. The published code reset sequence is gone. Third-party apps keep read-only Signal K on port 3000 [39].
Updates are two steps: download, then install when the crew says so. An automatic option exists [39]. No rollback, version pinning or staged rollout is documented.
Data history is now 24 hours or 7 days, not 30 days [50].
The change log is current: 181 releases from 3.0.27 (16 July 2026) to 3.38.4 (13 December 2026) [228].
The anchor watch margin is now 0 to 40 m [8]. The anchor drag alarm ships with email and SMS on [10][39].
The gateway page names the PredictWind DataHub as not compatible: its NMEA 2000 AIS output puts internet AIS targets on the bus and swamps the server [235].
The subscription plans page [174] returns HTTP 404. The plan claims below that cite it are not confirmed now.
Still not documented in the December guide: alarm escalation, a hardware watchdog, rollback, a working digital output.

What batch 2 changed
Zora runs the open-source Signal K server. Its sample replay files sit inside the signalk-server package on every unit [233].
Zora has a chart-based hazard look-ahead. It checks the water ahead against draft and air draft [241][244]. This is the largest lead Zora has over your hazard lookout spec.
The hazard rule was not documented in November. [Dec 2026] It is now documented [245]. See “Changes found on 15 December 2026”.
Record and replay exist. Simulation replays the files that data logging writes, with no interlock against use at sea [233].
Autopilot commands can fail silently. One pilot accepts a command with its control head off and Zora reports no error [229]. Another does not confirm commands, so Zora raises no alarm [229].
Crew locks are not security. The guide says so [232]. [Dec 2026] The published reset sequence for forgotten codes is gone. A Captain or iNav4U support clears a code [39].
0. Read this first

Coverage. Read in full: 93 pages. Not read: about 40 widget pages and about 28 low-value pages (displays, tablets, cameras, lights, heating, watermakers, other pilot brands, finances setup, marketing pages). The Waypoints and Nav Tools pages were not read, but the Charts page covers their content.

Assumptions.

A1. “First Mate spec” means your context paragraph only. Gap verdicts are relative to it.
A2. Part-time means 10 to 15 hours a week.
A3. Your radar model, engine gateway and Victron GX device are unknown.
A4. [STACK] marks a recommendation that depends on the tech stack decision.
A5. Effort numbers are my estimates and have no source.

Bottom line.

Copy Zora’s workflows: state model, anchoring sequence, maintenance loop, uncertainty labels in routing.
Do not copy its alarm delivery. No escalation is documented, the server sounder ships disabled, and no siren output works yet.
Use Zora’s release notes as test cases. They list safety functions that were inert or wrong on boats.
Signal K is a shipping commercial base, not only a hobby stack. That is an observation for your stack decision, not a recommendation. [STACK]
Independent owner evidence is almost absent.
1. Marketing claims and owner reports

Vendor claims.

The Zora 3.0 launch release claims support for NMEA 2000 and Signal K [164].
The FAQ says core functions run offline [104].
The COO described Zora as mature and globally deployed [51].
The vendor site shows a testimonial from a Stevens 47 crew who say they look forward to testing it at sea [57].
The vendor’s race blog reports a second place, and a power outage that took Zora offline during the race [166].

Independent reports.

Trawler Forum, November 2025: a member found no support forums and no user discussion after ten years of company history [54]. I could not read the replies.
Attainable Adventure Cruising, December 2025: the author and a commenter doubted that Zora 3.0 was a real product, and the COO replied [51].
Sailing Anarchy, 2023: a hostile thread about the marketing of the predecessor, Wayfinder [61].
YouTube: one cruising channel published a Zora 3.0 walkthrough [62]. UNVERIFIED: sponsorship.
Cruisers Forum and Reddit: my searches found no threads. UNVERIFIED: forum search coverage is incomplete.

Conclusion. Feature claims rest on vendor documentation. Reliability claims have no independent support that I found.

Sources for this section: [51] https://www.morganscloud.com/2025/12/28/orca-navigation-system-review-part-4-orca-app/ · [54] https://www.trawlerforum.com/threads/inav4u-zora.77743/ · [57] https://www.inav4u.com/ · [61] https://forums.sailinganarchy.com/threads/i-wonder-how-many-noobs-and-idiots-will-fall-for-this-nonsense.241097/ · [62] https://www.youtube.com/watch?v=SHxncGqlpng · [104] https://www.inav4u.com/faqs · [164] https://www.inav4u.com/news/wyhh0m68ip6haptns9nxbfd7eqsy5c · [166] https://www.inav4u.com/blog/were-taking-on-the-giants-of-marine-navigation-and-were-going-racing-to-prove-our-point

A. Feature inventory

One line per feature. The URLs on each heading are the sources for the lines below it.

A1. Layout, login, app bar

https://guides.inav4u.com/zora/ · https://guides.inav4u.com/zora/overview/app-bar.html · https://guides.inav4u.com/zora/log-in/

Same three-part layout on every display: app bar, screen, Tools panel [1].
Four screen groups: Navigation, Journal, Equipment, Custom [1].
Layouts stored per station, display size and orientation [1].
Crew accounts with personal units, voice and station [6].
Each login is written to the logbook [6].
[Dec 2026] A browser that has not logged in sees only the login screen and reads no data. Five wrong codes bring a 30-second wait, doubling up to 15 minutes [39].
Position readout turns orange above 10 m GPS error and red above 25 m [2].
Tools button shows the vessel state and blinks while the boat drifts [2].
Notification button shows three levels and the sound state of each [2].
Emergency button on every screen [2].
Context help that can be stored on board [2].
A2. Dynamic navigation screen and vessel state

https://guides.inav4u.com/zora/navigation/dns/ · https://guides.inav4u.com/zora/navigation/vessel-state/ · https://guides.inav4u.com/zora/navigation/vessel-state/dynamic-navigation.html

Navigation screen changes layout when the vessel state changes [7].
Twelve layouts: ten states plus two race layouts [7].
Each layout is editable on a widget grid [7].
Stations inherit the default station’s layouts until they save their own [7].
Ten states: drifting, sailing, motoring, motor-sailing, anchoring, anchored, mooring, moored, docking, docked [13].
Underway states come from declared sails and engine data; the crew declares the stops [8].
Engines without data are toggled by hand [8].
State selects alarm profiles for depth, AIS, cross-track, dragging and arrival [13].
State controls recording: trips, track spacing, polar learning, time in state [13].
Data drawer: a per-state list of key values [8].
Brightness control with day-phase levels [8].
Communication panel with vessel identity and phonetic spelling [8].
A3. Anchoring and anchor watch

https://guides.inav4u.com/zora/navigation/vessel-state/ · https://guides.inav4u.com/zora/navigation/anchor-watch/ · https://guides.inav4u.com/my-boat/vessel/

Chain calculator from chain on board, depth, draft, bow roller height and tide range [8].
Scope buttons 3 to 7 show chain needed and scope at low and high water [8].
Bridle attachment point calculation [8].
Holding test screen with speed over ground and engine RPM [8].
Watch starts when the crew confirms the anchor holds; it survives a restart [9].
Anchor position placed ahead of the bow from heading and chain reach [9].
Swing circle from chain and depth, adjusted with tide [9].
Alarm circle adds a margin of 0 to 40 m, default 5 m [8]. [Dec 2026: was 0 to 50 m]
Anchor view widget: rings, recent wind directions, chain and scope, distance and bearing, drag distance [9].
Anchor position can be moved by drag, typed position, or recenter from track with a ± error [9].
Drag alarm opens the navigation screen with anchor tools; it clears when the boat is back inside [9].
Mooring watch circle; docked position record [8].
Vessel inputs: chain length, bow roller height, bridle length, sounder-to-keel offset [241].
A4. Primary navigation display

https://guides.inav4u.com/zora/navigation/pnd/

Compass ring, wind ring, heel horizon, depth, speeds, rudder band, engine RPM arc [221].
Heading-to-steer mark that allows for current and leeway; tack or gybe mark [221].
Speed as a percentage of the polar [221].
Autopilot engages only on a half-second press [221].
Day summary with distance, time and average speed per state [221].
A5. Charts, routes, geofences, tracks

https://guides.inav4u.com/zora/navigation/charts/ · https://guides.inav4u.com/zora/navigation/routes/ · https://guides.inav4u.com/zora/navigation/routes/active.html · https://guides.inav4u.com/zora/navigation/geofences/ · https://guides.inav4u.com/zora/navigation/tracks/

Chart sources: Aqua Map vector or raster, base map, open-source and community charts, online satellite [18].
Offline chart download with queue, disk check and manual update check [18].
North-up or heading-up; position lock with the boat off centre [18].
Long-press actions: waypoint, route, goto, tide, point forecast [18].
Waypoints with folders, tags and filters; GPX export with brand symbol sets; import without duplicates [18].
Overlays: AIS, trackers, geofences, pilot wind and current, cyclone tracks, magnetic variation, tide gauges, current stations [18].
Line overlays: heading lines, tack line, laylines, line to waypoint, with dampening [18].
Distance tool; position fix from compass bearings with an accuracy figure [18].
Routes: draw, edit with undo, import GPX or KML with simplification, export, reverse [21].
Route bar: ETA, VMG, COG, BTW, DTW, XTD [21].
Automatic waypoint advance; arrival at 100 m or abeam [24].
Cross-track warning per state; waypoint approach warning [21].
Edit a route underway; make a route from a track [21].
Geofences: polygon or circle; keep-out, note, boundary; approach, enter and leave notifications [28].
Geofences arm always or with a route; 10 m hysteresis; KML and GeoJSON import and export [28].
Track list of all passages and stops; live track coloured by state; SPOT tracker pins with a stale flag [29].
A6. Hazard look-ahead

https://guides.inav4u.com/zora/overview/widgets/look-ahead-view.html · https://guides.inav4u.com/my-boat/vessel/

Underway check of the water ahead against draft, and of bridges and cables against air draft [241].
Perspective view of chart hazards ahead, out to 3 NM and 10° each side [244].
Shows land and water shallower than draft plus 0.5 m [244].
Shows rocks, wrecks and obstructions, including those with no charted depth [244].
Shows bridges, cables and pipes lower than air draft plus 2 m [244].
Labels water that the charts do not cover [244].
Marks the next navigation mark with the side to pass; joins port and starboard marks as gates [244].
At night, lights flash their charted rhythm and sector colour [244].
Marks the hazard that an active hazard notification refers to [244].
[Dec 2026] Hazards ahead notification: alarm time 2 to 10 minutes (default 5), warning at twice that; keel margin 0 to 3 m (default 0.5 m); land, unsurveyed water, rocks and wrecks, cardinal danger quadrants, low bridges and cables [245].
[Dec 2026] A bridge or cable with no charted clearance is not checked by the notification, but the view shows it with a question mark [244][245].
[Dec 2026] Three alerts say what it cannot check: no chart ahead, charts not available, air draft not set [245].
States when it has no position, no charts or no heading [244].
Lowers render quality on a slow display [244].
A7. Weather and weather routing

https://guides.inav4u.com/zora/navigation/weather/ · https://guides.inav4u.com/zora/navigation/weather/weather-on-board.html · https://guides.inav4u.com/zora/navigation/weather-routing/ · https://guides.inav4u.com/setup/vessel-assets/vessel-assets/

Forecast layers: wind, temperature, pressure, precipitation, humidity, visibility, cloud, waves, tidal current [19].
Models: GFS, ECMWF IFS, ECMWF AIFS, GFS Wave [19].
Point forecast table with waves, tides and multi-model wind [19].
Background download of five days of wind, pressure and waves; metered-link mode [25].
Tidal current computed on board from a tidal atlas [25].
Barometer trend notifications [25].
Fastest route along your routepoints, clear of land, armed geofences and charted hazards [20].
Modes Sail, Auto, Motor; Auto motors below a minimum sailing speed [20].
Polar upload in Expedition, B&G, ORC or MaxSea formats [230].
Polar adapts to measured sailing, limited to 60 to 125 percent of the file [230].
Motoring polar learned by RPM band, engine count, wind angle and wind speed [20].
One plan per forecast model; several plans compared on the chart [20].
Each forecast scored against wind measured in the last 24 hours [20].
Best-departure search, up to 25 plans, ranked fastest and smoothest [20].
Sea state graded from wave height and period [20].
Comfort limits for true wind and wave height; states where and when limits break [20].
Labels for stretches without charts, without wave data, or beyond the forecast [20].
Automatic replan on new forecast, route or mode change, a mile off the leg, or an hour of ETA drift [20].
Reroute prompts on sail-to-motor change and when another model tracks measured wind better [20].
ETA shown with coarser precision as uncertainty grows [20].
Printed summary and navigation table [20].
A8. Sun, moon, tides

https://guides.inav4u.com/zora/navigation/sun-moon/ · https://guides.inav4u.com/zora/navigation/sun-moon/tides.html

Sun and moon times with bearings for any date, nautical dusk, true or magnetic [222].
Tide curve with source, distance to the gauge, and height datum [222].
Three tide sources in rank order: national service, gauge catalogue, global model [236].
Four trust levels; the model is marked as an estimate within 12 NM of the coast [236].
Tidal stream stations with set, drift, next slack and next maximum [222].
A9. AIS, radar, autopilot, sails

https://guides.inav4u.com/zora/navigation/ais/ · https://guides.inav4u.com/zora/navigation/ais/judging-targets.html · https://guides.inav4u.com/zora/navigation/radar/ · https://guides.inav4u.com/zora/navigation/autopilot/ · https://guides.inav4u.com/setup/add-equipment/autopilot/ · https://guides.inav4u.com/zora/navigation/sails/ · https://guides.inav4u.com/setup/add-equipment/sail/

AIS scope, 500 m to 90 km; target list with search, type filter and friends [26].
Crossing markers when you will pass ahead of a target within 10 NM [26].
Three CPA levels; each needs distance and time together; underway and stopped sets; none when docked [26].
CPA and TCPA recalculated each second; target grey after 3 minutes, removed after 5 [30].
Own transponder filtered by MMSI; alarm sounds once per encounter [30].
Radar screen, chart overlay and widget; transmit, range, gain, clutter, Doppler as the radar allows [27].
Tracked radar targets with CPA and TCPA [27].
Guard zones checked on the server every 5 seconds; link-lost warning after 30 seconds [27].
Autopilot: standby, heading or wind hold, ±1° and ±10°, tack [22].
Zora sends the active leg on NMEA 2000 and stops after 5 seconds without a new calculation [22].
Pilots found by scan; a pilot that Zora cannot command is listed as not supported [229].
Sails: declare sail and reef; sail area; apparent wind limit per reef [231].
Reef and unreef suggestions from averaged apparent wind, five response speeds [23].
Night rule per sail: one more reef, or sail down, from sunset [231].
A10. Journal

https://guides.inav4u.com/zora/journal/logbook/ · https://guides.inav4u.com/zora/journal/voyage-plan/ · https://guides.inav4u.com/zora/journal/trips-stops/ · https://guides.inav4u.com/zora/journal/trips-stops/trips-and-journeys.html

Automatic log entries: trip start and end, engines, sails, autopilot and its commands, communications, race, system, login [31].
Manual entries with photos and files; watch notes; one-tap presets [31].
A present-time entry stores position, heading, speed, wind, depth and current; a back-dated entry stores none [31].
Edits cannot change title, time, position or readings [31].
Filters by entry kind, saved as named templates [31].
PDF print with UTC and local time, anchoring detail lines and day summaries; CSV export [31].
An entry made while the display is offline is kept and sent later [31].
Voyage plan from a route or a template [32].
Checklist in three groups: blocks activation, optional, once underway [32].
Captain can waive a mandatory item with a logged reason; some items cannot be waived [32].
Crew and duties, single-handed flag, shore contact, contacts with VHF channel [32].
Lifecycle from draft to completed; activation blocked by open mandatory items [32].
The system asks before it ends a voyage and never ends one by itself [32].
Prints: crew list, float plan, plan summary [32].
Every passage and stop recorded without user action [33].
A new record starts only on a change between underway and stopped [237].
Trip summary per navigation state; replay on satellite imagery; rating, filters, GPX and KML export [33].
Place names come from an online service [237].
A11. Equipment

https://guides.inav4u.com/zora/equipment/assets/ · https://guides.inav4u.com/zora/equipment/assets/data-link.html · https://guides.inav4u.com/zora/equipment/maintenance-tasks/ · https://guides.inav4u.com/zora/equipment/logs/ · https://guides.inav4u.com/zora/equipment/documents/ · https://guides.inav4u.com/zora/equipment/finances/ · https://guides.inav4u.com/zora/equipment/vessel-map/

Asset tree in folders; each asset has details, location, data link, maintenance, log, documents, costs [35].
Device-reported fields are marked and locked [35].
Scan adds engines, pilots, switches, batteries, inverters, chargers, solar [35].
One live data source links to one asset [238].
Widget data link reaches any value, with unit choice and dampening up to 60 seconds [238].
Battery type presets fill notification levels [35].
Decommission keeps the asset and its history [35].
Maintenance task per asset with runtime, calendar or one-time trigger; the earliest wins [34].
Tools, parts and consumables per task [34].
Engine hours from the NMEA 2000 hour meter, or counted runtime [34].
Progress bars: amber at three quarters, red when due [34].
Early notice with bounded lead time; a due task creates one task card [34].
Four-column task board with assignment, deadline and overdue notice [34].
Completion records date and engine hours and writes an asset log entry [34].
Task history, duplicate, copy to another asset, JSON export and import [34].
Equipment log with automatic due, started and done entries [223].
A corrected service date adds an entry; the first entry stays [223].
Documents per asset; a folder document can show on every asset below it [224].
Manufacturer documents added from a vendor catalogue [224].
Finances: transactions per asset in several currencies, with receipts [225].
Vessel map: deck plans with a marker per asset [226].
A12. Custom screens

https://guides.inav4u.com/zora/custom/edit-mode/

Edit mode: widget grid by display class, multi-select and align, background images [227].
Widget families listed in the guide sidebar: numbers, gauges, switches, lights, weather, navigation, regatta, battery, engine, tanks, cameras, external links [1]. Widget pages not read.
A13. Alerts and safety

https://guides.inav4u.com/zora/alerts/notifications/ · https://guides.inav4u.com/zora/alerts/notifications/how-notifications-work.html · https://guides.inav4u.com/zora/alerts/history/ · https://guides.inav4u.com/zora/alerts/emergency/ · https://guides.inav4u.com/zora/alerts/person-overboard/ · https://guides.inav4u.com/zora/alerts/distress-call/ · https://guides.inav4u.com/zora/alerts/watch-timer/ · https://guides.inav4u.com/setup/add-ons/usb-speaker/

Five levels: normal, alert, warning, alarm, emergency [12].
Rules checked once a second on board [12].
User limits on twelve navigation values [10].
Automatic notifications: shallow water, pressure, AIS, hazards ahead, server temperature, radar guard zone [10]. [Dec 2026: hazards ahead added]
Routine notifications collect into panels [12].
Routine warnings go silent while underway [12].
Acknowledge and shelve [10]. [Dec 2026] The notification MUTE button was removed in 3.37.4. An acknowledgement is per screen and survives a reload. The banner shows emergencies only.
Sound per level per screen; tone repeats every 15 seconds; emergencies always sound [10].
Alarm groups that arm and disarm together [39].
Away mode sends chosen alarms by email and SMS [10]. [Dec 2026] The anchor alarm ships with email and SMS on, the mooring alarm with email on.
Server-side USB speaker sounds alarms with all screens off [48].
History chart per value with a smoothed trend; limits act on the trend [14].
Person overboard with one tap: position mark, alarm, route back, log entry [16].
Multiple overboard reports kept separate until the crew merges them [16].
AIS MOB beacon or network MOB button raises the same alarm [16].
Step-by-step distress call scripts with live position [17].
Fire alarm screen; first aid and hull leak pages; user-built emergency screens [15].
Watch timer with snooze [11].
A14. Platform: data and connections

https://guides.inav4u.com/setup/connections/connections-screen/ · https://guides.inav4u.com/setup/connections/nmea-2000/ · https://guides.inav4u.com/setup/connections/network/ · https://guides.inav4u.com/setup/connections/source-priorities/ · https://guides.inav4u.com/setup/connections/source-priorities/how-zora-chooses.html · https://guides.inav4u.com/setup/data-browser/data-browser/ · https://guides.inav4u.com/setup/connections/simulation/ · https://guides.inav4u.com/setup/add-ons/mqtt/ · https://guides.inav4u.com/setup/add-ons/data-history/

Signal K server inside the product [233].
Zora claims a bus address and appears as a gateway device [208].
Devices tracked by announced identity, not bus address; any device can be blocked [208].
A CAN port runs NMEA 2000 or J1939 [208].
NMEA 0183 input over serial, TCP or UDP [209].
NMEA 0183 output on TCP port 10110, on by default [209].
GPS priority list with automatic ranking of new receivers [217].
GPS failover on silence, lost fix or poor HDOP; all GPS values switch together [217].
Priority order and timeout per value [210].
Live value browser with source and timestamp [211].
Calibration map and timeout per value; range shown in setup only [211].
Raw data logging per connection [243].
Simulation replays a recorded file in a loop [233]. [Dec 2026] It plays from the SSD and takes an upload of up to 100 MB.
A saved connection takes effect at restart [243].
A configuration save is refused if another device changed the same settings [37].
MQTT client: subscribed topics become values; switch widgets publish commands [49].
Data history retention of 24 hours or 7 days [50]. [Dec 2026: was 30 days]
A15. Platform: hardware, updates, cloud, roles

https://guides.inav4u.com/setup/overview/hardware/main-unit-v3.html · https://guides.inav4u.com/setup/overview/hardware/main-unit-v2.html · https://guides.inav4u.com/setup/overview/deployment-and-updates.html · https://guides.inav4u.com/system/cloud.html · https://guides.inav4u.com/system/os/security.html · https://guides.inav4u.com/setup/install/cloud-account-access/ · https://guides.inav4u.com/setup/settings/hard-disk/ · https://guides.inav4u.com/setup/vessel-and-crew/crew-permissions/ · https://guides.inav4u.com/setup/ · https://guides.inav4u.com/new/changeLog.html

V3: DIN-rail unit, quad-core ARM, 8 GB RAM, 256 GB SSD module, two Ethernet ports, one NMEA 2000 port, serial ports [205].
V3 digital I/O, analog and wireless modules are fitted but not used yet [205][215]. [Dec 2026] The analog and wireless mesh modules are marked “Not built”; reading and switching the digital pins is “in development”.
V2: one box, 4 GB RAM, USB data disk, 100 Mbit/s radar port, no expansion [206].
Updates from the vendor cloud, downloaded whole and checked before any change [204]. [Dec 2026] Download and install are two steps; nothing installs until the crew says so, unless the automatic option is on [39].
Cloud services: updates, remote notifications, chart and weather sync, remote support [203].
Cloud account with device claim and a list of units [218].
Each device identifies itself to the cloud with its own key [214].
Disk-full notifications at three levels; disk fault alarm [220].
Roles with five lockable parts: autopilot, routes, goto, regatta, setup [232].
Station-level grant or deny that overrides the role [232].
Self-check that Zora’s own services are reachable [228].
Setup cards for a rule engine, machine learning and an AI agent, all marked as coming soon [37][246].
A16. Integrations

https://guides.inav4u.com/setup/add-ons/integrations/ · https://guides.inav4u.com/setup/add-ons/victron-cerbo-gx/ · https://guides.inav4u.com/setup/connections/raynet/ · https://guides.inav4u.com/setup/add-equipment/engine/

Victron GX over MQTT, with relay, inverter and charger control [213].
A Raymarine display and Zora read one radar through an Ethernet switch [212].
Engine found by scan while it runs; propeller position maps port and starboard [219].
SPOT trackers, NoForeignLand track upload, Garmin mast displays [242].
B. Gap matrix

Rows are feature groups. Subsystems: HL hazard lookout, AW anchor watch, ST sail trim, MT maintenance, RN route and navigation, DK docking, CORE (data, alarm bus, log). CORE is not in your subsystem list. That is the first gap.

Verdicts: Z = Zora does it better than the current spec. FM = the spec already exceeds it. NR = not relevant. ADD = missing, add it.

CORE
Zora feature group	Verdict	Note
Ten-state vessel model	ADD	Make state a deterministic input to every rule.
State-scoped alarm profiles	ADD	Underway and stopped thresholds differ.
Signal K data model	ADD	[STACK]
Device identity by announced name; block a source	ADD	
GPS ranking and atomic failover	Z, ADD	
Priority and timeout per value	ADD	First Mate must alarm on stale safety inputs.
Calibration map per value	ADD	
Plausibility range	FM must exceed	Zora shows it in setup only [211].
Raw logging and replay	ADD	With a hard interlock on replay mode.
Limits on smoothed trends	ADD	
Levels, grouping, underway demotion	Z on UX, FM on intent	Take grouping. Reject demotion of sensor loss.
Mute and shelve	ADD	With a maximum silence time for safety alarms.
Per-screen sound	NR	Use one central policy.
Server-side speaker	ADD	Mandatory, enabled by default.
External siren by relay	ADD	Zora does not have it [215].
Away-mode email and SMS	ADD later	Needs internet.
Self-check of own services	FM must exceed	Add a heartbeat to an independent sounder.
Automated logbook; trip segmentation	ADD	No owner subsystem today.
Append-only corrections	ADD	
Atomic, verified updates	ADD	Add consent underway, version pinning, rollback.
Disk monitoring	ADD	
Roles and locks	ADD, small	Who can acknowledge what.
Vessel geometry inputs	ADD	Draft, air draft, sounder offset, bow roller, antenna position.
State-driven layouts	NR / ADD	Only if First Mate has screens. [STACK]
NMEA 0183 TCP output	NR / ADD	Only if apps must read First Mate. [STACK]
Agent explanation and triage	FM	Zora lists its AI agent as coming soon [37].
Hazard lookout
Zora feature group	Verdict	Note
Chart hazard look-ahead (depth, overhead, uncharted)	Z, ADD	Largest gap. Needs vector charts on board. [STACK]
AIS CPA with distance AND time, three levels	Z, ADD	
AIS target age handling	FM	Project targets and show age. Zora does not [30].
Crossing-ahead markers	ADD	
Depth alarm, three levels, two profiles	ADD	
Geofences	ADD	
Radar guard zones and link-lost warning	Z	Large build. Decide scope.
Radar tracked targets	Z	Defer.
Barometer trend	ADD	
Watch timer	ADD	With escalation.
Engine alarms	ADD	
Anchor watch
Zora feature group	Verdict	Note
Guided anchoring with scope and tide	Z, ADD	Arming is the last step of the workflow.
Anchor position from heading and chain	Z, ADD	
Recenter from track with ± error	Z, ADD	
Tide-adjusted swing circle	Z, ADD	Needs offline tides.
Drag alarm logic and delivery	FM	Your goal exceeds Zora. The design does not exist yet.
Mooring watch	ADD	
Tide source with trust level	ADD	
Sail trim
Zora feature group	Verdict	Note
Sail declaration and reef suggestions	Z, ADD	Baseline rules before any agent advice.
Night reef rule; sun and twilight times	ADD	
Polar import and bounded learning	Z, ADD	
Polar percentage, steer and tack marks	NR for v1	
Maintenance
Zora feature group	Verdict	Note
Asset register with data links	ADD	
Tasks by hours and calendar; task board	Z, ADD	
Device discovery scan	ADD later	[STACK]
Tank and battery level alarms	ADD	
Equipment log	ADD	
Documents with folder inheritance	ADD	The agent reads manuals from here.
Vessel map	ADD later	
Finances	NR	
Route and navigation
Zora feature group	Verdict	Note
Multi-model weather routing	Z	Do not rebuild first.
Forecast scoring against measured wind	ADD	Cheap. High value.
Best-departure search; comfort ranking	Z	
Comfort limits	ADD	
Hazard-aware routing with coverage labels	Z	Hard. Take the labels.
ETA precision by uncertainty	ADD	
Automatic replan triggers	ADD	
Offline tides and currents	ADD	
Voyage plan with gated checklist	ADD	
Float plan and crew list prints	ADD	
Routes, waypoints, charts	NR	The Axiom does this. Import GPX.
Docking and other
Zora feature group	Verdict	Note
Autopilot control	NR now	Read state only.
Engage guard (long press)	ADD	For every future actuation.
Command confirmation and alarm on no confirmation	ADD	Zora lacks it on two pilots [229].
Person overboard workflow	ADD	No owner subsystem. Advisory only.
Distress call scripts	ADD	Cheap. High value.
Switching, cameras, media, regatta, trackers	NR	

iNav4U Zora teardown for First Mate (consolidated, Part 2 of 2)

One correction first. In the batch 1 notes I wrote that two GPS receivers with no set order make the position jump. That is wrong for GPS: Zora sets a GPS order by itself [217]. The “last sender wins” default applies to other duplicated values, such as two depth sounders [217].

C. Ideas worth taking

Maintenance journal

Task = asset + up to three triggers; the earliest wins. [34] Reason: engine manuals state intervals this way.
A service event resets the counter and writes a log entry with date and engine hours. [34] Reason: the log becomes the service record.
One open work card per task; work in progress silences the reminder. [34]
Early notice with bounds: a quarter of the interval left, between 2 and 30 days or 2 and 50 hours [34]. Reason: time to order parts.
Parts and consumables per task. [34] Agent opportunity: a shopping list for the next three months, approved by a human.
Copy tasks between assets. [34] Reason: you have two identical engines.
Decommission, never delete. [35]
Corrections append; the first entry stays. [223]
Folder documents inherited by the assets below. [224] Agent opportunity: the agent reads the manual and drafts the task list. A human approves it.

Automated logbook
10. Typed, deterministic events with saved filters. [31] Reason: one event stream feeds the agent, the print and the audit.
11. Never back-fill readings. A back-dated entry stores no sensor values [31]. Apply this rule to agent text too.
12. Edits cannot change time, position or readings. [31]
13. Anchoring record lines: anchor position, depth, chain, scope at low and high water, swing and alarm radius [31]. Reason: these are the anchor watch inputs, kept for review of every alarm.
14. Every moment belongs to exactly one record. A new record starts only on a change between underway and stopped [237].
Agent opportunity: a narrative day summary written from the events and labelled as generated.

Voyage planning
15. Three checklist classes with gated activation. [32] The gate is deterministic; the agent only drafts items.
16. Waive with a logged reason; some items cannot be waived. [32]
17. The system never ends a plan itself. [32]

Weather routing
18. Score each forecast against your own wind sensor and never switch models automatically [20]. Agent opportunity: explain why models differ and what that means for the passage.
19. Label every degraded stretch: no charts, no wave data, beyond the forecast [20].
20. ETA precision that follows uncertainty. [20]
21. Comfort limits with a specific breach message: value, position and time [20].
22. Keep the old plan until the new plan is ready; no reroute without a GPS fix. [20]
23. Printed navigation table for a compass and a phone GPS [20]. Reason: a fallback when the system is down.
24. Learning with guard rails. The polar adapts only within 60 to 125 percent of the uploaded file, outliers count less, and a dated copy is kept before any clear [230].

Anchor watch
25. The workflow ends in arming: scope, chain, holding test, then watch [8]. Reason: nobody forgets to arm.
26. Two circles and a margin. [9]
27. Denser track at anchor. [13] Reason: swing and drag are visible afterwards.
28. Persist the watch across restarts. [9]
29. Tide with a trust level. The global model is marked as an estimate within 12 NM of the coast [236]. That is where you anchor, so show the trust level in the scope calculation.

Notifications and alarm handling
30. Group floods by source. [39] Agent opportunity: name the probable root cause.
31. Warnings for degraded sensors that do not time out. [39]
32. Stop output when input is stale. Zora stops sending navigation data to the pilot after 5 seconds [22]. Apply this to every First Mate output.
33. All-clear sound and a start-up check of the speaker. [39]
34. Distance AND time for collision levels; separate thresholds per state. [26]
35. Limits on the smoothed trend, with the smoothing chosen first. [14]

Data layer
36. Switch coupled values together. [217]
37. Return to the preferred source only after 3 minutes of good data. [217]
38. Never reorder a user’s order without a request. [217]
39. Track devices by announced identity. [208]
40. Record in the format that the system can replay. [233] Reason: every hour at sea becomes test data.

Hazard look-ahead
41. Show only what can hurt the boat, with fixed margins: draft plus 0.5 m, air draft plus 2 m [244].
42. Unknown counts as a hazard. An obstruction with no charted depth is shown, a bridge with no clearance is shown with a question mark, and uncharted water is labelled [244].
43. State what is missing (position, charts, heading) instead of drawing an empty view [244].

State-driven layouts
44. State selects the view, the tools and the value list. [7][8] The same state should select what the agent may talk about.
45. An alarm forces the relevant view with the tools open. [9]
46. Stations inherit from a default until they save their own. [7]
Agent opportunity: Zora depends on manual declarations. First Mate can detect a probable state change and ask the skipper to confirm. The agent must not change state itself.

Actuation, for the future docking assistant
47. Long press to engage. A short tap does nothing [221].
48. Call locks what they are. Zora states that its role locks prevent accidents and are not security [232].

Design principles. Zora’s research page states the same principle as your spec: suggestions with visible reasoning, never autonomous decisions [240]. It cites Endsley and Jones on situation awareness and a 2026 paper on human and AI task allocation in the flight deck [240]. I did not check those references myself.

D. Anti-patterns and gaps
D1. Alarm escalation and delivery to a sleeping crew
No escalation is documented in 93 pages. The pages describe a repeating tone, mute and shelve [10]. They describe no acknowledge timeout, no rising volume and no second person. [Dec 2026] Still none in the 219-page snapshot. Mute is now acknowledge [10].
The server sounder ships disabled. [48] No siren output works yet, because the digital pins are still in development [215].
Remote messages are not an aboard path. Messages leave the boat only in Away mode [12], and they need internet [14]. The recipient list lives in the vendor cloud [47].
Any row can be shelved, including until cleared. [10] [Dec 2026] An “Until I clear it” shelve older than 24 hours is dropped when the screen starts [12].
The drag alarm clears itself when the boat is back inside the circle [9].
Sound state is per screen. Each screen decides for itself [12]. No single place shows that the boat can make noise. [Dec 2026] The November text said a mute is lost on reload; acknowledgements and shelves now survive a reload, still per screen [10].
The watch timer runs on one display and stops on reload or logout [11].
Delivery regressed in the field. A release note states that drag alarms reach the chosen channels again [228].
[Dec 2026] The hazards ahead notification clears by itself after 30 seconds with nothing ahead, and at once below 0.5 kn [245].

First Mate requirement: latch safety alarms until acknowledged, escalate on a timer, use two independent sounders, cap silence time, and show one “can the boat wake me” status.

D2. Sensor failure handling
Offline equipment stays at normal level while underway. [39] [Dec 2026] Now stated as: routine warnings and alerts turn grey underway; an alarm is never grey [12].
Depth loss looks like deep water. After 30 seconds without depth, the display suggests the boat may be offshore [221].
Fail-quiet fallbacks. A guard zone watches north without a heading [27]. Routing and the look-ahead use a 2.5 m draft if none is set [20][244]. [Dec 2026] The hazard check states the 2.5 m default [245]; the routing page no longer states it [20]. The anchor is placed at the boat’s position without a heading [39] [not in Dec 2026 guide].
Implausible data needs manual ranking. A plotter can send a fixed 504 m depth [45]. An alternator regulator appeared as several engines and sent speed through water [234]. The range setting is shown in setup only [211].
Floods can swamp the server. One gateway puts internet AIS targets on the bus and the volume overloads Zora [235]. [Dec 2026] The page names it: PredictWind DataHub, “Not compatible” unless its NMEA 2000 AIS output is off.
Silent integration failures. Four of five Victron faults show no values and no error [213]. A radar in standby guards nothing and raises nothing [27].

First Mate requirement: every armed rule declares its inputs. Loss, staleness or implausibility of an input raises its own alarm. Missing parameters block arming.

D3. GPS glitch handling
Thin filtering. Before September 2026 one bad fix could trigger the anchor alarm [39]; now one outlier moves the smoothed distance by a tenth [39] [not in Dec 2026 guide]. No accuracy gate or multi-sample test is documented for the anchor watch.
The failover warning is silent. [217]
Antenna position. The vessel inputs I read include no GPS antenna position [241], and the anchor is placed ahead of the bow from the boat’s position [9]. Signal K’s anchor guide asks for the distance from the GPS to the bow [159]. UNVERIFIED: whether Zora corrects for it.
UNVERIFIED: what the anchor watch does when no receiver has a fix.

First Mate requirement: gate on reported accuracy, require persistence across samples, compare two receivers when present, and alarm on loss of position while the watch is armed.

D4. Process watchdogs
Software self-check only. Zora checks that its services are reachable [228]. No hardware watchdog is documented.
A disconnected screen hides the banner. [10]
Power and disk are single points of failure. A power outage took Zora offline in a race [166]. Zora does not start without its data disk [220], and on V2 that disk is a USB drive [206].
Configuration that waits for a restart. New alarm levels work only after a restart, with no confirmation on screen [39] [not in Dec 2026 guide]. A saved connection also takes effect at restart [243].
[Dec 2026] A stalled NMEA 2000 connection now restarts by itself [39]. Still no hardware watchdog documented.
A data error restarted the system. [228]

First Mate requirement: an independent device must sound when the heartbeat stops. Test it by pulling the plug.

D5. Data provenance
Sender timestamps are discarded. [208]
Replay looks like live data. Replayed position and depth reach Zora the same way as live data, and the guide tells the user to switch it off before going to sea [233]. Only a setup card shows that it is on [233].
Short history. 24 hours or 7 days [50]. [Dec 2026: was 30 days] Raw logs exist [243], but no page says how to retrieve them.
AIS targets are not projected between reports. [30]
Stale documentation. The guide links to a hazard rule section that the served page does not contain [245]. The public change log ends at 3.17.9 [228], and the guide tags features as 3.36 [20]. [Dec 2026] Fixed: the hazard section exists [245], and the change log runs to 3.38.4 of 13 December 2026 [228].

First Mate requirement: every value carries source, sensor time, receive time and a replay flag through every layer, including agent output.

D6. Dependence on manual declarations
No declaration, no watch. The crew declares the stops [8]. Docked state turns off all collision warnings [13]. A wrong sail declaration corrupts the polar [39].
D7. Commands and actuation
Wrong direction, and a false “done”. On one pilot a starboard press steered to port, and a coarse step was reported as done while the boat held course [39] [not in Dec 2026 guide]. The September note now says only that the Garmin Reactor “trims the right way in wind hold” [39].
Accepted but ignored. One pilot takes no command with its control head off, and Zora reports no error [229].
No alarm on an unconfirmed command. On SeaTalk1 pilots the command is recorded as unconfirmed only, and the pilot can still show as online after its converter loses power [229].
Command by impersonation. One pilot obeys only a commissioned control head, so Zora is set to send from that head’s address [229].
Side effects on shared equipment. Zora overwrites radar guard zones set on another display [27].

First Mate requirement for docking: confirm every command by an independent measurement, alarm on no confirmation, and prove direction on the real hardware.

D8. Release discipline and verification
Inert safety configuration until September 2026. Tank and battery levels were saved and not monitored [39]. Maintenance notices were never shown [39]. New screens started silent [39]. A western longitude was read as south in distress calls [39]. [Dec 2026] One more from October 2026: a true wind speed watch saved its limits and nothing checked them [39].
Release rate. 83 releases in 53 days by my count, including a fix so that the anchor button takes effect properly [228]. No staged rollout, version pinning or rollback is documented. [Dec 2026] The full change log now lists 181 releases in 150 days (3.0.27 on 16 July to 3.38.4 on 13 December 2026) [228]. Install now waits for the crew [39]. Still no staged rollout, pinning or rollback documented.
Thin verification. Engine alarms are not tested on a boat [43]. [Dec 2026] The engine page now marks generic NMEA 2000 engines “verified on board” for running state and gauges only; Yanmar and other makers are “reported working by Zora owners” [43]. The Axiom’s output is not recorded [45]. Most radars [42], Raymarine instruments [234] and common gateways [235] are listed as untested.
D9. Security and cloud
The LAN is the trust boundary. Role locks are not security, and the guide publishes the code reset sequence [232]. [Dec 2026] Changed: the reset sequence is gone, and a browser must log in with a personal code before it reads any data. Locks are still “not security” [232][39].
Vendor dependence. Install needs a cloud claim [218]. Updates come only from the cloud [204]. A disk fault reports to the vendor [220]. Only vendor support can restore a cleared polar [230], and support restarts the radar software remotely [42]. [Dec 2026] Support can open a boat’s Zora with a one-time link, valid ten minutes, shown in the Captain’s list; support reports name the boat and its skipper [39].
E. Integration analysis for your boat

All open-source choices are [STACK].

Device	What Zora does	Open-source path	Difficulty	Proprietary work
NMEA 2000 backbone	Joins as one device on a drop cable and appears as a gateway [208].	Signal K server reads a CAN port [147]. Zora lists common USB and Wi-Fi gateways, untested [235].	Low	None for standard PGNs.
Raymarine instruments	Reads standard PGNs. Raymarine is reported working, not vendor-tested [234].	Same PGNs through Signal K.	Low	None.
Raymarine Axiom	Reads its bus data and sends almost nothing back. Seen on two boats [45].	Read its PGNs. Waypoints and routes move as GPX on a memory card [192], or by import over NMEA 2000 on current LightHouse [191]. Signal K can put an alarm on the bus that an Axiom shows [158].	Low to read. Medium to send alarms.	Chart, radar and sonar on RayNet are closed. UNVERIFIED: any public Axiom API.
Evolution autopilot	Heading hold, wind hold, trim; verified. No tack, no route follow. Some units send no mode report [41].	signalk-autopilot supports Raymarine NMEA 2000 pilots [117]. Heading commands use a proprietary form of PGN 126208 [129].	Read state: Low to Medium. Command: Medium to code, High to trust.	Yes.
Raymarine radar	Quantum 2 works; first-generation Quantum is on the roadmap; older models untested [42]. [Dec 2026] Q24C: “The fix is written and waits for a release”. Older Raymarine radomes are listed “Compatible”, not “verified” [42]. Shares the radar with the Axiom through a switch and RayNet adapters [212].	mayara plans operational support for Raymarine E series and Quantum [133]. UNVERIFIED: status for your model.	High	Yes. All radar protocols are reverse engineered.
Yanmar 4JH57 ×2	Reads PGN 127488 and 127489 through a gateway; Yanmar is not vendor-tested [43]. Direct J1939 is not ready [208].	Same PGNs. Yanmar offered an optional NMEA 2000 gateway [185]; the YD42 panel has gateway functions [179]; third-party J1939 gateways exist [142].	Low if data is on the bus. Medium if you add a gateway.	None for standard PGNs. UNVERIFIED: fault codes.
Victron	Reads a GX device over MQTT with control [213], or NMEA 2000 values [44].	Venus OS Large includes Signal K [150]. signalk-venus-plugin reads a GX locally or over MQTT [148].	Low	None.
AIS	Reads standard NMEA 2000 or 0183 AIS; ranks its GPS behind the main GPS [46].	Standard decode. CPA logic is your code.	Low	None.
Anchor watch (function)	See A3.	signalk-anchoralarm-plugin checks position each second [157]. Relay plugins send push or SMS [158].	Low to prototype. High to trust.	None.
Chart hazard look-ahead (function)	Uses vector charts on board [244].	UNVERIFIED: I did not research open vector chart sources.	High (my estimate)	Chart licensing is the open question.

Recommendations.

Give First Mate its own bus connection. Do not depend on Zora staying up, even if you buy it.
Defer radar. Use the Axiom’s radar alarms until AIS, depth and anchor functions are trusted.
Stay read-only on the autopilot.
Decide whether “read-only advisory” permits alarm messages onto the bus. An Axiom alarm and a SeaTalkNG buzzer are a second sounder that your server does not control [158].
If you run both systems, Zora’s documented output is NMEA 0183 on TCP port 10110 [209]. [Dec 2026] Third-party apps also get read-only Signal K on port 3000 [39].
F. Build-effort estimate

All numbers are my estimates. One developer, Claude Code, 10 to 15 hours a week.

Item	Code complete	Trusted at sea
Data plane: ingest, store, source ranking, plausibility, recorder and replay with interlock	3 to 5 weeks	2 to 3 months of recorded running. A replay corpus with every sensor fault you can stage.
Alarm bus: latch, acknowledge, escalation, two sounders, heartbeat, watchdog	3 to 4 weeks	Fault-injection suite at 100%. 30 nights of use. One pulled-plug test per failure mode.
Anchor watch	2 to 3 weeks	30 or more anchored nights in 3 or more conditions. Staged drags. Zero missed drags in replay. False alarms: 1 in 10 nights or fewer.
Hazard lookout: AIS, depth, geofence	2 to 3 weeks	200 or more logged encounters compared with the Axiom’s alarms.
Hazard lookout: chart look-ahead	6 to 10 weeks	20 coastal passages compared with the Axiom chart. Never the only reference. [STACK]
Hazard lookout: radar	6 to 10 weeks	Not this year.
Maintenance tracker	2 weeks	One season. Check engine hours against the panel monthly.
Logbook and trip segmentation	1 to 2 weeks	One month.
Voyage plan and checklists	1 to 2 weeks	Three passages.
Sail-trim advisor: reef rules, learned polar	2 to 4 weeks	One season of sailing data.
Route and passage planner with weather	6 to 10 weeks	5 to 10 passages compared with what happened.
Agent layer: explain, triage, eval harness	3 to 5 weeks, then continuous	Eval floors for grounding, no invented readings, correct refusal. Shadow mode for a season.
Docking assistant with engine control	Not estimated	A different class: redundancy, hardware interlock, hardware-in-the-loop tests.

Totals. Code complete without radar, look-ahead and docking: about 26 to 40 calendar weeks. Trusted: one to two seasons.

The bottleneck is verification and sea time.

Anchored nights and drag events are rare, and you can stage only some.
Replay multiplies sea time. Record the raw bus from the first day.
A vendor with boats in service shipped alarms that never fired until September 2026 [39]. You have one boat. Only fault injection finds that class of defect.
The agent stays outside the detection and alert path. If the model is unavailable, every alarm must still work.
G. Questions for iNav4U

API and data

Is the internal Signal K server’s API reachable from the LAN? Which port, authentication, read or write? Can I install Signal K plugins? [Dec 2026] Partly answered: read-only on port 3000, with device tokens [39]. Plugins and write access are still open.
Can external software read, raise or acknowledge notifications?
Can Zora publish its own values over MQTT? The guide shows subscribe and switch commands only [49].
How do I download raw data logs? Format and retention?
Can history exceed 7 days? Can I export it? [Dec 2026] The guide now caps history at 7 days [50].
Can I export assets, service history, voyage plans, documents, polars and settings, and restore them without the cloud?

V2 and V3
7. Which functions need V3? V2 has 4 GB RAM and no I/O [206].
8. For how many years will V2 get every release? Which USB disk do you recommend for it?
9. What is “Zora OS 4.0” [166] relative to 3.38 [228]? Is it a paid upgrade?

Licence
10. Which plan is included at purchase, and for how long? UNVERIFIED: I found no “6 months” term.
11. What stops when a subscription ends?
12. The plans page listed maintenance alerts and engine, tank and battery integration under one plan [174]. Do they stop on the cheaper plan? [Dec 2026] The plans page returns HTTP 404; ask for the current plans.
13. Is the licence perpetual and transferable? What are the device limits?
14. Please send the licence agreement text. The guide lists only its section titles [216]. The website terms cap liability at CAD 100 or six months of payments [81].

Safety behaviour
15. What is the hazards-ahead rule: range, time, levels, chart sources? The linked guide section is missing [245]. [Dec 2026] Answered by the guide, except chart sources [245]. New question: why does the notification clear by itself after 30 seconds, and can it latch?
16. What does the anchor watch do with no GPS fix, or with a failed heading sensor? Does it use the antenna position?
17. Does a silent depth sounder raise an alarm when the shallow-water rule is armed?
18. Is there a hardware watchdog? What tells the crew that the server has stopped? How long is a restart?
19. When will digital outputs work, and can an alarm level drive one?
20. Can I block shelving for the drag alarm, or make it latch? Is escalation planned?
21. Is there an alert path to a phone on the boat LAN without internet?
22. Can the GPS failover warning make a sound?
23. Does any navigation screen show that Simulation is on?

Updates and support
24. Where is the current change log? Can I defer an update, pin a version or roll back? Do you stage rollouts? [Dec 2026] The change log is current [228], and install waits for the crew [39]. Pinning, rollback and staged rollout are still open.
25. What do automatic error reports contain? What access does remote support have? Can I turn both off?
26. The plans page offered cloud accounts for remote access [174], but the cloud link works only on the boat network [218]. What can I see remotely? [Dec 2026] The plans page returns HTTP 404.

Your equipment
27. Which Raymarine radars have run next to an Axiom? Zora overwrites guard zones [27]. Which unit controls the radar?
28. Which Evolution firmware shows the missing mode report? Are tack and route follow planned?
29. Which Yanmar gateway have you tested? Do engine alarms arrive? How are port and starboard told apart?

Company
30. How many boats run Zora 3? May I speak to an owner with Raymarine equipment?
31. If iNav4U stops trading, can a unit be reinstalled or claimed without the cloud?

9. What I need from you
Radar model.
Is engine data visible on the Axiom today? Which engine panel is fitted?
Which Victron GX device, and is it on Venus OS Large?
Axiom model and LightHouse version.
AIS model, GPS sources, and where the GPS antenna sits relative to the bow.
Any existing NMEA 2000 gateway to USB or Wi-Fi.
Does “read-only advisory” permit alarm messages onto the bus?
Open and unverified items
Hazards-ahead rule details (guide section missing). [Dec 2026] Closed: documented [245]. Chart sources still open.
Anchor watch behaviour with no GPS fix; antenna offset correction.
Depth sounder loss while the shallow-water rule is armed.
Hardware watchdog; behaviour when the server stops.
LAN access to the Signal K API; retrieval of raw logs.
Any “6 months” licence term; the licence text.
Update rollback and staged rollout.
Sponsorship of the YouTube walkthrough; replies in the Trawler Forum thread; absence of Cruisers Forum and Reddit threads.
Any public Axiom API; Yanmar fault codes; mayara status for your radar; open vector chart sources.
The references on Zora’s research page.
About 40 widget pages and about 28 low-value pages not read.
Sources

Zora guide
[1] https://guides.inav4u.com/zora/
[2] https://guides.inav4u.com/zora/overview/app-bar.html
[6] https://guides.inav4u.com/zora/log-in/
[7] https://guides.inav4u.com/zora/navigation/dns/
[8] https://guides.inav4u.com/zora/navigation/vessel-state/
[9] https://guides.inav4u.com/zora/navigation/anchor-watch/
[10] https://guides.inav4u.com/zora/alerts/notifications/
[11] https://guides.inav4u.com/zora/alerts/watch-timer/
[12], [245] https://guides.inav4u.com/zora/alerts/notifications/how-notifications-work.html
[13] https://guides.inav4u.com/zora/navigation/vessel-state/dynamic-navigation.html
[14] https://guides.inav4u.com/zora/alerts/history/
[15] https://guides.inav4u.com/zora/alerts/emergency/
[16] https://guides.inav4u.com/zora/alerts/person-overboard/
[17] https://guides.inav4u.com/zora/alerts/distress-call/
[18] https://guides.inav4u.com/zora/navigation/charts/
[19] https://guides.inav4u.com/zora/navigation/weather/
[20] https://guides.inav4u.com/zora/navigation/weather-routing/
[21] https://guides.inav4u.com/zora/navigation/routes/
[22] https://guides.inav4u.com/zora/navigation/autopilot/
[23] https://guides.inav4u.com/zora/navigation/sails/
[24] https://guides.inav4u.com/zora/navigation/routes/active.html
[25] https://guides.inav4u.com/zora/navigation/weather/weather-on-board.html
[26] https://guides.inav4u.com/zora/navigation/ais/
[27] https://guides.inav4u.com/zora/navigation/radar/
[28] https://guides.inav4u.com/zora/navigation/geofences/
[29] https://guides.inav4u.com/zora/navigation/tracks/
[30] https://guides.inav4u.com/zora/navigation/ais/judging-targets.html
[31] https://guides.inav4u.com/zora/journal/logbook/
[32] https://guides.inav4u.com/zora/journal/voyage-plan/
[33] https://guides.inav4u.com/zora/journal/trips-stops/
[34] https://guides.inav4u.com/zora/equipment/maintenance-tasks/
[35] https://guides.inav4u.com/zora/equipment/assets/
[37] https://guides.inav4u.com/setup/
[246] https://guides.inav4u.com/setup/overview/setup-app.html (added December 2026)
[38] https://guides.inav4u.com/setup/install/main-unit-v3/
[39] https://guides.inav4u.com/new/whats-new.html
[41] https://guides.inav4u.com/compat/autopilots/raymarine-evolution.html
[42] https://guides.inav4u.com/compat/radar.html
[43] https://guides.inav4u.com/compat/engines.html
[44] https://guides.inav4u.com/compat/power.html
[45] https://guides.inav4u.com/compat/mfd.html
[46] https://guides.inav4u.com/compat/ais.html
[47] https://guides.inav4u.com/setup/settings/notification-connections/
[48] https://guides.inav4u.com/setup/add-ons/usb-speaker/
[49] https://guides.inav4u.com/setup/add-ons/mqtt/
[50] https://guides.inav4u.com/setup/add-ons/data-history/
[202] https://guides.inav4u.com/system/os/
[203] https://guides.inav4u.com/system/cloud.html
[204] https://guides.inav4u.com/setup/overview/deployment-and-updates.html
[205] https://guides.inav4u.com/setup/overview/hardware/main-unit-v3.html
[206] https://guides.inav4u.com/setup/overview/hardware/main-unit-v2.html
[207] https://guides.inav4u.com/setup/settings/notification-connections/notification-and-assistance.html
[208] https://guides.inav4u.com/setup/connections/nmea-2000/
[209] https://guides.inav4u.com/setup/connections/network/
[210] https://guides.inav4u.com/setup/connections/source-priorities/
[211] https://guides.inav4u.com/setup/data-browser/data-browser/
[212] https://guides.inav4u.com/setup/connections/raynet/
[213] https://guides.inav4u.com/setup/add-ons/victron-cerbo-gx/
[214] https://guides.inav4u.com/system/os/security.html
[215] https://guides.inav4u.com/setup/connections/gpio/
[216] https://guides.inav4u.com/zora/overview/terms.html
[217] https://guides.inav4u.com/setup/connections/source-priorities/how-zora-chooses.html
[218] https://guides.inav4u.com/setup/install/cloud-account-access/
[219] https://guides.inav4u.com/setup/add-equipment/engine/
[220] https://guides.inav4u.com/setup/settings/hard-disk/
[221] https://guides.inav4u.com/zora/navigation/pnd/
[222] https://guides.inav4u.com/zora/navigation/sun-moon/
[223] https://guides.inav4u.com/zora/equipment/logs/
[224] https://guides.inav4u.com/zora/equipment/documents/
[225] https://guides.inav4u.com/zora/equipment/finances/
[226] https://guides.inav4u.com/zora/equipment/vessel-map/
[227] https://guides.inav4u.com/zora/custom/edit-mode/
[228] https://guides.inav4u.com/new/changeLog.html
[229] https://guides.inav4u.com/setup/add-equipment/autopilot/
[230] https://guides.inav4u.com/setup/vessel-assets/vessel-assets/
[231] https://guides.inav4u.com/setup/add-equipment/sail/
[232] https://guides.inav4u.com/setup/vessel-and-crew/crew-permissions/
[233] https://guides.inav4u.com/setup/connections/simulation/
[234] https://guides.inav4u.com/compat/instruments.html
[235] https://guides.inav4u.com/compat/gateways.html
[236] https://guides.inav4u.com/zora/navigation/sun-moon/tides.html
[237] https://guides.inav4u.com/zora/journal/trips-stops/trips-and-journeys.html
[238] https://guides.inav4u.com/zora/equipment/assets/data-link.html
[239] https://guides.inav4u.com/system/introduction.html
[240] https://guides.inav4u.com/system/os/research.html
[241] https://guides.inav4u.com/my-boat/vessel/
[242] https://guides.inav4u.com/setup/add-ons/integrations/
[243] https://guides.inav4u.com/setup/connections/connections-screen/
[244] https://guides.inav4u.com/zora/overview/widgets/look-ahead-view.html

Other
[51] https://www.morganscloud.com/2025/12/28/orca-navigation-system-review-part-4-orca-app/
[54] https://www.trawlerforum.com/threads/inav4u-zora.77743/
[57] https://www.inav4u.com/
[61] https://forums.sailinganarchy.com/threads/i-wonder-how-many-noobs-and-idiots-will-fall-for-this-nonsense.241097/
[62] https://www.youtube.com/watch?v=SHxncGqlpng
[81] https://www.inav4u.com/terms-and-conditions
[104] https://www.inav4u.com/faqs
[117] https://github.com/SignalK/signalk-autopilot
[129] https://opencpn-manuals.github.io/main/autopilot_route/index.html
[133] https://github.com/keesverruijt/mayara
[142] https://shop.theyachtrigger.com/products/veratron-linkup-j1939-to-nmea-2000-gateway
[147] https://github.com/SignalK/signalk-server
[148] https://github.com/macjl/signalk-venus-plugin
[150] https://www.victronenergy.com/live/venus-os:large
[157] https://www.npmjs.com/package/signalk-anchoralarm-plugin
[158] https://demo.signalk.org/documentation/Guides/Anchor_Alarm.html
[159] https://unpkg.com/signalk-server@2.13.5/docs/built/features/anchoralarm/anchoralarm.html
[164] https://www.inav4u.com/news/wyhh0m68ip6haptns9nxbfd7eqsy5c
[166] https://www.inav4u.com/blog/were-taking-on-the-giants-of-marine-navigation-and-were-going-racing-to-prove-our-point
[174] https://www.inav4u.com/subscription-plans (HTTP 404 on 15 December 2026)
[179] https://www.yanmar.com/marine/product/panels/yd42/
[185] https://yanmar.com/us/news/2015/01/29/1782.html
[191] https://docs.raymarine.com/81406/en-US/latest/ImportingWaypointsOrRoutesOverNMEA2-DE58A3E8.html
[192] https://www.manualslib.com/manual/1139722/Raymarine-A65.html?page=56
