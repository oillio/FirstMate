//! Source identity by address claim (CORE-DP-03, CORE-DP-15).
//!
//! A device announces its ISO NAME in PGN 60928. This table maps a bus
//! address to the NAME that claimed it. A value from an address with no
//! claim is rejected. The skipper can block a NAME.

use std::collections::{HashMap, HashSet};

use crate::provenance::{IsoName, SourceId};

/// Why an address has no usable identity.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IdentityError {
    /// No address claim seen from this address yet (CORE-DP-15).
    Unclaimed,
    /// The skipper blocked this device (CORE-DP-03).
    Blocked(IsoName),
}

/// Result of a claim.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ClaimOutcome {
    /// The device holds the address.
    Held,
    /// A device with a lower NAME holds the address. The claimant has no address.
    Lost {
        /// NAME that keeps the address.
        holder: IsoName,
    },
}

/// Address to identity table.
#[derive(Debug, Default)]
pub struct ClaimTable {
    by_address: HashMap<u8, IsoName>,
    blocked: HashSet<IsoName>,
}

impl ClaimTable {
    /// An empty table.
    pub fn new() -> Self {
        Self::default()
    }

    /// Record an address claim (ISO 11783-5 contention rule).
    ///
    /// If another NAME holds the address, the lower NAME keeps it. The other
    /// device must move. A device that moves to a new address loses its old one.
    pub fn record_claim(&mut self, address: u8, name: IsoName) -> ClaimOutcome {
        if let Some(&held) = self.by_address.get(&address)
            && held != name
            && held < name
        {
            // The holder has the lower NAME. The new claimant loses.
            // It must not keep an earlier address either.
            self.release(name);
            return ClaimOutcome::Lost { holder: held };
        }
        self.by_address.retain(|_, n| *n != name);
        self.by_address.insert(address, name);
        ClaimOutcome::Held
    }

    /// Remove every address of `name`. Use it for "cannot claim" (source address 254).
    pub fn release(&mut self, name: IsoName) {
        self.by_address.retain(|_, n| *n != name);
    }

    /// Block a device by its NAME.
    pub fn block(&mut self, name: IsoName) {
        self.blocked.insert(name);
    }

    /// Find the identity of the source at `address`.
    pub fn identify(&self, address: u8) -> Result<SourceId, IdentityError> {
        let name = *self
            .by_address
            .get(&address)
            .ok_or(IdentityError::Unclaimed)?;
        if self.blocked.contains(&name) {
            return Err(IdentityError::Blocked(name));
        }
        Ok(SourceId { name, address })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn unclaimed_address_is_rejected() {
        let t = ClaimTable::new();
        assert_eq!(t.identify(7), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn claim_gives_identity() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(42));
        assert_eq!(
            t.identify(7),
            Ok(SourceId {
                name: IsoName(42),
                address: 7
            })
        );
    }

    #[test]
    fn device_that_moves_address_loses_the_old_one() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(42));
        t.record_claim(9, IsoName(42));
        assert_eq!(t.identify(7), Err(IdentityError::Unclaimed));
        assert!(t.identify(9).is_ok());
    }

    #[test]
    fn lower_name_wins_a_contested_address() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(1));
        let r = t.record_claim(7, IsoName(999));
        assert_eq!(r, ClaimOutcome::Lost { holder: IsoName(1) });
        assert_eq!(t.identify(7).unwrap().name, IsoName(1));
    }

    #[test]
    fn lower_name_takes_the_address_from_a_higher_one() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(999));
        assert_eq!(t.record_claim(7, IsoName(1)), ClaimOutcome::Held);
        assert_eq!(t.identify(7).unwrap().name, IsoName(1));
    }

    #[test]
    fn loser_of_a_contest_keeps_no_other_address() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(1));
        t.record_claim(9, IsoName(999));
        t.record_claim(7, IsoName(999));
        assert_eq!(t.identify(9), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn release_removes_the_identity() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(5));
        t.release(IsoName(5));
        assert_eq!(t.identify(7), Err(IdentityError::Unclaimed));
    }

    #[test]
    fn blocked_device_is_rejected() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(42));
        t.block(IsoName(42));
        assert_eq!(t.identify(7), Err(IdentityError::Blocked(IsoName(42))));
    }
}
