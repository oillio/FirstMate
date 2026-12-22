# Seeded-defect catalogue

Each seeded defect is a known way that marine software failed in the field (requirements section 5.7). Each one becomes a test that First Mate must pass. A test seeds the defect condition and checks that First Mate detects it or does not have it.

The tests come after ADR-0005 (language). Until then, this file is the catalogue.

Test status comes only from files on `main` and from open pull requests (state on 16 Dec 2026). A test in an open pull request counts as "open", never as "exists". No seeded-defect test is on `main` yet. A fixture on `main` is an input, not a test.

| ID | Defect | Requirements that prevent it | Test status |
|---|---|---|---|
| SD-01 | Alarm levels are saved but never checked | CORE-AB-10, AC-CORE-1 | Not written |
| SD-02 | Scheduled notices are created but never shown | CORE-AB-02 | Not written |
| SD-03 | A new display starts with all sounds off | CORE-AB-09 | Not written |
| SD-04 | A western longitude is read as south | CORE-PRN-08, AC-CORE-12 | Not written on `main`. Fixture on `main`: [`western-longitude`](../fixtures/western-longitude.json). Open, not on main: data plane part in [PR #108](https://github.com/oillio/FirstMate/pull/108) (tests `western_longitude_and_southern_latitude_stay_negative_sd04` and `western_longitude_fixture_decodes_with_the_right_signs`). The print part (AC-CORE-12) is not written. |
| SD-05 | One bad GPS fix triggers the drag alarm | AW design inputs (5.1) | Not written. Fixture on `main`: [`gps-single-bad-fix`](../fixtures/gps-single-bad-fix.json) |
| SD-06 | Drag alarm delivery stops after an update | CORE-PL-01, CORE-AB-07 | Not written |
| SD-07 | A command is accepted but not executed, with no error | CORE-OUT-02 (future DK) | Out of scope |
| SD-08 | A command executes in the wrong direction | CORE-OUT-02 (future DK) | Out of scope |
| SD-09 | An integration fails with no values and no error | CORE-AB-10, CORE-DP-10 | Not written on `main`. Fixture on `main`: [`silent-integration`](../fixtures/silent-integration.json). Open, not on main: data plane part in [PR #97](https://github.com/oillio/FirstMate/pull/97) (test `silent_integration_gives_no_depth_value` in `replay_fixtures.rs`). The alarm part (CORE-AB-10) is not written. |
| SD-10 | A radar in standby guards nothing and raises nothing | CORE-AB-10 | Not written. Fixture on `main`: [`radar-standby`](../fixtures/radar-standby.json) (claim and heartbeat only; it cannot show a standby state) |

## Rules

- A seeded-defect test never changes to make code pass.
- Add a new seeded defect for every field defect that reaches the boat.
