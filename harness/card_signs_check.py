#!/usr/bin/env python3
"""Checks the small signs on a chest's cards against the game, so none of them says something that isn't true.

1. What you do for it: a parked car lets the weapons that "work by themselves" fire, and the others stay silent until somebody drives.
   Lightning link does nothing without towers.
2. Flyers: a weapon with "Misses flyers" does nothing to surfers that stay up in the air, and the others hurt them. The effects that say they
   hit flyers do so themselves, and no other effect hurts anybody by itself.
3. Strong now: at level 1 and alone on the car, a weapon with this sign lasts at least as long as the personal wave every round starts with,
   and one that "grows" doesn't last longer than it. Half a wave either way is luck.

Usage:
  python3 harness/card_signs_check.py                 # 1 and 2, a minute or two
  python3 harness/card_signs_check.py --strength      # 3 too, some minutes more
  python3 harness/card_signs_check.py --strength -n 16   # with more rounds for each weapon
"""
import argparse
import concurrent.futures
import csv
import os
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flyer_check
import harness
import smoke_check

REPO = smoke_check.REPO
LUCK = 0.5


def table(name):
    with open(REPO / "data" / f"{name}.csv", encoding="utf-8-sig", newline="") as f:
        return {r["Name"]: r for r in csv.DictReader(f)}


def scene(name, lines, seconds=20, player="idle", fps=60):
    return "\n".join([f"name: {name}", "map: Coast", "difficulty: Medium", f"fps: {fps}", "waves: 6-6", f"player: {player}", "loot: off", "xp: 0", "drop: PersonalWave, none instead",
                      f"seconds: {seconds}", "rounds: 1", "seed: 1", "set: rules.NonstopFirstSeconds = 0.5", *lines]) + "\n"


# Surfers all around a car that stands on the beach road and never moves.
PARKED = ["place: 32 96 0", "health: 100", "set: rules.TankHealth = 100000", "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
          *(f"in wave 6 after {t}: enemies 24 Surfer near 32 96 health 4" for t in (0.5, 5, 10))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--strength", action="store_true", help="also how long each weapon lasts at level 1")
    ap.add_argument("-n", "--rounds", type=int, default=8, help="rounds for each weapon with --strength")
    ap.add_argument("-j", "--workers", type=int, default=min(4, os.cpu_count() or 1))
    args = ap.parse_args()
    if not smoke_check.PLAY.exists():
        sys.exit(f"Harness binary missing at {smoke_check.PLAY}; run: python3 harness/harness.py build")
    maps_dir = harness.maps()
    signs, effects = table("card_signs"), table("effects")
    weapons = {n: r for n, r in table("weapons").items() if r["Kind"] == "Weapon" and r["Ready"] == "True"}
    wrong = [f"card_signs.csv: {n} is neither a weapon that can be offered nor an effect" for n in signs if n not in weapons and n not in effects]
    wrong += [f"{n} has no row in card_signs.csv" for n in weapons if n not in signs]
    for n, r in signs.items():
        if r["AtFirst"] not in (("Strong", "Grows") if n in weapons else ("None",)):
            wrong.append(f"card_signs.csv: {n} says {r['AtFirst']!r} for AtFirst. A weapon is Strong or Grows, and an effect's sign comes from its own numbers")
        if r["Does"] not in ("None", "Drive", "Boost", "Drift", "Jump", "Ram", "Fast", "Tricks", "Towers") or r["Flyers"] not in ("None", "Hits"):
            wrong.append(f"card_signs.csv: {n} has a word that means nothing")
    if wrong:
        sys.exit("\n".join(wrong))

    tasks = []
    for w in weapons:
        tasks.append((f"parked {w}", scene(w, PARKED + [f"weapon: {w} 1"]), 1, maps_dir))
        tasks.append((f"flyers {w}", flyer_check.weapon_job(w, 60), 1, maps_dir))
    for e in effects:
        extra = [f"effect: {e} 3"]
        tasks.append((f"effect {e}", flyer_check.weapon_job("PersonalWave", 60) + "\n".join(extra) + "\n", 1, maps_dir))
    if args.strength:
        for w in weapons:
            for seed in range(1, args.rounds + 1):
                tasks.append((f"alone {w} {seed}", "\n".join([f"name: {w}", "map: Coast", "difficulty: Medium", "waves: all", "car: Buggy", "driver: NanaNitro", "garage: 1", "fps: 120", "loot: off",
                                                             "player: driver, towers 0, chests 0, stars 0", "drop: PersonalWave, none instead", "rounds: 1", f"weapon: {w} 1"]) + "\n", seed, maps_dir))
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        got = dict(pool.map(smoke_check.run_job, tasks))

    broken = [k for k, r in got.items() if r.get("result") in ("crashed", "couldn't start", None)]
    wrong += [f"{k}: the round broke off. {got[k].get('notes')}" for k in broken]
    by = lambda key, what: got[key].get("damage_by", {}).get(what, 0)
    for w, r in weapons.items():
        alone, itself = by(f"parked {w}", w), r["Trigger"] == "Always" and signs[w]["Does"] == "None"
        if itself != (alone > 0):
            wrong.append(f"{w}: the sign says it {'works by itself' if itself else 'needs something'}, and on a parked car it did {alone:.0f} damage")
    for e in effects:
        hits, own = signs.get(e, {}).get("Flyers") == "Hits", by(f"effect {e}", e)
        if hits != (own > 0):
            wrong.append(f"{e}: the sign {'says it hits flyers' if hits else 'says nothing about flyers'}, and it did {own:.0f} damage to them by itself")
    print(f"Card signs: {len(weapons)} weapons on a parked car, and {len(effects)} effects against kite surfers")
    if args.strength:
        waves = {w: statistics.mean(30 if got[k]["result"] == "won" else got[k].get("wave", 0) for k in (f"alone {w} {s}" for s in range(1, args.rounds + 1)) if k not in broken) for w in weapons}
        first = waves["PersonalWave"]
        for w, n in sorted(waves.items(), key=lambda x: -x[1]):
            print(f"  {w:20} {signs[w]['AtFirst']:7} wave {n:.2f}")
            if signs[w]["AtFirst"] == "Strong" and n < first - LUCK or signs[w]["AtFirst"] == "Grows" and n > first + LUCK:
                wrong.append(f"{w}: the sign says {signs[w]['AtFirst']}, and at level 1 it lasted to wave {n:.2f}. The personal wave lasted to {first:.2f}")
    if wrong:
        print(f"\n{len(wrong)} not as the signs say:")
        for w in wrong:
            print("  - " + w)
        sys.exit(1)
    print("\nAll as the signs say.")


if __name__ == "__main__":
    main()
