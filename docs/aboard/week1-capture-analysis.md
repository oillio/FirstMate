# Week 1 capture analysis

Status: DRAFT. Requirements: Q-03, Q-08 to Q-11, OQ-CS-9, CORE-DP-15, issue #90.

Goal: turn the week 1 captures into answers. Each step has an input, a command, what to look for, and where the answer goes.

This list does not add a requirement. Each answer goes to an existing question or issue. Do not change a limit, a range, or a maximum age from this list. The skipper sets those (OQ-CORE-4).

## Where the answers go

An answer about the equipment of one boat is a vessel fact. It goes in the private vessel profile repository (`firstmate-vessel-<boat>`), never in this repository (hard rule 8, ADR-0011). This applies to makes, models, versions, device NAMEs, source addresses, antenna positions, and the PGN list of the bus.

This repository gets only the generic result. Examples: "a device sent its address claim once", "the rule gives a sensible max age for each pair", "the decoder needs a proprietary PGN". Put it in an issue here, and link the answer in the vessel profile. Do not copy the vessel facts into the issue.

## Inputs

| Capture | Boat state | Source |
|---|---|---|
| Q08-A | Shore power, instruments on, engines off | RUNBOOK part 8.1 |
| Q08-B | Both engines running, instruments on | RUNBOOK part 8.1 |
| Q08-C | Instruments on, autopilot in standby | RUNBOOK part 8.1 |

Each capture is a `candump -l` file with a side file (`.txt`, RUNBOOK part 8.2). The raw files stay outside git.

## Step 0: prepare

1. Copy the captures and the side files to a laptop. Work on the copies.
2. In the side file, read "Clock error at start". If the error is more than a few seconds, write it in each answer.
3. Run the profile of each capture (RUNBOOK part 8.3). `<C>` is the capture name without the extension.
   ```
   python3 tools/capture_profile.py <C>.candump > <C>.profile.md
   ```
4. Read the warning lines in each report. If the report warns of a clock step, do not use its timing columns for that capture.
5. Check the tool before you trust it. Run it on `eval/fixtures/baseline.candump`. The report must show three claims and no warning. [VERIFY] The tool has no test on a real capture yet. Its PGN rule (J1) and its fast-packet list (J2) come from the tool header.

## Step 1: #90 item 1, do devices repeat their address claim?

- Input: the profile of Q08-A. Use the capture that starts before the instruments are on, if you have one.
- Command: none more. Read the table "Address claims (PGN 60928)".
- Look for:
  - A device with 2 claims or more has a median interval. Write the interval.
  - A device with 1 claim sent it once. A replay of a file that starts later cannot identify this device until it claims again.
  - A NAME that changes for one source address. Write it down. It can be two devices that share an address.
- Answer goes to: the full table (NAME, source address, claims, interval) goes in the vessel profile. A comment on #90 gets only the generic result: how many devices repeat their claim, the range of intervals, and how many sent one claim only. Do not post NAMEs or device names on #90. Say the capture name and the clock error. Do not close #90. The skipper answers it.
- Note: a claim sent before the capture started is not in the file. One capture cannot show "never repeats". Use all three captures, and the 24-hour recording if it exists.

## Step 2: OQ-CS-9, nominal interval of each PGN

- Input: the profile of each capture. Use Q08-A and Q08-C for the base rate. Use Q08-B for the engine PGNs.
- Command: none more. Read the table "PGN intervals".
- Look for:
  - The median interval of each (source, PGN) pair.
  - The p95 and max interval. A p95 far above the median means the sender is irregular.
  - The column "Candidate max age". The rule is three times the median, minimum 2 s. It is a candidate, [VERIFY].
  - Pairs that change between captures. For example, a PGN that is faster with engines running.
- Answer goes to: the table (one row for each pair, with the median, the p95, and the candidate) goes in the vessel profile. A comment on the issue for OQ-CS-9 gets the generic result: one row for each PGN, with no source address and no device name, and whether the rule gives a sensible number for each. Do not write the candidates into `limits.rs` or any limit table.

## Step 3: Q-03, engine data on the bus

- Input: the profile of Q08-B. Compare with Q08-A (engines off).
- Command: none more. Look for engine PGNs in the PGN table of Q08-B.
  - 127488: engine parameters, rapid update.
  - 127489: engine parameters, dynamic. This PGN has engine hours.
  - 127493: transmission parameters.
  - 127505: fluid level.
  - 127508: battery status.
  [VERIFY] These numbers come from the NMEA 2000 database that canboat uses. Check each one in the canboat PGN list before you write the answer.
- Look for: a PGN that is in Q08-B and not in Q08-A, or one that runs faster. Write the source address of each. Use the NAME of that source (step 1) to name the device.
- Engine hours: the table shows only that PGN 127489 is present. It does not show the value. Read the value with the decoder (step 4) or from the engine panel, and say which one you used.
- Answer goes to: the vessel profile, under Q-03. Write the PGN list, the source, the capture name, and the date.

## Step 4: Q-09, which messages decode, which are proprietary

- Input: all three captures.
- Command, part 1: the list of PGNs in each profile. This is the list of what is on the bus.
- Command, part 2: the decoder counters.
  ```
  cd src/core/dataplane
  cargo run --bin dp-replay -- <path to C>.candump > /dev/null
  ```
  The last line of the output, on stderr, shows `unknown_pgn`, `decode_errors`, `unmapped`, `reassembly_errors`, and `short_frames`.
  - `unknown_pgn`: messages with a PGN that canboat does not know.
  - `unmapped`: messages that decode, but that the data plane does not use yet. These are PGNs that decode.
  - A proprietary PGN that canboat knows can decode. Then it is in `unmapped`, not in `unknown_pgn`. [VERIFY] Not tested on a proprietary frame. Count both counters.
- Limit of the counters: they give a count, not the PGN number. To list the PGNs, compare the PGN table of part 1 with the canboat PGN database (pinned version, ADR-0006). A PGN that is not in the database is unknown. A PGN in the database with a manufacturer code in its name is proprietary. [STACK] [VERIFY] The canboat `analyzer` tool can do this. Its use is not tested here.
- Look for:
  - Raymarine proprietary PGNs. ADR-0006 names PGN 65288 as the Raymarine alarm message.
  - A non-zero `reassembly_errors`. Look for a fast-packet PGN that the profile tool does not know (J2).
  - A non-zero `decode_errors`. Keep the capture and open an issue.
- Answer goes to: the vessel profile, under Q-09. Write two lists: decodes, and does not decode. Add the counters of each capture. If the decoder needs a PGN that it does not decode, open an issue here with the PGN number only.
- A PGN list gives no meaning to a proprietary PGN. Do not guess what it carries.

## Step 5: Q-10, does the Axiom send radar target data on the bus?

- Input: the profile of Q08-A and Q08-C (instruments on). RUNBOOK 8.1 does not say that the radar was on. Read "Devices on" in the side file. Use a capture only if the radar was on.
- Command: none more. The profile shows the PGNs and their sources.
- Look for:
  - The source address of the Axiom. Use the NAME table (step 1) and the device list from the day-one checklist.
  - PGNs from that source that are not position, depth, wind, or heading.
  - The PGNs that canboat lists for AIS targets (129038 to 129041, 129793, 129794, 129809, 129810). A radar target that the Axiom shows as an AIS-like target can use them. [VERIFY]
  - Proprietary PGNs (step 4) from the Axiom or the radar.
- Make sure the radar was on and had targets in view during the capture. If not, the answer is "not seen in this capture". It is not "no".
- Answer goes to: the vessel profile, under Q-10. Say "seen", "not seen in this capture", or "unknown proprietary traffic". Name the capture and say whether the radar had targets.
- Do not write the answer as a decision for the hazard lookout. That is a later decision.

## Step 6: Q-11, which alert PGNs does the Axiom show and sound

This step does not use a capture. A capture of quiet instruments holds no alert.

- The answer needs the test aboard that ADR-0002 describes: make the Axiom show and sound an alert, and record the bus at the same time.
- Until that test is done, write "not answered, needs the ADR-0002 test aboard" under Q-11 in the vessel profile. [ABOARD]
- After that test, use steps 0 and 4 on the new capture.

## Step 7: fixtures from the captures

- Tool: `tools/cut_capture.py`. Planned in issue #120 (not merged when this list was written). [VERIFY] Check that the file exists before you use it.
- Until it exists, do not cut a capture by hand into `eval/fixtures/`. A hand cut has no source record.
- When it exists, cut each fixture from the captures that answered a question above. Fill in the keys `fault`, `expected_detection`, and `requirements` in the manifest.
- Raw captures stay outside git (`eval/README.md`).

## After the steps

1. Link each answer in the issue or the question it answers.
2. Do not close a question that the skipper owns (`needs:skipper`). Write the answer and ask.
3. If two captures disagree, keep both and write the conflict in the issue.
4. Back up the profiles with the captures (RUNBOOK part 8.3).
