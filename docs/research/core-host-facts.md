# CORE host: facts for ADR-0014

Status: DRAFT research input. It chooses nothing. It does not edit ADR-0014.
Date read: 15 Dec 2026 (all sources). Author: Claude (claude-sonnet-5-5), role architect. Issue: #111.

## Rules for this file

- Each fact line gives a source link. A fact with no source says `[VERIFY]`.
- "Not stated" means the page was read and does not give the fact. It does not mean the product lacks the feature.
- Web pages were read through a fetch tool that summarises the page. A reviewer must check each key number against the page.
- Prices are ex VAT where the source says so. No price is older than 6 months unless marked. Several prices are not ex VAT or have no date: they are marked.
- Assumption K1: no new option is added. Products that fit no option are in "Other".
- Assumption K2: a third-party measurement counts as a source and is marked "third-party measurement".

## 1. Option A: Raspberry Pi 5 with a CAN HAT

| Fact | Value | Source |
|---|---|---|
| CPU and Rust target | BCM2712, 64-bit Arm Cortex-A76, quad core, 2.4 GHz. Target `aarch64-unknown-linux-gnu`. The Rust target name is from general knowledge, not from a source [VERIFY]. | [Pi 5 product page](https://www.raspberrypi.com/products/raspberry-pi-5/) |
| Power input | 5 V / 5 A DC through USB-C, with Power Delivery | [Pi 5 product brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf) |
| Idle power | 1.8 W at the wall with the official 5 A supply (third-party measurement, Kill-A-Watt). Idle varied by up to 1 W between supplies. | [Jeff Geerling](https://www.jeffgeerling.com/blog/2023/answering-some-questions-about-raspberry-pi-5/) |
| Idle power with NVMe SSD | About 2.75 W (third-party measurement, forum) | [Pimoroni forum](https://forums.pimoroni.com/t/pi-5-power-consumption/23959/8) |
| Typical and maximum power | Peak about 12 W (third-party report, not a meter photo). Raspberry Pi white paper lists minimum 4 to 5 W. These two sources disagree on the idle value: see finding F3. | [Raspberry Pi white paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-010139-WP-1-Use-case-specific%20thermal%20performance%20of%20Raspberry%20Pi%20SBCs.pdf), [eeNews Europe](https://www.eenewseurope.com/en/power-and-cooling-challenges-of-the-raspberry-pi-5) |
| Power when halted | 1 to 2 W by default, about 0.01 W with `POWER_OFF_ON_HALT=1` (third-party; the post warns that some HATs fail with the 3.3 V rail off). The post was read through a search summary, not in full: `[VERIFY]` the numbers. | [Jeff Geerling](https://www.jeffgeerling.com/blog/2023/reducing-raspberry-pi-5s-power-consumption-140x/) |
| Operating temperature | 0 °C to 70 °C | Pi 5 product brief (link above) |
| Thermal throttle | Stress test reached 86.7 °C and throttled from 2.4 to 1.5 GHz without active cooling (third-party). Raspberry Pi defines the SoC limit as 85 °C. | [Notebookcheck](https://www.notebookcheck.com/Raspberry-Pi-5-Der-neue-Einplatinenrechner-ist-schnell-und-heiss.763374.0.html), [Pi docs](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) |
| CAN interfaces | None on the board. Pi 5 has no CAN. A HAT adds it. | Pi 5 product page (CAN not listed) |
| CAN HAT example | Waveshare 2-CH CAN HAT: two MCP2515 controllers and two CAN transceivers. Power isolation and a digital signal isolator. Two channels. Waveshare lists Pi Zero to 4B; its FAQ says it also works with Pi 5. Operating temperature not stated. | [Waveshare wiki](https://www.waveshare.com/wiki/2-CH_CAN_HAT) |
| HAT power input and price | Operating voltage 5 V. The Waveshare wiki gives no wide-range DC terminal for this HAT. An earlier draft quoted "7 to 36 V" from an Elektor listing. The link is dead and the maker page does not give it: the claim is removed (finding F9). $21.99 USD (Waveshare store, not ex VAT, EUR price `[VERIFY]`). | [Waveshare wiki](https://www.waveshare.com/wiki/2-CH_CAN_HAT), [Waveshare store](https://www.waveshare.com/product/raspberry-pi/hats/2-ch-can-hat.htm) |
| Hardware watchdog | Not stated on the product page. The Linux driver `bcm2835_wdt` has a hardware maximum of about 15 s. Whether Pi 5 uses it with the same limit is `[VERIFY]`. | [kernel patch discussion](https://lists.infradead.org/pipermail/linux-arm-kernel/2023-November/880681.html) |
| Storage | microSD, or NVMe SSD through a HAT. SSD choice is in ADR-0008. | [Pimoroni forum](https://forums.pimoroni.com/t/pi-5-power-consumption/23959/8) (NVMe base) |
| RTC | RTC on board, powered from an external battery | Pi 5 product brief |
| Conformal coat | Not stated. `[VERIFY]` | none |
| Product life | In production until at least January 2036 | Pi 5 product brief |
| Price | Pi 5 8 GB: EUR 97.99 to 106.99 ex VAT at Bechtle (four country pages, undated snapshot). The Pi 5 16 GB is $305 on the Raspberry Pi page. | [Bechtle IT](https://www.bechtle.com/it-en/shop/raspberry-pi-5-8gb-single-board-pc--4785764--p), [Bechtle AT](https://www.bechtle.com/at-en/shop/raspberry-pi-5-8gb-single-board-pc--4785764--p) |

## 2. Option B: industrial fanless computer

All three products use a Raspberry Pi Compute Module 5 (same BCM2712, target `aarch64`). This confirms the ADR text "Some are built on a Raspberry Pi Compute Module".

| Fact | EDATEC ED-IPC3630 | Revolution Pi RevPi Connect 5 | PiLink PL-R5 (DIO CAN IP65) |
|---|---|---|---|
| DC input | 9 to 36 V | 10.8 to 28.8 V (24 V typical) | 9 to 40 V (PL-R5M: 10.7 to 28.8 V) |
| Power draw | Up to 24 W maximum. Typical `[VERIFY]` | Maximum 22 W with 2 x 900 mA USB load. Average "usually well below 6 W without HDMI" (maker) | `[VERIFY]` |
| Operating temperature | -25 to 60 °C | -25 to 60 °C. The German datasheet says the limit applies to typical use, not maximum load. | -20 to 60 °C |
| CAN interfaces | 2, 3 kV isolation | 1 or 2, depending on variant. Each isolated, software-switchable termination. | 2. Isolation not stated. |
| Hardware watchdog | Hardware present. Software support not yet there (CNX). | Two: internal and in the RTC module. None active by default. | Built in |
| Storage | eMMC 16/32/64 GB. Optional NVMe. microSD for data only. | eMMC 32 or 64 GB | Up to 64 GB eMMC. microSD slot. |
| Fanless | Not stated | Passive cooling with heat sink | Not stated |
| Conformal coat | Not stated | Not stated | Not stated |
| Product life or end of life | Not stated | Not stated | Not stated |
| Price | From $300 (DigiKey, ED-IPC3632-10432-S, 4 GB, 32 GB eMMC; not ex VAT). Most others out of stock. | Not on the page `[VERIFY]` | Not published. Contact the maker. |
| Sources | [CNX](https://www.cnx-software.com/2025/03/24/edatec-ed-ipc3630-raspberry-pi-cm5-powered-industrial-pc-di-docan-bus/) | [Revolution Pi docs](https://revolutionpi.com/documentation/revpi-connect-5), [Mouser datasheet](https://au.mouser.com/datasheet/3/5999/1/Datasheet_RevPi_Connect_5.pdf) | [CNX](https://www.cnx-software.com/2026/02/11/pilink-pl-r5-r5m-series-ip20-ip65-industrial-pcs-powered-by-raspberry-pi-cm5/) |

Note: the Raspberry Pi 5 board range (0 to 70 °C) is wider than the "narrower" ADR text suggests at the top, and narrower at the bottom. The industrial boxes found give -25 or -20 °C at the cold end and 60 °C at the hot end. See finding F2.

## 3. Option C: two Raspberry Pi units

No new fact. Power is two times the Option A value (ADR text). Idle sums: about 3.6 to 5.5 W from the Option A third-party measurements. Failover is a design question, not a product fact.

## 4. Option D: recorder host as CORE host

No product fact. The recorder host is the Option A board family (ADR-0008). The A facts apply. ADR-0008 text and CORE-DP-16 apply as ADR-0014 states.

## 5. Option E: Victron GX device

| Fact | Value | Source |
|---|---|---|
| Models that run Venus OS Large | Ekrano GX, Cerbo GX, Cerbo-S GX, Venus GX, Octo GX, MultiPlus-II GX, EasySolar-II GX. Certain Raspberry Pi models too. | [Victron Venus OS Large](https://www.victronenergy.com/live/venus-os:large) |
| Supply voltage (Cerbo GX MK2 and MK3) | 8 to 70 V DC | [Cerbo GX manual](https://victronenergy.com.au/media/pg/Cerbo_GX/en/technical-specifications.html) |
| Operating temperature (Cerbo GX MK2 and MK3) | -20 to +50 °C | same |
| CAN ports (Cerbo GX MK2 and MK3) | VE.Can 1 isolated, VE.Can 2 non-isolated | same |
| Power (Cerbo GX, version `[VERIFY]`) | About 2.8 W at 12 V without screen; up to 4.8 W with GX Touch (forum quoting datasheet, third-party). Another forum user says the manual gives no figure. | [Victron forum](https://communityarchive.victronenergy.com/questions/290082/minimale-stromstarke-fur-cerbo-gx-netzteil%EF%B9%96childToView=290256.html), [Victron forum](https://community.victronenergy.com/answers/170604/view.html) |
| Custom software | Venus OS Large adds Node-RED and Signal K. Victron gives no support for advanced use of these. Root file system changes are overwritten at the next Venus OS update. Node-RED files and manual Signal K plugins on the data partition stay. | Victron Venus OS Large page |
| Watchdog, CPU, price (EUR ex VAT) | Not found. `[VERIFY]` | none |

The Victron table gives the values above for the Cerbo GX MK2 and MK3. The GX model aboard is still open (ADR-0014 Q-04), so the version is `[VERIFY]`.

## 6. Update tools

| Tool | Licence | A/B support | Raspberry Pi support | Source |
|---|---|---|---|---|
| RAUC | LGPL-2.1 or later | Yes, "Symmetric setup (Root-FS A & B)" | Not on the project page. Community layer meta-rauc-community has Pi 5 examples with U-Boot (2025 slides). Bootlin built a Pi 5 setup without U-Boot. | [RAUC GitHub](https://github.com/rauc/rauc), [RAUC docs](https://rauc.readthedocs.io/en/latest/), [Bootlin write-up](https://www.slideshare.net/slideshow/refactoring-meta-rauc-community-cleaner-code-better-maintenance-more-machines/279228002) |
| SWUpdate | GPL-2.0 with OpenSSL exception (control library LGPL-2.1, Lua extensions MIT) | The project pages say "fail safe and atomic update" and fallback with the bootloader. They do not use the term A/B. A vendor guide describes a double-copy layout. | The README names RPi3 as an evaluation board. Pi 5 `[VERIFY]`. | [SWUpdate GitHub](https://github.com/sbabic/swupdate), [swupdate.org](https://swupdate.org/), [Variscite guide](https://dev.variscite.com/dart-6ul/yocto/swupdate-guide/) |
| Mender | Apache-2.0 (client). A hosted server is commercial. | Yes, dual rootfs with rollback. Open client needs a bootloader and a partition layout (meta-mender). | Pi 5: community integration, Yocto scarthgap, U-Boot. Tested on the Pi 5 4 GB only. Changes to `config.txt` need the boot partition, outside A/B. | [Mender GitHub](https://github.com/mendersoftware/mender), [Mender Hub Pi 5](https://hub.mender.io/t/raspberry-pi-5/6689) |
| Pi firmware `tryboot` | Part of the Pi firmware | `autoboot.txt` and `tryboot` choose the boot partition for A/B. The page says a production system also needs partition layout and update tooling. | Pi 4 and Pi 5 per the Pi docs page. Pi 5 scope `[VERIFY]`. | [Pi config.txt docs](https://www.raspberrypi.com/documentation/computers/config_txt.html) |

## 7. Listen-only CAN in SocketCAN (CORE-DP-16, core.md B4a)

| Fact | Value | Source |
|---|---|---|
| Command | `ip link set can0 type can bitrate <rate> listen-only on` | [Linux CAN docs](https://www.kernel.org/doc/html/latest/networking/can.html) (the `ip link` synopsis lists `listen-only { on | off }`) |
| Driver support, MCP2515 | The `mcp251x` driver sets `CAN_CTRLMODE_LISTENONLY` as a supported mode and writes `CANCTRL_REQOP_LISTEN_ONLY`. | [mcp251x.c](https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/can/spi/mcp251x.c) |
| Per interface | The mode is set for each interface. One interface can be listen-only while the other is not. This follows from the `ip link` syntax. No source states it in words. `[VERIFY]` on hardware. | inference |
| Other CAN hardware | Each driver sets its own supported modes. The CAN docs say to read the driver Kconfig. Check each candidate (RevPi, EDATEC, PiLink, GX). | Linux CAN docs |
| Hardware proof | A bench test (RUNBOOK part 4) must prove no frame leaves a listen-only port. It is not a research fact. | CORE-DP-16 |

## 8. Other

- Pi 5 has a price on its own page for the 16 GB model only ($305). The 8 GB price above comes from Bechtle.
- Waveshare CM5-HMI-BOX has RS485 and RS232, a fan, and no CAN. It fits no option.
- OpenEmbed EdgeLogix-1145 is a CM5 fanless controller with isolated RS485 and RS232. CAN not stated. [Hackster](https://www.hackster.io/news/openembed-s-edgelogix-1145-brings-the-raspberry-pi-compute-module-5-to-bear-on-industrial-automation-00bfe760d0a5)
- No x86 industrial box was checked. Option B names "ARM or x86". `[VERIFY]` for x86.

## 9. Findings

- F1. ADR-0014 says "Some [Option B boxes] are built on a Raspberry Pi Compute Module". Confirmed for three products. All use the same SoC as Option A, so the Rust build target is the same (aarch64).
- F2. ADR-0014 says the Option A temperature range is "narrower than an industrial board". Sources: Pi 5 is 0 to 70 °C. The three industrial boxes are -25 or -20 to 60 °C. The industrial boxes are wider at the cold end (-25 °C against 0 °C). The Pi 5 is wider at the hot end (70 °C against 60 °C). The total span is similar (70 K against 80 to 85 K). The ADR text is only true for cold. This file does not decide which end the boat needs.
- F3. Pi 5 idle power: Raspberry Pi white paper says minimum 4 to 5 W. Two third-party measurements say 1.8 to 2.75 W. The sources conflict. No choice is made here. A meter on the real board is the way to settle it.
- F4. ADR-0014 says Option B costs "perhaps 3 to 10 times Option A". One data point: EDATEC from $300 (not ex VAT) against EUR 98 to 107 ex VAT for the Pi 5 8 GB. That is about 3 times, before the HAT, supply, and SSD. The RevPi and PiLink prices are missing.
- F5. Option E says "a vendor update can remove the custom package". Victron says root file system changes are overwritten at an update. Node-RED files and manual Signal K plugins on the data partition stay. So the ADR text is correct for root file system changes and not for data-partition packages. Victron also gives no support for advanced Large use.
- F6. The Cerbo GX VE.Can 2 port is not isolated. Only VE.Can 1 is. This matters for ADR-0014 "Wide DC input and isolation: on the device".
- F7. SWUpdate: the pages read do not state A/B support or Pi 5 support in words. Third-party guides do for A/B.
- F8. No page read shows conformal coating for any Option B product. The ADR lists "no conformal coat" as a drawback of Option A only. Do not treat Option B as coated.

- F9. Round 2 (reviewer finding F-V1). The Waveshare 2-CH CAN HAT takes 5 V from the Pi. No maker source gives a wide DC input for it. So Option A needs its own DC-DC supply from the house voltage, as ADR-0014 already states ("a DC-DC supply with brown-out hold-up"). The ADR text is correct. The 7 to 36 V claim in the first draft was wrong and is removed.

## 10. What changes in the ADR-0014 comparison

| Criterion | Change from this research |
|---|---|
| Fit for the alarm path | None. Hardware watchdog on Pi 5 is `[VERIFY]`. Industrial boxes list a hardware watchdog (two of three). Conformal coat is not shown for any box (F8). |
| Cost of host and one spare | A: about EUR 98 to 107 ex VAT for the board, plus HAT (about $22) and SSD. B: one price, $300, not ex VAT (F4). |
| Power draw | A: 1.8 to 2.75 W idle (third-party), 4 to 5 W minimum (Raspberry Pi white paper). B: RevPi "well below 6 W" average, 22 W maximum. E: about 2.8 W at 12 V (Cerbo GX, third-party). |
| Wide DC input and isolation | A: add-on parts. The HAT takes 5 V. A separate DC-DC supply from the house voltage is needed (F9). B: 9 to 36 V, 10.8 to 28.8 V, 9 to 40 V on board. E: 8 to 70 V. CAN isolation: VE.Can 1 only (F6). |
| Control of update and rollback | A: RAUC and Mender work on Pi 5 through community layers with U-Boot. Pi `tryboot` is an alternative. SWUpdate unclear. B: same SoC, same tools, but the vendor image decides (not checked). |
| Same build target as recorder | B: yes for all three found (aarch64, CM5). The ADR says "Maybe". |
| Listen-only path | `listen-only on` works on MCP2515 (A, C, D). Per-interface. Other drivers `[VERIFY]`. |
| Option E text | See F5. |

## 11. Not found

`[VERIFY]` after this research: Pi 5 hardware watchdog limit; RevPi and PiLink prices; conformal coat for all products; end-of-life dates for the three industrial boxes; fanless status of EDATEC and PiLink; EDATEC and PiLink listen-only support; x86 industrial products; Cerbo GX watchdog and EUR price; RAUC and SWUpdate on Pi 5 from a maker source.
