//! A decoded value with its provenance, and the rule for use.
//!
//! The field of the value is private. A consumer gets a number only through
//! [`Measurement::usable`], which fails for a stale or implausible value
//! (CORE-DP-09, CORE-DP-10). A display that must show such a value uses
//! [`Measurement::value_for_display`]. It gets the flags with the number.

use crate::clock::MonoNanos;
use crate::limits::{Limits, Quantity};
use crate::provenance::{Provenance, QualityFlags};

/// Why a value is not usable as valid.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Unusable {
    /// The value is older than its maximum age.
    pub stale: bool,
    /// The value is outside its plausibility range.
    pub out_of_range: bool,
    /// Age in nanoseconds when the check was made.
    pub age_ns: u64,
}

/// A value with its kind and provenance.
#[derive(Debug, Clone, PartialEq)]
pub struct Measurement {
    quantity: Quantity,
    value: f64,
    provenance: Provenance,
}

impl Measurement {
    /// Make a measurement. The decode step checks the range and sets
    /// [`QualityFlags::OUT_OF_RANGE`] in `provenance`.
    pub(crate) fn new(quantity: Quantity, value: f64, provenance: Provenance) -> Self {
        Self {
            quantity,
            value,
            provenance,
        }
    }

    /// Kind of the value.
    pub fn quantity(&self) -> Quantity {
        self.quantity
    }

    /// Provenance of the value.
    pub fn provenance(&self) -> &Provenance {
        &self.provenance
    }

    /// Age at time `now`.
    pub fn age_ns(&self, now: MonoNanos) -> u64 {
        now.since(self.provenance.receive_mono)
    }

    /// The number, for a display that also shows the flags and the age.
    /// Do not use it for a decision. Use [`Measurement::usable`].
    pub fn value_for_display(
        &self,
        now: MonoNanos,
        limits: &Limits,
    ) -> (f64, Result<(), Unusable>) {
        (self.value, self.check(now, limits))
    }

    /// The number, only if it is fresh and plausible.
    pub fn usable(&self, now: MonoNanos, limits: &Limits) -> Result<f64, Unusable> {
        self.check(now, limits).map(|()| self.value)
    }

    fn check(&self, now: MonoNanos, limits: &Limits) -> Result<(), Unusable> {
        let lim = limits.get(self.quantity);
        let age_ns = self.age_ns(now);
        let stale = age_ns > lim.max_age_ns;
        // Check the range again here. Do not trust only the flag from decode time.
        let out_of_range = !lim.is_plausible(self.value)
            || self.provenance.quality.contains(QualityFlags::OUT_OF_RANGE);
        if stale || out_of_range {
            Err(Unusable {
                stale,
                out_of_range,
                age_ns,
            })
        } else {
            Ok(())
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::provenance::{IsoName, Origin, SourceId};

    fn m(value: f64, flags: QualityFlags) -> Measurement {
        Measurement::new(
            Quantity::DepthBelowTransducer,
            value,
            Provenance {
                source: SourceId {
                    name: IsoName(1),
                    address: 1,
                },
                pgn: 128267,
                sensor_time: None,
                receive_wall_us: 0,
                receive_mono: MonoNanos(1_000_000_000),
                origin: Origin::Live,
                quality: flags,
            },
        )
    }

    #[test]
    fn fresh_plausible_value_is_usable() {
        let l = Limits::placeholder_unverified();
        assert_eq!(
            m(12.0, QualityFlags::NONE).usable(MonoNanos(2_000_000_000), &l),
            Ok(12.0)
        );
    }

    #[test]
    fn age_at_the_limit_is_fresh_and_past_it_is_stale() {
        let l = Limits::placeholder_unverified();
        let max = l.get(Quantity::DepthBelowTransducer).max_age_ns;
        let v = m(12.0, QualityFlags::NONE);
        assert!(v.usable(MonoNanos(1_000_000_000 + max), &l).is_ok());
        let e = v
            .usable(MonoNanos(1_000_000_000 + max + 1), &l)
            .unwrap_err();
        assert!(e.stale && !e.out_of_range);
    }

    #[test]
    fn out_of_range_value_is_not_usable() {
        let l = Limits::placeholder_unverified();
        let e = m(504.0, QualityFlags::NONE)
            .usable(MonoNanos(1_000_000_001), &l)
            .unwrap_err();
        assert!(e.out_of_range && !e.stale);
    }

    #[test]
    fn range_flag_alone_makes_a_value_unusable() {
        let l = Limits::placeholder_unverified();
        assert!(
            m(12.0, QualityFlags::OUT_OF_RANGE)
                .usable(MonoNanos(1_000_000_001), &l)
                .is_err()
        );
    }

    #[test]
    fn display_gets_the_number_and_the_reason() {
        let l = Limits::placeholder_unverified();
        let (v, r) = m(504.0, QualityFlags::NONE).value_for_display(MonoNanos(1_000_000_001), &l);
        assert_eq!(v, 504.0);
        assert!(r.is_err());
    }

    #[test]
    fn a_clock_that_reads_earlier_gives_age_zero() {
        // DP-18: a clock step must not give a negative age or a wrapped age.
        let v = m(12.0, QualityFlags::NONE);
        assert_eq!(v.age_ns(MonoNanos(0)), 0);
    }
}
