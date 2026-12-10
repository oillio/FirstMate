# One-time setup

Status: current, 9 Dec 2026. Delete this file, or mark it DONE, when all steps are complete.

Do these steps in order. Part A comes before the first commit.

WARNING: The approval guard (ADR-0010, rule 10) works only after part D. Until part E passes, agent actions look like your actions. Treat every closed `needs:skipper` item as unchecked. Even after part E, the guard stops accidents only. Your own GitHub credentials stay on the Mac, so a determined agent could still use them.

---

## A. Protected files and the first commit (Terminal)

1. Go to the repository:

   ```sh
   cd ~/FirstMate
   ```

2. Unpack the protected files (`.github/`, `.claude/settings.json`, `Makefile`). Then delete the zip:

   ```sh
   unzip -o firstmate-protected-files.zip && rm firstmate-protected-files.zip
   ```

   Use the zip in the repository folder. An earlier copy sent in chat is out of date.

   Then install the git hooks. They add a `Model:` trailer to each agent commit. They need `jq` (`brew install jq` if `make` reports it is missing):

   ```sh
   make hooks
   ```

3. Run the checks:

   ```sh
   make check
   ```

   The output must end with `PASS` and `OK`.

4. Stage all files and check the list:

   ```sh
   git add -A && git status
   ```

   The list must include `.github/`, `.claude/settings.json`, and `Makefile`. It must not include a `.zip` file.

5. Commit and push:

   ```sh
   git commit -m "Add planning skeleton, ADRs 0001-0010, CI"
   git push -u origin main
   ```

## B. GitHub settings (browser)

6. Open **Actions**. Confirm that the `checks` run is green.
   - Check the repository visibility (**Settings → General**). On GitHub Free, rulesets work only on **public** repositories. A private repository needs GitHub Pro for step 7 to have any effect. The project is open-source, so public is the expected setting. Do not push secrets.
7. Open **Settings → Rules → Rulesets → New branch ruleset**. Set the target to `main`. Turn on:
   - Require a pull request before merging, with "Require review from Code Owners".
   - Require status checks to pass. Add `checks`.
   - Block force pushes.
   - Restrict deletions.
   - Put yourself on the bypass list. GitHub does not let an author approve his own pull request. The bypass lets you merge your own changes. Only you have it.

## C. Board setup (Claude Code desktop, as yourself)

8. Give `gh` the project scope:

   ```sh
   gh auth refresh -s project
   ```

9. Open Claude Code desktop on `~/FirstMate`. Write: `Run the task in .agents/prompts/setup-board.md`.
   - It makes the labels, the "First Mate" project, and the issues.
   - It adds `Issue: #N` lines to the proposed ADRs and retires `docs/plan/skipper-todo.md`.
   - It opens a pull request. It does not merge.
   - It stops when a step needs the browser (usually the Status column options).
10. In the project, open **⋯ → Workflows**. Turn on:
    - Auto-add to project (filter: `is:issue,pr is:open`).
    - Item closed → Done.
    - Pull request merged → Done.

    [VERIFY] The workflow names can differ in the current GitHub interface.
11. Review the pull request. To accept ADR-0010, set its `Status:` to `Accepted` in that pull request, then run `make adr-index`. Do the same for ADR-0001, ADR-0003, and ADR-0004 if you agree with them. Merge.

## D. Agent identity

12. Make a second GitHub account for the agents, for example `firstmate-crew`. Use a different email address. [VERIFY] Read the GitHub terms for machine accounts.
13. Invite that account to the repository with **Write** access. Accept the invite. Also add it to the project: **Settings → Manage access**.
14. As that account, make a classic personal access token with the scopes `repo` and `project`.
15. Make the file `~/FirstMate/.claude/settings.local.json`. Git ignores this file. Put the token in it:

    ```json
    { "env": { "GH_TOKEN": "<the token>" } }
    ```

16. Run `gh auth setup-git` one time. [VERIFY] Step 17 confirms that `git push` uses `GH_TOKEN`.
17. In a new Claude Code session, ask it to run `gh api user --jq .login`. The answer must be `firstmate-crew`, not `oillio`.

## E. Test the guard

18. Ask Claude Code to open a test issue with the label `needs:skipper` and then close it. Within about one minute, the `guard-approvals` Action must reopen it, with a comment.
19. Close the same issue yourself. It must stay closed.

If step 18 fails, the identity setup in part D is wrong. Fix it before you trust the board.

## F. Move project knowledge into the repository

Claude Code cannot read claude.ai Projects, their chats, or their memory. Move what agents need.

20. **Zora teardown.** Open the claude.ai Project doc "Zora taredown". Copy all the text. Paste it into `docs/research/zora-teardown.md`. Add one line at the top: `Source: claude.ai Project "First Mate", doc "Zora taredown", moved <date>.`
21. **Guidance summary.** Do the same for `claude/anthropic-guidance-summary.md` into `docs/research/anthropic-guidance-summary.md`.
22. **Earlier design files.** Find `dev-wiki-design.md` and `sailing-wiki-boundary.md` (July 2026 chat "Wiki strategy for sailing app and dev team"). Put them in `docs/research/`. They define the L/M/R tiers and the knowledge-source rules.
23. **Vessel and admin repositories (ADR-0011, ADR-0012).** On GitHub, create two **private** repositories. Leave them empty. Part G builds them.
    - `firstmate-vessel-nala`: the boat configuration, boat decisions, plans, and procedures.
    - `nala-admin`: ownership, flag, customs and VAT, visas, tax, and insurance.

    Do not put boat documents in the public FirstMate repository: they hold prices and personal data.
24. Replace the claude.ai Project "First Mate" docs with one pointer doc: "Source of truth: github.com/oillio/FirstMate (ADR-0003)."
25. Run `make check`. Open a pull request.

## G. Vessel repository, admin repository, Drive, and Sheets (ADR-0011, ADR-0012)

Do all of part G before you move aboard. Do it as one plan, not in phases.

### The plan

There are four stores. Each kind of data has one home.

| Store | Content | Source of truth for |
|---|---|---|
| `firstmate-vessel-nala` (private git) | Particulars, installed equipment, boat decisions, goals, route and plans, procedures, checklists, maintenance schedules, and the indexes of Drive and Sheets | Boat facts, boat decisions, and procedures |
| `nala-admin` (private git) | Ownership entity, flag registration, export and Temporary Admission, VAT, visas and Schengen days, tax residency and domicile, insurance, pet import, crew certificates | Legal and administrative decisions |
| SV Nala Drive folder | Photos, video, and original documents (quotes, orders, invoices, manuals, contracts, scans) | The original files |
| Nala Sheets (Google Sheets) | Trackers: inventory, maintenance log, orders and shipments, and other lists that change often | Tracker data |

The two git repositories are the source of truth. When a Sheet, a Drive file, a claude.ai project, or project memory differs from git, git is correct. Use Google Sheets for trackers, not Claude spreadsheets.

#### Decisions and discussions

- A decision is what the owner decided, or what a signed document or an installed item makes a fact. Decisions go in `knowledge/decisions/`.
- A discussion is not a decision. A recommendation from an agent or a supplier is not a decision. They go in `knowledge/discussions/`, never in `knowledge/decisions/`. Agents can edit or delete them freely.
- A decision is never deleted. A discussion can be deleted at any time.
- An open question that blocks a decision goes in `knowledge/notes/open-items.md`, as a question only. Do not write a proposed answer.
- A procedure, a checklist, or a maintenance schedule goes into git when the owner adopts it. Until then, its status is `Draft`.
- No agent edits a decision in place. A change gets a new record. The new record marks the old one superseded, and the old one moves to `knowledge/decisions/archive/`. Git keeps the history.

#### How the decisions stay small

- Agents read `vessel/` and `knowledge/decisions/INDEX.md` first. The index lists the active decisions only, one line each. Agents open a full record only when they need the reasons.
- Superseded records go to `knowledge/decisions/archive/`. They are out of the index, so they cost no context.
- Consolidation is rare. When one system has more than about 15 active records, an agent writes one record "<system>: consolidated decisions". It supersedes those records. Each fact in it links to its source record. The owner approves it. Then the old records move to `archive/`.

#### Why two repositories

First Mate development needs the boat facts. It does not need the legal and personal material. GitHub gives access for each repository, so two repositories keep that material away from the First Mate agents.

- The agent account (`firstmate-crew`) gets **Write** access to `firstmate-vessel-nala`.
- The agent account gets **no** access to `nala-admin`. The First Mate Claude Code sessions use that account (part D), so they cannot read it.
- [VERIFY] The claude.ai project "Lagoon 46 Purchase" also connects to GitHub as `firstmate-crew`. So it reaches `nala-admin` only through the folder on the Mac (desktop app, "Add folder"), when the Mac is on. If that is not sufficient, connect the claude.ai project to GitHub with your own account. Keep `firstmate-crew` for Claude Code only.

#### Where the work happens

| Work | Tool |
|---|---|
| Daily boat life: schedule, maintenance and upgrade research, inventory, email, calendar, shipments | The claude.ai project "Lagoon 46 Purchase". It works on the phone. It has the Gmail, Calendar, Drive, and Sheets connectors. It runs the shipment tracker task. It commits each new decision to the correct repository. |
| First Mate code and design | Claude Code on the Mac, in the FirstMate repository |
| Large changes to a repository (tools, structure, imports) | Claude Code on the Mac |
| A second opinion from another model | Any tool that reads Markdown. Give it the repository folder, or a copy of the files. |

Project memory in the claude.ai project holds pointers and working state only. It never holds a decision.

### Layout of `firstmate-vessel-nala`

| Folder | Content | Who changes it, and how |
|---|---|---|
| `vessel/` | Particulars, and installed equipment by system | Agents, with a direct commit. Each value has a unit, a status, and a source. Only the owner sets `measured` or `verified-aboard`. |
| `knowledge/decisions/` | One file for each active boat decision. `INDEX.md` (generated): one line for each active decision. `archive/`: superseded records. | Agents, with a direct commit. A change adds a new record. No edit in place. |
| `knowledge/goals.md` | Goals, priorities, trade-off rules, risk tolerance | Agents, with a direct commit. Only what the owner said. |
| `knowledge/plans/` | Route, schedule, projects, budget, and the build and commissioning checklist | Agents, with a direct commit |
| `knowledge/discussions/` | Recommendations, research, trade studies, and discussions. One file for each subject. Not decisions. | Agents, with a direct commit. Free to edit or delete. |
| `knowledge/notes/` | `open-items.md` (open questions and conflicts), and dated notes that are not sorted yet | Agents, with a direct commit |
| `procedures/` | Operational protocols, failure procedures, checklists, and maintenance schedules. One file for each system. | Agents, with a direct commit, after the owner adopts the text |
| `reference/` | Distilled notes from manuals and technical documents. One file for each equipment item: key specifications and settings, maintenance intervals, troubleshooting tables, part numbers. Each fact cites the source ID and page. | Agents, with a direct commit |
| `sources/` | `index.csv` (one line for each original document in Drive: ID, Drive link, SHA-256, type, vendor, date, title) and `text/` (a text copy of each document) | Only `make ingest` |
| `media/index.csv` | One line for each photo or video in Drive: link, date, system, equipment item, what it shows | Agents, with a direct commit |
| `trackers/` | `sheets.csv` (the Sheets, their tabs, and their links) and a dated CSV copy of each tab | Only `make sync` |
| `inbox/` | Files to import. `inbox/exports/` holds knowledge exports. `inbox/trackers/` holds tracker CSV files. | Anybody |
| `upload/` | Original documents that wait for upload to Drive. Git ignores this folder. | Only `make ingest` |
| `tools/` | Ingest, sync, check, and index tools | Pull request |

`reference/` saves agents from reading a full manual each time. A reference note is a document fact with the status `manufacturer-spec`. It is not a decision. For safety work, the original document in Drive is the authority. When a document gets a new revision, write the note again from the new revision.

`procedures/` keeps the numbering plan of the Operational Protocols: one block of ten for each system. For example: `10-lightning.md`, `20-electrical.md`, `80-navigation.md`. Each file has a "Maintenance schedule" section (task, interval, source). The schedule is in git. The record of each completed task is in the maintenance log Sheet.

### Layout of `nala-admin`

It uses the same tools and rules as the vessel repository, with these folders: `knowledge/decisions/`, `knowledge/discussions/`, `knowledge/plans/` (season plan, Schengen and Temporary Admission day counts), `knowledge/notes/`, `sources/`, `inbox/`, `upload/`, `tools/`. It has no `vessel/`, `procedures/`, `reference/`, `media/`, or `trackers/`.

A route plan in the vessel repository can give a limit from `nala-admin`, for example "leave Schengen by <date>". It does not copy the reason.

### G1. Build the repositories and their tools (Claude Code)

26. Clone both private repositories to the Mac. Add both folders in the Claude desktop app ("Add folder"). Approve both folders for the claude.ai project "Lagoon 46 Purchase".
27. Open Claude Code desktop on `firstmate-vessel-nala`. Give it this task:

    > Build the vessel repository for a sailing yacht. It is private. It is the source of truth for the boat configuration and for the owner's decisions, goals, plans, and procedures. Original documents, photos, and video live in a Google Drive folder. Trackers live in Google Sheets. The repository indexes them. Read `SETUP.md` part G in the FirstMate repository (github.com/oillio/FirstMate) for the layout. Use Python with the standard library only, so the tools work offline aboard. Use `pdftotext` when it is installed. If it is not, skip the text copy and list the file.
    >
    > 1. Make the folders in the layout table. Add a `README.md` that explains the layout. Add `upload/` to `.gitignore`.
    > 2. Write `AGENTS.md` with these rules, in ASD-STE100 Simplified Technical English. Make `CLAUDE.md` one line: `@AGENTS.md`.
    >    - When a conversation gives a new decision, goal, plan change, adopted procedure, or boat fact, write it in the correct file in the same session. Commit it directly to `main`. The commit message says what changed and gives the source (a chat and its date, or a source ID).
    >    - A decision is what the owner decided, or what a signed document or an installed item makes a fact. Only decisions go in `knowledge/decisions/`.
    >    - A discussion, a recommendation (from an agent or a supplier), research, and a trade study go in `knowledge/discussions/`. Never treat one as a decision. Never cite one as the source of a value in `vessel/`. You can edit or delete a discussion freely. When the owner decides, write a decision record that links to the discussion.
    >    - Put an open question in `knowledge/notes/open-items.md`, as a question only. Do not write a proposed answer.
    >    - Put a procedure, a checklist, or a maintenance schedule in `procedures/` only after the owner adopts it. Until then, its status is `Draft`.
    >    - Never edit a decision record in place, and never delete one. For a change, write a new record. In it, give the record that it supersedes. In the old record, set the status `Superseded`, add the date and the new record, and move it to `knowledge/decisions/archive/`. Do not delete a value in `vessel/`. Mark it superseded, with the date and the new entry.
    >    - Read `vessel/` and `knowledge/decisions/INDEX.md` first. Open a full decision record only when you need its reasons. Do not read `archive/` unless you need the history.
    >    - When one system has more than about 15 active decision records, propose one record "<system>: consolidated decisions". It supersedes those records. Each fact in it links to its source record. Write it with the status `Proposed`. When the owner approves it, set it `Active` and move the old records to `archive/`.
    >    - Each value in `vessel/` has a unit, a status, and a source ID. Status values: `as-quoted`, `as-ordered`, `manufacturer-spec`, `measured`, `verified-aboard`. Never set `measured` or `verified-aboard`. Only the owner sets them.
    >    - In `reference/`, write only what the document states. Cite the source ID and page for each fact. Do not add advice. If a note and a decision differ, keep both and add the difference to `knowledge/notes/open-items.md`.
    >    - Never write a value that First Mate observed as a fact. Only the owner can copy one into `vessel/`, with the status `measured`.
    >    - Never edit a file in `sources/` or `trackers/`. Only `make ingest` and `make sync` change them.
    >    - When two sources disagree, keep both and add the conflict to `knowledge/notes/open-items.md`. Do not choose one.
    >    - Each kind of data has one home. Decisions, discussions, knowledge, configuration, procedures, and indexes go in git. Original documents, photos, and video go in the SV Nala Drive folder. Binary files, PDFs included, never go in git. Trackers go in the Sheets in `SV Nala/00 Trackers`. Never copy a fact into a second home.
    >    - A safety value, a service or expiry date for safety equipment, and a decision go only in git. If a Sheet shows a different value, git is correct. Add the difference to `knowledge/notes/open-items.md`.
    >    - Legal, ownership, customs, VAT, visa, tax, and insurance material goes in `nala-admin`, not in this repository.
    >    - A Google Doc is not a record. Move its result into git.
    >    - Never store passwords, account numbers, card numbers, or passport numbers.
    >    - Run `make check` before each commit.
    > 3. Write templates:
    >    - A decision record: title, date, system, status (`Proposed`, `Active`, `Superseded`), decision, reasons, options considered, what would change it, supersedes, superseded by, sources. `Proposed` is used only for a consolidation record.
    >    - A particulars table: item, value, unit, status, source, notes.
    >    - An equipment table for each system: item, make and model, quantity, state, source, notes. Equipment states: `considered`, `quoted`, `ordered`, `installed`, `removed`.
    >    - A procedure file: number, title, status (`Draft` or `Adopted`), revision table, system description, routine checks, failure procedures (symptoms, diagnosis, recovery), spares and tools, maintenance schedule (task, interval, source).
    >    - A reference note: equipment item, make and model, source IDs and revisions, key specifications and settings (with units), maintenance intervals, troubleshooting table, part numbers and consumables, warnings. Each line cites its source ID and page.
    > 4. Write `tools/ingest.py` (`make ingest`). For each file in `inbox/`, except `inbox/exports/` and `inbox/trackers/`: compute SHA-256 and skip duplicates. For a photo or a video, do not give an ID. List it, and say: "Upload to `SV Nala/03 Photos & video/<system>`, then add a line to `media/index.csv`." For other files: give an ID `SRC-NNN`. Rename the file `SRC-NNN_YYYY-MM-DD_vendor_title.ext`. Leave out the date or the vendor when it is not known. Write a text copy to `sources/text/<id>.txt` for PDF, DOCX, and XLSX. Add a row to `sources/index.csv` (id, drive_link, sha256, type, system, vendor, date, title, added, notes), with an empty drive_link. Types: quotes, orders, invoices, manuals, specifications, surveys, contracts, other. Move the file to the `upload/` subfolder that matches its Drive folder: manuals and specifications to `upload/01 Manuals & specs/<system>/`, all other types to `upload/02 Build & purchase/`. Print the files that need a type, a system (manuals and specifications only), a vendor, or a date, and print the upload list.
    > 5. Write `tools/sync.py` (`make sync`). For each CSV file in `inbox/trackers/`, find its Sheet and tab in `trackers/sheets.csv`. Move it to `trackers/<sheet>-<tab>.csv`. Write the export date in `trackers/sheets.csv`. The CSV files come from "File, Download, CSV" in Google Sheets, or from an agent that reads the Sheet with the Sheets connector.
    > 6. Write `tools/check.py` (`make check`). It fails when: a status is not in the list; a source ID is not in the index; a number has no unit; a decision record has an empty required field; a `Superseded` record is not in `archive/`, or a record in `archive/` is not `Superseded`; a superseded record does not name the record that superseded it; a procedure file has no status; a reference note has a fact line with no source ID; a line in `media/index.csv` has an empty link, date, or system; a photo, a video, a PDF, or an office document is in git (originals go in Drive); a file is larger than 20 MB; a line looks like a password, an account number, a card number, or a passport number. It gives a warning, not a failure, for a row in `sources/index.csv` with an empty Drive link, so that you can commit before the upload.
    > 7. Write `tools/index.py` (`make index`). It writes `knowledge/decisions/INDEX.md`: one line for each `Active` record (system, title, date, the decision in one sentence, link), sorted by system. It also writes generated sections in `README.md`: key particulars, equipment by system, the number of active decisions for each system (with a flag above 15), the procedure list with status, the reference notes, and the number of open items. `make check` fails when they are out of date.
    > 8. Write unit tests for the tools. Add a GitHub Action that runs `make check`.
    >
    > Done when: `make ingest` files a sample PDF correctly, `make sync` files a sample CSV correctly, `make check` and the tests pass, and you paste the output. Open a pull request. Do not merge.

28. Review the pull request and merge it. This is the one change to the structure that you review in full.
29. Open Claude Code on `nala-admin`. Write:

    > Copy the tools, `AGENTS.md`, templates, tests, and the GitHub Action from `../firstmate-vessel-nala`. Use the `nala-admin` layout in FirstMate `SETUP.md` part G. Remove `vessel/`, `procedures/`, `reference/`, `media/`, and `trackers/`, and the checks and tools for them. Use the ID prefix `ADM-NNN`, not `SRC-NNN`, so that file names in Drive do not collide. Send every upload to `upload/04 Admin/<topic>/`. In `AGENTS.md`, replace the rule about legal material with: "Boat facts, boat decisions, and procedures go in `firstmate-vessel-nala`, not in this repository." Run `make check`. Open a pull request. Do not merge.

    Review the pull request and merge it.

### G2. Set up Drive and Sheets

30. The Drive folder `SV Nala` exists. Your main Google account owns it. It is shared, with edit access, with the Google account of the Drive connector. Make these subfolders:

    | Subfolder | Content | Index in git |
    |---|---|---|
    | `00 Trackers` | All the Sheets | `trackers/sheets.csv` (vessel) |
    | `01 Manuals & specs` | Manuals and specifications, with one subfolder for each system (for example electrical, propulsion, electronics, rigging, plumbing, safety, interior) | `sources/index.csv` (vessel) |
    | `02 Build & purchase` | Purchase agreement, options list, quotes, orders, invoices, contracts, surveys | `sources/index.csv` (vessel) |
    | `03 Photos & video` | Photos and video, with one subfolder for each system | `media/index.csv` (vessel) |
    | `04 Admin` | Insurance, registration, entity, visa, and pet documents | `sources/index.csv` (nala-admin) |

    Each original document has its ID at the start of its file name, for example `SRC-014_2026-07-02_Gulfstream_electrical-quote.pdf`. The ID links the file to its line in the index.

    In Drive for desktop, mark the folder "available offline". Share single files only, never the folder. Photos can show serial numbers, the boat name, and crew.

    The Drive connector can rename, move, or trash only files that it made. So let an agent upload the originals, or rename a file before you upload it yourself.
31. In the claude.ai project "Lagoon 46 Purchase" (it has the Sheets connector), write:

    > Create a Google Sheet named "Nala trackers" in the Drive folder `SV Nala/00 Trackers`. Make these tabs and columns:
    > - Spares, Consumables, Provisioning, Tools: item, part number, fits (the equipment item in the vessel repository), quantity, minimum quantity, location aboard, supplier, notes.
    > - Maintenance log: date, equipment item, procedure section, task, engine hours, done by, parts used, notes.
    > - Orders and shipments: date ordered, supplier, item, order number, carrier, tracking number, ship-to address, status, expected date, notes.
    >
    > Give me the link.

    You can also make the Sheet yourself. The Sheets connector can edit any Sheet that your Google account can edit. The Drive connector can move, rename, or trash only files that it made, so move a Sheet that you made yourself. Mark the Sheet "available offline".
32. Add the Sheet name, its tabs, and its link to `trackers/sheets.csv` in the vessel repository. Commit.
33. If the shipment tracker task keeps its own list, tell it to use the "Orders and shipments" tab. [VERIFY] Read the task prompt first.
34. Keep the service and expiry dates of safety equipment out of the Sheet. Liferaft, flares, fire extinguishers, and EPIRB battery dates go in `vessel/` in git (ADR-0012 rule 8). The Sheet can hold the counts.

### G3. Bring in the documents and media

35. Collect the original documents. The Drive folder `2027 Lagoon 46` is the first source. The agent has read access only, so it copies files out and does not change them. When `SV Nala` is complete, delete `2027 Lagoon 46`. Also collect the purchase agreement, the options list, the quotes and the customisation emails, specifications, manuals, and email attachments. Put boat documents in `inbox/` of `firstmate-vessel-nala`. Put legal and administrative documents (entity formation, power of attorney, registration, visa, insurance) in `inbox/` of `nala-admin`.
36. In Claude Code, in each repository, write: `Run make ingest. Fill in the type, vendor, and date that the tool could not find. Upload each file in upload/ to the matching subfolder of SV Nala, then write its Drive link in sources/index.csv. Commit.` You can upload the files yourself and give the agent the links. Check the list of files that it reports.
    Then, in `firstmate-vessel-nala`, write: `For each manual and technical document in sources/index.csv, write or update a reference note in reference/ from its text copy, as AGENTS.md says. Commit.` Start with the systems that you maintain most often.
37. Upload photos and video to the correct subfolder of `SV Nala/03 Photos & video`. Then, in a session with the Drive connector and the vessel folder, write: `Add a line to media/index.csv for each new file in SV Nala/03 Photos & video. Ask me what a file shows when the name does not say. Commit.`
38. If you already have inventory lists, put them in the Sheet. Then sync the trackers (step 53).

### G4. Export the knowledge (claude.ai project "Lagoon 46 Purchase")

The project can read its earlier chats, its files, and its memory. It can also write to the repository folders on the Mac. So a thread in the project writes each export directly. You do not copy text by hand.

39. In the project chat, write: `Start one thread for each topic in FirstMate SETUP.md step 39. Each thread uses the prompt in step 40.` One topic for each thread keeps the export inside the context limit.

    | Topic | Repository | Format to ask for |
    |---|---|---|
    | Equipment and installation, by system. Split it into two or three threads. | vessel | For each system, a table: item, make and model, quantity, state (considered, quoted, ordered, installed, removed), source, notes |
    | Particulars | vessel | A table: item, value, unit, status (as-quoted, as-ordered, manufacturer-spec), source |
    | Boat decisions and their reasons | vessel | Decision records, in the template of step 27 |
    | Procedures, checklists, and maintenance schedules: the Operational Protocols (sections 10, 20, 80), the maintenance work in the chats, and the Build Request Checklist | vessel | One file for each procedure section, in the procedure template. Keep the text of adopted sections unchanged, with their revision tables. Mark each section `Adopted` or `Draft`. The Build Request Checklist goes to `knowledge/plans/`. |
    | Goals, priorities, and sailing philosophy | vessel | Bullets, in my words where possible: purpose, priorities, trade-off rules, risk tolerance, crew, budget priorities |
    | Route and schedule | vessel | Legs with dates, season and weather limits, alternatives, sources. Give a flag or visa limit only as a date, with no reason. |
    | Photos, video, and inventory lists | vessel | For each file: name, date, system, equipment item, what it shows. For an inventory list: a CSV with the Sheet columns from step 31 |
    | Ownership, flag, export, Temporary Admission, and VAT | admin | Decision records |
    | Visas, Schengen, tax residency, and domicile | admin | Decision records, and a day-count plan |
    | Insurance, pet import, crew certificates, and professional advice | admin | Decision records |
    | Open questions | both | One list for each repository. Questions only, each with its source. |

40. Each thread uses this prompt. Change the topic, the format, and the repository:

    > Make a Markdown file named `export-<topic>.md` about: <topic>. Use all of this project: its files, its memory, and the earlier chats. Search the earlier chats for each system and each decision by name. Rules:
    > - Keep decisions and discussions apart. A decision is what I decided, or what a signed document or an installed item makes a fact. Put decisions under "Decisions". A discussion, research, or a recommendation (from Claude or a supplier) is not a decision. Put it under "Discussions and recommendations", with its source. Keep it short: the options, the main numbers, and the recommendation.
    > - If a question is still open, put it under "Open questions", as a question only.
    > - For each item, give the source: the chat title and date, or the file name and page.
    > - When sources disagree, keep both and mark [CONFLICT]. When you are not sure that I decided it, mark [VERIFY].
    > - Give the latest state. Say what changed and when, for example "was X until <date>".
    > - The project instructions are out of date for some systems. When they differ from a later chat or from memory, mark [CONFLICT]. Do not choose.
    > - For a procedure or a checklist, keep the adopted text. Do not rewrite it.
    > - Do not invent a value. Leave a field empty when no source gives it.
    >
    > Format: <format from the table>. Write the file to `inbox/exports/` in the <repository> folder.

41. After each export, ask in the same thread: `What did you leave out about <topic>?` Search of earlier chats returns parts of chats, so the first pass can miss items.
42. Read each export. Ask yourself: "Is each item under 'Decisions' what I decided, in my words?" Move each item that is not a decision to "Discussions and recommendations".

### G5. Merge the exports (Claude Code, in each repository)

43. Write:

    > Merge the files in `inbox/exports/` into the folders of this repository, as `AGENTS.md` says. Put "Decisions" in `knowledge/decisions/` and "Discussions and recommendations" in `knowledge/discussions/`. Do not put tracker data into git. List the inventory rows for me to put in the Sheet. Keep each source. Link each source document to its `SRC-NNN` ID where you can. Put each [CONFLICT] and [VERIFY] item in `knowledge/notes/open-items.md`. Do not resolve a conflict. Run `make index` and `make check`. Open a pull request for this first import. Do not merge.

44. Review each pull request. Resolve the conflicts yourself, then merge. After this import, agents use direct commits.

### G6. Switch over

45. In the claude.ai project "Lagoon 46 Purchase", replace the project instructions with a short brief: the people, the hard constraints, the working style, and these lines:
    - "Source of truth: `firstmate-vessel-nala` and `nala-admin`. A chat is not a record."
    - "Write each new decision in the correct repository in the same session, as its `AGENTS.md` says. A discussion or a recommendation goes in `knowledge/discussions/`, never in `knowledge/decisions/`."
    - "Project memory holds pointers and working state only."

    Remove the system tables from the brief. They go out of date.
46. Remove decisions from project memory. Keep pointers and working state only.
47. When `sources/index.csv` gives a Drive link for each project file, remove the files from the project.
48. Attach `firstmate-vessel-nala` to the project as a GitHub repository ([Project settings](#project-settings/resources)), so that a thread on the phone can commit when the Mac is off. [VERIFY] Step 17 must pass first.
49. For later boat and sailing-life work, use the project. The agent reads `AGENTS.md` of the correct repository and commits each new decision in the same session.
50. In a tool that cannot write to the repositories (for example another model), end with: `Write the new decisions, plans, procedures, and boat facts from this chat as an export file, with the rules from SETUP.md step 40.` Put the file in `inbox/exports/` and repeat step 43. A direct commit is enough for a small export.
51. New documents (quotes, manuals, invoices) go in `inbox/`, then step 36. A new manual or a new revision also gets a reference note.
52. New photos and video go in Drive, then step 37.
53. Sync the trackers each month and before each passage. In a session with the Sheets connector and the vessel folder, write: `Read each Sheet in trackers/sheets.csv. Write each tab as a CSV in inbox/trackers/. Run make sync. Commit.` You can also download the CSV files yourself.
54. First Mate data is a separate source (ADR-0012 rule 6). It comes later, as summaries or a read-only interface, not as commits to the vessel repository. [STACK]

## After setup

- Your review queue: the **Needs skipper** column, plus the open pull requests that request your review.
- Agents put new work in **Inbox**. You move items to **Ready**.
