#!/usr/bin/env python3
"""Cut a small, labelled test fixture from a real `candump -l` capture (ADR-0007).

Offline tool. Standard library only. It reuses the line parser of capture_profile.py.
The fixture goes to eval/fixtures/real-capture-<name>.candump. A manifest
(.json) goes beside it. The manifest says "synthetic": false and names the source.

Window:
  --start and --end are seconds from the first frame of the capture, or UTC
  times (ISO 8601, for example 2026-12-15T10:00:00Z). The window is
  START <= time < END. Both can be mixed.

Assumptions (issue 120, record item O15):
  P1  --keep-claims copies the newest address claim (PGN 60928) of each source
      address from before the start. The copies keep their original time stamps.
      They go at the top of the cut. The manifest lists them.
  P2  The size limit is 1 MiB. --allow-large overrides it.
  P3  A cut keeps all frames in the window. No filter by PGN.

Usage:
  python3 tools/cut_capture.py CAPTURE --start 10 --end 20 --name harbour [--keep-claims]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import capture_profile as cp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = ROOT / "eval" / "fixtures"
MAX_BYTES = 1024 * 1024
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class CutError(Exception):
    """A user error. The tool prints it and exits with code 2."""


def parse_when(text: str, first_time: float) -> float:
    """Return an absolute time (epoch seconds). A plain number is an offset from the first frame."""
    try:
        return first_time + float(text)
    except ValueError:
        pass
    try:
        stamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CutError(f"cannot read time '{text}': use seconds or an ISO 8601 UTC time") from exc
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.timestamp()


def read_frames(path: Path):
    """Return a list of (time, pgn, source, line text) and the count of lines that do not parse."""
    frames = []
    bad = 0
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            if not raw.strip():
                continue
            m = cp.LINE.match(raw)
            if not m or len(m.group(4)) % 2:
                bad += 1
                continue
            _, pgn, source = cp.split_id(int(m.group(3), 16))
            frames.append((float(m.group(1)), pgn, source, raw.rstrip("\r\n")))
    return frames, bad


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def cut(frames, start: float, end: float, keep_claims: bool):
    """Return (claims, window). Each item is a (time, pgn, source, line) tuple."""
    window = [f for f in frames if start <= f[0] < end]
    claims = []
    if keep_claims:
        newest = {}
        for f in frames:
            if f[0] < start and f[1] == cp.PGN_ADDRESS_CLAIM:
                newest[f[2]] = f  # the later line in file order wins
        claims = sorted(newest.values(), key=lambda f: (f[0], f[2]))
    return claims, window


def build(capture: Path, start_text: str, end_text: str, name: str, keep_claims: bool,
          allow_large: bool, out_dir: Path, force: bool = False) -> dict:
    if not NAME_RE.match(name):
        raise CutError("the name can use letters, digits, '-' and '_' only")
    if not capture.is_file():
        raise CutError(f"no such file: {capture}")
    frames, bad = read_frames(capture)
    if not frames:
        raise CutError("the capture has no frames that parse")
    first = frames[0][0]
    start = parse_when(start_text, first)
    end = parse_when(end_text, first)
    if end <= start:
        raise CutError("the end must be after the start")
    claims, window = cut(frames, start, end, keep_claims)
    if not window:
        raise CutError("no frames in the window")

    text = "".join(f[3] + "\n" for f in claims + window)
    size = len(text.encode("utf-8"))
    if size > MAX_BYTES and not allow_large:
        raise CutError(f"the cut is {size} bytes, over the limit of {MAX_BYTES}. Use a shorter window or --allow-large")

    fixture = out_dir / f"real-capture-{name}.candump"
    manifest_path = out_dir / f"real-capture-{name}.json"
    if not force and (fixture.exists() or manifest_path.exists()):
        raise CutError(f"{fixture.name} or its manifest exists. Use --force to replace them")

    side = capture.with_suffix(".txt")
    side_text = side.read_text(encoding="utf-8") if side.is_file() and side != capture else None

    manifest = {
        "name": f"real-capture-{name}",
        "synthetic": False,
        "source_file": capture.name,
        "source_sha256": sha256_file(capture),
        "interface": window[0][3].split()[1],
        "window": {"start": start, "end": end, "start_arg": start_text, "end_arg": end_text},
        "first_frame_time": window[0][0],
        "last_frame_time": window[-1][0],
        "frame_count": len(window),
        "keep_claims": keep_claims,
        "copied_claims": [{"time": c[0], "source": c[2], "line": c[3]} for c in claims],
        "side_file": side.name if side_text is not None else None,
        "side_file_text": side_text,
        "skipped_lines": bad,
        "fault": "",
        "expected_detection": "",
        "requirements": [],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    fixture.write_text(text, encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    manifest["_files"] = [str(fixture), str(manifest_path)]
    manifest["_bytes"] = size
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", type=Path, help="candump -l file")
    ap.add_argument("--start", required=True, help="seconds from the first frame, or UTC time")
    ap.add_argument("--end", required=True, help="seconds from the first frame, or UTC time")
    ap.add_argument("--name", required=True, help="fixture name; the file is real-capture-<name>.candump")
    ap.add_argument("--keep-claims", action="store_true", help="copy the newest address claim of each source from before the start")
    ap.add_argument("--allow-large", action="store_true", help="allow a cut over 1 MiB")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="default: eval/fixtures")
    ap.add_argument("--force", action="store_true", help="replace existing output files")
    args = ap.parse_args(argv)
    try:
        m = build(args.capture, args.start, args.end, args.name, args.keep_claims,
                  args.allow_large, args.out_dir, args.force)
    except CutError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {m['_files'][0]} ({m['frame_count']} frames, {len(m['copied_claims'])} claims, {m['_bytes']} bytes)")
    print(f"wrote {m['_files'][1]}")
    if m["skipped_lines"]:
        print(f"warning: {m['skipped_lines']} lines did not parse and are not in the cut", file=sys.stderr)
    print("Fill in fault, expected_detection and requirements in the manifest.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
