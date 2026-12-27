#!/usr/bin/env python3
"""Checks data/tower_flyers.csv against the game: every Ready tower, without upgrades and on every tier of both
paths, stands alone against kite surfers. A tower the table calls a hitter has to hurt them, and one it says can't
must not. Every car weapon gets the same test, because the tip before the first flyers says the car's weapons reach them.

Usage:
  python3 harness/flyer_check.py            # everything, a few minutes
  python3 harness/flyer_check.py Whirlpool  # only these towers (and no weapons)
"""
import argparse
import concurrent.futures
import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import smoke_check

REPO = smoke_check.REPO
KITES = [
    "set: rules.NonstopFirstSeconds = 0.5",
    "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
    "in wave 6 after 0.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05",
    "in wave 6 after 6.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05",
    "in wave 6 after 12.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05",
    "in wave 6 after 18.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05",
]


def tower_job(tower, a, b, fps):
    # Kills count for towers that wipe out a flyer without a damage event.
    # Keep the parked buggy from getting those kills with its own automatic jet.
    return "\n".join([f"name: {tower} {a}/{b}", "map: Coast", "difficulty: Medium", f"fps: {fps}", "waves: 6-6", "player: idle", "seconds: 30", "loot: off", "drop: SquirtGun, none instead",
                      "rounds: 1", "seed: 1", *KITES, f"tower: {tower} {a}/{b} on square 11"]) + "\n"


def weapon_job(weapon, fps):
    lines = [f"name: {weapon}", "map: Coast", "difficulty: Medium", f"fps: {fps}", "waves: 6-6", "player: car", "loot: off", "seconds: 42", "rounds: 1", "seed: 1", *KITES,
             "in wave 6 after 24.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05", "in wave 6 after 30.5: enemies 18 KiteSurfer on road 1 at 212 health 1.05"]
    lines.extend(["drop: SquirtGun", f"weapon: {weapon} 1"])
    return "\n".join(lines) + "\n"


def says(row, paths, a, b):
    """What the table promises for a tower with these tiers."""
    kind = row["HitsFlyers"]
    if kind == "Always":
        return True
    if kind == "Path":
        tier = a if paths.index(row["Path"]) == 0 else b
        return tier >= int(row["FromTier"])
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("towers", nargs="*", help="only these towers")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("-j", "--workers", type=int, default=min(4, os.cpu_count() or 1))
    args = ap.parse_args()
    if not smoke_check.PLAY.exists():
        sys.exit(f"Harness binary missing at {smoke_check.PLAY}; run: python3 harness/harness.py build")
    maps_dir = harness.maps()
    towers = {r["Name"]: r for r in smoke_check.load_ready("towers.csv")}
    with open(REPO / "data" / "tower_flyers.csv", encoding="utf-8-sig") as f:
        facts = {r["Name"]: r for r in csv.DictReader(f)}
    wrong = []
    for name in towers:
        if name not in facts:
            wrong.append(f"{name} has no row in data/tower_flyers.csv")
    for name, row in facts.items():
        if name not in towers:
            wrong.append(f"tower_flyers.csv: {name} is no Ready tower")
        elif row["HitsFlyers"] not in ("Always", "Never", "Path"):
            wrong.append(f"tower_flyers.csv: {name} says {row['HitsFlyers']!r}, and only Always, Never and Path mean something")
        elif row["HitsFlyers"] == "Path" and (row["Path"] not in (towers[name]["PathA"], towers[name]["PathB"]) or not row["FromTier"].isdigit() or not 1 <= int(row["FromTier"]) <= 6):
            wrong.append(f"tower_flyers.csv: {name} needs one of its two paths and a tier from 1 to 6")
    if wrong:
        sys.exit("\n".join(wrong))

    tasks, expect = [], {}
    for name in (args.towers or towers):
        paths = [towers[name]["PathA"], towers[name]["PathB"]]
        for a, b in [(0, 0)] + [(k, 0) for k in range(1, 7)] + [(0, k) for k in range(1, 7)]:
            label = f"{name} {a}/{b}"
            expect[label] = says(facts[name], paths, a, b)
            tasks.append((label, tower_job(name, a, b, args.fps), 1, maps_dir))
    weapons = [] if args.towers else [r["Name"] for r in smoke_check.load_ready("weapons.csv") if r.get("Kind") == "Weapon"]
    tasks += [(f"weapon {w}", weapon_job(w, args.fps), 1, maps_dir) for w in weapons]

    def run(batch):
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
            return dict(pool.map(smoke_check.run_job, batch))

    got = run(tasks)
    # A weapon that didn't get to them in one round gets a second try with other dice. The driver doesn't always meet them.
    again = [(f"weapon {w}", weapon_job(w, args.fps), 2, maps_dir) for w in weapons if not got[f"weapon {w}"].get("damage_by", {}).get(w)]
    second = run(again) if again else {}

    for label, hits in expect.items():
        r = got[label]
        if r.get("result") == "crashed":
            wrong.append(f"{label}: the round broke off. {r.get('notes')}")
            continue
        tower = label.split()[0]
        did = r.get("tower_damage_by", {}).get(tower, 0) > 0 or r.get("kills", 0) > 0
        if did != hits:
            wrong.append(f"{label}: the table says it {'hits' if hits else 'never hits'} flyers, and in the round it did {r.get('tower_damage', 0):.0f} damage to them and beat {r.get('kills', 0)}")
    for w in weapons:
        if not got[f"weapon {w}"].get("damage_by", {}).get(w) and not second.get(f"weapon {w}", {}).get("damage_by", {}).get(w):
            wrong.append(f"weapon {w}: didn't hurt a flyer in two rounds, so \"Your car's weapons do\" isn't true for it")

    print(f"Flyer check: {len(expect)} tower states and {len(weapons)} weapons against kite surfers")
    for name in (args.towers or towers):
        row = facts[name]
        print(f"  {name:15} {row['HitsFlyers']:7} {(row['Path'] + ' from tier ' + row['FromTier']) if row['HitsFlyers'] == 'Path' else ''}")
    if wrong:
        print(f"\n{len(wrong)} not as the table says:")
        for w in wrong:
            print("  - " + w)
        sys.exit(1)
    print("\nAll as data/tower_flyers.csv says.")


if __name__ == "__main__":
    main()
