#!/usr/bin/env python3
"""Cut a small, labelled test fixture from a real `candump -l` capture (ADR-0007).

Offline tool. Standard library only. It reuses the line parser of capture_profile.py.
The fixture goes to eval/fixtures/real-capture-<name>.candump. A manifest
(.json) goes beside it. The manifest says "synthetic": false and names the source.

Window:
  --start and --end are seconds from the first frame of the capture, or UTC
  times (ISO 8601, for example 2026-12-15T10:00:00Z). The window is
  START <= time < END. Both can be mixed.

Personal data (hard rule 8, ADR-0011, issue 128):
  A real capture holds the boat position, the own MMSI and name, and serial
  numbers. There is no default output directory: --out-dir is required.
  The tool finds a public First Mate checkout from the output path, not from
  its own place (a worktree or a copy of tools/ gives the same result). If
  --out-dir is inside one, the tool refuses a cut that holds a PGN that is not
  in the allowlist SAFE_PGNS, unless you give --allow-personal-data. The tool
  does not copy the side file text unless you give --include-side-file-text.

Edge effects:
  A cut at START or END can split a fast-packet message. The manifest has
  "split_messages" (a count) and "edge_note". A replay of the cut can show
  reassembly errors that are not in the real stream. A transport session
  (ISO 11783 TP, NMEA 2000 ISO) can split in the same way, and the tool does not count it.
  With --keep-claims, the manifest lists each address that more than one NAME
  claimed before START ("claim_contests"). The cut shows only the newest claim.

Assumptions (issue 120, record item O15):
  P1  --keep-claims copies the newest address claim (PGN 60928) of each source
      address from before the start. The copies keep their original time stamps.
      They go at the top of the cut. The manifest lists them.
  P2  The size limit is 1 MiB. --allow-large overrides it.
  P3  A cut keeps all frames in the window. No filter by PGN.

Usage:
  python3 tools/cut_capture.py CAPTURE --start 10 --end 20 --name harbour --out-dir DIR [--keep-claims]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import capture_profile as cp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# Allowlist (fails closed). Inside the public repository, a cut may hold only these PGNs.
# They hold no position, no identity, and no free text. Every other PGN is refused, also a PGN that nobody knows.
# [VERIFY] the list against the decoder (ADR-0006) and the first capture.
SAFE_PGNS = frozenset(
    {
        59392,  # ISO acknowledgement
        59904,  # ISO request (holds a PGN number only)
        60928,  # ISO address claim (holds the NAME; see issue 128)
        126992,  # system time
        126993,  # heartbeat
        127245,  # rudder
        127250,  # vessel heading
        127251,  # rate of turn
        127257,  # attitude
        127488,  # engine parameters, rapid update
        127489,  # engine parameters, dynamic
        127493,  # transmission parameters
        127505,  # fluid level
        127506,  # DC detailed status
        127508,  # battery status
        128259,  # speed through water
        128267,  # water depth
        130306,  # wind data
        130310,  # environmental parameters
        130311,  # environmental parameters
        130312,  # temperature
        130314,  # actual pressure
        130316,  # temperature, extended range
    }
)
EDGE_NOTE = (
    "The cut is frame by frame. A fast-packet or transport message that crosses the start or the end "
    "of the window loses frames. A replay can show reassembly errors that are not in the real stream. "
    "Do not read such an error as a fault."
)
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
            frames.append((float(m.group(1)), pgn, source, raw.rstrip("\r\n"), bytes.fromhex(m.group(4))))
    return frames, bad


def split_messages(window) -> dict:
    """Count fast-packet messages that the window edges split. Only PGNs in FAST_PACKET_PGNS."""
    state = {}  # (pgn, source) -> [next_index, frames_left] of an open message, or None
    started = set()
    at_start = 0
    for _, pgn, source, _, data in window:
        if pgn not in cp.FAST_PACKET_PGNS or not data:
            continue
        key = (pgn, source)
        index = data[0] & 0x1F
        if index == 0 and len(data) > 1:
            total = 1 + max(0, -(-(data[1] - 6) // 7))
            state[key] = [1, total - 1] if total > 1 else None
            started.add(key)
        elif key in state and state[key] and state[key][0] == index:
            state[key][0] += 1
            state[key][1] -= 1
            if state[key][1] <= 0:
                state[key] = None
        elif key not in started:
            at_start += 1  # a continuation frame with no first frame: the start edge cut it
            started.add(key)
    at_end = sum(1 for v in state.values() if v)
    return {"at_start": at_start, "at_end": at_end}


def claim_contests(frames, start: float) -> list:
    """Addresses that more than one NAME claimed before START."""
    names = {}
    for t, pgn, source, _, data in frames:
        if t < start and pgn == cp.PGN_ADDRESS_CLAIM and len(data) == 8:
            names.setdefault(source, [])
            n = cp.name_hex(data)
            if n not in names[source]:
                names[source].append(n)
    return [{"source": s, "names": n} for s, n in sorted(names.items()) if len(n) > 1]


PUBLIC_REMOTE = re.compile(r"[/:][^/:]+/FirstMate(\.git)?/?$", re.IGNORECASE)


def _remote_urls(folder: Path):
    try:
        out = subprocess.run(["git", "-C", str(folder), "remote", "-v"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.split()[1] for line in out.stdout.splitlines() if len(line.split()) >= 2]


def inside_repo(path: Path) -> bool:
    """True if the path is inside a public First Mate checkout. The test uses the path, not the place of this tool.

    A folder counts if it holds tools/cut_capture.py, or if it is the top of a git checkout
    whose remote URL ends in /FirstMate. Fails closed: an unreadable remote does not clear a folder
    that has the marker file."""
    resolved = path.resolve()
    if ROOT.resolve() in (resolved, *resolved.parents):
        return True
    for folder in (resolved, *resolved.parents):
        if (folder / "tools" / "cut_capture.py").is_file():
            return True
        if (folder / ".git").exists() and any(PUBLIC_REMOTE.search(u) for u in _remote_urls(folder)):
            return True
    return False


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


def build(
    capture: Path,
    start_text: str,
    end_text: str,
    name: str,
    keep_claims: bool,
    allow_large: bool,
    out_dir: Path,
    force: bool = False,
    allow_personal_data: bool = False,
    include_side_file_text: bool = False,
) -> dict:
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

    found = {f[1] for f in window} - SAFE_PGNS
    if found and not allow_personal_data and inside_repo(out_dir):
        raise CutError(
            "the output directory is inside a public First Mate checkout and the cut holds PGNs that are not in the safe list: "
            f"{', '.join(map(str, sorted(found)))}. Write the cut to the private vessel repository, or use --allow-personal-data"
        )

    text = "".join(f[3] + "\n" for f in claims + window)
    size = len(text.encode("utf-8"))
    if size > MAX_BYTES and not allow_large:
        raise CutError(f"the cut is {size} bytes, over the limit of {MAX_BYTES}. Use a shorter window or --allow-large")

    fixture = out_dir / f"real-capture-{name}.candump"
    manifest_path = out_dir / f"real-capture-{name}.json"
    if not force and (fixture.exists() or manifest_path.exists()):
        raise CutError(f"{fixture.name} or its manifest exists. Use --force to replace them")

    side = capture.with_suffix(".txt")
    has_side = side.is_file() and side != capture
    side_text = side.read_text(encoding="utf-8") if has_side and include_side_file_text else None
    contests = claim_contests(frames, start) if keep_claims else []
    split = split_messages(window)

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
        "side_file": side.name if has_side else None,
        "side_file_text": side_text,
        "claim_contests": contests,
        "split_messages": split,
        "edge_note": EDGE_NOTE,
        "unlisted_pgns": sorted(found),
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
    ap.add_argument(
        "--keep-claims", action="store_true", help="copy the newest address claim of each source from before the start"
    )
    ap.add_argument("--allow-large", action="store_true", help="allow a cut over 1 MiB")
    ap.add_argument(
        "--out-dir", type=Path, required=True, help="output directory (no default; real captures hold personal data)"
    )
    ap.add_argument(
        "--allow-personal-data",
        action="store_true",
        help="allow PGNs that are not in the safe list in a cut inside a public First Mate checkout",
    )
    ap.add_argument(
        "--include-side-file-text", action="store_true", help="copy the text of the side file into the manifest"
    )
    ap.add_argument("--force", action="store_true", help="replace existing output files")
    args = ap.parse_args(argv)
    try:
        m = build(
            args.capture,
            args.start,
            args.end,
            args.name,
            args.keep_claims,
            args.allow_large,
            args.out_dir,
            args.force,
            args.allow_personal_data,
            args.include_side_file_text,
        )
    except CutError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {m['_files'][0]} ({m['frame_count']} frames, {len(m['copied_claims'])} claims, {m['_bytes']} bytes)")
    print(f"wrote {m['_files'][1]}")
    if m["skipped_lines"]:
        print(f"warning: {m['skipped_lines']} lines did not parse and are not in the cut", file=sys.stderr)
    if m["claim_contests"]:
        print(
            "warning: more than one NAME claimed these addresses before the start; the cut shows the newest claim only: "
            + ", ".join(f"0x{c['source']:02X}" for c in m["claim_contests"]),
            file=sys.stderr,
        )
    sp = m["split_messages"]
    if sp["at_start"] or sp["at_end"]:
        print(
            f"warning: the edges split fast-packet messages (start {sp['at_start']}, end {sp['at_end']})",
            file=sys.stderr,
        )
    print("Fill in fault, expected_detection and requirements in the manifest.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
