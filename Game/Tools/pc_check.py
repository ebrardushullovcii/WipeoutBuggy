"""Check the Windows package in a disposable profile. The controls check needs no hands.

Run from the repository root, e.g. python Game/Tools/pc_check.py display
Add --exe "path to the unpacked WipeoutBuggy.exe" to check the friends' ZIP.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


DEFAULT = Path(__file__).resolve().parents[1] / "Packaged" / "Windows" / "WipeoutBuggy.exe"
CHECKS = {
    "controls": "Check stock and 13.7 keyboard, mouse and simulated Xbox input offscreen.",
    "start": "Start offline. Check the first quality pick, change a volume, then quit. The second start should remember it.",
    "display": "Try a window, borderless and full screen. Let a change time out, then confirm one. Close during a different preview. Check the confirmed picture on restart.",
    "input": "Play a round and Salt Rush. Hold gas, switch away, release, return. Try the Windows key, sleep, pads, keyboard layouts and button reset. Try Calm while boosting.",
    "audio": "Mute music, then effects separately. Check the race finish, background sound, unplugging headphones and a new Windows default output.",
    "blocked": "Change a setting. Saving should fail visibly and play should continue. The test only blocks its own profile folder.",
}


def prepare(root, case):
    # Windows parses each option with a separate quoted value. Pass an argv list, never a shell string.
    profile, engine, reports = root / "Åsa Müller", root / "Engine", root / "Reports"
    engine.mkdir()
    reports.mkdir()
    if case == "blocked":
        profile.write_text("A file where this test needs a folder", encoding="utf-8")
    else:
        profile.mkdir()
        if case in ("input", "audio"):
            # Shipping may ignore a map on the command line. Unlock Salt Rush in this test profile.
            data = {"version": 1, "unlocked": {"maps": ["Coast", "Redwater"]},
                    "totals": {"rounds": 1}, "firstHour": {"tutorialOffered": True, "shortRoundDone": True}}
            (profile / "Profile.json").write_text(json.dumps(data), encoding="utf-8")
    return [f"-UserDir={engine}", f"-ProfileDir={profile}", f"-ReportTo={reports}",
            f"-GameUserSettingsINI={engine / 'GameUserSettings.ini'}", "-FirstStart"]


def run_controls(exe, folder, test, legacy=None):
    """Never use the player's profile, config, logs or previously written result."""
    folder.mkdir()
    args = [arg for arg in prepare(folder, "controls") if arg != "-FirstStart"]
    settings = folder / "Åsa Müller" / "Settings.json"
    result = folder / "run.json"
    if legacy is not None:
        data = json.loads(legacy.decode("utf-8-sig"))
        if data.get("version") != 1 or "shortcuts" in data or not isinstance(data.get("buttons"), dict):
            raise SystemExit("Expected a 13.7 test Settings.json with version 1 buttons.")
        keys = data["buttons"]
        boost, trick = keys.get("Boost, keyboard", "LeftShift"), keys.get("Trick, keyboard", "F")
        if (boost, trick) == ("F", "LeftShift"):
            args.append("-LegacyBoostF")
        elif (boost, trick) != ("LeftShift", "F"):
            raise SystemExit("Use a stock 13.7 test save or the one from its save tour.")
        shake = next((v for k, v in data.get("values", {}).items() if k.lower() == "shake"), 100)
        if type(shake) not in (int, float) or not 0 <= shake <= 100 or int(shake) != shake:
            raise SystemExit("Invalid shake value in the 13.7 fixture.")
        args.append(f"-LegacyShake={int(shake)}")
        settings.write_bytes(legacy)
    args += ["-RenderOffscreen", "-unattended", "-nosound", "-NoGamepad", "-NoSplash",
             "-windowed", "-ResX=1280", "-ResY=720", f"-MenuTest={test}",
             f"-MenuResult={result}", f"-abslog={folder / 'run.log'}"]
    # The outer package executable launches a child. Prefer the game itself so a timeout
    # ends just this process, including when the game hangs before the first menu.
    inner = exe.parent / "WipeoutBuggy" / "Binaries" / "Win64"
    for name in ("WipeoutBuggy-Win64-Shipping.exe", "WipeoutBuggy.exe"):
        if (inner / name).is_file():
            exe = inner / name
            break
    try:
        run = subprocess.run([str(exe), *args], cwd=exe.parent, timeout=180)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"{test} timed out before reporting a result.") from None
    if not result.is_file():
        raise SystemExit(f"{test} produced no result (exit {run.returncode}). Check the package.")
    summary = json.loads(result.read_text(encoding="utf-8-sig"))
    count = summary.get("stops")
    if run.returncode or summary.get("failed") != 0 or type(count) is not int or count < 1:
        raise SystemExit(f"{test} failed at {summary.get('firstFailure') or 'startup or exit'} "
                         f"(exit {run.returncode}, {summary.get('failed')} failed of {count}).")
    if test != "save" and (summary.get("test") != test or count != 21):
        raise SystemExit(f"Expected 21 checks for {test}. This package reported {summary}.")
    print(f"{test} passed {count}/{count}", flush=True)
    return settings


def controls(exe, root, legacy_exe=None, legacy_settings=None):
    if legacy_exe is not None:
        if legacy_exe == exe:
            raise SystemExit("Use the 13.7 package for --legacy-exe and the candidate for --exe.")
        legacy_settings = run_controls(legacy_exe, root / "writer", "save")
    if legacy_settings is not None:
        print("Using a copy of the supplied 13.7 test settings.", flush=True)
        legacy = legacy_settings.read_bytes()
    else:
        # The two changed keys and shake value from 13.7's -MenuTest=save.
        print("Using the 13.7 save-tour example. No original 13.7 file was supplied.", flush=True)
        legacy = json.dumps({"version": 1, "values": {"shake": 40},
                             "buttons": {"Boost, keyboard": "F", "Trick, keyboard": "LeftShift"}}).encode()
    print(CHECKS["controls"], flush=True)
    run_controls(exe, root / "clean", "controlcheck")
    run_controls(exe, root / "upgrade", "control137", legacy)
    print("42/42 simulated checks passed. Physical USB and Bluetooth delivery still need a real pad.")


def check(exe, case, root):
    args = prepare(root, case)
    print(CHECKS[case], flush=True)
    for attempt in range(2 if case in ("start", "display") else 1):
        if attempt:
            print("Restarting with the same test save. Check what came back, then quit.", flush=True)
        result = subprocess.run([str(exe), *args], cwd=exe.parent)
        if result.returncode:
            raise SystemExit(f"The game closed with code {result.returncode}.")
        if case == "blocked":
            continue
        path = root / "Åsa Müller" / "Settings.json"
        if not path.is_file():
            raise SystemExit("The test profile has no saved settings. Check the package and the save warning.")
        saved = json.loads(path.read_text(encoding="utf-8-sig"))
        values = {k.lower(): v for k, v in saved.get("values", {}).items()}
        print("Saved values", {k: values[k] for k in ("mode", "res", "fps", "qual", "rend", "music", "sfx", "calm") if k in values})
    print("Check the observations above by hand. This run used a disposable save.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CHECKS)
    parser.add_argument("--exe", type=Path, default=DEFAULT)
    legacy = parser.add_mutually_exclusive_group()
    legacy.add_argument("--legacy-exe", type=Path, help="13.7 package to create a fresh save-tour profile")
    legacy.add_argument("--legacy-settings", type=Path, help="Settings.json from a disposable 13.7 check")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run this check on Windows.")
    exe = args.exe.resolve()
    if not exe.is_file():
        parser.error("No packaged game here. Pass --exe with the path to the unpacked WipeoutBuggy.exe.")
    with tempfile.TemporaryDirectory(prefix="Buggy PC ") as folder:
        if args.case == "controls":
            for path in (args.legacy_exe, args.legacy_settings):
                if path and not path.is_file():
                    parser.error(f"Missing 13.7 test input {path}")
            controls(exe, Path(folder), args.legacy_exe.resolve() if args.legacy_exe else None, args.legacy_settings)
        else:
            check(exe, args.case, Path(folder))


if __name__ == "__main__":
    main()
