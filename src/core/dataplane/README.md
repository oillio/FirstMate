# firstmate-dataplane

CORE data plane, first slice. Rust. Read-only. No alarm logic. No transmit code.

Status: draft. Not in production. It needs the skipper's LGTM before it goes into production (AGENTS.md hard rule 9).

## What it does

| Part | File | Requirement |
|---|---|---|
| Read `candump -l` logs | `src/candump.rs` | ADR-0007, CORE-REC-01 |
| Decode with canboat `=10.0.0` | `src/pipeline.rs` | ADR-0006 |
| Source identity from address claim | `src/claims.rs` | CORE-DP-03, CORE-DP-15 |
| Provenance on each value | `src/provenance.rs` | CORE-DP-02 |
| Replay flag | `Origin::Replay` | CORE-REC-03 |
| Plausibility range | `src/limits.rs`, `src/measurement.rs` | CORE-DP-09 |
| Maximum age, monotonic clock | `src/limits.rs`, `src/clock.rs` | CORE-DP-10, CORE-DP-18 |

Values decoded: water depth (PGN 128267), apparent wind speed (130306), speed over ground (129026), position (129025: latitude and longitude, degrees, west and south negative; both or neither: if one is bad the frame gives no position. A consumer pairs a latitude and a longitude only with the same source, PGN and `receive_mono`), vessel heading (127250: degrees, true or magnetic, no conversion between them).

## Rules for a consumer

- Read `provenance().origin` before you use a value. `usable()` checks only plausibility and age. It does not check the replay flag (CORE-REC-03). A replay value passes `usable()`.
- A NAME has one canonical form (CORE-DP-03): the 64-bit value of the 8 data bytes of the address claim, little-endian, as on the bus. All 64 bits count, the reserved bit too. The text form is 16 hex digits, most significant first, for example `0807060504030201`. `IsoName::parse_hex` accepts that form, with or without `0x`, in any case. It rejects all other text. Use it for each NAME that a person enters, such as a block list. The skipper has not yet confirmed this form `[ABOARD]`.
- Do not use canboat `DecodedPgn::iso_name()`. It builds the NAME from fields and drops the reserved bit.

## Run

```
cargo test
cargo run --bin dp-replay -- data/captures/some.log
```

## What it does not do

- No live SocketCAN input. [STACK] The live monotonic clock comes with it.
- No source priority, failover, or flood protection (CORE-DP-04 to DP-08, DP-14).
- No jump filter or "one bad fix" filter for position (SD-05). It needs a vessel-profile value. No conversion of magnetic heading to true: there is no variation source.
- No sensor time. The PGNs in this slice carry none. `time_skew_exceeds` exists and has a test, but nothing calls it yet. The skew limit is `[VERIFY]`.
- No replay and live interlock (CORE-REC-04).
- No decompression. Pipe a compressed hour through `zcat`.
- Address claims at start: a replay of one hourly file rejects values until a device claims again (review question Q1, open until the first capture [ABOARD]).

## Placeholders

Every maximum age in `src/limits.rs` is a `[VERIFY]` placeholder. So are the depth, wind and speed ranges. The latitude (-90 to 90), longitude (-180 to 180) and heading (0 to 360, 360 excluded) ranges are the physical limits of the unit, not placeholders. The skipper sets the real values (OQ-CORE-4). The test data is synthetic. It is built in `tests/pipeline.rs` and is not a recording.
