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
        self.assertEqual(c.reasons([(ADR, PROPOSED, PROPOSED + "More text.\n")], []), [])

    def test_new_proposed_adr_needs_nothing(self):
        self.assertEqual(c.reasons([(ADR, None, PROPOSED)], []), [])

    def test_acceptance_needs_lgtm(self):
        self.assertIn("Accepted", c.reasons([(ADR, PROPOSED, ACCEPTED)], [])[0])

    def test_new_accepted_adr_needs_lgtm(self):
        self.assertEqual(len(c.reasons([(ADR, None, ACCEPTED)], [])), 1)

    def test_edit_of_accepted_adr_needs_lgtm(self):
        self.assertIn("changes an Accepted ADR", c.reasons([(ADR, ACCEPTED, ACCEPTED + "x\n")], [])[0])

    def test_delete_or_move_of_accepted_adr_needs_lgtm(self):
        self.assertIn("removes or moves", c.reasons([(ADR, ACCEPTED, None)], [])[0])

    def test_change_to_the_check_needs_lgtm(self):
        self.assertEqual(len(c.reasons([("tools/check_adr_approval.py", "a", "b")], [])), 1)
        self.assertEqual(len(c.reasons([(".github/workflows/adr-approval.yml", None, "b")], [])), 1)

    def test_transmit_guard_files_are_protected(self):
        for path in c.GUARD_PATHS:
            self.assertEqual(len(c.reasons([(path, "a", "b")], [])), 1, path)

    def test_other_files_need_nothing(self):
        self.assertEqual(c.reasons([("docs/roadmap.md", "a", "b"), ("docs/decisions/README.md", "a", "b")], []), [])

    def test_accepted_with_trailing_text_needs_lgtm(self):
        self.assertEqual(len(c.reasons([(ADR, PROPOSED, "# ADR-0005: X\n\nStatus: Accepted.\n")], [])), 1)

    def test_superseding_an_accepted_adr_needs_lgtm(self):
        superseded = "# ADR-0005: X\n\nStatus: Superseded by ADR-0009\n"
        self.assertEqual(len(c.reasons([(ADR, ACCEPTED, superseded)], [])), 1)

    def test_compaction_move_to_archive_needs_lgtm(self):
        archived = "docs/decisions/archive/0005-x.md"
        superseded = "# ADR-0005: X\n\nStatus: Superseded by ADR-0009\n"
        self.assertEqual(len(c.reasons([(ADR, ACCEPTED, None), (archived, None, superseded)], [])), 1)

    def test_code_outside_production_needs_nothing(self):
        change = [("src/core/dataplane/src/lib.rs", "a", "b")]
        self.assertEqual(c.reasons(change, []), [])
        self.assertEqual(c.reasons(change, ["src/core/data", "src/core/dataplane/src/lib"]), [])

    def test_code_in_production_needs_lgtm(self):
        for listed in ("src/core", "src/core/alarm.rs"):
            for before, after in ((None, "x"), ("x", "y"), ("x", None)):
                found = c.reasons([("src/core/alarm.rs", before, after)], [listed])
                self.assertIn("hard rule 9", found[0], (listed, before, after))

    def test_root_build_files_count_as_listed_when_anything_is_in_production(self):
        for path in c.BUILD_FILES:
            self.assertEqual(len(c.reasons([(path, "a", "b")], ["src/core"])), 1, path)
            self.assertEqual(c.reasons([(path, "a", "b")], []), [], path)

    def test_new_or_removed_specification_or_component_needs_lgtm(self):
        specs = ("docs/specs/anchor-watch.md", "docs/specs/alarms/anchor-watch.md", "docs/specs/a/b/x.md")
        for path in (*specs, "src/core/alarm/Cargo.toml", "src/ui/package.json"):
            self.assertIn("adds", c.reasons([(path, None, "x")], [])[0])
            self.assertIn("removes", c.reasons([(path, "x", None)], [])[0])
            self.assertEqual(c.reasons([(path, "a", "b")], []), [], path)

    def test_other_new_files_need_nothing(self):
        specs = [
            f"docs/specs/{sub}{name}"
            for sub in ("", "alarms/")
            for name in ("README.md", "TEMPLATE.md", "x-test-plan.md")
        ]
        for path in (*specs, "src/core/dataplane/src/new.rs", "Cargo.toml"):
            self.assertEqual(c.reasons([(path, None, "x")], []), [], path)

    def test_change_to_the_production_list_needs_lgtm(self):
        self.assertEqual(len(c.reasons([(c.PRODUCTION_LIST, "a", "b")], [])), 1)
        self.assertEqual(len(c.reasons([(c.PRODUCTION_LIST, "a", None)], [])), 1)

    def test_template_is_ignored(self):
        self.assertEqual(c.reasons([("docs/decisions/0000-template.md", None, ACCEPTED)], []), [])


class ProductionListTests(unittest.TestCase):
    def test_valid_list(self):
        self.assertEqual(c.production_paths('{"paths": ["src/core/", "Cargo.lock"]}'), ["src/core", "Cargo.lock"])
        self.assertEqual(c.production_paths('{"paths": []}'), [])

    def test_missing_or_invalid_list_is_an_error(self):
        bad = ["", "[]", "{}", '{"paths": "src"}', '{"paths": [1]}']
        bad += [f'{{"paths": ["{path}"]}}' for path in ("", "/", "/src", "./src", "src/../x", "src//x", "src/*")]
        for text in [None, *bad]:
            with self.assertRaises(ValueError, msg=repr(text)):
                c.production_paths(text)

    def test_the_list_in_this_repository_is_valid_and_each_path_exists(self):
        root = Path(__file__).resolve().parent.parent
        for path in c.production_paths((root / c.PRODUCTION_LIST).read_text()):
            self.assertTrue((root / path).exists(), path)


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
        reviews = [
            review(SKIPPER, "APPROVED", at="2026-12-13T10:00:00Z"),
            review(SKIPPER, "CHANGES_REQUESTED", at="2026-12-13T11:00:00Z"),
        ]
        self.assertFalse(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_later_approval_wins(self):
        reviews = [
            review(SKIPPER, "CHANGES_REQUESTED", at="2026-12-13T10:00:00Z"),
            review(SKIPPER, "APPROVED", at="2026-12-13T11:00:00Z"),
        ]
        self.assertTrue(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_dismissed_approval_fails(self):
        self.assertFalse(c.has_lgtm([review(SKIPPER, "DISMISSED")], SKIPPER, HEAD))

    def test_later_comment_without_lgtm_replaces_the_lgtm(self):
        reviews = [
            review(SKIPPER, "APPROVED", at="2026-12-13T10:00:00Z"),
            review(SKIPPER, "COMMENTED", "One question", at="2026-12-13T11:00:00Z"),
        ]
        self.assertFalse(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_pending_review_is_ignored(self):
        reviews = [
            review(SKIPPER, "APPROVED", at="2026-12-13T10:00:00Z"),
            review(SKIPPER, "PENDING", at="2026-12-13T11:00:00Z"),
        ]
        self.assertTrue(c.has_lgtm(reviews, SKIPPER, HEAD))

    def test_review_of_deleted_account_is_ignored(self):
        self.assertFalse(c.has_lgtm([{"user": None, "state": "APPROVED", "commit_id": HEAD}], SKIPPER, HEAD))

    def test_lgtm_with_leading_space_passes(self):
        self.assertTrue(c.has_lgtm([review(SKIPPER, "COMMENTED", "  LGTM")], SKIPPER, HEAD))

    def test_no_reviews_fails(self):
        self.assertFalse(c.has_lgtm([], SKIPPER, HEAD))


@unittest.skipUnless(shutil.which("git"), "needs git")
class GitDiffTests(unittest.TestCase):
    def setUp(self):
        self.old = os.getcwd()
        self.root = tempfile.mkdtemp()
        os.chdir(self.root)
        for args in (
            ["init", "-q", "-b", "main"],
            ["config", "user.email", "t@example.com"],
            ["config", "user.name", "t"],
        ):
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
        self.assertEqual(len(c.reasons(c.changed_files(base, head), [])), 1)

    def test_rename_of_accepted_adr_is_found(self):
        base = self.commit(ADR, ACCEPTED)
        subprocess.run(["git", "checkout", "-qb", "topic"], check=True)
        subprocess.run(["git", "mv", ADR, "docs/decisions/0005-y.md"], check=True)
        subprocess.run(["git", "commit", "-qm", "move"], check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertTrue(any("removes or moves" in r for r in c.reasons(c.changed_files(base, head), [])))

    def test_production_file_with_special_characters_is_found(self):
        base = self.commit("docs/roadmap.md", "x")
        subprocess.run(["git", "checkout", "-qb", "topic"], check=True)
        self.commit("src/core/d\u00e9rive.rs", "x")
        head = self.commit("src/core/a b.rs", "x")
        self.assertEqual(len(c.reasons(c.changed_files(base, head), ["src/core"])), 2)

    def test_change_on_main_after_the_branch_is_not_counted(self):
        self.commit(ADR, PROPOSED)
        subprocess.run(["git", "checkout", "-qb", "topic"], check=True)
        head = self.commit("docs/roadmap.md", "x")
        subprocess.run(["git", "checkout", "-q", "main"], check=True)
        new_base = self.commit(ADR, ACCEPTED)
        self.assertEqual(c.reasons(c.changed_files(new_base, head), []), [])


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, *args):
        import json

        return json.dumps(self.data).encode()


class MainTests(unittest.TestCase):
    """main() and fetch_reviews() with git and the GitHub API replaced by stubs."""

    def setUp(self):
        self.saved = (c.changed_files, c.file_at, c.urllib.request.urlopen, dict(os.environ))
        os.environ.update(
            {
                "BASE_SHA": "b",
                "HEAD_SHA": HEAD,
                "PR_NUMBER": "7",
                "REPO": "o/r",
                "SKIPPER_ID": str(SKIPPER),
                "GITHUB_TOKEN": "t",
            }
        )
        self.urls = []
        self.listed = '{"paths": ["src/core"]}'
        c.file_at = lambda sha, path: self.listed if (sha, path) == ("b", c.PRODUCTION_LIST) else None

    def tearDown(self):
        c.changed_files, c.file_at, c.urllib.request.urlopen, env = self.saved
        os.environ.clear()
        os.environ.update(env)

    def serve(self, pages):
        def urlopen(request, timeout=None):
            self.urls.append(request.full_url)
            return FakeResponse(pages[len(self.urls) - 1])

        c.urllib.request.urlopen = urlopen

    def test_no_protected_change_passes_without_api_call(self):
        c.changed_files = lambda base, head: [("docs/roadmap.md", "a", "b")]
        self.serve([])
        self.assertEqual(c.main(), 0)
        self.assertEqual(self.urls, [])

    def test_production_change_uses_the_list_of_the_base_commit(self):
        c.changed_files = lambda base, head: [("src/core/alarm.rs", "a", "b")]
        self.serve([[review(AGENT, "APPROVED")]])
        self.assertEqual(c.main(), 1)

    def test_missing_production_list_fails(self):
        self.listed = None
        c.changed_files = lambda base, head: []
        self.assertEqual(c.main(), 1)

    def test_acceptance_with_lgtm_passes(self):
        c.changed_files = lambda base, head: [(ADR, PROPOSED, ACCEPTED)]
        self.serve([[review(SKIPPER, "APPROVED")]])
        self.assertEqual(c.main(), 0)

    def test_acceptance_without_lgtm_fails(self):
        c.changed_files = lambda base, head: [(ADR, PROPOSED, ACCEPTED)]
        self.serve([[review(AGENT, "APPROVED")]])
        self.assertEqual(c.main(), 1)

    def test_reviews_are_read_from_all_pages(self):
        c.changed_files = lambda base, head: [(ADR, PROPOSED, ACCEPTED)]
        first = [review(AGENT, "COMMENTED", "x")] * 100
        self.serve([first, [review(SKIPPER, "APPROVED")]])
        self.assertEqual(c.main(), 0)
        self.assertEqual(len(self.urls), 2)
        self.assertIn("page=2", self.urls[1])


class WorkflowTests(unittest.TestCase):
    def test_workflow_runs_the_check_from_the_base_commit_for_the_skipper(self):
        text = (Path(__file__).resolve().parent.parent / ".github/workflows/adr-approval.yml").read_text()
        self.assertIn('SKIPPER_ID: "205051"', text)
        self.assertIn("ref: ${{ github.event.pull_request.base.sha }}", text)
        self.assertIn("pull_request_target:", text)
        self.assertIn("persist-credentials: false", text)
        # A pull_request_review or pull_request trigger would run the workflow file of the pull request.
        self.assertNotIn("pull_request_review", text.split("on:", 1)[1].split("permissions:", 1)[0])
        self.assertNotIn("\n  pull_request:", text)


if __name__ == "__main__":
    unittest.main()
