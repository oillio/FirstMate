# ADR-0014: CORE host

Status: Proposed
Date: 2026-12-15
Door: One-way. The CORE host sets the build target, the update path, and the alarm hardware wiring.
Requirements: CORE-DP-01, CORE-DP-16, CORE-AB-04, CORE-AB-05, CORE-AB-06, CORE-AB-07, CORE-AB-13, CORE-PL-01, CORE-PL-03, CORE-REC-01
Depends on: ADR-0005, ADR-0006, ADR-0008
Rule: Draft, not in force: Build CORE for the host that this ADR chooses. Keep sounder 2 and the hardware watchdog on hardware that is independent of the CORE host.

## Context

ADR-0008 chose the recorder host: a Raspberry Pi with an NMEA 2000 CAN HAT and an SSD. It did not choose the CORE host. Its Rule says: "A new ADR decides it." This is that ADR. It is a draft for the skipper. It chooses nothing.

ADR-0005 makes critical CORE a Rust binary. ADR-0006 makes CORE decode raw CAN frames itself. So the CORE host needs a Linux CAN interface (SocketCAN) and a Rust build target. The common targets (aarch64 and x86_64 Linux) both work [VERIFY: confirm for each candidate board].

The CORE host runs the alarm bus. The requirements set these needs:

| Need | Requirement | What it asks of the host |
|---|---|---|
| Own bus connection | CORE-DP-01 | A CAN interface that First Mate controls |
| Read-only paths | CORE-DP-16 | A listen-only receive path. ADR-0016 (Proposed) may add a separate transmit path. Two CAN channels make this simpler. |
| Two sounders | CORE-AB-04 | Sounder 1 on the host. Sounder 2 on an independent device. |
| Hardware watchdog | CORE-AB-05 | A watchdog that the host does not control. A pulled-plug test (AC-CORE-2). |
| Self-test | CORE-AB-07 | Outputs that the host can test, and read back |
| Verified update, pin, rollback | CORE-PL-01 | An update scheme with two system images (A/B) or an equal design |
| No internet | CORE-PL-03 | All functions run on the boat |
| Recording | CORE-REC-01 | Storage that survives power loss |

Other forces:

- Power draw. The host runs all the time, also at anchor. Each watt counts on a sailboat. [VERIFY] Measure each candidate.
- DC input. The host runs from the house DC supply. It must survive voltage dips during an engine start, and brown-out. House voltage is [ABOARD] (Q-13).
- Environment. Heat, humidity, salt air, and vibration at the navigation station.
- Spares. The skipper cruises far from shops. A spare host must be easy to buy, or carried aboard.
- One person maintains it. Fewer kinds of hardware mean fewer failure modes to learn.

### Facts the options share

These items do not change between the options. They are listed so that the options compare only what differs.

- Sounder 2 and the hardware watchdog are on a separate small device with its own power path (CORE-AB-04, CORE-AB-05). No option puts them on the CORE host. A separate ADR, or the CORE Agent Specification, chooses that device [STACK].
- Storage is an SSD or an industrial storage device, with a read-only root file system. SD cards fail after power loss (ADR-0008).
- A real-time clock with a battery, or GNSS time, so that recordings have a correct time with no internet.
- A/B system images for update and rollback (CORE-PL-01). The tool choice is open [STACK]. Candidates: RAUC, SWUpdate, Mender [VERIFY].

## Options

All product details are [VERIFY]. Confirm specifications, power input, temperature range, and stock before an order.

### Option A: Raspberry Pi, the same family as the recorder host

A Raspberry Pi with an NMEA 2000 CAN HAT (two CAN channels if possible), an SSD, and a DC-DC supply with brown-out hold-up. The recorder host stays a separate unit.

- Advantages: one hardware family for recorder and CORE. One set of spares, one build target, one runbook. Low cost: a second unit as a cold spare is cheap. Large community. Low power draw [VERIFY].
- Disadvantages: consumer board. No conformal coat. The operating temperature range is narrower than an industrial board [VERIFY]. The CAN HAT and the power circuit are a stack of parts from different makers. Each joint is a failure point.
- Risks: the boat ends up with a "hobby" host in the alarm path. The independent watchdog and sounder 2 reduce this risk, because they sound when the host stops. They do not make the host reliable.

### Option B: Industrial ARM or x86 computer, fanless

A fanless box with a wide-range DC input, an on-board isolated CAN interface (or two), an industrial temperature range, and a hardware watchdog. Some are built on a Raspberry Pi Compute Module [VERIFY].

- Advantages: built for this kind of service. Wide DC input and isolation are on the board, not in a stack of add-on parts. A sealed case. Longer product life [VERIFY].
- Disadvantages: higher cost, perhaps 3 to 10 times Option A [VERIFY]. A spare costs more, so the crew is less likely to carry one. Fewer users, so fewer answers on the internet. Vendor kernel images can lag the mainline kernel [VERIFY].
- Risks: a vendor stops the product, and a replacement is hard to find in a remote port.

### Option C: Option A, two units (active and standby)

Two identical Raspberry Pi CORE hosts. One is active. The other runs the same binary on the same bus, listen-only, and takes over if the active host stops.

- Advantages: a host failure does not stop the alarm bus for long. The spare is already installed and tested.
- Disadvantages: failover logic is new code in the alarm path, at tier R+. Two hosts that both think they are active can send duplicate alerts, or both stay silent. Twice the power draw.
- Risks: the failover design is harder than the host choice. A cold spare (Option A) with a fast swap procedure gives much of the same value with no new code. The author's view: this option is easier after the alarm bus has worked on one host.

### Option D: Use the recorder host as the CORE host

Promote the recorder Raspberry Pi (ADR-0008) to CORE. One unit records and runs CORE.

- Advantages: one unit less. No new purchase.
- Disadvantages: ADR-0008 says the recorder host "is not the CORE host". This option needs that text superseded. A CORE fault or a CORE update can stop the recorder, and the recorder is the evidence for a CORE fault. The recorder is listen-only by design (CORE-DP-16). CORE may need a transmit path (ADR-0002).
- Risks: one failure removes both the alarm bus and the record of what happened.

### Option E: Victron GX device or another device already aboard

Run CORE as a custom package on a device that the boat already has, for example a Victron GX device on Venus OS [VERIFY: GX model aboard is Q-04].

- Advantages: no new hardware. The device already has a CAN port and a DC supply.
- Disadvantages: this project does not control that device, its updates, or its other software. A vendor update can remove the custom package [VERIFY]. It breaks the CORE-PL-01 control of update and rollback.
- Risks: the same coupling that ADR-0006 rejected for Signal K, now in hardware.

## Comparison

Ratings are the author's judgement. Nobody measured them.

| Criterion | A: Raspberry Pi | B: Industrial | C: Two Pi units | D: Recorder host | E: Existing device |
|---|---|---|---|---|---|
| Fit for the alarm path | Medium | High | High, if failover is correct | Low | Low |
| Cost of host and one spare [VERIFY] | Low | High | Low to medium | None | None |
| Spares in a remote port | Easy | Hard | Easy | Easy | Depends on vendor |
| Power draw [VERIFY] | Low | Low to medium | Two times A | Low | Already counted |
| Wide DC input and isolation | Add-on parts | On the board | Add-on parts | Add-on parts | On the device |
| Control of update and rollback | Full | Full, kernel can lag | Full | Full | Low |
| New alarm-path code | None | None | Failover logic (R+) | None | Packaging |
| Same build target as recorder | Yes | Maybe | Yes | Yes | No |

## Points for the decision

This ADR makes no recommendation. The skipper chooses. The points below are the author's view. They are not a recommendation, and an option that a point names is not a choice.

1. Options D and E conflict with other decisions (ADR-0008 and ADR-0006). The author lists them for completeness.
2. In the author's view, the main choice is A or B. It is a trade of cost and spares against hardware fit. The independent watchdog and sounder 2 are in every option. They cover the case where the host stops.
3. Option C is a later step on top of A. It is not a separate first choice.
4. One two-way path exists, if the skipper wants it: start development on Option A hardware, and keep the Rust build target portable. Then a move to B later costs a new image, not a new design. The one-way part is the wiring of sounder 2, the watchdog, and the CAN transmit path.

## Questions for the skipper

1. Do you accept a consumer board in the alarm path if sounder 2 and the watchdog are independent?
2. How much do you want to spend on the host and one spare?
3. Do you want one hardware family for the recorder and CORE?
4. [ABOARD] Where at the navigation station can the host go: temperature, ventilation, and distance to the backbone?

## Decision

Open. The skipper decides.

## Consequences

To fill in after the decision. For each option:

- The CORE Agent Specification names the host and the build target.
- CI adds the Rust build for that target when the first CORE code arrives (ADR-0005).
- The host model, the HAT model, and the power circuit are vessel facts. They go in the vessel profile (ADR-0011), not in this repository.

## Review

- Independent reviewer (model and date): not yet.
- Findings and responses: not yet.
