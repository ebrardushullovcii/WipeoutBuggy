#!/usr/bin/env python3
"""Verify 120 fps pacing (ios/pace):
1. At 60 fps, -Pace stays completely dormant (bit-for-bit identical to -NoPace).
2. At 120 fps with -Pace, gameplay rules/crowd/towers/weapons/car stay bit-for-bit identical to 60 fps
   across all 0.5 s checkpoints (Core, Car, Surfers, Towers, Loadout).
3. Measures full-frame vs in-between-frame cost (ms) and FFrameCost breakdown on late rounds (w27, w30),
   both standalone and with the full ios/cool stack (-LightCpu -PhoneSleep -PhoneUnseen).
   Goal: in-between frame < 1/3 (< 33.3%) of a full frame.
"""
import argparse
import csv
import json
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


def run_paced(play: Path, maps: Path, job: dict, out_dir: Path, fps: int, switches: str, seed: int = 1, checksum: int = 0):
    out_dir.mkdir(parents=True, exist_ok=True)
    j = dict(job)
    j.update(workers=1, seeds=[seed], fps=fps, checksum=checksum)
    job_file = out_dir / "job.json"
    job_file.write_text(json.dumps(j))
    env = dict(os.environ, HARNESS_STEP_COST="1", HARNESS_NO_FORK="1", HARNESS_CHECKSUM_DETAIL="1")
    if switches:
        env["HARNESS_SWITCHES"] = switches
    else:
        env.pop("HARNESS_SWITCHES", None)
    t0 = time.perf_counter()
    subprocess.run([str(play), "job", str(harness.REPO), str(maps), str(job_file), str(out_dir)], env=env, check=True)
    wall = time.perf_counter() - t0
    res = json.loads((out_dir / f"{seed}.json").read_text())
    parts = json.loads((out_dir / f"{seed}.json.parts.json").read_text())
    with (out_dir / f"{seed}.json.csv").open() as f:
        rows = list(csv.DictReader(f))
    unit = list(rows[0].keys())[1] if rows else "cpu_ns"
    full_rows = [int(r[unit]) for r in rows if int(r.get("between", 0)) == 0]
    bet_rows = [int(r[unit]) for r in rows if int(r.get("between", 0)) == 1]
    full_active = [int(r[unit]) for r in rows if int(r.get("between", 0)) == 0 and int(r["alive"]) >= 250]
    bet_active = [int(r[unit]) for r in rows if int(r.get("between", 0)) == 1 and int(r["alive"]) >= 250]
    steps = max(parts["steps"], 1)
    sim_sec = steps / float(fps)
    full_ms = (parts.get("full_total", 0) / 1e6) / max(parts.get("full_steps", 0), 1)
    bet_ms = (parts.get("between_total", 0) / 1e6) / max(parts.get("between_steps", 0), 1) if parts.get("between_steps", 0) else 0.0
    full_active_ms = (statistics.mean(full_active) / 1e6) if full_active else full_ms
    bet_active_ms = (statistics.mean(bet_active) / 1e6) if bet_active else bet_ms
    full_p99 = (sorted(full_rows)[int(len(full_rows) * 0.99)] / 1e6) if full_rows else 0.0
    bet_p99 = (sorted(bet_rows)[int(len(bet_rows) * 0.99)] / 1e6) if bet_rows else 0.0
    return {
        "name": job["name"],
        "fps": fps,
        "steps": steps,
        "sim_sec": sim_sec,
        "wall_sec": wall,
        "full_steps": parts.get("full_steps", steps),
        "between_steps": parts.get("between_steps", 0),
        "cpu_ms_per_sim_sec": (parts["total"] / 1e6) / sim_sec,
        "full_ms": full_ms,
        "between_ms": bet_ms,
        "ratio_pct": (bet_ms / full_ms * 100.0) if full_ms > 0 else 0.0,
        "full_active_ms": full_active_ms,
        "between_active_ms": bet_active_ms,
        "active_ratio_pct": (bet_active_ms / full_active_ms * 100.0) if full_active_ms > 0 else 0.0,
        "full_p99_ms": full_p99,
        "between_p99_ms": bet_p99,
        "parts_ms": parts.get("parts", {}),
        "full_parts_ms": parts.get("full_parts", {}),
        "between_parts_ms": parts.get("between_parts", {}),
        "counters": parts.get("counters", {}),
        "result": res.get("result"),
        "kills": res.get("kills", 0),
        "tank": res.get("tank", 0),
        "checksums": res.get("checksums", []),
    }


def fmt_per_frame(parts_ms: dict, count: int) -> str:
    n = max(count, 1)
    items = sorted(((k, v / n) for k, v in parts_ms.items() if v / n >= 0.001), key=lambda x: -x[1])
    return ", ".join(f"{k}={v:.3f}ms" for k, v in items[:10])


def compare_checksums(ref: dict, cand: dict, label: str):
    rc = [row[2:7] for row in ref["checksums"]]
    cc = [row[2:7] for row in cand["checksums"]]
    same_ck = (rc == cc) and len(rc) > 0
    same_res = (ref["kills"] == cand["kills"] and ref["tank"] == cand["tank"] and ref["result"] == cand["result"])
    if same_ck and same_res:
        return True, f"EXACT ({len(rc)}/{len(rc)})"
    first_diff = next((i for i, (a, b) in enumerate(zip(rc, cc)) if a != b), min(len(rc), len(cc)))
    detail = ""
    if first_diff < len(rc) and first_diff < len(cc):
        names = ["Core", "Car", "Surfers", "Towers", "Loadout"]
        diffs = [n for n, a, b in zip(names, rc[first_diff], cc[first_diff]) if a != b]
        detail = f" at idx={first_diff} (step60={ref['checksums'][first_diff][0]}, sub={','.join(diffs)})"
    else:
        detail = f" len {len(rc)} vs {len(cc)}"
    return False, f"MISMATCH ({label}{detail}, kills {ref['kills']} vs {cand['kills']}, tank {ref['tank']:.1f} vs {cand['tank']:.1f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("/tmp/ios-pace"))
    ap.add_argument("--play", type=Path, default=harness.BUILD / "play")
    ap.add_argument("--maps", type=Path, default=harness.maps())
    ap.add_argument("--scenario", type=Path, default=HERE / "scenarios/ios-profile.txt")
    ap.add_argument("--cool", action="store_true", help="Also run with full ios/cool switches (-LightCpu -PhoneSleep -PhoneUnseen)")
    ap.add_argument("--max-ratio", type=float, default=33.34, help="Max allowed between/full frame cost percentage on w27/w30")
    args = ap.parse_args()

    jobs = scenario.read(str(args.scenario))["jobs"]
    args.out.mkdir(parents=True, exist_ok=True)
    failures = []

    suites = [("plain", "")]
    if args.cool:
        suites.append(("ios/cool", "-LightCpu -PhoneSleep -PhoneUnseen"))

    for suite_name, base_sw in suites:
        sw_nopace = f"{base_sw} -NoPace".strip()
        sw_pace = f"{base_sw} -Pace".strip()
        print(f"\n## iOS Pace Check — {suite_name} (Coast W10/W20/W27/W30)\n")
        print("| Wave | 60Hz Base==Pace | 60Hz==120Hz Pace | 60Hz ms/s | 120Hz NoPace ms/s | 120Hz Pace ms/s | Full ms | Between ms | Between/Full | Active(>=250) Bet/Full |")
        print("|---|---|---|---:|---:|---:|---:|---:|---:|---:|")

        details = []
        for job in jobs:
            tag = f"{suite_name.replace('/', '_')}-{job['name']}"
            r60_base = run_paced(args.play, args.maps, job, args.out / f"{tag}-60-base", fps=60, switches=sw_nopace, checksum=30)
            r60_pace = run_paced(args.play, args.maps, job, args.out / f"{tag}-60-pace", fps=60, switches=sw_pace, checksum=30)
            r120_pace = run_paced(args.play, args.maps, job, args.out / f"{tag}-120-pace", fps=120, switches=sw_pace, checksum=60)
            r120_nopace = None
            if job["name"] in ("w27", "w30"):
                r120_nopace = run_paced(args.play, args.maps, job, args.out / f"{tag}-120-nopace", fps=120, switches=sw_nopace, checksum=0)

            ok60, msg60 = compare_checksums(r60_base, r60_pace, "60v60")
            ok120, msg120 = compare_checksums(r60_base, r120_pace, "60v120")
            if not ok60:
                failures.append(f"[{suite_name} {job['name']}] 60Hz dormant check failed: {msg60}")
            if not ok120:
                failures.append(f"[{suite_name} {job['name']}] 120Hz exactness check failed: {msg120}")
            if job["name"] in ("w27", "w30") and r120_pace["ratio_pct"] > args.max_ratio:
                failures.append(f"[{suite_name} {job['name']}] between/full ratio {r120_pace['ratio_pct']:.1f}% > {args.max_ratio:.1f}%")

            np120_str = f"{r120_nopace['cpu_ms_per_sim_sec']:.1f}" if r120_nopace else "-"
            print(
                f"| {job['name']} | {msg60} | {msg120} "
                f"| {r60_base['cpu_ms_per_sim_sec']:.1f} | {np120_str} | {r120_pace['cpu_ms_per_sim_sec']:.1f} "
                f"| {r120_pace['full_ms']:.3f} | {r120_pace['between_ms']:.3f} "
                f"| **{r120_pace['ratio_pct']:.1f}%** | {r120_pace['active_ratio_pct']:.1f}% |"
            )
            details.append((job["name"], r120_pace, r120_nopace))

        print(f"\n### Per-Frame FFrameCost Breakdown at 120 Hz ({suite_name})\n")
        for wname, r120, r120_np in details:
            print(f"- **{wname} full** ({r120['full_steps']} frames, mean={r120['full_ms']:.3f}ms, p99={r120['full_p99_ms']:.3f}ms): {fmt_per_frame(r120['full_parts_ms'], r120['full_steps'])}")
            print(f"- **{wname} between** ({r120['between_steps']} frames, mean={r120['between_ms']:.3f}ms, p99={r120['between_p99_ms']:.3f}ms): {fmt_per_frame(r120['between_parts_ms'], r120['between_steps'])}")
            if r120_np:
                saved = (1.0 - r120["cpu_ms_per_sim_sec"] / r120_np["cpu_ms_per_sim_sec"]) * 100.0
                print(f"  - vs 120 Hz unpaced: {r120_np['cpu_ms_per_sim_sec']:.1f} -> {r120['cpu_ms_per_sim_sec']:.1f} ms/sim-s (**{saved:+.1f}%**)")

    if failures:
        print("\n### FAILURES")
        for f in failures:
            print(f"- {f}")
        # Zoom into the first failing plain wave with checksum=1 around the divergence step to pinpoint exact first step & subsystems.
        fail_wave = next((j for j in jobs if any(f" {j['name']}]" in fl for fl in failures)), jobs[0])
        r60_z = run_paced(args.play, args.maps, fail_wave, args.out / "zoom-60", fps=60, switches="-NoPace", checksum=1)
        r120_z = run_paced(args.play, args.maps, fail_wave, args.out / "zoom-120", fps=120, switches="-Pace", checksum=2)
        rc = r60_z["checksums"]
        cc = r120_z["checksums"]
        names = ["Core", "Car", "Surfers", "Towers", "Loadout", "Rng"]
        print(f"\n### 1-Step Zoom ({fail_wave['name']} 60Hz vs 120Hz -Pace)")
        shown = 0
        for i in range(min(len(rc), len(cc))):
            if rc[i][2:7] != cc[i][2:7]:
                diffs = [n for n, a, b in zip(names, rc[i][2:8], cc[i][2:8]) if a != b]
                print(f"- step60={rc[i][0]} (step120={cc[i][0]}, t={rc[i][0]/60.0:.3f}s): diffs={','.join(diffs)}")
                shown += 1
                if shown >= 10:
                    break
        if shown == 0:
            print("- no diff in 1-step zoom")
        sys.exit(1)

    print("\nAll 60 Hz dormancy, 120 Hz exactness, and between-frame budget checks PASSED!")


if __name__ == "__main__":
    main()
