# ADR-0017: The Signal K server has no NMEA 2000 output

Status: Accepted
Date: 2026-12-20
Door: Two-way. A later ADR can permit an output, with a new review of the transmit risk.
Requirements: CORE-DP-16, CORE-DP-17, CORE-AB-10, CORE-AB-13
Depends on: ADR-0002, ADR-0006
Issue: #86
Rule: Never give the Signal K server a path that can put a frame on the NMEA 2000 bus: no output plugin or conversion, also not for alerts, and no input connection that can send (for example `canbus-canboatjs` on an interface that is not listen-only). A deploy check or a startup check must fail when the server configuration has one.

## Context

ADR-0006 (Accepted) puts Signal K beside CORE for displays and integrations. Its rule says: never let Signal K transmit on the bus. Its consequences leave the method open [STACK].

Issue #86 (Opus check of PR #80, finding R1, 15 Dec 2026) found a gap. A Signal K plugin can publish data with `app.handleMessage(...)`. If the server runs `signalk-to-nmea2000` with a conversion for that path, the server sends an NMEA 2000 frame. A navigation-data PGN can steer an autopilot that follows a route. This configuration lives on the boat, not in this repository. So the transmit guard (`tools/check_transmit_guard.py`) cannot see it.

The research `docs/research/signalk-read-only-input.md` (15 Dec 2026, section 3.3) reads the code: `signalk-to-nmea2000` emits for each enabled conversion. The frame reaches the bus only when an input with an output path is present [VERIFY]. The default of each conversion is not confirmed [VERIFY].

This ADR answers issue #86 only. It does not choose how Signal K gets its frames (OQ-CS-8 in `docs/specs/core.md`). It does not change ADR-0006: it makes one consequence of ADR-0006 specific and testable.

## Options

### Option A: no NMEA 2000 output

- Advantages: no transmit path from Signal K. One simple check. Matches the ADR-0006 rule.
- Disadvantages: Signal K cannot send alerts or data to displays on the bus. CORE owns all alert transmission (ADR-0002).
- Risks: an update or a manual change on the boat turns an output on. The deploy check and the startup check catch this.

### Option B: alert conversions only

- Advantages: Signal K plugins can show alerts on bus displays.
- Disadvantages: a second transmitter of alerts beside CORE. Two sources of the same alarm on the bus. The allowlist of conversions must be kept current with each plugin update.
- Risks: a plugin update adds or renames a conversion. A navigation PGN then reaches the autopilot. The check must parse each conversion, not one setting.

## Decision

Option A. The skipper answered issue #86 on 20 Dec 2026, through the project chat: the boat's Signal K server has no NMEA 2000 output ("none").

1. The Signal K server has no NMEA 2000 output. "Output" means each path that can put a frame on the bus: an output plugin, a conversion (also for alerts), and an input connection that can send. For example, `canbus-canboatjs` on an interface that is not listen-only sends an address claim and ISO requests by itself (`signalk-read-only-input.md` section 3.1). This ADR does not exclude `canbus-canboatjs` on a listen-only interface: it stays a candidate for OQ-CS-8. It is not proven safe. The code still tries to send, and an older kernel or driver may not block the frame [VERIFY]. It needs the bus test of CORE-DP-16 on the kernel and the adapter that go aboard.
2. A deploy check or a startup check reads the server configuration. It fails when an NMEA 2000 output is on. Examples of what it looks for: an enabled `signalk-to-nmea2000` plugin, any enabled conversion in its plugin configuration, and an input connection that can send (for example a direct SocketCAN connection with a send path, or a gateway type that sends) [VERIFY] (the configuration file names and keys, `signalk-read-only-input.md` section 3).
3. The transmit guard in this repository stays as it is. It already flags `"nmea2000":` keys and the plugin names `signalk-to-nmea2000` and `nmea2000-signalk` in configuration files.

Reasons:

1. The ADR-0006 rule already forbids Signal K transmission. Option A is the plain form of that rule.
2. ADR-0002 permits one transmitter of alerts: CORE. Option B adds a second one.
3. A check for "no output" is simpler and more reliable than a check of an allowlist of conversions.

## Consequences

What becomes easier:

- The transmit risk from Signal K reduces to one question with two parts: is an output plugin or a conversion on, and can an input connection send?
- Reviews of Signal K plugin updates do not need to read the conversion list.

What becomes harder. These are real costs:

- **New work: the deploy check.** It does not exist yet (issue #157). It goes with the Signal K installation work [STACK]. Until it exists, the skipper checks the configuration by hand after each Signal K install or update.
- **Bus displays show no Signal K alerts.** An alert that a display must show comes from CORE (ADR-0002, ADR-0016).
- **The input method is still open (OQ-CS-8).** This ADR excludes an input that can send. It does not choose between the inputs that cannot. The configuration check does not prove that no frame reaches the bus: CORE-DP-16 needs a test on the bus for the chosen method.

## Review

- Independent reviewer (model and date): grok-4.7, 2026-12-22, on pull request #151. The skipper asked for this review before his LGTM.
- Skipper decision: Dan, answer to issue #86, project chat, 2026-12-20 ("none").
- Findings and responses, round 1 (the later rounds are in pull request #151):
  - F1 (major): the `Rule:` line did not exclude an input connection that can send. Fixed in the `Rule:` line, Decision 1, and Consequences.
  - F2 (minor): CORE-DP-17 was not in the Requirements line. Fixed.
  - F3 (minor): this section did not record the review. Fixed.
- Round 2, F4 (major): Decision 1 could exclude a listen-only interface, which OQ-CS-8 leaves open. Fixed in Decision 1.
