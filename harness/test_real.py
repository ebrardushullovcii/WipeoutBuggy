#!/usr/bin/env python3
"""Does a folder of start files say which version it fits?   python3 harness/test_real.py

A later version can read a table that the folder doesn't have, and then the real game doesn't start. That happened on
25 December with path_lines.csv. These cases need no build."""
import shutil, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real  # noqa: E402


class FitsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / "data").mkdir(parents=True)
        self.put("rules.csv", "Key,Value\nA,1\n")
        self.put("towers.csv", "Name,Cost\nFreezer,100\n")
        (self.repo / "data" / "README.md").write_text("words", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        (self.repo / "data" / name).write_bytes(text.encode())

    def export(self, own=None, note=True):
        """What harness.py real does for one start of the game."""
        folder = Path(self.tmp.name) / "real" / "1"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        shutil.copytree(self.repo / "data", folder / "data")
        for f, text in (own or {}).items():
            (folder / "data" / f).write_text(text, encoding="utf-8")
        if note:
            real.stamp(folder, self.repo, own or {})
        return folder

    def test_fresh_files_fit(self):
        says, ok = real.fits(self.export(), self.repo)
        self.assertTrue(ok, says)
        self.assertIn("fits this version", says[-1])
        self.assertIn("all 2 files", says[-1])

    def test_the_scenarios_own_table_is_no_change(self):
        says, ok = real.fits(self.export({"rules.csv": "Key,Value\nA,100\n"}), self.repo)
        self.assertTrue(ok, says)
        self.assertIn("1 of them the scenario's own", says[-1])

    def test_a_table_the_folder_never_had_is_missing(self):
        folder = self.export()
        self.put("path_lines.csv", "Tower,Line\nFreezer,Cold\n")
        says, ok = real.fits(folder, self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("MISSING path_lines.csv" in x for x in says), says)
        self.assertTrue(any("--add" in x for x in says), says)
        self.assertFalse((folder / "data" / "path_lines.csv").exists())

    def test_add_copies_it_and_then_it_fits(self):
        folder = self.export({"rules.csv": "Key,Value\nA,100\n"})
        self.put("path_lines.csv", "Tower,Line\nFreezer,Cold\n")
        says, ok = real.fits(folder, self.repo, add=True)
        self.assertTrue(ok, says)
        self.assertEqual((folder / "data" / "path_lines.csv").read_bytes(), (self.repo / "data" / "path_lines.csv").read_bytes())
        self.assertEqual((folder / "data" / "rules.csv").read_text(), "Key,Value\nA,100\n")
        self.assertTrue(real.fits(folder, self.repo)[1])

    def test_a_table_that_changed_since_is_said(self):
        folder = self.export()
        self.put("towers.csv", "Name,Cost\nFreezer,120\n")
        says, ok = real.fits(folder, self.repo, add=True)
        self.assertFalse(ok)
        self.assertTrue(any("CHANGED towers.csv" in x for x in says), says)
        self.assertFalse(any("--add" in x for x in says), says)

    def test_a_changed_table_under_the_scenarios_own_is_said_too(self):
        folder = self.export({"towers.csv": "Name,Cost\nFreezer,1\n"})
        self.put("towers.csv", "Name,Cost\nFreezer,120\n")
        self.assertFalse(real.fits(folder, self.repo)[1])

    def test_windows_line_ends_are_no_change(self):
        folder = self.export()
        self.put("towers.csv", "Name,Cost\r\nFreezer,100\r\n")
        says, ok = real.fits(folder, self.repo)
        self.assertTrue(ok, says)

    def test_a_table_no_longer_read_does_no_harm(self):
        folder = self.export()
        (self.repo / "data" / "rules.csv").unlink()
        says, ok = real.fits(folder, self.repo)
        self.assertTrue(ok, says)
        self.assertTrue(any("no longer in data/" in x and "rules.csv" in x for x in says), says)

    def test_older_folders_without_the_note(self):
        folder = self.export({"rules.csv": "Key,Value\nA,100\n"}, note=False)
        says, ok = real.fits(folder, self.repo)
        self.assertTrue(ok, says)
        self.assertIn("has no fits.json", says[0])
        self.assertTrue(any("differs from data/: rules.csv" in x for x in says), says)
        self.put("path_lines.csv", "Tower,Line\nFreezer,Cold\n")
        says, ok = real.fits(folder, self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("MISSING path_lines.csv" in x for x in says), says)

    def test_the_command_takes_the_folder_of_all_starts(self):
        folder = self.export()
        self.assertEqual([d.name for d in sorted(folder.parent.iterdir())], ["1"])
        self.assertTrue((folder / real.FITS).exists())
        self.assertNotIn("README.md", real.tables(folder / "data"))


if __name__ == "__main__":
    unittest.main()
