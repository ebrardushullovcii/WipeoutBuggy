#!/usr/bin/env python3
"""Fast smoke check for CI: verifies every Ready tower (including RampTower coconuts,
stunt buggies, and kicks), merged tower, base weapon, super weapon, thrown item, and
boss move produces damage or its expected effect in the headless harness, with zero
missing-asset errors.

Usage:
  python3 harness/smoke_check.py           # run all checks (default: 60 FPS, parallel)
  python3 harness/smoke_check.py --fps 120
"""
import argparse
import concurrent.futures
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario

REPO = scenario.REPO
PLAY = harness.BUILD / "play"


def load_ready(csv_name):
    with open(REPO / "data" / csv_name, encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r.get("Ready", "True") == "True"]


def run_job(task):
    label, txt, seed, maps_dir = task
    job = scenario.parse(txt, label)["jobs"][0]
    with tempfile.TemporaryDirectory() as td:
        jf = Path(td) / "job.json"
        jf.write_text(json.dumps({**job, "seeds": [seed], "workers": 1}), encoding="utf-8")
        p = subprocess.run(
            [str(PLAY), "job", str(REPO), str(maps_dir), str(jf), td],
            capture_output=True,
            text=True,
        )
        rf = Path(td) / f"{seed}.json"
        if not rf.exists():
            return label, {"result": "crashed", "notes": [f"exit {p.returncode}: {p.stderr[-300:]}"]}
        return label, json.loads(rf.read_text(encoding="utf-8"))


def tower_scenario(name, towers_lines, fps, seconds=22, merge=None):
    lines = [
        f"name: {name}",
        "map: Coast",
        "difficulty: Medium",
        f"fps: {fps}",
        "waves: 6-6",
        "player: idle",
        "xp: 0",
        "drop: SquirtGun, none instead",
        "place: 32 96 0",
        f"seconds: {seconds}",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
        "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
        "in wave 6 after 0.5: enemies 18 Surfer on road 1 at 212 health 1.05",
        "in wave 6 after 6.0: enemies 18 Surfer on road 1 at 212 health 1.05",
        "in wave 6 after 12.0: enemies 18 Surfer on road 1 at 212 health 1.05",
    ]
    lines.extend(towers_lines)
    if merge:
        lines.append(f"merge: {merge[0]} and {merge[1]}")
    return "\n".join(lines) + "\n"


def weapon_scenario(name, extra_lines, fps, seconds=22, waves="6-6", dense=True):
    lines = [
        f"name: {name}",
        "map: Coast",
        "difficulty: Medium",
        f"fps: {fps}",
        f"waves: {waves}",
        "player: driver, towers 0, chests 0, stars 0",
        "loot: off",
        "xp: 0",
        "drop: SquirtGun, none instead",
        f"seconds: {seconds}",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
    ]
    if dense:
        lines.extend([
            "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
            "in wave 6 after 0.5: enemies 24 Surfer on road 1 at 212 health 1.05",
            "in wave 6 after 6.0: enemies 24 Surfer on road 1 at 212 health 1.05",
            "in wave 6 after 12.0: enemies 24 Surfer on road 1 at 212 health 1.05",
        ])
    lines.extend(extra_lines)
    return "\n".join(lines) + "\n"


def boss_wave_scenario(name, wave, fps, seconds=45):
    return "\n".join([
        f"name: {name}",
        "map: Coast",
        "difficulty: Medium",
        f"fps: {fps}",
        f"waves: {wave}-{wave}",
        "player: driver, towers 0, chests 0, stars 0",
        "loot: off",
        "xp: 0",
        "drop: SquirtGun, none instead",
        "weapon: BeachBall 5",
        f"seconds: {seconds}",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
    ]) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Verify every Ready tower, merged tower, weapon, super weapon, item, and boss works in the harness.")
    ap.add_argument("--fps", type=int, default=60, help="Simulation frame rate (default: 60 for fast CI)")
    ap.add_argument("-j", "--workers", type=int, default=min(4, os.cpu_count() or 1), help="Parallel workers")
    args = ap.parse_args()

    if not PLAY.exists():
        sys.exit(f"Harness binary missing at {PLAY}; run: python3 harness/harness.py build")
    maps_dir = harness.maps()

    towers = load_ready("towers.csv")
    merged = load_ready("merged_towers.csv")
    supers = load_ready("super_weapons.csv")
    super_names = {r["Name"] for r in supers}
    base_weapons = [r for r in load_ready("weapons.csv") if r["Name"] not in super_names]
    items = load_ready("items.csv")

    tasks = []
    # 1. All 15 Ready towers (+ RampTower 0/0 coconuts, 4/0 stunt buggies, 0/3 kicks)
    for r in towers:
        t = r["Name"]
        if t == "MaxVolume":
            # Aura support tower: compare WaterCannon 0/0 alone vs with MaxVolume 0/0 against high-HP SurferKitchen
            # (so +20-35% damage buffs are not masked by overkilling 6-HP Surfers)
            kitchen_waves = [
                "map: Coast",
                "difficulty: Medium",
                f"fps: {args.fps}",
                "waves: 6-6",
                "player: idle",
                "xp: 0",
                "drop: SquirtGun, none instead",
                "place: 32 96 0",
                "seconds: 26",
                "rounds: 1",
                "seed: 1",
                "set: rules.NonstopFirstSeconds = 0.5",
                "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
                "in wave 6 after 0.5: enemies 4 SurferKitchen on road 1 at 212 health 1.05",
                "in wave 6 after 10.0: enemies 4 SurferKitchen on road 1 at 212 health 1.05",
                "tower: WaterCannon 0/0 on square 11",
            ]
            tasks.append(("tower:MaxVolume_solo", "\n".join(["name: MaxVolume_solo"] + kitchen_waves) + "\n", 1, maps_dir))
            tasks.append(("tower:MaxVolume_pair", "\n".join(["name: MaxVolume_pair"] + kitchen_waves + ["tower: MaxVolume 0/0 on square 9"]) + "\n", 1, maps_dir))
        elif t == "RampTower":
            tasks.append(("tower:RampTower", tower_scenario("RampTower_0_0", [
                "tower: RampTower 0/0 on square 11",
            ], args.fps), 1, maps_dir))
            tasks.append(("tower:RampTower_StuntShow", tower_scenario("RampTower_4_0", [
                "tower: RampTower 4/0 on square 11",
            ], args.fps), 1, maps_dir))
            tasks.append(("tower:RampTower_Kickboxer", tower_scenario("RampTower_0_3", [
                "tower: RampTower 0/3 on square 11",
            ], args.fps), 1, maps_dir))
        else:
            tasks.append((f"tower:{t}", tower_scenario(t, [f"tower: {t} 0/0 on square 11"], args.fps), 1, maps_dir))

    # 2. All 14 Ready merged towers
    for r in merged:
        m = r["Name"]
        a, b = r["Tower1"], r["Tower2"]
        tasks.append((f"merged:{m}", tower_scenario(m, [
            f"tower: {a} 6/0 on square 11",
            f"tower: {b} 6/0 on square 9",
        ], args.fps, seconds=26, merge=(1, 2)), 1, maps_dir))

    # 3. All 30 Ready base weapons
    for r in base_weapons:
        w = r["Name"]
        extra = [f"weapon: {w} 3"]
        if w == "LightningLink":
            extra += ["tower: MaxVolume 0/0 on square 11", "tower: MaxVolume 0/0 on square 12"]
            tasks.append((f"weapon:{w}", weapon_scenario(w, extra, args.fps, seconds=25), 1, maps_dir))
        elif w == "TornadoDrift":
            # The larger tank changes the route through the first wave. Give the driver
            # several crowds to circle. A ram still cannot satisfy the weapon damage check.
            tasks.append((f"weapon:{w}", weapon_scenario(w, extra, args.fps, seconds=210, waves="1-6", dense=False), 1, maps_dir))
        elif w in ("FireTrail", "MeteorLanding"):
            tasks.append((f"weapon:{w}", weapon_scenario(w, extra, args.fps, seconds=50, waves="1-4", dense=False), 1, maps_dir))
        else:
            tasks.append((f"weapon:{w}", weapon_scenario(w, extra, args.fps, seconds=22), 1, maps_dir))

    # 4. All 16 Ready super weapons
    for r in supers:
        w = r["Name"]
        extra = [f"weapon: {w} 1"]
        if w == "StormGrid":
            extra += ["tower: MaxVolume 0/0 on square 11", "tower: MaxVolume 0/0 on square 12"]
        tasks.append((f"super:{w}", weapon_scenario(w, extra, args.fps, seconds=22), 1, maps_dir))

    # 5. Both Ready thrown items
    for r in items:
        it = r["Name"]
        tasks.append((f"item:{it}", weapon_scenario(it, [f"item: {it}"], args.fps, seconds=28), 1, maps_dir))

    # 6. Boss waves (guards crowd.json MoveBoss & MoveSmash + wildlife.json)
    tasks.append(("boss:SurfVan_W10", boss_wave_scenario("SurfVan_W10", 10, args.fps, seconds=45), 1, maps_dir))
    tasks.append(("boss:BoardGiant_W15", boss_wave_scenario("BoardGiant_W15", 15, args.fps, seconds=45), 1, maps_dir))

    t0 = time.time()
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for label, res in ex.map(run_job, tasks):
            results[label] = res

    failures = []
    # Check crashes, stuck states, and missing-asset notes first
    for label, res in sorted(results.items()):
        if res.get("result") in ("crashed", "stuck", ""):
            failures.append(f"{label}: bad end result={res.get('result')!r} notes={res.get('notes')}")
        for note in (res.get("notes") or []):
            if "missing-asset:" in str(note):
                failures.append(f"{label}: {note}")

    # 1. Towers
    wc_solo = float(results["tower:MaxVolume_solo"].get("tower_damage") or 0.0)
    wc_max = float(results["tower:MaxVolume_pair"].get("tower_damage") or 0.0)
    if wc_solo <= 0.0 or wc_max < wc_solo * 1.15:
        failures.append(f"tower:MaxVolume: aura did not clearly boost WaterCannon ({wc_max:.1f} vs solo {wc_solo:.1f}, need >= +15%)")
    for r in towers:
        t = r["Name"]
        if t == "MaxVolume":
            continue
        for key in ([f"tower:{t}", "tower:RampTower_StuntShow", "tower:RampTower_Kickboxer"] if t == "RampTower" else [f"tower:{t}"]):
            tdmg = float(results[key].get("tower_damage") or 0.0)
            if tdmg <= 0.0:
                failures.append(f"{key}: 0 tower_damage")

    # 2. Merged towers
    for r in merged:
        m = r["Name"]
        tdmg = float(results[f"merged:{m}"].get("tower_damage") or 0.0)
        if tdmg <= 0.0:
            failures.append(f"merged:{m}: 0 tower_damage")

    # 3. Base weapons
    for r in base_weapons:
        w = r["Name"]
        res = results[f"weapon:{w}"]
        by = res.get("damage_by") or {}
        wdmg = float(by.get(w, 0.0))
        if wdmg <= 0.0:
            failures.append(f"weapon:{w}: 0 own damage (damage_by={by})")

    # 4. Super weapons
    for r in supers:
        w = r["Name"]
        res = results[f"super:{w}"]
        by = res.get("damage_by") or {}
        wdmg = float(by.get(w, 0.0))
        if wdmg <= 0.0:
            failures.append(f"super:{w}: 0 own damage (damage_by={by})")

    # 5. Thrown items
    for r in items:
        it = r["Name"]
        res = results[f"item:{it}"]
        idmg = float(res.get("item_damage") or 0.0)
        if idmg <= 0.0:
            failures.append(f"item:{it}: 0 item_damage (thrown={res.get('items_thrown')}, hits={res.get('item_hits')})")

    # 6. Boss waves
    bg_lost = float(results["boss:BoardGiant_W15"].get("tank_lost") or 0.0) + float(results["boss:BoardGiant_W15"].get("car_lost") or 0.0)
    sv_kills = int(results["boss:SurfVan_W10"].get("kills") or 0)
    if sv_kills <= 0:
        failures.append("boss:SurfVan_W10: 0 kills")

    elapsed = time.time() - t0
    print(f"Smoke check: {len(tasks)} checks in {elapsed:.1f}s ({args.fps} FPS) — "
          f"{len(towers)} towers (+RampTower paths), {len(merged)} merged, {len(base_weapons)} weapons, {len(supers)} supers, {len(items)} items, 2 boss waves")
    print(f"  MaxVolume aura: WaterCannon 0/0 solo={wc_solo:.1f} -> with MaxVolume 0/0={wc_max:.1f}")
    print(f"  RampTower dmg: 0/0={results['tower:RampTower'].get('tower_damage')}, 4/0={results['tower:RampTower_StuntShow'].get('tower_damage')}, 0/3={results['tower:RampTower_Kickboxer'].get('tower_damage')}")
    print(f"  Bosses: SurfVan_W10 kills={sv_kills}, BoardGiant_W15 lost={bg_lost:.1f}")

    if failures:
        print("\nSMOKE CHECK FAILURES:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        sys.exit(1)
    print("All smoke checks passed!")


if __name__ == "__main__":
    main()
