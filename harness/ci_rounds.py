"""Play slices of both scenarios and check the actual seeds returned by the game."""
import json
import sys
from pathlib import Path

import harness
import results
import scenario
from worker_limits import default_workers

SCENARIOS = ("first-look", "against-unreal", "goal-version-13")
PARTS = 4


def seeds_for(s, part):
    if not 1 <= part <= PARTS:
        raise ValueError("Invalid part")
    first, n = s["seed"], s["rounds"]
    return range(first + n * (part - 1) // PARTS, first + n * part // PARTS)


def play_scenario(path, s, part):
    variants = {}
    for job in s["jobs"]:
        name = job["name"]
        if name in variants:
            raise ValueError(f"{s['title']}: duplicate variant name {name!r}")
        # Even an empty slice must account for every variant during collection.
        variants[name] = []
    seeds = seeds_for(s, part)
    if seeds:
        harness.play(path, s, len(seeds), seeds.start, default_workers())
        for job, rows in harness.load(path, s, len(seeds), seeds.start):
            variants[job["name"]] = rows
    return variants


def play(part):
    played = {}
    for name in SCENARIOS:
        path = harness.HERE / "scenarios" / (name + ".txt")
        played[name] = play_scenario(path, scenario.read(path), part)
    Path(f"rounds-{part}.json").write_text(json.dumps(played), encoding="utf-8")


def combine(s, parts):
    # Compare with the full, unsplit scenario. Equal counts alone miss a repeated seed.
    expected = list(range(s["seed"], s["seed"] + s["rounds"]))
    for job in s["jobs"]:
        name = job["name"]
        rows = [row for part in parts for row in part[name]]
        if [row["seed"] for row in rows] != expected:
            raise ValueError(f"{s['title']} / {name}: expected seeds {expected}, got {[r['seed'] for r in rows]}")
        # The summary drops the text before the first colon. Before a wave starts
        # that can be the warning itself, so check the original messages too.
        for row in rows:
            for note in row.get("notes", []):
                if "missing-asset:" in note:
                    raise ValueError(f"{s['title']} / {name}, seed {row['seed']}: {note}")
        yield job, rows


def collect():
    parts = [json.loads(Path(f"rounds-{i}.json").read_text(encoding="utf-8")) for i in range(1, PARTS + 1)]
    for name in SCENARIOS:
        s = scenario.read(harness.HERE / "scenarios" / (name + ".txt"))
        got = list(combine(s, [p[name] for p in parts]))
        report = {s["title"]: results.show(s, got)}
        Path(name + ".json").write_text(json.dumps(report), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        play(int(sys.argv[1]))
