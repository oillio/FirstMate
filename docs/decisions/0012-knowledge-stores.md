# ADR-0012: Knowledge stores

Status: Proposed
Date: 2026-12-08
Door: Two-way
Requirements: CORE-DP-02, CORE-DP-12, CORE-DP-13
Depends on: ADR-0003, ADR-0011
Issue: #46
Rule: Do not build a store of sailing books or AI-development articles. Put boat facts, decisions, goals, and plans in the vessel repository, photos and video in the vessel Drive folder, and inventory in the inventory Sheets. Keep safety values in the vessel repository only. Never write a First Mate observation there as a fact.

## Context

Earlier design work (`docs/research/sailing-wiki-boundary.md`, `docs/research/dev-wiki-design.md`) planned two wikis:

- A sailing wiki. The Librarian was to ingest and organize sailing books. The wiki was to power a sailing expert that guides development, and to advise some subsystems at runtime.
- A development wiki for AI-development practices and project decisions.

Facts that change the plan:

- Current models know general seamanship well. COLREGs, anchoring, heavy weather, and passage planning are in the training data many times. A book store adds little that the model does not know. [VERIFY] Test this with Domain Reviewer questions before a spec depends on it.
- The development wiki now exists in another form: `AGENTS.md`, the ADRs, `docs/process/`, and `docs/research/`.
- The knowledge that a model cannot know is the skipper's: why each boat decision was made, the goals and priorities, and the plans. Today it is in a long claude.ai Project. A chat is not a record (ADR-0003).
- First Mate will measure the boat. Its observations change with time and can be wrong. Boat facts from documents and from the skipper are a different kind of data.
- The skipper wants photos and video of the installation. These files are large. Git is a bad store for them. GitHub Free includes 10 GiB of Git LFS storage and 10 GiB of LFS download bandwidth each month. Without a payment method, pushes of new LFS files stop when the storage is full (GitHub Docs, "Git Large File Storage billing", checked 2026-12-09). Older GitHub documents give 1 GiB. Check the quota of the account in Settings, Billing. Video fills either quota quickly.
- Inventory (spares, consumables, provisioning, locker locations) changes often. People edit it on a phone, sort it, and filter it. A spreadsheet does this better than Markdown in git.

## Options

### Option A: two curated wikis (the earlier plan)

- Advantages: one place for seamanship advice, with provenance. The Librarian has a clear job.
- Disadvantages: large curation effort. Most of the content repeats model knowledge. Copyright limits the content.
- Risks: a paraphrased store can be wrong in a way that looks correct. That is Silent Drift in the knowledge layer.

### Option B: no book stores; a vessel repository for the skipper's knowledge

- Advantages: effort goes to knowledge that only the skipper has. Official sources are added only when a real gap is found.
- Disadvantages: no single place for general seamanship. The Domain Reviewer depends on model knowledge and on sources it finds.
- Risks: a model gap is found late. The rule "add a source when a review finds a gap" reduces this.

### Option C: keep the knowledge in claude.ai Projects

- Advantages: no work.
- Disadvantages: agents in Claude Code and other tools cannot read it. No history. No review. Against ADR-0003.

## Decision

Option B, with these rules.

1. **No book stores.** Agents do not ingest sailing books or AI-development articles. General knowledge comes from the model.
2. **Add a source only for a gap.** When a review finds a wrong or uncited fact that a requirement or a spec needs, add the official source: a regulation, a standard, or a manufacturer manual. A source for one boat goes in the vessel repository. A general source goes in `docs/research/` with its origin and date.
3. **The Librarian is a clerk.** It keeps the docs, the ADR index, and the traceability of this repository current. It does not write seamanship content.
4. **The vessel repository (ADR-0011) holds the skipper's knowledge** and the boat facts. It has two zones:
   - *Knowledge*: decisions and their reasons, goals and priorities, plans, the route, and notes. Agents add to it in the same session that they learn a fact, with a direct commit and a cited source. Git history is the record.
   - *Configuration*: particulars and installed equipment. Each value has a unit, a status (ADR-0011 rule 4), and a source. Only the skipper sets the status `measured` or `verified-aboard`.
5. **No First Mate subsystem reads the knowledge zone at runtime.** It is context for people and for development, not an input to detection or alarms.
6. **First Mate observations are a separate data source.** First Mate does not write into the vessel repository. Readers get its data from summaries or a read-only interface [STACK]. Each value keeps its provenance and age (CORE-DP-02). The skipper can copy an observation into the configuration zone, with the status `measured` and a source line that names the observation.
7. **Each kind of data has one home.** Do not keep the same fact in two homes.
   - *Vessel repository (git)*: knowledge, configuration, the source index, a media index, and dated copies of the inventory.
   - *Vessel Drive folder*: photos, video, and large scans. Each file has one line in the media index in git: link, date, system, equipment item, and what it shows.
   - *Inventory Sheets (Google Sheets)*: spares, consumables, provisioning, and locker locations. The Sheets are the source of truth for inventory. A sync step writes a dated CSV copy into git. Nobody edits the copy.
   - *Google Docs*: not a record. Use a Doc only for a shared draft. Move the result into git.
8. **Safety values stay in git.** A safety value (CORE-DP-12), a service or expiry date for safety equipment, and a decision go only in the vessel repository. If a Sheet shows a different value, the vessel repository is correct. The difference goes on the open-items list.

## Consequences

- `docs/research/sailing-wiki-boundary.md` and `docs/research/dev-wiki-design.md` are superseded in part. Their tier ideas (L, M, R) stay candidates in `docs/process/development-process.md`.
- `SETUP.md` part G builds the vessel repository and its tools, and moves the knowledge from the commissioning Project into it.
- The configuration zone is Markdown until ADR-0005 and the profile format (ADR-0011 rule 6). When First Mate loads the profile by machine, changes to safety values (CORE-DP-12) need a gate stronger than a direct commit. A private repository on GitHub Free has no branch rules. Decide the gate before First Mate loads the profile.
- Drive and the Sheets need internet. Mark the vessel Drive folder and the Sheets "available offline" before a passage. Git works offline.
- No check runs on a Sheet edit, and Sheet history is weaker than git history. That is acceptable for inventory only. Rule 8 keeps safety values out of the Sheets.
- The Google Drive connector can rename, move, share, or trash only files that it made. The Google Sheets connector can edit any Sheet that the skipper's Google account can edit (Claude support, "Use Google Workspace connectors", checked 2026-12-09). So an agent can update the inventory Sheet even if the skipper made it.
- Easier: the reasons for boat decisions survive, and any agent with the folder can read and add to them. Photos and inventory are easy to use from a phone.
- Harder: the Domain Reviewer must say where a fact came from, because there is no curated store to cite.

## Review

- Independent reviewer (model and date):
- Findings and responses:
