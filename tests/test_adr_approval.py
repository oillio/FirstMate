"""Tests for tools/check_adr_approval.py (the CI check "adr-approval")."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_adr_approval as c  # noqa: E402

PROPOSED = "# ADR-0005: X\n\nStatus: Proposed\n"
ACCEPTED = "# ADR-0005: X\n\nStatus: Accepted\nRule: none\n"
ADR = "docs/decisions/0005-x.md"
SKIPPER = 205051
AGENT = 359676172
HEAD = "abc123"


def review(user_id, state, body="", commit=HEAD, at="2026-12-13T10:00:00Z"):
    return {"user": {"id": user_id}, "state": state, "body": body, "commit_id": commit, "submitted_at": at}


class ReasonTests(unittest.TestCase):
    def test_edit_of_proposed_adr_needs_nothing(self):
        self.assertEqual(c.reasons([(ADR, PROPOSED, PROPOSED + "More text.\n")]), [])

    def test_new_proposed_adr_needs_nothing(self):
        self.assertEqual(c.reasons([(ADR, None, PROPOSED)]), [])

    def test_acceptance_needs_lgtm(self):
        self.assertIn("Accepted", c.reasons([(ADR, PROPOSED, ACCEPTED)])[0])

    def test_new_accepted_adr_needs_lgtm(self):
        self.assertEqual(len(c.reasons([(ADR, None, ACCEPTED)])), 1)

    def test_edit_of_accepted_adr_needs_lgtm(self):
        self.assertIn("changes an Accepted ADR", c.reasons([(ADR, ACCEPTED, ACCEPTED + "x\n")])[0])

    def test_delete_or_move_of_accepted_adr_needs_lgtm(self):
        self.assertIn("removes or moves", c.reasons([(ADR, ACCEPTED, None)])[0])

    def test_change_to_the_check_needs_lgtm(self):
        self.assertEqual(len(c.reasons([("tools/check_adr_approval.py", "a", "b")])), 1)
        self.assertEqual(len(c.reasons([(".github/workflows/adr-approval.yml", None, "b")])), 1)

    def test_other_files_need_nothing(self):
        self.assertEqual(c.reasons([("docs/roadmap.md", "a", "b"), ("docs/decisions/README.md", "a", "b")]), [])

    def test_template_is_ignored(self):
        self.assertEqual(c.reasons([("docs/decisions/0000-template.md", None, ACCEPTED)]), [])


class LgtmTests(unittest.TestCase):
    def test_skipper_approval_on_head_passes(self):
        self.assertTrue(c.has_lgtm([review(SKIPPER, "APPROVED")], SKIPPER, HEAD))

    def test_skipper_comment_review_with_lgtm_passes(self):
        self.assertTrue(c.has_lgtm([review(SKIPPER, "COMMENTED", "lgtm, thanks")], SKIPPER, HEAD))

    def test_comment_review_without_lgtm_fails(self):
        self.assertFalse(c.has_lgtm([review(SKIPPER, "COMMENTED", "Looks fine")], SKIPPER, HEAD))

    def test_agent_approval_never_counts(self):
        self.assertFalse(c.has_lgtm([review(AGENT, "APPROVED", "LGTM")], SKIPPER, HEAD))

    def test_approval_on_old_commit_fails(self):
        self.assertFalse(c.has_lgtm([review(SKIPPER, "APPROVED", commit="old")], SKIPPER, HEAD))

    def test_later_request_for_changes_wins(self):
        reviews = [review(SKIPPER, "APPROVED", at="2026-12-13T10:00:00Z"),
                   review(SKIPPER, "CHANGES_REQUESTED", at="2026-12-13T11:00:00Z")]
        self.assertFalse(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_later_approval_wins(self):
        reviews = [review(SKIPPER, "CHANGES_REQUESTED", at="2026-12-13T10:00:00Z"),
                   review(SKIPPER, "APPROVED", at="2026-12-13T11:00:00Z")]
        self.assertTrue(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_dismissed_approval_fails(self):
        self.assertFalse(c.has_lgtm([review(SKIPPER, "DISMISSED")], SKIPPER, HEAD))

    def test_no_reviews_fails(self):
        self.assertFalse(c.has_lgtm([], SKIPPER, HEAD))


@unittest.skipUnless(shutil.which("git"), "needs git")
class GitDiffTests(unittest.TestCase):
    def setUp(self):
        self.old = os.getcwd()
        self.root = tempfile.mkdtemp()
        os.chdir(self.root)
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"]):
            subprocess.run(["git", *args], check=True)

    def tearDown(self):
        os.chdir(self.old)
        shutil.rmtree(self.root, ignore_errors=True)

    def commit(self, path, text):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text)
        subprocess.run(["git", "add", "-A"], check=True)
        subprocess.run(["git", "commit", "-qm", "x"], check=True)
        return subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()

    def test_acceptance_on_a_branch_is_found(self):
        base = self.commit(ADR, PROPOSED)
        subprocess.run(["git", "checkout", "-qb", "topic"], check=True)
        head = self.commit(ADR, ACCEPTED)
        self.assertEqual(len(c.reasons(c.changed_files(base, head))), 1)

    def test_change_on_main_after_the_branch_is_not_counted(self):
        base = self.commit(ADR, PROPOSED)
        subprocess.run(["git", "checkout", "-qb", "topic"], check=True)
        head = self.commit("docs/roadmap.md", "x")
        subprocess.run(["git", "checkout", "-q", "main"], check=True)
        new_base = self.commit(ADR, ACCEPTED)
        self.assertEqual(c.reasons(c.changed_files(new_base, head)), [])


if __name__ == "__main__":
    unittest.main()
