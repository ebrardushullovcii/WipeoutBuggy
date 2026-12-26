#!/usr/bin/env python3
"""The robot can change how it plays in the middle of a round.
   python3 harness/test_player_change.py      needs the harness's build

A change with a time ("in wave 12: player: ...") carries that time as "second". The robot took the number for the name of
its second tower, asked the shop for a tower called "0", and the round ended with signal 11. Found on 26 December by a
count whose late-saving players all changed in wave 12."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "rounds.json"
        r = subprocess.run([sys.executable, str(HERE / "harness.py"), "run", str(HERE / "scenarios" / "player-changes-later.txt"), "-n", "1", "--json", str(out)],
                           capture_output=True, text=True, env={**os.environ, "HARNESS_RUNS": str(Path(tmp) / "runs")})
        if r.returncode or not out.exists():
            print(r.stdout[-2000:], r.stderr[-2000:])
            return 1
        by = {v["name"]: v for v in next(iter(json.loads(out.read_text()).values()))}
    wrong = []
    for name, v in by.items():
        if v["broken"] or v["rounds"] != 1:
            wrong.append(f"'{name}' broke off: {', '.join(v['notes']) or 'no note'}")
    built = {} if wrong else {name: sum(v["towers"].values()) for name, v in by.items()}
    if not wrong:
        if not 0 < built["Stays"] <= 3:
            wrong.append(f"the player who may build three towers built {built['Stays']:.0f}, so the scene can't tell anything")
        for name in ("Later", "Later after ten seconds"):
            if built[name] <= 3:
                wrong.append(f"'{name}' built {built[name]:.0f} towers. From wave 2 on it may build 30, so the change never arrived")
    for w in wrong:
        print("FAIL:", w)
    print("Player change: " + ("something is wrong" if wrong else f"three towers at first ({built['Stays']:.0f}), and {built['Later']:.0f} and {built['Later after ten seconds']:.0f} after the change in wave 2"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
