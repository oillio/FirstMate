"""Tests for tools/capture_profile.py."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import capture_profile as cp  # noqa: E402

FIXTURES = ROOT / "eval" / "fixtures"


def run(name: str) -> dict:
    with open(FIXTURES / f"{name}.candump", encoding="utf-8") as fh:
        return cp.profile(fh)


class IdTests(unittest.TestCase):
    def test_pdu2_pgn(self):
        self.assertEqual(cp.split_id(0x0DF50B23), (3, 128267, 0x23))

    def test_pdu1_pgn_drops_destination(self):
        self.assertEqual(cp.split_id(0x18EEFF23), (6, 60928, 0x23))
        self.assertEqual(cp.split_id(0x18EE2023)[1], 60928)

    def test_name_is_little_endian_hex(self):
        self.assertEqual(cp.name_hex(bytes.fromhex("E903202200820000")), "00008200222003e9")
        self.assertIsNone(cp.name_hex(b"\x01\x02"))

    def test_candidate_max_age(self):
        self.assertEqual(cp.candidate_max_age(1.0), 3.0)
        self.assertEqual(cp.candidate_max_age(0.1), 2.0)
        self.assertIsNone(cp.candidate_max_age(None))

    def test_percentile_nearest_rank(self):
        self.assertEqual(cp.percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 95), 10)
        self.assertEqual(cp.percentile([1, 2, 3, 4], 50), 2)


class BaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run("baseline")

    def test_three_claims(self):
        self.assertEqual(sum(c["count"] for c in self.report["claims"]), 3)
        self.assertEqual([c["source"] for c in self.report["claims"]], [0x10, 0x23, 0x30])
        self.assertTrue(all(len(c["names"][0]) == 16 for c in self.report["claims"]))

    def test_one_row_per_source_and_pgn(self):
        keys = [(p["source"], p["pgn"]) for p in self.report["pgns"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(
            set(keys),
            {(0x10, 60928), (0x23, 60928), (0x30, 60928), (0x10, 129025), (0x23, 128267), (0x30, 129039)},
        )

    def test_depth_interval_is_one_second(self):
        depth = next(p for p in self.report["pgns"] if p["pgn"] == 128267)
        self.assertAlmostEqual(depth["median_s"], 1.0, delta=0.05)
        self.assertEqual(depth["candidate_max_age_s"], max(2.0, 3 * depth["median_s"]))

    def test_fast_packet_counts_messages(self):
        ais = next(p for p in self.report["pgns"] if p["pgn"] == 129039)
        self.assertTrue(ais["fast_packet"])
        self.assertGreater(ais["frames"], ais["messages"])
        self.assertAlmostEqual(ais["median_s"], 3.0, delta=0.05)

    def test_no_silent_claimer_and_no_bad_lines(self):
        self.assertEqual(self.report["silent_claimers"], [])
        self.assertEqual(self.report["unparsed_lines"], 0)


class NoNameSourceTests(unittest.TestCase):
    def test_address_without_claim_is_listed(self):
        report = run("no-name-source")
        self.assertEqual(report["silent_claimers"], [0x23])
        self.assertNotIn(0x23, [c["source"] for c in report["claims"]])


class ClockStepTests(unittest.TestCase):
    def test_clock_jump_fixture_warns(self):
        report = run("clock-jump")
        self.assertGreaterEqual(report["backward_steps"], 1)
        self.assertTrue(report["warnings"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            cp.main([str(FIXTURES / "clock-jump.candump")])
        self.assertIn("WARNING", buf.getvalue())

    def test_small_backward_step_warns(self):
        lines = [
            "(1.0) can0 0DF50B23#00B30400000000FF",
            "(2.0) can0 0DF50B23#00B30400000000FF",
            "(1.5) can0 0DF50B23#00B30400000000FF",
            "(2.5) can0 0DF50B23#00B30400000000FF",
        ]
        report = cp.profile(lines)
        self.assertEqual(report["backward_steps"], 1)
        self.assertTrue(report["warnings"])

    def test_clean_capture_has_no_warning(self):
        self.assertEqual(run("baseline")["warnings"], [])

    def test_silent_claimer_note_says_seen_in_capture(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            cp.main([str(FIXTURES / "no-name-source.candump")])
        self.assertIn("no address claim seen in this capture", buf.getvalue())
        self.assertIn("PGN 59904", buf.getvalue())


class RobustnessTests(unittest.TestCase):
    def test_bad_lines_are_counted(self):
        lines = [
            "garbage",
            "(1.0) can0 123#00",
            "(1.0) can0 18EEFF23#E9032022008200",
            "",
            "(2.0) can0 18EEFF23#E903202200820000",
        ]
        report = cp.profile(lines)
        self.assertEqual(report["unparsed_lines"], 2)
        self.assertEqual(report["frames"], 2)
        self.assertTrue(any("8 data bytes" in n for n in report["notes"]))

    def test_empty_input(self):
        report = cp.profile([])
        self.assertEqual(report["frames"], 0)
        self.assertEqual(report["pgns"], [])

    def test_regular_claim_interval(self):
        lines = [f"({t}.000000) can0 18EEFF23#E903202200820000" for t in (0, 10, 20, 30)]
        claim = cp.profile(lines)["claims"][0]
        self.assertEqual(claim["count"], 4)
        self.assertEqual(claim["median_s"], 10.0)


class CliTests(unittest.TestCase):
    def test_markdown_and_json(self):
        path = str(FIXTURES / "baseline.candump")
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cp.main([path]), 0)
        self.assertIn("## PGN intervals", buf.getvalue())
        self.assertIn("[VERIFY]", buf.getvalue())
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cp.main([path, "--json"]), 0)
        self.assertEqual(json.loads(buf.getvalue())["frames"], 203)

    def test_missing_file(self):
        self.assertEqual(cp.main(["/nonexistent/x.candump"]), 2)


if __name__ == "__main__":
    unittest.main()
