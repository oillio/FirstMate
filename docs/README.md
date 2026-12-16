# Documentation map

The repository is the single source of truth for this project ([ADR-0003](decisions/0003-repo-is-source-of-truth.md)). A chat, a claude.ai Project, or another tool can hold a copy. The copy in this repository wins.

| Folder | Content | Who changes it |
|---|---|---|
| [roadmap.md](roadmap.md) | Plan and phases | Skipper ratifies |
| [principles.md](principles.md) | Design principles. Status: DRAFT. Read before a design change. | Pull request. The skipper ratifies each principle. |
| [requirements/](requirements/) | Requirements with stable IDs | Pull request, independent review |
| [decisions/](decisions/) | ADRs. Accepted ADRs do not change. | Pull request. The skipper's LGTM accepts an ADR. |
| [specs/](specs/) | Agent Specifications, one per subsystem | Architect drafts, independent review. Skipper approves when runtime code starts. |
| [process/](process/) | How we build: process, AI team, writing style, repository settings | Pull request, independent review by a different model |
| [research/](research/) | Inputs: teardowns, guidance summaries. Not binding. | Any |
| [aboard/](aboard/) | Checklists and runbooks for work on the boat | Skipper |

## Files added on 15 and 16 Dec 2026

| File | Content |
|---|---|
| [specs/core.md](specs/core.md) | The draft CORE Agent Specification |
| [specs/core-test-plan.md](specs/core-test-plan.md) | CORE test plan: one row for each acceptance criterion, fixtures, seeded defects, tests that exist |
| [aboard/week1-capture-analysis.md](aboard/week1-capture-analysis.md) | Steps that turn the week 1 captures into answers. DRAFT. |
| [process/offline-work-2026-12-15.md](process/offline-work-2026-12-15.md) | Record of the offline work: items, assumptions, results |
| [requirements/audit-2026-12-15.md](requirements/audit-2026-12-15.md) | Requirements audit of 15 Dec 2026 (FR-CHART and the design inputs of section 5) |
| [research/](research/README.md) | Research files. The index lists each file, among them the facts for ADR-0014 and ADR-0016, the offline phone alert facts, the watchdog and sounder study, and the Signal K read-only input study. |

The equipment answers for week 1 are not in this repository. They moved to the private vessel profile (ADR-0011, PR #130).

### Tools and fixtures

| Path | Content |
|---|---|
| `tools/capture_profile.py` | Profile of a `candump -l` capture (PR #110). Tests: `tests/test_capture_profile.py`. |
| `tools/cut_capture.py` | Cut a labelled fixture from a real capture (PR #124). Tests: `tests/test_cut_capture.py`. |
| `tools/gen_fixtures.py` | Synthetic fixture generator (PR #79, #107) |
| [`eval/README.md`](../eval/README.md), [`eval/seeded-defects/README.md`](../eval/seeded-defects/README.md) | Eval suites and the seeded-defect catalogue |

### Open pull requests (not on `main`, 16 Dec 2026)

The `src/` test pull requests (#80, #96, #97, #100, #108) are in [specs/core-test-plan.md](specs/core-test-plan.md) section 8.

| Pull request | Content |
|---|---|
| [#115](https://github.com/oillio/FirstMate/pull/115) | Batch 3 of the offline work record (`process/offline-work-2026-12-15.md`) |
| [#134](https://github.com/oillio/FirstMate/pull/134) | Fixtures `gnss-jump`, `ais-flood`, `radar-standby` |
| [#135](https://github.com/oillio/FirstMate/pull/135) | Decision digest for the skipper (`docs/research/decision-digest-2026-12-15.md`) |

## Document status values

- DRAFT: work in progress. Not binding.
- RATIFIED: the skipper approved it. Changes need a pull request.
- SUPERSEDED: a newer document replaces it. The file stays for history.
