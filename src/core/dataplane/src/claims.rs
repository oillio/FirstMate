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

    /// Record an address claim. A later claim of the same address replaces the earlier one.
    /// The same NAME on a new address is removed from its old address.
    pub fn record_claim(&mut self, address: u8, name: IsoName) {
        self.by_address.retain(|_, n| *n != name);
        self.by_address.insert(address, name);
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
    fn new_claimant_replaces_old_one_at_same_address() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(1));
        t.record_claim(7, IsoName(2));
        assert_eq!(t.identify(7).unwrap().name, IsoName(2));
    }

    #[test]
    fn blocked_device_is_rejected() {
        let mut t = ClaimTable::new();
        t.record_claim(7, IsoName(42));
        t.block(IsoName(42));
        assert_eq!(t.identify(7), Err(IdentityError::Blocked(IsoName(42))));
    }
}
