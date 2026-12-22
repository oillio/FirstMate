//! Replay regression over the synthetic fixtures (`docs/specs/core.md` section 8).
//!
//! Each `eval/fixtures/*.candump` file runs through the [`Pipeline`]. The test
//! builds a short summary and compares it with the stored file
//! `eval/fixtures/expected/<name>.dataplane.json`. A fixture with no stored
//! summary fails the test. This is the first SD-09 test (data plane part).
//!
//! To write the stored files again, run `FIRSTMATE_BLESS=1 cargo test`.
//! A change to a stored file goes in a reviewed pull request.
//!
//! All data is SYNTHETIC (`tools/gen_fixtures.py`). Every limit in the
//! summary is a `[VERIFY]` placeholder (`limits.rs`). When the skipper sets
//! the real limits (OQ-CORE-4), bless the files again.
//!
//! Requirements: CORE-REC-02, CORE-REC-03, CORE-DP-09, CORE-DP-10, CORE-DP-18.

#![allow(
    clippy::unwrap_used,
    clippy::expect_used,
    clippy::panic,
    clippy::indexing_slicing
)]

use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::path::{Path, PathBuf};

use firstmate_dataplane::candump::CandumpReader;
use firstmate_dataplane::clock::{MonoNanos, ReplayClock};
use firstmate_dataplane::limits::Limits;
use firstmate_dataplane::measurement::Measurement;
use firstmate_dataplane::pipeline::{Event, Pipeline};
use firstmate_dataplane::provenance::Origin;

fn fixtures_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../eval/fixtures")
}

/// Summary of one fixture run.
#[derive(Default)]
struct Summary {
    frames: u64,
    parse_errors: u64,
    backward_clock_steps: u64,
    claims: u64,
    /// "quantity pgn source" -> number of values.
    values: BTreeMap<String, u64>,
    /// Number of values with the replay flag, and without it.
    replay_values: u64,
    non_replay_values: u64,
    /// Values flagged out of range at decode time.
    flagged_out_of_range: u64,
    /// Flagged values that `usable` still accepted at receipt. Must be 0.
    flagged_but_usable: u64,
    /// Reason -> number of rejected values.
    rejections: BTreeMap<String, u64>,
    /// "quantity source" -> number of fresh-to-stale transitions.
    stale_transitions: BTreeMap<String, u64>,
    /// Per quantity: state of the newest value at the end of the log.
    final_state: BTreeMap<String, String>,
    /// Value seen after a stale transition that `usable` accepted with an old receive time.
    stale_but_usable: u64,
    stats: Vec<(&'static str, u64)>,
}

fn source_label(m: &Measurement) -> String {
    let p = m.provenance();
    format!("0x{:016X}@{}", p.source.name.0, p.source.address)
}

fn run_fixture(path: &Path) -> Summary {
    let limits = Limits::placeholder_unverified();
    let mut pipeline = Pipeline::new(Origin::Replay, limits.clone());
    let mut clock = ReplayClock::new();
    let mut s = Summary::default();
    // Newest value of each quantity and source, and whether it was stale at the last frame.
    let mut newest: BTreeMap<String, (Measurement, bool)> = BTreeMap::new();
    let mut last_mono = MonoNanos(0);
    let file = std::fs::File::open(path).expect("open fixture");
    for item in CandumpReader::new(std::io::BufReader::new(file)) {
        let Ok(frame) = item else {
            s.parse_errors += 1;
            continue;
        };
        s.frames += 1;
        let mono = clock.observe(frame.timestamp_us);
        last_mono = mono;
        for event in pipeline.ingest(&frame, mono) {
            match event {
                Event::Claim(_) => s.claims += 1,
                Event::Rejected(r) => {
                    *s.rejections.entry(format!("{:?}", r.reason)).or_default() += 1;
                }
                Event::Value(m) => {
                    let p = m.provenance();
                    *s.values
                        .entry(format!(
                            "{} pgn={} {}",
                            m.quantity().name(),
                            p.pgn,
                            source_label(&m)
                        ))
                        .or_default() += 1;
                    if p.origin == Origin::Replay {
                        s.replay_values += 1;
                    } else {
                        s.non_replay_values += 1;
                    }
                    let usable = m.usable(mono, &limits);
                    if p.quality
                        .contains(firstmate_dataplane::provenance::QualityFlags::OUT_OF_RANGE)
                    {
                        s.flagged_out_of_range += 1;
                        if usable.is_ok() {
                            s.flagged_but_usable += 1;
                        }
                    }
                    newest.insert(
                        format!("{} {}", m.quantity().name(), source_label(&m)),
                        (m, false),
                    );
                }
            }
        }
        // Stale check after each frame, with the clock that cannot jump back.
        for (key, (m, was_stale)) in &mut newest {
            let stale = m.usable(mono, &limits).err().is_some_and(|u| u.stale);
            if stale && !*was_stale {
                *s.stale_transitions.entry(key.clone()).or_default() += 1;
            }
            *was_stale = stale;
        }
    }
    s.backward_clock_steps = clock.backward_steps();
    for (key, (m, _)) in &newest {
        let state = match m.usable(last_mono, &limits) {
            Ok(_) => "usable".to_string(),
            Err(u) => format!(
                "not usable (stale={}, out_of_range={})",
                u.stale, u.out_of_range
            ),
        };
        s.final_state.insert(key.clone(), state);
        // A value that is stale at the end must not be accepted.
        if m.usable(last_mono, &limits).is_ok()
            && m.age_ns(last_mono) > limits.get(m.quantity()).max_age_ns
        {
            s.stale_but_usable += 1;
        }
    }
    let st = pipeline.stats();
    s.stats = vec![
        ("frames", st.frames),
        ("reassembly_errors", st.reassembly_errors),
        ("unknown_pgn", st.unknown_pgn),
        ("decode_errors", st.decode_errors),
        ("short_frames", st.short_frames),
        ("unmapped", st.unmapped),
        ("rejected", st.rejected),
        ("out_of_range", st.out_of_range),
        ("ambiguous_rejected", st.ambiguous_rejected),
    ];
    s
}

fn map_json(out: &mut String, name: &str, map: &BTreeMap<String, impl ToString>, last: bool) {
    if map.is_empty() {
        let _ = writeln!(out, "  \"{name}\": {{}}{}", if last { "" } else { "," });
        return;
    }
    let _ = write!(out, "  \"{name}\": {{");
    let mut first = true;
    for (k, v) in map {
        let sep = if first { "\n" } else { ",\n" };
        first = false;
        let v = v.to_string();
        // Numbers have no quotes. Text has quotes.
        if v.parse::<u64>().is_ok() {
            let _ = write!(out, "{sep}    \"{k}\": {v}");
        } else {
            let _ = write!(out, "{sep}    \"{k}\": \"{v}\"");
        }
    }
    let _ = writeln!(out, "\n  }}{}", if last { "" } else { "," });
}

/// Known defects of the data plane that a fixture shows. The stored summary
/// holds the CURRENT behaviour. It is not the correct result.
fn known_defects(name: &str) -> &'static [&'static str] {
    match name {
        "clock-jump" => &[
            "CORE-DP-18: the data plane counts a backward step of the system time. It does not log a forward step. A forward step adds to the age of every value and can make a value stale. The summary shows the forward step only as one stale transition of the position.",
        ],
        _ => &[],
    }
}

/// What the summary of a fixture does not cover yet. A new bless must keep or change this text on purpose.
fn not_covered(name: &str) -> &'static [&'static str] {
    match name {
        "bus-silence" => &[
            "Bus silence (AC-CORE-1) is not in this slice. The test checks the age only when a frame arrives. After the 15 s gap, a depth frame arrives first: depth shows no stale transition, and position shows one. The newest values are usable at the end.",
        ],
        "gnss-failover" => &[
            "Source priority and failover (CORE-DP-04 to DP-07) are not in this slice. COG and system time are not decoded.",
        ],
        "implausible-each-input" => &[
            "The warning on an implausible value (AC-CORE-1) is alarm-path work. It is not in this slice. The summary shows only the flags.",
        ],
        "gnss-jump" => &[
            "CORE-DP-09 jump check: the data plane checks only the range of each value. The 2 km position jump and the 30 m/s SOG are in range, so they are usable with no flag. The jump limits are not set [VERIFY].",
        ],
        "ais-flood" => &[
            "CORE-DP-14 flood protection is not in this slice. AIS (PGN 129039) is not decoded: the 300 reports count as unmapped. The summary shows that depth and position go on.",
        ],
        "silent-integration" => &[
            "The loss-of-input alarm (CORE-AB-10, SD-09) is not in this slice. The summary shows only that no depth value arrives.",
        ],
        "radar-standby" => &[
            "The loss-of-input alarm (CORE-AB-10, SD-10) is not in this slice. The heartbeats of the radar count as unmapped. The summary shows no sign that the radar sends no target data.",
        ],
        "flood" => &[
            "CORE-DP-14 flood protection: all values are accepted. The data plane has no flood protection in this slice.",
        ],
        "gps-single-bad-fix" => &[
            "The bad fix (about 7 km away) is in range, so it is usable with no flag. No jump check is in this slice (CORE-DP-09). The summary holds counts, so it does not show the bad fix.",
        ],
        "western-longitude" => &[
            "The summary holds counts, not values. It does not show the sign of latitude and longitude (CORE-PRN-08). The test western_longitude_fixture_decodes_with_the_right_signs in pipeline.rs checks the sign.",
        ],
        "out-of-range" => &[
            "The warning on an invalid value (CORE-DP-09) is alarm-path work. It is not in this slice. The summary shows only the flag and the rejects.",
        ],
        _ => &[],
    }
}

fn list_json(out: &mut String, name: &str, items: &[&str]) {
    if items.is_empty() {
        let _ = writeln!(out, "  \"{name}\": [],");
        return;
    }
    let _ = writeln!(out, "  \"{name}\": [");
    for (i, t) in items.iter().enumerate() {
        let sep = if i + 1 < items.len() { "," } else { "" };
        let _ = writeln!(out, "    \"{t}\"{sep}");
    }
    let _ = writeln!(out, "  ],");
}

fn to_json(name: &str, s: &Summary) -> String {
    let mut out = String::new();
    out.push_str("{\n");
    let _ = writeln!(out, "  \"fixture\": \"{name}\",");
    let _ = writeln!(
        out,
        "  \"note\": \"Synthetic fixture. Placeholder limits [VERIFY]. Write again with FIRSTMATE_BLESS=1.\","
    );
    list_json(&mut out, "known_defects", known_defects(name));
    list_json(&mut out, "not_covered", not_covered(name));
    let _ = writeln!(out, "  \"frames_parsed\": {},", s.frames);
    let _ = writeln!(out, "  \"parse_errors\": {},", s.parse_errors);
    let _ = writeln!(
        out,
        "  \"backward_clock_steps\": {},",
        s.backward_clock_steps
    );
    let _ = writeln!(out, "  \"claims\": {},", s.claims);
    let _ = writeln!(out, "  \"values_replay_flag\": {},", s.replay_values);
    let _ = writeln!(
        out,
        "  \"values_without_replay_flag\": {},",
        s.non_replay_values
    );
    let _ = writeln!(
        out,
        "  \"values_flagged_out_of_range\": {},",
        s.flagged_out_of_range
    );
    let stats: BTreeMap<String, u64> = s
        .stats
        .iter()
        .map(|(k, v)| ((*k).to_string(), *v))
        .collect();
    map_json(&mut out, "pipeline_stats", &stats, false);
    map_json(&mut out, "values_by_pgn_and_source", &s.values, false);
    map_json(&mut out, "rejections_by_reason", &s.rejections, false);
    map_json(&mut out, "stale_transitions", &s.stale_transitions, false);
    map_json(
        &mut out,
        "state_of_newest_value_at_end",
        &s.final_state,
        true,
    );
    out.push_str("}\n");
    out
}

fn fixture_names() -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(fixtures_dir())
        .expect("read eval/fixtures")
        .filter_map(|e| {
            let p = e.ok()?.path();
            (p.extension()? == "candump").then(|| p.file_stem()?.to_str().map(str::to_owned))?
        })
        .collect();
    names.sort();
    names
}

fn summary_of(name: &str) -> Summary {
    run_fixture(&fixtures_dir().join(format!("{name}.candump")))
}

#[test]
fn every_fixture_matches_its_stored_summary() {
    let names = fixture_names();
    assert!(!names.is_empty(), "no fixtures found");
    let bless = std::env::var_os("FIRSTMATE_BLESS").is_some();
    let dir = fixtures_dir().join("expected");
    let mut failures = Vec::new();
    for name in &names {
        let actual = to_json(name, &summary_of(name));
        let stored = dir.join(format!("{name}.dataplane.json"));
        if bless {
            std::fs::create_dir_all(&dir).unwrap();
            std::fs::write(&stored, &actual).unwrap();
            continue;
        }
        match std::fs::read_to_string(&stored) {
            Err(_) => failures.push(format!(
                "{name}: no stored summary {}. Run FIRSTMATE_BLESS=1 cargo test and review it.",
                stored.display()
            )),
            Ok(expected) if expected != actual => failures.push(format!(
                "{name}: summary differs from {}.\n--- stored\n{expected}--- actual\n{actual}",
                stored.display()
            )),
            Ok(_) => {}
        }
    }
    assert!(failures.is_empty(), "{}", failures.join("\n"));
}

#[test]
fn every_fixture_has_a_manifest() {
    for name in fixture_names() {
        assert!(
            fixtures_dir().join(format!("{name}.json")).exists(),
            "{name}: no manifest"
        );
    }
}

#[test]
fn all_values_carry_the_replay_flag() {
    // CORE-REC-03
    for name in fixture_names() {
        let s = summary_of(&name);
        assert_eq!(s.non_replay_values, 0, "{name}: a value has no replay flag");
        assert_eq!(s.parse_errors, 0, "{name}: parse errors");
    }
}

#[test]
fn no_flagged_or_stale_value_is_usable() {
    // CORE-DP-09, CORE-DP-10
    for name in fixture_names() {
        let s = summary_of(&name);
        assert_eq!(s.flagged_but_usable, 0, "{name}");
        assert_eq!(s.stale_but_usable, 0, "{name}");
    }
}

#[test]
fn stale_source_depth_goes_stale_and_stays_unusable() {
    // CORE-DP-10
    let s = summary_of("stale-source");
    let depth_stale: u64 = s
        .stale_transitions
        .iter()
        .filter(|(k, _)| k.starts_with("depth_below_transducer_m"))
        .map(|(_, v)| *v)
        .sum();
    assert_eq!(depth_stale, 1, "{:?}", s.stale_transitions);
    let states: Vec<_> = s
        .final_state
        .iter()
        .filter(|(k, _)| k.starts_with("depth_below_transducer_m"))
        .collect();
    assert!(!states.is_empty());
    for (k, v) in states {
        assert!(v.starts_with("not usable (stale=true"), "{k}: {v}");
    }
}

#[test]
fn silent_integration_gives_no_depth_value() {
    // SD-09, data plane part. CORE-DP-10. The alarm on the loss is CORE-AB-10 (later).
    let s = summary_of("silent-integration");
    assert!(s.claims >= 1, "the depth device must claim");
    assert!(
        !s.values
            .keys()
            .any(|k| k.starts_with("depth_below_transducer_m")),
        "no depth value expected: {:?}",
        s.values
    );
    assert!(
        !s.final_state
            .keys()
            .any(|k| k.starts_with("depth_below_transducer_m")),
        "the summary must show no depth value"
    );
    assert!(s.stale_transitions.is_empty());
    // The only values are the position of the other device.
    let kinds: Vec<_> = s
        .values
        .keys()
        .filter_map(|k| k.split(' ').next())
        .collect();
    assert_eq!(kinds, ["latitude_deg", "longitude_deg"]);
}

#[test]
fn out_of_range_values_are_flagged_and_not_usable() {
    // CORE-DP-09
    let s = summary_of("out-of-range");
    assert!(s.flagged_out_of_range >= 1, "a value must be flagged");
    assert_eq!(s.flagged_but_usable, 0);
    // Two values are rejects, not values: the depth sentinel "out of range" (canboat)
    // and the latitude over 90 degrees. The longitude of that frame is rejected too.
    assert_eq!(
        s.rejections,
        BTreeMap::from([
            ("OutOfRange".to_string(), 2),
            ("PairedValueInvalid".to_string(), 1)
        ])
    );
    // Only the flagged depth is implausible. The rest are plausible.
    assert_eq!(s.flagged_out_of_range, 1);
}

#[test]
fn clock_jump_backward_step_never_makes_a_stale_value_fresh() {
    // CORE-DP-18. The guarantee in this slice: the monotonic clock never goes
    // back, so a backward step of the system time adds no age and removes
    // none. A FORWARD step adds its size to every age. That can make a value
    // stale. This is the safe direction. The data plane does not log a
    // forward step (known defect, see `known_defects`).
    let s = summary_of("clock-jump");
    assert_eq!(s.backward_clock_steps, 1, "the fixture steps back once");
    assert_eq!(s.stale_but_usable, 0);
    // The mono clock of the replay never goes back, frame by frame.
    let file = std::fs::File::open(fixtures_dir().join("clock-jump.candump")).unwrap();
    let mut clock = ReplayClock::new();
    let mut prev = MonoNanos(0);
    let mut max_gap_ns = 0;
    for item in CandumpReader::new(std::io::BufReader::new(file)) {
        let now = clock.observe(item.unwrap().timestamp_us);
        assert!(now >= prev, "the mono clock went back");
        max_gap_ns = max_gap_ns.max(now.since(prev));
        prev = now;
    }
    // The forward step shows in the mono time as one large gap (about 3600 s).
    assert!(
        max_gap_ns >= 3_000_000_000_000,
        "forward step not seen: {max_gap_ns}"
    );
    // A depth frame is the first frame after the forward step, so depth shows no stale
    // transition. The position is older than that frame by the step, so latitude and
    // longitude go stale once. This is a property of the frame order.
    let stale: Vec<_> = s
        .stale_transitions
        .iter()
        .map(|(k, n)| (k.split(' ').next().unwrap(), *n))
        .collect();
    assert_eq!(stale, [("latitude_deg", 1), ("longitude_deg", 1)]);
}

#[test]
fn duplicate_source_values_are_ambiguous_and_not_usable() {
    // CORE-DP-03, CORE-DP-15, issue #99. The fixture has two devices at address 0x23
    // after t+20 s. They send depth 12 m and 3 m. The first device is alive when the
    // second one claims, so no evidence says which device sent a value. Each depth after
    // the claim is a reject. The second NAME never gets a value.
    let s = summary_of("duplicate-source");
    let depth: Vec<_> = s
        .values
        .iter()
        .filter(|(k, _)| k.starts_with("depth_below_transducer_m"))
        .collect();
    assert_eq!(depth.len(), 1, "{depth:?}");
    assert!(depth[0].0.contains("0x00008200222003E9@35"), "{depth:?}");
    assert_eq!(*depth[0].1, 19, "only the depths before the second claim");
    assert_eq!(
        s.rejections,
        BTreeMap::from([
            ("AmbiguousSource".to_string(), 80),
            ("ClaimContested".to_string(), 1),
            ("ContestedSource".to_string(), 1)
        ])
    );
    // The last good depth goes stale. No depth is usable at the end.
    for (k, v) in &s.final_state {
        if k.starts_with("depth_below_transducer_m") {
            assert!(v.starts_with("not usable (stale=true"), "{k}: {v}");
        }
    }
}

#[test]
fn every_fixture_has_a_stored_summary() {
    for name in fixture_names() {
        assert!(
            fixtures_dir()
                .join("expected")
                .join(format!("{name}.dataplane.json"))
                .exists(),
            "{name}: no stored summary"
        );
    }
}

#[test]
fn every_not_covered_fixture_says_so() {
    for name in [
        "flood",
        "gps-single-bad-fix",
        "western-longitude",
        "out-of-range",
        "bus-silence",
        "gnss-failover",
        "implausible-each-input",
        "gnss-jump",
        "ais-flood",
        "radar-standby",
        "silent-integration",
    ] {
        assert!(!not_covered(name).is_empty(), "{name}");
    }
}
