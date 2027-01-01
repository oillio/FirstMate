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
//!
//! **Ambiguous rule (issue 99, assumption E1).** The pipeline tells the table
//! when a value arrives from the holder (`note_value`). A value is fresh for
//! its maximum age. When a second NAME claims, the table checks the holder:
//!
//! - Holder silent (no fresh value at the claim): after the window, the
//!   claimant takes the address.
//! - Holder alive (a fresh value at the claim): after the window, with no new
//!   claim of the holder, the address becomes *ambiguous*. Two devices may
//!   send at it. Every value from it is rejected.
//!
//! No timer ends an ambiguous address. Only evidence ends it:
//!
//! - The holder sends "cannot claim", or claims another address: the
//!   claimant takes the address.
//! - The claimant sends "cannot claim", or claims another address: the holder
//!   keeps the address.
//! - The holder claims the address again: the holder keeps it.
//!
//! A third NAME that claims an ambiguous address changes nothing. The table
//! gives no arbitration by NAME priority. CORE only listens.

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
    /// Two devices may send at this address. The holder was alive when the
    /// second device claimed, and it did not claim again. Only evidence ends this.
    Ambiguous,
}

/// Result of a claim.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ClaimOutcome {
    /// The device holds the address.
    Held,
    /// Another NAME holds the address. The address is contested until the window ends,
    /// or ambiguous until there is evidence.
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
        /// The holder had a fresh value when the claimant claimed.
        holder_alive: bool,
    },
    /// The holder was alive and did not claim again. Two devices may send.
    Ambiguous {
        holder: IsoName,
        claimant: IsoName,
    },
}

/// Address to identity table.
#[derive(Debug)]
pub struct ClaimTable {
    by_address: HashMap<u8, Slot>,
    /// Per address: the time until which the last value of the holder is fresh.
    fresh_until: HashMap<u8, MonoNanos>,
    blocked: HashSet<IsoName>,
    contest_window_ns: u64,
}

impl ClaimTable {
    /// An empty table. `contest_window_ns` is the contest window `[VERIFY]`.
    pub fn new(contest_window_ns: u64) -> Self {
        Self {
            by_address: HashMap::new(),
            fresh_until: HashMap::new(),
            blocked: HashSet::new(),
            contest_window_ns,
        }
    }

    /// Record an address claim at monotonic time `now`.
    pub fn record_claim(&mut self, address: u8, name: IsoName, now: MonoNanos) -> ClaimOutcome {
        // End every expired contest first. A NAME that already won an address
        // must leave that address, not an open contest, when it claims another.
        self.settle_expired_contests(now);
        // A claim of a second address ends an earlier open claim of this NAME.
        // A held address stays until this claim wins (one address for each NAME).
        if !matches!(self.by_address.get(&address), Some(Slot::Held(h)) if *h == name) {
            self.leave_other_slots_for_new_claim(name, address, now);
        }
        match self.by_address.get(&address).copied() {
            None => {
                self.take(address, name, now);
                ClaimOutcome::Held
            }
            Some(Slot::Held(h)) if h == name => ClaimOutcome::Held,
            Some(Slot::Held(holder)) => {
                let holder_alive = self.holder_alive(address, now);
                self.by_address.insert(
                    address,
                    Slot::Contested {
                        holder,
                        claimant: name,
                        since: now,
                        holder_alive,
                    },
                );
                ClaimOutcome::Contested { holder }
            }
            Some(Slot::Contested { holder, .. } | Slot::Ambiguous { holder, .. })
                if holder == name =>
            {
                // The holder claimed again. The holder keeps the address.
                self.by_address.insert(address, Slot::Held(holder));
                ClaimOutcome::Held
            }
            Some(Slot::Contested {
                holder,
                claimant,
                since,
                holder_alive,
            }) => {
                // The claimant repeats its claim: the window does not restart.
                // A third NAME starts a new contest against the same holder.
                let (since, holder_alive) = if claimant == name {
                    (since, holder_alive)
                } else {
                    // Keep the evidence: a chain of new claims must not make CORE forget the holder.
                    (now, holder_alive || self.holder_alive(address, now))
                };
                self.by_address.insert(
                    address,
                    Slot::Contested {
                        holder,
                        claimant: name,
                        since,
                        holder_alive,
                    },
                );
                ClaimOutcome::Contested { holder }
            }
            // A claim of the claimant or of a third NAME is no evidence.
            Some(Slot::Ambiguous { holder, .. }) => ClaimOutcome::Contested { holder },
        }
    }

    /// Remove every address of `name`. Use it for "cannot claim" (source address 254).
    /// End each expired contest first. A claimant that won the address and then
    /// left must not give the address back to the silent holder (issue 147).
    pub fn release(&mut self, name: IsoName, now: MonoNanos) {
        self.settle_expired_contests(now);
        self.drop_name(name, now);
    }

    /// Remove every address of `name`. The caller has already ended expired contests.
    fn drop_name(&mut self, name: IsoName, now: MonoNanos) {
        let addresses: Vec<u8> = self.by_address.keys().copied().collect();
        let mut promote = Vec::new();
        for a in addresses {
            match self.by_address.get(&a).copied() {
                Some(Slot::Held(n)) if n == name => {
                    self.by_address.remove(&a);
                    self.fresh_until.remove(&a);
                }
                Some(
                    Slot::Contested {
                        holder, claimant, ..
                    }
                    | Slot::Ambiguous { holder, claimant },
                ) if holder == name => {
                    // The holder gave up. The claimant takes the address, and no other.
                    self.by_address.remove(&a);
                    self.fresh_until.remove(&a);
                    promote.push((a, claimant));
                }
                Some(
                    Slot::Contested {
                        holder, claimant, ..
                    }
                    | Slot::Ambiguous { holder, claimant },
                ) if claimant == name => {
                    self.by_address.insert(a, Slot::Held(holder));
                }
                _ => {}
            }
        }
        for (a, claimant) in promote {
            self.take_settled(a, claimant, now);
        }
    }

    /// Block a device by its NAME.
    pub fn block(&mut self, name: IsoName) {
        self.blocked.insert(name);
    }

    /// Find the identity of the source at `address`, at monotonic time `now`.
    /// This ends a contest whose window has passed.
    pub fn identify(&mut self, address: u8, now: MonoNanos) -> Result<SourceId, IdentityError> {
        self.settle_expired_contests(now);
        match self.by_address.get(&address).copied() {
            None => Err(IdentityError::Unclaimed),
            Some(Slot::Contested { .. }) => Err(IdentityError::Contested),
            Some(Slot::Ambiguous { .. }) => Err(IdentityError::Ambiguous),
            Some(Slot::Held(name)) => {
                if self.blocked.contains(&name) {
                    Err(IdentityError::Blocked(name))
                } else {
                    Ok(SourceId { name, address })
                }
            }
        }
    }

    /// A value arrived from the holder of `address` at `now`. It is fresh for `max_age_ns`.
    /// Call it before `identify`, so a blocked holder counts as alive. A value of a
    /// contested or ambiguous address does not count: it can come from either device.
    pub fn note_value(&mut self, address: u8, now: MonoNanos, max_age_ns: u64) {
        // End a contest whose window is over first. Otherwise the first value of the new
        // holder finds the slot still contested and does not count as evidence of life.
        self.settle_expired_contests(now);
        if matches!(self.by_address.get(&address), Some(Slot::Held(_))) {
            // Keep the later time. A value with a short maximum age must not shorten the time of an earlier one.
            let until = now.0.saturating_add(max_age_ns);
            let e = self.fresh_until.entry(address).or_insert(MonoNanos(0));
            e.0 = e.0.max(until);
        }
    }

    /// True if the holder of `address` has a value that is fresh at `now`.
    fn holder_alive(&self, address: u8, now: MonoNanos) -> bool {
        self.fresh_until.get(&address).is_some_and(|u| now.0 < u.0)
    }

    /// If the contest at `address` is older than the window, the claimant takes the address
    /// (holder silent), or the address becomes ambiguous (holder alive).
    /// The holder did not claim again. Every use of the table starts with this.
    fn end_expired_contest(&mut self, address: u8, now: MonoNanos) {
        if let Some(Slot::Contested {
            holder,
            claimant,
            since,
            holder_alive,
        }) = self.by_address.get(&address).copied()
            && now.since(since) >= self.contest_window_ns
        {
            if holder_alive {
                // The holder is alive and did not claim again. Two devices may send.
                self.by_address
                    .insert(address, Slot::Ambiguous { holder, claimant });
            } else {
                self.take_settled(address, claimant, now);
            }
        }
    }

    /// End each contest whose window has passed.
    /// Newest contest first. If one NAME has two expired contests, the last
    /// claim wins. Address number must not decide (PR 169, finding 2).
    fn settle_expired_contests(&mut self, now: MonoNanos) {
        let mut expired: Vec<(MonoNanos, u8)> = self
            .by_address
            .iter()
            .filter_map(|(&address, slot)| match slot {
                Slot::Contested { since, .. } if now.since(*since) >= self.contest_window_ns => {
                    Some((*since, address))
                }
                _ => None,
            })
            .collect();
        expired.sort_unstable_by(|a, b| b.0.cmp(&a.0).then(b.1.cmp(&a.1)));
        for (_, address) in expired {
            self.end_expired_contest(address, now);
        }
    }

    /// `name` claims `keep`. End each other open claim of `name`.
    /// A clean hold of another address stays until `keep` is held.
    fn leave_other_slots_for_new_claim(&mut self, name: IsoName, keep: u8, now: MonoNanos) {
        let addresses: Vec<u8> = self.by_address.keys().copied().collect();
        let mut promote = Vec::new();
        for a in addresses {
            if a == keep {
                continue;
            }
            match self.by_address.get(&a).copied() {
                Some(
                    Slot::Contested {
                        holder, claimant, ..
                    }
                    | Slot::Ambiguous { holder, claimant },
                ) if claimant == name => {
                    // The claimant left. The holder keeps the address.
                    self.by_address.insert(a, Slot::Held(holder));
                }
                Some(
                    Slot::Contested {
                        holder, claimant, ..
                    }
                    | Slot::Ambiguous { holder, claimant },
                ) if holder == name => {
                    // The holder left. The claimant takes the address.
                    self.by_address.remove(&a);
                    self.fresh_until.remove(&a);
                    promote.push((a, claimant));
                }
                _ => {}
            }
        }
        for (a, claimant) in promote {
            self.take_settled(a, claimant, now);
        }
    }

    /// `name` holds `address`. It holds no other address.
    /// End each expired contest first. Then drop the other addresses of `name`.
    fn take(&mut self, address: u8, name: IsoName, now: MonoNanos) {
        self.settle_expired_contests(now);
        self.take_settled(address, name, now);
    }

    /// `name` holds `address`. Expired contests are already ended.
    fn take_settled(&mut self, address: u8, name: IsoName, now: MonoNanos) {
        self.drop_name(name, now);
        self.fresh_until.remove(&address);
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
        c.release(IsoName(5), t(1));
        assert_eq!(c.identify(7, t(1)), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn release_after_an_expired_contest_does_not_restore_the_silent_holder() {
        // Issue 147. Holder 1 is silent. 999 claims address 7. The window ends.
        // No value and no claim at address 7 ends the contest. Then 999 cannot claim.
        // 999 took the address and then left, so address 7 must be unclaimed.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        c.release(IsoName(999), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 1)), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn a_move_after_an_expired_contest_does_not_restore_the_silent_holder() {
        // Issue 147, second variant. After the window, 999 claims address 9.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        c.record_claim(9, IsoName(999), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 2)), Err(IdentityError::Unclaimed));
        assert_eq!(c.identify(9, t(10 + W + 2)).unwrap().name, IsoName(999));
    }

    #[test]
    fn a_move_to_a_held_address_does_not_restore_the_silent_holder() {
        // Review of PR 169, finding 1. After the window, 999 claims address 9,
        // which NAME 2 holds. 999 won address 7 and then left, so 7 is unclaimed.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(9, IsoName(2), t(1));
        c.record_claim(7, IsoName(999), t(10));
        c.record_claim(9, IsoName(999), t(10 + W + 1));
        let end = t(10 + 3 * W);
        assert_eq!(c.identify(9, end).unwrap().name, IsoName(999));
        assert_eq!(c.identify(7, end), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn an_unrelated_release_keeps_the_last_claim_of_the_claimant() {
        // Review of PR 169, finding 2. 999 claims 7, then 9. An unrelated
        // release must not give 9 back to NAME 2. The last claim of 999 is 9.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(9, IsoName(2), t(1));
        c.record_claim(7, IsoName(999), t(10));
        c.record_claim(9, IsoName(999), t(20));
        c.release(IsoName(555), t(10 + 3 * W));
        assert_eq!(c.identify(9, t(10 + 3 * W)).unwrap().name, IsoName(999));
        assert_eq!(c.identify(7, t(10 + 3 * W)).unwrap().name, IsoName(1));
    }

    #[test]
    fn a_claim_of_a_held_address_in_the_window_leaves_the_open_contest() {
        // Opposite case of finding 1. The window of the contest at 7 is still
        // open. 999 claims held address 9, so 999 left the contest. Holder 1
        // keeps address 7. 999 still holds no address until it wins 9.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(9, IsoName(2), t(1));
        c.record_claim(7, IsoName(999), t(10));
        c.record_claim(9, IsoName(999), t(20));
        assert_eq!(c.identify(7, t(21)).unwrap().name, IsoName(1));
        assert_eq!(c.identify(9, t(21)), Err(IdentityError::Contested));
        assert_eq!(c.identify(9, t(20 + W)).unwrap().name, IsoName(999));
        assert_eq!(c.identify(7, t(20 + W)).unwrap().name, IsoName(1));
    }

    #[test]
    fn a_held_address_stays_until_the_new_contest_is_won() {
        // Opposite case of a move. 999 holds 9 and contests 7. 999 keeps 9
        // until it wins 7.
        let mut c = table();
        c.record_claim(9, IsoName(999), t(0));
        c.record_claim(7, IsoName(1), t(1));
        c.record_claim(7, IsoName(999), t(10));
        assert_eq!(c.identify(9, t(11)).unwrap().name, IsoName(999));
        assert_eq!(c.identify(7, t(11)), Err(IdentityError::Contested));
        assert_eq!(c.identify(7, t(10 + W)).unwrap().name, IsoName(999));
        assert_eq!(c.identify(9, t(10 + W + 1)), Err(IdentityError::Unclaimed));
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
        c.release(IsoName(1), t(3)); // the holder gives up
        assert_eq!(c.identify(7, t(3)).unwrap().name, IsoName(5));
        assert_eq!(c.identify(9, t(3)), Err(IdentityError::Unclaimed));
    }

    /// The holder sends a value at `t`. Max age is 5 W.
    fn alive(c: &mut ClaimTable, address: u8, at: u64) {
        assert!(c.identify(address, t(at)).is_ok());
        c.note_value(address, t(at), 5 * W);
    }

    #[test]
    fn blocked_holder_that_is_alive_makes_the_address_ambiguous_e1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.block(IsoName(1));
        // The pipeline calls note_value before identify. identify gives Blocked.
        c.note_value(7, t(1), 5 * W);
        assert_eq!(c.identify(7, t(1)), Err(IdentityError::Blocked(IsoName(1))));
        c.record_claim(7, IsoName(999), t(10));
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
    }

    #[test]
    fn a_short_maximum_age_does_not_shorten_the_fresh_time_e1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.note_value(7, t(1), 5 * W); // fresh until 1 + 5W
        c.note_value(7, t(2), W); // fresh until 2 + W: must not win
        c.record_claim(7, IsoName(999), t(3 * W));
        assert_eq!(c.identify(7, t(3 * W + W)), Err(IdentityError::Ambiguous));
    }

    #[test]
    fn a_chain_of_new_claims_does_not_make_the_holder_silent_e1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.note_value(7, t(1), 5 * W); // fresh until 1 + 5W
        // Six NAMEs claim in turn, each before the window ends. The last is after 5W.
        let mut now = 10;
        for n in 100..106 {
            c.record_claim(7, IsoName(n), t(now));
            now += W - 1;
        }
        assert!(now > 1 + 5 * W);
        assert_eq!(c.identify(7, t(now + W)), Err(IdentityError::Ambiguous));
    }

    #[test]
    fn first_value_after_the_window_counts_as_life_of_the_new_holder_e1() {
        // Holder 1 is silent. 999 claims at t=10 and sends its first value when the window ends.
        // Then 555 claims. 999 is alive, so the address must become ambiguous, not go to 555.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        c.note_value(7, t(10 + W), 5 * W);
        assert_eq!(c.identify(7, t(10 + W)).map(|s| s.name), Ok(IsoName(999)));
        c.record_claim(7, IsoName(555), t(10 + W + 1));
        assert_eq!(
            c.identify(7, t(10 + 2 * W + 1)),
            Err(IdentityError::Ambiguous)
        );
    }

    fn ambiguous_table() -> ClaimTable {
        // Holder 1 is alive at t=0. Claimant 999 claims at t=10. The window ends.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        alive(&mut c, 7, 1);
        c.record_claim(7, IsoName(999), t(10));
        c
    }

    #[test]
    fn holder_alive_and_no_new_claim_makes_the_address_ambiguous_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W - 1)), Err(IdentityError::Contested));
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        // No timer ends it.
        assert_eq!(
            c.identify(7, t(10 + 1_000 * W)),
            Err(IdentityError::Ambiguous)
        );
    }

    #[test]
    fn holder_silent_gives_the_address_to_the_claimant_e1() {
        // The last value of the holder is older than its maximum age at the claim.
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        alive(&mut c, 7, 1);
        c.record_claim(7, IsoName(999), t(1 + 5 * W));
        assert_eq!(c.identify(7, t(1 + 6 * W)).unwrap().name, IsoName(999));
    }

    #[test]
    fn values_in_the_contest_do_not_make_the_holder_alive_e1() {
        let mut c = table();
        c.record_claim(7, IsoName(1), t(0));
        c.record_claim(7, IsoName(999), t(10));
        // A value in the contest is rejected, and the call does nothing.
        c.note_value(7, t(11), 5 * W);
        assert_eq!(c.identify(7, t(10 + W)).unwrap().name, IsoName(999));
    }

    #[test]
    fn ambiguous_ends_when_the_holder_cannot_claim_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        c.release(IsoName(1), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 1)).unwrap().name, IsoName(999));
    }

    #[test]
    fn ambiguous_ends_when_the_holder_moves_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        c.record_claim(9, IsoName(1), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 2)).unwrap().name, IsoName(999));
        assert!(c.identify(9, t(10 + W + 2)).is_ok());
    }

    #[test]
    fn ambiguous_ends_when_the_claimant_cannot_claim_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        c.release(IsoName(999), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 1)).unwrap().name, IsoName(1));
    }

    #[test]
    fn ambiguous_ends_when_the_claimant_moves_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        c.record_claim(9, IsoName(999), t(10 + W + 1));
        assert_eq!(c.identify(7, t(10 + W + 2)).unwrap().name, IsoName(1));
    }

    #[test]
    fn ambiguous_ends_when_the_holder_claims_again_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        assert_eq!(
            c.record_claim(7, IsoName(1), t(10 + W + 1)),
            ClaimOutcome::Held
        );
        assert_eq!(c.identify(7, t(10 + W + 2)).unwrap().name, IsoName(1));
    }

    #[test]
    fn claims_of_the_claimant_or_a_third_name_do_not_end_ambiguous_e1() {
        let mut c = ambiguous_table();
        assert_eq!(c.identify(7, t(10 + W)), Err(IdentityError::Ambiguous));
        c.record_claim(7, IsoName(999), t(10 + W + 1));
        c.record_claim(7, IsoName(555), t(10 + W + 2));
        assert_eq!(c.identify(7, t(10 + 10 * W)), Err(IdentityError::Ambiguous));
    }

    #[test]
    fn a_blocked_holder_stays_blocked_after_it_keeps_the_address_e1() {
        let mut c = ambiguous_table();
        c.block(IsoName(1));
        c.release(IsoName(999), t(10 + W + 1));
        assert_eq!(
            c.identify(7, t(10 + W + 1)),
            Err(IdentityError::Blocked(IsoName(1)))
        );
    }
}
