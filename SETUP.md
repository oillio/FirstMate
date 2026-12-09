# One-time setup

Status: current, 8 Dec 2026. Delete this file, or mark it DONE, when all steps are complete.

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
23. **Vessel repository (ADR-0011, ADR-0012).** On GitHub, create a **private** repository, for example `firstmate-vessel-<boat>`. Leave it empty. Part G builds it. Do not put boat documents in the public FirstMate repository: they hold prices and personal data.
24. Replace the claude.ai Project "First Mate" docs with one pointer doc: "Source of truth: github.com/oillio/FirstMate (ADR-0003)."
25. Run `make check`. Open a pull request.

## G. Vessel repository (ADR-0011, ADR-0012)

The vessel repository becomes the source of truth for two things:

- The boat configuration: particulars (LOA, beam, draft, air draft, displacement, tanks) and the installed equipment.
- The skipper's knowledge: why each decision was made, goals and priorities, the planned route, and other plans.

Two Google stores support it (ADR-0012 rules 7 and 8). Photos and video go in the vessel Drive folder, with an index in git. Inventory goes in the inventory Sheets, with dated copies in git. Each kind of data has one home. Safety values stay in git.

It replaces the long claude.ai commissioning Project as the record. It is private. Nothing from it goes into this public repository. First Mate observations do not go into it (ADR-0012 rule 6).

Part G has six steps: build the repository and its tools, set up Drive and Sheets, bring in the documents and media, export the knowledge from the commissioning Project, merge the exports, and switch over.

### Layout

| Folder | Content | Who changes it, and how |
|---|---|---|
| `vessel/` | Particulars, and installed equipment by system | Agents, with a direct commit. Each value has a unit, a status, and a source. Only the skipper sets `measured` or `verified-aboard`. |
| `knowledge/decisions/` | One file for each boat decision | Agents, with a direct commit |
| `knowledge/goals.md` | Goals, priorities, trade-off rules, risk tolerance | Agents, with a direct commit. Only what the skipper said. |
| `knowledge/plans/` | Route, schedule, projects, budget | Agents, with a direct commit |
| `knowledge/notes/` | Dated notes not sorted yet, open items, conflicts | Agents, with a direct commit |
| `sources/` | Original documents, never edited, with a generated index and text copies | Only `make ingest` |
| `media/index.csv` | One line for each photo or video in the vessel Drive folder: link, date, system, equipment item, what it shows | Agents, with a direct commit |
| `inventory/` | `sheets.csv` (the list of inventory Sheets and their links) and dated CSV copies of each Sheet | Only `make sync` |
| `inbox/` | Files to import | Anybody |
| `tools/` | Ingest, sync, check, and index tools | Pull request |

| Google store | Content | Who changes it |
|---|---|---|
| Vessel Drive folder | Photos, video, and large scans, in one subfolder for each system | You, and agents with the Drive connector |
| Inventory Sheets | Spares, consumables, provisioning, locker locations | You, crew, and agents with the Sheets connector |

The light path is the direct commit. Git history is the record, so nothing is lost. A private repository on GitHub Free has no branch rules, so `make check` and the history are the only controls. That is acceptable while First Mate does not load this data. ADR-0012 says to decide a stronger gate before it does.

### G1. Build the repository and its tools (Claude Code, in the vessel repository)

26. Clone the private repository from step 23 to your Mac. Open Claude Code desktop on it. Also add the folder in the Claude desktop app ("Add folder"), so that later chats can read and write it.
27. Give Claude Code this task:

    > Build the vessel repository for a sailing yacht. It is private. It is the source of truth for the boat configuration and for the owner's decisions, goals, and plans. Photos and video live in a Google Drive folder, and inventory lives in Google Sheets. The repository indexes them. Read `SETUP.md` part G in the public FirstMate repository (github.com/oillio/FirstMate) for the layout. Use Python with the standard library only, so the tools work offline aboard. Use `pdftotext` when it is installed. If it is not, skip the text copy and list the file.
    >
    > 1. Make the folders in the layout table. Add a `README.md` that explains the layout.
    > 2. Write `AGENTS.md` with these rules, in ASD-STE100 Simplified Technical English. Make `CLAUDE.md` one line: `@AGENTS.md`.
    >    - When a conversation gives a new decision, goal, plan change, or boat fact, write it in the correct file in the same session. Commit it directly to `main`. The commit message says what changed and gives the source (a chat and its date, or a document).
    >    - Record only what the owner said or decided, or what a document states. Your own suggestion is not a decision. Put an unconfirmed item under "Suggested, not decided", or mark it [VERIFY].
    >    - Do not delete a decision or a value. Mark it superseded, and give the date and the new entry.
    >    - Each value in `vessel/` has a unit, a status, and a source ID. Status values: `as-quoted`, `as-ordered`, `manufacturer-spec`, `measured`, `verified-aboard`. Never set `measured` or `verified-aboard`. Only the owner sets them.
    >    - Never write a value that First Mate observed as a fact. Only the owner can copy one into `vessel/`, with the status `measured`.
    >    - Never edit a file in `sources/`. Only `make ingest` adds files there.
    >    - When two sources disagree, keep both and add the conflict to `knowledge/notes/open-items.md`. Do not choose one.
    >    - Each kind of data has one home. Knowledge and configuration go in git. Photos and video go in the vessel Drive folder, with one line in `media/index.csv`. Inventory goes in the inventory Sheets. Never copy a fact into a second home.
    >    - A safety value, a service or expiry date for safety equipment, and a decision go only in git. If a Sheet shows a different value, git is correct. Add the difference to `knowledge/notes/open-items.md`.
    >    - Never edit a file in `inventory/`. Change the Sheet, then run the sync.
    >    - A Google Doc is not a record. Move its result into git.
    >    - Never store passwords, account numbers, or card numbers.
    >    - Run `make check` before each commit.
    > 3. Write templates: a decision record (title, date, status, decision, reasons, options considered, what would change it, sources), a particulars table (item, value, unit, status, source, notes), and an equipment table for each system (item, make and model, quantity, state, source, notes). Equipment states: `considered`, `quoted`, `ordered`, `installed`, `removed`.
    > 4. Write `tools/ingest.py` (`make ingest`). For each file in `inbox/`, except `inbox/exports/`: compute SHA-256 and skip duplicates. Give it an ID `SRC-NNN`. Move it to `sources/<type>/`. Types: quotes, orders, invoices, manuals, specifications, surveys, other. Do not move photos or video into git. List them, and say: "Upload to the vessel Drive folder, then add a line to `media/index.csv`." Rename it `YYYY-MM-DD_vendor_title.ext` when the date and the vendor are known, else keep the name. Add a row to `sources/index.csv` (id, file, sha256, type, vendor, date, title, added, notes). Write a text copy to `sources/text/<id>.txt` for PDF, DOCX, and XLSX. Print the files that need a type, a vendor, or a date.
    > 5. Write `tools/sync.py` (`make sync`). For each CSV file in `inbox/inventory/`, find its Sheet and tab in `inventory/sheets.csv`. Move it to `inventory/<sheet>-<tab>.csv`. Write the export date in `inventory/sheets.csv`. The CSV files come from "File, Download, CSV" in Google Sheets, or from an agent that reads the Sheet with the Sheets connector.
    > 6. Write `tools/check.py` (`make check`). It fails when a status is not in the list, a source ID is not in the index, a number has no unit, a decision record has an empty required field, a file in `sources/` has a hash that differs from the index, a line in `media/index.csv` has an empty link, date, or system, a video file or a file larger than 20 MB is in the repository, or a line looks like a password, an account number, or a card number.
    > 7. Write `tools/index.py` (`make index`). It writes generated sections in `README.md`: key particulars, equipment by system, the decision list, and the number of open items. `make check` fails when they are out of date.
    > 8. Write unit tests for the tools. Add a GitHub Action that runs `make check`.
    >
    > Done when: `make ingest` files a sample PDF correctly, `make sync` files a sample CSV correctly, `make check` and the tests pass, and you paste the output. Open a pull request. Do not merge.

28. Review the pull request and merge it. This is the one change to the structure that you review in full.

### G2. Set up Drive and Sheets

29. In Google Drive, make a private folder for the boat. Make one subfolder for each system, for example electrical, propulsion, electronics, rigging, plumbing, and safety. In Drive for desktop, mark the folder "available offline". Share single files only, never the folder. Photos can show serial numbers, the boat name, and crew.
30. In a Claude session with the Google Sheets connector, write:

    > Create a Google Sheet named "<boat> inventory". Make these tabs: Spares, Consumables, Provisioning, Tools. Columns: item, part number, fits (the equipment item in the vessel repository), quantity, minimum quantity, location aboard, supplier, notes. Put it in the vessel Drive folder. Give me the link.

    You can also make the Sheet yourself. The Sheets connector can edit any Sheet that your Google account can edit. The Drive connector can move, rename, or trash only files that it made, so move a Sheet that you made yourself. Mark the Sheet "available offline".
31. Add the Sheet name, its tabs, and its link to `inventory/sheets.csv` in the vessel repository. Commit.
32. Keep the service and expiry dates of safety equipment out of the Sheet. Liferaft, flares, fire extinguishers, and EPIRB battery dates go in `vessel/` in git (ADR-0012 rule 8). The Sheet can hold the counts.

### G3. Bring in the documents and media

33. Download the files from the commissioning Project: quotes, the purchase order, the options list, specifications, and manuals. Add the attachments from email. Put them all in `inbox/`.
34. In Claude Code, write: `Run make ingest. Fill in the type, vendor, and date that the tool could not find. Commit.` Check the list of files that it reports.
35. Upload photos and video to the correct system subfolder in Drive. Then, in a session with the Drive connector and the vessel folder, write: `Add a line to media/index.csv for each new file in the vessel Drive folder. Ask me what a file shows when the name does not say. Commit.`
36. If you already have inventory lists, put them in the Sheet. Then run the sync (step 46).

### G4. Export the knowledge from the commissioning Project (claude.ai)

37. In the commissioning Project, start a new chat for each topic in the table. One topic for each chat keeps the export inside the context limit. Split a big topic, for example equipment, into two or three chats.

    | Topic | Format to ask for |
    |---|---|
    | Equipment and installation, by system | For each system, a table: item, make and model, quantity, state (considered, quoted, ordered, installed, removed), quote or source, notes |
    | Particulars | A table: item, value, unit, status (as-quoted, as-ordered, manufacturer-spec), source |
    | Decisions and their reasons | For each decision: title, date, decision, reasons, options considered, what would change it, source |
    | Goals, priorities, and sailing philosophy | Bullets, in my words where possible: purpose, priorities, trade-off rules, risk tolerance, crew, budget priorities |
    | Route and schedule | Legs with dates, season and weather limits, flag and visa limits, alternatives, sources |
    | Open questions and planned work | A list, with the source of each item |
    | Photos, video, and inventory lists in this Project | For each file: name, date, system, equipment item, what it shows. For an inventory list: a CSV with the Sheet columns from step 30 |

    Use this prompt. Change the topic and the format:

    > Make a Markdown file named `export-<topic>.md` about: <topic>. Use all of this Project: its files, its memory, and the past chats. Search the past chats for each system and each decision by name. Rules:
    > - Record only what I said or decided, or what a document states. A suggestion from Claude is not a decision. If I did not confirm it, put it under "Suggested, not decided".
    > - For each item, give the source: the chat title and date, or the file name and page.
    > - When sources disagree, keep both and mark [CONFLICT]. When you are not sure, mark [VERIFY].
    > - Give the latest state. Say what changed and when, for example "was X until <date>".
    > - Do not invent a value. Leave a field empty when no source gives it.
    >
    > Format: <format from the table>.

38. After each export, ask: `What did you leave out about <topic>?` Past-chat search returns parts of chats, so the first pass can miss items.
39. Read each export. Ask yourself: "Is this what I decided, in my words?" Download it into `inbox/exports/`.

### G5. Merge the exports (Claude Code, in the vessel repository)

40. Write:

    > Merge the files in `inbox/exports/` into `vessel/`, `knowledge/`, and `media/index.csv`, as `AGENTS.md` says. Do not put inventory into git. List the inventory rows for me to put in the Sheet. Keep each source. Link each source document to its `SRC-NNN` ID where you can. Put each [CONFLICT] and [VERIFY] item in `knowledge/notes/open-items.md`. Do not resolve a conflict. Run `make index` and `make check`. Open a pull request for this first import. Do not merge.

41. Review the pull request. Resolve the conflicts yourself, then merge. After this import, agents use direct commits.

### G6. Switch over

42. In the commissioning Project, replace the docs with one pointer doc: "Source of truth: the private vessel repository. A chat is not a record." If you want the Project to keep context, add read-only copies of `knowledge/goals.md` and the decision list, each marked with the commit it came from (ADR-0003).
43. For later boat and sailing-life conversations, use a Claude session that has the vessel folder connected (Claude desktop app, "Add folder"). The agent reads `AGENTS.md` and writes new decisions, goals, and plan changes in the same session. This is the light path: it works like Project memory, but with history.
44. In a chat without the folder, end with: `Write the new decisions, goals, plans, and boat facts from this chat as an export file, with the rules from SETUP.md step 37.` Put the file in `inbox/exports/` and repeat step 40. A direct commit is enough for a small export.
45. New documents (quotes, manuals, invoices) go in `inbox/`, then `make ingest`. New photos and video go in Drive, then step 35.
46. Sync the inventory each month and before each passage. In a session with the Sheets connector and the vessel folder, write: `Read each Sheet in inventory/sheets.csv. Write each tab as a CSV in inbox/inventory/. Run make sync. Commit.` You can also download the CSV files yourself.
47. First Mate data is a separate source (ADR-0012 rule 6). It comes later, as summaries or a read-only interface, not as commits to this repository. [STACK]

## After setup

- Your review queue: the **Needs skipper** column, plus the open pull requests that request your review.
- Agents put new work in **Inbox**. You move items to **Ready**.
