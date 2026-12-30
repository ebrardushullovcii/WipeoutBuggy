"""One interactive check on the Windows package, in a disposable profile.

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
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run this check on Windows.")
    exe = args.exe.resolve()
    if not exe.is_file():
        parser.error("No packaged game here. Pass --exe with the path to the unpacked WipeoutBuggy.exe.")
    with tempfile.TemporaryDirectory(prefix="Buggy PC ") as folder:
        check(exe, args.case, Path(folder))


if __name__ == "__main__":
    main()
