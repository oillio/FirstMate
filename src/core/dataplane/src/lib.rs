//! First Mate CORE data plane, first slice.
//!
//! Scope of this slice (ADR-0005, ADR-0006, ADR-0007):
//!
//! - [`candump`] reads raw CAN frames from a SocketCAN `candump -l` log.
//! - [`pipeline`] decodes NMEA 2000 with the pinned `canboat` crate.
//! - [`provenance`] attaches provenance to every value (CORE-DP-02).
//! - [`limits`] holds plausibility ranges and maximum ages (CORE-DP-09, DP-10).
//! - [`measurement`] gives the only way to read a value: a stale or
//!   implausible value is not usable as valid.
//!
//! Out of scope: alarm logic, source priority, live SocketCAN input, and any
//! transmit code. This crate never sends on the bus (ADR-0002, CORE-DP-16).
//!
//! Every number in [`limits`] is a placeholder marked `[VERIFY]`. None is a
//! decision.

#![cfg_attr(
    test,
    allow(
        clippy::unwrap_used,
        clippy::expect_used,
        clippy::panic,
        clippy::indexing_slicing
    )
)]

pub mod candump;
pub mod claims;
pub mod clock;
pub mod limits;
pub mod measurement;
pub mod pipeline;
pub mod provenance;
