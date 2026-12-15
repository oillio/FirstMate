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
    /// Latitude, degrees, north positive (PGN 129025).
    ///
    /// Pairing rule: use a latitude and a longitude together only when they have the
    /// same source, the same PGN and the same `receive_mono`. Never pair values of two
    /// frames or two sources. The pipeline gives both values of a frame, or neither.
    Latitude,
    /// Longitude, degrees, east positive. West is negative (PGN 129025).
    /// The pairing rule of [`Quantity::Latitude`] applies.
    Longitude,
    /// Vessel heading, degrees, reference true (PGN 127250).
    HeadingTrue,
    /// Vessel heading, degrees, reference magnetic (PGN 127250). Not corrected for deviation or variation.
    HeadingMagnetic,
}

impl Quantity {
    /// All kinds, in a fixed order.
    pub const ALL: [Quantity; 7] = [
        Quantity::DepthBelowTransducer,
        Quantity::ApparentWindSpeed,
        Quantity::SpeedOverGround,
        Quantity::Latitude,
        Quantity::Longitude,
        Quantity::HeadingTrue,
        Quantity::HeadingMagnetic,
    ];

    /// Position of the kind in [`Quantity::ALL`].
    fn index(self) -> usize {
        match self {
            Quantity::DepthBelowTransducer => 0,
            Quantity::ApparentWindSpeed => 1,
            Quantity::SpeedOverGround => 2,
            Quantity::Latitude => 3,
            Quantity::Longitude => 4,
            Quantity::HeadingTrue => 5,
            Quantity::HeadingMagnetic => 6,
        }
    }

    /// Name for logs and output.
    pub fn name(self) -> &'static str {
        match self {
            Quantity::DepthBelowTransducer => "depth_below_transducer_m",
            Quantity::ApparentWindSpeed => "apparent_wind_speed_mps",
            Quantity::SpeedOverGround => "speed_over_ground_mps",
            Quantity::Latitude => "latitude_deg",
            Quantity::Longitude => "longitude_deg",
            Quantity::HeadingTrue => "heading_true_deg",
            Quantity::HeadingMagnetic => "heading_magnetic_deg",
        }
    }
}

/// Limits for one kind of value.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct QuantityLimits {
    /// Smallest plausible value, inclusive.
    pub min: f64,
    /// Largest plausible value.
    pub max: f64,
    /// True if `max` itself is plausible. False for a circular angle: 360 degrees is 0 degrees.
    pub max_inclusive: bool,
    /// Maximum age in nanoseconds. A value that is older is stale.
    pub max_age_ns: u64,
}

impl QuantityLimits {
    /// True if `v` is a finite number inside the range. NaN and infinity are not plausible.
    pub fn is_plausible(&self, v: f64) -> bool {
        v.is_finite() && v >= self.min && (v < self.max || (self.max_inclusive && v == self.max))
    }
}

/// Limits for every kind of value. Build it with [`Limits::new`].
#[derive(Debug, Clone, PartialEq)]
pub struct Limits {
    by_quantity: [QuantityLimits; Quantity::ALL.len()],
    claim_contest_window_ns: u64,
}

impl Limits {
    /// Make a set of limits from explicit values. `by_quantity` follows the order of [`Quantity::ALL`].
    pub fn new(
        by_quantity: [QuantityLimits; Quantity::ALL.len()],
        claim_contest_window_ns: u64,
    ) -> Self {
        Self {
            by_quantity,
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
        // The array has one entry for each kind, so `index` is always in range.
        #[allow(clippy::indexing_slicing)]
        &self.by_quantity[q.index()]
    }

    /// Placeholder limits so that the pipeline and the tests can run.
    ///
    /// `[VERIFY]` The maximum ages and the speed and depth ranges are guesses.
    /// The skipper has not set them. Do not use this set on a boat.
    /// Do not copy it into a requirement.
    pub fn placeholder_unverified() -> Self {
        const SECOND: u64 = 1_000_000_000;
        let q = |min, max, max_inclusive| QuantityLimits {
            min,
            max,
            max_inclusive,
            max_age_ns: 5 * SECOND,
        };
        Self {
            by_quantity: [
                // [VERIFY] range 0 to 300 m, max age 5 s
                q(0.0, 300.0, true),
                // [VERIFY] range 0 to 100 m/s, max age 5 s
                q(0.0, 100.0, true),
                // [VERIFY] range 0 to 40 m/s, max age 5 s
                q(0.0, 40.0, true),
                // Range is the physical limit of latitude. Max age 5 s is [VERIFY] (OQ-CORE-4).
                q(-90.0, 90.0, true),
                // Range is the physical limit of longitude. Max age 5 s is [VERIFY] (OQ-CORE-4).
                q(-180.0, 180.0, true),
                // Range is a full circle, 360 excluded. Max age 5 s is [VERIFY] (OQ-CORE-4).
                q(0.0, 360.0, false),
                q(0.0, 360.0, false),
            ],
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
    fn heading_range_excludes_360_and_position_range_includes_its_ends() {
        let l = Limits::placeholder_unverified();
        let h = l.get(Quantity::HeadingTrue);
        assert!(h.is_plausible(0.0));
        assert!(h.is_plausible(359.99));
        assert!(!h.is_plausible(360.0));
        assert!(!h.is_plausible(-0.01));
        let lat = l.get(Quantity::Latitude);
        assert!(lat.is_plausible(90.0) && lat.is_plausible(-90.0));
        assert!(!lat.is_plausible(90.0001));
        let lon = l.get(Quantity::Longitude);
        assert!(lon.is_plausible(-180.0) && lon.is_plausible(180.0));
        assert!(!lon.is_plausible(-180.0001));
    }

    #[test]
    fn names_are_unique() {
        let mut names: Vec<_> = Quantity::ALL.iter().map(|q| q.name()).collect();
        names.sort();
        names.dedup();
        assert_eq!(names.len(), Quantity::ALL.len());
    }
}
