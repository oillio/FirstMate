//! `dp-replay`: read a candump log and print each value with its provenance.
//!
//! Usage: `dp-replay <file | ->`
//!
//! It reads only. It has no transmit path. All limits are `[VERIFY]` placeholders
//! (see `limits.rs`). Do not use the output as a reading from a boat.

use std::io::{BufReader, Write};

use firstmate_dataplane::candump::CandumpReader;
use firstmate_dataplane::clock::ReplayClock;
use firstmate_dataplane::limits::Limits;
use firstmate_dataplane::pipeline::{Event, Pipeline};
use firstmate_dataplane::provenance::Origin;

fn main() -> std::process::ExitCode {
    let Some(path) = std::env::args().nth(1) else {
        eprintln!("usage: dp-replay <candump file | ->");
        return std::process::ExitCode::from(2);
    };
    let input: Box<dyn std::io::Read> = if path == "-" {
        Box::new(std::io::stdin())
    } else {
        match std::fs::File::open(&path) {
            Ok(f) => Box::new(f),
            Err(e) => {
                eprintln!("cannot open {path}: {e}");
                return std::process::ExitCode::from(2);
            }
        }
    };
    let mut pipeline = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut parse_errors = 0u64;
    let mut out = std::io::stdout().lock();
    for item in CandumpReader::new(BufReader::new(input)) {
        let frame = match item {
            Ok(f) => f,
            Err(e) => {
                parse_errors += 1;
                eprintln!("line {}: {:?}", e.line, e.kind);
                continue;
            }
        };
        let now = clock.observe(frame.timestamp_us);
        for event in pipeline.ingest(&frame, now) {
            let line = match event {
                Event::Value(m) => {
                    let (v, r) = m.value_for_display(now, pipeline.limits());
                    let p = m.provenance();
                    format!(
                        "value {} = {v:.3} src=0x{:016X}@{} pgn={} recv_us={} replay={} usable={}",
                        m.quantity().name(),
                        p.source.name.0,
                        p.source.address,
                        p.pgn,
                        p.receive_wall_us,
                        p.origin == Origin::Replay,
                        r.is_ok()
                    )
                }
                Event::Claim(s) => format!("claim name=0x{:016X} addr={}", s.name.0, s.address),
                Event::Rejected(r) => format!(
                    "rejected pgn={} addr={} reason={:?}",
                    r.pgn, r.address, r.reason
                ),
            };
            if writeln!(out, "{line}").is_err() {
                return std::process::ExitCode::from(1);
            }
        }
    }
    eprintln!(
        "stats: {:?} parse_errors={parse_errors} clock_backward_steps={}",
        pipeline.stats(),
        clock.backward_steps()
    );
    std::process::ExitCode::SUCCESS
}
