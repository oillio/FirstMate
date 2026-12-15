#!/usr/bin/env python3
"""Profile a candump log: address claims and PGN intervals (ADR-0007).

Reads a `candump -l` file. Prints a Markdown report, or JSON with --json.
The tool is offline. It uses the standard library only. It has no decoder:
it reads the 29 bit CAN ID (priority, PGN, source) and the claim data bytes.

Questions it answers:
  #90 item 1   Does each device send an address claim (PGN 60928) at a regular interval?
  OQ-CS-9      What is the nominal interval of each PGN? What maximum age follows
               from the rule "three times the median interval, minimum 2 s"?
  CORE-DP-15   Which address sends values with no claim seen in this capture?

Assumptions, all [VERIFY] against the first capture with a decoder:
  J1  The PGN comes from the 29 bit ID by the J1939 rule. For PF below 240 the PS byte is a destination, not part of the PGN.
  J2  FAST_PACKET_PGNS is a small constant list. An unknown PGN counts as single frame.
  J3  The candidate maximum age is a number to read. Nothing reads it into a limit.

Usage:
  python3 tools/capture_profile.py FILE [FILE ...] [--json]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from collections import defaultdict

PGN_ADDRESS_CLAIM = 60928

# [VERIFY] Fast-packet PGNs that the fixtures use or that are common on a boat bus.
# Check the list against the decoder (ADR-0006) and the first capture.
FAST_PACKET_PGNS = frozenset(
    {
        126996,  # product information
        127489,  # engine parameters, dynamic
        129029,  # GNSS position data
        129038,  # AIS class A position
        129039,  # AIS class B position
        129040,  # AIS class B extended position
        129041,  # AIS aids to navigation
        129793,  # AIS UTC and date
        129794,  # AIS class A static data
        129809,  # AIS class B static data part A
        129810,  # AIS class B static data part B
    }
)

MIN_MAX_AGE_S = 2.0  # OQ-CS-9 rule: minimum of the candidate maximum age
MAX_AGE_FACTOR = 3.0  # OQ-CS-9 rule: three times the median interval
JUMP_S = 60.0  # a gap between two frames in file order above this value is reported as a possible clock step

LINE = re.compile(r"^\s*\(([0-9]+(?:\.[0-9]*)?)\)\s+(\S+)\s+([0-9A-Fa-f]{8})#([0-9A-Fa-f]*)\s*$")


def split_id(can_id: int) -> tuple[int, int, int]:
    """Return (priority, PGN, source) of a 29 bit CAN ID. [VERIFY] J1."""
    source = can_id & 0xFF
    priority = (can_id >> 26) & 0x7
    pgn = (can_id >> 8) & 0x3FFFF
    if ((pgn >> 8) & 0xFF) < 240:
        pgn &= 0x3FF00  # PDU1: the PS byte is a destination
    return priority, pgn, source


def parse(lines):
    """Yield (time, pgn, source, data) for each frame. Count the lines that do not parse."""
    frames = []
    bad = 0
    for raw in lines:
        if not raw.strip():
            continue
        m = LINE.match(raw)
        if not m:
            bad += 1
            continue
        data_hex = m.group(4)
        if len(data_hex) % 2:
            bad += 1
            continue
        _, pgn, source = split_id(int(m.group(3), 16))
        frames.append((float(m.group(1)), pgn, source, bytes.fromhex(data_hex)))
    return frames, bad


def percentile(sorted_values, q):
    """Nearest-rank percentile. q is in 0..100."""
    if not sorted_values:
        return None
    rank = max(1, math.ceil(q / 100 * len(sorted_values)))
    return sorted_values[rank - 1]


def intervals(times):
    return [b - a for a, b in zip(times, times[1:])]


def interval_stats(times):
    gaps = sorted(intervals(times))
    if not gaps:
        return {"median_s": None, "p95_s": None, "max_s": None, "min_s": None}
    return {
        "min_s": gaps[0],
        "median_s": statistics.median(gaps),
        "p95_s": percentile(gaps, 95),
        "max_s": gaps[-1],
    }


def candidate_max_age(median_s):
    """OQ-CS-9 rule. [VERIFY] It is a candidate, not a limit."""
    if median_s is None:
        return None
    return max(MIN_MAX_AGE_S, MAX_AGE_FACTOR * median_s)


def name_hex(data: bytes) -> str | None:
    """NAME in canonical form: 8 data bytes as a little-endian 64 bit value, 16 hex digits."""
    if len(data) != 8:
        return None
    return format(int.from_bytes(data, "little"), "016x")


def profile(lines):
    frames, bad = parse(lines)
    report = {
        "frames": len(frames),
        "unparsed_lines": bad,
        "duration_s": 0.0,
        "frames_per_s": None,
        "claims": [],
        "pgns": [],
        "silent_claimers": [],
        "backward_steps": 0,
        "forward_jumps": 0,
        "warnings": [],
        "notes": [],
    }
    if not frames:
        return report
    # Keep the file order. A clock step shows as a negative gap or as one very large gap.
    for (a, *_), (b, *_) in zip(frames, frames[1:]):
        if b < a:
            report["backward_steps"] += 1
        elif b - a > JUMP_S:
            report["forward_jumps"] += 1
    if report["backward_steps"] or report["forward_jumps"]:
        report["warnings"].append(
            f"Time is not reliable: {report['backward_steps']} step(s) back in time and "
            f"{report['forward_jumps']} gap(s) above {JUMP_S:.0f} s between frames in file order. "
            "A clock step or a silent bus can cause this. Do not use the duration, rate, or interval columns "
            "(and so the candidate max age) as they are. Check the side file for clock events."
        )
    t_first = min(f[0] for f in frames)
    t_last = max(f[0] for f in frames)
    duration = t_last - t_first
    report["duration_s"] = duration
    report["frames_per_s"] = len(frames) / duration if duration > 0 else None

    claims = defaultdict(list)  # source -> [(time, name)]
    message_times = defaultdict(list)  # (source, pgn) -> times of messages
    frame_counts = defaultdict(int)
    sources_with_values = set()
    short_claims = 0
    for t, pgn, source, data in frames:
        frame_counts[(source, pgn)] += 1
        if pgn == PGN_ADDRESS_CLAIM:
            name = name_hex(data)
            if name is None:
                short_claims += 1
            claims[source].append((t, name))
            message_times[(source, pgn)].append(t)
            continue
        sources_with_values.add(source)
        if pgn in FAST_PACKET_PGNS:
            # Count messages, not frames: only frame 0 (sequence 0) starts a message.
            if data and (data[0] & 0x1F) == 0:
                message_times[(source, pgn)].append(t)
        else:
            message_times[(source, pgn)].append(t)

    for source in sorted(claims):
        times = [c[0] for c in claims[source]]
        names = sorted({c[1] for c in claims[source] if c[1]})
        entry = {
            "source": source,
            "count": len(times),
            "names": names,
        }
        entry.update(interval_stats(times))
        report["claims"].append(entry)

    for (source, pgn) in sorted(message_times):
        times = message_times[(source, pgn)]  # file order, not sorted: a clock step must stay visible
        entry = {
            "source": source,
            "pgn": pgn,
            "fast_packet": pgn in FAST_PACKET_PGNS,
            "frames": frame_counts[(source, pgn)],
            "messages": len(times),
            "rate_per_s": len(times) / duration if duration > 0 else None,
        }
        stats = interval_stats(times)
        entry.update(stats)
        entry["candidate_max_age_s"] = candidate_max_age(stats["median_s"])
        report["pgns"].append(entry)

    report["silent_claimers"] = sorted(sources_with_values - set(claims))
    if report["silent_claimers"]:
        report["notes"].append(
            "An address in the 'no address claim seen' list can be a normal device: a device can claim only at "
            "power-up or on request (PGN 59904). To see each claim, start the capture before the instruments are on. "
            "[VERIFY] how the devices aboard behave (#90 item 1)."
        )
    if short_claims:
        report["notes"].append(f"{short_claims} address claim frame(s) do not have 8 data bytes. No NAME for them.")
    report["notes"].append(
        "PGN and source come from the 29 bit ID. [VERIFY] against a capture with a decoder (J1)."
    )
    report["notes"].append(
        "Fast-packet PGNs come from a fixed list. An unknown PGN counts as single frame. [VERIFY] (J2)."
    )
    report["notes"].append(
        "Candidate max age = max(2 s, 3 x median interval) (OQ-CS-9). It is a candidate, [VERIFY]. It is not a limit (J3)."
    )
    return report


def fmt(value, digits=3):
    return "-" if value is None else f"{value:.{digits}f}"


def markdown(report, title):
    out = [f"# Capture profile: {title}", ""]
    for w in report["warnings"]:
        out.append(f"> **WARNING:** {w}")
        out.append("")
    out.append("## Totals")
    out.append("")
    out.append("| Item | Value |")
    out.append("|---|---|")
    out.append(f"| Frames | {report['frames']} |")
    out.append(f"| Duration (s) | {fmt(report['duration_s'], 1)} |")
    out.append(f"| Frames per second | {fmt(report['frames_per_s'], 1)} |")
    out.append(f"| Lines that do not parse | {report['unparsed_lines']} |")
    silent = ", ".join(f"0x{s:02X}" for s in report["silent_claimers"]) or "none"
    out.append(f"| Addresses with values and no address claim seen in this capture (CORE-DP-15) | {silent} |")
    out.append("")
    out.append("## Address claims (PGN 60928)")
    out.append("")
    out.append("| Source | Claims | NAME (hex) | Min (s) | Median (s) | p95 (s) | Max (s) |")
    out.append("|---|---|---|---|---|---|---|")
    for c in report["claims"]:
        names = ", ".join(c["names"]) or "-"
        out.append(
            f"| 0x{c['source']:02X} | {c['count']} | {names} | {fmt(c['min_s'])} | "
            f"{fmt(c['median_s'])} | {fmt(c['p95_s'])} | {fmt(c['max_s'])} |"
        )
    if not report["claims"]:
        out.append("| none | 0 | - | - | - | - | - |")
    out.append("")
    out.append("## PGN intervals")
    out.append("")
    out.append(
        "| Source | PGN | Fast packet | Frames | Messages | Rate (1/s) | Median (s) | p95 (s) | Max (s) | "
        "Candidate max age (s), [VERIFY] |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for p in report["pgns"]:
        out.append(
            f"| 0x{p['source']:02X} | {p['pgn']} | {'yes' if p['fast_packet'] else 'no'} | {p['frames']} | "
            f"{p['messages']} | {fmt(p['rate_per_s'])} | {fmt(p['median_s'])} | {fmt(p['p95_s'])} | "
            f"{fmt(p['max_s'])} | {fmt(p['candidate_max_age_s'], 1)} |"
        )
    out.append("")
    out.append("## Notes")
    out.append("")
    for n in report["notes"]:
        out.append(f"- {n}")
    out.append("")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+", help="candump -l file(s)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = ap.parse_args(argv)
    results = {}
    for path in args.files:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                results[path] = profile(fh)
        except OSError as exc:
            print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
            return 2
    if args.json:
        json.dump(results if len(results) > 1 else next(iter(results.values())), sys.stdout, indent=2)
        print()
    else:
        print("\n".join(markdown(r, p) for p, r in results.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
