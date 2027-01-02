#!/usr/bin/env python3
"""Paired keyboard vs two-thumb iPhone benchmark across all 8 maps and Easy/Medium/Hard.

Runs exact paired seeds through the real C++ harness (`harness/build/play`) using
the unmodified `average` robot for keyboard and `FThumbDriver` driving the game's
own `STouchControls` (`-faketouches`) for thumbs (`normal`, `clumsy`, `good`).

Results are saved per (difficulty, map, arm) under `--out` so runs can be resumed
incrementally without repeating finished seeds, and summarized with Wilson 95% CIs,
paired win-rate differences (pp +/- 95% CI), McNemar p-values, and driving-incident
rates (water falls, tower hits, ramp misses, flips landed/attempted).

Usage:
  python3 harness/thumb_bench.py --difficulties Easy,Medium --arms keyboard,thumb --seeds-per-map 25 -j 4
  python3 harness/thumb_bench.py --show --out harness/counts/thumb-player
"""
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

MAPS = ("Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon")
DIFFICULTIES = ("Easy", "Medium", "Hard")

# Per-map progression setup matching harness/ios_paired.py (Coast new buggy + 4 starter towers;
# later maps ~60% upgraded buggy + 5th unlocked tower; Grandpa & Goat enabled for both arms).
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

ARM_THUMBS = {
    "keyboard": "off",
    "thumb": "normal",
    "thumb_good": "good",
    "thumb_clumsy": "clumsy",
}


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short=9", "HEAD"], cwd=harness.REPO, text=True).strip()
    except Exception:
        return "unknown"


def wilson_ci(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = wins / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def mcnemar_p(b_only: int, p_only: int) -> float:
    """Two-sided exact binomial McNemar p-value on discordant pairs."""
    n = b_only + p_only
    if n == 0:
        return 1.0
    k = min(b_only, p_only)
    # Sum binomial probabilities <= k using log-gamma for numerical stability.
    total = 0.0
    for i in range(k + 1):
        log_c = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
        total += math.exp(log_c - n * math.log(2.0))
    return min(1.0, 2.0 * total)


def make_job(map_name: str, difficulty: str, arm: str, seeds: list[int], workers: int,
             fps: int = 60, flip_jumps: bool = False, bring_override: str | None = None,
             thumb_override: dict | None = None, f1_lines: list[str] | None = None,
             fast: bool = False) -> dict:
    cfg = MAP_SETUP[map_name]
    bring = bring_override or cfg["bring"]
    lines = [
        f"name: {map_name}_{difficulty}_{arm}",
        f"map: {map_name}",
        f"difficulty: {difficulty}",
        "waves: all",
        "car: Buggy",
        "driver: NanaNitro",
        f"garage: {cfg['garage']}",
        f"bring: {bring}",
        f"fps: {fps}",
        "player: average",
        "item: Grandpa",
        "item: Goat",
        f"thumbs: {ARM_THUMBS.get(arm, 'normal')}",
        f"rounds: {len(seeds)}",
    ]
    if flip_jumps:
        lines.append("flip_jumps: yes")
    for line in (f1_lines or []):
        lines.append(f"f1: {line}")
    job = scenario.parse("\n".join(lines), f"{map_name}-{difficulty}-{arm}")["jobs"][0]
    job["seeds"] = seeds
    job["workers"] = workers
    if fast:
        job["fast"] = True
    if thumb_override:
        job["thumb_cfg"] = thumb_override
    return job


def extract_row(row: dict) -> dict:
    return {
        "seed": int(row.get("seed", 0)),
        "map": row.get("map", ""),
        "difficulty": row.get("difficulty", ""),
        "result": row.get("result", "unknown"),
        "won": row.get("result") == "won",
        "wave": 30 if row.get("result") == "won" else int(row.get("wave", 0)),
        "tank": float(row.get("tank", 0.0)),
        "kills": int(row.get("kills", 0)),
        "seconds": float(row.get("seconds", 0.0)),
        "speed": float(row.get("speed", 0.0)),
        "air_percent": float(row.get("air_percent", 0.0)),
        "boost_percent": float(row.get("boost_percent", 0.0)),
        "drift_percent": float(row.get("drift_percent", 0.0)),
        "car_damage": float(row.get("car_damage", 0.0)),
        "tower_damage": float(row.get("tower_damage", 0.0)),
        "item_damage": float(row.get("item_damage", 0.0)),
        "car_lost": float(row.get("car_lost", 0.0)),
        "chests": int(row.get("chests", 0)),
        "items_thrown": int(row.get("items_thrown", 0)),
        "item_hits": int(row.get("item_hits", 0)),
        "resets": int(row.get("resets", 0)),
        "water_falls": int(row.get("water_falls", 0)),
        "out_of_map": int(row.get("out_of_map", 0)),
        "stuck_recoveries": int(row.get("stuck_recoveries", 0)),
        "stood_still": int(row.get("stood_still", 0)),
        "tower_hits": int(row.get("tower_hits", 0)),
        "non_ramp_tower_hits": int(row.get("non_ramp_tower_hits", 0)),
        "ramp_tower_contacts": int(row.get("ramp_tower_contacts", 0)),
        "ramp_attempts": int(row.get("ramp_attempts", 0)),
        "ramp_jumps": int(row.get("ramp_jumps", 0)),
        "ramp_misses": int(row.get("ramp_misses", 0)),
        "missed_jumps": int(row.get("missed_jumps", 0)),
        "air_jumps": int(row.get("air_jumps", 0)),
        "big_air_jumps": int(row.get("big_air_jumps", 0)),
        "flips_attempted": int(row.get("flips_attempted", 0)),
        "flips_landed": int(row.get("flips_landed", 0)),
        "thumb_lifts": int(row.get("thumb_lifts", 0)),
        "thumb_slide_offs": int(row.get("thumb_slide_offs", 0)),
        "thumb_reland_misses": int(row.get("thumb_reland_misses", 0)),
        "thumb_btn_misses": int(row.get("thumb_btn_misses", 0)),
        "thumb_blocked_boost_drift_s": float(row.get("thumb_blocked_boost_drift_s", 0.0)),
        "thumb_blocked_drive_item_s": float(row.get("thumb_blocked_drive_item_s", 0.0)),
        "notes": row.get("notes", []),
        "took": float(row.get("took", 0.0)),
    }


def cell_file(out_dir: Path, difficulty: str, map_name: str, arm: str) -> Path:
    return out_dir / f"{difficulty}_{map_name}_{arm}.jsonl"


def load_cell(path: Path) -> dict[int, dict]:
    if not path.is_file():
        return {}
    got = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        got[int(r["seed"])] = r
    return got


def save_cell(path: Path, rows_by_seed: dict[int, dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for seed in sorted(rows_by_seed):
            f.write(json.dumps(rows_by_seed[seed], separators=(",", ":")) + "\n")
    tmp.replace(path)


def run_cell(play: Path, maps: Path, out_dir: Path, work_root: Path,
             difficulty: str, map_name: str, arm: str, seeds: list[int],
             workers: int, fps: int, flip_jumps: bool = False,
             bring_override: str | None = None, thumb_override: dict | None = None,
             f1_lines: list[str] | None = None, fast: bool = False) -> dict[int, dict]:
    cpath = cell_file(out_dir, difficulty, map_name, arm)
    have = load_cell(cpath)
    run_dir = work_root / f"{difficulty}_{map_name}_{arm}"
    harvested = 0
    if run_dir.is_dir():
        for s in seeds:
            if s in have:
                continue
            p = run_dir / f"{s}.json"
            if p.is_file() and p.stat().st_size > 20:
                try:
                    raw = json.loads(p.read_text(encoding="utf-8"))
                    have[s] = extract_row(raw)
                    p.unlink(missing_ok=True)
                    harvested += 1
                except Exception:
                    pass
        if harvested:
            save_cell(cpath, have)
    missing = [s for s in seeds if s not in have]
    if not missing:
        if harvested:
            sub = [have[s] for s in seeds]
            wins = sum(1 for x in sub if x["won"])
            wf = sum(x["water_falls"] for x in sub) / len(sub)
            th = sum(x["non_ramp_tower_hits"] for x in sub) / len(sub)
            print(f"  harvested {difficulty:6s} {map_name:8s} {arm:12s}: {wins:2d}/{len(sub)} won ({100*wins/len(sub):5.1f}%) | water={wf:.2f} twr_hit={th:.2f} (+{harvested})", flush=True)
        return {s: have[s] for s in seeds}

    run_dir.mkdir(parents=True, exist_ok=True)
    job = make_job(map_name, difficulty, arm, missing, workers, fps=fps,
                   flip_jumps=flip_jumps, bring_override=bring_override,
                   thumb_override=thumb_override, f1_lines=f1_lines, fast=fast)
    job_file = run_dir / "job.json"
    job_file.write_text(json.dumps(job), encoding="utf-8")

    env = dict(os.environ, HARNESS_LOG="0")
    t0 = time.perf_counter()
    r = subprocess.run([str(play), "job", str(harness.REPO), str(maps), str(job_file), str(run_dir)], env=env)
    wall = time.perf_counter() - t0
    if r.returncode not in (0, 1):
        sys.exit(f"play job failed ({r.returncode}) for {difficulty}/{map_name}/{arm}")

    for s in missing:
        p = run_dir / f"{s}.json"
        if not p.is_file():
            sys.exit(f"missing round output {p}")
        raw = json.loads(p.read_text(encoding="utf-8"))
        have[s] = extract_row(raw)
        p.unlink(missing_ok=True)
    job_file.unlink(missing_ok=True)
    save_cell(cpath, have)

    sub = [have[s] for s in seeds]
    wins = sum(1 for x in sub if x["won"])
    wf = sum(x["water_falls"] for x in sub) / len(sub)
    th = sum(x["non_ramp_tower_hits"] for x in sub) / len(sub)
    print(f"  done {difficulty:6s} {map_name:8s} {arm:12s}: {wins:2d}/{len(sub)} won ({100*wins/len(sub):5.1f}%) | "
          f"water={wf:.2f} twr_hit={th:.2f} | +{len(missing)} in {wall:.1f}s", flush=True)
    return {s: have[s] for s in seeds}


def paired_summary(base_rows: list[dict], test_rows: list[dict]) -> dict:
    assert len(base_rows) == len(test_rows)
    n = len(base_rows)
    if n == 0:
        return {"n": 0}
    b_wins = sum(1 for r in base_rows if r["won"])
    t_wins = sum(1 for r in test_rows if r["won"])
    both = sum(1 for b, t in zip(base_rows, test_rows) if b["won"] and t["won"])
    b_only = sum(1 for b, t in zip(base_rows, test_rows) if b["won"] and not t["won"])
    t_only = sum(1 for b, t in zip(base_rows, test_rows) if not b["won"] and t["won"])

    diff = (t_wins - b_wins) / n
    var = ((t_only + b_only) / n) - diff * diff
    ci95 = 1.96 * math.sqrt(max(var, 0.0) / n)
    b_lo, b_hi = wilson_ci(b_wins, n)
    t_lo, t_hi = wilson_ci(t_wins, n)

    def paired_mean(key: str) -> dict:
        bs = [float(r.get(key, 0.0)) for r in base_rows]
        ts = [float(r.get(key, 0.0)) for r in test_rows]
        ds = [t - b for b, t in zip(bs, ts)]
        bm, tm, dm = sum(bs) / n, sum(ts) / n, sum(ds) / n
        sd = statistics.stdev(ds) if n > 1 else 0.0
        return {
            "base": round(bm, 3),
            "test": round(tm, 3),
            "diff": round(dm, 3),
            "ci95": round(1.96 * sd / math.sqrt(n), 3) if n > 1 else 0.0,
        }

    return {
        "n": n,
        "base_wins": b_wins,
        "test_wins": t_wins,
        "base_pct": round(100.0 * b_wins / n, 1),
        "base_ci": [round(100.0 * b_lo, 1), round(100.0 * b_hi, 1)],
        "test_pct": round(100.0 * t_wins / n, 1),
        "test_ci": [round(100.0 * t_lo, 1), round(100.0 * t_hi, 1)],
        "diff_pp": round(100.0 * diff, 1),
        "diff_ci95_pp": round(100.0 * ci95, 1),
        "both_won": both,
        "base_only": b_only,
        "test_only": t_only,
        "mcnemar_p": round(mcnemar_p(b_only, t_only), 5),
        "wave": paired_mean("wave"),
        "tank": paired_mean("tank"),
        "water_falls": paired_mean("water_falls"),
        "resets": paired_mean("resets"),
        "out_of_map": paired_mean("out_of_map"),
        "stuck_recoveries": paired_mean("stuck_recoveries"),
        "non_ramp_tower_hits": paired_mean("non_ramp_tower_hits"),
        "tower_hits": paired_mean("tower_hits"),
        "ramp_attempts": paired_mean("ramp_attempts"),
        "ramp_jumps": paired_mean("ramp_jumps"),
        "ramp_misses": paired_mean("ramp_misses"),
        "missed_jumps": paired_mean("missed_jumps"),
        "air_jumps": paired_mean("air_jumps"),
        "flips_attempted": paired_mean("flips_attempted"),
        "flips_landed": paired_mean("flips_landed"),
        "chests": paired_mean("chests"),
        "items_thrown": paired_mean("items_thrown"),
        "boost_percent": paired_mean("boost_percent"),
        "drift_percent": paired_mean("drift_percent"),
        "speed": paired_mean("speed"),
        "car_damage": paired_mean("car_damage"),
        "thumb_lifts": round(sum(r.get("thumb_lifts", 0) for r in test_rows) / n, 2),
        "thumb_slide_offs": round(sum(r.get("thumb_slide_offs", 0) for r in test_rows) / n, 2),
        "thumb_reland_misses": round(sum(r.get("thumb_reland_misses", 0) for r in test_rows) / n, 2),
        "thumb_btn_misses": round(sum(r.get("thumb_btn_misses", 0) for r in test_rows) / n, 2),
        "thumb_blocked_boost_drift_s": round(sum(r.get("thumb_blocked_boost_drift_s", 0.0) for r in test_rows) / n, 2),
        "thumb_blocked_drive_item_s": round(sum(r.get("thumb_blocked_drive_item_s", 0.0) for r in test_rows) / n, 2),
        "totals": {
            "base_water": sum(r.get("water_falls", 0) for r in base_rows),
            "test_water": sum(r.get("water_falls", 0) for r in test_rows),
            "base_tower_hits": sum(r.get("non_ramp_tower_hits", 0) for r in base_rows),
            "test_tower_hits": sum(r.get("non_ramp_tower_hits", 0) for r in test_rows),
            "base_ramp_attempts": sum(r.get("ramp_attempts", 0) for r in base_rows),
            "base_ramp_misses": sum(r.get("ramp_misses", 0) for r in base_rows),
            "base_ramp_jumps": sum(r.get("ramp_jumps", 0) for r in base_rows),
            "test_ramp_attempts": sum(r.get("ramp_attempts", 0) for r in test_rows),
            "test_ramp_misses": sum(r.get("ramp_misses", 0) for r in test_rows),
            "test_ramp_jumps": sum(r.get("ramp_jumps", 0) for r in test_rows),
            "base_flips_attempted": sum(r.get("flips_attempted", 0) for r in base_rows),
            "base_flips_landed": sum(r.get("flips_landed", 0) for r in base_rows),
            "test_flips_attempted": sum(r.get("flips_attempted", 0) for r in test_rows),
            "test_flips_landed": sum(r.get("flips_landed", 0) for r in test_rows),
        },
    }


def print_report(out_dir: Path, difficulties: list[str], maps: list[str], arms: list[str], seeds: list[int]) -> dict:
    report = {"commit": git_commit(), "seeds_per_map": len(seeds), "seed_range": [seeds[0], seeds[-1]], "by_diff": {}}
    for diff in difficulties:
        report["by_diff"][diff] = {}
        for arm in arms:
            if arm == "keyboard":
                continue
            pooled_b, pooled_t = [], []
            per_map = {}
            for m in maps:
                kb = load_cell(cell_file(out_dir, diff, m, "keyboard"))
                th = load_cell(cell_file(out_dir, diff, m, arm))
                common = [s for s in seeds if s in kb and s in th]
                if not common:
                    continue
                bs = [kb[s] for s in common]
                ts = [th[s] for s in common]
                per_map[m] = paired_summary(bs, ts)
                pooled_b.extend(bs)
                pooled_t.extend(ts)
            if not pooled_b:
                continue
            ov = paired_summary(pooled_b, pooled_t)
            report["by_diff"][diff][arm] = {"overall": ov, "maps": per_map}
            print(f"\n=== {diff}: keyboard vs {arm} (N={ov['n']} paired seeds across {len(per_map)} maps) ===")
            print(f"  Overall: KB {ov['base_wins']}/{ov['n']} ({ov['base_pct']:.1f}%, CI {ov['base_ci'][0]}-{ov['base_ci'][1]}%) "
                  f"vs {arm} {ov['test_wins']}/{ov['n']} ({ov['test_pct']:.1f}%, CI {ov['test_ci'][0]}-{ov['test_ci'][1]}%) | "
                  f"diff {ov['diff_pp']:+.1f} +/- {ov['diff_ci95_pp']:.1f} pp (KB-only={ov['base_only']}, {arm}-only={ov['test_only']}, p={ov['mcnemar_p']:.4f})")
            print(f"  Incidents/round: water KB={ov['water_falls']['base']:.2f} vs {arm}={ov['water_falls']['test']:.2f} ({ov['water_falls']['diff']:+.2f}+/-{ov['water_falls']['ci95']:.2f}) | "
                  f"tower_hits KB={ov['non_ramp_tower_hits']['base']:.2f} vs {arm}={ov['non_ramp_tower_hits']['test']:.2f} ({ov['non_ramp_tower_hits']['diff']:+.2f}+/-{ov['non_ramp_tower_hits']['ci95']:.2f}) | "
                  f"ramp_miss KB={ov['ramp_misses']['base']:.2f}/{ov['ramp_attempts']['base']:.2f} vs {arm}={ov['ramp_misses']['test']:.2f}/{ov['ramp_attempts']['test']:.2f} | "
                  f"flips KB={ov['flips_landed']['base']:.2f}/{ov['flips_attempted']['base']:.2f} vs {arm}={ov['flips_landed']['test']:.2f}/{ov['flips_attempted']['test']:.2f}")
            print(f"  Driving: speed KB={ov['speed']['base']:.1f} vs {arm}={ov['speed']['test']:.1f} m/s | "
                  f"boost% KB={ov['boost_percent']['base']:.1f} vs {arm}={ov['boost_percent']['test']:.1f} | "
                  f"drift% KB={ov['drift_percent']['base']:.1f} vs {arm}={ov['drift_percent']['test']:.1f} | "
                  f"chests KB={ov['chests']['base']:.1f} vs {arm}={ov['chests']['test']:.1f} | "
                  f"items KB={ov['items_thrown']['base']:.1f} vs {arm}={ov['items_thrown']['test']:.1f}")
            tt = ov["totals"]
            b_rm = f"{100*tt['base_ramp_misses']/tt['base_ramp_attempts']:.1f}%" if tt["base_ramp_attempts"] else "n/a"
            t_rm = f"{100*tt['test_ramp_misses']/tt['test_ramp_attempts']:.1f}%" if tt["test_ramp_attempts"] else "n/a"
            b_fl = f"{100*tt['base_flips_landed']/tt['base_flips_attempted']:.1f}%" if tt["base_flips_attempted"] else "n/a"
            t_fl = f"{100*tt['test_flips_landed']/tt['test_flips_attempted']:.1f}%" if tt["test_flips_attempted"] else "n/a"
            print(f"  Totals: water KB={tt['base_water']} vs {arm}={tt['test_water']} | "
                  f"twr_hits KB={tt['base_tower_hits']} vs {arm}={tt['test_tower_hits']} | "
                  f"ramp_miss KB={tt['base_ramp_misses']}/{tt['base_ramp_attempts']} ({b_rm}) vs {arm}={tt['test_ramp_misses']}/{tt['test_ramp_attempts']} ({t_rm}) | "
                  f"flips KB={tt['base_flips_landed']}/{tt['base_flips_attempted']} ({b_fl}) vs {arm}={tt['test_flips_landed']}/{tt['test_flips_attempted']} ({t_fl})")
            print(f"  {'Map':9s}  {'N':>3s}  {'KB Win%':>8s}  {'Th Win%':>8s}  {'Diff (pp)':>13s}  {'Water':>11s}  {'TwrHit':>11s}  {'RampMiss':>11s}  {'Flips':>11s}")
            for m, s in per_map.items():
                print(f"  {m:9s}  {s['n']:3d}  {s['base_pct']:7.1f}%  {s['test_pct']:7.1f}%  "
                      f"{s['diff_pp']:+5.1f}+/-{s['diff_ci95_pp']:4.1f}  "
                      f"{s['water_falls']['base']:4.2f}->{s['water_falls']['test']:4.2f}  "
                      f"{s['non_ramp_tower_hits']['base']:4.1f}->{s['non_ramp_tower_hits']['test']:4.1f}  "
                      f"{s['ramp_misses']['base']:4.2f}->{s['ramp_misses']['test']:4.2f}  "
                      f"{s['flips_landed']['base']:4.2f}->{s['flips_landed']['test']:4.2f}")
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--difficulties", default="Easy,Medium,Hard")
    p.add_argument("--maps", default=",".join(MAPS))
    p.add_argument("--arms", default="keyboard,thumb")
    p.add_argument("--seeds-per-map", type=int, default=25, help="25/map * 8 maps = 200 seeds per difficulty")
    p.add_argument("--seed-start", type=int, default=1001)
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--fast", action="store_true", help="skip visual puffs/leaves/birds/Draw while keeping exact --fps physics")
    p.add_argument("-j", "--workers", type=int, default=4)
    p.add_argument("--out", default="harness/counts/thumb-player")
    p.add_argument("--work", default="harness/runs/thumb-work")
    p.add_argument("--flip-jumps", action="store_true")
    p.add_argument("--bring", help="override tower loadout for all maps")
    p.add_argument("--thumb-cfg", help="JSON dict of FThumbProfile overrides (for ablation)")
    p.add_argument("--f1", action="append", default=[], help="F1 line to set for thumb arms (e.g. 'Fingers / Even gentler at full speed = 0.6')")
    p.add_argument("--show", action="store_true")
    p.add_argument("--json", metavar="FILE")
    o = p.parse_args()

    diffs = [x.strip() for x in o.difficulties.split(",") if x.strip()]
    maps = [x.strip() for x in o.maps.split(",") if x.strip()]
    arms = [x.strip() for x in o.arms.split(",") if x.strip()]
    seeds = list(range(o.seed_start, o.seed_start + o.seeds_per_map))
    out_dir = Path(o.out)
    work_root = Path(o.work)
    thumb_override = json.loads(o.thumb_cfg) if o.thumb_cfg else None

    if not o.show:
        play = harness.BUILD / "play"
        if not play.is_file():
            harness.build(True)
        maps_dir = harness.maps()
        for diff in diffs:
            for m in maps:
                for arm in arms:
                    run_cell(play, maps_dir, out_dir, work_root, diff, m, arm, seeds, o.workers,
                             fps=o.fps, flip_jumps=o.flip_jumps, bring_override=o.bring,
                             thumb_override=thumb_override if arm != "keyboard" else None,
                             f1_lines=o.f1 if arm != "keyboard" else None, fast=o.fast)

    rep = print_report(out_dir, diffs, maps, arms, seeds)
    if o.json:
        Path(o.json).parent.mkdir(parents=True, exist_ok=True)
        Path(o.json).write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"\nWrote summary JSON to {o.json}")


if __name__ == "__main__":
    main()
