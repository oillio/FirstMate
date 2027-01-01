# Bus recorder: install and test aboard

Status: DRAFT. Nobody has run this runbook yet. Update it after the first install.

This runbook replaces the bench test. The skipper installs and tests the recorder on the boat, after the other network components are installed. Do the parts in order. Write each result in the test record (part 9).

Requirements: CORE-REC-01, CORE-REC-02, CORE-REC-06, Q-07, Q-08, Q-13. Decisions: ADR-0007 and ADR-0008 (Accepted). ADR-0016 holds the transmit allowlist.

## Open decisions that this runbook depends on

| Item | Status | Effect on this runbook |
|---|---|---|
| Recording format (ADR-0007) | Accepted: Option A | The runbook uses the `candump` log format (Option A). If the decision changes, parts 5 to 8 change. |
| Recorder host and CAN interface (ADR-0008) | Accepted: Option A | Part 3 has steps for a Raspberry Pi with an MCP2515 CAN HAT. For a USB CAN adapter, skip part 3.2. |
| Exact HAT model, connection point, and power circuit | Vessel profile | This repository does not hold them (ADR-0011). Get them from the vessel profile before you start. |
| Decoder | ADR-0006: own Rust decoder with the canboat crate | Part 7.3 uses the canboat tools to check a capture. |

## Safety rules for the whole runbook

- WARNING: The recorder must never transmit on the bus (AGENTS.md hard rule 2). Set the CAN interface to listen-only. Part 4 proves it.
- WARNING: Never replay a capture to `can0`. `canplayer` with no interface mapping sends the frames to the interface named in the file. That is the real bus. Replay only on a computer with no CAN interface, or to `vcan0` (part 7).
- WARNING: Do not install Signal K, a canboat writer, or any other software that claims an NMEA 2000 address on the recorder host. Those programs transmit.
- CAUTION: Do not remove or add a terminator. Connect only to a free T-piece or a free drop.
- CAUTION: Do not power the recorder from the bus unless you know the bus power budget. Use a fused house DC circuit (Q-13).
- CAUTION: When you measure on a live bus, do not let a probe touch two pins. A short between NET-S and NET-C can blow the bus fuse and stop every instrument.

## Part 1: Before you start

### 1.1 Equipment

- [ ] Recorder host, with its storage (SSD preferred, ADR-0008).
- [ ] CAN interface (HAT or USB adapter).
- [ ] NMEA 2000 drop cable, and a free T-piece or port on the network.
- [ ] Fused DC supply lead for the host. Fuse rating from the vessel profile.
- [ ] A time source: a GPS receiver, a real-time clock with a battery, or both.
- [ ] A laptop with an SSH client, and a USB drive for backups.
- [ ] A multimeter.

### 1.2 Network state

The other network components must be installed and working first. A fault that you find later is then not caused by the recorder.

- [ ] The chartplotter shows all the devices that you expect on the bus. Photograph the device list. This is the "before" list for part 4.
- [ ] No device shows a network or bus error.

### 1.3 Bus wiring check (bus power off)

1. Turn off the NMEA 2000 bus power.
2. At a free port, measure the resistance between CAN-H and CAN-L.
3. Write the value in the test record.

Pass: about 60 ohm (two 120 ohm terminators). About 120 ohm: one terminator is missing. Below 50 ohm: too many terminators. Do not continue until you find the cause.

### 1.4 Bus voltage check (bus power on)

1. Turn on the NMEA 2000 bus power.
2. At the drop where the recorder will connect, measure the voltage between NET-S and NET-C.
3. Write the value in the test record.

Pass: between 9 V and 16 V. [VERIFY] Confirm the range in the NMEA 2000 installation guide of your backbone maker.

### 1.5 Host supply check (Q-13)

1. Turn on the circuit that will supply the host.
2. Measure the voltage at the end of the supply lead.
3. Confirm that the voltage is in the input range of the host power supply or HAT.
4. Write the value and the fuse rating in the test record.

## Part 2: Prepare the host software (ashore or aboard, no bus needed)

1. Install the operating system on the SSD or the SD card.
2. Set the host name. ADR-0007 asks for the host name in each capture file name. `candump -l` does not add it yet. Write it in each side file (part 8.2).
3. Set the host time zone to UTC: `sudo timedatectl set-timezone UTC`.
4. Install the tools: `sudo apt install can-utils chrony`.
5. Set up the time source. This depends on the hardware (ADR-0008). [VERIFY] each option against its documentation:
   - A real-time clock: fit its battery. For example, the Raspberry Pi 5 has an RTC connector for a backup cell.
   - A USB GPS receiver: install `gpsd` and add it as a `chrony` reference clock.
   - Internet: `chrony` uses NTP servers when a connection is available.
6. Copy `n2k-recorder.service` from this folder to `/etc/systemd/system/`.
7. Make the capture folder: `sudo mkdir -p /var/lib/firstmate/captures`.
8. Do not enable the service yet.

## Part 3: Connect the CAN interface

### 3.1 Physical connection

1. Turn off the host.
2. Fit the CAN HAT, or plug in the USB CAN adapter.
3. If the interface has a termination jumper or switch, set it to OFF. The bus already has its two terminators.
4. Read the interface documentation. Find out if the CAN side is galvanically isolated from the host supply. Write the answer in the test record.
5. Connect the drop cable conductors to the interface:

   | Drop conductor | Connect to |
   |---|---|
   | CAN-H (white) | CAN-H |
   | CAN-L (blue) | CAN-L |
   | NET-C (black) | The CAN ground terminal, only as the interface documentation tells you |
   | NET-S (red) | Nothing, unless the interface is powered from the bus and you know the bus power budget |
   | Shield | Nothing at the interface. The shield connects at one point only, near the bus power insertion. |

   [VERIFY] Confirm the colours and the shield rule in the NMEA 2000 installation guide of your backbone maker.

6. STOP if the interface is not isolated and the host gets its power from the house DC supply. Then NET-C joins the house DC negative. This can make a ground loop and bus errors. Open an issue with the label `needs:skipper`. Options: an isolated interface, or power from the bus with a known budget.
7. Connect the drop cable to the free T-piece or port.
8. Connect the host to its fused DC supply.

### 3.2 Raspberry Pi with an MCP2515 HAT only

1. Find the boot configuration file. On current Raspberry Pi OS it is `/boot/firmware/config.txt`. On older versions it is `/boot/config.txt`.
2. Add these lines:

   ```text
   dtparam=spi=on
   dtoverlay=mcp2515-can0,oscillator=16000000,interrupt=25
   ```

3. Read the crystal frequency on the HAT. If it is not 16 MHz, change `oscillator`. [VERIFY] Confirm `oscillator` and `interrupt` in the HAT maker's documentation for your HAT and your Pi model.
4. Reboot.
5. Run `dmesg | grep -i mcp251`. Pass: the driver reports that it found the chip.
6. Run `ip link show can0`. Pass: the interface exists.

## Part 4: Prove that the recorder does not transmit

Do this part before you start the service.

A CAN controller in normal mode sends an ACK bit for each frame that it receives. No counter and no device list shows that bit. The `LISTEN-ONLY` flag (step 2) is the only proof that the controller does not drive the bus. Steps 4 and 5 prove other things: no program sent a frame, and no program claimed an address.

Do not send a test frame to prove the mode. A frame on a live bus can reach other equipment.

1. Bring up the interface in listen-only mode. If it is already up, first run `sudo ip link set can0 down`.
   `sudo ip link set can0 up type can bitrate 250000 listen-only on restart-ms 100`
2. Run `ip -details link show can0`. Pass: the output shows `LISTEN-ONLY` in the control mode list, and `bitrate 250000`. If `LISTEN-ONLY` is not shown, stop. The driver may not support it [VERIFY].
3. Run `candump -n 200 can0`. Pass: 200 frames show, then the command stops. If no frames show, use the table "No frames" below.
4. Run `ip -statistics link show can0`. Pass: the TX packets count is 0.
5. Compare the chartplotter device list with the "before" list from part 1.2. Pass: no new device. A recorder in listen-only mode never claims an address.
6. Confirm that no device shows a new bus error.

No frames:

| Check | Command or action | Likely fault |
|---|---|---|
| Driver loaded | `dmesg \| grep -i mcp251` | Wrong overlay, oscillator, or interrupt (part 3.2) |
| Bit rate | `ip -details link show can0` shows 250000 | Wrong bit rate |
| Error state | `ip -details -statistics link show can0` shows `ERROR-PASSIVE` or `BUS-OFF`, or RX errors rise | CAN-H and CAN-L swapped, or bad termination |
| Bus power | Part 1.4 | Bus off or fuse blown |

If a check fails, disconnect the drop cable. Do not continue. Open an issue.

## Part 5: Start the recording

1. Start the service: `sudo systemctl enable --now n2k-recorder`.
2. Run `systemctl status n2k-recorder`. Pass: "active (running)".
3. Run `ls -l /var/lib/firstmate/captures/`. Wait one minute. Run it again. Pass: one `candump-*.log` file grows.
4. Run `tail -n 3 /var/lib/firstmate/captures/candump-*.log`. Pass: each line has a timestamp in brackets, `can0`, a CAN ID, and data bytes.
5. Repeat part 4, steps 2, 4 and 5. The service sets the interface. Pass: the same results as before.

## Part 6: Clock

The capture timestamps come from the host clock. A wrong clock makes every capture hard to use.

1. Run `chronyc tracking`. Write the reference source in the test record (GPS, NTP, or none).
2. Run `date -u`. Compare it with the GPS time on the chartplotter. Pass: less than 1 second of difference.
3. Write the clock source and the difference in the test record. ADR-0007 asks for a side file with this information for each capture. Until the recorder writes it, write it by hand (part 8.2).

If there is no internet and no GPS time source, the clock drifts after each power cut. Do not use the captures for timing work until you fix it.

## Part 7: Tests aboard

Do these tests with the bus on and instruments on. Write each result, with the date and the commands, in the test record.

### 7.1 Power cut

A power cut can corrupt an SD card (ADR-0008). Do this test on an SSD, or accept that risk on an SD card. Back up first.

1. Copy all the captures to the backup drive.
2. Write down the name and size of the current capture file.
3. Turn off the host power at its breaker. Write down the time (UTC) to the second. Wait 30 seconds.
4. Turn the power on. Wait 2 minutes.
5. Run `systemctl status n2k-recorder` and `ls -l /var/lib/firstmate/captures/`.
6. Run `tail -n 1` on the old file. Compare its timestamp with the time from step 3. Write down the difference. This is the data that a power cut loses.

Pass: the service runs, with no action from you. A new file grows. The old file is readable with `tail`. Its last line can be cut short. The loss from step 6 is written in the test record. [VERIFY] The loss can be tens of seconds, because `candump` and the file system hold data in memory before they write it.

Also check part 6, step 2 again. Write down the clock error after the power cut.

### 7.2 Bus disconnect

1. Unplug the drop cable from the T-piece. Wait 1 minute.
2. Plug it in again. Wait 1 minute.
3. Run `tail -n 3` on the newest capture file. Run `systemctl show -p NRestarts n2k-recorder`.

Pass: new frames arrive in a file after you plug in the cable. Write down if the service restarted.

### 7.3 Replay (on a laptop, not on the recorder host)

1. Copy one capture file to a Linux laptop that has no CAN interface.
2. Make a virtual interface:

   ```text
   sudo modprobe vcan
   sudo ip link add dev vcan0 type vcan
   sudo ip link set up vcan0
   ```

3. In one terminal, run `candump -l vcan0`.
4. In a second terminal, run `canplayer -I <capture file> vcan0=can0`. The replay takes as long as the recording. Use a short file, or a 10-minute cut of a long file.
5. When the replay stops, stop `candump`. Count the lines in both files with `wc -l`.

Pass: the two counts are the same.

Optional [STACK]: decode the file with a decoder such as canboat `analyzer`. [VERIFY] Confirm that the chosen decoder reads the `candump` format.

### 7.4 Disk full

This test uses a small temporary disk. It does not fill the real disk.

1. `sudo mkdir -p /mnt/fulltest`
2. `sudo mount -t tmpfs -o size=1M tmpfs /mnt/fulltest`
3. `cd /mnt/fulltest && timeout 120 candump -l can0; echo "exit $?"`
4. `cd ~ && sudo umount /mnt/fulltest`

Pass: the host stays responsive. The `n2k-recorder` service, which writes to the real disk, continues to record.

Write down what `candump` did when the disk was full: it stopped with an error, or it continued and lost frames with no message. [VERIFY] It probably continues with no message. Then a full disk causes a silent loss of data.

This test shows a gap: there is no warning before the disk fills (CORE-REC-06). Check the free space every day until a warning exists.

### 7.5 Data rate and disk size

1. Write down the size of the current capture file and the time.
2. Wait 10 minutes with normal instruments on. Write down the size again.
3. Calculate the rate in MB per hour and in GB per day.
4. Compress a closed file: `xz -k <file>`. Write down the compression ratio.

Write the results in the test record. Use them to size the disk and the backup drive. This replaces the [VERIFY] note on disk size in `README.md`.

### 7.6 24-hour run

Leave the recorder on for 24 hours. Then check:

- `systemctl show -p NRestarts n2k-recorder` — write down the count.
- `ip -statistics link show can0` — TX packets is still 0. Write down the RX errors.
- The capture files have no gap longer than 1 minute, except at a power cut or a disconnect that you made.

Pass: the service ran, TX is 0, and you can explain each gap.

## Part 8: Week 1 bus captures (Q-08)

### 8.1 Captures

Record one labelled capture of at least 30 minutes in each state:

| Capture | Boat state |
|---|---|
| Q08-A | Shore power. Instruments on. Engines off. |
| Q08-B | Both engines running. Instruments on. |
| Q08-C | Instruments on. Autopilot in standby. |

The service records all the time. For a labelled capture, start a second `candump` in a separate folder. Two programs can read the bus at the same time. Neither transmits.

Use `systemd-run`, so the capture continues if your SSH connection drops:

```text
sudo mkdir -p /var/lib/firstmate/captures/q08
sudo systemd-run --unit=q08-a --working-directory=/var/lib/firstmate/captures/q08 timeout 35m candump -l can0
```

Change the unit name for each capture (`q08-b`, `q08-c`). Check it with `systemctl status q08-a`.

CAUTION: Do not restart `n2k-recorder` during a labelled capture. The restart takes `can0` down and stops the labelled capture too.

### 8.2 Side file for each capture

Make a text file next to each capture, with the same name and the extension `.txt`. Write:

```text
Capture: Q08-A
Start UTC:
End UTC:
Boat state:
Devices on:
Host name:
Clock source (part 6):
Clock error at start (seconds):
Notes:
```

### 8.3 After the captures

1. Copy the captures and the side files to the backup drive.
2. Check that the copies open.
3. Run the capture profile tool on each capture. Keep the report next to the side file.
   ```
   python3 tools/capture_profile.py <capture>.candump > <capture>.profile.md
   ```
   The report shows the address claim interval of each device (#90 item 1) and the interval of each PGN with a candidate maximum age (OQ-CS-9, [VERIFY]). It lists each address that sends values with no address claim in this capture (CORE-DP-15). A device that claimed before the capture started can be in this list. To see each claim, start the capture before the instruments are on. The report warns when the clock steps. Do not use the timing columns then.
4. Answer Q-09 to Q-11 from the captures when a decoder is available [STACK].
5. For the full list of steps and where each answer goes, follow `docs/aboard/week1-capture-analysis.md`.

## Part 9: Test record

Keep the test record in the vessel profile, not in this repository (ADR-0011). Give the date, the commands, and the results. Do not write a result that you did not see.

| Test | Date | Result | Notes |
|---|---|---|---|
| 1.3 Resistance CAN-H to CAN-L | | ohm | |
| 1.4 Bus voltage | | V | |
| 1.5 Host supply voltage and fuse | | V, A | |
| 3.1 Interface isolated | | yes / no | |
| 3.2 Driver found the chip | | pass / fail | |
| 4 Listen-only, TX 0, no new device | | pass / fail | |
| 5 File grows | | pass / fail | |
| 6 Clock source and error | | s | |
| 7.1 Power cut | | pass / fail | |
| 7.2 Bus disconnect | | pass / fail | |
| 7.3 Replay counts equal | | pass / fail | |
| 7.4 Disk full | | pass / fail | |
| 7.5 Data rate | | GB/day | |
| 7.6 24-hour run | | pass / fail | |
| 8 Q-08 captures A, B, C | | done | |

## Part 10: Every day, until a health check exists

1. `systemctl status n2k-recorder` shows "active (running)".
2. The newest capture file grows.
3. `df -h /var/lib/firstmate` shows enough free space for 7 more days at the rate from part 7.5.

Copy the captures to the backup drive every week. The captures cannot be made again.

## Known gaps

These gaps are in `README.md`. They do not stop the first install.

- No file rotation each hour (ADR-0007 asks for it).
- No disk-space warning (CORE-REC-06).
- No health status.
- No side file written by the recorder.
- No host name in the capture file name (ADR-0007 asks for it).
- The first file after a boot can have a wrong time, until the clock is set (part 6).
