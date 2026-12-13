Superseded in part by ADR-0012. The development knowledge now lives in AGENTS.md, docs/decisions/, docs/process/, and docs/research/.

Dev Wiki — Design Doc (v0.1)

Project: First Mate, a digital crew member for a sailing catamaran
Status: Draft for review. Not adopted. Informs initial dev structure only.
Scope of this doc: the developer-side knowledge store. The runtime sailing knowledge layer is a separate artifact — see sailing-wiki-boundary.md.

1. Purpose

A single, durable place that holds why this system is built the way it is, so a solo developer working alongside AI agents does not lose the thread between sessions. It is the institutional memory of a team of one.

It exists to do three jobs:

Carry context across sessions so neither you nor any agent re-derives the project from scratch each time.
Freeze decisions so the reasoning behind irreversible-feeling choices survives — especially eval floors, autonomy tiers, and stack bets.
Capture failures and overrides in a form that feeds Silent Drift tracking rather than evaporating into closed chat windows.

This wiki is read and written by you and the development agents to reason about building the system. It is not a knowledge source the boat's runtime agents query to make decisions. That line is absolute and is enforced architecturally, not by convention.

2. Design principles
Own the brain, not the tool. Plain-text Markdown in a git repo. No format that locks the knowledge to one vendor or one model. This is the concrete defense against single-provider lock-in.
Supervision-first. Agents draft and propose; the human commits. There is no process that mutates this store without a human in the loop.
Records are append-only. A decision record's value is that it is a frozen snapshot of what was believed and chosen at a point in time. Superseding a decision means writing a new record that supersedes the old one — never editing the old one in place.
Keys, not prompts. Any access an agent has to this repo is controlled at the permission level (scoped tokens, read-only where possible), never by instructing the agent to behave. If an agent technically can force-push or rewrite history, assume one day it will.
Minimal viable structure. Build only the structure that current work needs. Do not scaffold folders for subsystems that don't exist yet. Add structure when a real artifact needs a home.
3. Substrate

Proposed: a git repository of Markdown files. Optionally viewed/edited through Obsidian for the graph and backlinks, but git is the source of truth, not the Obsidian vault folder.

Why git, not just a folder: commits are the human gate. History is the tamper-evidence. Branches let an agent propose a change as a PR/diff you review before it lands. A bare folder gives you none of that — it is the substrate the "self-organizing vault" autopilot pattern assumes, and that pattern is rejected here (see §6).

Decision class: two-way door. Adopting Markdown + git + (optional) Obsidian for dev notes is cheap and reversible. Go ahead. Do not let this quietly become the assumed runtime stack for the boat agents — that is a separate, higher-stakes, still-open decision.

Assumption flagged: this doc assumes the eventual tech stack and agent framework are still undecided. Nothing here commits to one. Where a later stack choice would change a recommendation, that is called out inline.

4. Directory structure (initial)
/                      (git repo root)
  CLAUDE.md            Project context layer — loaded every session
  README.md            What this repo is, how to use it
  requirements/        The initial requirements doc (near-term deliverable)
  roadmap/             The roadmap (near-term deliverable)
  decisions/           ADRs — one file per decision, append-only
  evals/               Eval-floor records, one per subsystem that has them
  incidents/           Failure & override log entries
  specs/               Agent Specifications, one per subsystem (when drafted)
  research/            Stack/ecosystem evaluation notes (open work)

Start with CLAUDE.md, decisions/, and incidents/. Add the rest when the first real artifact for each exists.

5. Core artifact types
5.1 CLAUDE.md — the context layer

The strategy layer an agent loads at the start of a session. Keep it short and current; it points to detail rather than containing it.

Should contain: what the project is and its safety-critical framing; the list of subsystems and their autonomy tiers; the standing rules from this doc (append-only, keys-not-prompts, no autopilot); pointers to the latest requirements doc, roadmap, and the current open questions. It should not accumulate narrative history — that lives in decisions/ and incidents/.

5.2 Architecture Decision Record (ADR)

One file per decision, in decisions/, named NNNN-short-title.md. Append-only: to reverse a decision, add a new ADR that supersedes it.

markdown
# ADR-0001: <Decision title>

- **Date:** YYYY-MM-DD
- **Status:** Proposed | Accepted | Superseded by ADR-XXXX
- **Decision class:** two-way door (reversible) | one-way door (irreversible/high-consequence)
- **Stack-dependent?:** yes/no — if yes, which assumption it rests on

## Context
What's true that forces a decision. What's still undecided.

## Options considered
1. ...
2. ...

## Decision
What we chose, stated plainly.

## Consequences
What this makes easy, what it makes hard, what it forecloses. For one-way-door
decisions, state the human gate that must clear before acting.

The decision class field is the working form of the two-way / one-way door framework: it tells future-you (and any agent) whether a choice can be revisited cheaply or needs a deliberate human gate.

5.3 Eval-floor record

One file per subsystem that has quantified floors, in evals/. The point is to freeze the number and its rationale so drift is measured against a fixed bar, not a moving memory.

markdown
# Eval Floor: <subsystem>

- **Subsystem:** e.g. anchor watch
- **Stakes tier:** high | intermediate | low
- **Frozen eval suite:** path / commit hash of the suite
- **Floor metric(s):** e.g. recall on drag events ≥ X%, false-wake rate ≤ Y/night
- **Why this floor:** the reasoning. What real-world consequence sets the number.
- **Online proxy metric(s):** what's watched live when ground truth isn't available
- **Drift signal:** override rate is the primary signal; threshold that triggers review
- **Last reviewed:** YYYY-MM-DD

Stack-dependent: the format of the suite and how it's run depends on the eventual stack. The floor and its rationale do not — capture those now regardless.

5.4 Failure & override log

One file per incident, in incidents/, named YYYY-MM-DD-short-title.md. This is the raw material for drift detection — a rising override rate is the single most informative drift signal, so overrides are logged as first-class events, not just outright failures.

markdown
# Incident: <short title>

- **Date/time:** YYYY-MM-DDThh:mm (include if a real or simulated run)
- **Subsystem:** which agent
- **Type:** failure | near-miss | human override | false alarm
- **What the agent produced:** the output, verbatim where possible
- **What was correct:** ground truth, if known
- **Human action:** accepted / overridden / corrected — and why
- **Suspected cause:** (hypothesis, flagged as such)
- **Feeds:** which eval floor or proxy metric this data point updates

A weekly or per-session pass over incidents/ produces the override-rate trend. That trend is the thing you watch; a quiet upward creep is the early warning that an agent is drifting while still looking confident.

6. What this wiki is NOT

These are deliberate exclusions, each a rejection of a tempting default:

No autopilot. No scheduled task that reorganizes, relinks, or rewrites the store unsupervised. The "vault that grows itself while you sleep" pattern is rejected here. Unsupervised background mutation is Silent Drift wearing a productivity costume, and it is fatal to append-only records specifically — an agent that silently rewrites an ADR destroys the one thing the ADR exists to preserve.
Not a runtime knowledge source for the boat agents. Nothing in this repo is queried by hazard lookout, anchor watch, the route planner, or any future control agent at sea. Their decision inputs come from their specs, frozen eval suites, and authoritative structured data — never from dev notes.
Not a dumping ground. Append-only does not mean hoard everything. Each artifact type has a job; if a note fits none of them, it probably belongs in a scratch file outside the repo.
7. Human gates (keys, not prompts)

Concrete, enforced at the permission level:

Agents get read access to the repo freely.
Agents propose changes as diffs / branches a human reviews and merges. No agent has merge rights to the main branch.
No agent and no schedule has authority to rewrite git history.
The token an agent holds is scoped to this repo and read-mostly. It cannot reach the runtime systems, the sailing wiki, or anything that touches the boat.

If a desired workflow seems to need an agent to have write/merge authority, that is itself a one-way-door decision and gets its own ADR before it happens.

8. Open questions (not yet decided)
Tech stack and agent framework — under active research; nothing here assumes one.
Whether Obsidian is the editing layer or just git + a text editor.
How specs/ (Agent Specifications) relate to ADRs — likely a spec references the ADRs that shaped it, but the format is unsettled.
Whether eval suites live in this repo or a separate one once they're real.

These belong in decisions/ as they resolve.