//! End-to-end tests: synthetic candump text in, values with provenance out.
//!
//! All data here is SYNTHETIC. It is built with the canboat encoder in this
//! file. It is not a recording and it is not a sensor reading from a boat.

#![allow(
    clippy::unwrap_used,
    clippy::expect_used,
    clippy::panic,
    clippy::indexing_slicing
)]

use canboat::ids::field::{
    cog_sog_rapid_update as sog, iso_address_claim as claim, water_depth as depth, wind_data as wd,
};
use canboat::{Database, EncodeValue, Frame, Units};
use firstmate_dataplane::candump::CandumpReader;
use firstmate_dataplane::clock::{MonoNanos, ReplayClock};
use firstmate_dataplane::limits::{Limits, Quantity};
use firstmate_dataplane::pipeline::{Event, Pipeline, RejectReason};
use firstmate_dataplane::provenance::{IsoName, Origin, QualityFlags};

fn db() -> &'static Database {
    Database::embedded(Units::Si)
}

/// Make a candump line from an encoded message (single-frame PGNs only).
fn line(ts_us: u64, src: u8, f: &Frame) -> String {
    let pf = (f.pgn >> 8) & 0xFF;
    let ps = if pf < 240 { 0xFF } else { f.pgn & 0xFF };
    let id = (u32::from(f.prio) << 26)
        | (((f.pgn >> 16) & 1) << 24)
        | (pf << 16)
        | (ps << 8)
        | u32::from(src);
    let hex: String = f.data.iter().map(|b| format!("{b:02X}")).collect();
    format!(
        "({}.{:06}) can0 {id:08X}#{hex}",
        ts_us / 1_000_000,
        ts_us % 1_000_000
    )
}

fn address_claim_line(ts: u64, src: u8, unique: u32) -> String {
    let f = db()
        .encode("isoAddressClaim")
        .unwrap()
        .push(claim::UNIQUE_NUMBER, unique)
        .unwrap()
        .build()
        .unwrap();
    line(ts, src, &f)
}

fn depth_line(ts: u64, src: u8, metres: f64) -> String {
    let f = db()
        .encode("waterDepth")
        .unwrap()
        .push(depth::DEPTH, metres)
        .unwrap()
        .build()
        .unwrap();
    line(ts, src, &f)
}

fn wind_line(ts: u64, src: u8, speed: f64, reference: &str) -> String {
    let f = db()
        .encode("windData")
        .unwrap()
        .push(wd::WIND_SPEED, speed)
        .unwrap()
        .push(wd::REFERENCE, EncodeValue::Lookup(reference.into()))
        .unwrap()
        .build()
        .unwrap();
    line(ts, src, &f)
}

fn sog_line(ts: u64, src: u8, mps: f64) -> String {
    let f = db()
        .encode("cogSogRapidUpdate")
        .unwrap()
        .push(sog::SOG, mps)
        .unwrap()
        .build()
        .unwrap();
    line(ts, src, &f)
}

/// Run a log through a pipeline. Returns all events with the mono time of each frame.
fn run(origin: Origin, log: &str) -> (Pipeline, Vec<(MonoNanos, Event)>) {
    let mut p = Pipeline::new(origin, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut out = Vec::new();
    let log = format!("{log}\n");
    for item in CandumpReader::new(log.as_bytes()) {
        let frame = item.expect("synthetic log must parse");
        let mono = clock.observe(frame.timestamp_us);
        for e in p.ingest(&frame, mono) {
            out.push((mono, e));
        }
    }
    (p, out)
}

fn values(events: &[(MonoNanos, Event)]) -> Vec<&firstmate_dataplane::measurement::Measurement> {
    events
        .iter()
        .filter_map(|(_, e)| {
            if let Event::Value(m) = e {
                Some(m)
            } else {
                None
            }
        })
        .collect()
}

const T0: u64 = 1_700_000_000_000_000;

#[test]
fn value_after_claim_has_full_provenance() {
    let log = [
        address_claim_line(T0, 0x23, 77),
        depth_line(T0 + 100_000, 0x23, 12.5),
    ]
    .join("\n");
    let (_, ev) = run(Origin::Replay, &log);
    let vals = values(&ev);
    assert_eq!(vals.len(), 1);
    let m = vals[0];
    assert_eq!(m.quantity(), Quantity::DepthBelowTransducer);
    let p = m.provenance();
    assert_eq!(p.source.address, 0x23);
    assert_ne!(p.source.name, IsoName(0));
    assert_eq!(p.pgn, 128267);
    assert_eq!(p.origin, Origin::Replay);
    assert_eq!(p.receive_wall_us, T0 + 100_000);
    assert_eq!(p.receive_mono, MonoNanos(100_000_000));
    assert_eq!(p.sensor_time, None);
    assert!(p.quality.is_empty());
    let l = Limits::placeholder_unverified();
    let v = m.usable(MonoNanos(100_000_000), &l).unwrap();
    assert!((v - 12.5).abs() < 0.01, "got {v}");
}

#[test]
fn live_origin_is_not_replay() {
    let log = [address_claim_line(T0, 5, 1), depth_line(T0 + 1, 5, 3.0)].join("\n");
    let (_, ev) = run(Origin::Live, &log);
    assert_eq!(values(&ev)[0].provenance().origin, Origin::Live);
}

#[test]
fn value_before_claim_is_rejected_dp15() {
    let log = [
        depth_line(T0, 0x23, 12.5),
        address_claim_line(T0 + 10, 0x23, 77),
        depth_line(T0 + 20, 0x23, 12.5),
    ]
    .join("\n");
    let (p, ev) = run(Origin::Replay, &log);
    assert_eq!(
        values(&ev).len(),
        1,
        "only the value after the claim counts"
    );
    let rejected: Vec<_> = ev
        .iter()
        .filter_map(|(_, e)| {
            if let Event::Rejected(r) = e {
                Some(r)
            } else {
                None
            }
        })
        .collect();
    assert_eq!(rejected.len(), 1);
    assert_eq!(rejected[0].reason, RejectReason::UnclaimedSource);
    assert_eq!(p.stats().rejected, 1);
}

#[test]
fn blocked_source_is_rejected_dp03() {
    let log = [address_claim_line(T0, 9, 55), depth_line(T0 + 10, 9, 4.0)].join("\n");
    let mut p = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut events = Vec::new();
    let log = format!("{log}\n");
    for (i, item) in CandumpReader::new(log.as_bytes()).enumerate() {
        let f = item.unwrap();
        let mono = clock.observe(f.timestamp_us);
        let evs = p.ingest(&f, mono);
        if i == 0 {
            // Learn the NAME from the claim, then block it.
            let Event::Claim(s) = &evs[0] else {
                panic!("no claim")
            };
            p.block(s.name);
        } else {
            events.extend(evs);
        }
    }
    assert!(
        matches!(events[0], Event::Rejected(ref r) if matches!(r.reason, RejectReason::BlockedSource(_)))
    );
}

#[test]
fn implausible_depth_is_flagged_and_unusable_dp09() {
    // The example from CORE-DP-09: 504 m from a plotter with no transducer.
    let log = [address_claim_line(T0, 3, 1), depth_line(T0 + 10, 3, 504.0)].join("\n");
    let (p, ev) = run(Origin::Replay, &log);
    let m = values(&ev)[0];
    assert!(m.provenance().quality.contains(QualityFlags::OUT_OF_RANGE));
    assert_eq!(p.stats().out_of_range, 1);
    let e = m.usable(MonoNanos(10_000), p.limits()).unwrap_err();
    assert!(e.out_of_range && !e.stale);
}

#[test]
fn old_value_is_stale_dp10() {
    let log = [address_claim_line(T0, 3, 1), depth_line(T0 + 10, 3, 8.0)].join("\n");
    let (p, ev) = run(Origin::Replay, &log);
    let m = values(&ev)[0];
    let max = p.limits().get(Quantity::DepthBelowTransducer).max_age_ns;
    let t = m.provenance().receive_mono;
    assert!(m.usable(MonoNanos(t.0 + max), p.limits()).is_ok());
    let e = m.usable(MonoNanos(t.0 + max + 1), p.limits()).unwrap_err();
    assert!(e.stale);
}

#[test]
fn wall_clock_jump_back_does_not_refresh_a_value_dp18() {
    // The log time stamp jumps back by one hour after the depth value.
    let log = [
        address_claim_line(T0, 3, 1),
        depth_line(T0 + 1_000_000, 3, 8.0),
        sog_line(T0 + 1_000_000 - 3_600_000_000, 3, 2.0),
    ]
    .join("\n");
    let mut p = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut depth_value = None;
    let log = format!("{log}\n");
    let mut last_now = MonoNanos(0);
    for item in CandumpReader::new(log.as_bytes()) {
        let f = item.unwrap();
        last_now = clock.observe(f.timestamp_us);
        for e in p.ingest(&f, last_now) {
            if let Event::Value(m) = e
                && m.quantity() == Quantity::DepthBelowTransducer
            {
                depth_value = Some(m);
            }
        }
    }
    assert_eq!(clock.backward_steps(), 1);
    // "now" did not go back, so the age of the depth value did not shrink.
    let m = depth_value.unwrap();
    assert!(
        m.age_ns(last_now) < 1_000,
        "age stays at zero or more, never negative"
    );
    assert!(last_now >= m.provenance().receive_mono);
}

#[test]
fn wind_reference_other_than_apparent_gives_no_value() {
    let log = [
        address_claim_line(T0, 3, 1),
        wind_line(T0 + 1, 3, 6.0, "True (boat referenced)"),
        wind_line(T0 + 2, 3, 7.0, "Apparent"),
    ]
    .join("\n");
    let (p, ev) = run(Origin::Replay, &log);
    let vals = values(&ev);
    assert_eq!(vals.len(), 1);
    assert_eq!(vals[0].quantity(), Quantity::ApparentWindSpeed);
    assert_eq!(p.stats().unmapped, 1);
}

#[test]
fn sog_is_decoded() {
    let log = [address_claim_line(T0, 3, 1), sog_line(T0 + 1, 3, 3.5)].join("\n");
    let (_, ev) = run(Origin::Replay, &log);
    let m = values(&ev)[0];
    assert_eq!(m.quantity(), Quantity::SpeedOverGround);
    let v = m
        .usable(MonoNanos(1_000), &Limits::placeholder_unverified())
        .unwrap();
    assert!((v - 3.5).abs() < 0.01);
}

#[test]
fn not_available_sentinel_is_rejected_not_a_value() {
    // Depth with all data bytes 0xFF is "not available" on the wire.
    let ff = "(1700000000.000010) can0 09F50B03#FFFFFFFFFFFFFFFF".to_string();
    let log = [address_claim_line(T0, 3, 1), ff].join("\n");
    let (_, ev) = run(Origin::Replay, &log);
    assert!(values(&ev).is_empty());
    assert!(
        ev.iter()
            .any(|(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::NoValue))
    );
}

#[test]
fn fast_packet_message_is_reassembled_and_counted_not_lost() {
    // PGN 126996 (Product Information) is a fast-packet message. Split it by hand.
    let f = db().encode("productInformation").unwrap().build().unwrap();
    assert!(f.data.len() > 8, "needs more than one CAN frame");
    let mut log = vec![address_claim_line(T0, 3, 1)];
    let mut ts = T0 + 1;
    let mut first = vec![0x40u8, f.data.len() as u8];
    let head: Vec<u8> = f.data.iter().take(6).copied().collect();
    first.extend(&head);
    let mut frames = vec![first];
    let rest = &f.data[6..];
    for (i, c) in rest.chunks(7).enumerate() {
        let mut fr = vec![0x40 | (i as u8 + 1)];
        fr.extend(c);
        while fr.len() < 8 {
            fr.push(0xFF);
        }
        frames.push(fr);
    }
    let id = (6u32 << 26) | (0xF0 << 16) | (0x14 << 8) | 3; // PGN 126996 = 0x1F014: page 1
    let id = id | (1 << 24);
    for fr in frames {
        let hex: String = fr.iter().map(|b| format!("{b:02X}")).collect();
        log.push(format!(
            "({}.{:06}) can0 {id:08X}#{hex}",
            ts / 1_000_000,
            ts % 1_000_000
        ));
        ts += 1;
    }
    let (p, ev) = run(Origin::Replay, &log.join("\n"));
    assert!(values(&ev).is_empty());
    assert_eq!(p.stats().reassembly_errors, 0);
    assert_eq!(p.stats().decode_errors + p.stats().unknown_pgn, 0);
    assert_eq!(
        p.stats().unmapped,
        1,
        "one complete message after reassembly"
    );
}

#[test]
fn unknown_or_bad_frames_are_counted() {
    // PGN 0x1EF00 (proprietary, short) with 1 byte. Whatever canboat does, nothing is lost silently.
    let log = [
        address_claim_line(T0, 3, 1),
        "(1700000000.000020) can0 09F50B03#00".to_string(),
    ]
    .join("\n");
    let (p, ev) = run(Origin::Replay, &log);
    assert!(values(&ev).is_empty());
    let s = p.stats();
    assert_eq!(s.frames, 2);
    assert!(
        s.decode_errors + s.unknown_pgn + s.unmapped + s.rejected + s.reassembly_errors >= 1,
        "{s:?}"
    );
}

#[test]
fn stale_value_stays_stale_after_the_log_clock_steps_back_m1() {
    // Depth at T0+1 s. Then the log time goes back one hour. Then 30 min of SOG frames from another device.
    let mut lines = vec![
        address_claim_line(T0, 7, 1),
        address_claim_line(T0, 8, 2),
        depth_line(T0 + 1_000_000, 7, 12.0),
    ];
    let back = T0 + 1_000_000 - 3_600_000_000;
    for i in 0..1800u64 {
        lines.push(sog_line(back + i * 1_000_000, 8, 2.0));
    }
    let log = format!("{}\n", lines.join("\n"));
    let mut p = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut depth = None;
    let mut now = MonoNanos(0);
    for item in CandumpReader::new(log.as_bytes()) {
        let f = item.unwrap();
        now = clock.observe(f.timestamp_us);
        for e in p.ingest(&f, now) {
            if let Event::Value(m) = e
                && m.quantity() == Quantity::DepthBelowTransducer
            {
                depth = Some(m);
            }
        }
    }
    assert_eq!(clock.backward_steps(), 1);
    let m = depth.unwrap();
    assert!(
        m.age_ns(now) > 1_700_000_000_000,
        "age is {}",
        m.age_ns(now)
    );
    assert!(m.usable(now, p.limits()).unwrap_err().stale);
}

/// Run a log. Return the name of the claim that each address holds in the values.
fn names_of_values(ev: &[(MonoNanos, Event)]) -> Vec<IsoName> {
    values(ev)
        .iter()
        .map(|m| m.provenance().source.name)
        .collect()
}

#[test]
fn silent_holder_loses_the_address_to_a_new_device_n1() {
    // Device A (unique 1) claims address 7, then is off. Device B (unique 999) takes address 7 later.
    // Inside the contest window the value is rejected. After it, the value has B's identity.
    let a = address_claim_line(T0, 7, 1);
    let b = address_claim_line(T0 + 10_000, 7, 999);
    let inside = depth_line(T0 + 20_000, 7, 12.0); // 10 ms after the claim of B
    let after = depth_line(T0 + 10_000 + 1_500_000, 7, 12.0); // 1.5 s after
    let (_, ev) = run(Origin::Replay, &[a, b, inside, after].join("\n"));
    assert!(
        ev.iter().any(
            |(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::ClaimContested)
        )
    );
    assert!(ev.iter().any(
        |(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::ContestedSource)
    ));
    let names = names_of_values(&ev);
    assert_eq!(names.len(), 1);
    // Identity of B: the claim of B is the second Claim-less event, so compare with a claim at a free address.
    let (_, ev_b) = run(Origin::Replay, &[address_claim_line(T0, 9, 999)].join("\n"));
    let b_name = ev_b
        .iter()
        .find_map(|(_, e)| {
            if let Event::Claim(s) = e {
                Some(s.name)
            } else {
                None
            }
        })
        .unwrap();
    assert_eq!(names[0], b_name);
}

#[test]
fn real_contest_the_holder_claims_again_and_keeps_the_address_n1() {
    let a1 = address_claim_line(T0, 7, 1);
    let b = address_claim_line(T0 + 10_000, 7, 999);
    let a2 = address_claim_line(T0 + 20_000, 7, 1);
    let val = depth_line(T0 + 30_000, 7, 12.0);
    let later = depth_line(T0 + 5_000_000, 7, 12.0);
    let (_, ev) = run(Origin::Replay, &[a1, b, a2, val, later].join("\n"));
    let a_name = ev
        .iter()
        .find_map(|(_, e)| {
            if let Event::Claim(s) = e {
                Some(s.name)
            } else {
                None
            }
        })
        .unwrap();
    let names = names_of_values(&ev);
    assert_eq!(names, vec![a_name, a_name]);
}

#[test]
fn cannot_claim_removes_the_identity_m2() {
    let log = [
        address_claim_line(T0, 7, 5),
        address_claim_line(T0 + 1, 254, 5),
        depth_line(T0 + 2, 7, 12.0),
    ]
    .join("\n");
    let (_, ev) = run(Origin::Replay, &log);
    assert!(
        ev.iter()
            .any(|(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::CannotClaim))
    );
    assert!(values(&ev).is_empty());
    assert!(ev.iter().any(
        |(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::UnclaimedSource)
    ));
}

#[test]
fn unknown_pgn_and_short_frames_have_their_own_counters_m4() {
    // PGN 0x1EF00 is a proprietary PGN in the range that canboat knows only as a fallback or not at all.
    let log = [
        address_claim_line(T0, 3, 1),
        "(1700000000.000020) can0 09EF0003#00".to_string(),
    ]
    .join("\n");
    let (p, _) = run(Origin::Replay, &log);
    let s = p.stats();
    assert_eq!(s.short_frames, 1);
    assert_eq!(s.frames, 2);
}

/// A raw address claim frame (PGN 60928) from `src` with the given 8 data bytes.
fn raw_claim_line(ts_us: u64, src: u8, data: [u8; 8]) -> String {
    let hex: String = data.iter().map(|b| format!("{b:02X}")).collect();
    format!(
        "({}.{:06}) can0 18EEFF{src:02X}#{hex}",
        ts_us / 1_000_000,
        ts_us % 1_000_000
    )
}

#[test]
fn raw_name_with_reserved_bit_matches_block_list_dp03() {
    // Claim data 01..08: byte 6 is 0x07, so the reserved bit (byte 6, bit 0)
    // is set. The canonical NAME keeps it. Issue 89 item 2.
    let log = [
        raw_claim_line(T0, 9, [1, 2, 3, 4, 5, 6, 7, 8]),
        depth_line(T0 + 10, 9, 4.0),
    ]
    .join("\n");
    let (_, ev) = run(Origin::Replay, &log);
    let name = ev
        .iter()
        .find_map(|(_, e)| match e {
            Event::Claim(s) => Some(s.name),
            _ => None,
        })
        .expect("claim event");
    assert_eq!(name, IsoName(0x0807_0605_0403_0201));

    // A person enters the raw NAME as hex text. It must match.
    let entered = IsoName::parse_hex("0807060504030201").unwrap();
    assert_eq!(entered, name);

    // Block by the entered NAME. The device is then rejected.
    let mut p = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    p.block(entered);
    let mut clock = ReplayClock::new();
    let text = format!("{log}\n");
    let mut events = Vec::new();
    for item in CandumpReader::new(text.as_bytes()) {
        let f = item.unwrap();
        let mono = clock.observe(f.timestamp_us);
        events.extend(p.ingest(&f, mono));
    }
    assert!(
        events.iter().any(|e| matches!(
            e,
            Event::Rejected(r) if matches!(r.reason, RejectReason::BlockedSource(n) if n == entered)
        )),
        "{events:?}"
    );
    assert!(!events.iter().any(|e| matches!(e, Event::Value(_))));
}

/// Log for issue 99: holder (unique 1) is alive at address 7, then device 999 claims it
/// at T0 + 1 s. The holder does not claim again. Both send depth after the window.
fn ambiguous_log(extra: &[String]) -> Vec<String> {
    let mut log = vec![
        address_claim_line(T0, 7, 1),
        depth_line(T0 + 500_000, 7, 12.0),
        address_claim_line(T0 + 1_000_000, 7, 999),
        depth_line(T0 + 1_100_000, 7, 3.0), // inside the window: contested
        depth_line(T0 + 3_000_000, 7, 12.0), // after the window: ambiguous
        depth_line(T0 + 3_500_000, 7, 3.0),
    ];
    log.extend_from_slice(extra);
    log
}

#[test]
fn live_holder_and_a_second_claim_make_values_ambiguous_issue99() {
    let (p, ev) = run(Origin::Replay, &ambiguous_log(&[]).join("\n"));
    // Only the value before the claim is usable.
    assert_eq!(values(&ev).len(), 1);
    let amb = ev
        .iter()
        .filter(
            |(_, e)| matches!(e, Event::Rejected(r) if r.reason == RejectReason::AmbiguousSource),
        )
        .count();
    assert_eq!(amb, 2);
    assert_eq!(p.stats().ambiguous_rejected, 2);
}

#[test]
fn ambiguous_address_ends_when_the_claimant_cannot_claim_issue99() {
    let extra = [
        address_claim_line(T0 + 4_000_000, 254, 999),
        depth_line(T0 + 4_100_000, 7, 12.0),
    ];
    let (_, ev) = run(Origin::Replay, &ambiguous_log(&extra).join("\n"));
    // The holder keeps the address: the first and the last value are usable.
    assert_eq!(values(&ev).len(), 2);
}

#[test]
fn ambiguous_address_ends_when_the_holder_cannot_claim_issue99() {
    let extra = [
        address_claim_line(T0 + 4_000_000, 254, 1),
        depth_line(T0 + 4_100_000, 7, 3.0),
    ];
    let (_, ev) = run(Origin::Replay, &ambiguous_log(&extra).join("\n"));
    let names = names_of_values(&ev);
    assert_eq!(names.len(), 2);
    assert_ne!(names[0], names[1]); // the claimant takes the address
}

#[test]
fn blocked_holder_cannot_return_under_the_name_of_a_claimant_issue99() {
    let log = [
        address_claim_line(T0, 7, 1),
        depth_line(T0 + 500_000, 7, 12.0), // the holder is alive (and blocked below)
        address_claim_line(T0 + 1_000_000, 7, 999),
        depth_line(T0 + 3_000_000, 7, 12.0), // after the window
    ];
    let mut p = Pipeline::new(Origin::Replay, Limits::placeholder_unverified());
    let mut clock = ReplayClock::new();
    let mut ev = Vec::new();
    for (i, l) in log.iter().enumerate() {
        if i == 1 {
            // Block the holder after its claim. Its NAME is the one in the claim event.
            let name = ev
                .iter()
                .find_map(|e| {
                    if let Event::Claim(s) = e {
                        Some(s.name)
                    } else {
                        None
                    }
                })
                .unwrap();
            p.block(name);
        }
        for f in CandumpReader::new(format!("{l}\n").as_bytes()) {
            let f = f.unwrap();
            let now = clock.observe(f.timestamp_us);
            ev.extend(p.ingest(&f, now));
        }
    }
    assert!(
        values(
            &ev.iter()
                .cloned()
                .map(|e| (MonoNanos(0), e))
                .collect::<Vec<_>>()
        )
        .is_empty()
    );
    assert_eq!(p.stats().ambiguous_rejected, 1);
}
