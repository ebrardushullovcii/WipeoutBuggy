"""Tests make_zip.py with a small pretend build and a pretend engine: python test_make_zip.py. Needs only Python."""
import contextlib, csv, io, json, tempfile, unittest, zipfile
from pathlib import Path
from unittest import mock

import make_zip

EXE = "Windows/WipeoutBuggy/Binaries/Win64/WipeoutBuggy-Win64-Shipping.exe"


class MakeZip(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.at = Path(tmp.name)
        for name, data in {
            "Windows/WipeoutBuggy.exe": b"MZ" * 500, EXE: b"MZ" * 900, EXE.replace(".exe", ".pdb"): b"x" * 5000, "Windows/Manifest_UFSFiles_Win64.txt": b"list",
            "Windows/WipeoutBuggy/Content/Paks/WipeoutBuggy-Windows.ucas": bytes(range(256)) * 40, "Windows/WipeoutBuggy/Saved/Logs/a.log": b"played", "Windows/Engine/Extras/Redist/en-us/vc_redist.x64.exe": b"MZ",
            "version.json": json.dumps({"version": "2026-12-26_101500_abc1234", "commit": "abc1234", "config": "Shipping", "separate_friends": True, "uncommitted_changes": False}).encode(), "check.json": b'\xef\xbb\xbf{"passed": true}',
        }.items(): self.put("build/" + name, data)
        for i in range(120): self.put(f"Engine/Source/ThirdParty/Licenses/Part{i}_License.txt", f"License {i}\nfree".encode("utf-16" if i % 2 else "utf-8"))
        self.put("Engine/Source/ThirdParty/Licenses/More/One.pdf", b"%PDF")
        for name in make_zip.ACL_FILES: self.put(f"Engine/{make_zip.ACL}/{name}", b"MIT License")
        for name, where in make_zip.IN_SOURCE.items(): self.put(f"Engine/Source/ThirdParty/{where.replace('**', 'a').replace('*', 'b')}", f"/*\n * Copyright {name}\n *\n * Be kind.\n */\n#pragma once".encode())

    def put(self, name, data):
        f = self.at / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)

    def make(self, out="out", **more):
        with contextlib.redirect_stdout(io.StringIO()): return make_zip.make(self.at / "build", make_zip.find_engine(str(self.at)), self.at / out, **more)

    def refuses(self, words, **more):
        with self.assertRaisesRegex(make_zip.Wrong, words): self.make(**more)
        self.assertFalse(list(self.at.glob("out/*")))

    def test_what_is_in_it(self):
        file = self.make()
        self.assertEqual(file.name, "Wipeout Buggy 2026-12-26.zip")
        with zipfile.ZipFile(file) as z:
            names = z.namelist(); read = lambda n: z.read("Wipeout Buggy/" + n)
            self.assertTrue(all(n.startswith("Wipeout Buggy/") for n in names))
            for n in ("WipeoutBuggy.exe", "How to start.txt", "Credits.txt", "Licenses/Bowlby One.txt", "Licenses/Barlow.txt", "Licenses/Animation Compression Library.txt", "Licenses/Parts of Unreal Engine/More/One.pdf", "Engine/Extras/Redist/en-us/vc_redist.x64.exe"): read(n)
            self.assertFalse([n for n in names if n.endswith((".pdb", ".log")) or "Manifest_" in n or "Saved" in n or "check.json" in n])
            self.assertEqual(json.loads(read("version.json")), {"version": "2026-12-26_101500_abc1234", "commit": "abc1234", "config": "Shipping", "for_friends": True})
            self.assertTrue(read("WipeoutBuggy/Binaries/Win64/WipeoutBuggy.friends"))
            self.assertIn(b"WipeoutBuggyFriends", read("How to start.txt"))
            data = make_zip.GAME.parent / "data"
            with (data / "cars.csv").open(encoding="utf-8-sig") as cars:
                starter = next(row["StartingWeapon"] for row in csv.DictReader(cars) if row["Name"] == "Buggy")
            with (data / "weapons.csv").open(encoding="utf-8-sig") as weapons:
                name = next(row["DisplayName"] for row in csv.DictReader(weapons) if row["Name"] == starter)
            self.assertIn(name.casefold(), read("How to start.txt").decode().casefold())
            parts = read("Licenses/Parts of Unreal Engine.txt").decode("utf-8")
            self.assertTrue(all(f"License {i}\r\nfree" in parts for i in range(120)))
            self.assertEqual(read("WipeoutBuggy/Content/Paks/WipeoutBuggy-Windows.ucas"), bytes(range(256)) * 40)

    def test_display_version(self):
        source = self.at / "build/version.json"
        stamp = json.loads(source.read_text())
        stamp["displayVersion"] = "13.10"
        source.write_text(json.dumps(stamp))
        with zipfile.ZipFile(self.make()) as z:
            packed = json.loads(z.read("Wipeout Buggy/version.json"))
        self.assertEqual(packed["displayVersion"], "13.10")
        self.assertEqual(packed["version"], stamp["version"])

    def test_same_every_time(self):
        self.assertEqual(self.make("one").read_bytes(), self.make("two").read_bytes())

    def test_names_and_folders(self):
        self.put("build/" + EXE, b"MZ" + "D:\\Secret\\Place\\x.cpp".encode("utf-16-le"))
        self.make("fine")
        self.refuses("Shipping.exe: D:.Secret.Place", extra_words=["D:/Secret/Place"])
        self.put("build/Windows/a.json", b'{"by": "jomiller", "in": "d:\\\\secret\\\\place"}')
        self.refuses("a.json: jomiller", extra_words=["JoMiller"])
        self.make("anyway", extra_words=["JoMiller"], anyway=True)

    def test_wrong_builds(self):
        self.put("build/check.json", b'{"passed": false}'); self.refuses("failed its check")
        (self.at / "build/check.json").unlink(); self.refuses("never checked")
        self.put("build/version.json", b'{"version": "2026-12-26_101500_abc", "config": "Development"}'); self.refuses("Development build")
        (self.at / "build" / EXE).unlink(); self.put("build/version.json", b'{"version": "2026-12-26_101500_abc", "config": "Shipping", "separate_friends": true}'); self.refuses("Shipping.exe isn't in the build")

    def test_sentence_that_waits(self):
        self.put("Friends/a.txt", b"One.\n\n[needs data/new.csv] Two\nlines.\n\nThree.\n")
        with mock.patch.object(make_zip, "GAME", self.at):
            self.assertEqual(make_zip.friends_text("a.txt", self.at), "One.\n\nThree.\n")
            self.put("data/new.csv", b"")
            self.assertEqual(make_zip.friends_text("a.txt", self.at), "One.\n\nTwo\nlines.\n\nThree.\n")

    def test_legacy_cannot_share_desktop_saves(self):
        self.put("build/version.json", b'{"version":"old","config":"Shipping"}')
        self.refuses("separate saves", anyway=True)

    def test_missing_license(self):
        (self.at / "Engine" / make_zip.ACL / "LICENSE").unlink(); self.refuses("LICENSE is missing")


if __name__ == "__main__":
    unittest.main()
