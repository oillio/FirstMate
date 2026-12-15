//! Plausibility ranges and maximum ages (CORE-DP-09, CORE-DP-10).
//!
//! **Every number in this file is a placeholder. Each one is `[VERIFY]`.**
//! None is a decision. None is an alarm threshold. The skipper sets the real
//! values (OQ-CORE-4). There is no `Default` on purpose: a caller must name
//! its limits, and the placeholder set has an unmistakable name.

/// A value kind that this slice decodes. SI units.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Quantity {
    /// Water depth below the transducer, metres (PGN 128267).
    DepthBelowTransducer,
    /// Apparent wind speed, metres per second (PGN 130306, reference "Apparent").
    ApparentWindSpeed,
    /// Speed over ground, metres per second (PGN 129026).
    SpeedOverGround,
}

impl Quantity {
    /// All kinds, in a fixed order.
    pub const ALL: [Quantity; 3] = [
        Quantity::DepthBelowTransducer,
        Quantity::ApparentWindSpeed,
        Quantity::SpeedOverGround,
    ];

    /// Name for logs and output.
    pub fn name(self) -> &'static str {
        match self {
            Quantity::DepthBelowTransducer => "depth_below_transducer_m",
            Quantity::ApparentWindSpeed => "apparent_wind_speed_mps",
            Quantity::SpeedOverGround => "speed_over_ground_mps",
        }
    }
}

/// Limits for one kind of value.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct QuantityLimits {
    /// Smallest plausible value, inclusive.
    pub min: f64,
    /// Largest plausible value, inclusive.
    pub max: f64,
    /// Maximum age in nanoseconds. A value that is older is stale.
    pub max_age_ns: u64,
}

impl QuantityLimits {
    /// True if `v` is a finite number inside the range. NaN and infinity are not plausible.
    pub fn is_plausible(&self, v: f64) -> bool {
        v.is_finite() && v >= self.min && v <= self.max
    }
}

/// Limits for every kind of value. Build it with [`Limits::new`].
#[derive(Debug, Clone, PartialEq)]
pub struct Limits {
    depth: QuantityLimits,
    wind: QuantityLimits,
    sog: QuantityLimits,
    claim_contest_window_ns: u64,
}

impl Limits {
    /// Make a set of limits from explicit values.
    pub fn new(
        depth: QuantityLimits,
        wind: QuantityLimits,
        sog: QuantityLimits,
        claim_contest_window_ns: u64,
    ) -> Self {
        Self {
            depth,
            wind,
            sog,
            claim_contest_window_ns,
        }
    }

    /// Time that a contested address stays rejected, in nanoseconds.
    /// The device that wins a contest claims again at once. A passive listener waits this long.
    pub fn claim_contest_window_ns(&self) -> u64 {
        self.claim_contest_window_ns
    }

    /// Limits for one kind.
    pub fn get(&self, q: Quantity) -> &QuantityLimits {
        match q {
            Quantity::DepthBelowTransducer => &self.depth,
            Quantity::ApparentWindSpeed => &self.wind,
            Quantity::SpeedOverGround => &self.sog,
        }
    }

    /// Placeholder limits so that the pipeline and the tests can run.
    ///
    /// `[VERIFY]` Every value below is a guess. The skipper has not set it.
    /// Do not use this set on a boat. Do not copy it into a requirement.
    pub fn placeholder_unverified() -> Self {
        const SECOND: u64 = 1_000_000_000;
        Self {
            // [VERIFY] range 0 to 300 m, max age 5 s
            depth: QuantityLimits {
                min: 0.0,
                max: 300.0,
                max_age_ns: 5 * SECOND,
            },
            // [VERIFY] range 0 to 100 m/s, max age 5 s
            wind: QuantityLimits {
                min: 0.0,
                max: 100.0,
                max_age_ns: 5 * SECOND,
            },
            // [VERIFY] range 0 to 40 m/s, max age 5 s
            sog: QuantityLimits {
                min: 0.0,
                max: 40.0,
                max_age_ns: 5 * SECOND,
            },
            // [VERIFY] contest window 1 s. ISO 11783-5 gives a shorter time [VERIFY].
            claim_contest_window_ns: SECOND,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn range_is_inclusive_and_rejects_non_finite() {
        let l = Limits::placeholder_unverified();
        let d = l.get(Quantity::DepthBelowTransducer);
        assert!(d.is_plausible(0.0));
        assert!(d.is_plausible(d.max));
        assert!(!d.is_plausible(d.max + 0.001));
        assert!(!d.is_plausible(-0.001));
        assert!(!d.is_plausible(f64::NAN));
        assert!(!d.is_plausible(f64::INFINITY));
    }

    #[test]
    fn names_are_unique() {
        let mut names: Vec<_> = Quantity::ALL.iter().map(|q| q.name()).collect();
        names.sort();
        names.dedup();
        assert_eq!(names.len(), Quantity::ALL.len());
    }
}
