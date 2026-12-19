"""Tests for the Claude Code Stop hook and the Claude Code permission rules."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class SettingsTests(unittest.TestCase):
    """The deny rules are tripwires. Agents merge through the GitHub API after review (AGENTS.md)."""

    def setUp(self):
        self.settings = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))

    def test_history_rewrite_and_direct_push_are_denied(self):
        deny = set(self.settings["permissions"]["deny"])
        for rule in (
            "Bash(git push --force:*)",
            "Bash(git push -f:*)",
            "Bash(git push origin main:*)",
            "Bash(git reset --hard:*)",
        ):
            self.assertIn(rule, deny)

    def test_no_ask_rules(self):
        self.assertNotIn("ask", self.settings["permissions"])


HAVE_TOOLS = shutil.which("git") and shutil.which("jq") and shutil.which("make")


@unittest.skipUnless(HAVE_TOOLS, "needs git, jq and make")
class StopHookTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        shutil.copytree(REPO / ".claude" / "hooks", self.root / ".claude" / "hooks")
        hook = self.root / ".claude" / "hooks" / "stop-check.sh"
        hook.chmod(0o755)
        self.hook = hook
        self.env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        for args in (["init", "-q"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"]):
            subprocess.run(["git", *args], cwd=self.root, check=True)
        (self.root / "Makefile").write_text("check:\n\t@test ! -f broken\n")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "base"], cwd=self.root, check=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_hook(self, active=False):
        payload = json.dumps({"stop_hook_active": active})
        return subprocess.run(
            [str(self.hook)], input=payload, cwd=self.root, env=self.env, capture_output=True, text=True
        )

    def test_clean_tree_allows_stop(self):
        self.assertEqual(self.run_hook().returncode, 0)

    def test_passing_check_allows_stop(self):
        (self.root / "note.txt").write_text("x")
        self.assertEqual(self.run_hook().returncode, 0)

    def test_failing_check_blocks_stop(self):
        (self.root / "broken").write_text("x")
        result = self.run_hook()
        self.assertEqual(result.returncode, 2)
        self.assertIn("make check fails", result.stderr)

    def test_second_stop_is_allowed(self):
        (self.root / "broken").write_text("x")
        self.assertEqual(self.run_hook(active=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
