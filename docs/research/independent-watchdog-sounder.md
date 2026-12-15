# Independent watchdog and second sounder: hardware options

Status: DRAFT. Research input for OQ-CS-6 (P12), CORE-AB-05, AC-CORE-2, AC-CS-10, and ADR-0014. This study chooses nothing. The skipper decides.
Author: Architect role, claude-sonnet-5-5, 15 Dec 2026. Issue 123, offline item O18.

## 1. Question

Which hardware can be P12, the independent watchdog and sounder 2 (core.md section 3.1, B8)? P12 must not share a single point of failure with the host power.

## 2. Method and limits

- The author read each source page on 15 Dec 2026 (the "read on" date).
- A fact has a link. A fact with no source is `[VERIFY]`.
- The author did not open some primary documents. A site blocked the fetch (HTTP 403), or the page showed no specification. Where this happens, the row says so. Then the value is a search-result summary of that source. Treat it as `[VERIFY]` until someone opens the datasheet.
- Prices are as the page shows them. They are not all ex VAT. The currency is given.
- Assumptions from the issue: S1 (the heartbeat is a simple electrical signal or a serial message; the link is `[STACK]`, ADR-0014) and S2 (12 V or 24 V DC is available as an independent supply).
- The products are examples of a type. They are not a shortlist.

## 3. Types and facts

### 3.1 Type A: small microcontroller board with relay and buzzer

Example: Waveshare RP2350-Relay-6CH (6 relays, built-in buzzer, DIN-rail case, RS485).

| Item | Fact | Source |
|---|---|---|
| Supply | 7 to 36 V DC at a screw terminal. 5 V by USB-C. | [Waveshare wiki](https://www.waveshare.com/wiki/RP2350-Relay-6CH), [CNX Software](https://www.cnx-software.com/2025/07/11/industrial-6-channel-rp2350-relay-module-offers-rs485-interface-raspberry-pi-pico-hat-support/) |
| Current draw | Not stated. `[VERIFY]` | Waveshare wiki |
| Backup power | None on the board. A battery or a UPS must come from outside. `[VERIFY]` | Waveshare wiki (no battery stated) |
| Sounder | Built-in buzzer. No dB value is given. `[VERIFY]` | Waveshare wiki |
| Relay | 10 A at 250 V AC or 30 V DC. Each relay is isolated. | CNX Software, Waveshare wiki |
| Relay contact form | 1 NO and 1 NC. | [Waveshare product page](https://www.waveshare.com/rp2350-relay-6ch.htm) |
| Temperature range | Not stated. The wiki warns against high-temperature and humid use. `[VERIFY]` | Waveshare wiki |
| Ingress rating | No IP rating. It has a DIN-rail ABS case, 145 x 90 x 40 mm. | CNX Software |
| Host-failure detection | None built in. The firmware must read the heartbeat. The RS485 port is isolated. The wiki does not mention a pulse input, so a pulse needs a free GPIO or the serial link. `[VERIFY]` | Waveshare wiki |
| Price | 26.99 USD (Waveshare store), 32.50 USD (AliExpress), 38.99 USD (Amazon), as reported on 11 Jul 2025. | CNX Software |

Other boards in the same search, not read in detail: Sfera Labs Iono RP (RP2040 PLC, 12 to 24 V supply, power relays, RS-485) [CNX Software](https://www.cnx-software.com/2021/10/09/iono-rp-industrial-plc-with-a-raspberry-pi-rp2040-mcu/?amp=1). The author reports only the search summary.

What it means for OQ-CS-6:

- The firmware is code that First Mate owns. It needs its own test and its own on-chip watchdog. `[VERIFY]`
- The board has no certification in the cited pages. `[VERIFY]`
- The sounder level is unknown.

### 3.2 Type B: external hardware watchdog relay

Example: Red Lion 6HBWDOG1 (DIN-rail heartbeat watchdog relay).

The author could not open the Red Lion data sheet. The PDF link redirected to another site. The Crescent Electric listing (a distributor, not the data sheet) opens and gives a specification table. A reviewer read it on 15 Dec 2026. Values from it are marked "Crescent". Values only from a search-result summary of the data sheet stay `[VERIFY]`.

| Item | Fact | Source |
|---|---|---|
| Supply | 10 to 30 V DC coil. | Crescent: [Crescent Electric listing](https://www.crescentelectric.com/product/646093/watchdog-relay) |
| Current draw | Not found. Crescent lists "10 mA at 24 V DC" as the amperage rating. It is not clear if this is supply current or input current. `[VERIFY]` | Search summary of the [Red Lion data sheet](https://www.redlion.net/sites/default/files/138/3989/Watchdog%20Data%20Sheet_0.pdf) |
| Backup power | None. External supply only. `[VERIFY]` | Not stated |
| Sounder | None. The Form C relay drives an external sounder. | [IPD listing](https://www.ipd.com.au/red-lion-6hbwdog1-heartbeat-watchdog-relay-form-c-relay-output-din-rail-mount) (Form C relay output, DIN-rail mount) |
| Relay | Form C. 2 A at 30 V DC. `[VERIFY]` | Search summary of data sheet |
| Temperature range | -40 to 80 deg C. | Crescent |
| Marine approvals | Crescent lists ABS, DNV No. 2.4, and Lloyd's certified, and "Maritime" as an application. The approval scope and the current certificates are `[VERIFY]`. | Crescent |
| Ingress rating | IP30 enclosure, screw terminals. | Crescent |
| Host-failure detection | Heartbeat pulse from the host, 1 to 50 Hz (Crescent). The timeout is set between about 1 s and 200 s. A footnote warns that a 1 Hz pulse may not work at the 1 s setting. Timeout and footnote: `[VERIFY]` | Search summary of data sheet. The [user manual](https://manualmachine.com/redlion/watchdog6hbwdog1/20422092-user-manual) says it acts when the processor stops toggling its heartbeat output. The author could not open it (HTTP 403). |
| Price | Not shown. The IPD page asks for a login. `[VERIFY]` | IPD listing |

Other timer relays in the search (WAGO 857, Crouzet): general timers. The search results do not describe a pulse-retrigger watchdog function. Not assessed. [RS listing](https://uk.rs-online.com/web/p/timer-relays/2792535)

What it means for OQ-CS-6:

- The type fits the "pulse stops, contact changes" model in B8 with no custom firmware. `[VERIFY]`
- A separate sounder and a separate backup supply are still needed.
- Type B is the only type here with listed marine class approvals (Crescent). Check the certificates `[VERIFY]`. Types A and C list none in the cited pages.

### 3.3 Type C: marine alarm panel or bilge alarm with contact input and own sounder

Three examples. All three are made for water-level or switch inputs. None is made for a heartbeat. A heartbeat watchdog would drive the contact input. That use is outside the stated purpose of these products.

| Item | Whale BE9005B high-water alarm panel | Aqualarm bilge water level warning system | Index Marine C-BE16 4-station alarm |
|---|---|---|---|
| Supply | 12 V DC (5 to 15 V DC) | 12 V, 24 V, or 32 V (32 V special order) | 12 V or 24 V DC |
| Current draw | Maximum 130 mA | Not listed | "Very low" (no value) |
| Backup power | Not stated | Not stated | Not stated |
| Sounder level | 92 to 103 dB, no distance given | "Loud, 100 dB" bell, no distance given | Not stated |
| Inputs | Whale sensors or float switch | Float switch in the kit | 4 inputs: sensors or switch contacts |
| Temperature | Not found `[VERIFY]` | Not found `[VERIFY]` | Not stated. Mount away from heat and moisture. |
| Ingress rating | IP20 (reseller text) | Not stated | Not stated |
| Host-failure detection | Contact input. The panel alarms when the contact makes or breaks. Which one is `[VERIFY]`. | Float switch only | Contact input. Polarity `[VERIFY]` |
| Price | 77.38 GBP, VAT status not stated (ASAP) | 107.77 USD (12 V), 109.19 USD (24 V), a US shop, not ex VAT | Not stated |
| Source | [Aquafax](https://aquafax.co.uk/products/whale-high-water-alarm-panel-w-be9005b) (my fetch was blocked; the reviewer opened it), [ASAP](https://www.asap-supplies.com/products/whale-be9005b-bilge-alarm-for-high-water-level-w-be9005b) | [Fisheries Supply](https://fisheriessupply.com/aqualarm-bilge-water-level-warning-system-bws) | [Index Marine](https://indexmarine.acrogen.myzen.co.uk/be16.html) |

The C-BE16 page also lists "additional remote sounder connection available" and a silence within 30 s to save battery. The Aqualarm kit has no contact input, because it holds its own float switch.

What it means for OQ-CS-6:

- This type gives a sounder with a dB value and a marine product line.
- The 12 V only Whale panel fits only a 12 V supply (S2 allows 12 V or 24 V).
- The author found no pulse or heartbeat input. A separate watchdog stage (type A or B) must still turn "pulse stopped" into a contact.
- Silence behaviour: the C-BE16 silences itself in 30 s. That may conflict with a continuous sounder 2 `[VERIFY]` (CORE-AB requirements on silence).

### 3.4 Not researched

- A certified marine alarm unit with a heartbeat input. The author found none in these searches. This is an absence in these searches only, not proof.
- A bus-powered NMEA 2000 alarm device. It depends on the same host-side bus, and ADR-0002 limits transmission. Not assessed.

## 4. Host-side hardware watchdog: what it can and cannot cover

Source facts:

- The Linux watchdog API: a user-space daemon writes to `/dev/watchdog` at set intervals. If the pings stop (RAM error, kernel bug), the hardware resets the system after the timeout. The default rule: when the device is closed, the watchdog is disabled, unless the driver supports Magic Close. If the driver supports Magic Close, a close without the magic character makes the driver assume that user space died, and the reboot happens. So a daemon that crashes can disable the host watchdog, unless the driver has Magic Close or `nowayout` is set. With `nowayout`, the watchdog cannot be disabled once started. [Linux kernel watchdog API](https://docs.kernel.org/watchdog/watchdog-api.html)
- `WDIOC_SETTIMEOUT` may give a different timeout than requested, because of hardware limits. Same source.
- On Raspberry Pi boards with the BCM2835 watchdog, the maximum timeout is about 15 s. The register limit is the cause. A 2023 kernel patch fixes ioctl handling above 15 s. [LKML patch](https://lists.infradead.org/pipermail/linux-arm-kernel/2023-November/880681.html), [FreeBSD commit](https://reviews.freebsd.org/rS275660)
- A guide enables it with `dtparam=watchdog=on` and sets `watchdog-timeout = 15`. [OARC wiki](https://wiki.oarc.uk/rpi-watchdog)
- The author found no source for the Pi 5. Pi 5 watchdog limits are `[VERIFY]` (read `wdctl` on a real board).

What this means, as logic and not as a sourced claim (all `[VERIFY]` until tested):

| Failure | Host watchdog | Independent P12 |
|---|---|---|
| Kernel hang | Resets the host | Sounds when the heartbeat stops |
| CORE hang, host alive | Covers it only if the CORE heartbeat feeds it. It then resets the host and sounds nothing. | Sounds (B8) |
| Host power loss | Gone with the host. Cannot sound anything. | Sounds, if on its own power (S2) |
| Reset loop | Hides the fault. Each reset looks like recovery. | Sees the missing heartbeat during each reboot |
| Sounder or wiring fault | No coverage | No coverage unless a self-test exists |

So a host-side watchdog resets the host. It does not alert a person. It shares the host power. It cannot satisfy AC-CORE-2 (pulled-plug test) alone.

## 5. Open questions for the skipper

- OQ-CS-6 stays open. This file does not close it.
- The watchdog time is OQ-CORE-4. The Red Lion type has a 1 s to 200 s range `[VERIFY]`. The Pi watchdog maximum is about 15 s on older boards.
- Which independent supply and backup battery? `[ABOARD]`
- The heartbeat link is `[STACK]` (ADR-0014).
- Does sounder 2 need a marine approval? `[VERIFY]`
