"""Tests for tools/check_transmit_guard.py. Each test makes a small repository in a temporary folder."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_transmit_guard as g  # noqa: E402


def make_repo(files: dict[str, str], transmit_files=(), pgns=(126983, 126984, 126985, 126986, 126987, 126988)) -> Path:
    root = Path(tempfile.mkdtemp())
    allow = {"allowed_pgns": list(pgns), "transmit_files": list(transmit_files)}
    files = {g.ALLOWLIST: json.dumps(allow), **files}
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


class TransmitGuardTests(unittest.TestCase):
    def test_repo_without_code_passes(self):
        self.assertEqual(g.scan(make_repo({"README.md": "x"})), [])

    def test_receive_only_code_passes(self):
        root = make_repo({"src/rx.rs": "let f = socket.read_frame()?;\n", "src/rx.py": "msg = bus.recv()\n"})
        self.assertEqual(g.scan(root), [])

    def test_rust_write_outside_allowlist_fails(self):
        errors = g.scan(make_repo({"src/a.rs": "sock.write_frame(&f)?;\n"}))
        self.assertEqual(len(errors), 1)
        self.assertIn("src/a.rs:1", errors[0])

    def test_python_send_fails(self):
        self.assertEqual(len(g.scan(make_repo({"src/a.py": "bus.send(msg)\n"}))), 1)

    def test_python_message_constructor_fails(self):
        self.assertEqual(len(g.scan(make_repo({"tools/x.py": "m = can.Message(arbitration_id=1)\n"}))), 1)

    def test_signalk_send_fails(self):
        self.assertEqual(len(g.scan(make_repo({"plugins/p.ts": "app.emit('nmea2000JsonOut', pgn)\n"}))), 1)

    def test_shell_cansend_fails(self):
        self.assertEqual(len(g.scan(make_repo({"tools/r.sh": "cansend can0 123#00\n"}))), 1)

    def test_tool_folders_are_scanned(self):
        self.assertEqual(len(g.scan(make_repo({"tools/bus-recorder/x.sh": "canplayer -I log\n"}))), 1)

    def test_docs_and_tests_are_not_scanned(self):
        root = make_repo({"docs/a.md": "x", "docs/a.py": "bus.send(1)\n", "tests/t.py": "bus.send(1)\n"})
        self.assertEqual(g.scan(root), [])

    def test_listed_file_with_alert_pgn_passes(self):
        root = make_repo({"src/alert.rs": "let pgn = 126985;\nsock.write_frame(&f)?;\n"}, ["src/alert.rs"])
        self.assertEqual(g.scan(root), [])

    def test_listed_file_with_other_pgn_fails(self):
        root = make_repo({"src/alert.rs": "let pgn: u32 = 127237;\nsock.write_frame(&f)?;\n"}, ["src/alert.rs"])
        errors = g.scan(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("127237", errors[0])

    def test_hex_pgn_is_read(self):
        root = make_repo({"src/alert.rs": "let pgn = 0x1ED00;\nsock.write_frame(&f)?;\n"}, ["src/alert.rs"])
        self.assertEqual(len(g.scan(root)), 1)

    def test_other_file_still_fails_when_one_is_listed(self):
        root = make_repo(
            {"src/alert.rs": "sock.write_frame(&f)?;\n", "src/b.rs": "s.write_frame(&f)?;\n"}, ["src/alert.rs"]
        )
        errors = g.scan(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("src/b.rs", errors[0])

    def test_listed_file_that_does_not_exist_fails(self):
        self.assertEqual(len(g.scan(make_repo({}, ["src/gone.rs"]))), 1)

    def test_missing_allowlist_fails(self):
        root = make_repo({})
        (root / g.ALLOWLIST).unlink()
        self.assertEqual(len(g.scan(root)), 1)

    def test_this_repository_passes(self):
        self.assertEqual(g.scan(Path(__file__).resolve().parent.parent), [])


if __name__ == "__main__":
    unittest.main()
