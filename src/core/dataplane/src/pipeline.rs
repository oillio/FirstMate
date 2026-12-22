//! From raw CAN frames to values with provenance.
//!
//! One frame in, zero or more [`Event`]s out. The pipeline uses the pinned
//! `canboat` crate for fast-packet reassembly and decode (ADR-0006). The
//! project code here is: the address claim table, the PGN to value mapping,
//! the provenance, and the range flag.
//!
//! The pipeline has no transmit path. It does not own a bus handle.

use canboat::ids::field::{cog_sog_rapid_update, water_depth, wind_data};
use canboat::schema::PacketType;
use canboat::{
    Database, DecodedPgn, FieldValue, Frame, FramePacketType, Reassembled, Reassembler, Units,
};

use crate::candump::CanFrame;
use crate::claims::{ClaimOutcome, ClaimTable, IdentityError};
use crate::clock::MonoNanos;
use crate::limits::{Limits, Quantity};
use crate::measurement::Measurement;
use crate::provenance::{IsoName, Origin, Provenance, QualityFlags, SourceId};

const PGN_ADDRESS_CLAIM: u32 = 60928;
const PGN_WATER_DEPTH: u32 = 128267;
const PGN_COG_SOG_RAPID: u32 = 129026;
const PGN_WIND_DATA: u32 = 130306;
/// Wind reference "Apparent" in PGN 130306 (canboat lookup value).
const WIND_REF_APPARENT: u64 = 2;

/// Why a frame produced no value.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum RejectReason {
    /// The source has no address claim yet (CORE-DP-15).
    UnclaimedSource,
    /// The skipper blocked the source (CORE-DP-03).
    BlockedSource(IsoName),
    /// The sensor sent "not available", "out of range" or "reserved".
    NoValue,
    /// A device sent "cannot claim" (source address 254, or 255). It lost its identity.
    CannotClaim,
    /// A second device claimed a held address. The address is contested.
    ClaimContested,
    /// The address is contested. The value is rejected until the contest ends.
    ContestedSource,
    /// The holder was alive when a second device claimed the address, and no
    /// evidence says which device owns it. The value is rejected (issue 99).
    AmbiguousSource,
}

/// A rejected value. A reject is a finding. Count it. Show it.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Rejection {
    /// PGN of the message.
    pub pgn: u32,
    /// Source address.
    pub address: u8,
    /// Reason.
    pub reason: RejectReason,
}

/// Output of the pipeline.
#[derive(Debug, Clone, PartialEq)]
pub enum Event {
    /// A decoded value with provenance.
    Value(Measurement),
    /// A device announced its identity.
    Claim(SourceId),
    /// A message that gave no value.
    Rejected(Rejection),
}

/// Counters. They let a caller see loss: nothing is dropped without a count.
#[derive(Debug, Default, Clone, PartialEq, Eq)]
pub struct Stats {
    /// Frames given to the pipeline.
    pub frames: u64,
    /// Fast-packet reassembly errors (frame dropped).
    pub reassembly_errors: u64,
    /// Messages with a PGN that canboat does not know. Proprietary PGNs are here.
    pub unknown_pgn: u64,
    /// Messages of a known PGN that canboat could not decode (for example a short payload).
    pub decode_errors: u64,
    /// Frames with fewer than 8 data bytes. A cut line can make one. A few PGNs are short on purpose.
    pub short_frames: u64,
    /// Messages decoded, and not used by this slice.
    pub unmapped: u64,
    /// Values rejected (see [`RejectReason`]).
    pub rejected: u64,
    /// Values flagged out of range.
    pub out_of_range: u64,
    /// Values rejected because their address is ambiguous. Also in `rejected`.
    pub ambiguous_rejected: u64,
}

/// The decode pipeline.
pub struct Pipeline {
    db: &'static Database,
    reassembler: Reassembler,
    claims: ClaimTable,
    limits: Limits,
    origin: Origin,
    stats: Stats,
}

impl Pipeline {
    /// A new pipeline. `origin` is set on every value that it makes.
    pub fn new(origin: Origin, limits: Limits) -> Self {
        Self {
            db: Database::embedded(Units::Si),
            reassembler: Reassembler::new(),
            claims: ClaimTable::new(limits.claim_contest_window_ns()),
            limits,
            origin,
            stats: Stats::default(),
        }
    }

    /// Block a device by its NAME (CORE-DP-03).
    pub fn block(&mut self, name: IsoName) {
        self.claims.block(name);
    }

    /// Counters.
    pub fn stats(&self) -> &Stats {
        &self.stats
    }

    /// The limits in use.
    pub fn limits(&self) -> &Limits {
        &self.limits
    }

    /// Process one frame. `mono` is the monotonic receive time (CORE-DP-18).
    pub fn ingest(&mut self, frame: &CanFrame, mono: MonoNanos) -> Vec<Event> {
        self.stats.frames += 1;
        if frame.data.len() < 8 {
            self.stats.short_frames += 1;
        }
        let h = frame.n2k_header();
        let raw = Frame::new(
            None,
            h.priority,
            h.pgn,
            h.source,
            h.destination,
            frame.data.iter().copied(),
        );
        let packet_type = self
            .db
            .first_pgn(raw.pgn)
            .or_else(|| self.db.fallback_pgn(raw.pgn))
            .map(|p| match p.packet_type {
                PacketType::Fast => FramePacketType::Fast,
                PacketType::Single => FramePacketType::Single,
                _ => FramePacketType::Other,
            })
            .unwrap_or(FramePacketType::Other);
        let message = match self.reassembler.push(raw, packet_type) {
            Reassembled::PassThrough(f) | Reassembled::Complete(f) => f,
            Reassembled::Partial => return Vec::new(),
            Reassembled::Error(_) => {
                self.stats.reassembly_errors += 1;
                return Vec::new();
            }
        };
        let decoded = match self.db.decode(&message) {
            Ok(d) => d,
            Err(canboat::DecodeError::UnknownPgn { .. }) => {
                self.stats.unknown_pgn += 1;
                return Vec::new();
            }
            Err(_) => {
                self.stats.decode_errors += 1;
                return Vec::new();
            }
        };
        self.handle(&decoded, frame.timestamp_us, mono)
    }

    fn handle(&mut self, d: &DecodedPgn, wall_us: u64, mono: MonoNanos) -> Vec<Event> {
        if d.pgn == PGN_ADDRESS_CLAIM {
            return self.handle_claim(d, mono);
        }
        let extracted = match d.pgn {
            PGN_WATER_DEPTH => Some((
                Quantity::DepthBelowTransducer,
                number(d, &water_depth::DEPTH),
            )),
            PGN_WIND_DATA => {
                let apparent = matches!(
                    d.field(wind_data::REFERENCE).map(|f| &f.value),
                    Some(FieldValue::Lookup {
                        value: WIND_REF_APPARENT,
                        ..
                    })
                );
                // Only the apparent wind has a kind in this slice.
                apparent.then(|| {
                    (
                        Quantity::ApparentWindSpeed,
                        number(d, &wind_data::WIND_SPEED),
                    )
                })
            }
            PGN_COG_SOG_RAPID => Some((
                Quantity::SpeedOverGround,
                number(d, &cog_sog_rapid_update::SOG),
            )),
            _ => None,
        };
        let Some((quantity, value)) = extracted else {
            self.stats.unmapped += 1;
            return Vec::new();
        };
        // The holder is alive: it sent a message. It is fresh for the maximum age of this quantity.
        // Do this before the identity check, so a blocked device counts as alive too.
        // Otherwise a blocked device could return under the NAME of a claimant.
        self.claims
            .note_value(d.src, mono, self.limits.get(quantity).max_age_ns);
        // CORE-DP-15 and CORE-DP-03: check identity before anything else.
        let source = match self.claims.identify(d.src, mono) {
            Ok(s) => s,
            Err(e) => {
                let reason = match e {
                    IdentityError::Unclaimed => RejectReason::UnclaimedSource,
                    IdentityError::Blocked(n) => RejectReason::BlockedSource(n),
                    IdentityError::Contested => RejectReason::ContestedSource,
                    IdentityError::Ambiguous => {
                        self.stats.ambiguous_rejected += 1;
                        RejectReason::AmbiguousSource
                    }
                };
                return vec![self.reject(d, reason)];
            }
        };
        let Some(value) = value else {
            return vec![self.reject(d, RejectReason::NoValue)];
        };
        let mut quality = QualityFlags::NONE;
        if !self.limits.get(quantity).is_plausible(value) {
            quality = quality.with(QualityFlags::OUT_OF_RANGE);
            self.stats.out_of_range += 1;
        }
        let provenance = Provenance {
            source,
            pgn: d.pgn,
            sensor_time: None,
            receive_wall_us: wall_us,
            receive_mono: mono,
            origin: self.origin,
            quality,
        };
        vec![Event::Value(Measurement::new(quantity, value, provenance))]
    }

    fn handle_claim(&mut self, d: &DecodedPgn, mono: MonoNanos) -> Vec<Event> {
        // Canonical NAME form: the raw 8 data bytes. Not `DecodedPgn::iso_name()`.
        // That function builds the NAME from fields and drops the reserved bit.
        let Some(name) = IsoName::from_claim_data(&d.data) else {
            return vec![self.reject(d, RejectReason::NoValue)];
        };
        // Addresses 254 (null) and 255 (global) cannot hold a device. A claim
        // from 254 is "cannot claim". The device has lost its address.
        if d.src >= 254 {
            self.claims.release(name);
            return vec![self.reject(d, RejectReason::CannotClaim)];
        }
        match self.claims.record_claim(d.src, name, mono) {
            ClaimOutcome::Held => vec![Event::Claim(SourceId {
                name,
                address: d.src,
            })],
            ClaimOutcome::Contested { .. } => vec![self.reject(d, RejectReason::ClaimContested)],
        }
    }

    fn reject(&mut self, d: &DecodedPgn, reason: RejectReason) -> Event {
        self.stats.rejected += 1;
        Event::Rejected(Rejection {
            pgn: d.pgn,
            address: d.src,
            reason,
        })
    }
}

/// A field as a finite number. `None` for a sentinel or another kind of value.
fn number(d: &DecodedPgn, id: &canboat::FieldId) -> Option<f64> {
    match d.field(*id).map(|f| &f.value) {
        Some(FieldValue::Number(v)) | Some(FieldValue::Float(v)) => Some(*v),
        _ => None,
    }
}
