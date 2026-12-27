"""Measure chest sources, car growth, boost use and two races on the same seeds.
Build first, then run python3 harness/loot_drive.py Coast SaltRush PipeDream.
"""
import sys
import tempfile
from pathlib import Path
from statistics import mean

import harness
import race
import scenario
from worker_limits import default_workers


def measure(name, original=False):
    defence = name == "Coast"
    setup = ("map: Coast\ndifficulty: Easy\nwaves: all\nplayer: expert\ngarage: 2\nfps: 30"
             if defence else f"race: {name}\nplayer: good")
    if original:
        setup += "\nset: cars.Buggy.BoostSeconds = 1.3"
    n = 12 if defence else 32
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"loot-drive-{name}.txt"
        path.write_text(setup + "\n", encoding="utf8")
        spec = scenario.read(path)
        if not defence:
            spec["jobs"][0]["switches"] += " -RaceGarage=Buggy:new"
        harness.play(path, spec, n, 101, default_workers())
        [(job, rows)] = harness.load(path, spec, n, 101)
    if len(rows) != n:
        raise RuntimeError(f"{name}: only {len(rows)} of {n} results")
    if not defence:
        result = race.look(job, rows)
        if len(result["places"]) != n:
            raise RuntimeError(f"{name}: missing races, first result {rows[0]}")
        print(f"{name} {'old' if original else 'new'}: {result['time'][0]:.2f}s, {result['won']}/{n} wins")
        return

    def total(key):
        return sum(r[key] for r in rows)

    print(f"{name} {n} rounds: {total('chests_seen') / n:.2f} seen, {total('chests') / n:.2f} opened, "
          f"{total('map_drops') / n:.2f} random, {total('enemy_drops') / n:.2f} from enemies "
          f"({total('enemy_drops') / total('chests_seen'):.1%}), "
          f"{total('marked_drops') / n:.2f} marked, boosting {total('boost_seconds') / total('fight_seconds'):.2%} of fighting time")
    for wave in (10, 20, 30):
        reached = [r for r in rows if str(wave) in r["weapon_levels"]]
        if reached:
            counts = [next(s for s in r["stood"] if s[0] == wave) for r in reached]
            print(f"Wave {wave} ({len(reached)}): {mean(r['weapon_levels'][str(wave)] for r in reached):.2f} "
                  f"weapon levels, {mean(s[5] for s in counts):.2f} evolved, {mean(s[6] for s in counts):.2f} merged")


if __name__ == "__main__":
    for track in sys.argv[1:] or ["Coast"]:
        if track != "Coast":
            measure(track, original=True)
        measure(track)
