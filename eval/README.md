# Evals

Eval suites for each subsystem, and the seeded-defect catalogue.

- `seeded-defects/`: known field defects as tests.
- Frozen eval suites with floors come with each Agent Specification (candidate discipline, not adopted).

Recorded bus data is the main test input (CORE-REC-02). The raw files stay outside git. Test fixtures cut from them go here, small and labelled with their source file.

## Synthetic replay fixtures

`tools/gen_fixtures.py` makes synthetic candump fixtures (ADR-0007 format) in `eval/fixtures/`. They hold invented values. They are not recordings. Each fixture has a manifest (`.json`) with its fault, the expected detection, and the seeded defects it supports (SD-04, SD-05, SD-09, listed only where the fixture is that defect) and the requirement IDs it tests. An expected result that no requirement sets is marked [VERIFY] as a candidate. SD-01, SD-02, SD-03, SD-06 and SD-10 are not bus faults or need other data. SD-07 and SD-08 are out of scope. Run `python3 tools/gen_fixtures.py --list`. A test checks that the committed files match the generator. The PGN field layouts follow the public canboat description. [VERIFY] them against the chosen decoder (ADR-0006). The set also has `no-name-source`, `bus-silence`, `gnss-failover`, `stale-each-input`, and `implausible-each-input`. The last two cover wind and SOG only, and the wind and SOG layouts are [VERIFY] too. The gaps are long (15 s, or 20 s for a stopped input) so that they pass any likely limit. The limits stay open (OQ-CORE-4). No public sample files are used, so no licence applies.

## Cut a fixture from a real capture

`tools/cut_capture.py` cuts a small fixture from a real `candump -l` recording (CORE-REC-02, ADR-0007). The raw file stays outside git. Run:

`python3 tools/cut_capture.py CAPTURE --start 10 --end 20 --name harbour [--keep-claims]`

- `--start` and `--end` are seconds from the first frame, or UTC times (ISO 8601). The window is START <= time < END.
- The tool writes `eval/fixtures/real-capture-<name>.candump` and `.json`. The manifest has `"synthetic": false`, the source file name, the SHA-256 of the source, the first and last frame times, the frame count, and the text of the side file (`<capture>.txt`) if it exists.
- The manifest has empty `fault`, `expected_detection`, and `requirements` keys. A person fills them in.
- `--keep-claims` copies the newest address claim (PGN 60928) of each source address from before the start, to the top of the cut. The copies keep their time stamps. The manifest lists them.
- The tool refuses a cut over 1 MiB. `--allow-large` overrides this. Raw files stay outside git.
- The tool keeps all frames in the window. It does not filter by PGN. It refuses to replace existing files unless you give `--force`.
