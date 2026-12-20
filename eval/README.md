# Evals

Eval suites for each subsystem, and the seeded-defect catalogue.

- `seeded-defects/`: known field defects as tests.
- Frozen eval suites with floors come with each Agent Specification (candidate discipline, not adopted).

Recorded bus data is the main test input (CORE-REC-02). The raw files stay outside git. Test fixtures cut from them go here, small and labelled with their source file.

## Synthetic replay fixtures

`tools/gen_fixtures.py` makes synthetic candump fixtures (ADR-0007 format) in `eval/fixtures/`. They hold invented values. They are not recordings. Each fixture has a manifest (`.json`) with its fault, the expected detection, and the seeded defects it supports (SD-04, SD-05, SD-09, SD-10, listed only where the fixture is that defect) and the requirement IDs it tests. An expected result that no requirement sets is marked [VERIFY] as a candidate. SD-01, SD-02, SD-03 and SD-06 are not bus faults or need other data. SD-07 and SD-08 are out of scope. Run `python3 tools/gen_fixtures.py --list`. A test checks that the committed files match the generator. The PGN field layouts follow the public canboat description. [VERIFY] them against the chosen decoder (ADR-0006). The set also has `no-name-source`, `bus-silence`, `gnss-failover`, `stale-each-input`, and `implausible-each-input`. The last two cover wind and SOG only, and the wind and SOG layouts are [VERIFY] too. The gaps are long (15 s, or 20 s for a stopped input) so that they pass any likely limit. The limits stay open (OQ-CORE-4). No public sample files are used, so no licence applies. The set also has `gnss-jump` (a 2 km position jump and a 30 m/s SOG for 3 s), `ais-flood` (300 class B targets from one source in 10 s), and `radar-standby`. `radar-standby` has a radar identity (class 60, function 200) that claims an address and sends a heartbeat (PGN 126993, every 10 s, [VERIFY]) but no target data. A radar in standby looks alive like this. The public canboat description has no radar status PGN, so the file cannot show a standby state. The jump sizes and the flood size are far past any likely limit. The limits stay open (OQ-CORE-3, OQ-CORE-4).

## Cut a fixture from a real capture

`tools/cut_capture.py` cuts a small fixture from a real `candump -l` recording (CORE-REC-02, ADR-0007). The raw file stays outside git. Run:

`python3 tools/cut_capture.py CAPTURE --start 10 --end 20 --name harbour --out-dir DIR [--keep-claims]`

- `--out-dir` is required. There is no default. A real capture holds the boat position, the own MMSI and name, and serial numbers (hard rule 8, ADR-0011). Write real cuts to the private vessel repository, not here (issue 128 decides the policy).
- The tool finds a public First Mate checkout from the output path, not from its own place. A folder counts if it holds `tools/cut_capture.py`, or if it is the top of a git checkout whose remote URL ends in `/FirstMate`. A worktree or a copy of `tools/` gives the same result.
- Inside such a checkout, the tool uses an allowlist (`SAFE_PGNS` in the tool): PGNs that hold no position, no identity, and no free text (for example depth, wind, speed through water, heading, attitude, engine, battery, tank, temperature, pressure, address claim). It refuses a cut with any other PGN, also an unknown PGN, and prints them. `--allow-personal-data` overrides this. Do not use it for a public commit. The list is a candidate: [VERIFY] it against the decoder and the first capture.
- Two items are open under #128: the capture file name in `source_file` (ADR-0007 puts the host name in it), and the NAME in the copied address claims.
- `--start` and `--end` are seconds from the first frame, or UTC times (ISO 8601). The window is START <= time < END.
- The tool writes `real-capture-<name>.candump` and `.json`. The manifest has `"synthetic": false`, the source file name, the SHA-256 of the source, the first and last frame times, the frame count, and the name of the side file (`<capture>.txt`) if it exists.
- The manifest does not hold the side file text unless you give `--include-side-file-text`.
- The manifest has empty `fault`, `expected_detection`, and `requirements` keys. A person fills them in.
- `--keep-claims` copies the newest address claim (PGN 60928) of each source address from before the start, to the top of the cut. The copies keep their time stamps. The manifest lists them. If more than one NAME claimed an address before the start, the manifest lists it in `claim_contests` and the tool prints a warning. The cut shows only the newest claim, so it hides that contest.
- A cut at the start or the end can split a fast-packet message. A replay can then show reassembly errors that are not in the real stream. The manifest has `edge_note` and `split_messages` (a count of fast-packet messages split at each edge). The tool does not count split transport sessions. Do not read such an error as a fault.
- The tool refuses a cut over 1 MiB. `--allow-large` overrides this. Raw files stay outside git.
- The tool keeps all frames in the window. It does not filter by PGN. It refuses to replace existing files unless you give `--force`.
