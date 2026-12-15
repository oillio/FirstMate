# Runtime code

Cargo workspace at the repository root (`Cargo.toml`). Languages are set in ADR-0005.

| Path | Content | Status |
|---|---|---|
| `src/core/dataplane/` | CORE data plane, first slice (ADR-0006) | Draft. Awaits the skipper's review (hard rule 9). |

Planned split (candidate):

- CORE runs in its own process. It has no dependency on the agent layer.
- The agent layer reads CORE output. It cannot write to the alarm bus.
