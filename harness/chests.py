"""Drives a new buggy at every chest spot, one map per process, and says which are out of reach or a trap.

    python3 harness/harness.py chests [maps] [--find] [--write]

--find looks for the nearest better place for each spot that fails. --write notes in data/loot-checked.json what was driven, once every spot of a map passes.
sim/check-data.mjs holds data/map_loot_spots.csv against that file, so a spot can't be moved without being driven at again.
What passes is decided in harness/ChestTests.cpp. The limits in the file are written down here a second time, for whoever only has the tables.
"""
import csv, hashlib, io, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

MAPS = ("Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon")


def drive(tool, name, find):
    p = subprocess.run([str(tool.BUILD / "play"), "chests", str(tool.REPO), str(tool.maps()), name, *(["--find"] if find else [])], capture_output=True, text=True)
    at = p.stdout.find("map,spot,")
    return name, list(csv.DictReader(io.StringIO(p.stdout[at:]))) if at >= 0 else [], p.returncode, p.stderr


def main(tool, names, find=False, write=False, workers=2):
    names = names or [m for m in MAPS if (tool.maps() / f"{m}.json").exists()]
    with ThreadPoolExecutor(workers) as pool:
        got = list(pool.map(lambda n: drive(tool, n, find), names))
    bad, file = 0, tool.REPO / "data" / "loot-checked.json"
    notes = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    print(f"{'':16}{'x':>8}{'y':>8}{'z':>7}  above  border  touched it  went on after  with boost")
    for name, rows, code, said in got:
        if not rows:
            print(f"{name}: nothing came back. {said[-400:]}")
            bad += 1
            continue
        for r in rows:
            print(f"{name + ' ' + r['spot']:16}{r['x']:>8}{r['y']:>8}{r['z']:>7}{r['high']:>7}{r['border']:>8}{r['reached']:>6} of {r['starts']:<4}{r['stayed']:>6} of {r['reached']:<6}{r['fast_stayed']:>6} of {r['fast']:<4}{r['problem']}")
        fails = [r for r in rows if r["problem"].strip()]
        bad += len(fails)
        if write and not fails and code == 0:
            grid = tool.REPO / "data" / f"ground-{name.lower()}.bin.gz"
            keep = [r for r in rows if r["spot"].isdigit()]
            notes[name] = {"grid": hashlib.sha256(grid.read_bytes()).hexdigest(),
                           "spots": [{"x": float(r["x"]), "y": float(r["y"]), "z": float(r["z"]), "border": float(r["border"]), "starts": int(r["starts"]), "reached": int(r["reached"]), "stayed": int(r["stayed"])} for r in keep]}
    if write:
        file.write_text(json.dumps(notes, indent=1) + "\n", encoding="utf-8")
    print(f"{bad} fail" if bad else "Every chest can be fetched, and the car can drive on")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit("Run it with python3 harness/harness.py chests")
