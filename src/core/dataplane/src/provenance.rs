//! Provenance of a value (CORE-DP-02).
//!
//! Each value carries: the source device identity, the sensor time (when
//! the sensor sends it), the receive time, the replay flag, and quality flags.

use crate::clock::MonoNanos;

/// The 64-bit ISO NAME that a device announces in its address claim (PGN 60928).
/// It identifies a device. A bus address does not (CORE-DP-03).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct IsoName(pub u64);

/// Why a NAME text is not valid.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum NameParseError {
    /// The text does not have exactly 16 hex digits (after an optional `0x`).
    BadLength,
    /// The text has a character that is not a hex digit.
    BadDigit,
}

impl IsoName {
    /// The canonical NAME form (CORE-DP-03). It is the 64-bit value of the 8
    /// data bytes of the address claim (PGN 60928), little-endian, as on the
    /// bus. All 64 bits count, the reserved bit too. Returns `None` if the
    /// data is not exactly 8 bytes.
    ///
    /// Do not build a NAME from decoded fields. That drops the reserved bit.
    pub fn from_claim_data(data: &[u8]) -> Option<Self> {
        let bytes: [u8; 8] = data.try_into().ok()?;
        Some(Self(u64::from_le_bytes(bytes)))
    }

    /// Parse a NAME that a person enters. The text is 16 hex digits, most
    /// significant digit first (for example `0807060504030201`). An optional
    /// `0x` prefix and any letter case are allowed. Anything else is an
    /// error. This function does not guess the byte order.
    pub fn parse_hex(text: &str) -> Result<Self, NameParseError> {
        let t = text.trim();
        let digits = t
            .strip_prefix("0x")
            .or_else(|| t.strip_prefix("0X"))
            .unwrap_or(t);
        if digits.len() != 16 {
            return Err(NameParseError::BadLength);
        }
        if !digits.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(NameParseError::BadDigit);
        }
        u64::from_str_radix(digits, 16)
            .map(Self)
            .map_err(|_| NameParseError::BadDigit)
    }
}

impl std::fmt::Display for IsoName {
    /// The canonical text form: 16 lower-case hex digits.
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{:016x}", self.0)
    }
}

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

    #[test]
    fn name_from_claim_data_keeps_all_bits() {
        // Byte 7 is 0x08, byte 6 is 0x07 (bit 0, the reserved bit, is set).
        let n = IsoName::from_claim_data(&[1, 2, 3, 4, 5, 6, 7, 8]).unwrap();
        assert_eq!(n, IsoName(0x0807_0605_0403_0201));
        assert_eq!(IsoName::from_claim_data(&[1, 2, 3]), None);
        assert_eq!(IsoName::from_claim_data(&[0; 9]), None);
    }

    #[test]
    fn name_text_round_trips() {
        let n = IsoName(0x0807_0605_0403_0201);
        assert_eq!(n.to_string(), "0807060504030201");
        for t in [
            "0807060504030201",
            "0x0807060504030201",
            "0X0807060504030201",
        ] {
            assert_eq!(IsoName::parse_hex(t), Ok(n));
        }
        assert_eq!(
            IsoName::parse_hex(" c0788c00E7E04364 "),
            Ok(IsoName(0xC078_8C00_E7E0_4364))
        );
    }

    #[test]
    fn name_text_errors() {
        assert_eq!(IsoName::parse_hex(""), Err(NameParseError::BadLength));
        assert_eq!(
            IsoName::parse_hex("807060504030201"),
            Err(NameParseError::BadLength)
        );
        assert_eq!(
            IsoName::parse_hex("08070605040302010"),
            Err(NameParseError::BadLength)
        );
        assert_eq!(
            IsoName::parse_hex("080706050403020g"),
            Err(NameParseError::BadDigit)
        );
        assert_eq!(
            IsoName::parse_hex("+807060504030201"),
            Err(NameParseError::BadDigit)
        );
    }
}
