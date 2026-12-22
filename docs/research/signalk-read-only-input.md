# Signal K with no way to transmit

Status: DRAFT. Research input for OQ-CS-8 (`docs/specs/core.md`), issue #86, ADR-0006 and CORE-DP-16. This study chooses nothing. The skipper decides.
Author: Architect role, claude-sonnet-5-5, 15 Dec 2026.

## 1. Question

How can the Signal K server get NMEA 2000 data when it has no way to transmit on the bus?

This study builds on `signalk-gap-analysis.md` section 5.1: by default, Signal K transmits on a CAN interface. It does not change ADR-0006. B5 in `docs/specs/core.md` stays: Signal K is not an input to CORE.

## 2. Method and limits

1. I downloaded the npm packages on 15 Dec 2026 with `npm pack`. I read their code. I give the file path inside each package.
2. I read the kernel and socketcand documents on 15 Dec 2026.
3. I ran one bench test: canboatjs parsing candump text lines (section 5.2). I did not run Signal K. I did not test on a bus. I did not test any listen-only adapter.
4. A fact with no source, or from reading code only, carries `[VERIFY]` when a test could change it.
5. "Read on" in a source column means the date I read it: 15 Dec 2026.

Version table (npm registry, read 15 Dec 2026):

| Package | Version | Registry modified |
|---|---|---|
| signalk-server | 2.38.0 | 26 Nov 2026 |
| @signalk/streams | 6.11.0 | 26 Nov 2026 |
| @canboat/canboatjs | 3.20.0 | 18 Nov 2026 |
| @signalk/n2k-signalk | 4.7.0 | 18 Nov 2026 |
| signalk-to-nmea2000 | 2.24.0 | 19 Oct 2026 |
| @signalk/server-admin-ui | 2.38.0 | not checked |

Source links: [signalk-server](https://www.npmjs.com/package/signalk-server), [@signalk/streams](https://www.npmjs.com/package/@signalk/streams), [@canboat/canboatjs](https://www.npmjs.com/package/@canboat/canboatjs), [@signalk/n2k-signalk](https://www.npmjs.com/package/@signalk/n2k-signalk), [signalk-to-nmea2000](https://www.npmjs.com/package/signalk-to-nmea2000), [@signalk/server-admin-ui](https://www.npmjs.com/package/@signalk/server-admin-ui). To check a fact, run `npm pack <package>@<version>` and open the path given.

## 3. Answers

### 3.1 Listen-only SocketCAN interface

Question: can Signal K read a SocketCAN interface that the kernel sets to listen-only? What happens when its own sends fail?

| # | Finding | Source |
|---|---|---|
| 1 | The kernel has a controller mode `CAN_CTRLMODE_LISTENONLY` (`0x02`, "Listen-only mode"). `ip link set ... type can ... listen-only on` sets it. | [netlink.h](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/can/netlink.h), [kernel CAN doc](https://docs.kernel.org/networking/can.html), read on 15 Dec 2026 |
| 2 | The CAN core sets the capability `CAN_CAP_RO` when the mode is listen-only or restricted. | [drivers/net/can/dev/dev.c](https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/can/dev/dev.c) (`can_set_cap_info`), read on 15 Dec 2026 |
| 2a | In current mainline, `raw_sendmsg()` checks `CAN_CAP_RO` and returns `-EACCES` before it makes a frame ("no sending on a CAN device in read-only mode"). | [net/can/raw.c](https://raw.githubusercontent.com/torvalds/linux/master/net/can/raw.c), read on 15 Dec 2026 |
| 2b | In current mainline, the helper `can_dev_dropped_skb()` drops a frame when `CAN_CTRLMODE_LISTENONLY` or `CAN_CTRLMODE_RESTRICTED` is set. It logs "interface in %s mode, dropping skb" once and counts `tx_dropped`. A driver must call it in its transmit function. The reviewer reports that `mcp251x_hard_start_xmit` (MCP2515) does. I did not read that driver. | [include/linux/can/dev.h](https://raw.githubusercontent.com/torvalds/linux/master/include/linux/can/dev.h), read on 15 Dec 2026; MCP2515 call from the PR 127 review by claude-opus-5-5 |
| 2c | The `-EACCES` check comes from a 2026 patch series ("can: raw: instantly reject disabled CAN frames"). I did not find the kernel version that first has it. An older kernel (for example a Raspberry Pi OS kernel) may lack it. Then `write()` succeeds and the frame is dropped later by the driver, or not at all if the driver has no check. `[VERIFY]` the kernel version and the driver of the chosen adapter. | [netdev review thread, Jan 2026](https://lists.openwall.net/netdev/2026/01/15/75), [commit faba5860](https://mirrors.lzu.edu.cn/git/linux-nf/-/commit/faba5860fcf9a0ae49d2e484397bce44293367ff), read on 15 Dec 2026 (search result excerpts only) |
| 3 | The `canbus-canboatjs` connection (class `CanbusStream`) reads the interface with a read socket. It always makes a `CanDevice` and starts it. There is no option in version 3.20.0 to turn this off. | canboatjs 3.20.0, `dist/canbus.js` (function `connect`) |
| 4 | `CanDevice.start()` sends an ISO request for PGN 60928 at once. After 1 s it sends an address claim. After `addressClaimDetectionTime` (default 5000 ms) it sets `cansend` and sends start-up messages. After that it sends a heartbeat every 60 s. | canboatjs 3.20.0, `dist/n2kDevice.js` (`start`, `sendAddressClaim`, `sendISORequest`) |
| 5 | The write goes through the native function `writeCanFrame`. It returns `-errno` when `write()` fails (on a mainline kernel in listen-only mode: `-EACCES`, row 2a). It does not throw. The JavaScript `CanChannel.send()` does not check the return value. So a failed send raises no error and no retry. A reader sees no log line. `[VERIFY]` by test: this is a reading of the code. | canboatjs 3.20.0, `native/canSocket.cpp` (`WriteCanFrame`), `dist/canSocket.js` (`send`) |
| 6 | The code opens the write socket with an empty receive filter. The read socket has the default filter. The code leaves `CAN_RAW_LOOPBACK` on. | canboatjs 3.20.0, `native/canSocket.cpp` (`OpenCanWriteSocket`) |
| 7 | The code retries only the connection, not single frames. It reconnects after the channel stops, after an open error (5 s), and after no data for `noDataReceivedTimeout` seconds (default off). | canboatjs 3.20.0, `dist/canbus.js` (`connect`, `_setupNoDataTimer`) |
| 8 | With a listen-only interface, the address claim would not reach the bus (rows 2a to 2c). Then `cansend` still becomes true after 5 s. Signal K cannot know that its frames did not go out. `[VERIFY]` | Inference from rows 4 and 5 |

What this means for OQ-CS-8: on a current mainline kernel, a listen-only interface blocks transmit in two places: the raw socket (`-EACCES`) and the driver helper (drop). The Signal K code still tries to transmit, and ignores the result. The result depends on the kernel version: `-EACCES`, a silent drop in the driver, or (an old kernel with a driver with no check) a frame on the bus `[VERIFY]`. CORE-DP-16 asks for a test (`tools/bus-recorder/RUNBOOK.md` part 4). That test must run on the kernel and the adapter that go aboard.

### 3.2 Candump files and live candump pipes

Question: can Signal K read `candump -l` files or a live `candump` pipe? Which provider and setting?

| # | Finding | Source |
|---|---|---|
| 1 | canboatjs parses three candump text formats: candump1 (`<0x18eeff01> [8] ...`), candump2 (`can0  09F8027F   [8]  00 FC ...`), and candump3 (`(1502979132.106111) can0 09F80103#E8A2...`). | canboatjs 3.20.0, `dist/stringMsg.js` (`parseCandump1`, `parseCandump2`, `parseCandump3`) |
| 2 | The `-l` option of `candump` writes a log file in the candump3 style, one line per frame. The `-L` option prints the same style on the screen. `[VERIFY]`: I did not read the can-utils documentation. | `[VERIFY]` |
| 3 | Bench test (canboatjs 3.20.0, `FromPgn.parseString`): two candump3 lines gave PGN 129025 and PGN 129026 with the right source. A candump2 line that starts at column 0 (`can0  09F8...`) gave PGN 129026. A candump2 line with two spaces before `can0` (the layout of the default `candump` screen output) gave the error "Parser not found for input". The reason: the format test is `startsWith('can')`. | Bench test on 15 Dec 2026. Test code is a 10-line script that I did not commit. Code: `dist/stringMsg.js` (`isCandump2`) |
| 4 | In the bench test, the timestamp of the decoded candump3 message was the time of parsing, not the time in the log line. I did not find out why. This matters for replay. `[VERIFY]` | Bench test on 15 Dec 2026 |
| 5 | The server has input types `FileStream` and `Execute`. Both take a data type. The data type `NMEA2000JS` ("Actisense NMEA 2000 (canboatjs)" in the Admin UI) sends the lines to canboatjs, and then to the Signal K mapper. For `FileStream` the chain adds a timestamp throttle that plays the file at the speed of its timestamps. | signalk-streams 6.11.0, `dist/simple.js` (`pipeStartByType`, `dataTypeMapping`); signalk-server-admin-ui 2.38.0, `public/assets/ProvidersConfiguration-*.js` |
| 6 | The `Execute` input starts a shell command and reads its standard output. A command such as `candump -L can0` gives a live pipe. `[VERIFY]` by test: no test run. | signalk-streams 6.11.0, `dist/execute.js` (`startProcess`) |
| 7 | `Execute` listens for the event named in `toChildProcess` (default `toChildProcess`) and writes it to the standard input of the command. It sends `nmea2000out` data to the command only when `toChildProcess` is `nmea2000out`. A `candump` command reads no standard input, so the path is closed. | signalk-streams 6.11.0, `dist/execute.js` (`pipe`) |
| 8 | `Execute` restarts the command when it exits, by default after 60 s (`restartThrottleTime`). | signalk-streams 6.11.0, `dist/execute.js` |
| 9 | Older server code has a `canbus` type: the command `candump <interface> \| candump2analyzer`, with no `toChildProcess`. It does not emit `nmea2000OutAvailable`. It needs the canboat C programs `candump2analyzer` and `analyzer`. The Admin UI of 2.38.0 lists no `canbus` option, only `canbus-canboatjs`. So this path may need a hand edit of `settings.json`. `[VERIFY]` | signalk-streams 6.11.0, `dist/simple.js` (`nmea2000input`); [canboat README](https://raw.githubusercontent.com/canboat/canboat/master/README.md), read on 15 Dec 2026, lists both C programs |

What this means for OQ-CS-8: a recorded file is read-only by design. A live `candump -L` pipe has no path from Signal K to the bus, because `candump` only receives. Both give Signal K the same raw frames as First Mate's recorder. This keeps P15 independent of the P14 decoder (core.md B5). A pipe needs a second reader of the CAN interface. The recorder and the pipe can run on the same interface, because each is a separate read socket `[VERIFY]`.

### 3.3 Switches in Signal K and canboatjs that stop sending

Question: which settings turn off the address claim, the ISO request answers, and the PGN sends?

| # | Finding | Source |
|---|---|---|
| 1 | `CanbusStream` has no option to skip the `CanDevice`. See 3.1 row 3. | canboatjs 3.20.0, `dist/canbus.js` |
| 2 | The device options that exist are: `disableNAKs` (no NAK reply to unsupported requests), `disableDefaultTransmitPGNs`, `transmitPGNs`, `addressClaimDetectionTime`, `preferredAddress`. None of them stops the address claim or the ISO request in `start()`. | canboatjs 3.20.0, `dist/n2kDevice.js` |
| 3 | The device answers ISO requests for 60928, 126996, 126998, and 126464, and answers other requests with a NAK, only after `cansend` is true. | canboatjs 3.20.0, `dist/n2kDevice.js` (`n2kMessage`, `handleISORequest`) |
| 4 | `n2k-ip-gateway-canboatjs` has an option `actAsCanDevice` (default `true`). The Admin UI shows it as "Act as N2K device". With `false`, no `CanDevice` is made: no claim and no ISO request from the device. | canboatjs 3.20.0, `dist/n2kIpGateway.js`; Admin UI 2.38.0 |
| 5 | With `actAsCanDevice` false, `sendPGN` has no gate. It still writes to the TCP socket any PGN that arrives on `nmea2000out` or `nmea2000JsonOut`. The gateway also emits `nmea2000OutAvailable` on connect, with or without the device. So the server discovery sweeps and the `n2k-signalk` meta-data requests start and go to the gateway. The switch removes the device behaviour, not the ability to send. | canboatjs 3.20.0, `dist/n2kIpGateway.js` (`sendPGN`) |
| 6 | The server itself emits `nmea2000JsonOut`. It sends ISO requests (PGN 59904) from the device-discovery code. It starts 5 s, 3 min and 10 min after the event `nmea2000OutAvailable`. A user action in the Admin UI (device configuration) sends PGN 126208 commands and ISO requests. | signalk-server 2.38.0, `dist/interfaces/n2k-discovery.js` (`n2kOutListener`, `sweepAfter`, `n2kConfigDevice`) |
| 7 | `@signalk/n2k-signalk` also sends ISO requests (PGN 59904) for meta data, but only after `nmea2000OutAvailable`. Before that it logs "skipping request" in debug mode. | n2k-signalk 4.7.0, `dist/n2kMapper.js` (`requestMetaData`); signalk-streams 6.11.0, `dist/n2k-signalk.js` |
| 8 | Providers that emit `nmea2000OutAvailable`: the CAN device (after claim), `actisense-serial`, `ikonvert`, `n2kIpGateway`, `maretron-ipg`, `w2k01`, `ydgw02`, `canboat-csv`, and `Execute` only when `toChildProcess` is `nmea2000out`. I found no emit in `FileStream`, in `tcp`, in `udp`, or in `Execute` with another `toChildProcess`. | Greps over canboatjs 3.20.0 `dist/` and signalk-streams 6.11.0 `dist/` |
| 9 | The server also sets `app.isNmea2000OutAvailable` from this event. | signalk-server 2.38.0, `dist/index.js` (line 572 to 574) |
| 10 | Plugins send on their own. `signalk-to-nmea2000` emits `nmea2000JsonOut` for each conversion that has `enabled` set in its options. A conversion that is not enabled does not send. `[VERIFY]` the default for each conversion. | signalk-to-nmea2000 2.24.0, `index.js` (lines 112 to 113 and 165 to 166) |
| 11 | The Admin UI "playground" and the Autopilot API can emit to the same events. I read the playground only (it emits `nmea2000out` or `nmea2000JsonOut`). I did not read the Autopilot API code. `[VERIFY]` | signalk-server 2.38.0, `dist/interfaces/playground.js` |

What this means for OQ-CS-8: no setting in canboatjs 3.20.0 turns a direct SocketCAN connection into a receive-only one. The reliable switch is the choice of input. When the input never emits `nmea2000OutAvailable` and has no write path (file, `candump` pipe), the server discovery and `n2k-signalk` do not send. A plugin that emits `nmea2000JsonOut` has no listener then. This second point is a reading of the code. `[VERIFY]` by test with a bus monitor.

### 3.4 One-way raw frame feeds over TCP or UDP

Question: can Signal K read raw frames from a TCP or UDP feed that is one-way by design?

| # | Finding | Source |
|---|---|---|
| 1 | The `tcp` input has two write paths: each event named in `outEvent`, and each event named in `toStdout` (written with a line end). The `udp` input writes only for `outEvent`. The Yacht Devices, NavLink2 TCP, and W2K-1 types set `outEvent`. The Yacht Devices USB and iKonvert serial types set `toStdout` (`ydwg02-out`, `ikonvertOut`). The `navlink2-udp-canboatjs` type sets neither. | signalk-streams 6.11.0, `dist/tcp.js`, `dist/udp.js`, `dist/simple.js` (`nmea2000input`) |
| 2 | `udp` binds a port and listens. It sends only when `outEvent` and `port` are set. A UDP input that you set with `NMEA0183` or `navlink2-udp-canboatjs` receives only. | signalk-streams 6.11.0, `dist/udp.js` |
| 3 | The generic gateway `n2k-ip-gateway-canboatjs` takes `format` (candump1, candump2, candump3 default, ydraw, actisense, actisense-n2k-ascii, pcdin) and `host`/`port` (default 2599). It is a TCP client. It can write to the socket (3.3 row 5). | canboatjs 3.20.0, `dist/n2kIpGateway.js`; Admin UI 2.38.0 |
| 4 | `canboat-csv-canboatjs` reads port 2603 (default) and writes to port 2600. The two ports are separate. Whether the write port can be left unused: `[VERIFY]`. | signalk-streams 6.11.0, `dist/simple.js` comment in `nmea2000input` |
| 5 | `socketcand` serves CAN frames over TCP. Its raw mode (`< rawmode >`) delivers all frames as `< frame can_id seconds.useconds [data]* >`. The same session can send frames with `< send can_id can_dlc [data]* >` in raw mode. So it is not one-way by design. I found no read-only option for a client. A `listen_only` control exists at the bus level and needs libsocketcan. | [socketcand protocol.md](https://raw.githubusercontent.com/linux-can/socketcand/master/doc/protocol.md), read on 15 Dec 2026 |
| 6 | I found no Signal K input type that reads the `socketcand` protocol. The `frame` line is not one of the formats in 3.2 row 1. A bridge program is needed (for example a small script that turns `frame` lines into candump3 lines, into `n2k-ip-gateway`). `[VERIFY]` | Search of signalk-streams 6.11.0 and canboatjs 3.20.0 for "socketcand": no hit |
| 7 | A hardware or network guard makes a feed one-way: a gateway whose firmware has no transmit path, a UDP-only feed from a gateway that accepts no return traffic, or a firewall rule. I have no source for a gateway model. `[VERIFY]` | `[VERIFY]` |

What this means for OQ-CS-8: a TCP feed from a gateway is a two-way link in the Signal K code. One-way is a property of the gateway or the network, not of Signal K. A UDP input has the least code path to send (3.4 row 2) but it needs a source that offers UDP.

## 4. Methods compared

| Method | Transmit possible? | What is lost | Source |
|---|---|---|---|
| A. `canbus-canboatjs` on a listen-only SocketCAN interface | Code: yes (claim, ISO requests, heartbeat, plugin PGNs). Mainline kernel: blocked (`-EACCES` in `raw.c`, then a drop in drivers that call `can_dev_dropped_skb`). Older kernel or a driver with no check: `[VERIFY]`. Failed sends raise no error in Signal K. | Own device on the bus (by design). Product info for other devices depends on requests that the server cannot send: devices that answer only on request are not identified `[VERIFY]`. | 3.1 |
| B. `canbus-canboatjs` on a normal SocketCAN interface | Yes. Claims address, sends requests, answers requests. | Nothing. This is the default. It conflicts with CORE-DP-16 and hard rule 2. | 3.1, `signalk-gap-analysis.md` 5.1 |
| C. `FileStream` of a candump3 file, data type `NMEA2000JS` | No. No path to a bus. | Live data. The file must be played at its own speed. The timestamp in the log line may not reach the delta (3.2 row 4). Device list and meta data come only from frames in the file. | 3.2 |
| D. `Execute` with `candump -L <if>`, data type `NMEA2000JS` | No from Signal K: `candump` has no standard input path. `nmea2000out` is not connected. | No claim, no ISO request, so no active discovery. Product info only when other devices send it unasked `[VERIFY]`. Needs a second reader on the interface. | 3.2, 3.3 |
| E. Legacy `canbus` type (`candump \| candump2analyzer`) | No, same as D. | Needs the canboat C tools. Not in the 2.38.0 Admin UI. | 3.2 row 9 |
| F. `n2k-ip-gateway-canboatjs` with `actAsCanDevice` false | Yes in the code. The gateway emits `nmea2000OutAvailable`, so discovery sweeps and meta-data ISO requests (PGN 59904) go to the gateway socket (3.3 row 5). Whether the gateway puts them on the bus depends on the gateway. | No claim. No own device. | 3.3, 3.4 |
| G. Gateway TCP types (`ydwg02`, `navlink2`, `w2k-1`) | Yes in the code (`outEvent` or `toStdout` set). The gateway decides. | Depends on the gateway. | 3.4 |
| H. UDP input without `outEvent` (not a `tcp` input: it has `toStdout`) | No in the code. | Needs a gateway with a UDP output. | 3.4 |
| I. `socketcand` in raw mode | Yes at the protocol level (`send`). No Signal K input exists. | A bridge is needed. | 3.4 |
| J. Feed from First Mate P14 (a candump3 or Signal K delta feed) | Depends on the form of the feed. A candump3 text feed has no path to the bus. | P15 independence: Signal K then shows CORE values, not an independent decode (core.md OQ-CS-8). | core.md; 3.2 |

## 5. What Signal K loses without transmit

| Item | Why | Source |
|---|---|---|
| Active device discovery | The server sends discovery sweeps only after `nmea2000OutAvailable` (3.3 rows 6 and 8). | `dist/interfaces/n2k-discovery.js` |
| Product information, meta data | `n2k-signalk` asks devices for PGN 126996 and others only after `nmea2000OutAvailable` (3.3 row 7). Source names and models then show only when a device sends them without a request. | `dist/n2kMapper.js` |
| Own N2K device identity | No claim. Other devices do not see Signal K. This is the goal. | 3.1 |
| Alert PGNs from `signalk-to-nmea2000` | Cannot reach the bus. This is the goal. CORE-AB-15 then needs First Mate's own sender (gap analysis 5.1). | gap analysis 5.1 |
| Admin UI device configuration (PGN 126208) | The commands have no path. | 3.3 row 6 |
| Passive device list | Not lost: the discovery code also listens to `N2KAnalyzerOut`, so claims and product frames that pass on the bus are used `[VERIFY]` by test on a bus. | `dist/interfaces/n2k-discovery.js` (`n2kListener`) |

## 6. Open points that need a test

| # | Point | Test |
|---|---|---|
| 1 | What `write()` returns on the chosen listen-only adapter and kernel: `-EACCES`, success with a drop, or a frame on the bus. Also the kernel version that adds the `raw.c` check. | Bench: send from a test socket on the aboard kernel. Read the return, `tx_dropped`, and a monitor. |
| 2 | Whether method A shows any frame from Signal K on a second monitor with listen-only on. | `RUNBOOK.md` part 4 with Signal K running. |
| 3 | Whether method D gives a device list on a real bus, and how much product data is missing. | Run D for 24 h on the bench or aboard. Compare with method B. |
| 4 | The timestamp from a candump3 file. | Replay a file. Compare the delta times with the log times. |
| 5 | The defaults of each `signalk-to-nmea2000` conversion. | Read the plugin settings in a clean install. |
| 6 | The Autopilot API and other plugins that emit `nmea2000out`. | Search installed plugins for `nmea2000out` and `nmea2000JsonOut`. |

## 7. Statements that this study does not make

- It does not choose a method. The skipper decides OQ-CS-8.
- It does not say that any method is safe for the alarm path. B5 in core.md keeps Signal K out of P3.
- It gives no price and no gateway model.
