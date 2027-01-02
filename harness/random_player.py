#!/usr/bin/env python3
"""Seeded impatient/chaotic player runner and reproducer minimizer for the WipeoutBuggy harness.

Covers all 8 defense maps, all 14 race tracks (normal + long), all 16 cars (including ShoppingCart),
all 15 drivers, all difficulties, endless mode, multi-map/race sessions, live settings & F1 values.

Examples:
  python3 harness/harness.py random --rounds 10
  python3 harness/harness.py random --maps Coast,Redwater,Dam --difficulties Easy,Medium,Hard --modes normal,endless --rounds 20
  python3 harness/harness.py random --races --rounds 6
  python3 harness/harness.py random --session --segments 10 --rounds 8
  python3 harness/harness.py random --replay --map Coast --difficulty Medium --mode endless --seed 42 --record
  python3 harness/harness.py random --shrink --map Coast --difficulty Medium --mode endless --seed 42
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from worker_limits import default_workers

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("HARNESS_REPO") or HERE.parent)
BUILD = Path(os.environ.get("HARNESS_BUILD", HERE / "build"))
RUNS = Path(os.environ.get("HARNESS_RUNS", HERE / "runs")) / "random"

ALL_DIFFICULTIES = ("Easy", "Medium", "Hard")
DEFAULT_MODES = ("normal", "endless")
ALL_RACE_TRACKS = (
    "SaltRush", "SaltRushLong",
    "PipeDream", "PipeDreamLong",
    "DownTheDrain", "DownTheDrainLong",
    "AbandonShip", "AbandonShipLong",
    "ShortCut", "ShortCutLong",
    "FinalBoardingCall", "FinalBoardingCallLong",
    "BlackRun", "BlackRunLong",
)


def available_maps(maps_dir):
    import scenario
    known = scenario.Tables().names("maps")
    return [m for m in known if (maps_dir / f"{m}.bin").exists() and (maps_dir / f"{m}.json").exists()]


def available_races(maps_dir):
    found = []
    for name in ALL_RACE_TRACKS:
        if (maps_dir / f"{name}.bin").exists() and (maps_dir / f"{name}.json").exists():
            found.append(name)
    # Also discover any other exported race json in maps_dir
    for p in sorted(maps_dir.glob("*.json")):
        stem = p.stem
        if stem in found or not (maps_dir / f"{stem}.bin").exists():
            continue
        try:
            if json.loads(p.read_text(encoding="utf-8")).get("race"):
                found.append(stem)
        except Exception:
            pass
    return found


def is_race_map(maps_dir, name):
    p = maps_dir / f"{name}.json"
    if not p.exists():
        return name in ALL_RACE_TRACKS
    try:
        return bool(json.loads(p.read_text(encoding="utf-8")).get("race"))
    except Exception:
        return name in ALL_RACE_TRACKS


def run_job(play_bin, maps_dir, job, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    job_file = out_dir / "job.json"
    job_file.write_text(json.dumps(job), encoding="utf-8")
    p = subprocess.run(
        [str(play_bin), "random", str(REPO), str(maps_dir), str(job_file), str(out_dir)],
        capture_output=True,
        text=True,
    )
    results = []
    for s in job["seeds"]:
        f = out_dir / f"{s}.json"
        if f.exists():
            try:
                results.append(json.loads(f.read_text(encoding="utf-8")))
                continue
            except Exception:
                pass
        results.append({
            "seed": s,
            "map": job.get("map", "Session"),
            "difficulty": job.get("difficulty", ""),
            "mode": job.get("mode", ""),
            "result": "crashed",
            "findings": [{"kind": "crash", "detail": f"no valid output file (runner exit {p.returncode}): {p.stderr[-300:]}"}],
        })
    return results


def summarize(all_results, wall_elapsed):
    total_sim = sum(r.get("round_seconds", 0.0) for r in all_results)
    total_real = sum(r.get("real_seconds", 0.0) for r in all_results)
    counts = collections.Counter()
    outcomes = collections.Counter()
    findings_by_kind = collections.defaultdict(list)
    by_map = collections.Counter()
    by_car = collections.Counter()
    by_habit = collections.Counter()

    for r in all_results:
        outcomes[r.get("result", "unknown")] += 1
        by_map[r.get("map", "?")] += 1
        if r.get("car"):
            by_car[r["car"]] += 1
        if r.get("habit"):
            by_habit[r["habit"]] += 1
        for k, v in r.get("counts", {}).items():
            counts[k] += v
        for f in r.get("findings", []):
            findings_by_kind[f["kind"]].append((r, f))

    print(f"\n=== Impatient Player Summary ===")
    print(f"Rounds: {len(all_results)} | Simulated game time: {total_sim/3600:.2f} h ({total_sim:.0f} s) | Real sim time: {total_real/3600:.2f} h | Wall time: {wall_elapsed:.1f} s")
    print(f"Maps/Tracks ({len(by_map)}): {dict(by_map)}")
    if by_car:
        print(f"Cars ({len(by_car)}): {dict(by_car)}")
    if by_habit:
        print(f"Habits: {dict(by_habit)}")
    print(f"Outcomes: {dict(outcomes)}")
    if counts:
        top = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
        print(f"Actions: {top}")

    if not findings_by_kind:
        print("Findings: NONE (0 bugs across all rounds)")
        return 0

    print(f"\nFindings ({sum(len(v) for v in findings_by_kind.values())} total across {len(findings_by_kind)} kinds):")
    for kind, items in sorted(findings_by_kind.items(), key=lambda kv: -len(kv[1])):
        vanilla = sum(1 for _, f in items if not f.get("after_f1"))
        print(f"  [{kind}] x{len(items)} (vanilla={vanilla}, after_f1={len(items) - vanilla})")
        for r, f in items[:5]:
            print(
                f"    map={r.get('map')} diff={r.get('difficulty')} mode={r.get('mode')} habit={r.get('habit','?')} seed={r.get('seed')} "
                f"car={r.get('car','?')} driver={r.get('driver','?')} wave={f.get('wave', '?')} step={f.get('step', '?')} f1={f.get('after_f1', False)}: {f.get('detail', '')}"
            )
        if len(items) > 5:
            print(f"    ... and {len(items) - 5} more")
    return 1


def shrink_seed(play_bin, maps_dir, job_base, seed, target_kind=None, out_file=None, max_seconds=120.0):
    """Records a failing seed's actions and delta-debugs them to the shortest reproducing sequence."""
    shrink_t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="wb-shrink-") as tmp:
        tmp_dir = Path(tmp)
        rec_job = {**job_base, "seeds": [seed], "workers": 1, "record": True, "stop_on_first": True}
        res = run_job(play_bin, maps_dir, rec_job, tmp_dir / "record")[0]
        findings = res.get("findings", [])
        if not findings:
            print(f"Seed {seed} did not reproduce any finding during recording.")
            return 1

        kind = target_kind or findings[0]["kind"]
        end_step = int(res.get("steps", 0))
        actions = res.get("actions")
        if actions is None:
            trace = tmp_dir / "record" / f"trace-{seed}.jsonl"
            if not trace.exists():
                print(f"Crash reproduced (kind={kind}), but no trace file was written.")
                return 1
            actions = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
            end_step = (actions[-1]["step"] + 60) if actions else 600

        print(f"Recorded {len(actions)} actions over {end_step} steps for finding [{kind}]: {findings[0].get('detail', '')}", flush=True)

        # Session mode can't be single-world replayed directly yet — save the full failing seed job + trace!
        if job_base.get("mode") == "session":
            minimal = {
                **job_base,
                "seeds": [seed],
                "workers": 1,
                "expected_kind": kind,
                "finding": findings[0],
                "recorded_actions": actions[-200:],
            }
            if out_file:
                Path(out_file).write_text(json.dumps(minimal, indent=2), encoding="utf-8")
                print(f"Saved session reproducer to {out_file}")
            return 0

        fixed = {}
        for k in ("car", "driver", "garage", "towers", "start_xp", "habit", "allow_f1"):
            if k in res:
                fixed[k] = res[k]

        trial_id = 0

        def reproduces(subset, max_step=None):
            nonlocal trial_id
            trial_id += 1
            last_s = max_step if max_step is not None else max(end_step, (subset[-1]["step"] + 30) if subset else 30)
            rep_job = {
                **job_base,
                **fixed,
                "seeds": [seed],
                "workers": 1,
                "record": False,
                "stop_on_first": True,
                "replay": subset,
                "replay_end_step": last_s,
            }
            r = run_job(play_bin, maps_dir, rep_job, tmp_dir / f"t{trial_id}")[0]
            return any(f.get("kind") == kind for f in r.get("findings", [])), r

        ok, _ = reproduces(actions)
        if not ok:
            print("Warning: full replay did not reproduce the same finding (check determinism).", flush=True)
            if out_file:
                Path(out_file).write_text(json.dumps({**job_base, **fixed, "seeds": [seed], "expected_kind": kind, "finding": findings[0], "recorded_actions": actions[-200:]}, indent=2), encoding="utf-8")
            return 1

        ok_empty, _ = reproduces([], end_step)
        if ok_empty:
            best = []
            print("Reproduces with 0 player actions (pure simulation / setup bug)!", flush=True)
        else:
            best = list(actions)
            for group in (
                {"drive", "hop"},
                {"pause", "build_mode"},
                {"item_aim", "item_press", "item_release", "item_cancel"},
                {"trick", "recover", "race_item"},
                {"setting", "f1"},
                {"switch_car", "switch_driver"},
                {"save_continue", "restart"},
                {"sell", "sell_build", "build_undo", "move", "replace", "undo_swap", "goal"},
            ):
                cand = [a for a in best if a.get("op") not in group]
                if len(cand) < len(best):
                    ok_c, _ = reproduces(cand, end_step)
                    if ok_c:
                        best = cand
                        print(f"  dropped {sorted(group)} -> {len(best)} actions", flush=True)

            n = 2
            while len(best) >= 2:
                if max_seconds > 0 and (time.time() - shrink_t0) >= max_seconds:
                    print(f"  shrink time budget ({max_seconds:.0f}s) reached at {len(best)} actions.", flush=True)
                    break
                chunk = max(1, len(best) // n)
                reduced = False
                i = 0
                while i < len(best):
                    if max_seconds > 0 and (time.time() - shrink_t0) >= max_seconds:
                        break
                    cand = best[:i] + best[i + chunk:]
                    ok_c, _ = reproduces(cand, end_step)
                    if ok_c:
                        best = cand
                        n = max(n - 1, 2)
                        reduced = True
                        print(f"  shrunk to {len(best)} actions...", flush=True)
                        break
                    i += chunk
                if max_seconds > 0 and (time.time() - shrink_t0) >= max_seconds:
                    break
                if not reduced:
                    if n >= len(best):
                        break
                    n = min(len(best), n * 2)

        minimal = {
            **job_base,
            **fixed,
            "seeds": [seed],
            "workers": 1,
            "replay": best,
            "replay_end_step": end_step,
            "expected_kind": kind,
            "finding": findings[0],
        }
        print(f"\n=== Minimal Reproducer ({len(best)} actions, kind={kind}) ===")
        print(f"Setup: map={job_base['map']} difficulty={job_base['difficulty']} mode={job_base['mode']} seed={seed} {fixed}")
        for a in best:
            print(" ", json.dumps(a, separators=(",", ":")))
        if out_file:
            Path(out_file).parent.mkdir(parents=True, exist_ok=True)
            Path(out_file).write_text(json.dumps(minimal, indent=2), encoding="utf-8")
            print(f"Saved minimal reproducer to {out_file}")
        return 0


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--maps", help="Comma-separated map/track names (default: all exported defense maps)")
    p.add_argument("--races", action="store_true", help="Fuzz all exported race tracks (normal + long)")
    p.add_argument("--include-races", action="store_true", help="Fuzz both defense maps AND race tracks")
    p.add_argument("--session", action="store_true", help="Run multi-map & multi-race single-process chaos sessions with leak checks")
    p.add_argument("--segments", type=int, default=10, help="Map/race segments per chaos session")
    p.add_argument("--segment-seconds", type=float, default=150.0, help="Max simulated seconds per session segment")
    p.add_argument("--difficulties", default=",".join(ALL_DIFFICULTIES), help="Comma-separated difficulties")
    p.add_argument("--modes", default=",".join(DEFAULT_MODES), help="Comma-separated modes: normal,endless,own_waves")
    p.add_argument("--habit", default="auto", help="Player habit: auto,wild,impatient,idler,builder,saver,tinkerer,switcher")
    p.add_argument("--allow-f1", action="store_true", help="Allow live F1 TunePanel mutations during play")
    p.add_argument("--no-settings", action="store_true", help="Disable live FGameSettings changes")
    p.add_argument("--no-saves", action="store_true", help="Disable mid-round save/continue tests")
    p.add_argument("--no-restarts", action="store_true", help="Disable mid-round resets")
    p.add_argument("-n", "--rounds", type=int, default=4, help="Rounds per combination")
    p.add_argument("--seed", type=int, default=1, help="Starting seed")
    p.add_argument("--seconds", type=float, default=1800.0, help="Max simulated round seconds per seed")
    p.add_argument("--real-seconds", type=float, default=90.0, help="Max wall-clock seconds per seed")
    p.add_argument("--endless-waves", type=int, default=6, help="Extra endless waves to play before stopping")
    p.add_argument("--steps", type=int, default=2, help="Physics substeps per frame (2=60Hz)")
    p.add_argument("-j", "--workers", type=int, default=default_workers())
    p.add_argument("--minutes", type=float, default=0.0, help="Keep adding rounds until wall-clock minutes elapse")
    p.add_argument("--name", default="last", help="Output folder name under harness/runs/random/")
    p.add_argument("--car", help="Pin a specific car (including ShoppingCart)")
    p.add_argument("--driver", help="Pin a specific driver")
    p.add_argument("--garage", type=int, help="Pin garage stage 0..2")
    p.add_argument("--towers", help="Comma-separated pinned tower list")
    p.add_argument("--from-wave", type=int, default=0, help="Start at a later wave")
    p.add_argument("--start-xp", type=int, help="Override starting XP")
    p.add_argument("--record", action="store_true", help="Record full action trace for every seed")
    p.add_argument("--replay", action="store_true", help="Replay a single seed or --replay-file")
    p.add_argument("--replay-file", help="Path to a saved minimal reproducer JSON")
    p.add_argument("--shrink", action="store_true", help="Delta-debug a single failing seed to its shortest steps")
    p.add_argument("--auto-shrink", type=int, default=0, help="Automatically shrink up to N unique finding kinds after the run")
    p.add_argument("--shrink-seconds", type=float, default=90.0, help="Max wall seconds per auto-shrunk finding")
    p.add_argument("--repro-dir", help="Directory to save auto-shrunk minimal reproducer JSONs")
    p.add_argument("--kind", help="Target finding kind when shrinking")
    p.add_argument("--map", help="Single map/track (for --replay or --shrink)")
    p.add_argument("--difficulty", default="Medium", help="Single difficulty (for --replay or --shrink)")
    p.add_argument("--mode", default="normal", help="Single mode (for --replay or --shrink)")
    p.add_argument("--out", help="Output file path for summary JSON or minimal reproducer")
    return p.parse_args(argv)


def main(argv=None, harness_mod=None):
    o = parse_args(argv if argv is not None else sys.argv[1:])
    if harness_mod is None:
        import harness as harness_mod
    play_bin = harness_mod.BUILD / "play"
    if not play_bin.exists():
        harness_mod.build(True)
    maps_dir = harness_mod.maps()

    if o.replay_file:
        job = json.loads(Path(o.replay_file).read_text(encoding="utf-8"))
        out_dir = RUNS / "replay"
        res = run_job(play_bin, maps_dir, job, out_dir)
        print(json.dumps(res[0], indent=2))
        return 1 if res[0].get("findings") else 0

    def base_job(m, d, mode):
        j = {
            "map": m,
            "difficulty": d,
            "mode": mode,
            "habit": o.habit,
            "allow_f1": o.allow_f1,
            "allow_settings": not o.no_settings,
            "allow_saves": not o.no_saves,
            "allow_restarts": not o.no_restarts,
            "seconds": o.seconds,
            "real_seconds": o.real_seconds,
            "endless_waves": o.endless_waves,
            "steps": o.steps,
            "workers": o.workers,
            "record": o.record,
        }
        if o.car:
            j["car"] = o.car
        if o.driver:
            j["driver"] = o.driver
        if o.garage is not None:
            j["garage"] = o.garage
        if o.towers:
            j["towers"] = [t.strip() for t in o.towers.split(",") if t.strip()]
        if o.from_wave and o.from_wave > 1:
            j["from_wave"] = o.from_wave
        if o.start_xp is not None:
            j["start_xp"] = o.start_xp
        return j

    if o.shrink:
        m = o.map or (o.maps.split(",")[0] if o.maps else "Coast")
        mode = "race" if is_race_map(maps_dir, m) else o.mode
        return shrink_seed(play_bin, maps_dir, base_job(m, o.difficulty, mode), o.seed, o.kind, o.out)

    if o.replay:
        m = o.map or (o.maps.split(",")[0] if o.maps else "Coast")
        mode = "race" if is_race_map(maps_dir, m) else o.mode
        job = {**base_job(m, o.difficulty, mode), "seeds": [o.seed], "workers": 1}
        res = run_job(play_bin, maps_dir, job, RUNS / "replay")
        print(json.dumps(res[0], indent=2))
        return 1 if res[0].get("findings") else 0

    t0 = time.time()
    all_results = []
    job_by_result = []
    out_root = RUNS / o.name
    next_seed = o.seed
    batch = 0

    if o.session:
        pool = [x.strip() for x in o.maps.split(",") if x.strip()] if o.maps else (available_maps(maps_dir) + available_races(maps_dir))
        if not pool:
            sys.exit("No exported maps or race tracks found for session mode")
        while True:
            batch += 1
            seeds = list(range(next_seed, next_seed + o.rounds))
            next_seed += o.rounds
            job = {
                **base_job("Session", "Medium", "session"),
                "maps": pool,
                "segments": o.segments,
                "segment_seconds": o.segment_seconds,
                "seeds": seeds,
            }
            res = run_job(play_bin, maps_dir, job, out_root / f"session-b{batch}")
            for r in res:
                all_results.append(r)
                job_by_result.append((r, job))
            bugs = sum(1 for r in res if r.get("findings"))
            sim_m = sum(r.get("round_seconds", 0.0) for r in res) / 60.0
            print(f"[SESSION ({len(pool)} worlds)] seeds {seeds[0]}..{seeds[-1]} -> {len(res)} sessions, {sim_m:.1f} sim-min, {bugs} bugs", flush=True)
            if o.minutes <= 0 or (time.time() - t0) >= o.minutes * 60.0:
                break
    else:
        if o.maps:
            targets = [x.strip() for x in o.maps.split(",") if x.strip()]
        elif o.races:
            targets = available_races(maps_dir)
        elif o.include_races:
            targets = available_maps(maps_dir) + available_races(maps_dir)
        else:
            targets = available_maps(maps_dir)

        if not targets:
            sys.exit("No exported maps/tracks found in maps dir")
        diffs = [x.strip() for x in o.difficulties.split(",") if x.strip()]
        modes = [x.strip() for x in o.modes.split(",") if x.strip()]

        while True:
            batch += 1
            for m in targets:
                if is_race_map(maps_dir, m):
                    if o.minutes > 0 and (time.time() - t0) >= o.minutes * 60.0:
                        break
                    seeds = list(range(next_seed, next_seed + o.rounds))
                    next_seed += o.rounds
                    job = {**base_job(m, "Medium", "race"), "seeds": seeds}
                    res = run_job(play_bin, maps_dir, job, out_root / f"{m}-race-b{batch}")
                    for r in res:
                        all_results.append(r)
                        job_by_result.append((r, job))
                    bugs = sum(1 for r in res if r.get("findings"))
                    sim_m = sum(r.get("round_seconds", 0.0) for r in res) / 60.0
                    print(f"[{m:21s} race  ] seeds {seeds[0]}..{seeds[-1]} -> {len(res)} races, {sim_m:.1f} sim-min, {bugs} bugs", flush=True)
                    continue

                for d in diffs:
                    for mode in modes:
                        if o.minutes > 0 and (time.time() - t0) >= o.minutes * 60.0:
                            break
                        seeds = list(range(next_seed, next_seed + o.rounds))
                        next_seed += o.rounds
                        job = {**base_job(m, d, mode), "seeds": seeds}
                        res = run_job(play_bin, maps_dir, job, out_root / f"{m}-{d}-{mode}-b{batch}")
                        for r in res:
                            all_results.append(r)
                            job_by_result.append((r, job))
                        bugs = sum(1 for r in res if r.get("findings"))
                        sim_m = sum(r.get("round_seconds", 0.0) for r in res) / 60.0
                        print(f"[{m:8s} {d:6s} {mode:9s}] seeds {seeds[0]}..{seeds[-1]} -> {len(res)} rounds, {sim_m:.1f} sim-min, {bugs} bugs", flush=True)
                    if o.minutes > 0 and (time.time() - t0) >= o.minutes * 60.0:
                        break
                if o.minutes > 0 and (time.time() - t0) >= o.minutes * 60.0:
                    break
            if o.minutes <= 0 or (time.time() - t0) >= o.minutes * 60.0:
                break

    code = summarize(all_results, time.time() - t0)

    if o.auto_shrink > 0:
        repro_dir = Path(o.repro_dir) if o.repro_dir else (out_root / "reproducers")
        repro_dir.mkdir(parents=True, exist_ok=True)
        shrunk_kinds = set()
        for r, job in job_by_result:
            for f in r.get("findings", []):
                kind = f["kind"]
                key = (kind, bool(f.get("after_f1")), r.get("map"))
                if kind in shrunk_kinds or len(shrunk_kinds) >= o.auto_shrink:
                    continue
                shrunk_kinds.add(kind)
                out_file = repro_dir / f"{kind}-{r.get('map')}-seed{r.get('seed')}.json"
                print(f"\n--- Auto-shrinking [{kind}] ({r.get('map')}, seed={r.get('seed')}) ---", flush=True)
                jb = {k: v for k, v in job.items() if k not in ("seeds", "replay", "replay_end_step")}
                shrink_seed(play_bin, maps_dir, jb, r["seed"], kind, str(out_file), max_seconds=o.shrink_seconds)

    if o.out:
        Path(o.out).parent.mkdir(parents=True, exist_ok=True)
        Path(o.out).write_text(json.dumps(all_results, indent=1), encoding="utf-8")
    return code


if __name__ == "__main__":
    sys.exit(main())
