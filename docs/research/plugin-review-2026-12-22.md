# Plugin review: can Claude plugins improve the agent roles?

Status: DRAFT. Chooses nothing. Date: 22 Dec 2026. Author: claude-opus-5-6, Architect.

The skipper asked for this review in the project chat on 22 Dec 2026: compare the Engineering plugin with the roles, look for other relevant plugins, and propose useful additions to the existing roles.

## 1. Result

- Install no plugin for the project. ChatGPT and Grok do not get a Claude plugin, so the agents would follow different rules (ADR-0004: put project rules in `AGENTS.md`, not in a tool-specific file).
- The Engineering plugin adds one useful idea: a fixed sequence to fix a defect. The other nine skills repeat our rules, are weaker than our rules, or are for web services.
- Better material is in three other sources: Superpowers, Trail of Bits Skills, and an STPA skill set. We take five ideas from them, in our own words.
- Each idea that goes into a role answers a real event in this repository or a field defect in the catalogue (principle 19).

## 2. How the review was done

The text of each skill in section 3 was read in full. For section 4, the main skill file was read, in full or in part. No skill was run. So this review compares text. It does not measure if a skill makes an agent better.

| Source | Commit | Licence |
|---|---|---|
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) (`engineering`) | `cda82fc` | Apache 2.0 |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | `c9308d8` | Apache 2.0 |
| [obra/superpowers](https://github.com/obra/superpowers) | `522986d` | MIT |
| [trailofbits/skills](https://github.com/trailofbits/skills) | `c8b8821` | CC BY-SA 4.0 |
| [sandgardenhq/sgai](https://github.com/sandgardenhq/sgai) (`stpa`) | `9efbb7b` | MIT text plus a limit: no competing hosted service |
| [ddunnock/claude-plugins](https://github.com/ddunnock/claude-plugins) (`fmea-analysis`) | `e22db30` | MIT |
| [afel6/afel6-ai-engineering-skills](https://github.com/afel6/afel6-ai-engineering-skills) | `d09cf19` | MIT |

No text was copied from any of them. This matters most for Trail of Bits: CC BY-SA puts conditions on copied text.

## 3. Engineering plugin, skill by skill

| Skill | What we have | Verdict |
|---|---|---|
| `debug` | No role says how to find a cause. | **Useful.** Reproduce, isolate, diagnose, fix. Superpowers has a stricter version, so the role uses that one. |
| `testing-strategy` | Tests before code, seeded defects, fixtures, a CORE test plan. | Weaker than ours. A test pyramid and a list of web component types. It does not ask if a test can fail. |
| `code-review` | `independent-review.md` and `verifier.md`. | Weaker than ours, and in conflict. It reviews style and praises good parts. It needs no test for a finding. Its verdict words are different. |
| `architecture` | `docs/decisions/0000-template.md`. | In conflict. Its ADR has no `Door:` or `Rule:` line. |
| `system-design` | `docs/specs/TEMPLATE.md`. | Weaker than ours. It has no failure modes, stale inputs, or authority limits. |
| `documentation` | ADR-0003, `writing-style.md`. | Already covered. |
| `tech-debt` | Issues and the Auditor. | Not now. There is little code. |
| `standup` | The board and the issues. | Not needed. |
| `deploy-checklist` | Nothing yet. | Separate issue. The skill is for web services. |
| `incident-response` | Nothing yet. | Separate issue. The skill is for web services. |

The plugin also lists ten connectors (for example Slack, Datadog, and PagerDuty). The project needs none of them for this work.

## 4. Other plugins

| Plugin or skill | Useful part | Verdict |
|---|---|---|
| Superpowers: `systematic-debugging`, `test-driven-development`, `verification-before-completion` | Find the cause first. See the test fail. Stop after three failed fixes. | **Use the ideas** (I1, I2, I3). Do not install: it also brings its own planning and branch workflow. |
| Superpowers: `receiving-code-review` | Check a reviewer's proposal before you use it. | **Use the idea** (I4). |
| Trail of Bits: `variant-analysis`, `patching-bugs`, `post-patch-validation` | Search for the same cause in other places. A test must fail on the old code. | **Use the ideas** (I2, I5). |
| Trail of Bits: `mutation-testing`, `property-based-testing` | Tools that find tests that cannot fail, and that test many inputs. | Later. Good candidates for the Rust data plane. They need a tool choice and a task. |
| Trail of Bits: `rust-review` | Checks `unsafe` code, FFI, and panics. | Later, when CORE has more code. |
| Trail of Bits: `dimensional-analysis` | Unit errors. | Not now. The Domain Reviewer checks units. The skill is made for finance contracts. |
| STPA skills (`sgai`) | Four questions about each control action. | **Use the four questions** (I6). Do not adopt the full method: it is a candidate framework (principle 16). |
| `fmea-analysis` | Severity, occurrence, and detection scores. | No. We have no failure-rate data, so the scores would be guesses. |
| Anthropic `pr-review-toolkit` | `silent-failure-hunter`: errors that code hides. | Already covered by step 4 of `independent-review.md`: "a fallback that hides a fault". |
| Anthropic `code-review` | Several agents review one change. | No. It ignores problems that depend on inputs or state. Those are our most dangerous defects. It also uses several Claude agents, not a different company. |
| Anthropic `security-guidance` | Warnings for unsafe web code. | Not now. |
| Anthropic `rust-analyzer-lsp` | Code navigation for Rust. | Optional, for each developer machine. It sets no rules, so it causes no conflict. |
| afel6: `evals-and-testing`, `judge-calibration` | Frozen test sets, paired comparison, checks of a model that acts as a judge. | Later. Read them when the first agent-layer eval starts. |

Found in the plugin directory but not read: finecomb, Senior Engineering Partner, Rust CLI Skills, claude-code-review-council, n360-engineering, and several security audit plugins. A web search did not find the source of the first two. The others were judged from their name and description only [VERIFY].

## 5. Ideas that go into the roles

| ID | Idea | Role | Event that shows the need |
|---|---|---|---|
| I1 | Reproduce, find the cause, then fix | Implementer | No event of its own. It is the base for I2, I4, and I5, which have events. See section 6. |
| I2 | Prove that a test can fail | Implementer, Verifier | [PR #83](https://github.com/oillio/FirstMate/pull/83), M1: a test for CORE-DP-18 passed while a stale depth looked fresh. [PR #97](https://github.com/oillio/FirstMate/pull/97), F2: a check passed only because of the frame order. In [PR #100](https://github.com/oillio/FirstMate/pull/100) both agents did this check without a rule, and it worked. |
| I3 | Look at the design again after three failed fixes, or after three rounds that each find a new case of the same cause | Implementer | Second part: [PR #80](https://github.com/oillio/FirstMate/pull/80), F2, R2, R6, R7, G1, G2. Also this change itself, [PR #152](https://github.com/oillio/FirstMate/pull/152): three reviews found a new gap in one hand-over step, and the fix was to remove the hand-over. First part: no event. See section 6. |
| I4 | Test a reviewer's proposal, also in the opposite case | Implementer, Verifier | [PR #83](https://github.com/oillio/FirstMate/pull/83), N1: the reviewer wrote that its own proposal caused the defect. |
| I5 | Search for the same cause in other places | Implementer, Verifier | [PR #80](https://github.com/oillio/FirstMate/pull/80), F2, R2, R6, R7, G1, G2: ways to hide a file from the transmit guard came up over many rounds. |
| I6 | Five questions for each alarm and output: four from STPA, and one of our own about wrong content | Architect | Field defects SD-02 (never shown), SD-04 (wrong sign of a longitude), SD-05 (alarm when not needed), SD-06 (stops after an update). |
| I7 | An expected result comes from the requirement, not from the code | Verifier | [PR #97](https://github.com/oillio/FirstMate/pull/97), F1: a stored result recorded unsafe behaviour as correct. This idea comes from our own review, not from a plugin. |

## 6. Limits and costs

- I1, and the first part of I3, have no event in this repository. Principle 19 asks for one. They are the weakest additions. Remove them if the skipper wants to apply principle 19 strictly.
- I2 makes a tier R review slower. The reviewer must change code in a local copy and run tests again.
- A role file is only an instruction. CI does not enforce these additions. A mutation-testing tool in CI would enforce I2. That is a separate task.
- The Coordinator, Auditor, and Domain Reviewer roles get no change. No plugin had a useful part for them.
