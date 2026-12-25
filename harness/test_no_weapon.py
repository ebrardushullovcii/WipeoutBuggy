#!/usr/bin/env python3
"""A car whose weapons were all dropped plays like the real game plays such a start file: with its own weapon at level 1.
   python3 harness/test_no_weapon.py      needs the harness's build

On 25 December the real game did 1,901 damage in a scene where the harness had 0, because RoundSave.cpp fills an empty list."""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "rounds.json"
        r = subprocess.run([sys.executable, str(HERE / "harness.py"), "run", str(HERE / "scenarios" / "no-weapon.txt"), "--json", str(out)], capture_output=True, text=True)
        if r.returncode or not out.exists():
            print(r.stdout[-2000:], r.stderr[-2000:])
            return 1
        by = {v["name"]: v for v in next(iter(json.loads(out.read_text()).values()))}
    dropped, trail, own = (by[n] for n in ("Dropped", "Fire trail", "Own at 1"))
    wrong = []
    if own["car_damage"][0] <= 0:
        wrong.append("the car's own weapon at level 1 does no damage in this scene, so the scene can't tell anything")
    if dropped["car_damage"][0] != own["car_damage"][0]:
        wrong.append(f"a car with every weapon dropped did {dropped['car_damage'][0]:,.0f} damage, and with its own weapon at level 1 it did {own['car_damage'][0]:,.0f}. The real game gives such a car its own weapon, so the two must be the same")
    if not any("no weapon" in n for n in dropped["notes"]):
        wrong.append("the round says nothing about the weapon the car got back")
    if trail["car_damage"][0] != 0:
        wrong.append(f"a standing car with Fire Trail did {trail['car_damage'][0]:,.0f} damage. It should do none: that is how a scene asks for no weapon")
    if any("no weapon" in n for n in list(trail["notes"]) + list(own["notes"])):
        wrong.append("a car that carries a weapon got the note about having none")
    for w in wrong:
        print("FAIL:", w)
    print("No weapon: " + ("something is wrong" if wrong else f"a car with none plays with its own at level 1 ({own['car_damage'][0]:,.0f} damage), and Fire Trail does nothing from a standing car"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
