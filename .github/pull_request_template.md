## What and why

<!-- One or two sentences. -->

## Tier

<!-- L, M, R, or R+. See docs/process/development-process.md. -->

## Requirement IDs and ADRs

<!-- Example: CORE-AB-02, ADR-0002 -->

## Done when

<!-- Copy the "Done when" condition from the issue. Show the evidence below. -->

## Checks run

<!-- Paste the command and its output. Do not report a result that you did not see. -->

```text
$ make check
```

## Review

- [ ] Author is human / model: <!-- name the model ID and the role -->
- [ ] Review kind (AGENTS.md section 5): <!-- skipper LGTM / major: different company / larger: different model / minor: different role. Opus-written tier R: also a second review -->
- [ ] Independent reviewer: <!-- role, exact model ID, link to the review comment. Not needed with the skipper's LGTM. -->
- [ ] Domain review (tier M and above)
- [ ] Docs updated
- [ ] No language model in the detection or alarm path
- [ ] No transmission on the NMEA 2000 bus except ADR-0002 alert messages
- [ ] Skipper review (AGENTS.md section 5, "When the skipper reviews"): <!-- not needed / major design / contentious / production, and the reason in one sentence -->
- [ ] A `Session-Models:` trailer on a commit? Then name the models here
