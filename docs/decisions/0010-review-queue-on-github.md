# ADR-0010: Review queue and task board on GitHub

Status: Accepted
Date: 2026-11-21
Door: Two-way
Requirements: none
Depends on: ADR-0001, ADR-0003, ADR-0004
Issue: #32
Rule: Track tasks and approvals on the GitHub Project board. Close an issue with the label needs:skipper only when the skipper answered it, and link the answer.

## Context

The skipper is the only human gate. Agents make tasks, findings, and decisions faster than one person can track them in a Markdown list. The skipper needs one queue that shows what waits for him: decisions, approvals, and reviews.

The queue must work with every agent (ADR-0004). It must not become a second source of truth (ADR-0003). An agent must not be able to make an item look approved when the skipper did not approve it.

## Options

### Option A: ADR folders by status (`proposed/`, `accepted/`)

- Advantages: easy to see at a glance.
- Disadvantages: acceptance moves the file and breaks links. Five statuses need five folders. Status is stored two times and can disagree. Covers ADRs only, not tasks.

### Option B: GitHub Issues, Pull Requests, and a GitHub Projects board

- Advantages: every agent can use the `gh` command. Issues link to PRs and ADRs. A merge moves the card. No new tool to integrate.
- Disadvantages: needs internet. A board column is not a permission: anyone with write access can move a card.

### Option C: an external board (Linear, Trello, Notion)

- Advantages: better board features.
- Disadvantages: each agent needs its own connector. A second source of truth. Another vendor.

## Decision

Option B, with these rules.

**ADRs**

1. ADR files stay in one folder. The `Status:` line is the only record of status.
2. A proposed ADR is a pull request with the label `type:adr`. Merging the PR that sets `Status: Accepted` is the acceptance.
3. The ADR pull request is the board card of the ADR. A separate issue is not necessary. (Until 13 Dec 2026, each Proposed ADR had an `Issue: #N` line. Existing lines stay as links.)
4. A tool generates the ADR index in `docs/decisions/README.md` from the ADR files. CI fails if the index is out of date.

**Board**

5. Columns: Inbox, Needs skipper, Ready, In progress, In review, Done.
6. Labels: `type:task`, `type:adr`, `type:approval`, `type:aboard`, `needs:skipper`, `source:agent`, `audit:finding`, `tier:L`, `tier:M`, `tier:R`. The agent work queue (`AGENTS.md` section 6) adds four groups: who (`agent:claude`, `agent:chatgpt`, `agent:grok`, `agent:any`), model (`model:opus`, `model:sonnet`, `model:fable`), role (`role:<role file name>`), and state (`ready`, `claimed`, `in-review`, `final-review`). `AGENTS.md` section 6 is the full list. The Ready, In progress, and In review columns follow the state labels.
7. Agents can open issues and put them in Inbox or Needs skipper. An agent closes a `needs:skipper` issue only when the skipper answered it, and links the answer.
8. `docs/plan/skipper-todo.md` is retired and deleted (13 Dec 2026). The board is the one list.

**Enforcement**

9. The board is a view, not a gate. The gates are the branch ruleset and the required CI checks (`checks`, `adr-approval`). Agents merge after the review in `AGENTS.md` section 5. An ADR acceptance needs the skipper's LGTM.
10. A scheduled merge audit checks each merge after the fact. It opens an issue with the label `audit:finding` for each problem. The skipper sees only the findings.
11. Agents use a separate machine account with write access. The skipper uses his own account. The check `adr-approval` accepts an LGTM only from the skipper's account. [VERIFY] Confirm that the GitHub terms allow one machine account per person.

Until 13 Dec 2026, only the skipper merged, and a GitHub Action reopened a `needs:skipper` issue that an agent closed. That design is deferred in ADR-0013.

## Consequences

- Agents need `gh` and a token for the machine account.
- The review queue is the "Needs skipper" column, the open PRs with the label `type:adr`, and the issues with the label `audit:finding`.
- All agents share the machine account. So the role and the model of an independent review are a claim that nothing verifies. The skipper accepts this in the planning phase.
- Work aboard with no internet uses the local clone. Board updates wait for a connection.

## Review

- Independent reviewer (model and date): none. The skipper's LGTM replaces the independent review (AGENTS.md section 5).
- Skipper decision: Dan, project chat, 2026-12-15 ("Approve ADR 10, 11, 12"). The skipper's LGTM on the pull request is the acceptance.
- Findings and responses: none.
