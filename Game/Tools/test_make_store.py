"""Tests make_store.py with the pretend build of test_make_zip.py: python test_make_store.py. Needs only Python."""
import contextlib, io, json, unittest
from unittest import mock

import check_songs, make_store, make_zip
from test_make_zip import EXE, MakeZip


class MakeStore(unittest.TestCase):
    put = MakeZip.put

    def setUp(self):
        MakeZip.setUp(self)
        # The real credits name Flow Music as long as its songs are in the game, and then nothing is made. That has a test of its own below.
        real = make_zip.friends_text
        clean = mock.patch.object(make_zip, "friends_text", lambda *a, **k: real(*a, **k).replace("Flow Music", "our own")); clean.start(); self.addCleanup(clean.stop)
        self.stamp(separate_store=True)
        self.ini(4000)
        self.songs("music_battle_own_1_groove")

    def songs(self, *names):
        self.put("build/Windows/WipeoutBuggy/Content/Paks/global.utoc", b"\x07\0\0\0" + b".uasset\0\x1a\0\0\0".join(n.encode() for n in names))

    def stamp(self, **more):
        f = self.at / "build/version.json"; f.write_text(json.dumps({**json.loads(f.read_text()), **more}))

    def ini(self, app):
        self.put("a.ini", f"[Other]\nSteamAppId=7\n[Stores]\nSteamAppId={app}\n".encode())

    def make(self, anyway=False):
        with contextlib.redirect_stdout(io.StringIO()):
            return make_store.make(self.at / "build", make_zip.find_engine(str(self.at)), self.at / "store", self.at / "a.ini", anyway=anyway)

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

    def test_no_song_from_flow_music(self):
        for bad in ("music_battle_new_1_groove", "music_moon_b_new_5_boss", "music_title_new"):
            self.songs("music_battle_own_1_groove", bad)
            with self.assertRaisesRegex(make_zip.Wrong, bad): self.make()
            with self.assertRaisesRegex(make_zip.Wrong, bad): self.make(anyway=True)
        self.assertFalse((self.at / "store/content").exists())

    def test_no_switch_and_no_credit(self):
        for inside in (b"OwnSongs", "OwnSongs".encode("utf-16-le"), b"music_ship_new_2_drive", "music_title_new".encode("utf-16-le"), "From Flow Music".encode("utf-16-le")):
            self.put("build/" + EXE, b"MZ\0" + inside + b"\0\0")
            with self.assertRaisesRegex(make_zip.Wrong, "Shipping.exe"): self.make()
        found, _ = check_songs.in_build({"Credits.txt": b"Some songs were generated with Google Flow Music."})
        self.assertIn("Credits.txt", found)
        self.assertIn("WipeoutBuggy.app/WipeoutBuggy", check_songs.in_build({"WipeoutBuggy.app/WipeoutBuggy": b"\0OwnSongs\0"})[0])
        self.assertFalse(check_songs.in_build({"Credits.txt": b"MuseScore_General", "a.exe": b"unlock_new music_trip_ski_1_groove"})[0])

    def test_songs_nobody_can_see(self):
        self.songs("nothing")
        with self.assertRaisesRegex(make_zip.Wrong, "No song at all"): self.make()
        self.assertTrue(self.make(anyway=True).is_dir())


if __name__ == "__main__":
    unittest.main()
