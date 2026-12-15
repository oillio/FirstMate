#!/usr/bin/env python3
"""Advisory guard: fail on any CAN or NMEA 2000 transmit code outside the ADR-0002 allowlist.

Standard library only. This is a text tripwire. It is not proof (ADR-0002, Consequences).

Rules:
  1. A transmit call or a CAN frame constructor may appear only in a file listed in
     `transmit_files` in tools/transmit-allowlist.json.
  2. In a listed file, each PGN number must be in `allowed_pgns`.
  3. The file tools/transmit-allowlist.json must exist and be valid.

There is no inline suppression comment on purpose.
Usage: python3 tools/check_transmit_guard.py [ROOT]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWLIST = "tools/transmit-allowlist.json"
SUFFIXES = {".rs", ".py", ".ts", ".tsx", ".js", ".mjs", ".cjs", ".c", ".h", ".cpp", ".go", ".sh", ".service"}
SKIP_DIRS = {".git", "node_modules", "target", "dist", "build", "__pycache__", ".venv", "venv", "data", "docs", "tests"}
# The guard and its own files describe the patterns. They are not scanned.
SKIP_FILES = {"tools/check_transmit_guard.py"}

# (name, regex). Each regex finds a call or a command that puts a frame on a bus.
SINKS = [
    ("rust frame write", r"\bwrite_frame\b|\bsend_frame\b|\bwrite_all_frames\b"),
    ("rust frame constructor", r"\bCan(?:Data|Fd|Remote)?Frame::(?:new|from_raw_id|init)\b|\bFrame::new\b"),
    ("python-can send", r"\bbus\.send\(|\.send_periodic\(|\bcan\.Message\("),
    ("signalk/canboat send", r"\bsendPGN\b|\bsendPgn\b|nmea2000JsonOut|nmea2000out|\bnmea2000Out\b"),
    ("socketcan tool", r"\b(?:cansend|cangen|canplayer|cansequence|isotpsend|isotpperf)\b"),
    ("raw can socket write", r"\bPF_CAN\b|\bAF_CAN\b"),
]
SINK_RES = [(name, re.compile(rx)) for name, rx in SINKS]
PGN_RE = re.compile(r"pgn.{0,16}?(?<![0-9A-Za-z])(0x[0-9a-fA-F]+|\d{4,6})(?![0-9A-Za-z])", re.IGNORECASE)


def load_allowlist(root: Path) -> tuple[dict | None, list[str]]:
    path = root / ALLOWLIST
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        pgns = {int(p) for p in data["allowed_pgns"]}
        files = [str(f) for f in data["transmit_files"]]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, [f"{ALLOWLIST}: missing or invalid ({exc.__class__.__name__}: {exc})"]
    return {"pgns": pgns, "files": set(files)}, []


def code_files(root: Path):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts) or rel.as_posix() in SKIP_FILES:
            continue
        if path.is_file() and path.suffix in SUFFIXES:
            yield path, rel.as_posix()


def scan(root: Path) -> list[str]:
    allow, errors = load_allowlist(root)
    if allow is None:
        return errors
    for name in sorted(allow["files"]):
        if not (root / name).is_file():
            errors.append(f"{ALLOWLIST}: transmit_files entry '{name}' does not exist")
    for path, rel in code_files(root):
        allowed_here = rel in allow["files"]
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            for name, rx in SINK_RES:
                if rx.search(line) and not allowed_here:
                    errors.append(
                        f"{rel}:{number}: {name} outside the transmit allowlist (ADR-0002). "
                        f"Only alert messages may go on the bus."
                    )
            if allowed_here:
                for match in PGN_RE.finditer(line):
                    value = int(match.group(1), 0)
                    if value not in allow["pgns"]:
                        errors.append(f"{rel}:{number}: PGN {value} is not in allowed_pgns (ADR-0002).")
    return errors


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors = scan(root)
    for line in errors:
        print(f"ERROR {line}")
    if errors:
        print(f"FAIL: {len(errors)} transmit guard error(s)")
        return 1
    print("PASS: no transmit code outside the ADR-0002 allowlist")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
