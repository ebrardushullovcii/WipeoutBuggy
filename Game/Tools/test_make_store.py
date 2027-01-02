"""Tests make_store.py with the pretend build of test_make_zip.py: python test_make_store.py. Needs only Python."""
import contextlib, io, json, unittest

import make_store, make_zip
from test_make_zip import EXE, MakeZip


class MakeStore(unittest.TestCase):
    put = MakeZip.put

    def setUp(self):
        MakeZip.setUp(self)
        self.stamp(separate_store=True)
        self.ini(4000)

    def stamp(self, **more):
        f = self.at / "build/version.json"; f.write_text(json.dumps({**json.loads(f.read_text()), **more}))

    def ini(self, app):
        self.put("a.ini", f"[Other]\nSteamAppId=7\n[Stores]\nSteamAppId={app}\n".encode())

    def make(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return make_store.make(self.at / "build", make_zip.find_engine(str(self.at)), self.at / "store", self.at / "a.ini")

    def test_what_goes_to_steam(self):
        steam = "Windows/Engine/Binaries/ThirdParty/Steamworks/Steamv161/Win64/steam_api64.dll"
        self.put("build/" + steam, b"MZ"); self.put("build/" + EXE.rsplit("/", 1)[0] + "/steam_appid.txt", b"4000")
        out = self.make() / "content"
        names = {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()}
        for n in (steam[8:], "WipeoutBuggy.exe", "Credits.txt", "License agreement.txt", "Licenses/Barlow.txt", "WipeoutBuggy/Binaries/Win64/WipeoutBuggy.store"): self.assertIn(n, names)
        self.assertFalse([n for n in names if n.endswith((".pdb", ".log", ".friends", "steam_appid.txt", "How to start.txt"))])
        self.assertTrue(json.loads((out / "version.json").read_text())["for_store"])
        self.assertNotIn("for_friends", (out / "version.json").read_text())
        self.assertNotIn("pass it on", (out / "Credits.txt").read_text(encoding="utf-8"))

    def test_numbers(self):
        out = self.make()
        self.assertIn('"AppID" "4000"', (out / "app_build.vdf").read_text())
        self.assertIn('"4001" "depot_build.vdf"', (out / "app_build.vdf").read_text())
        self.assertIn('"SetLive" ""', (out / "app_build.vdf").read_text())
        self.assertIn('"DepotID" "4001"', (out / "depot_build.vdf").read_text())
        self.ini(0)
        self.assertFalse((self.make() / "app_build.vdf").exists())

    def test_leaves_strange_folders_alone(self):
        self.put("store/mine.txt", b"mine")
        with self.assertRaisesRegex(make_zip.Wrong, "didn't make"): self.make()
        self.assertTrue((self.at / "store/mine.txt").is_file())

    def test_older_build(self):
        self.stamp(separate_store=False)
        with self.assertRaisesRegex(make_zip.Wrong, "separate saves for store"): self.make()


if __name__ == "__main__":
    unittest.main()
