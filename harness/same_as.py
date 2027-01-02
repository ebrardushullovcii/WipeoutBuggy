"""Does this build play exactly like another one? For a branch that must not change rounds or races.

  python3 harness/same_as.py ../other-checkout harness/scenarios/first-look.txt [...] [--seeds 2] [--maps folder]

Both checkouts need a build (harness/build/play). Each plays with its own data. Every round is compared by a checksum every 30 steps, and the first step that differs is named with what differs.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenario  # noqa: E402

PARTS = ["round", "car", "surfers", "towers", "loadout"]


def play(program, repo, job, seed, maps, folder):
    folder.mkdir(parents=True)
    (folder / "job.json").write_text(json.dumps({**job, "workers": 1, "seeds": [seed], "checksum": 30}))
    env = {**os.environ, "HARNESS_CHECKSUM_DETAIL": "1", "HARNESS_NO_FORK": "1"}
    done = subprocess.run([str(program), "job", str(repo), str(maps), str(folder / "job.json"), str(folder)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    file = folder / f"{seed}.json"
    return json.loads(file.read_text()) if done.returncode == 0 and file.exists() else {"error": f"exit {done.returncode}: {done.stderr[-300:]}"}


def race(program, repo, job, seed, maps, folder):
    folder.mkdir(parents=True)
    env = {**os.environ, "HARNESS_SAVED": str(folder), "HARNESS_SECONDS": "900", "HARNESS_LOG": "1", "HARNESS_SEEDS": str(seed), "HARNESS_AT_ONCE": "1", "HARNESS_CHECKSUM": "30"}
    done = subprocess.run([str(program), str(repo), str(maps), job["race"], *job["switches"].split(), "-RaceTag=race"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    sums = folder / str(seed) / "checksums.json"
    return {"checksums": json.loads(sums.read_text())} if sums.exists() else {"error": f"exit {done.returncode}: {done.stderr[-300:]}"}


def differs(a, b):
    """Nothing when both are the same, otherwise where they part."""
    for one in (a, b):
        if "error" in one:
            return one["error"]
    x, y = a.get("checksums", []), b.get("checksums", [])
    if not x:
        return "no checksums"
    for p, q in zip(x, y):
        if p[1:] != q[1:]:
            return f"step {p[0]}: " + (", ".join(n for n, i, j in zip(PARTS, p[2:7], q[2:7]) if i != j) or "checksum")
    if len(x) != len(y):
        return f"{len(x)} checksums against {len(y)}"
    return next((f"{k}: {a.get(k)} against {b.get(k)}" for k in ("result", "kills", "tank") if a.get(k) != b.get(k)), "")


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("other", type=Path)
    ask.add_argument("scenarios", nargs="+")
    ask.add_argument("--seeds", type=int, default=1)
    ask.add_argument("--maps", type=Path, default=Path(os.environ.get("HARNESS_MAPS", HERE / "maps")))
    ask.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    want = ask.parse_args()
    runs = [(Path(s).stem, job, seed) for s in want.scenarios for job in scenario.read(s)["jobs"] for seed in range(1, want.seeds + 1)]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(want.workers) as pool:
        # Copies, so a build can go on beside it.
        both = [(n, r, shutil.copy2(r / "harness/build/play", Path(tmp, n))) for n, r in (("other", want.other.resolve()), ("this", HERE.parent))]

        def one(i):
            _, job, seed = runs[i]
            return [(race if "race" in job else play)(p, r, job, seed, want.maps.resolve(), Path(tmp, str(i), n)) for n, r, p in both]
        bad = 0
        for (name, job, seed), (a, b) in zip(runs, pool.map(one, range(len(runs)))):
            why = differs(a, b)
            bad += bool(why)
            print(f"{'DIFF' if why else 'same'}  {name}, {job['name']}, seed {seed}: {why or str(len(a['checksums'])) + ' checksums' + (f", {a['kills']} beaten" if 'kills' in a else '')}", flush=True)
    print(f"{len(runs) - bad} of {len(runs)} the same")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
