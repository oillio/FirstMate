//! Clocks for age calculation (CORE-DP-18).
//!
//! The age of a value comes from a monotonic clock. A change of the system
//! time must not make a stale value look fresh. A log time stamp is a wall
//! clock time, so replay derives a monotonic time from it and never lets it
//! go back.
//!
//! The live clock (from the operating system, `CLOCK_MONOTONIC`) is not in
//! this slice. [STACK] It comes with the live SocketCAN input.

/// Monotonic time in nanoseconds. Only differences have a meaning.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub struct MonoNanos(pub u64);

impl MonoNanos {
    /// Time that passed from `earlier` to `self`. Zero if `earlier` is later.
    pub fn since(self, earlier: MonoNanos) -> u64 {
        self.0.saturating_sub(earlier.0)
    }
}

/// Makes monotonic time from the wall clock time stamps of a replayed log.
///
/// A time stamp that goes back does not move the clock back. The clock
/// keeps its last value, and the reader counts the step in
/// [`ReplayClock::backward_steps`].
#[derive(Debug, Default)]
pub struct ReplayClock {
    base_us: Option<u64>,
    last: u64,
    backward: u64,
}

impl ReplayClock {
    /// A new clock. Its zero is the first time stamp that it sees.
    pub fn new() -> Self {
        Self::default()
    }

    /// Give the wall clock time of the next frame, in microseconds. Get the monotonic time.
    pub fn observe(&mut self, wall_us: u64) -> MonoNanos {
        let base = *self.base_us.get_or_insert(wall_us);
        if wall_us < base {
            self.backward += 1;
            return MonoNanos(self.last);
        }
        let ns = (wall_us - base).saturating_mul(1_000);
        if ns < self.last {
            self.backward += 1;
        } else {
            self.last = ns;
        }
        MonoNanos(self.last)
    }

    /// How many time stamps went back.
    pub fn backward_steps(&self) -> u64 {
        self.backward
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn follows_the_time_stamps() {
        let mut c = ReplayClock::new();
        assert_eq!(c.observe(5_000_000), MonoNanos(0));
        assert_eq!(c.observe(5_000_250), MonoNanos(250_000));
    }

    #[test]
    fn never_goes_back() {
        let mut c = ReplayClock::new();
        c.observe(10_000_000_000);
        let t1 = c.observe(10_002_000_000);
        // The wall clock jumps back by one hour.
        let t2 = c.observe(10_002_000_000 - 3_600_000_000);
        let t3 = c.observe(10_001_000_000);
        assert_eq!(t1, t2);
        assert_eq!(t1, t3);
        assert_eq!(c.backward_steps(), 2);
        assert!(c.observe(10_003_000_000) > t1);
    }
}
