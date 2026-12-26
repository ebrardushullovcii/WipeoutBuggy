"""Exercise the nightly report without launching Unreal or taking a queue ticket."""
from contextlib import redirect_stdout
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import trap_test as sweep


HEADER = "site angle x y z pitch yaw roll touched first_m second_m result"


def trial(site, angle, outcome, x=-47, z=23.2, contact="bridge"):
    return f"{site} {angle} {x} 95 {z} 0 10 0 {contact} 1.1 12 {outcome}"


def fixture(folder, counts, rows):
    (folder / "counts.txt").write_text(counts, encoding="ascii")
    text = "\n".join([HEADER, *rows]).replace(" ", "\t")
    (folder / "attempts.tsv").write_text(text, encoding="utf-8")


class TrapReports(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_merge_nearby_contacts_and_keep_decks_apart(self):
        fixture(self.folder, "3 7 2 1 4", [
            trial(0, 0, "first"), trial(0, 1, "free"), trial(0, 2, "out"),
            trial(1, 0, "failed", x=-46, contact="house"), trial(1, 1, "second"),
            trial(2, 0, "first", z=17), trial(2, 1, "free", z=17)])
        _, photos = sweep.report(self.folder)
        self.assertEqual(len(photos), 2)
        first, lower = (p[2] for p in photos)
        self.assertEqual((first["stuck"], first["tries"]), (3, 4))
        self.assertEqual((first["first"], first["second"], first["failed"]), (1, 1, 1))
        self.assertEqual(first["touched"], "bridge + house")
        self.assertEqual((lower["z"], lower["tries"]), ("17", 2))
        self.assertEqual((self.folder / "photos.txt").read_text().splitlines()[0], "-46 95 23.2 0 10 0")

    def test_incomplete_duplicate_or_no_valid_drives_cannot_pass(self):
        for counts, rows in [("1 2 1 0 0", [trial(0, 0, "free")]),
                             ("1 2 1 0 0", [trial(0, 0, "free")] * 2),
                             ("1 1 2 1 0", [trial(0, 0, "out")]),
                             ("1 1 2 0 0", [trial(0, 0, "free", x="nan")])]:
            fixture(self.folder, counts, rows)
            with self.assertRaises(ValueError):
                sweep.report(self.folder)

    def test_top_ten_prioritize_failed_resets_without_truncating_list(self):
        rows = [trial(i, 0, "first", x=i * 10) for i in range(12)]
        rows.append(trial(12, 0, "failed", x=120))
        fixture(self.folder, "13 13 26 0 13", rows)
        _, photos = sweep.report(self.folder)
        self.assertEqual(len(photos), 10)
        self.assertEqual(photos[0][2]["x"], "120")
        self.assertEqual(len((self.folder / "places.csv").read_text().splitlines()), 14)

    def test_queue_all_levels_and_continue_after_missing_result(self):
        for missing in (True, False):
            calls = []

            def fake(level, tag, mode, switches=()):
                calls.append((level, mode))
                if not missing or level != "Coast":
                    fixture(self.folder / "Saved" / "TrapTests" / tag / level,
                            "1 3 0 0 0", [trial(0, i, "free") for i in range(3)])

            output = io.StringIO()
            with patch.object(sweep, "GAME", self.folder), patch.object(sweep, "queue", fake), redirect_stdout(output):
                self.assertEqual(sweep.run(sweep.MAPS + sweep.TRACKS), int(missing))
            self.assertEqual(len(set(calls)), 15)
            self.assertEqual(output.getvalue().splitlines()[-1], "FAILED" if missing else "PASSED")

    def test_even_a_rescued_trap_fails_and_gets_photographed(self):
        calls = []

        def fake(level, tag, mode, switches=()):
            calls.append(mode)
            if mode == "drive":
                fixture(self.folder / "Saved" / "TrapTests" / tag / level,
                        "1 1 2 0 1", [trial(0, 1, "first")])

        with patch.object(sweep, "GAME", self.folder), patch.object(sweep, "queue", fake), \
                patch.object(sweep, "sheet") as sheets, redirect_stdout(io.StringIO()):
            self.assertEqual(sweep.run(["Dam"]), 1)
            self.assertEqual(calls, ["drive", "photos"])
            self.assertEqual(sheets.call_count, 2)

    def test_a_switch_reaches_the_game_and_the_summary(self):
        with patch.object(sweep.subprocess, "run") as launch:
            sweep.queue("Dam", "123", "drive", ["NoTownGuards"])
            command = launch.call_args.args[0]
            self.assertEqual(command[-5:], ["--switch=NoTownGuards", "--worker", "Dam", "123", "drive"])
        (self.folder / "Saved" / "TrapTests" / "123" / "Dam").mkdir(parents=True)
        with patch.object(sweep, "GAME", self.folder), patch.object(sweep.subprocess, "run") as launch:
            launch.return_value.returncode = 0
            sweep.worker("Dam", "123", "drive", ["NoTownGuards"])
            self.assertEqual(launch.call_args.args[0][-1], "-NoTownGuards")
        seen = []

        def fake(level, tag, mode, switches=()):
            seen.append(tuple(switches))
            fixture(self.folder / "Saved" / "TrapTests" / tag / level, "1 3 0 0 0", [trial(0, i, "free") for i in range(3)])

        output = io.StringIO()
        with patch.object(sweep, "GAME", self.folder), patch.object(sweep, "queue", fake), redirect_stdout(output):
            sweep.run(["Dam"], ["NoTownGuards"])
        self.assertEqual(seen, [("NoTownGuards",)])
        self.assertIn("Switches: -NoTownGuards", output.getvalue())

    def test_real_queue_command(self):
        with patch.object(sweep.subprocess, "run") as launch:
            sweep.queue("Dam", "123", "drive")
            command = launch.call_args.args[0]
            self.assertEqual(command[1:4], ["D:/UnrealSetup/turn.sh", "unreal", "4000"])
            self.assertEqual(command[-4:], ["--worker", "Dam", "123", "drive"])
