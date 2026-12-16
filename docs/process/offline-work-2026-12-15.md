# Offline work, 15 Dec 2026

Status: complete. Batches 1 and 2 ended 15 Dec 19:03 UTC (pull request #93). Batches 3 to 5 ended 16 Dec 04:10 UTC (pull request #115). The work stopped from about 23:17 to 04:00 UTC at a usage limit. New batches pause until the skipper answers the open decisions. Batches 1 and 2 ended at 19:03 UTC (pull request #93).

The skipper was offline on the night of 15 Dec 2026. The skipper asked for the most valuable work that is most likely to be correct, with a record of each assumption. This file is that record. Use it to find what to keep and what to throw away.

## Rules for this work

- Each item holds under any first project (roadmap DRAFT 0.2 leaves it open). Every path needs the CORE data plane and its tests.
- No item touches the transmit path, ADR acceptance, or an open ADR (ADR-0014 to ADR-0016).
- No item changes a `[VERIFY]` or `[ABOARD]` value.
- Normal review rules apply (`AGENTS.md` section 5). Nothing that needs the skipper's LGTM merges. Each `src/` pull request waits with `needs:skipper` after its review.
- Builds: Claude Sonnet. Reviews: Claude Opus, or a different role as the tier needs. Exception: #97 also had an outside review by Grok.

## Items

| ID | Issue | Work | Tier | Merge gate | Status |
|---|---|---|---|---|---|
| O1 | #89 (items 1, 2) | Data plane: replay note in the README, canonical ISO NAME form, NAME parse, tests | R | Skipper LGTM (`src/`) | PR #96 open, `needs:skipper` |
| O2 | #91 | Replay regression test over all synthetic fixtures; first SD-09 test | R | Skipper LGTM (`src/`) | PR #97 open, `needs:skipper` |
| O3 | #92 | CORE test plan: one row per acceptance criterion and eval | L | Independent review | Merged |
| O5 | #99 | Data plane: an address contest with a live holder becomes ambiguous, not a silent hand-over. Found by the O2 pre-check. | R | Skipper LGTM (`src/`) | PR #100 open, `needs:skipper` |
| O4 | #87 (items 2, 3) | CORE spec: journal move failure rule (B9), order of AC-CS-11 | L | Independent review | Merged |

Second batch (started 15 Dec, 18:50 UTC, after the skipper asked for more work):

| ID | Issue | Work | Tier | Merge gate | Status |
|---|---|---|---|---|---|
| O6 | #102 | Data plane: decode position (129025) and heading (127250) | R | Skipper LGTM (`src/`) | PR #108 open, `needs:skipper` |
| O7 | #103 | Five synthetic fixtures from the test plan: no-name source, bus silence, GNSS failover, stale and implausible wind and SOG | L | Independent review (larger) | Merged |
| O8 | #98 | CORE spec: AC-CORE-4 in one phase (test plan finding F4) | L | Independent review | Merged |
| O9 | #104 | Check that the test plan has a row for each acceptance criterion | L | Independent review (larger) | Merged |
| O10 | #109 | Capture profile tool for the week 1 captures: claim intervals (#90 item 1), PGN intervals (OQ-CS-9) | L | Independent review (larger) | Merged |

Not chosen, and why:

| Candidate | Why not |
|---|---|
| #89 item 3, Rust in CI | It is PR #80. That PR waits on an outside review and the skipper's LGTM. |
| #87 item 1, P7 queue rule | Transmit path. The queue size is not set. |
| #85, PGN-checked send function | Transmit path. Needs the skipper (ADR-0002). |
| #90, address claims at start, limit values | Needs the skipper's answers. |
| Source priority and failover (CORE-DP-04 to DP-08) | Needs limits and an order that only the skipper can set (OQ-CORE-3, OQ-CORE-4). |
| Roadmap and first-project work | Needs the skipper's decision. |
| #101, visible warning for an ambiguous address | Where the warning shows is an alarm path choice. |
| More `src/` work after O6 | Four `src/` pull requests already wait for the skipper's LGTM. More would add review load and merge conflicts, not value. |

## Assumptions

Each assumption, what it changes, and what to throw away if it is wrong.

| ID | Item | Assumption | If it is wrong |
|---|---|---|---|
| A1 | O1 | The canonical NAME is the 64-bit value of the 8 claim data bytes, little-endian, as on the bus. All 64 bits count, the reserved bit too. | Replace the conversion and the parse function in `src/core/dataplane/`. Keep the tests; change their expected values. Note: a tool that builds the NAME from its fields sets the reserved bit to 0. Check a NAME that you copy from such a tool before the first block list. |
| A2 | O1 | A person enters a NAME as 16 hex digits, most significant first, with or without `0x`. Other forms are an error. | Replace the parse function only. |
| A3 | O1 | Not applicable. `claims.rs` compares NAMEs for equality only. It does no lower-value arbitration (Opus pre-check on #96). | Nothing to throw away. |
| B1 | O2 | The expected replay summaries use the `[VERIFY]` placeholder limits in `limits.rs`. | Nothing to throw away. Bless the summaries again when the skipper sets the limits (OQ-CORE-4). |
| B2 | O2 | PGNs that the slice does not decode (position, AIS) show only as counts. | Nothing to throw away. The summaries grow when the slice decodes more. |
| B3 | O2 | `tools/gen_fixtures.py` stays the source of the fixtures. | Nothing to throw away. |
| C1 | O4 | When the move of an old journal file fails, the file stays on reserved storage and the journal bound alarm covers it. At start, P6 rebuilds from the newest complete snapshot and the entries after it. No new number. | Revert the B9 paragraph change of #94 in `docs/specs/core.md`. |
| E1 | O5 | When a second NAME claims a held address and the holder still has a fresh value, the address is ambiguous until a device moves, sends "cannot claim", or the holder claims again. Values from it are rejected. A silent holder keeps today's rule. No new number. | Revert the ambiguous state in `claims.rs` and its tests. |
| F1 | O6 | Latitude -90 to 90, longitude -180 to 180, heading 0 to 360. These are unit definitions, not guesses. | Nothing to throw away. |
| F2 | O6 | Maximum age 5 s for position and heading, a `[VERIFY]` placeholder like the others. | Nothing to throw away. Set the real value with OQ-CORE-4. |
| F3 | O6 | No jump filter and no "one bad fix" filter (SD-05). | Nothing to throw away. |
| F4 | O6 | Magnetic heading keeps its reference. No variation or deviation correction. | Nothing to throw away. |
| G1 | O7 | Fixture gaps are 15 s, longer than any likely limit. | Make new gaps if a limit is longer. |
| G2 | O7 | Expected results that no requirement sets are `[VERIFY]` candidates. | Edit the manifests. |
| H1 | O9 | "AC-CORE-1 to AC-CORE-13" means each ID in the range. | Change the range parser. |
| I1 | O8 | First assumption: AC-CORE-4 belongs in phase 2. The review of #105 overturned it: phase 3, because the interlock targets (sounder, transmit, alarm-state journal) arrive in phase 3. The pull request uses phase 3. | Revert one line in core.md section 11 and one row in the test plan. |
| J1 | O10 | PGN and source come from the 29-bit CAN ID by the public J1939 rule. `[VERIFY]` with a decoder. | Fix the ID parser. |
| J2 | O10 | A small fast-packet PGN list in the tool, `[VERIFY]`. | Edit the list. |
| J3 | O10 | The candidate maximum age is only a number for the skipper to read. | Nothing to throw away. |
| D1 | O3 | The test plan lists AC-CS-n as proposals. It does not make them requirements. | Nothing to throw away. |
| D2 | O3 | The test plan follows `docs/specs/core.md` as merged. | Edit the rows that the new spec changes. |

## What was built

The Coordinator fills this section when each item ends: the pull request, its review, and its state.

| ID | Pull request | Review | State |
|---|---|---|---|
| O1 | #96 | Verifier pre-check, claude-opus-5-5: passed | Open, `needs:skipper`. Waits for your LGTM. |
| O2 | #97 | Opus pre-check: CHANGES NEEDED; it found defect #99. Independent review: Grok (`grok-4.7`, a different company), NO FINDINGS on head ee17b59. Coordinator final review: CHANGES NEEDED with three findings (FR1: the test failed after `main` got the O7 fixtures, so five summaries were missing; FR2 and FR3: `bus-silence` and three other fixtures needed `not_covered` notes). After the fixes: NO FINDINGS. | Open, `needs:skipper`. Defect #99 stays in the stored `duplicate-source` summary as a known defect until #100 merges. The second of #97 and #100 to merge blesses that summary again. `bus-silence` shows that this slice does not detect bus silence (AC-CORE-1, not covered yet). |
| O3 | #95 | Architect, claude-opus-5-5, 2 rounds, then NO FINDINGS | Merged 15 Dec. Finding F4 (phase of AC-CORE-4) is issue #98. |
| O5 | #100 | Verifier pre-check, claude-opus-5-5: F1 to F3 fixed, then NO FINDINGS | Open, `needs:skipper`. Follow-up #101 (a visible warning) is not assigned: where it shows is your choice. |
| O6 | #108 | Opus pre-check round 1: a bad latitude or longitude left the other half usable; out-of-range values counted as "no value". Fixed. Then NO FINDINGS. | Open, `needs:skipper`. |
| O7 | #107 | Opus verifier, 3 rounds (two merges of `main`), then NO FINDINGS | Merged 15 Dec as 41394d2. |
| O8 | #105 | Opus verifier, 3 rounds, then NO FINDINGS. The review overturned I1. | Merged 15 Dec. AC-CORE-4 is phase 3 in core.md section 11. The test plan rows for AC-CORE-4 and the replay interlock eval are phase 3, parts P10, P2, P6, P7. #98 closed. |
| O9 | #106 | Opus verifier, 2 rounds, then NO FINDINGS | Merged 15 Dec. `make check` counts only rows under "Test rows" headings. |
| O10 | #110 | Opus verifier, then NO FINDINGS | Merged 15 Dec. Run it on each week 1 capture (RUNBOOK part 8.3). |
| O4 | #94 | Verifier, claude-opus-5-5, 2 rounds: F1 (B9 rebuild source) fixed, then NO FINDINGS | Merged 15 Dec. #87 item 1 stays open, not ready. |

## For the skipper

Summary: 6 pull requests merged (#94, #95, #105, #106, #107, #110). 4 `src/` pull requests wait for your LGTM (#96, #100, #108, #97). PR #80 (CI) still waits too.

Suggested LGTM order: #96 (NAME form), #100 (ambiguous address), #108 (position and heading), then #97 (replay summaries). All four touch `src/core/dataplane/`, and #97 stores results that the other three change. So give one LGTM at a time. After each merge, the agent merges `main` into the next pull request and blesses the summaries again where needed. That push needs your LGTM on the new head. An LGTM on all four now does not survive those pushes.

- O1, O2, O5 and O6 add runtime code and tests in `src/`. Each waits for your LGTM. Read the tests (tier R).
- Answer A1 and A2 when you review O1, and E1 when you review O5. They are the only assumptions that change behaviour. A3 does not apply.

## Batch 3 (started 15 Dec, 20:40 UTC)

The skipper had quota left and asked for more work. Four `src/` pull requests already wait for the skipper's LGTM, so batch 3 has no `src/` work. It gives research input for the open ADRs and a requirements audit. Nothing in it chooses an option or changes a requirement.

| ID | Issue | Work | Tier | Merge gate | Status |
|---|---|---|---|---|---|
| O11 | #111 | Research: check the `[VERIFY]` facts in ADR-0014 (CORE host) | L | Independent review, different model | Merged |
| O12 | #112 | Research: offline phone alerts for ADR-0015 and OQ-CORE-7 | L | Independent review, different model | Merged |
| O13 | #113 | Research: NMEA 2000 network management facts for ADR-0016 | L | Independent review, different model | Merged |
| O14 | #114 | Audit of FR-CHART and the section 5 design inputs | L | Independent review | Merged |

| ID | Item | Assumption | If it is wrong |
|---|---|---|---|
| K1 | O11 | The ADR-0014 option list is complete enough. Other products go in an "Other" list. | Add an option to the ADR. The research file stays. |
| K2 | O11 | A third-party power measurement counts as a source, marked so. | Mark those rows `[VERIFY]`. |
| L1 | O12 | "No internet" means boat Wi-Fi with no route out, and no mobile data. | Redo the rows that depend on it. |
| L2 | O12 | Vendor documentation wins over a forum post. | Nothing to throw away. |
| M1 | O13 | Research only: no transmit code, no allowlist change. | Nothing to throw away. |
| M2 | O13 | A fact that only the NMEA 2000 standard gives stays `[VERIFY]`. | Nothing to throw away. |
| N1 | O14 | The audit proposes questions only. It changes no requirement, number, or ID. | Nothing to throw away. |
| N2 | O14 | Section 5 is candidate text. A finding there is input for that subsystem spec. | Nothing to throw away. |

| ID | Pull request | Review | State |
|---|---|---|---|
| O11 | #117 | Opus verifier, then NO FINDINGS | Merged 15 Dec. |
| O12 | #116 | Opus verifier, NO FINDINGS | Merged 16 Dec. |
| O13 | #119 | Opus verifier, then NO FINDINGS | Merged 15 Dec. |
| O14 | #118 | Independent review, then NO FINDINGS | Merged 15 Dec. |

## Batch 4 (started 15 Dec, 23:05 UTC)

The skipper said to keep working with any assumptions needed, until the skipper says stop (project chat, 21:21 UTC). Batch 4 has no `src/` work. It prepares the first week aboard and gives research input for open questions.

| ID | Issue | Work | Tier | Merge gate | Status |
|---|---|---|---|---|---|
| O15 | #120 | Tool to cut labelled fixtures from real captures (`tools/cut_capture.py`) | L | Independent review, different model | Merged |
| O16 | #121 | Week 1 capture analysis checklist (`docs/aboard/`) | L | Independent review | Merged; follow-up #130 merged |
| O17 | #122 | Research: Signal K with no way to transmit (OQ-CS-8, #86) | L | Independent review, different model | Merged |
| O18 | #123 | Research: independent watchdog and second sounder (OQ-CS-6) | L | Independent review, different model | Merged |

| ID | Item | Assumption | If it is wrong |
|---|---|---|---|
| P1 | O15 | Copied address claims keep their timestamps, before the first frame of the cut. | Change the copy rule in the tool. |
| P2 | O15 | A cut over 1 MiB is refused unless `--allow-large` is given. (`--force` only replaces an existing output file, see P5.) | Change one constant. |
| P3 | O15 | A cut keeps all frames in its window. | Add a filter later. |
| P4 | O15 | Not stated in the brief, but implied: cuts go to `eval/fixtures/` in this repository. Wrong: this repository is public, and a real capture holds the boat position, MMSI, and device serials. Where cuts live is question #128 for the skipper. | Change the tool default to a path outside this repository. Do not commit a real cut here. |
| P5 | O15 | Choices made by the PR #124 author: the window is START <= t < END; `--force` is needed to overwrite a file; the fixture name is checked; `--out-dir` is required (no default path). | Change the option in the tool. |
| P6 | O15 | Privacy guard (PR #124 author, from #128): inside a public First Mate checkout, the tool refuses every PGN that is not in the allowlist `SAFE_PGNS` (fails closed), unless `--allow-personal-data` is given. It finds the checkout from the output path (marker file or git remote). The side file text is copied only with `--include-side-file-text`. The allowlist is [VERIFY]. | Keep it until the skipper answers #128. Then adjust the guard to the answer. |
| Q1 | O16 | The captures exist as RUNBOOK part 8 names them, with side files. | Edit the file names in the checklist. |
| Q2 | O16 | Each answer goes to its existing question or issue. | Nothing to throw away. |
| R1 | O17 | The goal is CORE-DP-16 and core.md B5. ADR-0006 does not change. | Nothing to throw away. |
| R2 | O17 | Facts are for the Signal K versions current on the day of the research. | Check again on a new version. |
| S1 | O18 | The heartbeat is a simple electrical signal; the exact link is `[STACK]`. | Redo the rows that depend on the link. |
| S2 | O18 | An independent 12 V or 24 V DC supply is available. | Redo the power rows. |

| ID | Pull request | Review | State |
|---|---|---|---|
| O15 | #124 | Review found that real-capture fixtures in this public repository can hold personal data and vessel facts (hard rule 8, ADR-0011). Assumption P4 below was wrong. | Merged 16 Dec after 3 review rounds, NO FINDINGS. Question #128 still waits for the skipper. |
| O16 | #125, #130 | #125: verifier claude-sonnet-5-5, NO FINDINGS, but the reviewer had the author's model (AGENTS.md section 6 rule 4), so it did not count. Post-merge review by claude-opus-5-5 found that `docs/aboard/equipment.md` asked for vessel facts in this public repository. Follow-up #130 (author claude-opus-5-5, reviewer auditor claude-sonnet-5-5, NO FINDINGS) moves the answers to the vessel profile (ADR-0011). | Both merged. The rule 4 gap is closed by the different-model review of #130 and the post-merge review. |
| O17 | #127 | Opus verifier, NO FINDINGS | Merged 15 Dec. |
| O18 | #126 | Opus verifier, NO FINDINGS | Merged 15 Dec. |

## Batch 5 (started 15 Dec, 23:20 UTC)

The skipper still says to keep working. Batch 5 has no `src/` work. It makes tonight's research easy to read, adds three fixtures, and brings the indexes up to date.

| ID | Issue | Work | Tier | Merge gate | Status |
|---|---|---|---|---|---|
| O19 | #131 | Decision digest: one page per open decision, from tonight's research | L | Independent review, different model | Merged |
| O20 | #132 | Fixtures: gnss-jump, ais-flood, radar-standby | L | Independent review, different model | Merged |
| O21 | #133 | Indexes: seeded-defect status, docs map, test plan section 8 | L | Independent review, not the author's model | Merged |

| ID | Item | Assumption | If it is wrong |
|---|---|---|---|
| T1 | O19 | The digest only summarises merged research and open issues. Each claim links to its source. | Nothing to throw away. |
| T2 | O19 | The digest recommends nothing. | Nothing to throw away. |
| U1 | O20 | Jumps of 2 km and 30 m/s are past any likely limit. The limit is a vessel-profile value. | Make a new fixture. |
| U2 | O20 | 300 AIS targets in 10 s stands for an internet AIS feed. The threshold is OQ-CORE-3. | Make a new fixture. |
| U3 | O20 | The radar device function and PGN follow the public canboat description, `[VERIFY]`. | Fix the fixture with the first capture. |
| V1 | O21 | Index status comes only from linked files and pull requests. | Nothing to throw away. |
| V2 | O21 | A test in an open `src/` pull request is "open", never "exists". | Nothing to throw away. |

| ID | Pull request | Review | State |
|---|---|---|---|
| O19 | #135 | Opus verifier, NO FINDINGS | Merged 16 Dec. `docs/research/decision-digest-2026-12-15.md`: read this first. |
| O20 | #134 | Opus verifier, 2 rounds. F1: `radar-standby` had no traffic; now a heartbeat (126993) every 10 s, interval `[VERIFY]`. Then NO FINDINGS. | Merged 16 Dec. |
| O21 | #136 | Architect claude-opus-5-5, NO FINDINGS | Merged 16 Dec. |

## Summary for the skipper (all batches)

- Merged: #94, #95, #105, #106, #107, #110, #116 to #119, #124 to #127, #130, #134 to #136.
- Waits for your LGTM (`src/`, one at a time in this order): #96, #100, #108, #97.
- PR #80 (CI and transmit guard) is not ready for your LGTM. Its last review is CHANGES NEEDED (finding G2). The author has pushed a fix, and the next review round has not run. The author also asks you to confirm two `receive_only_files` lines. Give the LGTM only after that review passes.
- Waits for your answer: #128 (where real-capture fixtures live), ADR-0014, ADR-0015, ADR-0016, #101 (where an ambiguous-address warning shows).
- Read first: `docs/research/decision-digest-2026-12-15.md`. It has one page for each open decision.
- Process gaps found and closed: one review by the author's model (#125, rule 4); a privacy risk in real-capture fixtures (#128, tool guard added in #124).
