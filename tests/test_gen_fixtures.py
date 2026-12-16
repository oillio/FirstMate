"""Tests for tools/gen_fixtures.py."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import gen_fixtures as g  # noqa: E402

PGN_MASK = 0x3FFFF


def pgn_of(cid: int) -> int:
    pgn = (cid >> 8) & PGN_MASK
    return pgn & 0x3FF00 if ((pgn >> 8) & 0xFF) < 240 else pgn


def source_of(cid: int) -> int:
    return cid & 0xFF


def scenario(name: str):
    return next(s for s in g.build(1) if s.name == name)


class FormatTests(unittest.TestCase):
    def test_line_round_trip(self):
        frame = (g.T0 + 1.5, g.can_id(g.PGN_DEPTH, 0x23, 3), bytes(range(8)))
        self.assertEqual(g.parse_line(g.format_line(frame)), frame)

    def test_line_shape(self):
        line = g.format_line((1800000000.0, 0x0DF50B23, b"\x01\x02"))
        self.assertEqual(line, "(1800000000.000000) can0 0DF50B23#0102")

    def test_address_claim_id(self):
        cid = g.can_id(g.PGN_ADDRESS_CLAIM, 0x23)
        self.assertEqual(pgn_of(cid), g.PGN_ADDRESS_CLAIM)
        self.assertEqual(source_of(cid), 0x23)
        self.assertEqual((cid >> 8) & 0xFF, 0xFF)  # destination: global

    def test_fast_packet_split(self):
        frames = g.fast_packet(bytes(range(27)), 2)
        self.assertEqual(len(frames), 4)
        self.assertEqual(frames[0][1], 27)
        self.assertTrue(all(len(f) == 8 for f in frames))
        self.assertEqual([f[0] & 0x1F for f in frames], [0, 1, 2, 3])


class DeterminismTests(unittest.TestCase):
    def test_same_seed_same_output(self):
        a = [[g.format_line(f) for f in s.frames] for s in g.build(7)]
        b = [[g.format_line(f) for f in s.frames] for s in g.build(7)]
        self.assertEqual(a, b)

    def test_different_seed_differs(self):
        a = [g.format_line(f) for f in scenario("baseline").frames]
        b = [g.format_line(f) for f in g.build(2)[0].frames]
        self.assertNotEqual(a, b)


class ContentTests(unittest.TestCase):
    def count(self, sc, pgn, source=None):
        return sum(1 for _, cid, _ in sc.frames if pgn_of(cid) == pgn and (source is None or source_of(cid) == source))

    def test_baseline_has_all_four_pgns(self):
        sc = scenario("baseline")
        for pgn in (g.PGN_ADDRESS_CLAIM, g.PGN_DEPTH, g.PGN_POSITION_RAPID, g.PGN_AIS_B_POSITION):
            self.assertGreater(self.count(sc, pgn), 0, pgn)

    def test_baseline_time_is_monotonic(self):
        times = [f[0] for f in scenario("baseline").frames]
        self.assertEqual(times, sorted(times))

    def test_stale_source_depth_stops(self):
        sc = scenario("stale-source")
        last = max(t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_DEPTH)
        self.assertLess(last - g.T0, 21)
        last_pos = max(t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_POSITION_RAPID)
        self.assertGreater(last_pos - g.T0, 55)

    def test_silent_integration_has_claim_but_no_depth(self):
        sc = scenario("silent-integration")
        self.assertEqual(self.count(sc, g.PGN_DEPTH), 0)
        self.assertEqual(self.count(sc, g.PGN_ADDRESS_CLAIM, g.SA_DEPTH), 1)

    def test_flood_rate(self):
        sc = scenario("flood")
        inside = [t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_DEPTH and g.T0 + 30 <= t < g.T0 + 31]
        self.assertGreaterEqual(len(inside), 1000)

    def test_out_of_range_values(self):
        sc = scenario("out-of-range")
        raws = [int.from_bytes(d[1:5], "little") for _, cid, d in sc.frames if pgn_of(cid) == g.PGN_DEPTH]
        self.assertIn(2_000_000, raws)
        self.assertIn(0xFFFFFFFE, raws)
        lats = [
            int.from_bytes(d[0:4], "little", signed=True)
            for _, cid, d in sc.frames
            if pgn_of(cid) == g.PGN_POSITION_RAPID
        ]
        self.assertTrue(any(v > 900_000_000 for v in lats))

    def test_clock_jump_breaks_monotonic_time(self):
        times = [f[0] for f in scenario("clock-jump").frames]
        steps = [b - a for a, b in zip(times, times[1:])]
        self.assertTrue(any(d > 3000 for d in steps))
        self.assertTrue(any(d < -3000 for d in steps))

    def test_duplicate_source_two_names(self):
        sc = scenario("duplicate-source")
        names = {d for _, cid, d in sc.frames if pgn_of(cid) == g.PGN_ADDRESS_CLAIM and source_of(cid) == g.SA_DEPTH}
        self.assertEqual(len(names), 2)

    def test_western_longitude_sign(self):
        sc = scenario("western-longitude")
        for _, cid, d in sc.frames:
            if pgn_of(cid) == g.PGN_POSITION_RAPID:
                lat = int.from_bytes(d[0:4], "little", signed=True)
                lon = int.from_bytes(d[4:8], "little", signed=True)
                self.assertGreater(lat, 0)
                self.assertLess(lon, 0)

    def test_gps_single_bad_fix(self):
        sc = scenario("gps-single-bad-fix")
        lats = [
            int.from_bytes(d[0:4], "little", signed=True)
            for _, cid, d in sc.frames
            if pgn_of(cid) == g.PGN_POSITION_RAPID
        ]
        outliers = [v for v in lats if abs(v - round(g.MID_LAT * 1e7)) > 100_000]
        self.assertEqual(len(outliers), 1)

    def test_no_name_source_has_no_depth_claim(self):
        sc = scenario("no-name-source")
        self.assertEqual(self.count(sc, g.PGN_ADDRESS_CLAIM, g.SA_DEPTH), 0)
        self.assertGreater(self.count(sc, g.PGN_DEPTH, g.SA_DEPTH), 50)
        self.assertEqual(self.count(sc, g.PGN_ADDRESS_CLAIM), 2)

    def test_bus_silence_gap(self):
        sc = scenario("bus-silence")
        times = [f[0] for f in sc.frames]
        gaps = [b - a for a, b in zip(times, times[1:])]
        self.assertGreaterEqual(max(gaps), 14.5)
        self.assertGreater(max(times) - g.T0, 55)
        start = times[gaps.index(max(gaps))]
        self.assertAlmostEqual(start - g.T0, 20, delta=1.5)

    def test_gnss_failover_sources(self):
        sc = scenario("gnss-failover")
        names = {
            d
            for _, cid, d in sc.frames
            if pgn_of(cid) == g.PGN_ADDRESS_CLAIM and source_of(cid) in (g.SA_GNSS, g.SA_GNSS2)
        }
        self.assertEqual(len(names), 2)
        for pgn in (g.PGN_POSITION_RAPID, g.PGN_COG_SOG_RAPID, g.PGN_SYSTEM_TIME):
            a = [t - g.T0 for t, cid, _ in sc.frames if pgn_of(cid) == pgn and source_of(cid) == g.SA_GNSS]
            b = [t - g.T0 for t, cid, _ in sc.frames if pgn_of(cid) == pgn and source_of(cid) == g.SA_GNSS2]
            self.assertFalse([t for t in a if 21 < t < 40], pgn)
            self.assertTrue([t for t in a if t >= 40], pgn)
            self.assertTrue([t for t in a if t < 20], pgn)
            self.assertGreater(len(b), 55, pgn)  # the second source never stops

    def test_gnss_time_matches_frame_time(self):
        sc = scenario("gnss-failover")
        frames = [(t, d) for t, cid, d in sc.frames if pgn_of(cid) == g.PGN_SYSTEM_TIME]
        self.assertTrue(frames)
        for t, d in frames:
            days = int.from_bytes(d[2:4], "little")
            sec = int.from_bytes(d[4:8], "little") / 10000
            self.assertAlmostEqual(days * 86400 + sec, t, delta=0.001)

    def test_gnss_failover_does_not_claim_dp06(self):
        self.assertNotIn("CORE-DP-06", scenario("gnss-failover").requirements)

    def test_stale_each_input_stops_at_different_times(self):
        sc = scenario("stale-each-input")
        last_wind = max(t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_WIND) - g.T0
        last_sog = max(t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_COG_SOG_RAPID) - g.T0
        self.assertLess(last_wind, 27)
        self.assertGreater(last_sog, 38)
        self.assertLess(last_sog, 42)
        self.assertEqual(self.count(sc, g.PGN_ADDRESS_CLAIM, g.SA_WIND), 1)
        last_pos = max(t for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_POSITION_RAPID)
        self.assertGreater(last_pos - g.T0, 55)

    def test_implausible_each_input_one_bad_value_each(self):
        sc = scenario("implausible-each-input")
        winds = [int.from_bytes(d[1:3], "little") for _, cid, d in sc.frames if pgn_of(cid) == g.PGN_WIND]
        sogs = [int.from_bytes(d[4:6], "little") for _, cid, d in sc.frames if pgn_of(cid) == g.PGN_COG_SOG_RAPID]
        self.assertEqual([w for w in winds if w > 10000], [30000])
        self.assertEqual([v for v in sogs if v > 10000], [20000])

    def test_gnss_jump(self):
        sc = scenario("gnss-jump")
        fixes = [
            (t - g.T0, int.from_bytes(d[0:4], "little", signed=True))
            for t, cid, d in sc.frames
            if pgn_of(cid) == g.PGN_POSITION_RAPID
        ]
        sogs = [
            (t - g.T0, int.from_bytes(d[4:6], "little"))
            for t, cid, d in sc.frames
            if pgn_of(cid) == g.PGN_COG_SOG_RAPID
        ]
        self.assertEqual(len(fixes), g.DURATION_S)
        self.assertEqual(len(sogs), g.DURATION_S)
        jumped = [
            t for t, lat in fixes if lat - round(g.MID_LAT * 1e7) > 0.017 * 1e7 + (t * 3.0 / g.M_PER_DEG_LAT) * 1e7
        ]
        self.assertEqual(len(jumped), 3)
        self.assertGreater(min(jumped), 30.0)
        self.assertLess(max(jumped), 33.0)
        self.assertEqual([round(t) for t, v in sogs if v == 3000], [31, 32, 33])  # 30 m/s
        self.assertEqual(sorted({v for _, v in sogs}), [300, 3000])
        # the track outside the jump moves at 3 m/s
        lats = dict(fixes)
        slow = sorted(t for t in lats if t not in jumped)
        a, b = slow[0], slow[1]
        self.assertAlmostEqual((lats[b] - lats[a]) / 1e7 * g.M_PER_DEG_LAT / (b - a), 3.0, delta=0.05)
        self.assertEqual(self.count(sc, g.PGN_ADDRESS_CLAIM, g.SA_GNSS), 1)

    def test_ais_flood(self):
        sc = scenario("ais-flood")
        ais = [(t, cid, d) for t, cid, d in sc.frames if pgn_of(cid) == g.PGN_AIS_B_POSITION]
        firsts = [(t, d) for t, _, d in ais if d[0] & 0x1F == 0]
        flood = [(t, d) for t, d in firsts if t >= g.T0 + 30 and int.from_bytes(d[3:7], "little") >= 244100001]
        self.assertEqual(len(flood), 300)
        self.assertEqual(len({d[3:7] for _, d in flood}), 300)  # 300 different MMSIs
        self.assertLessEqual(max(t for t, _ in flood) - min(t for t, _ in flood), 10.0)
        self.assertEqual({source_of(cid) for _, cid, _ in ais}, {g.SA_AIS})
        # fast packets of one source never interleave: the frame index runs 0, 1, 2, 3 in order
        self.assertEqual([d[0] & 0x1F for _, _, d in ais], [i % 4 for i in range(len(ais))])
        self.assertGreater(self.count(sc, g.PGN_DEPTH), 50)  # other sources stay at normal rate

    def test_radar_standby_claim_and_heartbeat(self):
        sc = scenario("radar-standby")
        claims = [d for _, cid, d in sc.frames if pgn_of(cid) == g.PGN_ADDRESS_CLAIM and source_of(cid) == g.SA_RADAR]
        self.assertEqual(len(claims), 1)
        name = int.from_bytes(claims[0], "little")
        self.assertEqual((name >> 40) & 0xFF, g.FUNCTION_RADAR)
        self.assertEqual((name >> 49) & 0x7F, g.DEVICE_CLASS_NAVIGATION)
        beats = [t - g.T0 for t, cid, _ in sc.frames if pgn_of(cid) == g.PGN_HEARTBEAT and source_of(cid) == g.SA_RADAR]
        self.assertEqual(len(beats), 6)  # one every 10 s for the whole file
        self.assertTrue(all(9.9 < b - a < 10.1 for a, b in zip(beats, beats[1:])))
        self.assertEqual(
            sum(1 for _, cid, _ in sc.frames if source_of(cid) == g.SA_RADAR), 1 + len(beats)
        )  # no target data
        self.assertEqual(sc.supports, ["SD-10"])

    def test_device_name_default_class_unchanged(self):
        # U4: the new device class argument must not change the NAME of any older device.
        self.assertEqual(g.device_name(1001, 273, 130), g.device_name(1001, 273, 130, 0))
        self.assertEqual(int.from_bytes(g.device_name(1001, 273, 130), "little") >> 48, 0)

    def test_new_fixtures_leave_existing_ones_unchanged(self):
        # G4: new scenarios come last, so each older scenario keeps its seed and its frames.
        names = [s.name for s in g.build(1)]
        self.assertEqual(
            names[:9],
            [
                "baseline",
                "stale-source",
                "silent-integration",
                "flood",
                "out-of-range",
                "clock-jump",
                "duplicate-source",
                "western-longitude",
                "gps-single-bad-fix",
            ],
        )
        self.assertEqual(names[-3:], ["gnss-jump", "ais-flood", "radar-standby"])

    def test_all_frames_are_valid_can(self):
        for sc in g.build(1):
            for _, cid, d in sc.frames:
                self.assertLess(cid, 1 << 29)
                self.assertLessEqual(len(d), 8)


class OutputTests(unittest.TestCase):
    def test_write_and_manifest(self):
        out = Path(tempfile.mkdtemp())
        paths = g.write(out, 1)
        self.assertEqual(len(paths), 2 * len(g.SCENARIOS))
        manifest = json.loads((out / "stale-source.json").read_text())
        self.assertTrue(manifest["synthetic"])
        self.assertEqual(manifest["supports_seeded_defects"], [])
        self.assertEqual(manifest["requirements"], ["CORE-DP-10"])
        lines = (out / "baseline.candump").read_text().splitlines()
        self.assertEqual(len(lines), json.loads((out / "baseline.json").read_text())["frame_count"])
        g.parse_line(lines[0])

    def test_requirement_ids_exist(self):
        files = list((ROOT / "docs/requirements").glob("*.md")) + [
            ROOT / "docs/specs/core.md"
        ]  # AC-CS IDs live in the spec
        text = "\n".join(p.read_text() for p in files)
        for sc in g.build(1):
            for rid in sc.requirements:
                self.assertIn(f"- {rid}.", text, rid)

    def test_defect_listed_only_for_its_own_fixture(self):
        listed = {s.name: s.supports for s in g.build(1) if s.supports}
        self.assertEqual(
            listed,
            {
                "silent-integration": ["SD-09"],
                "western-longitude": ["SD-04"],
                "gps-single-bad-fix": ["SD-05"],
                "radar-standby": ["SD-10"],
            },
        )

    def test_position_is_far_from_land(self):
        for _, cid, d in scenario("baseline").frames:
            if pgn_of(cid) == g.PGN_POSITION_RAPID:
                lat = int.from_bytes(d[0:4], "little", signed=True) / 1e7
                lon = int.from_bytes(d[4:8], "little", signed=True) / 1e7
                self.assertAlmostEqual(lat, g.MID_LAT, delta=0.01)
                self.assertAlmostEqual(lon, g.MID_LON, delta=0.01)

    def test_every_sd_is_covered_or_explained(self):
        catalogue = (ROOT / "eval/seeded-defects/README.md").read_text()
        ids = {f"SD-{i:02d}" for i in range(1, 11) if f"SD-{i:02d}" in catalogue}
        covered = {sd for s in g.build(1) for sd in s.supports}
        self.assertEqual(ids, covered | set(g.NOT_BUS_TESTABLE))

    def test_committed_fixtures_match_generator(self):
        committed = ROOT / "eval/fixtures"
        if not committed.exists():
            self.skipTest("no committed fixtures")
        out = Path(tempfile.mkdtemp())
        g.write(out, 1)
        for path in out.iterdir():
            self.assertEqual((committed / path.name).read_bytes(), path.read_bytes(), path.name)


if __name__ == "__main__":
    unittest.main()
