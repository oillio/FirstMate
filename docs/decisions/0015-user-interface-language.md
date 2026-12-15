# ADR-0015: User interface language and platform

Status: Proposed
Date: 2026-12-15
Door: Two-way for the first screens. One-way when many screens exist.
Requirements: CORE-AB-06, CORE-AB-09, CORE-AB-12, CORE-AB-13, CORE-AB-16, CORE-DP-10, CORE-REC-05, CORE-PL-01, CORE-PL-03, CORE-PRN-30
Depends on: ADR-0005, ADR-0006
Rule: Draft, not in force: Write the user interface in the language and on the platform that this ADR chooses. The user interface shows alarms and status. It is never an alarm path or a sounder.

## Context

ADR-0005 chose Rust for critical CORE, TypeScript for Signal K plugins, and Python for all other code. The skipper took the user interface out: "Lets not lock Python for the UI. Carve UI out for a future decision." This ADR is that decision. It is a draft for the skipper. It chooses nothing.

What the user interface must do (from the requirements):

- Show the "Can the boat wake me?" status (CORE-AB-06).
- Show each value with its age and its flags. A stale value must look stale (CORE-DP-10).
- Show a persistent banner during replay (CORE-REC-05).
- Show alarms, and let a person acknowledge and silence them. The sound policy is central in CORE. A screen reload must not change it (CORE-AB-09).
- Confirm an alarm setting change on screen (CORE-AB-12).
- Work with no internet (CORE-PL-03).
- Run on tablets and phones at the navigation station and in the cabins (ADR-0005 context).

What the user interface must not do:

- Be one of the two sounders (CORE-AB-04). A tablet or phone can sleep, run out of charge, or have its sound off.
- Own any alarm logic. CORE owns it. The alarms work if every screen is off (CORE-AB-13 applies the same idea to the agent layer).

Consequence for this decision: the user interface is not in the alarm path. A defect in it is serious (a stale value that looks fresh misleads the crew), but it does not stop an alarm. So the language does not need the compile-time guarantees that ADR-0005 asked of CORE. Correct display of age and flags matters more than the language.

One open question touches this ADR: OQ-CORE-7. It asks which device is the last escalation step at anchor with no internet. A candidate is a phone in the cabin. A phone can only be that device if it can sound an alert with no internet. That depends on the platform (see Option A and Option C).

### Facts that affect the options

- Signal K serves web apps, and its plugins and apps are JavaScript or TypeScript (ADR-0006, Signal K gap analysis).
- A web app installed on the home screen (a progressive web app) works offline after its first load [VERIFY]. On iOS, notifications from a web app come through the push service, which needs internet. One forum post reports that they did not arrive when the phone was asleep or the app was closed ([Apple developer forums](https://developer.apple.com/forums/thread/765585)) [VERIFY].
- A native app can schedule local notifications and keep a local network link without internet [VERIFY: background limits on iOS and Android].
- The skipper is the only human reviewer. Each new language adds review load (ADR-0005, criterion 6).

## Options

### Option A: Web app in TypeScript, served from the onboard host

A browser app. CORE, or a small service beside it, serves the pages and a live data feed on the boat network. The framework is open [STACK].

- Advantages: works on every tablet, phone, and laptop with no install. One code base. TypeScript is already in the project (ADR-0005), so no new language. Fits the Signal K web app model. AI agents write and test it well. Updates come from the onboard host, so CORE-PL-01 covers one place.
- Disadvantages: a browser tab can sleep, lose its connection, or show old data with no sign. The app must detect a lost feed and show it at once. No reliable alert on a sleeping phone with no internet.
- Risks: the crew treats a tablet as an alarm path. It is not. The "Can the boat wake me?" status must not count a screen as a sounder.

### Option B: Web app in Python, rendered on the server

A server-rendered web app in Python, with a small amount of browser script. Examples of this style exist [STACK, VERIFY].

- Advantages: no TypeScript in the user interface. Python is already the language for the agent layer.
- Disadvantages: rich live screens (charts, plots, a moving position) still need browser script, so TypeScript or JavaScript comes back for those parts. Fewer examples for marine screens. The same browser limits as Option A.
- Risks: the project ends up with Python and JavaScript in the user interface, with no type checks on the browser part.

### Option C: Native or cross-platform mobile app

A mobile app for iOS and Android: native (Swift and Kotlin) or one cross-platform code base (for example Flutter in Dart, or React Native in TypeScript) [STACK].

- Advantages: local notifications and a local network link with no internet [VERIFY]. A phone can then be a candidate last escalation step for OQ-CORE-7. Better control of sound and screen.
- Disadvantages: an app store, or side-loading, for each update. Updates land on each device, not in one place, so CORE-PL-01 must cover each phone. Native means two new languages. Flutter means one new language (Dart). React Native keeps TypeScript.
- Risks: background limits on iOS and Android can stop the app with no sign [VERIFY]. A phone alert that the crew trusts, and that fails silently, is worse than none.

### Option D: Rust user interface for a fixed display

A Rust application for one fixed screen at the navigation station, with a Rust user interface toolkit [STACK].

- Advantages: same language as CORE. One binary. No browser.
- Disadvantages: only for a fixed screen, not for phones and tablets. Smaller toolkit ecosystem. Slower to change screens.
- Risks: the project still needs Option A or C for mobile devices. Then it has two user interfaces.

### Option E: Web app (Option A), plus a small native companion later

Start with Option A for all screens. Add a small native companion app only if OQ-CORE-7 needs a phone as an escalation device. The companion does one job: it receives an escalation on the boat network and sounds it.

- Advantages: fast start on one language that the project has. The hard mobile problem waits until a requirement needs it. The companion is small and can have its own tests.
- Disadvantages: two code bases if the companion comes. The companion is in the escalation path, so it is tier R.
- Risks: the companion grows into a second full app.

## Comparison

Ratings are the author's judgement. Nobody measured them.

| Criterion | A: TypeScript web | B: Python web | C: Mobile app | D: Rust fixed display | E: Web, companion later |
|---|---|---|---|---|---|
| New language for the project | None | None (some JS) | Dart, or Swift and Kotlin, or none (React Native) | None | None at first |
| Runs on phones and tablets | Yes | Yes | Yes | No | Yes |
| Alert on a sleeping phone, no internet [VERIFY] | No | No | Possible | Not applicable | Possible, with the companion |
| One update point (CORE-PL-01) | Yes | Yes | No | Yes | Yes, plus the companion |
| Speed of change | High | Medium | Medium | Low | High |
| AI agents write and test it well [VERIFY] | High | Medium | Medium | Low to medium | High |
| Signal K app fit | High | Low | Low | Low | High |

## Points for the decision

This ADR makes no recommendation. The skipper chooses. The points below are the author's view. They are not a recommendation, and an option that a point names is not a choice.

1. The user interface is not in the alarm path. Choose for speed of change, correct display of age and flags, and review load.
2. The hard question is OQ-CORE-7. If a phone must be the last escalation step with no internet, a browser app cannot do it [VERIFY]. One way is to decide OQ-CORE-7 first. Another is to choose an option that leaves room for it. In the author's view, A and E do.
3. In the author's view, Option B saves less than it seems: live screens bring browser script back.
4. The first screens are two-way: a status page and a value table. Many screens later make a change costly.

## Questions for the skipper

1. Must a phone in the cabin be an escalation device at anchor with no internet (OQ-CORE-7)?
2. Which devices are at the navigation station and in the cabins: iOS, Android, or a fixed screen [ABOARD]?
3. Do you accept TypeScript in the user interface, as it is already in the project for Signal K plugins?

## Decision

Open. The skipper decides.

## Consequences

To fill in after the decision. For each option:

- Add the user interface toolchain to CI when the first user interface code arrives (ADR-0005).
- The interface schema between CORE and the user interface is language-neutral and versioned (ADR-0005, consequences). It carries the age and the flags of each value.
- A test proves that a lost data feed shows on screen within a set time [VERIFY: set the time].

## Review

- Independent reviewer (model and date): not yet.
- Findings and responses: not yet.
