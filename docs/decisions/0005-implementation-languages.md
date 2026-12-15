# ADR-0005: Implementation languages

Status: Accepted
Date: 2026-11-21
Door: One-way
Requirements: CORE-AB-13, CORE-PL-01, CORE-DP-02
Depends on: none. This decision narrows ADR-0006 (see Consequences).
Issue: #27
Rule: Write critical CORE code in Rust, Signal K plugins in TypeScript, and all other code in Python, except the user interface. The user interface language is open: do not choose it without a new ADR. The alarm path is critical CORE: never put TypeScript or Python code in it.

## Context

First Mate has three kinds of code with different needs:

1. **CORE** (data plane, alarm bus, recorder control, logbook). Highest stakes. Deterministic. Runs for months without a restart. The data rate is low for a modern computer (an NMEA 2000 bus carries at most about 250 kbit/s), so raw speed is not a criterion.
2. **Agent layer and evals.** Calls model APIs. Must support Anthropic, OpenAI, and xAI. Changes often.
3. **User interface.** Screens on tablets and phones at the navigation station. This ADR does not decide its language. A future ADR decides it.

Process separation between CORE and the agent layer helps CORE-AB-13 (alarms work without the model). It is possible in any language.

Criteria, in order:

1. Defects that the compiler or type checker finds before run time. The worst field defects in Zora were inert configuration and unhandled states (requirements 5.7).
2. The skipper can read and review the code. He is the only human gate.
3. Ecosystem for NMEA 2000 decoding and for the model SDKs.
4. Deployment on the onboard host: one artefact, verified update, rollback (CORE-PL-01).
5. How well the AI agents write and test the language.
6. Number of languages. Each language adds toolchains, CI jobs, and review load for one person.

## Options

### Option A: Python everywhere

- Advantages: one language. Best model SDK support. python-can reads SocketCAN. Fast iteration. Easy for the skipper to read.
- Disadvantages: type errors appear at run time unless strict type checking is in CI. A rarely used alarm branch can fail only when it runs. Packaging and verified updates need more work.
- Mitigation: strict type checks, 100% branch coverage on the alarm path, property-based tests, CORE in its own process.

### Option B: Rust for CORE, Python for the agent layer, evals, and tools

- Advantages: the compiler forces every enum case and every error to be handled. One static binary per release makes verified update and rollback simple. CORE runs in a separate process from the agent layer by design.
- Disadvantages: two languages. Slower iteration. Harder for the skipper to read if he does not know Rust. Fewer marine libraries.

### Option C: TypeScript on Signal K for everything

- Advantages: Signal K server is Node. Zora ships on Signal K. Large plugin ecosystem.
- Disadvantages: the alarm path runs inside a server that this project does not control. Type safety depends on discipline. Couples ADR-0005 and ADR-0006 to one answer.

### Option D: Go for CORE, Python for the agent layer

- Advantages: simple language, static binary, good concurrency.
- Disadvantages: weaker exhaustiveness checks than Rust. Two languages.

### Option E: Rust for critical CORE, TypeScript for Signal K plugins, Python for everything else

- Advantages: Option B, plus the Signal K plugin ecosystem in its own language. TypeScript gives type checks that plain JavaScript does not.
- Disadvantages: three languages. This is the worst result for criterion 6.

## Recommendation before the decision

The draft recommended a language spike (roadmap, week 2) for Option A and Option B. The skipper decided without the spike.

## Decision

Option E. The skipper decided this in the project chat on 2026-12-15: "Rust for critical Core functionality. TypeScript for Signal K plugins, Python for everything else." Later the same day he took the user interface out: "Lets not lock Python for the UI. Carve UI out for a future decision."

| Code | Language |
|---|---|
| Critical CORE: data plane (decode, provenance, source priority, staleness, plausibility), vessel state, alarm bus, NMEA 2000 alert transmit (ADR-0002), recorder control, logbook writes | Rust |
| Signal K plugins | TypeScript |
| All other code: agent layer, evals, repository tools, test harnesses | Python |
| User interface | Not decided. A future ADR decides it. |

Reasons, by the criteria above:

1. The Rust compiler forces each enum case and each error to be handled. Unhandled states were among the worst field defects in Zora (requirements 5.7). This matters most in the alarm path.
2. One static Rust binary for each release makes a verified update and a rollback simple for CORE (CORE-PL-01).
3. Signal K runs on Node. Its plugins must be JavaScript or TypeScript. TypeScript adds type checks.
4. Python has the best SDK support for Anthropic, OpenAI, and xAI. The agent layer and the evals change often, and they are not in the alarm path.

## Consequences

What becomes easier:

- The compiler finds a large class of alarm-path defects before run time.
- CORE is a separate process from the agent layer by design. This helps CORE-AB-13 (alarms work without the model).
- The agent layer and the evals keep fast iteration and full model SDK support.

What becomes harder. These are real costs. Do not treat them as solved:

- **Three languages for one human reviewer.** Three toolchains, three sets of CI jobs, three dependency update streams, and three package supply chains (crates.io, npm, PyPI). Each adds review load and attack surface.
- **The skipper must gate Rust code.** The draft said: a reviewer cannot gate code that he cannot read. Hard rule 9 brings back the skipper's review for `src/` and the alarm path, and that code is Rust. If the skipper does not read Rust with comfort, that gate is weak. Mitigations: keep the Rust CORE small. Give each alarm rule a plain-language specification and a table of test cases that the skipper reviews. Use an independent review by a model from a different company for tier R and R+ changes.
- **Language boundaries are a new class of defect.** CORE, the agent layer, and the Signal K plugins exchange data across processes. No compiler checks the contract between two languages. Define one versioned, language-neutral interface schema. Generate the types for each language from it. Add contract tests in CI. The schema format is open [STACK].
- **Smaller marine ecosystem in Rust.** Fewer Rust libraries decode NMEA 2000 than JavaScript or Python libraries [VERIFY]. A possible path: generate the Rust decoders from the canboat PGN database. Check the canboat licence against ADR-0009 first [VERIFY].
- **A Rust panic stops the CORE process.** The compiler does not prevent it. Deny `unwrap`, `expect`, and `panic` in the alarm path with lints in CI. Limit `unsafe` code to a short, reviewed list (for example the CAN socket). A supervisor must restart CORE, and CORE-AB-10 must raise an alarm for the gap. The exact lint set comes with the first CORE code.
- **Signal K plugins run inside a server that this project does not control.** The Signal K gap analysis found no signature check, no pin, and no rollback for plugin updates (CORE-PL-01). The Rule above keeps plugins out of the alarm path. Use TypeScript strict mode.
- **Python type errors appear at run time.** Use a strict type checker in CI for all Python code. The tool choice is open [STACK]. A Python fault must not stop an alarm (CORE-AB-13).
- **Three update paths.** CORE-PL-01 (verified update, pin, rollback) must cover the Rust binary, the Python packages, and the Signal K plugins.

Effect on other decisions and documents:

- ADR-0006: Option A (CORE runs as Signal K plugins) is no longer possible for the alarm path, because the alarm path is Rust. ADR-0006 chose Option D. [VERIFY] Signal K may support WebAssembly plugins. That does not change this decision: the alarm path stays outside the Signal K process.
- The user interface needs its own ADR before the first user interface code.
- ADR-0002: the stronger transmit guard is for Rust code first.
- Roadmap: the language spike is no longer a decision gate. The same thin slice (roadmap, week 2) is a good first Rust CORE build. The Coordinator updates the roadmap in the planned roadmap review.
- Add each language toolchain to CI (build, lint, type check, tests, coverage) when the first code in that language arrives. Not before.
- Hard rule 9 does not change: the first pull request with runtime code in `src/` needs the skipper's LGTM.

## Review

- Independent reviewer (model and date): none. The skipper's LGTM replaces the independent review (AGENTS.md section 5).
- Skipper decision: Dan, project chat, 2026-12-15. The skipper's LGTM on the pull request is the acceptance.
- Findings and responses: none.
