"""Tests for tools/cut_capture.py."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import cut_capture as cc  # noqa: E402

BASELINE = ROOT / "eval" / "fixtures" / "baseline.candump"
T0 = 1800000000.0


def times(path: Path):
    return [float(line.split(")")[0].lstrip("(")) for line in path.read_text().splitlines() if line.strip()]


class CutTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def run_cut(self, *extra, capture=BASELINE, start="10", end="20", name="t"):
        argv = [str(capture), "--start", start, "--end", end, "--name", name, "--out-dir", str(self.out), *extra]
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cc.main(argv)
        return code, err.getvalue()

    def manifest(self, name="t"):
        return json.loads((self.out / f"real-capture-{name}.json").read_text())

    def test_window_only(self):
        self.assertEqual(self.run_cut()[0], 0)
        ts = times(self.out / "real-capture-t.candump")
        self.assertTrue(ts)
        self.assertTrue(all(T0 + 10 <= t < T0 + 20 for t in ts))
        m = self.manifest()
        self.assertEqual(m["frame_count"], len(ts))
        self.assertEqual(m["first_frame_time"], ts[0])
        self.assertEqual(m["last_frame_time"], ts[-1])
        self.assertEqual(m["copied_claims"], [])

    def test_keep_claims_puts_three_claims_first(self):
        self.assertEqual(self.run_cut("--keep-claims")[0], 0)
        lines = (self.out / "real-capture-t.candump").read_text().splitlines()
        self.assertTrue(all("18EEFF" in line for line in lines[:3]))
        self.assertFalse(any("18EEFF" in line for line in lines[3:]))
        ts = times(self.out / "real-capture-t.candump")
        self.assertEqual(ts, sorted(ts))
        m = self.manifest()
        self.assertEqual(len(m["copied_claims"]), 3)
        self.assertEqual(sorted(c["source"] for c in m["copied_claims"]), [0x10, 0x23, 0x30])
        self.assertEqual(m["frame_count"], len(lines) - 3)

    def test_manifest_fields(self):
        self.run_cut()
        m = self.manifest()
        self.assertIs(m["synthetic"], False)
        self.assertEqual(m["source_file"], "baseline.candump")
        self.assertEqual(m["source_sha256"], hashlib.sha256(BASELINE.read_bytes()).hexdigest())
        self.assertEqual((m["fault"], m["expected_detection"], m["requirements"]), ("", "", []))
        self.assertIsNone(m["side_file"])

    def test_keep_only_newest_claim(self):
        src = self.out / "cap.candump"
        src.write_text(
            "(100.000000) can0 18EEFF23#0100000000000000\n"
            "(105.000000) can0 18EEFF23#0200000000000000\n"
            "(110.000000) can0 0DF50B23#00B30400000000FF\n"
        )
        out = self.out / "o"
        self.assertEqual(
            cc.main([str(src), "--start", "9", "--end", "11", "--name", "n", "--keep-claims", "--out-dir", str(out)]), 0
        )
        lines = (out / "real-capture-n.candump").read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("#0200", lines[0])

    def test_side_file(self):
        src = self.out / "cap.candump"
        src.write_text("(100.000000) can0 0DF50B23#00B30400000000FF\n")
        (self.out / "cap.txt").write_text("engines on, at anchor\n")
        out = self.out / "o"
        cc.main([str(src), "--start", "0", "--end", "1", "--name", "n", "--out-dir", str(out)])
        m = json.loads((out / "real-capture-n.json").read_text())
        self.assertEqual(m["side_file"], "cap.txt")
        self.assertIsNone(m["side_file_text"])  # not copied by default
        out2 = self.out / "o2"
        cc.main(
            [str(src), "--start", "0", "--end", "1", "--name", "n", "--out-dir", str(out2), "--include-side-file-text"]
        )
        m = json.loads((out2 / "real-capture-n.json").read_text())
        self.assertEqual(m["side_file_text"], "engines on, at anchor\n")

    def test_utc_times(self):
        src = self.out / "cap.candump"
        src.write_text(
            "(1800000000.000000) can0 0DF50B23#00B30400000000FF\n(1800000030.000000) can0 0DF50B23#00B30400000000FF\n"
        )
        out = self.out / "o"
        start = "2027-01-15T08:00:25Z"  # epoch 1800000025
        end = "2027-01-15T08:00:35Z"
        self.assertEqual(cc.main([str(src), "--start", start, "--end", end, "--name", "n", "--out-dir", str(out)]), 0)
        self.assertEqual(times(out / "real-capture-n.candump"), [1800000030.0])

    def test_large_cut_refused_then_allowed(self):
        src = self.out / "big.candump"
        line = "(100.%06d) can0 0DF50B23#00B30400000000FF\n"
        src.write_text("".join(line % i for i in range(30000)))  # about 1.2 MB
        out = self.out / "o"
        err = StringIO()
        with redirect_stderr(err):
            code = cc.main([str(src), "--start", "0", "--end", "1", "--name", "n", "--out-dir", str(out)])
        self.assertEqual(code, 2)
        self.assertIn("limit", err.getvalue())
        self.assertFalse((out / "real-capture-n.candump").exists())
        self.assertEqual(
            cc.main([str(src), "--start", "0", "--end", "1", "--name", "n", "--allow-large", "--out-dir", str(out)]), 0
        )

    def test_out_dir_required(self):
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            cc.main([str(BASELINE), "--start", "0", "--end", "1", "--name", "n"])

    def test_refuses_personal_data_inside_repo(self):
        src = self.out / "cap.candump"
        src.write_text("(100.000000) can0 09F80110#8093DC14007C28E8\n")  # PGN 129025 position
        repo = self.out / "repo"
        repo.mkdir()
        old = cc.ROOT
        cc.ROOT = repo
        self.addCleanup(setattr, cc, "ROOT", old)
        args = [str(src), "--start", "0", "--end", "1", "--name", "n", "--out-dir", str(repo / "eval")]
        err = StringIO()
        with redirect_stderr(err):
            self.assertEqual(cc.main(args), 2)
        self.assertIn("129025", err.getvalue())
        self.assertFalse((repo / "eval").exists())
        self.assertEqual(cc.main(args + ["--allow-personal-data"]), 0)
        self.assertEqual(
            cc.main([str(src), "--start", "0", "--end", "1", "--name", "m", "--out-dir", str(self.out / "elsewhere")]),
            0,
        )

    def test_guard_uses_output_path_not_tool_place(self):
        # ROOT (the place of the tool) is elsewhere. The target holds the marker file of a checkout.
        src = self.out / "cap.candump"
        src.write_text("(100.000000) can0 19F80505#2000" + "00" * 6 + "\n")  # 129029, fast packet, not in the allowlist
        elsewhere = self.out / "elsewhere"
        elsewhere.mkdir()
        old = cc.ROOT
        cc.ROOT = elsewhere
        self.addCleanup(setattr, cc, "ROOT", old)
        checkout = self.out / "copy"
        (checkout / "tools").mkdir(parents=True)
        (checkout / "tools" / "cut_capture.py").write_text("")
        args = [str(src), "--start", "0", "--end", "1", "--name", "n"]
        with redirect_stderr(StringIO()):
            self.assertEqual(cc.main(args + ["--out-dir", str(checkout / "eval" / "x")]), 2)
        self.assertEqual(cc.main(args + ["--out-dir", str(self.out / "private")]), 0)

    def test_guard_uses_git_remote(self):
        if shutil.which("git") is None:
            self.skipTest("no git")
        repo = self.out / "clone"
        repo.mkdir()
        for cmd in (["init", "-q"], ["remote", "add", "origin", "https://github.com/someone/FirstMate.git"]):
            subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
        self.assertTrue(cc.inside_repo(repo / "eval"))
        other = self.out / "vessel"
        other.mkdir()
        subprocess.run(["git", "-C", str(other), "init", "-q"], check=True, capture_output=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(other),
                "remote",
                "add",
                "origin",
                "https://github.com/someone/firstmate-vessel-example.git",
            ],
            check=True,
            capture_output=True,
        )
        self.assertFalse(cc.inside_repo(other / "fixtures"))

    def test_allowlist_fails_closed(self):
        src = self.out / "cap.candump"
        # 128267 depth is allowed. 129284 (navigation data) is not in the list.
        src.write_text("(100.000000) can0 0DF50B23#00B30400000000FF\n(101.000000) can0 19F90405#2000000000000000\n")
        repo = self.out / "repo"
        repo.mkdir()
        old = cc.ROOT
        cc.ROOT = repo
        self.addCleanup(setattr, cc, "ROOT", old)
        err = StringIO()
        with redirect_stderr(err):
            code = cc.main([str(src), "--start", "0", "--end", "5", "--name", "n", "--out-dir", str(repo / "e")])
        self.assertEqual(code, 2)
        self.assertIn("129284", err.getvalue())
        self.assertNotIn("128267", err.getvalue())

    def test_split_fast_packet_counted(self):
        # PGN 129029, source 5, one message of 3 frames (length 14), then a second message.
        base = "(%d.000000) can0 19F80505#%s\n"
        rows = [
            (100, "200E" + "00" * 6),
            (101, "21" + "00" * 7),
            (102, "22" + "00" * 7),
            (103, "400E" + "00" * 6),
            (104, "41" + "00" * 7),
            (105, "42" + "00" * 7),
        ]
        src = self.out / "cap.candump"
        src.write_text("".join(base % r for r in rows))
        out = self.out / "o"
        # window 101..104: starts mid-message (frames 1,2), then a message cut after frame 1
        cc.main([str(src), "--start", "1", "--end", "4.5", "--name", "n", "--out-dir", str(out)])
        m = json.loads((out / "real-capture-n.json").read_text())
        self.assertEqual(m["split_messages"], {"at_start": 1, "at_end": 1})
        self.assertIn("reassembly", m["edge_note"])
        out2 = self.out / "o2"
        cc.main([str(src), "--start", "0", "--end", "6", "--name", "n", "--out-dir", str(out2)])
        m = json.loads((out2 / "real-capture-n.json").read_text())
        self.assertEqual(m["split_messages"], {"at_start": 0, "at_end": 0})

    def test_claim_contest_listed(self):
        src = self.out / "cap.candump"
        src.write_text(
            "(100.000000) can0 18EEFF23#0100000000000000\n"
            "(105.000000) can0 18EEFF23#0200000000000000\n"
            "(110.000000) can0 0DF50B23#00B30400000000FF\n"
        )
        out = self.out / "o"
        err = StringIO()
        with redirect_stderr(err):
            cc.main([str(src), "--start", "9", "--end", "11", "--name", "n", "--keep-claims", "--out-dir", str(out)])
        m = json.loads((out / "real-capture-n.json").read_text())
        self.assertEqual(len(m["claim_contests"]), 1)
        self.assertEqual(m["claim_contests"][0]["source"], 0x23)
        self.assertEqual(len(m["claim_contests"][0]["names"]), 2)
        self.assertIn("0x23", err.getvalue())

    def test_errors(self):
        self.assertEqual(self.run_cut(start="20", end="10")[0], 2)  # end before start
        self.assertEqual(self.run_cut(start="500", end="600")[0], 2)  # empty window
        self.assertEqual(self.run_cut(name="a/b")[0], 2)  # bad name
        self.assertEqual(self.run_cut(start="x", end="20")[0], 2)  # bad time
        self.assertEqual(self.run_cut(name="dup")[0], 0)
        self.assertEqual(self.run_cut(name="dup")[0], 2)  # exists
        self.assertEqual(self.run_cut("--force", name="dup")[0], 0)


if __name__ == "__main__":
    unittest.main()
