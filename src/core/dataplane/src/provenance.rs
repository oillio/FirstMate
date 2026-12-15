//! Provenance of a value (CORE-DP-02).
//!
//! Each value carries: the source device identity, the sensor time (when
//! the sensor sends it), the receive time, the replay flag, and quality flags.

use crate::clock::MonoNanos;

/// The 64-bit ISO NAME that a device announces in its address claim (PGN 60928).
/// It identifies a device. A bus address does not (CORE-DP-03).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct IsoName(pub u64);

/// The source of a value: the announced identity and the address it used.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SourceId {
    /// Announced identity.
    pub name: IsoName,
    /// Bus address at the time of receipt. For information only.
    pub address: u8,
}

/// Where the frame came from.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Origin {
    /// A live bus.
    Live,
    /// A recording. Every value from a recording has this flag (CORE-REC-03).
    Replay,
}

/// Time that the sensor put in its message. Unit: microseconds.
/// Not used in this slice: the PGNs that it decodes carry no sensor time.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SensorTime {
    /// Microseconds since the Unix epoch, UTC.
    pub unix_us: u64,
}

/// Quality flags. A set of independent bits.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct QualityFlags(u8);

impl QualityFlags {
    /// No flag set.
    pub const NONE: Self = Self(0);
    /// The value is outside its plausibility range (CORE-DP-09).
    pub const OUT_OF_RANGE: Self = Self(1);
    /// Sensor time and receive time differ by more than the limit (CORE-DP-18).
    pub const TIME_SKEW: Self = Self(2);

    /// True if every flag in `other` is set.
    pub fn contains(self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }

    /// The union of two sets.
    pub fn with(self, other: Self) -> Self {
        Self(self.0 | other.0)
    }

    /// True if no flag is set.
    pub fn is_empty(self) -> bool {
        self.0 == 0
    }
}

/// All provenance of one value.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Provenance {
    /// Source device identity.
    pub source: SourceId,
    /// PGN that carried the value.
    pub pgn: u32,
    /// Sensor time, if the sensor sent it.
    pub sensor_time: Option<SensorTime>,
    /// Receive time, wall clock, microseconds since the Unix epoch. For logs.
    pub receive_wall_us: u64,
    /// Receive time, monotonic. Used for the age (CORE-DP-18).
    pub receive_mono: MonoNanos,
    /// Live or replay.
    pub origin: Origin,
    /// Quality flags set at decode time.
    pub quality: QualityFlags,
}

/// True if sensor time and receive time differ by more than `limit_us`.
/// The limit is `[VERIFY]` (CORE-DP-18). This slice sets no value for it.
pub fn time_skew_exceeds(sensor: SensorTime, receive_wall_us: u64, limit_us: u64) -> bool {
    sensor.unix_us.abs_diff(receive_wall_us) > limit_us
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn flags_combine() {
        let f = QualityFlags::NONE.with(QualityFlags::OUT_OF_RANGE);
        assert!(f.contains(QualityFlags::OUT_OF_RANGE));
        assert!(!f.contains(QualityFlags::TIME_SKEW));
        assert!(QualityFlags::NONE.is_empty());
        assert!(!f.is_empty());
    }

    #[test]
    fn skew_is_symmetric() {
        let s = SensorTime { unix_us: 1_000_000 };
        assert!(!time_skew_exceeds(s, 1_000_500, 500));
        assert!(time_skew_exceeds(s, 1_000_501, 500));
        assert!(time_skew_exceeds(s, 999_499, 500));
    }
}
