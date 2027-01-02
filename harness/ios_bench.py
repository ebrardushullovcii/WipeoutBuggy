#!/usr/bin/env python3
"""Profile and benchmark iOS CPU optimizations on waves 10/20/27 (400 surfers, 60 Hz) and a 7-rival race."""
import argparse
import csv
import json
import os
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario


def run_job(play: Path, maps: Path, job: dict, out_dir: Path, switches: str, seed: int = 1, checksum: int = 0, trace_allocs: bool = False):
    out_dir.mkdir(parents=True, exist_ok=True)
    j = dict(job)
    j.update(workers=1, seeds=[seed], checksum=checksum)
    job_file = out_dir / "job.json"
    job_file.write_text(json.dumps(j))
    env = dict(os.environ, HARNESS_STEP_COST="1", HARNESS_NO_FORK="1")
    if trace_allocs:
        env["HARNESS_ALLOC_TOP"] = "1"
    else:
        env.pop("HARNESS_ALLOC_TOP", None)
    if switches:
        env["HARNESS_SWITCHES"] = switches
    else:
        env.pop("HARNESS_SWITCHES", None)
    t0 = time.perf_counter()
    subprocess.run([str(play), "job", str(harness.REPO), str(maps), str(job_file), str(out_dir)], env=env, check=True)
    wall = time.perf_counter() - t0
    res_path = out_dir / f"{seed}.json"
    parts_path = out_dir / f"{seed}.json.parts.json"
    csv_path = out_dir / f"{seed}.json.csv"
    res = json.loads(res_path.read_text())
    parts = json.loads(parts_path.read_text())
    with csv_path.open() as f:
        rows = list(csv.DictReader(f))
    unit = list(rows[0].keys())[1] if rows else "cpu_ns"
    costs = [int(r[unit]) for r in rows]
    alives = [int(r["alive"]) for r in rows]
    total_ns = parts["total"]
    steps = max(parts["steps"], 1)
    sim_sec = steps / 60.0
    cpu_ms_per_sim_sec = (total_ns / 1e6) / sim_sec
    step_ms_mean = (total_ns / 1e6) / steps
    costs_sorted = sorted(costs)
    p99_ms = (costs_sorted[int(len(costs_sorted) * 0.99)] / 1e6) if costs_sorted else 0.0
    # Active-crowd window (alive >= 250)
    full_rows = [int(r[unit]) for r in rows if int(r["alive"]) >= 250]
    full_ms_per_sec = ((sum(full_rows) / 1e6) / (len(full_rows) / 60.0)) if full_rows else 0.0
    return {
        "name": job["name"],
        "steps": steps,
        "sim_sec": sim_sec,
        "wall_sec": wall,
        "peak_alive": max(alives) if alives else 0,
        "avg_alive": statistics.mean(alives) if alives else 0.0,
        "full_steps": len(full_rows),
        "cpu_ms_per_sim_sec": cpu_ms_per_sim_sec,
        "full_cpu_ms_per_sim_sec": full_ms_per_sec,
        "step_ms_mean": step_ms_mean,
        "step_ms_p99": p99_ms,
        "parts_ms": parts["parts"],
        "counters": parts.get("counters", {}),
        "result": res.get("result"),
        "kills": res.get("kills", 0),
        "tank": res.get("tank", 0),
        "checksums": res.get("checksums", []),
    }


def run_race(play: Path, maps: Path, track: str, out_dir: Path, switches: str, seconds: int = 90):
    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, HARNESS_SAVED=str(out_dir / "saved"), HARNESS_FPS="60", HARNESS_SECONDS=str(seconds))
    if switches:
        env["HARNESS_SWITCHES"] = switches
    else:
        env.pop("HARNESS_SWITCHES", None)
    cmd = [str(play), str(harness.REPO), str(maps), track, "-RaceTest=good", "-RaceSeed=1"]
    t0 = time.perf_counter()
    # Use /usr/bin/time or resource to get user+sys CPU time of child
    import resource
    u0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
    u1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    wall = time.perf_counter() - t0
    cpu_sec = (u1.ru_utime - u0.ru_utime) + (u1.ru_stime - u0.ru_stime)
    return {"track": track, "wall_sec": wall, "cpu_sec": cpu_sec, "stdout": r.stdout.strip()}


def try_perf_profile(play: Path, maps: Path, cmd_args: list[str], out_dir: Path, switches: str, extra_env: dict | None = None):
    perf = shutil.which("perf")
    if not perf:
        return "perf not installed"
    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, HARNESS_NO_FORK="1")
    if extra_env:
        env.update(extra_env)
    if switches:
        env["HARNESS_SWITCHES"] = switches
    else:
        env.pop("HARNESS_SWITCHES", None)
    perf_data = out_dir / "perf.data"
    # On ubuntu-latest runners, perf_event_paranoid defaults to 4; sudo lowers it or runs perf directly.
    subprocess.run(["sudo", "-n", "sysctl", "-w", "kernel.perf_event_paranoid=-1"], capture_output=True)
    base_cmd = [perf, "record", "-e", "cpu-clock:u", "-F", "999", "--call-graph", "fp", "-o", str(perf_data), "--"] + cmd_args
    rec = subprocess.run(base_cmd, env=env, capture_output=True, text=True)
    if rec.returncode != 0:
        rec = subprocess.run(["sudo", "-n", "-E"] + base_cmd, env=env, capture_output=True, text=True)
    if rec.returncode != 0:
        return f"perf record failed ({rec.returncode}): {rec.stderr.strip()[:400]}"
    rep_self = subprocess.run(
        [perf, "report", "-i", str(perf_data), "--stdio", "--dsos=play", "--no-children", "--no-call-graph", "--percent-limit", "0.4"],
        capture_output=True, text=True,
    )
    rep_inc = subprocess.run(
        [perf, "report", "-i", str(perf_data), "--stdio", "--dsos=play", "--children", "--no-call-graph", "--percent-limit", "0.8"],
        capture_output=True, text=True,
    )
    return "=== PERF SELF ===\n" + "\n".join(rep_self.stdout.splitlines()[:60]) + "\n\n=== PERF INCLUSIVE ===\n" + "\n".join(rep_inc.stdout.splitlines()[:60])


def fmt_parts(parts_ms: dict, sim_sec: float):
    items = sorted(((k, v / sim_sec) for k, v in parts_ms.items() if v > 0.01), key=lambda x: -x[1])
    return ", ".join(f"{k}={v:.1f}" for k, v in items[:10])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("/tmp/ios-bench"))
    ap.add_argument("--play", type=Path, default=harness.BUILD / "play")
    ap.add_argument("--maps", type=Path, default=harness.maps())
    ap.add_argument("--race-maps", type=Path, default=None)
    ap.add_argument("--race-track", type=str, default="SaltRush")
    ap.add_argument("--scenario", type=Path, default=HERE / "scenarios/ios-profile.txt")
    ap.add_argument("--compare", action="store_true", help="Run both PC baseline and -LightCpu")
    ap.add_argument("--perf", action="store_true", help="Try perf record on selected waves")
    ap.add_argument("--perf-waves", type=str, default="w27,w20", help="Comma-separated wave names to perf-record")
    ap.add_argument("--switches", type=str, default="-LightCpu")
    args = ap.parse_args()

    jobs = scenario.read(str(args.scenario))["jobs"]
    args.out.mkdir(parents=True, exist_ok=True)
    summary = {"base": [], "phone": [], "race": {}}
    perf_waves = [w.strip() for w in args.perf_waves.split(",") if w.strip()]
    trace_wave = perf_waves[0] if perf_waves else (jobs[-1]["name"] if jobs else "w27")

    print(f"## Wave CPU Benchmark ({args.scenario.stem}, 60 Hz, Coast)\n")
    if args.compare:
        print("| Wave | Peak | Avg | Base ms/s | Phone ms/s | Saved | Full(>=250) Base -> Phone | Base kills/tank | Phone kills/tank |")
        print("|---|---:|---:|---:|---:|---:|---|---:|---:|")
    else:
        print("| Wave | Peak | Avg | CPU ms/sim-s | Step mean (ms) | Step p99 (ms) | Full(>=250) ms/s | Top FFrameCost parts (ms/sim-s) |")
        print("|---|---:|---:|---:|---:|---:|---:|---|")

    for job in jobs:
        base = run_job(args.play, args.maps, job, args.out / f"base-{job['name']}", switches="")
        summary["base"].append(base)
        if args.compare:
            phone = run_job(args.play, args.maps, job, args.out / f"phone-{job['name']}", switches=args.switches, trace_allocs=(job["name"] == trace_wave))
            summary["phone"].append(phone)
            saved = (1.0 - phone["cpu_ms_per_sim_sec"] / base["cpu_ms_per_sim_sec"]) * 100.0 if base["cpu_ms_per_sim_sec"] > 0 else 0.0
            full_saved = (1.0 - phone["full_cpu_ms_per_sim_sec"] / base["full_cpu_ms_per_sim_sec"]) * 100.0 if base["full_cpu_ms_per_sim_sec"] > 0 else 0.0
            print(f"| {job['name']} | {base['peak_alive']} | {base['avg_alive']:.0f} | {base['cpu_ms_per_sim_sec']:.1f} | {phone['cpu_ms_per_sim_sec']:.1f} | **{saved:+.1f}%** | {base['full_cpu_ms_per_sim_sec']:.1f} -> {phone['full_cpu_ms_per_sim_sec']:.1f} ({full_saved:+.1f}%) | {base['kills']}/{base['tank']:.0f} | {phone['kills']}/{phone['tank']:.0f} |")
        else:
            print(f"| {job['name']} | {base['peak_alive']} | {base['avg_alive']:.0f} | {base['cpu_ms_per_sim_sec']:.1f} | {base['step_ms_mean']:.3f} | {base['step_ms_p99']:.3f} | {base['full_cpu_ms_per_sim_sec']:.1f} | {fmt_parts(base['parts_ms'], base['sim_sec'])} |")

    print("\n### Harness Counts (Physics Tree / Instance Updates / Raycasts / Allocations per step)\n")
    print("| Wave | Arm | PhysMoves/s | MovBodies | TowerGrps | InstBatches/st | InstTfs/st | PrevTfs/st | CustFloats/st | Rays/st | Ovlp/st | Allocs/st | KB/st |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    def fmt_cnt(label, arm, row):
        c = row.get("counters", {})
        st = max(row["steps"], 1)
        sec = max(row["sim_sec"], 1e-6)
        return (
            f"| {label} | {arm} "
            f"| {c.get('phys_moves', 0) / sec:.1f} "
            f"| {c.get('phys_movable_bodies', 0)} "
            f"| {c.get('tower_groups', 0)} "
            f"| {c.get('inst_batches', 0) / st:.2f} "
            f"| {c.get('inst_transforms', 0) / st:.1f} "
            f"| {c.get('inst_prev_transforms', 0) / st:.1f} "
            f"| {c.get('inst_custom_floats', 0) / st:.0f} "
            f"| {c.get('ray_casts', 0) / st:.1f} "
            f"| {c.get('overlaps', 0) / st:.1f} "
            f"| {c.get('allocs', 0) / st:.1f} "
            f"| {c.get('alloc_bytes', 0) / st / 1024.0:.1f} |"
        )
    for idx, base in enumerate(summary["base"]):
        print(fmt_cnt(base["name"], "base", base))
        if args.compare:
            print(fmt_cnt(summary["phone"][idx]["name"], "phone", summary["phone"][idx]))

    print("\n### FFrameCost Subsystem Breakdown (ms per simulated second)\n")
    for idx, base in enumerate(summary["base"]):
        print(f"- **{base['name']} base**: {fmt_parts(base['parts_ms'], base['sim_sec'])}")
        if args.compare:
            phone = summary["phone"][idx]
            print(f"- **{phone['name']} phone**: {fmt_parts(phone['parts_ms'], phone['sim_sec'])}")

    if args.race_maps and (args.race_maps / f"{args.race_track}.bin").exists():
        print(f"\n## Race Benchmark ({args.race_track}, 7 rivals, 60 Hz)\n")
        rb = run_race(args.play, args.race_maps, args.race_track, args.out / "race-base", switches="")
        summary["race"]["base"] = rb
        print(f"- Base: cpu={rb['cpu_sec']:.2f}s wall={rb['wall_sec']:.2f}s ({rb['stdout']})")
        if args.compare:
            rp = run_race(args.play, args.race_maps, args.race_track, args.out / "race-phone", switches=args.switches)
            summary["race"]["phone"] = rp
            rsaved = (1.0 - rp["cpu_sec"] / rb["cpu_sec"]) * 100.0 if rb["cpu_sec"] > 0 else 0.0
            print(f"- Phone: cpu={rp['cpu_sec']:.2f}s wall={rp['wall_sec']:.2f}s (**{rsaved:+.1f}%**) ({rp['stdout']})")

    if args.perf:
        for wave_name in perf_waves:
            wj = next((j for j in jobs if j["name"] == wave_name), None)
            if not wj:
                continue
            pdir = args.out / f"perf-base-{wave_name}"
            pdir.mkdir(parents=True, exist_ok=True)
            j = dict(wj)
            j.update(workers=1, seeds=[1], checksum=0)
            jf = pdir / "job.json"
            jf.write_text(json.dumps(j))
            cmd = [str(args.play), "job", str(harness.REPO), str(args.maps), str(jf), str(pdir)]
            print(f"\n## Function Profile ({wave_name} base)\n```")
            print(try_perf_profile(args.play, args.maps, cmd, pdir, switches=""))
            print("```")
            if args.compare:
                pdir2 = args.out / f"perf-phone-{wave_name}"
                pdir2.mkdir(parents=True, exist_ok=True)
                jf2 = pdir2 / "job.json"
                jf2.write_text(json.dumps(j))
                cmd2 = [str(args.play), "job", str(harness.REPO), str(args.maps), str(jf2), str(pdir2)]
                print(f"\n## Function Profile ({wave_name} phone)\n```")
                print(try_perf_profile(args.play, args.maps, cmd2, pdir2, switches=args.switches))
                print("```")
        if args.race_maps and (args.race_maps / f"{args.race_track}.bin").exists():
            rdir = args.out / "perf-base-race"
            rdir.mkdir(parents=True, exist_ok=True)
            rcmd = [str(args.play), str(harness.REPO), str(args.race_maps), args.race_track, "-RaceTest=good", "-RaceSeed=1"]
            print(f"\n## Function Profile ({args.race_track} race base)\n```")
            print(try_perf_profile(args.play, args.race_maps, rcmd, rdir, switches="", extra_env={"HARNESS_SAVED": str(rdir / "saved"), "HARNESS_FPS": "60", "HARNESS_SECONDS": "90"}))
            print("```")

    allocs_file = args.out / f"phone-{trace_wave}" / "1.json.allocs.txt"
    if allocs_file.exists():
        print(f"\n### Top Allocation Call Sites (phone {trace_wave})\n```")
        a2l = shutil.which("addr2line") or shutil.which("llvm-symbolizer")
        lines = [ln.strip().split() for ln in allocs_file.read_text().splitlines() if ln.strip()]
        w27_row = next((r for r in summary["phone"] if r["name"] == trace_wave), None)
        w27_steps = max(w27_row["steps"], 1) if w27_row else 1
        if a2l and "addr2line" in a2l:
            addrs = []
            for parts in lines[:25]:
                addrs.extend(parts[2:5])
            sym = subprocess.run([a2l, "-e", str(args.play), "-C", "-f", "-s"] + addrs, capture_output=True, text=True).stdout.splitlines()
            for i, parts in enumerate(lines[:25]):
                cnt, nbytes = int(parts[0]), int(parts[1])
                frames = []
                for k in range(3):
                    idx = (i * 3 + k) * 2
                    if idx + 1 < len(sym):
                        fn, loc = sym[idx].strip(), sym[idx + 1].strip()
                        if fn != "??":
                            frames.append(f"{fn} ({loc})")
                print(f"{cnt / w27_steps:6.1f}/st  {cnt:8d}x  {nbytes / 1024.0:8.1f} KB  | " + " <- ".join(frames[:3]))
        else:
            for parts in lines[:25]:
                print(" ".join(parts))
        print("```")

    batches_file = args.out / f"phone-{trace_wave}" / "1.json.batches.txt"
    if batches_file.exists():
        print(f"\n### Top Instance Batch Upload Pools (phone {trace_wave})\n```")
        w27_row = next((r for r in summary["phone"] if r["name"] == trace_wave), None)
        w27_steps = max(w27_row["steps"], 1) if w27_row else 1
        for ln in batches_file.read_text().splitlines()[:25]:
            parts = ln.strip().split(None, 2)
            if len(parts) == 3:
                b, t, name = int(parts[0]), int(parts[1]), parts[2]
                print(f"{b / w27_steps:6.2f} batches/st  {t / w27_steps:7.1f} tfs/st  | {name}")
        print("```")

    (args.out / "summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
