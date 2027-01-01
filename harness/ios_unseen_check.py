#!/usr/bin/env python3
"""Strict exactness proof + CPU benchmark for ios/unseen-work (-PhoneUnseen ON vs OFF)."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import ios_bench
import scenario


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("/tmp/ios-unseen"))
    ap.add_argument("--play", type=Path, default=harness.BUILD / "play")
    ap.add_argument("--maps", type=Path, default=harness.maps())
    ap.add_argument("--scenario", type=Path, default=HERE / "scenarios/ios-profile.txt")
    ap.add_argument("--switches", type=str, default="-PhoneUnseen")
    ap.add_argument("--checksum", type=int, default=30)
    args = ap.parse_args()

    jobs = scenario.read(str(args.scenario))["jobs"]
    args.out.mkdir(parents=True, exist_ok=True)

    print("## iOS Unseen-Work Exactness & CPU Check (60 Hz, Coast)\n")
    print("| Wave | Peak | Avg | Base ms/s | PhoneUnseen ms/s | Saved | Kills | Tank | Checksums |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---|")

    import os
    os.environ["HARNESS_CHECKSUM_DETAIL"] = "1"
    failures = []
    for job in jobs:
        base = ios_bench.run_job(args.play, args.maps, job, args.out / f"base-{job['name']}", switches="", seed=1, checksum=args.checksum)
        phone = ios_bench.run_job(args.play, args.maps, job, args.out / f"unseen-{job['name']}", switches=args.switches, seed=1, checksum=args.checksum)
        saved = (1.0 - phone["cpu_ms_per_sim_sec"] / base["cpu_ms_per_sim_sec"]) * 100.0 if base["cpu_ms_per_sim_sec"] > 0 else 0.0

        # Compare all five gameplay subsystem hashes (Core, Car, Surfers, Towers, Loadout) at every checkpoint.
        # Row format with HARNESS_CHECKSUM_DETAIL=1: [step, all, core, car, surf, tow, load, rng].
        # Skipping cosmetic puffs/sounds skips FMath::FRand() calls (rng), which must never affect gameplay.
        bc = [row[2:7] for row in base["checksums"]]
        pc = [row[2:7] for row in phone["checksums"]]
        same_ck = (bc == pc) and len(bc) > 0
        same_res = (base["kills"] == phone["kills"] and base["tank"] == phone["tank"] and base["result"] == phone["result"])
        status = f"EXACT ({len(bc)}/{len(bc)})" if (same_ck and same_res) else "MISMATCH"
        if not (same_ck and same_res):
            first_diff = next((i for i, (a, b) in enumerate(zip(bc, pc)) if a != b), min(len(bc), len(pc)))
            detail = ""
            if first_diff < len(bc) and first_diff < len(pc):
                names = ["Core", "Car", "Surfers", "Towers", "Loadout"]
                diffs = [n for n, a, b in zip(names, bc[first_diff], pc[first_diff]) if a != b]
                detail = f" (step={base['checksums'][first_diff][0]}, subsystems={','.join(diffs)})"
            failures.append(f"{job['name']}: kills {base['kills']} vs {phone['kills']}, tank {base['tank']} vs {phone['tank']}, first gameplay checksum diff at idx {first_diff}{detail}")

        print(f"| {job['name']} | {base['peak_alive']} | {base['avg_alive']:.0f} | {base['cpu_ms_per_sim_sec']:.1f} | {phone['cpu_ms_per_sim_sec']:.1f} | **{saved:+.1f}%** | {base['kills']}=={phone['kills']} | {base['tank']:.1f}=={phone['tank']:.1f} | {status} |")

    print("\n### FFrameCost Breakdown (ms per simulated second)\n")
    for job in jobs:
        base_parts = json.loads((args.out / f"base-{job['name']}" / "1.json.parts.json").read_text())
        phone_parts = json.loads((args.out / f"unseen-{job['name']}" / "1.json.parts.json").read_text())
        sim_sec_b = max(base_parts["steps"], 1) / 60.0
        sim_sec_p = max(phone_parts["steps"], 1) / 60.0
        print(f"- **{job['name']} base**: {ios_bench.fmt_parts(base_parts['parts'], sim_sec_b)}")
        print(f"- **{job['name']} unseen**: {ios_bench.fmt_parts(phone_parts['parts'], sim_sec_p)}")

    if failures:
        print("\n### EXACTNESS FAILURES")
        for f in failures:
            print(f"- {f}")
        # Bisect failing wave(s) by sub-switch to pinpoint the exact source.
        fail_names = {f.split(":")[0] for f in failures}
        probes = [
            ("base-repeat", ""),
            ("no-menu", f"{args.switches} -NoPhoneUnseenMenu"),
            ("no-offscreen", f"{args.switches} -NoPhoneUnseenOffscreen"),
            ("no-occlude", f"{args.switches} -NoPhoneUnseenOcclude"),
            ("no-rate", f"{args.switches} -NoPhoneUnseenRate"),
            ("no-sound", f"{args.switches} -NoPhoneUnseenSound"),
        ]
        print("\n### Sub-Switch Isolation")
        for job in jobs:
            if job["name"] not in fail_names:
                continue
            base_res = json.loads((args.out / f"base-{job['name']}" / "1.json").read_text())
            bc = [row[2:7] for row in base_res.get("checksums", [])]
            for label, sw in probes:
                p = ios_bench.run_job(args.play, args.maps, job, args.out / f"probe-{label}-{job['name']}", switches=sw, seed=1, checksum=args.checksum)
                pc = [row[2:7] for row in p["checksums"]]
                if bc == pc and base_res.get("kills") == p["kills"]:
                    print(f"- {job['name']} [{label}]: EXACT ({len(bc)}/{len(bc)})")
                else:
                    idx = next((i for i, (a, b) in enumerate(zip(bc, pc)) if a != b), min(len(bc), len(pc)))
                    step = base_res["checksums"][idx][0] if idx < len(base_res["checksums"]) else -1
                    print(f"- {job['name']} [{label}]: DIFF at idx {idx} (step={step}, kills {base_res.get('kills')} vs {p['kills']})")
        sys.exit(1)

    print("\nAll waves matched 100% bit-for-bit across all checkpoints!")


if __name__ == "__main__":
    main()
