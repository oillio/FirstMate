#!/usr/bin/env python3
"""CI check "adr-approval". Standard library only.

An ADR acceptance needs the skipper's LGTM (AGENTS.md hard rules 6 and 9).
This check fails a pull request when all of these are true:

  1. The pull request changes a protected file. Protected files:
     - an ADR whose status changes to Accepted, or a new ADR with the status Accepted;
     - an ADR that was Accepted before the change (an edit, a move, or a delete,
       for example a compaction);
     - the files of this check: this script and its workflow;
     - the files of the transmit guard (ADR-0002): its script, allowlist, and workflow;
     - runtime code: any file in src/ (hard rule 9, until a later ADR changes it).
  2. The skipper has no valid LGTM on the pull request.

A valid LGTM is a review by the skipper account (matched by its numeric user ID,
never by name) on the current head commit, that is:
  - an "Approve" review, or
  - a review of any other kind, except "Request changes", whose text starts with "LGTM".
The latest review of the skipper on the head commit decides. A later push, also a merge
of main into the branch, needs a new LGTM. A later review without LGTM replaces the LGTM.
A pull request comment does not count. A review by the agent account never counts.

Inputs (environment): BASE_SHA, HEAD_SHA, PR_NUMBER, REPO (owner/name),
SKIPPER_ID (numeric user ID), GITHUB_TOKEN. Run from the repository root,
with the full history fetched. The workflow runs this script from the base
commit, not from the pull request, so a pull request cannot change the check
that judges it.

Exit code 0 when the check passes, 1 when it fails.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request

ADR_PATH = re.compile(r"^docs/decisions/(?:archive/)?(\d{4})-[a-z0-9-]+\.md$")
SELF_PATHS = ("tools/check_adr_approval.py", ".github/workflows/adr-approval.yml")
# The transmit guard (ADR-0002) and its allowlist. A change to them can open a bus transmit path.
GUARD_PATHS = (
    "tools/check_transmit_guard.py",
    "tools/transmit-allowlist.json",
    ".github/workflows/transmit-guard.yml",
)
STATUS = re.compile(r"^Status:\s*([A-Za-z]+)", re.MULTILINE)
RUNTIME = "src/"


def status(text: str | None) -> str:
    if text is None:
        return ""
    match = STATUS.search(text)
    return match.group(1) if match else ""


def reasons(changes: list[tuple[str, str | None, str | None]]) -> list[str]:
    """Why the change needs the skipper's LGTM. One line per file. Empty: no LGTM needed.

    Each change is (path, base text or None if new, head text or None if deleted).
    """
    out = []
    for path, before, after in changes:
        if path in SELF_PATHS:
            out.append(f"{path}: changes the adr-approval check")
            continue
        if path in GUARD_PATHS:
            out.append(f"{path}: changes the transmit guard (ADR-0002)")
            continue
        if path.startswith(RUNTIME):
            out.append(f"{path}: runtime code (AGENTS.md hard rule 9)")
            continue
        match = ADR_PATH.match(path)
        if not match or match.group(1) == "0000":
            continue
        was, now = status(before), status(after)
        if was == "Accepted":
            if after is None:
                out.append(f"{path}: removes or moves an Accepted ADR")
            elif before != after:
                out.append(f"{path}: changes an Accepted ADR")
        elif now == "Accepted":
            out.append(f"{path}: sets the status to Accepted")
    return out


def has_lgtm(reviews: list[dict], skipper_id: int, head_sha: str) -> bool:
    """True when the latest review of the skipper on the head commit is an LGTM."""
    latest = None
    for review in reviews:
        user = review.get("user") or {}
        if user.get("id") != skipper_id or review.get("commit_id") != head_sha:
            continue
        if review.get("state") in ("PENDING", "DISMISSED"):
            continue
        if latest is None or (review.get("submitted_at") or "") >= (latest.get("submitted_at") or ""):
            latest = review
    if latest is None:
        return False
    state = latest.get("state")
    if state == "APPROVED":
        return True
    if state == "CHANGES_REQUESTED":
        return False
    return (latest.get("body") or "").strip().upper().startswith("LGTM")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def file_at(sha: str, path: str) -> str | None:
    result = subprocess.run(["git", "show", f"{sha}:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def changed_files(base: str, head: str) -> list[tuple[str, str | None, str | None]]:
    names = git("diff", "--name-only", "--no-renames", f"{base}...{head}").split()
    merge_base = git("merge-base", base, head).strip()
    return [(name, file_at(merge_base, name), file_at(head, name)) for name in names]


def fetch_reviews(repo: str, number: str, token: str) -> list[dict]:
    reviews: list[dict] = []
    page = 1
    while True:
        url = f"https://api.github.com/repos/{repo}/pulls/{number}/reviews?per_page=100&page={page}"
        request = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        })
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        reviews.extend(batch)
        if len(batch) < 100:
            return reviews
        page += 1


def main() -> int:
    env = os.environ
    base, head = env["BASE_SHA"], env["HEAD_SHA"]
    why = reasons(changed_files(base, head))
    if not why:
        print("PASS: no ADR acceptance and no change to an Accepted ADR. No LGTM needed.")
        return 0
    print("This pull request needs the skipper's LGTM:")
    for line in why:
        print(f"  - {line}")
    reviews = fetch_reviews(env["REPO"], env["PR_NUMBER"], env["GITHUB_TOKEN"])
    if has_lgtm(reviews, int(env["SKIPPER_ID"]), head):
        print("PASS: the skipper gave an LGTM on the head commit.")
        return 0
    print("FAIL: no LGTM from the skipper on the head commit. "
          "The skipper approves the pull request, or submits a review that starts with LGTM.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
