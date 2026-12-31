"""Play fresh defense jobs, report work per world step and check every result against a baseline."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import statistics
import subprocess

import harness
import scenario


def read_result(path):
    result = json.loads(path.read_text())
    result.pop("took", None)
    if not result.get("checksums") or result.get("result") in ("crashed", "couldn't start"):
        raise ValueError(f"{path} has no playable round")
    return result


def compare(path, old):
    actual, expected = read_result(path), read_result(old)
    if actual == expected:
        return
    for now, then in zip(actual["checksums"], expected["checksums"]):
        if now != then:
            raise ValueError(f"{path} first changed at step {now[0]}")
    changed = sorted(k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k))
    raise ValueError(f"{path} changed fields {changed}")


def report(path):
    with Path(str(path) + ".csv").open() as f:
        reader = csv.DictReader(f)
        unit = reader.fieldnames[1]
        rows = [{k: int(v) for k, v in row.items()} for row in reader]
    costs = sorted(r[unit] for r in rows)
    if not costs or not costs[0]:
        raise ValueError(f"{path} missing {unit}")
    worst = max(rows, key=lambda r: r[unit])
    p99 = costs[math.ceil(len(costs) * .99) - 1]
    peak = max(rows, key=lambda r: r["alive"])
    print(f"{path.parent.name}/{path.stem} peak {peak['alive']} surfers, {peak['towers']} towers, "
          f"{peak['weapons']} weapons. {unit} mean {statistics.mean(costs):.0f}, "
          f"p99 {p99}, max {costs[-1]} at step {worst['step']}")
    for field in ("wave", "boss", "opened", "merged"):
        rises = [b[unit] for a, b in zip(rows, rows[1:]) if b[field] > a[field]]
        if rises:
            print(f"  {field} increased {len(rises)} times, max {max(rises)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--against", type=Path)
    parser.add_argument("--play", type=Path, default=harness.BUILD / "play")
    parser.add_argument("--scenario", type=Path, default=harness.HERE / "scenarios/late-crowd.txt")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1])
    opt = parser.parse_args()
    jobs = scenario.read(opt.scenario)["jobs"]
    maps = harness.maps()
    opt.out.mkdir(parents=True)
    for index, job in enumerate(jobs):
        folder = opt.out / f"{index}-{job['map']}"
        folder.mkdir()
        job.update(workers=1, seeds=opt.seeds, checksum=1)
        file = folder / "job.json"
        file.write_text(json.dumps(job))
        subprocess.run([opt.play, "job", harness.REPO, maps, file, folder],
                       env=dict(os.environ, HARNESS_STEP_COST="1", HARNESS_NO_FORK="0"), check=True)
        for seed in opt.seeds:
            path = folder / f"{seed}.json"
            result = read_result(path)
            if result.get("notes"):
                print(result["notes"])
            if opt.against:
                compare(path, opt.against / folder.name / path.name)
            report(path)
    if opt.against:
        print("All checksums and result fields match except elapsed time, which was excluded.")


if __name__ == "__main__":
    main()
