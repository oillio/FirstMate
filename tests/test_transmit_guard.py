"""Tests for tools/check_transmit_guard.py. Each test makes a small repository in a temporary folder."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_transmit_guard as g  # noqa: E402

ALERT_PGNS = (126983, 126984, 126985, 126986, 126987, 126988)


def make_repo(files: dict[str, str], transmit=(), receive=(), pgns=ALERT_PGNS) -> Path:
    root = Path(tempfile.mkdtemp())
    allow = {"allowed_pgns": list(pgns), "transmit_files": list(transmit), "receive_only_files": list(receive)}
    files = {g.ALLOWLIST: json.dumps(allow), **files}
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


# One transmit pattern in each case. Each must fail in a file that is not listed.
MUST_FAIL = {
    "rust write_frame": ("src/a.rs", "sock.write_frame(&f)?;\n"),
    "rust write_frame_insist": ("src/a.rs", "s.write_frame_insist(&f)?;\n"),
    "rust transmit": ("src/a.rs", "can.transmit(&frame)?;\n"),
    "rust raw libc socket": (
        "crates/x/src/a.rs",
        "let s = libc::socket(libc::AF_CAN, libc::SOCK_RAW, libc::CAN_RAW);\n",
    ),
    "rust socketcan use": ("src/a.rs", "use socketcan::CanSocket;\n"),
    "rust embedded_can use": ("src/a.rs", "use embedded_can::Frame;\n"),
    "rust frame constructor": ("src/a.rs", "let f = CanDataFrame::new(id, &data);\n"),
    "python bus.send": ("src/a.py", "bus.send(msg)\n"),
    "python self._bus.send": ("src/a.py", "self._bus.send(m)\n"),
    "python b.send via import": ("src/a.py", "import can\nb = can.Bus()\nb.send(m)\n"),
    "python import alias": ("src/a.py", "from can import Message as M\nm = M(arbitration_id=1)\n"),
    "python can.Message": ("tools/x.py", "m = can.Message(arbitration_id=1)\n"),
    "python send_periodic": ("src/a.py", "task = bus.send_periodic(m, 1.0)\n"),
    "python raw socket": ("src/a.py", "s = socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW)\n"),
    "serial write to gateway": ("src/a.py", "ser = serial.Serial('/dev/ttyUSB0')\nser.write(frame)\n"),
    "udp gateway": ("src/a.py", "sock.sendto(b'x', (gw, 1457))\n"),
    "actisense": ("src/a.py", "frame = actisense_encode(x)\n"),
    "ydgw raw": ("src/a.py", "line = 'YDRAW ' + data\n"),
    "signalk emit": ("plugins/p.ts", "app.emit('nmea2000JsonOut', pgn)\n"),
    "signalk sendPGN": ("plugins/p.ts", "app.sendPGN(x)\n"),
    "signalk putSelfPath": ("plugins/p.ts", "app.putSelfPath('steering.autopilot.target.headingTrue', x)\n"),
    "signalk registerPutHandler": ("plugins/p.ts", "app.registerPutHandler(ctx, path, cb)\n"),
    "signalk fetch PUT": ("plugins/p.ts", "fetch(url + '/signalk/v1/api/vessels/self/x', { method: 'PUT' })\n"),
    "signalk websocket put": (
        "plugins/p.js",
        "ws.send(JSON.stringify({ requestId: 1, put: { path: 'x', value: 1 } }))\n",
    ),
    "shell cansend": ("tools/r.sh", "cansend can0 123#00\n"),
    "shell canplayer": ("tools/bus-recorder/x.sh", "canplayer -I log\n"),
    "shebang script with no suffix": ("tools/run", "#!/bin/sh\ncansend can0 1#00\n"),
    "yaml compose": ("deploy/compose.yml", "command: canplayer -I /log\n"),
    "makefile": ("Makefile", "replay:\n\tcanplayer -I log\n"),
    "systemd unit": ("tools/x.service", "ExecStart=/usr/bin/cangen can0\n"),
    "toml dependency": ("crates/x/Cargo.toml", '[dependencies]\nsocketcan = "3"\n'),
    "signalk settings json": ("config/settings.json", '{"nmea2000": {"enabled": true}}\n'),
    "jsx": ("plugins/a.jsx", "app.emit('nmea2000JsonOut', x)\n"),
    "mts": ("plugins/a.mts", "app.emit('nmea2000JsonOut', x)\n"),
    "cts": ("plugins/a.cts", "app.sendPGN(x)\n"),
    "cc": ("src/a.cc", "int s = socket(AF_CAN, 3, 1);\n"),
    "cxx": ("src/a.cxx", "int s = socket(PF_CAN, 3, 1);\n"),
    "hh": ("src/a.hh", "#define X CAN_RAW\n"),
    "inc": ("src/a.inc", "let s = libc::socket(libc::AF_CAN, 3, 1);\n"),
    "python numeric socket": ("src/a.py", "s = socket.socket(29, 3, 1)\ns.send(frame)\n"),
    "rust numeric socket": ("src/a.rs", "let s = libc::socket(29, libc::SOCK_RAW, 1);\n"),
    "python nmea2000 package": ("src/a.py", "from nmea2000 import Message\n"),
    "rust canboat use": ("src/tx.rs", "use canboat::{Database, EncodeValue, Frame};\n"),
    "rust canboat path": ("src/tx.rs", "let db = canboat::Database::new();\n"),
    "cargo canboat dependency": ("Cargo.toml", 'canboat = { version = "=10.0.0", features = ["decode"] }\n'),
    "cargo canboat workspace": ("crates/x/Cargo.toml", "canboat.workspace = true\n"),
    "rust port write_all": ("src/tx.rs", "port.write_all(&[0])?;\n"),
    "rust serial_port write": ("src/tx.rs", "self.port.write(&b)?;\n"),
    "rust extern crate canboat": ("src/tx.rs", "extern crate canboat;\n"),
    "rust extern crate alias": ("src/tx.rs", "extern crate canboat as cb;\nout.write_all(&bytes)?;\n"),
    "rust pub extern crate": ("src/tx.rs", "pub extern crate socketcan;\n"),
    "rust pub extern crate canboat": ("src/tx.rs", "pub extern crate canboat;\n"),
    "cargo table dependency": ("Cargo.toml", '[dependencies.canboat]\nversion = "1"\n'),
    "cargo socketcan table": ("Cargo.toml", '[workspace.dependencies.socketcan]\nversion = "3"\n'),
    "cargo canboat version": ("Cargo.toml", 'canboat.version = "=10"\n'),
    "cargo canboat path": ("Cargo.toml", 'canboat.path = "../canboat"\n'),
    "g5 abs use": ("src/tx.rs", "use ::canboat as cb;\n"),
    "g5 pub abs use": ("src/tx.rs", "pub use ::canboat as cb;\n"),
    "g5 pub crate": ("src/tx.rs", "pub(crate) use canboat as cb;\n"),
    "g5 pub super": ("src/tx.rs", "pub(super) use canboat as cb;\n"),
    "g5 pub in": ("src/tx.rs", "pub(in crate::tx) use canboat as cb;\n"),
    "g5 pub crate extern": ("src/tx.rs", "pub(crate) extern crate canboat as cb;\n"),
    "g5 macro_use one line": (
        "src/tx.rs",
        "#[macro_use] extern crate canboat as cb;\n",
    ),
    "g5 dotted dep": ("Cargo.toml", 'dependencies.canboat = "1"\n'),
    "g5 dotted dep version": ("Cargo.toml", 'dependencies.canboat.version = "1"\n'),
    "g5 workspace dotted dep": (
        "Cargo.toml",
        'workspace.dependencies.canboat = "1"\n',
    ),
    "g6 use colons": ("src/tx.rs", "use::canboat as cb;\n"),
    "g6 use colons space after": ("src/tx.rs", "use:: canboat as cb;\n"),
    "g6 use space colons": ("src/tx.rs", "use :: canboat as cb;\n"),
    "g6 pub crate colons": ("src/tx.rs", "pub(crate) use::canboat as cb;\n"),
    "g6 tree": ("src/tx.rs", "use::{canboat as cb};\n"),
    "g6 tree space": ("src/tx.rs", "use ::{canboat as cb};\n"),
    "g6 tree spaced": ("src/tx.rs", "use :: { canboat as cb };\n"),
    "g6 package rename": ("Cargo.toml", 'cb = { package = "canboat", version = "1" }\n'),
    "g6 target table": ("Cargo.toml", "[target.'cfg(unix)'.dependencies.canboat]\n"),
    "g6 socketcan alias": ("src/tx.rs", "extern crate socketcan as sc;\n"),
    "g7 slashes in string": ("src/tx.rs", 'fn h() { let _ = "http://example.com"; use::canboat as cb; }\n'),
    "g7 block marks in strings": ("src/tx.rs", 'fn h() { let _ = "/*";\nuse::canboat as cb;\nlet _ = "*/"; }\n'),
    "g7 a//b string": ("src/tx.rs", 'fn t() { let _ = "a//b"; use::{canboat as cb}; }\n'),
    "g7 toml hash in string": ("Cargo.toml", 'cb = { git = "https://github.com/e/r.git#v1", package = "canboat" }\n'),
    "g7 raw string": ("src/tx.rs", 'let _ = r#"//"#; use::canboat as cb;\n'),
    "g7 char literal": ("src/tx.rs", "let _ = '/'; let _ = '/'; use::canboat as cb;\n"),
    "g7 toml literal string": ("Cargo.toml", "x = '# not a comment'; cb = { package = 'canboat' }\n"),
    "g7 nested block": ("src/tx.rs", "/* a /* b */ still comment */ use::canboat as cb;\n"),
    "g8 c raw string comment": ("src/tx.rs", 'fn h() { let _ = cr#"a"/*"#; use::canboat as cb; }\n'),
    "g8 c raw string slashes": ("src/tx.rs", 'fn h() { let _ = cr#"foo " // hide"#; use::canboat as cb; }\n'),
    "g8 c string": ("src/tx.rs", 'let _ = c"http://example.com"; use::canboat as cb;\n'),
    "g8 br raw string": ("src/tx.rs", 'let _ = br#"a"/*"#; use::canboat as cb;\n'),
    "g9 comment between object and method": (
        "src/tx.rs",
        "fn h(port: &mut W) {\n    port/*c*/.write_all(&[0]).ok();\n}\n",
    ),
    "g9 method on next line": ("src/tx.rs", "fn h(port: &mut W) {\n    port\n    .write_all(&[0]).ok();\n}\n"),
    "g9 bus comment send": ("src/tx.rs", "fn h<B>(bus: B) { bus/*c*/.send(1); }\n"),
    "g9 js chain": ("plugins/p.js", "port\n  .write(frame)\n"),
    "g9 python backslash": ("src/a.py", "bus \\\n  .send(m)\n"),
    "dir named data": ("src/data/tx.py", "bus.send(m)\n"),
    "dir named build": ("src/build/tx.py", "bus.send(m)\n"),
    "dir named docs": ("src/docs/tx.py", "bus.send(m)\n"),
    "dir named tests": ("crates/x/tests/tx.rs", "s.write_frame(&f)?;\n"),
    "dir named dist": ("crates/x/dist/tx.js", "app.sendPGN(x)\n"),
    "deep folder": ("a/b/c/d/e/f.py", "bus.send(m)\n"),
    "c socket": ("src/a.c", "int s = socket(PF_CAN, SOCK_RAW, CAN_RAW);\n"),
    "go sendto": ("src/a.go", "conn.sendto(b)\n"),
}


class TransmitGuardTests(unittest.TestCase):
    def test_repo_without_code_passes(self):
        self.assertEqual(g.scan(make_repo({"README.md": "x"})), [])

    def test_every_transmit_pattern_fails(self):
        missed = []
        for name, (path, text) in MUST_FAIL.items():
            if not g.scan(make_repo({path: text})):
                missed.append(name)
        self.assertEqual(missed, [])

    def test_listed_transmit_file_may_send_alert_pgns(self):
        root = make_repo({"src/alert.rs": "const P: u32 = 126985;\nsock.write_frame(&f)?;\n"}, ["src/alert.rs"])
        self.assertEqual(g.scan(root), [])

    def test_receive_only_file_may_use_library_but_not_send(self):
        ok = make_repo({"src/rx.py": "import can\nmsg = bus.recv()\n"}, receive=["src/rx.py"])
        self.assertEqual(g.scan(ok), [])
        bad = make_repo({"src/rx.py": "import can\nbus.send(m)\n"}, receive=["src/rx.py"])
        self.assertGreaterEqual(len(g.scan(bad)), 1)

    def test_receive_only_file_may_not_call_any_send_or_write_method(self):
        for text in (
            "(port).write_all(&[0]).ok();\n",
            "(&mut *port).write_all(&[0]);\n",
            "{port}.write_all(&[0]);\n",
            "port/*c*/.write(frame)\n",
            "port?.write(frame)\n",
            "x\n  .send(m)\n",
            "print((bus # hide\n.send(1)))\n",
            'write!(out, "x")?;\n',
            'writeln!(port, "x")?;\n',
            "Write::write_all(port, &[0]);\n",
            'std::net::UdpSocket::send_to(sock, &[0x18], "127.0.0.1:9");\n',
            "port.try_write(&[7]);\n",
            "libc::write(fd, buf, 1);\n",
            "libc::send(fd, buf, 1, 0);\n",
            "bus.write\\\n(b'x')\n",
            "send (x)\n",
            'write!{port, "AB"}\n',
            'write![port, "CD"]\n',
            'writeln!{port, "E"}\n',
            "W::write_all::<u8>(&mut port, &[9], 0);\n",
            "port.write_all::<u8>(&[8], 0);\n",
            "(Write::write_all)(&mut port, &[7]);\n",
            '(bus.write)(b"x")\n',
            "use std::io::{copy};\ncopy(&mut src, &mut port)\n",
            "use std::io::*;\ncopy(&mut src, &mut port)\n",
            "std::io::/*c*/copy(&mut src, &mut port)\n",
            "std::io::\n    copy(&mut src, &mut port)\n",
            "std::io :: copy(&mut src, &mut port)\n",
            "shutil.copyfileobj(src, bus)\n",
            'fwrite("NMEA", 1, 4, port);\n',
            "print(data, file=bus)\n",
            "let s = std::net::UdpSocket::bind(a)?;\n",
            "let f = std::fs::File::create(p)?;\n",
            "use tokio::net::UdpSocket;\n",
            "fn g(w: &mut dyn Write) {}\n",
            "libc::pwrite(fd, buf, 1, 0);\n",
            "std::io::copy(&mut src, &mut port)?;\n",
        ):
            name = "src/rx.rs" if "!" in text or "port" in text else "src/rx.py"
            root = make_repo({name: "use canboat::Frame;\n" + text}, receive=[name])
            self.assertGreaterEqual(len(g.scan(root)), 1, text)

    def test_receive_only_file_may_display_and_comment(self):
        text = 'use canboat::Frame;\nfn output(x: u8) -> u8 { x }\nfn input_len() -> usize { 0 }\n#[derive(Clone, Copy)]\nstruct P;\nimpl X { fn f(&self, f: &mut F) { write!(f, "x") } }\n// port.write_all(x)\n'
        self.assertEqual(g.scan(make_repo({"src/rx.rs": text}, receive=["src/rx.rs"])), [])

    def test_receive_code_without_a_library_passes(self):
        root = make_repo(
            {"src/rx.rs": "let n = rx.recv().await;\nlet f = parse(&bytes);\n", "src/t.py": "tx.send(1)\n"}
        )
        self.assertEqual(g.scan(root), [])

    def test_unrelated_code_is_not_flagged(self):
        prose = "// reads SocketCAN candump files. canboat names the PGN. NMEA2000 bus.\n"
        self.assertEqual(
            g.scan(make_repo({"src/a.rs": prose, "eval/x.json": '{"fault": "' + prose.strip() + '"}'})), []
        )
        prose = "// canboat names the PGN fields. See the canboat project. report.write(x)\n"
        self.assertEqual(g.scan(make_repo({"src/lib.rs": prose, "tools/g.py": "# canboat database\n"})), [])
        comments = "// canboat in a line comment\n/* canboat\n in a block comment */\nlet a = 1; // socketcan\n"
        self.assertEqual(g.scan(make_repo({"src/a.rs": comments, "Cargo.toml": "# canboat\n[package]\n"})), [])
        tricky = "// canboat\nlet s = 'a'; // canboat\nfn f<'a>(x: &'a str) {} /* canboat */\n"
        self.assertEqual(g.scan(make_repo({"src/a.rs": tricky})), [])
        commented = "// bus.send(m) in a comment\n/* port.write_all(x) */\n"
        self.assertEqual(g.scan(make_repo({"src/a.rs": commented})), [])
        text = "report.write(x)\nscanner.write(y)\nresult = transport_name\nprint('put the file here')\n"
        self.assertEqual(g.scan(make_repo({"src/a.py": text, "src/b.rs": "tx.send(msg).await?;\n"})), [])

    def test_top_level_docs_tests_data_are_not_scanned(self):
        root = make_repo({"docs/a.py": "bus.send(1)\n", "tests/t.py": "bus.send(1)\n", "data/d.py": "bus.send(1)\n"})
        self.assertEqual(g.scan(root), [])

    def test_work_tree_skips_build_folders(self):
        root = make_repo(
            {"plugins/node_modules/x/i.js": "app.sendPGN(1)\n", "crates/target/debug/x.rs": "s.transmit(1)\n"}
        )
        self.assertEqual(g.scan(root), [])

    def test_committed_source_in_folders_named_like_build_output_fails(self):
        # In a head tree (a commit), these folders hold source. They must be scanned.
        files = {
            "src/target/mod.rs": "sock.write_frame(&f)?;\n",
            "src/node_modules/hide.js": "app.sendPGN(1)\n",
            "src/venv/tx.py": "bus.send(m)\n",
            "src/.venv/tx.py": "bus.send(m)\n",
            "src/__pycache__/tx.py": "bus.send(m)\n",
        }
        for path, text in files.items():
            errors = g.scan(make_repo({}), make_repo({path: text}))
            self.assertGreaterEqual(len(errors), 1, path)

    def test_lfs_pointer_in_a_committed_target_folder_fails(self):
        pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 1\n"
        errors = g.scan(make_repo({}), make_repo({"src/target/x.bin": pointer}))
        self.assertEqual(len(errors), 1)

    def test_other_pgns_in_a_listed_file_fail(self):
        for text in (
            "let pgn: u32 = 127237;\n",
            "const AP: u32 = 127237;\n",
            "let pgn =\n    127237;\n",
            "let p = 127_237;\n",
            "let p = 0x1F105;\n",
            "let id = 0x09F10D00;\n",  # 29-bit CAN ID that holds PGN 127245
            "let p = 126208;\n",
            "let p = 60928;\n",
        ):
            root = make_repo({"src/alert.rs": text}, ["src/alert.rs"])
            self.assertEqual(len(g.scan(root)), 1, text)

    def test_sizes_and_years_in_a_listed_file_pass(self):
        text = "let a = 65536;\nlet b = 131071;\nlet c = 2016;\nlet d = [0u8; 8];\n// pgn spec from 2016\n"
        self.assertEqual(g.scan(make_repo({"src/alert.rs": text}, ["src/alert.rs"])), [])

    def test_alert_pgn_as_can_id_passes(self):
        # PGN 126985 = 0x1F009. CAN ID: priority 6, PGN, source 0x23.
        root = make_repo({"src/alert.rs": "let id = 0x19F00923;\n"}, ["src/alert.rs"])
        self.assertEqual(g.scan(root), [])

    def test_other_file_still_fails_when_one_is_listed(self):
        root = make_repo(
            {"src/alert.rs": "s.write_frame(&f)?;\n", "src/b.rs": "s.write_frame(&f)?;\n"}, ["src/alert.rs"]
        )
        errors = g.scan(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("src/b.rs", errors[0])

    def test_listed_file_that_does_not_exist_fails(self):
        self.assertEqual(len(g.scan(make_repo({}, ["src/gone.rs"]))), 1)
        self.assertEqual(len(g.scan(make_repo({}, receive=["src/gone.rs"]))), 1)

    def test_missing_or_broken_allowlist_fails(self):
        root = make_repo({})
        (root / g.ALLOWLIST).write_text("{", encoding="utf-8")
        self.assertEqual(len(g.scan(root)), 1)
        (root / g.ALLOWLIST).unlink()
        self.assertEqual(len(g.scan(root)), 1)

    def test_old_allowlist_without_receive_key_fails(self):
        root = make_repo({})
        (root / g.ALLOWLIST).write_text('{"allowed_pgns": [], "transmit_files": []}', encoding="utf-8")
        self.assertEqual(len(g.scan(root)), 1)

    def test_include_and_path_modules_fail_outside_transmit_files(self):
        # Opus round 6, R9. Code in a file that the scan does not read must not enter a scanned file.
        cases = {
            "path attribute": 'use canboat::decode;\n#[path = "tx.txt"] mod tx;\n',
            "path attribute, spaced": '# [ path="tx.txt" ]\nmod tx;\n',
            "inner path attribute": '#![path = "tx.txt"]\n',
            "include macro": 'pub fn g() { include!("hidden.in"); }\n',
            "include macro, spaced": 'pub fn g() { include ! ["hidden.in"]; }\n',
            # Opus round 7, R10.
            "path in cfg_attr": '#[cfg_attr(all(), path = "tx.txt")]\nmod tx;\n',
            "path in nested cfg_attr": '#[cfg_attr(all(), cfg_attr(all(), path = "tx.txt"))]\nmod tx;\n',
            "include renamed": 'use std::include as inc;\nfn f() { let v: u32 = inc!("hidden.in"); }\n',
            "include re-export": "pub use core::include as i;\n",
            # Opus round 8, R11. A "]" before "path =" must not stop the match.
            "path after bracket in string": '#[cfg_attr(not(feature = "]"), path = "tx.txt")]\nmod tx;\n',
            "path after bracket in doc string": '#[cfg_attr(all(), doc = "]", path = "tx.txt")]\nmod tx;\n',
            "path after empty bracket group": '#[cfg_attr(all(), rustfmt::skip[], path = "tx.txt")]\nmod tx;\n',
            # Opus round 9, R12. The raw identifier r#path is the path attribute.
            "raw path attribute": '#[r#path = "tx.txt"]\nmod tx;\n',
            "raw path in cfg_attr": '#[cfg_attr(all(), r#path = "tx.txt")]\nmod tx;\n',
            # Opus round 10, R13. A macro metavariable can supply the word "path".
            "metavariable ident": 'macro_rules! m { ($a:ident) => { #[$a = "tx.txt"] mod tx; } }\nm!(path);\n',
            "metavariable tt": 'macro_rules! m { ($a:tt) => { #[$a = "tx.txt"] mod tx; } }\nm!(path);\n',
            "metavariable in cfg_attr": 'macro_rules! m { ($a:ident) => { #[cfg_attr(all(), $a = "tx.txt")] mod tx; } }\n',
        }
        for label, text in cases.items():
            for receive in ([], ["src/core/rx.rs"]):
                root = make_repo({"src/core/rx.rs": text}, receive=receive)
                errors = [e for e in g.scan(root) if "include! or #[path]" in e]
                self.assertEqual(len(errors), 1, f"{label}, receive={receive}")

    def test_include_str_and_path_in_comments_pass(self):
        text = (
            '// include!("x") and #[path = "y"] in a comment\n'
            'const A: &str = include_str!("a.txt");\n'
            'const B: &[u8] = include_bytes!("b.bin");\n'
            "let path = 1;\n"
            "struct S { path: u8 }\n"
            "fn h() { f(a, r#path); }\n"
            "macro_rules! d { ($(#[$m:meta])* struct $n:ident;) => { $(#[$m])* struct $n; }; }\n"
            "macro_rules! v { ($x:expr) => { f($x) }; }\n"
            "macro_rules! c { ($a:expr, $b:expr) => { assert!($a == $b) }; }\n"
        )
        self.assertEqual(g.scan(make_repo({"src/core/rx.rs": text}, receive=["src/core/rx.rs"])), [])

    def test_head_allowlist_change_is_used_and_noted(self):
        # One pull request adds the first transmit file and lists it. adr-approval guards the allowlist.
        base = make_repo({})
        head = make_repo({"src/alert.rs": "s.write_frame(&f)?;\nconst P: u32 = 126985;\n"}, transmit=["src/alert.rs"])
        notes = []
        self.assertEqual(g.scan(base, head, notes), [])
        self.assertEqual(len(notes), 1)

    def test_head_allowlist_does_not_excuse_other_files(self):
        base = make_repo({})
        head = make_repo(
            {"src/alert.rs": "s.write_frame(&f)?;\n", "src/b.rs": "s.write_frame(&f)?;\n"}, ["src/alert.rs"]
        )
        errors = g.scan(base, head)
        self.assertEqual(len(errors), 1)
        self.assertIn("src/b.rs", errors[0])

    def test_unchanged_head_allowlist_gives_no_note(self):
        notes = []
        self.assertEqual(g.scan(make_repo({}), make_repo({}), notes), [])
        self.assertEqual(notes, [])

    def test_head_that_deletes_the_allowlist_fails(self):
        head = make_repo({})
        (head / g.ALLOWLIST).unlink()
        self.assertEqual(len(g.scan(make_repo({}), head)), 1)

    def test_head_that_breaks_the_allowlist_fails(self):
        head = make_repo({})
        (head / g.ALLOWLIST).write_text("{", encoding="utf-8")
        self.assertEqual(len(g.scan(make_repo({}), head)), 1)

    def test_cli_note_and_exit_code(self):
        base = make_repo({})
        head = make_repo({"src/b.rs": "s.write_frame(&f)?;\n"})
        self.assertEqual(g.main(["x", "--head", str(head), str(base)]), 1)

    def test_head_tree_with_clean_code_passes(self):
        base = make_repo({})
        head = make_repo({"src/x.rs": "let a = 1;\n"})
        self.assertEqual(g.scan(base, head), [])

    def test_symlink_in_the_tree_fails(self):
        root = make_repo({"notes/tx.txt": "bus.send(m)\n"})
        (root / "src").mkdir()
        (root / "src" / "tx.py").symlink_to(root / "notes" / "tx.txt")
        errors = g.scan(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("symlink", errors[0])

    def test_symlink_in_a_skipped_folder_is_ignored(self):
        root = make_repo({"x.txt": "y"})
        (root / "node_modules").mkdir()
        (root / "node_modules" / "l").symlink_to(root / "x.txt")
        self.assertEqual(g.scan(root), [])

    def test_export_ignores_gitattributes(self):
        repo = make_repo({".gitattributes": "src/** export-ignore\n", "src/tx.py": "bus.send(m)\n", "src/ln.py": ""})
        (repo / "src" / "ln.py").unlink()
        (repo / "src" / "ln.py").symlink_to("tx.py")
        run = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True)  # noqa: E731
        run("init", "-q")
        run("add", "-A")
        run("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", "x")
        # git archive would leave out src/. The export must keep it.
        out = Path(tempfile.mkdtemp())
        cwd = os.getcwd()
        os.chdir(repo)
        try:
            g.export_tree("HEAD", out)
        finally:
            os.chdir(cwd)
        self.assertTrue((out / "src" / "tx.py").is_file())
        self.assertFalse((out / "src" / "ln.py").is_symlink())  # a placeholder file, never a symlink
        errors = g.scan(make_repo({}), out)
        self.assertEqual(len(errors), 2)  # the send, and the symlink

    def test_export_never_writes_outside_the_folder(self):
        # Two entries named "a": a symlink to an outside folder, then a folder "a" that holds x.py.
        repo = make_repo({})
        run = lambda *a, **k: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, **k)  # noqa: E731
        run("init", "-q")
        outside = Path(tempfile.mkdtemp())
        link = run("hash-object", "-w", "--stdin", input=str(outside).encode()).stdout.decode().strip()
        blob = run("hash-object", "-w", "--stdin", input=b"owned\n").stdout.decode().strip()
        sub = run("mktree", input=f"100644 blob {blob}\tx.py\n".encode()).stdout.decode().strip()
        listing = f"120000 blob {link}\ta\n040000 tree {sub}\ta\n"
        tree = run("mktree", input=listing.encode()).stdout.decode().strip()
        out = Path(tempfile.mkdtemp()) / "exp"
        cwd = os.getcwd()
        os.chdir(repo)
        try:
            with self.assertRaises(SystemExit):
                g.export_tree(tree, out)
        finally:
            os.chdir(cwd)
        self.assertEqual(list(outside.iterdir()), [])

    def test_export_rejects_unsafe_paths(self):
        for bad in ("../x.py", "/abs/x.py", "a/../b.py", "a//b.py", "./c.py"):
            listing = f"100644 blob {'0' * 40}\t{bad}\0".encode()
            fake = subprocess.CompletedProcess([], 0, stdout=listing)
            real_run = subprocess.run
            subprocess.run = lambda *a, **k: fake  # noqa: B023
            try:
                with self.assertRaises(SystemExit, msg=bad):
                    g.export_tree("HEAD", Path(tempfile.mkdtemp()))
            finally:
                subprocess.run = real_run

    def test_lfs_pointer_fails(self):
        pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 12\n"
        errors = g.scan(make_repo({"src/tx.py": pointer}))
        self.assertEqual(len(errors), 1)
        self.assertIn("LFS", errors[0])

    def test_gitattributes_filter_fails(self):
        for text in ("*.py filter=lfs diff=lfs merge=lfs -text\n", "src/** filter = x\n"):
            errors = g.scan(make_repo({".gitattributes": text}))
            self.assertEqual(len(errors), 1, text)

    def test_plain_gitattributes_passes(self):
        self.assertEqual(g.scan(make_repo({".gitattributes": "* text=auto\n*.png binary\n"})), [])

    def test_workflow_scans_a_committed_tree_on_push_and_pull_request(self):
        text = (Path(__file__).resolve().parent.parent / ".github/workflows/transmit-guard.yml").read_text()
        steps = text.split("      - name: ")[1:]
        scan_steps = [s for s in steps if "check_transmit_guard" in s or "guard.py" in s]
        self.assertEqual(len(scan_steps), 2)
        for step in scan_steps:
            self.assertIn("--export", step)
            self.assertIn("--head", step)

    def test_committed_tree_of_this_repository_passes(self):
        root = Path(__file__).resolve().parent.parent
        out = Path(tempfile.mkdtemp())
        cwd = os.getcwd()
        os.chdir(root)
        try:
            g.export_tree("HEAD", out)
        finally:
            os.chdir(cwd)
        self.assertEqual(g.scan(root, out), [])

    def test_comment_stripping_keeps_the_line_count_on_real_files(self):
        root = Path(__file__).resolve().parent.parent
        files = list(root.glob("src/**/*.rs")) + list(root.glob("**/Cargo.toml"))
        self.assertTrue(files)
        for path in files:
            if "target" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            stripped = g.strip_comments(path.suffix, text)
            self.assertEqual(len(stripped.splitlines()), len(text.splitlines()), path)

    def test_this_repository_passes(self):
        self.assertEqual(g.scan(Path(__file__).resolve().parent.parent), [])

    def test_adr_0016_blocks_receive_and_command_pgns_in_a_listed_file(self):
        repo = Path(__file__).resolve().parent.parent
        allow = json.loads((repo / g.ALLOWLIST).read_text(encoding="utf-8"))
        self.assertEqual(allow["adr"], "ADR-0016")
        allowed = set(allow["allowed_pgns"])
        expected = {
            59392,
            59904,
            60928,
            126464,
            126983,
            126985,
            126987,
            126988,
            126993,
            126996,
            126998,
        }
        self.assertEqual(allowed, expected)
        pgns = tuple(sorted(allowed))
        root = make_repo({"src/alert.rs": "let p = 60928;\n"}, ["src/alert.rs"], pgns=pgns)
        self.assertEqual(g.scan(root), [])
        for pgn in (126984, 126986, 126208):
            self.assertNotIn(pgn, allowed)
            root = make_repo({"src/alert.rs": f"let p = {pgn};\n"}, ["src/alert.rs"], pgns=pgns)
            errors = g.scan(root)
            self.assertEqual(len(errors), 1, pgn)
            self.assertIn(str(pgn), errors[0])


if __name__ == "__main__":
    unittest.main()
