"""Tests for tools/check_docs.py. Each test makes a small repository in a temporary folder."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_docs  # noqa: E402

GOOD_ADR = "# ADR-0001: Something\n\nStatus: Accepted\nRule: Do the thing.\n"


def make_repo(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp())
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


SPEC = "## 10. Acceptance criteria\n\nFrom the requirements: AC-CORE-1 to AC-CORE-3.\n\n- AC-CS-1. One.\n- AC-CS-2. Two.\n\n## 11. Next\n\nAC-CS-9 here is outside section 10.\n"
PLAN_ROWS = [
    "| AC-CORE-1 | P3 |",
    "| AC-CORE-2 | P3 |",
    "| AC-CORE-3 | P3 |",
    "| AC-CS-1 (proposed) | P1 |",
    "| AC-CS-2 (proposed) | P7 |",
]


def plan(rows, other=()):
    text = "## 2. Test rows: criteria\n\n| ID | Part |\n|---|---|\n" + "\n".join(rows) + "\n"
    if other:
        text += "\n## 7. Tests that need the boat\n\n| ID | Kind |\n|---|---|\n" + "\n".join(other) + "\n"
    return text


class CoreTestPlanTests(unittest.TestCase):
    def errors(self, rows, other=()):
        root = make_repo({"docs/specs/core.md": SPEC, "docs/specs/core-test-plan.md": plan(rows, other)})
        return check_docs.run(root).errors

    def test_complete_plan_passes(self):
        self.assertEqual(self.errors(PLAN_ROWS), [])

    def test_missing_row_fails(self):
        errors = self.errors(PLAN_ROWS[:1] + PLAN_ROWS[2:])
        self.assertEqual(len(errors), 1)
        self.assertIn("no row for AC-CORE-2", errors[0])

    def test_missing_cs_row_fails(self):
        errors = self.errors(PLAN_ROWS[:-1])
        self.assertIn("no row for AC-CS-2", errors[0])

    def test_unknown_cs_row_fails(self):
        errors = self.errors(PLAN_ROWS + ["| AC-CS-99 (proposed) | P7 |"])
        self.assertEqual(len(errors), 1)
        self.assertIn("AC-CS-99", errors[0])

    def test_row_in_another_table_does_not_count(self):
        errors = self.errors(PLAN_ROWS[:1] + PLAN_ROWS[2:], other=["| AC-CORE-2 | aboard |"])
        self.assertEqual(len(errors), 1)
        self.assertIn("no row for AC-CORE-2", errors[0])

    def test_unknown_id_in_another_table_is_ignored(self):
        self.assertEqual(self.errors(PLAN_ROWS, other=["| AC-CS-99 | aboard |"]), [])

    def test_no_spec_skips_check(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR})
        self.assertEqual(check_docs.run(root).errors, [])

    def test_plan_missing_fails(self):
        root = make_repo({"docs/specs/core.md": SPEC})
        self.assertEqual(len(check_docs.run(root).errors), 1)


class RequirementIdTests(unittest.TestCase):
    def test_clean_repo_passes(self):
        root = make_repo(
            {
                "docs/requirements/r.md": "- CORE-DP-01. Text.\n- AC-CORE-1. Text. See CORE-DP-01.\n### DEC-001: Title\n",
                "docs/decisions/0001-x.md": GOOD_ADR,
            }
        )
        self.assertEqual(check_docs.run(root).errors, [])

    def test_duplicate_id_fails(self):
        root = make_repo({"docs/requirements/r.md": "- CORE-DP-01. A.\n- CORE-DP-01. B.\n"})
        errors = check_docs.run(root).errors
        self.assertEqual(len(errors), 1)
        self.assertIn("defined again", errors[0])

    def test_unknown_reference_fails(self):
        root = make_repo(
            {
                "docs/requirements/r.md": "- CORE-DP-01. A.\n",
                "docs/other.md": "See CORE-DP-99.\n",
            }
        )
        errors = check_docs.run(root).errors
        self.assertEqual(len(errors), 1)
        self.assertIn("CORE-DP-99", errors[0])

    def test_unrelated_codes_are_ignored(self):
        root = make_repo(
            {
                "docs/requirements/r.md": "- CORE-DP-01. Uses S-57 charts and RMI MI-108.\n",
            }
        )
        self.assertEqual(check_docs.run(root).errors, [])


class AdrTests(unittest.TestCase):
    def test_bad_status_fails(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Maybe\n"})
        self.assertIn("status is not valid", check_docs.run(root).errors[0])

    def test_title_number_mismatch_fails(self):
        root = make_repo({"docs/decisions/0002-x.md": GOOD_ADR})
        self.assertIn("does not match", check_docs.run(root).errors[0])

    def test_unknown_adr_reference_fails(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "README.md": "See ADR-0042.\n"})
        self.assertIn("unknown ADR-0042", check_docs.run(root).errors[0])

    def test_reference_to_archived_adr_passes(self):
        root = make_repo(
            {
                "docs/decisions/0002-y.md": "# ADR-0002: Y\n\nStatus: Accepted\nRule: none\n",
                "docs/decisions/archive/0001-x.md": "# ADR-0001: X\n\nStatus: Superseded by ADR-0002\n",
                "README.md": "See ADR-0001.\n",
            }
        )
        self.assertEqual(check_docs.run(root).errors, [])

    def test_archived_adr_must_be_superseded(self):
        root = make_repo(
            {
                "docs/decisions/0002-y.md": "# ADR-0002: Y\n\nStatus: Accepted\nRule: none\n",
                "docs/decisions/archive/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\nRule: none\n",
            }
        )
        self.assertIn("Superseded by", check_docs.run(root).errors[0])

    def test_archived_adr_number_must_be_unique(self):
        root = make_repo(
            {
                "docs/decisions/0001-y.md": "# ADR-0001: Y\n\nStatus: Accepted\nRule: none\n",
                "docs/decisions/archive/0001-x.md": "# ADR-0001: X\n\nStatus: Superseded by ADR-0001\n",
            }
        )
        self.assertIn("used again", check_docs.run(root).errors[0])

    def test_superseded_status_passes(self):
        root = make_repo(
            {
                "docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Superseded by ADR-0002\n",
                "docs/decisions/0002-y.md": "# ADR-0002: Y\n\nStatus: Accepted\nRule: none\n",
            }
        )
        self.assertEqual(check_docs.run(root).errors, [])


class AdrIndexTests(unittest.TestCase):
    README = (
        "# ADRs\n\n"
        + check_docs.INDEX_BEGIN
        + "\n"
        + check_docs.INDEX_END
        + "\n\n"
        + check_docs.RULES_BEGIN
        + "\n"
        + check_docs.RULES_END
        + "\n"
    )

    def test_missing_index_fails(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "docs/decisions/README.md": self.README})
        self.assertIn("out of date", check_docs.run(root).errors[0])

    def test_written_index_passes(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "docs/decisions/README.md": self.README})
        check_docs.write_adr_index(root)
        self.assertEqual(check_docs.run(root).errors, [])
        self.assertIn("| [0001](0001-x.md) | Something | Accepted |", (root / "docs/decisions/README.md").read_text())

    def test_status_change_makes_index_stale(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "docs/decisions/README.md": self.README})
        check_docs.write_adr_index(root)
        (root / "docs/decisions/0001-x.md").write_text("# ADR-0001: Something\n\nStatus: Rejected\n")
        self.assertIn("out of date", check_docs.run(root).errors[0])

    def test_deferred_status_passes_and_does_not_bind(self):
        root = make_repo(
            {
                "docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Deferred\nRule: Guard the files.\n",
                "docs/decisions/README.md": self.README,
            }
        )
        check_docs.write_adr_index(root)
        self.assertEqual(check_docs.run(root).errors, [])
        self.assertNotIn("Guard the files", (root / "docs/decisions/README.md").read_text())


class AdrRuleTests(unittest.TestCase):
    README = (
        "# ADRs\n\n"
        + check_docs.INDEX_BEGIN
        + "\n"
        + check_docs.INDEX_END
        + "\n\n"
        + check_docs.RULES_BEGIN
        + "\n"
        + check_docs.RULES_END
        + "\n"
    )

    def test_accepted_adr_without_rule_fails(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\n"})
        self.assertIn("must have a 'Rule:' line", check_docs.run(root).errors[0])

    def test_proposed_adr_without_rule_passes(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Proposed\nIssue: #3\n"})
        self.assertEqual(check_docs.run(root).errors, [])

    def test_legacy_rule_counts_for_accepted_adr(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\n"})
        old = dict(check_docs.LEGACY_RULES)
        check_docs.LEGACY_RULES["0001"] = "Legacy rule."
        try:
            self.assertEqual(check_docs.run(root).errors, [])
            self.assertIn("Legacy rule.", check_docs.render_adr_rules(root))
        finally:
            check_docs.LEGACY_RULES.clear()
            check_docs.LEGACY_RULES.update(old)

    def test_two_rule_lines_fail(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\nRule: A.\nRule: B.\n"})
        self.assertIn("at most one 'Rule:' line", check_docs.run(root).errors[0])

    def test_empty_rule_line_fails(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\nRule:\n"})
        self.assertIn("'Rule:' line is empty", check_docs.run(root).errors[0])

    def test_rules_list_only_accepted_adrs_with_a_rule(self):
        root = make_repo(
            {
                "docs/decisions/0001-a.md": "# ADR-0001: A\n\nStatus: Accepted\nRule: Do A.\n",
                "docs/decisions/0002-b.md": "# ADR-0002: B\n\nStatus: Proposed\nRule: Do B.\n",
                "docs/decisions/0003-c.md": "# ADR-0003: C\n\nStatus: Superseded by ADR-0001\nRule: Do C.\n",
                "docs/decisions/0004-d.md": "# ADR-0004: D\n\nStatus: Accepted\nRule: none\n",
            }
        )
        rules = check_docs.render_adr_rules(root)
        self.assertIn("| [0001](0001-a.md) | A | Do A. |", rules)
        self.assertNotIn("Do B.", rules)
        self.assertNotIn("Do C.", rules)
        self.assertNotIn("0004", rules)

    def test_written_rules_pass_and_go_stale(self):
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "docs/decisions/README.md": self.README})
        check_docs.write_adr_index(root)
        self.assertEqual(check_docs.run(root).errors, [])
        self.assertIn("Do the thing.", (root / "docs/decisions/README.md").read_text())
        (root / "docs/decisions/0001-x.md").write_text("# ADR-0001: Something\n\nStatus: Accepted\nRule: Do it now.\n")
        errors = check_docs.run(root).errors
        self.assertEqual(len(errors), 1)
        self.assertIn("current rules are out of date", errors[0])

    def test_missing_rules_markers_fail_only_when_required(self):
        readme = "# ADRs\n\n" + check_docs.INDEX_BEGIN + "\n" + check_docs.INDEX_END + "\n"
        root = make_repo({"docs/decisions/0001-x.md": GOOD_ADR, "docs/decisions/README.md": readme})
        old = check_docs.REQUIRE_RULES_SECTION
        try:
            check_docs.REQUIRE_RULES_SECTION = False
            check_docs.write_adr_index(root)
            self.assertEqual(check_docs.run(root).errors, [])
            check_docs.REQUIRE_RULES_SECTION = True
            self.assertIn("rules markers are missing", check_docs.run(root).errors[0])
            with self.assertRaises(SystemExit):
                check_docs.write_adr_index(root)
        finally:
            check_docs.REQUIRE_RULES_SECTION = old

    def test_pipe_in_rule_is_escaped(self):
        root = make_repo({"docs/decisions/0001-x.md": "# ADR-0001: X\n\nStatus: Accepted\nRule: Use A | B.\n"})
        self.assertIn("Use A \\| B.", check_docs.render_adr_rules(root))


class CommandGuardTests(unittest.TestCase):
    def test_command_pgn_in_code_fails(self):
        root = make_repo({"src/pilot.py": "send(pgn=126208)\n"})
        self.assertIn("command PGN 126208", check_docs.run(root).errors[0])

    def test_alert_pgn_in_code_passes(self):
        root = make_repo({"src/alarm.py": "send(pgn=126983)\n"})
        self.assertEqual(check_docs.run(root).errors, [])

    def test_longer_number_is_not_a_match(self):
        root = make_repo({"src/data.py": "x = 11262081\n"})
        self.assertEqual(check_docs.run(root).errors, [])


if __name__ == "__main__":
    unittest.main()
