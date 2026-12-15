#!/usr/bin/env python3
"""Make synthetic NMEA 2000 replay fixtures in SocketCAN candump log format (ADR-0007).

The fixtures are synthetic. They are not recordings of a real bus.
Every value is invented. The tool reads no clock and no network. It is deterministic: the same seed gives the same bytes.

Each scenario writes two files:
  <name>.candump   frames, one per line: (<unix time>) <interface> <CAN ID>#<data>
  <name>.json      manifest: seed, the fault, the expected detection, the defects it supports

Usage:
  python3 tools/gen_fixtures.py --out eval/fixtures
  python3 tools/gen_fixtures.py --list
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

INTERFACE = "can0"
T0 = 1_800_000_000.0  # fixed start time (UTC seconds), so the output never depends on the clock
DURATION_S = 60

# PGNs. Field layouts follow the public canboat description (checked by the PR 79 review).
# [VERIFY] Check them against the chosen decoder (ADR-0006) before you use a fixture as a decoder test.
PGN_ADDRESS_CLAIM = 60928
PGN_DEPTH = 128267
PGN_POSITION_RAPID = 129025
PGN_AIS_B_POSITION = 129039

# Source addresses of the invented devices.
SA_DEPTH = 0x23
SA_GNSS = 0x10
SA_AIS = 0x30
SA_OTHER = 0x40

# Invented position in the mid-Atlantic, far from any coast or port (hard rule 8).
MID_LAT = 35.0
MID_LON = -40.0

Frame = tuple[float, int, bytes]  # (time, CAN ID, data)


def can_id(pgn: int, source: int, priority: int = 6, dest: int = 0xFF) -> int:
    """Build a 29 bit CAN ID. PDU1 PGNs (PF below 240) carry the destination in the PS field."""
    pf = (pgn >> 8) & 0xFF
    if pf < 240:
        pgn = (pgn & 0x3FF00) | dest
    return (priority << 26) | (pgn << 8) | source


def u(value: int, size: int) -> bytes:
    return value.to_bytes(size, "little", signed=False)


def s(value: int, size: int) -> bytes:
    return value.to_bytes(size, "little", signed=True)


def fast_packet(payload: bytes, counter: int) -> list[bytes]:
    """Split a payload into NMEA 2000 fast-packet frames."""
    frames = []
    first = bytes([(counter & 7) << 5, len(payload)]) + payload[:6]
    frames.append(first.ljust(8, b"\xff"))
    rest = payload[6:]
    seq = 1
    while rest:
        chunk = rest[:7]
        rest = rest[7:]
        frames.append((bytes([((counter & 7) << 5) | seq]) + chunk).ljust(8, b"\xff"))
        seq += 1
    return frames


def device_name(unique: int, manufacturer: int, function: int) -> bytes:
    """A 64 bit ISO NAME. Only the fields that the scenarios need are set."""
    value = unique & 0x1FFFFF
    value |= (manufacturer & 0x7FF) << 21
    value |= (function & 0xFF) << 40
    return u(value, 8)


def address_claim(t: float, source: int, name: bytes) -> Frame:
    return (t, can_id(PGN_ADDRESS_CLAIM, source, priority=6), name)


def depth_frame(t: float, source: int, sid: int, depth_m: float | None, raw: int | None = None) -> Frame:
    raw_depth = raw if raw is not None else (0xFFFFFFFF if depth_m is None else round(depth_m * 100))
    data = bytes([sid & 0xFF]) + u(raw_depth, 4) + s(0, 2) + bytes([0xFF])
    return (t, can_id(PGN_DEPTH, source, priority=3), data)


def position_frame(t: float, source: int, lat_deg: float, lon_deg: float, raw: tuple[int, int] | None = None) -> Frame:
    lat, lon = raw if raw is not None else (round(lat_deg * 1e7), round(lon_deg * 1e7))
    return (t, can_id(PGN_POSITION_RAPID, source, priority=2), s(lat, 4) + s(lon, 4))


def ais_class_b_frames(t: float, source: int, counter: int, mmsi: int, lat: float, lon: float) -> list[Frame]:
    """Class B position report (PGN 129039), 27 bytes, fast packet. The MMSI is invented."""
    payload = bytes([0x12])  # message ID 18, repeat 0
    payload += u(mmsi, 4)
    payload += s(round(lon * 1e7), 4) + s(round(lat * 1e7), 4)
    payload += bytes([0x01])  # accuracy, RAIM, time stamp (invented)
    payload += u(0x1234, 2)  # COG, 0.0001 rad
    payload += u(0x0064, 2)  # SOG, 0.01 m/s
    payload += bytes([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF])
    payload = payload.ljust(27, b"\xff")
    cid = can_id(129039, source, priority=4)
    return [(t + i * 0.002, cid, f) for i, f in enumerate(fast_packet(payload, counter))]


@dataclass
class Scenario:
    name: str
    fault: str
    expected: str
    supports: list[str]
    description: str
    frames: list[Frame] = field(default_factory=list)
    requirements: list[str] = field(default_factory=list)


def baseline_frames(
    rng: random.Random, depth_until: float = DURATION_S, gnss_until: float = DURATION_S, claim_depth: bool = True
) -> list[Frame]:
    """A quiet, healthy bus: address claims, depth 1 Hz, position 1 Hz, one AIS target every 3 s."""
    frames: list[Frame] = []
    if claim_depth:
        frames.append(address_claim(T0 + 0.01, SA_DEPTH, device_name(1001, 273, 130)))
    frames.append(address_claim(T0 + 0.02, SA_GNSS, device_name(1002, 273, 145)))
    frames.append(address_claim(T0 + 0.03, SA_AIS, device_name(1003, 273, 195)))
    lat, lon = MID_LAT, MID_LON
    counter = 0
    for sec in range(DURATION_S):
        t = T0 + 1.0 + sec
        if sec < depth_until:
            depth = 12.0 + 0.5 * ((sec % 10) / 10.0) + rng.uniform(-0.05, 0.05)
            frames.append(depth_frame(t + 0.100, SA_DEPTH, sec, depth))
        if sec < gnss_until:
            frames.append(position_frame(t + 0.200, SA_GNSS, lat + sec * 1e-5, lon + sec * 1e-5))
        if sec % 3 == 0:
            frames.extend(
                ais_class_b_frames(t + 0.300, SA_AIS, counter, 244000001, MID_LAT + 0.1 + sec * 1e-4, MID_LON - 0.1)
            )
            counter += 1
    return frames


def sc_baseline(rng: random.Random) -> Scenario:
    return Scenario(
        "baseline",
        "none",
        "No fault. A detector must raise no alarm.",
        [],
        "Healthy bus for 60 s. Use it as the control for every other fixture.",
        baseline_frames(rng),
    )


def sc_stale_source(rng: random.Random) -> Scenario:
    return Scenario(
        "stale-source",
        "The depth source stops at t+20 s. The device stays claimed.",
        "The depth value is flagged stale after its maximum age. No consumer uses it (CORE-DP-10).",
        [],
        "Depth frames stop at 20 s. Position and AIS go on.",
        baseline_frames(rng, depth_until=20),
    )


def sc_silent_integration(rng: random.Random) -> Scenario:
    frames = [f for f in baseline_frames(rng) if (f[1] >> 8) & 0x3FFFF != PGN_DEPTH]
    return Scenario(
        "silent-integration",
        "The depth device claims an address but never sends a value.",
        "Loss of an input raises its own alarm (CORE-AB-10).",
        ["SD-09"],
        "Address claim for the depth device, no PGN 128267 frames.",
        frames,
    )


def sc_flood(rng: random.Random) -> Scenario:
    frames = baseline_frames(rng)
    # 2000 depth frames in 2 s from one source at t+30 s (1000 frames per second).
    for i in range(2000):
        frames.append(depth_frame(T0 + 30.0 + i * 0.001, SA_DEPTH, i, 12.0 + rng.uniform(-0.05, 0.05)))
    return Scenario(
        "flood",
        "One source sends 1000 frames per second for 2 s at t+30 s.",
        "First Mate detects the flood from one source and protects itself (CORE-DP-14).",
        [],
        "Burst of 2000 depth frames. All other traffic stays at normal rate.",
        frames,
    )


def sc_out_of_range(rng: random.Random) -> Scenario:
    frames = baseline_frames(rng)
    frames.append(depth_frame(T0 + 30.5, SA_DEPTH, 200, None, raw=2_000_000))  # 20 km
    frames.append(
        depth_frame(T0 + 31.5, SA_DEPTH, 201, None, raw=0xFFFFFFFE)
    )  # out-of-range value (canboat OutOfRangeValue)
    frames.append(position_frame(T0 + 32.5, SA_GNSS, 0.0, 0.0, raw=(1_000_000_000 + 1, 0)))  # latitude over 90 deg
    return Scenario(
        "out-of-range",
        "Three values outside the physical range: depth 20 km, depth out-of-range value (canboat OutOfRangeValue), latitude over 90 degrees.",
        "Each value is flagged invalid, raises a warning, and is not shown as valid (CORE-DP-09).",
        [],
        "Baseline plus three out-of-range frames at 30.5 s, 31.5 s and 32.5 s.",
        frames,
    )


def sc_clock_jump(rng: random.Random) -> Scenario:
    frames = baseline_frames(rng)
    out: list[Frame] = []
    for t, cid, data in frames:
        if t >= T0 + 30.0:
            t += 3600.0  # host clock steps forward one hour
        out.append((t, cid, data))
    # then step back to a time before the start of the file for the last 10 s
    out = [(t - 7200.0 if t >= T0 + 50.0 + 3600.0 else t, cid, data) for t, cid, data in out]
    return Scenario(
        "clock-jump",
        "The host clock steps forward 3600 s at t+30 s, then back 7200 s at t+50 s.",
        "Age uses a clock that cannot jump. A time change does not make a stale value look fresh. The change is logged (CORE-DP-18).",
        [],
        "File timestamps are not monotonic. Frame order in the file stays the order of arrival.",
        out,
    )


def sc_duplicate_source(rng: random.Random) -> Scenario:
    frames = baseline_frames(rng)
    # A second device claims the depth address with a different NAME at t+20 s.
    frames.append(address_claim(T0 + 20.0, SA_DEPTH, device_name(2002, 999, 130)))
    for sec in range(20, DURATION_S):
        t = T0 + 1.0 + sec
        frames.append(depth_frame(t + 0.400, SA_DEPTH, sec, 3.0 + rng.uniform(-0.05, 0.05)))  # conflicting value
    return Scenario(
        "duplicate-source",
        "Two devices with different NAMEs send as address 0x23 after t+20 s, with depths 12 m and 3 m.",
        "First Mate identifies the two devices by their announced identity, not by bus address (CORE-DP-03).",
        [],
        "A second address claim for 0x23, then interleaved depth frames from two devices.",
        frames,
    )


def sc_western_longitude(rng: random.Random) -> Scenario:
    frames = []
    frames.append(address_claim(T0 + 0.02, SA_GNSS, device_name(1002, 273, 145)))
    for sec in range(DURATION_S):
        frames.append(
            position_frame(T0 + 1.0 + sec + 0.2, SA_GNSS, MID_LAT, MID_LON)
        )  # west of Greenwich, north latitude
    return Scenario(
        "western-longitude",
        "Position with a negative (western) longitude and a positive (northern) latitude.",
        "Decoded latitude is N and decoded longitude is W (CORE-PRN-08). No sign mix-up.",
        ["SD-04"],
        "Constant invented position in the mid-Atlantic. Checks the sign of each axis.",
        frames,
    )


def sc_gps_single_bad_fix(rng: random.Random) -> Scenario:
    frames = baseline_frames(rng, gnss_until=0)
    lat, lon = MID_LAT, MID_LON
    for sec in range(DURATION_S):
        t = T0 + 1.0 + sec + 0.2
        if sec == 30:
            frames.append(position_frame(t, SA_GNSS, lat + 0.05, lon + 0.05))  # about 7 km jump, one fix
        else:
            frames.append(position_frame(t, SA_GNSS, lat, lon))
    return Scenario(
        "gps-single-bad-fix",
        "One position fix at t+30 s is about 7 km from the others. The vessel is at anchor.",
        "No requirement in this repository sets the expected result yet.",
        ["SD-05"],
        "Stationary position, one outlier fix.",
        frames,
    )


SCENARIOS = [
    sc_baseline,
    sc_stale_source,
    sc_silent_integration,
    sc_flood,
    sc_out_of_range,
    sc_clock_jump,
    sc_duplicate_source,
    sc_western_longitude,
    sc_gps_single_bad_fix,
]

# Requirement IDs each scenario tests. A seeded defect is listed only where the fixture is that defect.
# A "[VERIFY]" expectation is a candidate. The requirement does not set it. The skipper must decide.
REQUIREMENTS = {
    "baseline": [],
    "stale-source": ["CORE-DP-10"],
    "silent-integration": ["CORE-AB-10"],
    "flood": ["CORE-DP-14"],
    "out-of-range": ["CORE-DP-09"],
    "clock-jump": ["CORE-DP-18"],
    "duplicate-source": ["CORE-DP-03"],
    "western-longitude": ["CORE-PRN-08"],
    "gps-single-bad-fix": [],
}
# Parts of expected_detection that no requirement sets.
CANDIDATE_EXPECTATIONS = {
    "flood": "[VERIFY] Candidate: it keeps the other sources alive. It does not drop all frames.",
    "duplicate-source": "[VERIFY] Candidate: mark depth as ambiguous. Do not average the two values.",
    "gps-single-bad-fix": "[VERIFY] Candidate: a drag alarm needs more than one fix in a row (AW design inputs, requirements 5.1).",
}

# Defects in eval/seeded-defects that a bus fixture cannot test. They are not bus faults.
NOT_BUS_TESTABLE = {
    "SD-01": "Alarm level storage. Needs a unit test of the alarm store, not bus data.",
    "SD-02": "Scheduled notices. Needs the notice scheduler, not bus data.",
    "SD-03": "Sound defaults on a new display. Needs the display, not bus data.",
    "SD-06": "Alarm delivery after an update. Needs the delivery path, not bus data.",
    "SD-07": "Out of scope (future docking assistant).",
    "SD-08": "Out of scope (future docking assistant).",
    "SD-10": "Radar standby. The scenario needs radar data, which is not on this bus model yet.",
}


def format_line(frame: Frame) -> str:
    t, cid, data = frame
    return f"({t:.6f}) {INTERFACE} {cid:08X}#{data.hex().upper()}"


def parse_line(line: str) -> Frame:
    """Parse one candump log line. Used by the tests and by any reader of the fixtures."""
    stamp, _iface, rest = line.split()
    cid_text, data_text = rest.split("#")
    return float(stamp.strip("()")), int(cid_text, 16), bytes.fromhex(data_text)


def build(seed: int) -> list[Scenario]:
    out = []
    for i, make in enumerate(SCENARIOS):
        rng = random.Random(seed * 1000 + i)
        scenario = make(rng)
        scenario.requirements = REQUIREMENTS[scenario.name]
        if scenario.name in CANDIDATE_EXPECTATIONS:
            scenario.expected = (scenario.expected + " " + CANDIDATE_EXPECTATIONS[scenario.name]).strip()
        # Frames stay in arrival order. Do not sort by time: clock-jump needs the original order.
        if scenario.name != "clock-jump":
            scenario.frames.sort(key=lambda f: f[0])
        out.append(scenario)
    return out


def write(out_dir: Path, seed: int) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for sc in build(seed):
        base = out_dir / sc.name
        base.with_suffix(".candump").write_text("\n".join(format_line(f) for f in sc.frames) + "\n", encoding="ascii")
        manifest = {
            "name": sc.name,
            "synthetic": True,
            "seed": seed,
            "generator": "tools/gen_fixtures.py",
            "interface": INTERFACE,
            "start_time": T0,
            "frame_count": len(sc.frames),
            "fault": sc.fault,
            "expected_detection": sc.expected,
            "requirements": sc.requirements,
            "supports_seeded_defects": sc.supports,
            "description": sc.description,
        }
        base.with_suffix(".json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        written += [base.with_suffix(".candump"), base.with_suffix(".json")]
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("eval/fixtures"), help="output folder")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--list", action="store_true", help="list scenarios and exit")
    args = ap.parse_args(argv)
    if args.list:
        for sc in build(args.seed):
            print(f"{sc.name}: {', '.join(sc.supports) or '-'}: {sc.fault}")
        for sd, why in NOT_BUS_TESTABLE.items():
            print(f"{sd}: not a bus fault: {why}")
        return 0
    for path in write(args.out, args.seed):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
