#!/usr/bin/env python3
"""Paired Medium win-rate check (base PC vs -LightCpu) across maps and both robots (expert + goal builder)."""
import argparse
import json
import math
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario

# Per-map Medium setup: Coast starts with an empty garage and the 4 starter towers;
# later maps use the ~60% upgraded buggy (garage 1) and 5 unlocked towers.
MAP_SETUP = {
    "Coast": {"garage": 0, "bring": "WaterCannon Freezer GiantFan LightningTower"},
    "Redwater": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower RampTower"},
    "Dam": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower RampTower"},
    "Ship": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower Whirlpool"},
    "Corn": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower Whirlpool"},
    "Airport": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower Lighthouse"},
    "Ski": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower Lighthouse"},
    "Moon": {"garage": 1, "bring": "WaterCannon Freezer GiantFan LightningTower Lighthouse"},
}

ROBOTS = ("expert", "goal builder")


def make_job(map_name: str, robot: str, seeds: list[int], workers: int, surfer_cap: int = 400, fps: int = 60) -> dict:
    cfg = MAP_SETUP[map_name]
    text = "\n".join([
        f"name: {map_name} {robot}",
        f"map: {map_name}",
        "difficulty: Medium",
        "waves: all",
        "car: Buggy",
        "driver: NanaNitro",
        f"garage: {cfg['garage']}",
        f"bring: {cfg['bring']}",
        f"fps: {fps}",
        f"set: rules.MostEnemiesAlive.Value = {surfer_cap}",
        f"player: {robot}",
        f"rounds: {len(seeds)}",
    ])
    job = scenario.parse(text, f"{map_name}-{robot}")["jobs"][0]
    job["seeds"] = seeds
    job["workers"] = workers
    return job


def run_arm(play: Path, maps: Path, job: dict, out_dir: Path, switches: str) -> dict[int, dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    job_file = out_dir / "job.json"
    job_file.write_text(json.dumps(job), encoding="utf-8")
    env = dict(os.environ, HARNESS_LOG="0")
    if switches:
        env["HARNESS_SWITCHES"] = switches
    else:
        env.pop("HARNESS_SWITCHES", None)
    t0 = time.perf_counter()
    r = subprocess.run([str(play), "job", str(harness.REPO), str(maps), str(job_file), str(out_dir)], env=env)
    wall = time.perf_counter() - t0
    if r.returncode not in (0, 1):
        sys.exit(f"play job failed ({r.returncode}) for {job['name']} switches={switches!r}")
    out = {}
    for seed in job["seeds"]:
        p = out_dir / f"{seed}.json"
        if not p.is_file():
            sys.exit(f"missing result file {p}")
        row = json.loads(p.read_text(encoding="utf-8"))
        out[seed] = {
            "seed": seed,
            "result": row.get("result", "unknown"),
            "won": row.get("result") == "won",
            "wave": int(row.get("wave", 0)),
            "tank": float(row.get("tank", 0.0)),
            "kills": int(row.get("kills", 0)),
            "seconds": float(row.get("seconds", 0.0)),
            "notes": row.get("notes", []),
            "broken": bool(row.get("broken")),
        }
    print(f"  done {job['name']} ({switches or 'base'}): {sum(x['won'] for x in out.values())}/{len(out)} won in {wall:.1f}s", flush=True)
    return out


def paired_stats(pairs: list[dict]) -> dict:
    n = len(pairs)
    b_wins = sum(1 for p in pairs if p["base"]["won"])
    p_wins = sum(1 for p in pairs if p["phone"]["won"])
    both_won = sum(1 for p in pairs if p["base"]["won"] and p["phone"]["won"])
    phone_only = sum(1 for p in pairs if (not p["base"]["won"]) and p["phone"]["won"])
    base_only = sum(1 for p in pairs if p["base"]["won"] and (not p["phone"]["won"]))
    broken_base = sum(1 for p in pairs if p["base"]["broken"])
    broken_phone = sum(1 for p in pairs if p["phone"]["broken"])
    if n:
        diff = (p_wins - b_wins) / n
        var = ((phone_only + base_only) / n) - diff * diff
        se = math.sqrt(max(var, 0.0) / n)
        ci95 = 1.96 * se
    else:
        diff = se = ci95 = 0.0
    b_tank_won = [p["base"]["tank"] for p in pairs if p["base"]["won"]]
    p_tank_won = [p["phone"]["tank"] for p in pairs if p["phone"]["won"]]
    return {
        "n": n,
        "base_wins": b_wins,
        "phone_wins": p_wins,
        "base_rate": 100.0 * b_wins / max(n, 1),
        "phone_rate": 100.0 * p_wins / max(n, 1),
        "diff_pp": 100.0 * diff,
        "ci95_pp": 100.0 * ci95,
        "both_won": both_won,
        "phone_only": phone_only,
        "base_only": base_only,
        "broken_base": broken_base,
        "broken_phone": broken_phone,
        "base_med_wave": statistics.median([p["base"]["wave"] for p in pairs]) if pairs else 0.0,
        "phone_med_wave": statistics.median([p["phone"]["wave"] for p in pairs]) if pairs else 0.0,
        "base_mean_tank_won": statistics.mean(b_tank_won) if b_tank_won else 0.0,
        "phone_mean_tank_won": statistics.mean(p_tank_won) if p_tank_won else 0.0,
        "base_mean_kills": statistics.mean([p["base"]["kills"] for p in pairs]) if pairs else 0.0,
        "phone_mean_kills": statistics.mean([p["phone"]["kills"] for p in pairs]) if pairs else 0.0,
    }


def fmt_row(label: str, s: dict) -> str:
    return (
        f"| {label} | {s['base_wins']}/{s['n']} ({s['base_rate']:.1f}%) "
        f"| {s['phone_wins']}/{s['n']} ({s['phone_rate']:.1f}%) "
        f"| {s['diff_pp']:+.1f} ± {s['ci95_pp']:.1f} pp "
        f"| +{s['phone_only']} / -{s['base_only']} "
        f"| {s['base_med_wave']:.0f} -> {s['phone_med_wave']:.0f} "
        f"| {s['base_mean_tank_won']:.0f}% -> {s['phone_mean_tank_won']:.0f}% |"
    )


def summarize(files: list[Path]):
    all_pairs = []
    by_map = {}
    by_robot = {r: [] for r in ROBOTS}
    sw_label = "-LightCpu"
    for f in sorted(files):
        data = json.loads(f.read_text(encoding="utf-8"))
        if data.get("switches"):
            sw_label = data["switches"]
        m = data["map"]
        pairs = data["pairs"]
        by_map.setdefault(m, []).extend(pairs)
        all_pairs.extend(pairs)
        for p in pairs:
            by_robot.setdefault(p["robot"], []).append(p)

    print(f"## Paired Win-Rate Check (Medium, 400 surfers cap, 60 Hz, Base PC vs {sw_label})\n")
    print(f"| Slice | Base PC | Phone (`{sw_label}`) | Paired diff (±95% CI) | Phone-only / Base-only | Med wave | Won tank |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for m in ("Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon"):
        if m not in by_map:
            continue
        print(fmt_row(f"**{m}** (all)", paired_stats(by_map[m])))
        for r in ROBOTS:
            sub = [p for p in by_map[m] if p["robot"] == r]
            if sub:
                print(fmt_row(f"&nbsp;&nbsp;{m} — {r}", paired_stats(sub)))
    print(fmt_row("**All maps — expert**", paired_stats(by_robot["expert"])))
    print(fmt_row("**All maps — goal builder**", paired_stats(by_robot["goal builder"])))
    tot = paired_stats(all_pairs)
    print(fmt_row("**TOTAL (all maps, both robots)**", tot))
    if tot["broken_base"] or tot["broken_phone"]:
        print(f"\nWARNING: broken rounds detected: base={tot['broken_base']}, phone={tot['broken_phone']}")
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", help="Map name to run (e.g. Coast, Dam, Ship, Airport)")
    ap.add_argument("--robot", choices=ROBOTS, help="Run only one robot (for matrix parallelization)")
    ap.add_argument("--pairs", type=int, default=48, help="Total pairs per map (split evenly across both robots)")
    ap.add_argument("--seed", type=int, default=745000, help="First seed")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 4))
    ap.add_argument("--play", type=Path, default=harness.BUILD / "play")
    ap.add_argument("--maps", type=Path, default=None)
    ap.add_argument("--switches", type=str, default="-LightCpu")
    ap.add_argument("--out", type=Path, default=Path("/tmp/ios-paired"))
    ap.add_argument("--summarize", nargs="+", type=Path, help="Summarize one or more per-map JSON files")
    args = ap.parse_args()

    if args.summarize:
        files = []
        for p in args.summarize:
            if p.is_dir():
                files.extend(sorted(p.rglob("*.json")))
            else:
                files.append(p)
        summarize([f for f in files if f.name != "job.json"])
        return

    if not args.map or args.map not in MAP_SETUP:
        sys.exit(f"Specify --map from: {', '.join(MAP_SETUP)}")
    if args.maps is None:
        args.maps = harness.maps()

    per_robot = args.pairs // len(ROBOTS)
    seeds = list(range(args.seed, args.seed + per_robot))
    robots = (args.robot,) if args.robot else ROBOTS
    args.out.mkdir(parents=True, exist_ok=True)
    pairs = []
    print(f"Running {per_robot * len(robots)} Medium pairs ({', '.join(robots)}) on {args.map} with {args.workers} workers...", flush=True)
    for robot in robots:
        job = make_job(args.map, robot, seeds, args.workers)
        tag = robot.replace(" ", "-")
        base = run_arm(args.play, args.maps, job, args.out / f"{args.map}-{tag}-base", switches="")
        phone = run_arm(args.play, args.maps, job, args.out / f"{args.map}-{tag}-phone", switches=args.switches)
        for s in seeds:
            pairs.append({"map": args.map, "robot": robot, "seed": s, "base": base[s], "phone": phone[s]})

    summary = {
        "map": args.map,
        "setup": MAP_SETUP[args.map],
        "switches": args.switches,
        "stats": paired_stats(pairs),
        "by_robot": {r: paired_stats([p for p in pairs if p["robot"] == r]) for r in robots},
        "pairs": pairs,
    }
    stem = f"{args.map}-{args.robot.replace(' ', '-')}" if args.robot else args.map
    out_file = args.out / f"{stem}.json"
    out_file.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    summarize([out_file])


if __name__ == "__main__":
    main()
