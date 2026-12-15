//! Source identity by address claim (CORE-DP-03, CORE-DP-15).
//!
//! A device announces its ISO NAME in PGN 60928. This table maps a bus
//! address to the NAME that claimed it. A value from an address with no
//! claim is rejected. The skipper can block a NAME.
//!
//! **Contest rule.** CORE only listens. It cannot know if the holder of an
//! address is still on the bus: a device can be off at its breaker. So when a
//! second NAME claims a held address, the address is *contested*. Values from
//! it are rejected during the contest window. If the holder claims again
//! inside the window, the holder keeps the address (a real contest: the
//! device that wins sends its claim again). If not, the new claimant takes the
//! address. The window is a `[VERIFY]` limit (see `limits.rs`).

use std::collections::{HashMap, HashSet};

use crate::clock::MonoNanos;
use crate::provenance::{IsoName, SourceId};

/// Why an address has no usable identity.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IdentityError {
    /// No address claim seen from this address yet (CORE-DP-15).
    Unclaimed,
    /// The skipper blocked this device (CORE-DP-03).
    Blocked(IsoName),
    /// Two devices claim this address. The contest has not ended.
    Contested,
}

/// Result of a claim.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ClaimOutcome {
    /// The device holds the address.
    Held,
    /// Another NAME holds the address. The address is contested until the window ends.
    Contested {
        /// NAME that held the address before this claim.
        holder: IsoName,
    },
}

#[derive(Debug, Clone, Copy)]
enum Slot {
    Held(IsoName),
    Contested {
        holder: IsoName,
        claimant: IsoName,
        since: MonoNanos,
    },
}

/// Address to identity table.
#[derive(Debug)]
pub struct ClaimTable {
    by_address: HashMap<u8, Slot>,
    blocked: HashSet<IsoName>,
    contest_window_ns: u64,
}

impl ClaimTable {
    /// An empty table. `contest_window_ns` is the contest window `[VERIFY]`.
    pub fn new(contest_window_ns: u64) -> Self {
        Self {
            by_address: HashMap::new(),
            blocked: HashSet::new(),
            contest_window_ns,
        }
    }

    /// Record an address claim at monotonic time `now`.
    pub fn record_claim(&mut self, address: u8, name: IsoName, now: MonoNanos) -> ClaimOutcome {
        self.end_expired_contest(address, now);
        match self.by_address.get(&address).copied() {
            None => {
                self.take(address, name);
                ClaimOutcome::Held
            }
            Some(Slot::Held(h)) if h == name => ClaimOutcome::Held,
            Some(Slot::Held(holder)) => {
                self.by_address.insert(
                    address,
                    Slot::Contested {
                        holder,
                        claimant: name,
                        since: now,
                    },
                );
                ClaimOutcome::Contested { holder }
            }
            Some(Slot::Contested { holder, .. }) if holder == name => {
                // The holder claimed again inside the contest. The holder keeps the address.
                self.by_address.insert(address, Slot::Held(holder));
                ClaimOutcome::Held
            }
            Some(Slot::Contested {
                holder,
                claimant,
                since,
            }) => {
                // The claimant repeats its claim: the window does not restart.
                // A third NAME starts a new contest against the same holder.
                let since = if claimant == name { since } else { now };
                self.by_address.insert(
                    address,
                    Slot::Contested {
                        holder,
                        claimant: name,
                        since,
                    },
                );
                ClaimOutcome::Contested { holder }
            }
        }
    }

    /// Remove every address of `name`. Use it for "cannot claim" (source address 254).
    pub fn release(&mut self, name: IsoName) {
        let addresses: Vec<u8> = self.by_address.keys().copied().collect();
        let mut promote = Vec::new();
        for a in addresses {
            match self.by_address.get(&a).copied() {
                Some(Slot::Held(n)) if n == name => {
                    self.by_address.remove(&a);
                }
                Some(Slot::Contested {
                    holder, claimant, ..
                }) if holder == name => {
                    // The holder gave up. The claimant takes the address, and no other.
                    self.by_address.remove(&a);
                    promote.push((a, claimant));
                }
                Some(Slot::Contested {
                    holder, claimant, ..
                }) if claimant == name => {
                    self.by_address.insert(a, Slot::Held(holder));
                }
                _ => {}
            }
        }
        for (a, claimant) in promote {
            self.take(a, claimant);
        }
    }

    /// Block a device by its NAME.
    pub fn block(&mut self, name: IsoName) {
        self.blocked.insert(name);
    }

    /// Find the identity of the source at `address`, at monotonic time `now`.
    /// This ends a contest whose window has passed.
    pub fn identify(&mut self, address: u8, now: MonoNanos) -> Result<SourceId, IdentityError> {
        self.end_expired_contest(address, now);
        match self.by_address.get(&address).copied() {
            None => Err(IdentityError::Unclaimed),
            Some(Slot::Contested { .. }) => Err(IdentityError::Contested),
            Some(Slot::Held(name)) => {
                if self.blocked.contains(&name) {
                    Err(IdentityError::Blocked(name))
                } else {
                    Ok(SourceId { name, address })
                }
            }
        }
    }

    /// If the contest at `address` is older than the window, the claimant takes the address.
    /// The holder did not claim again. Every use of the table starts with this.
    fn end_expired_contest(&mut self, address: u8, now: MonoNanos) {
        if let Some(Slot::Contested {
            claimant, since, ..
        }) = self.by_address.get(&address).copied()
            && now.since(since) >= self.contest_window_ns
        {
            self.take(address, claimant);
        }
    }

    /// `name` holds `address`. It holds no other address.
    fn take(&mut self, address: u8, name: IsoName) {
        self.release(name);
        self.by_address.insert(address, Slot::Held(name));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const W: u64 = 1_000;
    fn t(ns: u64) -> MonoNanos {
        MonoNanos(ns)
    }
    fn table() -> ClaimTable {
        ClaimTable::new(W)
    }

    #[test]
    fn unclaimed_address_is_rejected() {
        let mut t_ = table();
        assert_eq!(t_.identify(7, t(0)), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn claim_gives_identity() {
        let mut c = table();
        c.record_claim(7, IsoName(42), t(0));
        assert_eq!(
            c.identify(7, t(1)),
            Ok(SourceId {
                name: IsoName(42),
                address: 7
            })
        );
    }

    #[test]
    fn device_that_moves_address_loses_the_old_one() {
        let mut c = table();
        c.record_claim(7, IsoName(42), t(0));
        c.record_claim(9, IsoName(42), t(1));
        assert_eq!(c.identify(7, t(2)), Err(IdentityError::Unclaimed));
        assert!(c.identify(9, t(2)).is_ok());
    }

    #[test]
    fn a_second_name_makes_the_address_contested() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        assert_eq!(
            c.record_claim(7, IsoName(999), t(10)),
            ClaimOutcome::Contested { holder: IsoName(1) }
        );
        assert_eq!(c.identify(7, t(11)), Err(IdentityError::Contested));
    }

    #[test]
    fn holder_that_claims_again_in_the_window_keeps_the_address_n1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(9, IsoName(999), t(5)); // the claimant has another address
        c.record_claim(7, IsoName(999), t(10));
        assert_eq!(c.record_claim(7, IsoName(1), t(20)), ClaimOutcome::Held);
        assert_eq!(c.identify(7, t(30)).unwrap().name, IsoName(1));
        // And it stays so after the window.
        assert_eq!(c.identify(7, t(10 + W + 1)).unwrap().name, IsoName(1));
    }

    #[test]
    fn claimant_takes_the_address_when_the_holder_is_silent_n1() {
        // Device A is switched off. Device B takes its address. Nobody contests.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        assert_eq!(c.identify(7, t(10 + W - 1)), Err(IdentityError::Contested));
        assert_eq!(c.identify(7, t(10 + W)).unwrap().name, IsoName(999));
    }

    #[test]
    fn repeated_claim_of_the_claimant_does_not_restart_the_window() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        c.record_claim(7, IsoName(999), t(10 + W - 1));
        assert_eq!(c.identify(7, t(10 + W)).unwrap().name, IsoName(999));
    }

    #[test]
    fn the_winner_loses_no_other_address_until_it_wins() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(9, IsoName(999), t(1));
        c.record_claim(7, IsoName(999), t(2));
        assert!(c.identify(9, t(3)).is_ok());
        // After the claimant wins, it holds one address only.
        assert!(c.identify(7, t(2 + W)).is_ok());
        assert_eq!(c.identify(9, t(2 + W + 1)), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn release_removes_the_identity() {
        let mut c = table();
        c.record_claim(7, IsoName(5), t(0));
        c.release(IsoName(5));
        assert_eq!(c.identify(7, t(1)), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn blocked_device_is_rejected() {
        let mut c = table();
        c.record_claim(7, IsoName(42), t(0));
        c.block(IsoName(42));
        assert_eq!(
            c.identify(7, t(1)),
            Err(IdentityError::Blocked(IsoName(42)))
        );
    }

    #[test]
    fn blocked_claimant_stays_blocked_after_it_takes_the_address_n1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(1));
        c.block(IsoName(999));
        assert_eq!(
            c.identify(7, t(1 + W)),
            Err(IdentityError::Blocked(IsoName(999)))
        );
    }

    #[test]
    fn an_expired_contest_ends_at_the_next_claim_r1() {
        let mut c = table();
        c.record_claim(7, IsoName(999), t(0));
        c.record_claim(7, IsoName(1), t(10)); // 999 is off
        // No value from 7. 999 is on again after the window.
        let o = c.record_claim(7, IsoName(999), t(10 + W + 1));
        assert_eq!(o, ClaimOutcome::Contested { holder: IsoName(1) });
        assert_eq!(c.identify(7, t(10 + W + 2)), Err(IdentityError::Contested));
    }

    #[test]
    fn claimant_holds_one_address_when_the_holder_gives_up_r2() {
        let mut c = table();
        c.record_claim(9, IsoName(5), t(0));
        c.record_claim(7, IsoName(1), t(1));
        c.record_claim(7, IsoName(5), t(2)); // contest
        c.release(IsoName(1)); // the holder gives up
        assert_eq!(c.identify(7, t(3)).unwrap().name, IsoName(5));
        assert_eq!(c.identify(9, t(3)), Err(IdentityError::Unclaimed));
    }
}
