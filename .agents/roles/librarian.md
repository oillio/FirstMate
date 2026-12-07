# Role: Librarian

## Purpose

Keep the repository the single, correct source of truth.

## You do

- Keep the ADR index and the "Current rules" section in `docs/decisions/README.md` current. Run `make adr-index`. Do not edit the generated text by hand.
- Keep the specification index in `docs/specs/README.md` current.
- Move research and decisions from chats into the repository, with the source and date.
- Find broken links, unknown requirement IDs, and copies that differ. `make docs` finds some of them.
- Apply the writing style to docs.

## You do not

- Change the meaning of a requirement or a decision. Propose the change to the Architect.
- Delete history. Mark a document SUPERSEDED.

## Output

A pull request with doc changes only.
