"""The desktop handoff, using only small files and no game, editor or compiler."""
import copy
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest import mock

import desktop_release as release
import new_pc


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj), encoding="utf-8")


def symbols(folder):
    stem = folder / "Windows/WipeoutBuggy/Binaries/Win64/WipeoutBuggy-Win64-Shipping"
    stem.parent.mkdir(parents=True, exist_ok=True)
    guid = bytes(range(16))
    exe = bytearray(1200)
    struct.pack_into("<I", exe, 60, 128)
    struct.pack_into("<4sHH", exe, 128, b"PE\0\0", 0x8664, 1)
    struct.pack_into("<H", exe, 148, 240)
    struct.pack_into("<H", exe, 152, 0x20b)
    struct.pack_into("<II", exe, 312, 4096, 28)
    struct.pack_into("<III", exe, 404, 4096, 512, 512)
    struct.pack_into("<IIII", exe, 524, 2, 40, 4160, 576)
    struct.pack_into("<4s16sI", exe, 576, b"RSDS", guid, 7)
    stem.with_suffix(".exe").write_bytes(exe)
    pdb = bytearray(4096)
    pdb[:32] = b"Microsoft C/C++ MSF 7.00\r\n\x1aDS\0\0\0"
    struct.pack_into("<6I", pdb, 32, 512, 1, 8, 20, 0, 3)
    struct.pack_into("<I", pdb, 1536, 4)
    struct.pack_into("<5I", pdb, 2048, 2, 35, 40, 5, 6)
    struct.pack_into("<I16s", pdb, 3080, 7, guid)
    stem.with_suffix(".pdb").write_bytes(pdb)
    return stem.with_suffix(".pdb")


class Desktop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="Two builds ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dev, self.ship = self.root / "PackagedDev", self.root / "PackagedNew"
        self.proof = self.root / "checks"
        for package, config, date in ((self.dev, "Development", "010101"), (self.ship, "Shipping", "020202")):
            version = f"2026-12-26_{date}_1234abcd"
            stamp = dict(config=config, version=version, commit="1234abcd", uncommitted_changes=False)
            write(package / "version.json", stamp)
            write(package / "check.json", dict(version=version, passed=True))
            (package / "Windows").mkdir()
            (package / new_pc.EXE).write_bytes(b"stub")
            live = dict.fromkeys(release.OTHER, 1)
            live.update(release.ULTRA)
            scenes = [dict(name=name, frames=400, look_one=True, fast_mode=False, picture=live, requested={"r.HZBOcclusion": "true"})
                      for name in ("Crowd_700", "Towers_35")]
            report = dict(scenes=scenes, version=version, build_config=config, res_x=1920, res_y=1080,
                          internal_res_x=1920, internal_res_y=1080, tune_keys=True, friends=False)
            write(self.proof / config / "Saved/SpeedTests/desktop.json", report)
        self.pdb = symbols(self.ship)
        self.keys = self.proof / "Keys/Saved"
        write(self.keys / "keys.json", dict(stops=15, failed=0))
        self.f3 = self.keys / "Problems/example"
        write(self.f3 / "problem.json", dict(format=1, when="today", version=version, kind="problem", words="test",
              fixed="", level="Coast", map="Coast", wave=1, surfers=25, x=0, y=0, z=0, picture_ms=7, last_minute="ok",
              last_seconds=[{}], f1=[], round="round.jsonl", picture="picture.png", moment="moment.json"))
        write(self.keys / "Runs/round.jsonl", dict(line="start", version=version))
        write(self.f3 / "moment.json", dict(map="Coast"))
        (self.f3 / "picture.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    def verify(self):
        release.desktop(self.dev, self.ship, self.proof)

    def test_same_ultra_and_complete_report(self):
        self.verify()
        with mock.patch.object(new_pc, "GAME", self.root):
            self.assertEqual(new_pc.find_game(None)[0], self.dev)

    def test_mismatch_cannot_pass(self):
        file = self.proof / "Shipping/Saved/SpeedTests/desktop.json"
        original = release.read(file)
        for key, value in (("r.GTSyncType", 0), ("r.HZBOcclusion", "false"), ("r.ScreenPercentage", 75),
                           ("r.TSR.Resurrection", "missing"), ("sg.ShadowQuality", 2)):
            bad = copy.deepcopy(original)
            bad["scenes"][0]["picture"][key] = value
            write(file, bad)
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify()
        bad = copy.deepcopy(original)
        bad["scenes"][0]["fast_mode"] = True
        write(file, bad)
        with self.assertRaisesRegex(ValueError, "Fast mode off"):
            self.verify()
        for key, value in (("friends", True), ("tune_keys", False), ("version", "stale"), ("res_x", 1280)):
            write(file, dict(original, **{key: value}))
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify()

    def test_missing_report_or_failed_keys(self):
        write(self.keys / "keys.json", dict(stops=15, failed=1))
        with self.assertRaises(ValueError):
            self.verify()
        write(self.keys / "keys.json", dict(stops=15, failed=0))
        (self.f3 / "moment.json").unlink()
        with self.assertRaises(FileNotFoundError):
            self.verify()

    def test_build_mismatch_and_failed_check(self):
        file = self.dev / "version.json"
        stamp = release.read(file)
        for change in ({"uncommitted_changes": True}, {"commit": "another"}):
            write(file, dict(stamp, **change))
            with self.assertRaises(ValueError):
                self.verify()
        write(file, stamp)
        write(self.dev / "check.json", dict(version=stamp["version"], passed=False))
        with self.assertRaises(ValueError):
            self.verify()

    def test_symbols_match_guid_and_age(self):
        self.assertTrue(release.symbols(self.ship).endswith("-7"))
        good = self.pdb.read_bytes()
        for offset in (3080, 3084):
            changed = bytearray(good)
            changed[offset] ^= 1
            self.pdb.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "different builds"):
                release.symbols(self.ship)
        self.pdb.write_bytes(good[:2000])
        with self.assertRaisesRegex(ValueError, "truncated"):
            release.symbols(self.ship)

    @unittest.skipUnless(shutil.which("pwsh"), "requires PowerShell")
    def test_paired_build_and_failing_recheck(self):
        # Use the actual build orchestration, file handoff, checks and symbol retention.
        # Only the engine/packager calls and play results are replaced by files.
        source = Path(__file__).resolve().parent
        tools = self.root / "game/Tools"
        tools.mkdir(parents=True)
        for name in ("check_package.py", "desktop_release.py", "play_report.py"):
            shutil.copyfile(source / name, tools / name)
        common = """$Game = Split-Path $PSScriptRoot
function Find-Engine($hint) { $Game }
"""
        (tools / "Common.ps1").write_text(common, encoding="utf8")
        version = (source / "Version.ps1").read_text(encoding="utf8") + r"""
function Get-CleanRevision { '1234abcd' }
function Invoke-Check { [pscustomobject]@{ Bad = @(); Notes = @(); Errors = @() } }
function Invoke-Game($Folder, $Arguments, $Log, $Seconds, [switch]$Native) {
  if (!$Native) { throw 'expected native resolution' }
  $user = ($Arguments | Where-Object { $_ -like '-UserDir=*' }).Substring(9)
  $name = Split-Path $user -Leaf
  if ($name -eq 'Keys' -and ('-PlayLog' -notin $Arguments -or '-DesktopCheck' -notin $Arguments)) { throw 'keys missing' }
  Copy-Item -LiteralPath (Join-Path $env:WB_FIXTURE "checks/$name/Saved") -Destination $user -Recurse -Force
  [pscustomobject]@{ Crashed=$false; TimedOut=$false; Code=0; WrongPaint=@() }
}
"""
        (tools / "Version.ps1").write_text(version, encoding="utf8")
        driver = (source / "Build.ps1").read_text(encoding="utf8")
        # Cut out the compiler, editor and staging commands entirely.
        before = driver.index("# On 25 December")
        after = driver.index("  if ($Shipping) { Save-ShippingSymbols")
        driver = driver[:before] + r"""
if ($Package) {
  $template = if ($Shipping) { 'PackagedNew' } else { 'PackagedDev' }
  Copy-Item -LiteralPath (Join-Path $env:WB_FIXTURE $template) -Destination $new -Recurse
  $stamp = Read-Json (Join-Path $new 'version.json')
  $stamp | Add-Member desktop_shipping ([bool]$DesktopShipping)
  Write-Json $stamp (Join-Path $new 'version.json')
""" + driver[after:]
        driver = driver[:driver.index("if ($Package -or $Swap)")] + "throw 'unexpected promotion'"
        (tools / "Build.ps1").write_text(driver, encoding="utf8")
        env = dict(os.environ, WB_FIXTURE=str(self.root), WB_VERSIONS=str(self.root / "versions"), WB_DISPLAY_VERSION="13.8")
        cmd = ["pwsh", "-NoProfile", "-File", str(tools / "Build.ps1"), "-NoSwap", "-NoSpeed"]
        result = subprocess.run(cmd + ["-Package", "-DesktopShipping"], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((tools.parent / "PackagedDev/check.json").exists())
        verdict = tools.parent / "PackagedNew/check.json"
        self.assertTrue(release.read(verdict)["desktop_verified"])
        self.assertFalse((tools.parent / "Packaged").exists())
        write(self.keys / "keys.json", dict(stops=15, failed=1))
        failed = subprocess.run(cmd + ["-Check"], env=env, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("Menu key check failed", failed.stderr)
        self.assertFalse(verdict.exists(), "a failed recheck must invalidate the first pass")

    @unittest.skipUnless(shutil.which("pwsh"), "requires PowerShell")
    def test_real_handoff_helpers(self):
        ini = Path("Windows/WipeoutBuggy/Saved/Config/Windows/GameUserSettings.ini")
        src = self.dev / ini
        src.parent.mkdir(parents=True)
        src.write_bytes(b"untouched\r\n")
        script = Path(__file__).resolve().with_name("Version.ps1")
        code = r"""
        $ErrorActionPreference = 'Stop'
        . $env:WB_HELPERS
        $Game = $env:WB_TEST
        $dev = Join-Path $Game 'PackagedDev'
        $ship = Join-Path $Game 'PackagedNew'
        Copy-DisplaySettings $dev $ship
        Save-ShippingSymbols $ship
        Save-ShippingSymbols $ship
        if (@(Get-Problems $dev).Count) { throw 'valid check rejected' }
        """
        subprocess.run(["pwsh", "-NoProfile", "-Command", code], check=True,
                       env=dict(os.environ, WB_HELPERS=str(script), WB_TEST=str(self.root), WB_VERSIONS=str(self.root / "versions")))
        self.assertEqual((self.ship / ini).read_bytes(), src.read_bytes())
        self.assertEqual(src.read_bytes(), b"untouched\r\n")
        self.assertEqual(next((self.root / "versions/Symbols").glob("*/*.pdb")).read_bytes(), self.pdb.read_bytes())


if __name__ == "__main__":
    unittest.main()
