#!/usr/bin/env python3
"""Benchmark every Ready tower alone, at every level and on every upgrade path,
against every enemy type and against real waves.

One command runs the whole suite at 120 FPS (default) and prints ranked tables:
  python3 harness/every_tower_alone.py

Options:
  --suite real,stages,core,rest   Run a subset (default: all four)
  --all-pairs                     Run every build x every enemy (225 x 31 = 6,975 duels)
  --fps 120                       Simulation frame rate (default: 120)
  --seed 1                        Round seed (default: 1)
  -j 4                            Parallel worker processes (default: all CPUs in CI, half up to four locally)
  --json FILE                     Write structured JSON results to FILE
  --report                        Summarize cached results without running new rounds
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

from worker_limits import default_workers

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario

REPO = scenario.REPO
BUILD = harness.BUILD
RUNS = harness.RUNS / "every-tower-alone"

# 8 core enemy archetypes tested against EVERY level and path (0/0, 1/0..6/0, 0/1..0/6, plus 6/2 & 2/6 on key matchups).
CORE_ENEMIES = (
    "Surfer",
    "SurferNoodles",
    "SurferKitchen",
    "RubberSurfer",
    "KiteSurfer",
    "TowerBreaker",
    "CrowdCarrier",
    "SurfVan",
)

# Cross-path (6/2, 2/6) enemy duels included in the core matrix so cross-path value is measured too.
CROSSPATH_ENEMIES = ("SurferNoodles", "SurferKitchen", "RubberSurfer", "SurfVan")

# Staggered spawn schedules (count_per_pack, pack_count) tuned so low-tier towers fight continuously
# and high-tier towers have enough total HP across a 42 s duel (active 41.5 s) without starving early.
ENEMY_PACKS = {
    "Surfer":        (35, 6),
    "SmallSurfer":   (30, 6),
    "SurferNoodles": (16, 6),
    "SurferKitchen": (6, 4),
    "TowerBreaker":  (5, 4),
    "CarHunter":     (8, 6),
    "KiteSurfer":    (18, 6),
    "CrowdCarrier":  (5, 4),
    "RubberSurfer":  (16, 6),
    "SurferLeader":  (5, 4),
    "ChainSurfer":   (16, 6),
    "Beachcomber":   (14, 6),
    "MelonDad":      (12, 6),
    "WorriedMum":    (10, 6),
    "Sneak":         (16, 6),
    "Hitchhiker":    (16, 6),
    "Builder":       (10, 6),
    "BalloonSeller": (16, 6),
    "Lullaby":       (8, 4),
    "Twins":         (16, 6),
    "TireRoller":    (12, 6),
}
BOSS_PACKS = (1, 4)

# Real-wave mid/late single-wave checkpoints on Coast Medium (unmodified waves).
STAGE_WAVES = (
    ("W16_MidBoss", 16, 75),
    ("W23_LateArmor", 23, 75),
)


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        return "unknown"


def load_tables():
    """Read Ready towers, upgrade prices, and enemy metadata directly from data/*.csv."""
    with open(REPO / "data/towers.csv", encoding="utf-8-sig") as f:
        towers_raw = [r for r in csv.DictReader(f) if r.get("Ready") == "True"]
    with open(REPO / "data/tower_upgrades.csv", encoding="utf-8-sig") as f:
        ups_raw = list(csv.DictReader(f))
    with open(REPO / "data/enemies.csv", encoding="utf-8-sig") as f:
        enemies_raw = list(csv.DictReader(f))
    with open(REPO / "data/difficulties.csv", encoding="utf-8-sig") as f:
        diffs = {r["Name"]: r for r in csv.DictReader(f)}

    up_cost = {(r["Tower"], r["Path"], int(r["Tier"])): int(float(r["XpCost"])) for r in ups_raw}
    towers = {}
    for r in towers_raw:
        name = r["Name"]
        towers[name] = {
            "name": name,
            "display": r["DisplayName"],
            "build_xp": int(float(r["BuildXp"])),
            "health": float(r["Health"]),
            "path_a": r["PathA"],
            "path_b": r["PathB"],
        }

    def price(kind, a, b):
        t = towers[kind]
        return (
            t["build_xp"]
            + sum(up_cost.get((kind, t["path_a"], i), 0) for i in range(1, a + 1))
            + sum(up_cost.get((kind, t["path_b"], i), 0) for i in range(1, b + 1))
        )

    enemies = {}
    for r in enemies_raw:
        enemies[r["Name"]] = {
            "name": r["Name"],
            "kind": r["Kind"],
            "health": float(r["Health"]),
            "speed": float(r["Speed"]),
            "flies": r["Flies"] == "True",
            "boss": r["Kind"] == "Boss",
            "health_grows": r["HealthGrows"] == "True",
        }
    return towers, price, enemies, diffs


def all_builds():
    """Every level and upgrade path: 0/0, Path A 1/0..6/0, Path B 0/1..0/6, and finished cross-paths 6/2 & 2/6."""
    return (
        [(0, 0)]
        + [(i, 0) for i in range(1, 7)]
        + [(0, i) for i in range(1, 7)]
        + [(6, 2), (2, 6)]
    )


def pure_builds():
    return [(0, 0)] + [(i, 0) for i in range(1, 7)] + [(0, i) for i in range(1, 7)]


def checkpoint_builds():
    return [(0, 0), (3, 0), (6, 0), (0, 3), (0, 6)]


def data_fingerprint():
    h = hashlib.sha256()
    for f in sorted((REPO / "data").glob("*.csv")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    play_bin = BUILD / "play"
    if play_bin.exists():
        h.update(play_bin.read_bytes())
    return h.hexdigest()[:12]


def make_real_wave_job(kind, a, b, fps, difficulty):
    """One tower alone on Coast square 12 against unmodified real waves 1..30."""
    text = f"""
name: real_{kind}_{a}_{b}
map: Coast
difficulty: {difficulty}
fps: {fps}
waves: all
player: idle
xp: 0
drop: PersonalWave, none instead
place: 32 96 0
rounds: 1
seed: 1
tower: {kind} {a}/{b} on square 12
"""
    return scenario.parse(text, f"real_{kind}_{a}_{b}")["jobs"][0]


def make_stage_wave_job(stage_name, wave_num, seconds, kind, a, b, fps, difficulty):
    """One tower alone on Coast square 12 dropped into a real mid/late wave."""
    text = f"""
name: stage_{stage_name}_{kind}_{a}_{b}
map: Coast
difficulty: {difficulty}
fps: {fps}
waves: {wave_num}-{wave_num}
player: idle
xp: 0
drop: PersonalWave, none instead
place: 32 96 0
seconds: {seconds}
rounds: 1
seed: 1
set: rules.NonstopFirstSeconds = 0.5
tower: {kind} {a}/{b} on square 12
"""
    return scenario.parse(text, f"stage_{stage_name}_{kind}_{a}_{b}")["jobs"][0]


def make_enemy_duel_job(kind, a, b, enemy, enemy_info, diffs, fps, difficulty):
    """One tower alone on Coast square 11 vs staggered packs of one enemy type over 42 s (active 41.5 s)."""
    cnt, packs = BOSS_PACKS if enemy_info["boss"] else ENEMY_PACKS.get(enemy, (12, 6))
    d = diffs[difficulty]
    hscale = float(d["BossHealth"]) if enemy_info["boss"] else float(d["EnemyHealth"])
    lines = [
        f"name: duel_{enemy}_{kind}_{a}_{b}",
        "map: Coast",
        f"difficulty: {difficulty}",
        f"fps: {fps}",
        "waves: 6-6",
        "player: idle",
        "xp: 0",
        "drop: PersonalWave, none instead",
        "place: 32 96 0",
        "seconds: 42",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
        "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
        f"tower: {kind} {a}/{b} on square 11",
    ]
    step = 36.0 / packs
    for i in range(packs):
        t = round(0.5 + i * step, 2)
        lines.append(f"in wave 6 after {t}: enemies {cnt} {enemy} on road 1 at 212 health {hscale}")
    return scenario.parse("\n".join(lines), f"duel_{enemy}_{kind}_{a}_{b}")["jobs"][0]


def cache_path(cache_dir, fp, key, job, seed):
    h = hashlib.sha256((fp + "\n" + json.dumps(job, sort_keys=True) + f"\n{seed}").encode()).hexdigest()[:14]
    safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in key)[:64]
    return cache_dir / f"{safe}-{h}.json"


def run_single(task):
    key, meta, job, seed, out_file, maps_dir = task
    if out_file.exists():
        return key, meta, json.loads(out_file.read_text(encoding="utf-8")), True
    work = out_file.parent / ("tmp_" + out_file.stem)
    work.mkdir(parents=True, exist_ok=True)
    jf = work / "job.json"
    jf.write_text(json.dumps({**job, "seeds": [seed], "workers": 1}), encoding="utf-8")
    p = subprocess.run(
        [str(BUILD / "play"), "job", str(REPO), str(maps_dir), str(jf), str(work)],
        capture_output=True,
        text=True,
    )
    res_file = work / f"{seed}.json"
    if not res_file.exists():
        res = {"result": "crashed", "notes": [f"play exited {p.returncode}: {p.stderr[-200:]}"], "seed": seed}
    else:
        res = json.loads(res_file.read_text(encoding="utf-8"))
    out_file.write_text(json.dumps(res), encoding="utf-8")
    for f in work.iterdir():
        try:
            f.unlink()
        except OSError:
            pass
    try:
        work.rmdir()
    except OSError:
        pass
    return key, meta, res, False


def extract_metrics(meta, res, price_xp):
    sec = float(res.get("seconds") or 0.0)
    # Real waves have 20 s pre-wave build countdown (NonstopFirstSeconds = 20); duels/stages use 0.5 s.
    pre = 20.0 if meta["suite"] == "real" else 0.5
    active_sec = max(sec - pre, 0.1)
    tdmg = float(res.get("tower_damage") or 0.0)
    cdmg = float(res.get("car_damage") or 0.0)
    kills = int(res.get("kills") or 0)
    wave = int(res.get("wave") or 0)
    result = res.get("result", "")
    waves_cleared = wave if result == "won" else max(wave - 1, 0)
    dps = tdmg / active_sec if sec > pre else 0.0
    leaks = sum(sum((w.get("reached_tank") or {}).values()) for w in (res.get("waves") or []))
    return {
        **meta,
        "price_xp": price_xp,
        "result": result,
        "wave": wave,
        "waves_cleared": waves_cleared,
        "seconds": round(sec, 2),
        "active_seconds": round(active_sec, 2),
        "tower_damage": round(tdmg, 2),
        "car_damage": round(cdmg, 2),
        "dps": round(dps, 2),
        "kills": kills,
        "leaks": int(leaks),
        "knocked_out": int(res.get("knocked_out") or 0),
        "tank_left": round(float(res.get("tank") or 0.0), 1),
        "car_left": round(float(res.get("car") or 0.0), 1),
        "dmg_per_xp": round(tdmg / max(price_xp, 1), 3),
        "kills_per_xp": round(kills / max(price_xp, 1), 4),
        "dps_per_100xp": round(dps / max(price_xp, 1) * 100.0, 2),
        "waves_per_100xp": round(waves_cleared / max(price_xp, 1) * 100.0, 3),
        "notes": res.get("notes") or [],
    }


def print_summary(rows, meta_info, enemies=None):
    print(f"\nEvery Tower Alone — commit {meta_info['commit']} | {meta_info['fps']} FPS | {meta_info['map']} {meta_info['difficulty']} | seed {meta_info['seed']}")
    print("=" * 96)

    real = [r for r in rows if r["suite"] == "real"]
    if real:
        print("\n## Real Waves (Coast Medium, Waves 1-30) — Top 20 by Waves Cleared, then Damage")
        print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'Wave':>4s} {'Sec':>6s} {'Kills':>5s} {'Damage':>9s} {'DPS':>7s} {'Dmg/XP':>7s} {'DPS/100':>7s} {'KO':>2s} {'End'}")
        for r in sorted(real, key=lambda x: (-x["waves_cleared"], -x["tower_damage"]))[:20]:
            print(f"{r['tower']:15s} {r['tier']:4s} {r['price_xp']:5d} {r['wave']:4d} {r['seconds']:6.1f} {r['kills']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['dmg_per_xp']:7.2f} {r['dps_per_100xp']:7.2f} {r['knocked_out']:2d} {r['result']}")

        print("\n## Real Waves — Top 20 by Value (Damage per XP)")
        print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'Wave':>4s} {'Kills':>5s} {'Damage':>9s} {'DPS':>7s} {'Dmg/XP':>7s} {'DPS/100':>7s} {'W/100XP':>7s}")
        for r in sorted(real, key=lambda x: (-x["dmg_per_xp"], -x["tower_damage"]))[:20]:
            print(f"{r['tower']:15s} {r['tier']:4s} {r['price_xp']:5d} {r['wave']:4d} {r['kills']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['dmg_per_xp']:7.2f} {r['dps_per_100xp']:7.2f} {r['waves_per_100xp']:7.2f}")

        print("\n## Real Waves — Bottom 20 (Lowest Damage / Zero Impact)")
        print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'Wave':>4s} {'Kills':>5s} {'Damage':>9s} {'DPS':>7s} {'Dmg/XP':>7s} {'KO':>2s} {'End'}")
        for r in sorted(real, key=lambda x: (x["tower_damage"], -x["price_xp"]))[:20]:
            print(f"{r['tower']:15s} {r['tier']:4s} {r['price_xp']:5d} {r['wave']:4d} {r['kills']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['dmg_per_xp']:7.2f} {r['knocked_out']:2d} {r['result']}")

    stages = [r for r in rows if r["suite"] == "stages"]
    if stages:
        for stage_name, _, _ in STAGE_WAVES:
            sub = [r for r in stages if r.get("stage") == stage_name]
            if not sub:
                continue
            print(f"\n## Stage Checkpoint: {stage_name} — Top 10 by Damage")
            print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'Kills':>5s} {'Damage':>9s} {'DPS':>7s} {'Dmg/XP':>7s} {'KO':>2s} {'End'}")
            for r in sorted(sub, key=lambda x: -x["tower_damage"])[:10]:
                print(f"{r['tower']:15s} {r['tier']:4s} {r['price_xp']:5d} {r['kills']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['dmg_per_xp']:7.2f} {r['knocked_out']:2d} {r['result']}")

    duels = [r for r in rows if r["suite"] in ("core", "rest")]
    if duels:
        by_build = defaultdict(list)
        by_all = defaultdict(list)
        for r in duels:
            by_all[(r["tower"], r["tier"], r["price_xp"])].append(r)
            if r["enemy"] in CORE_ENEMIES:
                by_build[(r["tower"], r["tier"], r["price_xp"])].append(r)
        print("\n## Core 8 Enemies Average DPS — Top 20 Builds")
        print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'AvgDPS':>8s} {'AvgKills':>8s} {'DPS/100':>8s} {'K/100XP':>8s} {'Enemies':>7s}")
        agg = []
        for (t, tier, xp), lst in by_build.items():
            if len(lst) < len(CORE_ENEMIES):
                continue
            avg_dps = sum(x["dps"] for x in lst) / len(lst)
            avg_kills = sum(x["kills"] for x in lst) / len(lst)
            agg.append((t, tier, xp, avg_dps, avg_kills, avg_dps / xp * 100.0, avg_kills / xp * 100.0, len(lst)))
        for row in sorted(agg, key=lambda x: -x[3])[:20]:
            print(f"{row[0]:15s} {row[1]:4s} {row[2]:5d} {row[3]:8.1f} {row[4]:8.1f} {row[5]:8.2f} {row[6]:8.2f} {row[7]:7d}")

        print("\n## Core 8 Enemies Value (Avg DPS / 100 XP) — Top 20 Builds")
        for row in sorted(agg, key=lambda x: -x[5])[:20]:
            print(f"{row[0]:15s} {row[1]:4s} {row[2]:5d} {row[3]:8.1f} {row[4]:8.1f} {row[5]:8.2f} {row[6]:8.2f} {row[7]:7d}")

        all31 = []
        for (t, tier, xp), lst in by_all.items():
            if len(lst) < 31:
                continue
            reg = [x for x in lst if not (enemies and enemies.get(x["enemy"], {}).get("boss"))]
            boss = [x for x in lst if enemies and enemies.get(x["enemy"], {}).get("boss")]
            all_dps = sum(x["dps"] for x in lst) / len(lst)
            reg_dps = sum(x["dps"] for x in reg) / len(reg) if reg else 0.0
            boss_dps = sum(x["dps"] for x in boss) / len(boss) if boss else 0.0
            zero_cnt = sum(1 for x in lst if x["tower_damage"] == 0)
            ko_cnt = sum(1 for x in lst if x["knocked_out"] > 0)
            all31.append((t, tier, xp, all_dps, reg_dps, boss_dps, all_dps / xp * 100.0, zero_cnt, ko_cnt))
        if all31:
            print("\n## All 31 Enemies (Checkpoint Builds) — Top 20 by Average DPS")
            print(f"{'Tower':15s} {'Tier':4s} {'XP':>5s} {'All31':>7s} {'Reg21':>7s} {'Boss10':>7s} {'DPS/100':>8s} {'Zero':>4s} {'KO':>3s}")
            for row in sorted(all31, key=lambda x: -x[3])[:20]:
                print(f"{row[0]:15s} {row[1]:4s} {row[2]:5d} {row[3]:7.1f} {row[4]:7.1f} {row[5]:7.1f} {row[6]:8.2f} {row[7]:4d} {row[8]:3d}")

            print("\n## All 31 Enemies — Bottom 15 T6 Builds by Value (DPS / 100 XP)")
            t6 = [x for x in all31 if x[1] in ("6/0", "0/6")]
            for row in sorted(t6, key=lambda x: x[6])[:15]:
                print(f"{row[0]:15s} {row[1]:4s} {row[2]:5d} {row[3]:7.1f} {row[4]:7.1f} {row[5]:7.1f} {row[6]:8.2f} {row[7]:4d} {row[8]:3d}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--suite", default="real,stages,core,rest", help="Comma-separated: real,stages,core,rest")
    p.add_argument("--all-pairs", action="store_true", help="Run all 225 builds against all 31 enemies (6,975 duels)")
    p.add_argument("--fps", type=int, default=120, help="Frame rate (default: 120)")
    p.add_argument("--difficulty", default="Medium", choices=("Easy", "Medium", "Hard"))
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("-j", "--workers", type=int, default=default_workers())
    p.add_argument("--json", type=Path, default=RUNS / "results.json")
    p.add_argument("--report", action="store_true", help="Only print summary from existing --json file")
    o = p.parse_args()

    if o.report:
        if not o.json.exists():
            sys.exit(f"No results file at {o.json}")
        data = json.loads(o.json.read_text(encoding="utf-8"))
        print_summary(data["rows"], data["meta"], data.get("enemies"))
        return

    if not (BUILD / "play").exists():
        harness.build(quiet=False)
    maps_dir = harness.maps()

    towers, price_fn, enemies, diffs = load_tables()
    tower_names = list(towers.keys())
    all_enemy_names = list(enemies.keys())
    rest_enemies = [e for e in all_enemy_names if e not in CORE_ENEMIES]

    suites = {s.strip() for s in o.suite.split(",") if s.strip()}
    if "all" in suites:
        suites = {"real", "stages", "core", "rest"}

    fp = data_fingerprint()
    cache_dir = RUNS / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    for stale in cache_dir.glob("tmp_*"):
        if stale.is_dir():
            for f in stale.iterdir():
                try:
                    f.unlink()
                except OSError:
                    pass
            try:
                stale.rmdir()
            except OSError:
                pass

    tasks = []
    if "real" in suites:
        for t in tower_names:
            for a, b in all_builds():
                job = make_real_wave_job(t, a, b, o.fps, o.difficulty)
                key = f"real__{t}__{a}_{b}"
                meta = {"suite": "real", "tower": t, "a": a, "b": b, "tier": f"{a}/{b}", "enemy": "RealWaves"}
                tasks.append((key, meta, job, o.seed, cache_path(cache_dir, fp, key, job, o.seed), maps_dir))

    if "stages" in suites:
        for stage_name, wnum, sec in STAGE_WAVES:
            for t in tower_names:
                for a, b in checkpoint_builds():
                    job = make_stage_wave_job(stage_name, wnum, sec, t, a, b, o.fps, o.difficulty)
                    key = f"stage__{stage_name}__{t}__{a}_{b}"
                    meta = {"suite": "stages", "stage": stage_name, "tower": t, "a": a, "b": b, "tier": f"{a}/{b}", "enemy": stage_name}
                    tasks.append((key, meta, job, o.seed, cache_path(cache_dir, fp, key, job, o.seed), maps_dir))

    if "core" in suites:
        for enemy in CORE_ENEMIES:
            builds = all_builds() if (o.all_pairs or enemy in CROSSPATH_ENEMIES) else pure_builds()
            for t in tower_names:
                for a, b in builds:
                    job = make_enemy_duel_job(t, a, b, enemy, enemies[enemy], diffs, o.fps, o.difficulty)
                    key = f"core__{enemy}__{t}__{a}_{b}"
                    meta = {"suite": "core", "tower": t, "a": a, "b": b, "tier": f"{a}/{b}", "enemy": enemy}
                    tasks.append((key, meta, job, o.seed, cache_path(cache_dir, fp, key, job, o.seed), maps_dir))

    if "rest" in suites:
        builds = all_builds() if o.all_pairs else checkpoint_builds()
        for enemy in rest_enemies:
            for t in tower_names:
                for a, b in builds:
                    job = make_enemy_duel_job(t, a, b, enemy, enemies[enemy], diffs, o.fps, o.difficulty)
                    key = f"rest__{enemy}__{t}__{a}_{b}"
                    meta = {"suite": "rest", "tower": t, "a": a, "b": b, "tier": f"{a}/{b}", "enemy": enemy}
                    tasks.append((key, meta, job, o.seed, cache_path(cache_dir, fp, key, job, o.seed), maps_dir))

    total = len(tasks)
    cached = sum(1 for x in tasks if x[4].exists())
    print(f"Running {total} jobs ({cached} cached, {total - cached} to play) at {o.fps} FPS with {o.workers} workers...", file=sys.stderr)

    t0 = time.time()
    rows = []
    done = 0
    played = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=o.workers) as ex:
        for key, meta, res, was_cached in ex.map(run_single, tasks):
            done += 1
            if not was_cached:
                played += 1
            xp = price_fn(meta["tower"], meta["a"], meta["b"])
            rows.append(extract_metrics(meta, res, xp))
            if done % 50 == 0 or done == total:
                elapsed = max(time.time() - t0, 0.1)
                rate = played / elapsed * 60.0 if played else 0.0
                print(f"  [{done}/{total}] played={played} elapsed={elapsed:.1f}s ({rate:.0f}/min)", file=sys.stderr, flush=True)

    meta_info = {
        "commit": git_commit(),
        "fps": o.fps,
        "map": "Coast",
        "difficulty": o.difficulty,
        "seed": o.seed,
        "suites": sorted(suites),
        "all_pairs": o.all_pairs,
        "data_fingerprint": fp,
        "total_runs": len(rows),
        "command": "python3 harness/every_tower_alone.py" + (f" --fps {o.fps}" if o.fps != 120 else ""),
    }
    o.json.parent.mkdir(parents=True, exist_ok=True)
    o.json.write_text(json.dumps({"meta": meta_info, "towers": towers, "enemies": enemies, "rows": rows}, indent=1), encoding="utf-8")
    print(f"Wrote {len(rows)} results to {o.json} in {time.time() - t0:.1f}s", file=sys.stderr)
    print_summary(rows, meta_info, enemies)


if __name__ == "__main__":
    main()
