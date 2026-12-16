# Evals

Eval suites for each subsystem, and the seeded-defect catalogue.

- `seeded-defects/`: known field defects as tests.
- Frozen eval suites with floors come with each Agent Specification (candidate discipline, not adopted).

Recorded bus data is the main test input (CORE-REC-02). The raw files stay outside git. Test fixtures cut from them go here, small and labelled with their source file.

## Synthetic replay fixtures

`tools/gen_fixtures.py` makes synthetic candump fixtures (ADR-0007 format) in `eval/fixtures/`. They hold invented values. They are not recordings. Each fixture has a manifest (`.json`) with its fault, the expected detection, and the seeded defects it supports (SD-04, SD-05, SD-09, SD-10, listed only where the fixture is that defect) and the requirement IDs it tests. An expected result that no requirement sets is marked [VERIFY] as a candidate. SD-01, SD-02, SD-03 and SD-06 are not bus faults or need other data. SD-07 and SD-08 are out of scope. Run `python3 tools/gen_fixtures.py --list`. A test checks that the committed files match the generator. The PGN field layouts follow the public canboat description. [VERIFY] them against the chosen decoder (ADR-0006). The set also has `no-name-source`, `bus-silence`, `gnss-failover`, `stale-each-input`, and `implausible-each-input`. The last two cover wind and SOG only, and the wind and SOG layouts are [VERIFY] too. The gaps are long (15 s, or 20 s for a stopped input) so that they pass any likely limit. The limits stay open (OQ-CORE-4). No public sample files are used, so no licence applies. The set also has `gnss-jump` (a 2 km position jump and a 30 m/s SOG for 3 s), `ais-flood` (300 class B targets from one source in 10 s), and `radar-standby`. `radar-standby` has a radar identity (class 60, function 200) that claims an address and sends a heartbeat (PGN 126993, every 10 s, [VERIFY]) but no target data. A radar in standby looks alive like this. The public canboat description has no radar status PGN, so the file cannot show a standby state. The jump sizes and the flood size are far past any likely limit. The limits stay open (OQ-CORE-3, OQ-CORE-4).
