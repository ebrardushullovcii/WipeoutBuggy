#!/usr/bin/env python3
"""Plays rounds of the real game without Unreal and says how they went. docs/harness.md explains it.

  harness.py build                         compiles the game's code, about two minutes the first time
  harness.py run scenario.txt [...]        plays it and prints the results
  harness.py show scenario.txt             the results from last time, without playing
  harness.py draw scenario.txt             pictures from above, and a film you can scrub through
  harness.py real scenario.txt             the same start as files for the real game, to compare
  harness.py mixes --name v35 --minutes 30 thousands of different ways to play, and which of them win
  harness.py names enemies                 what enemies, towers, weapons and so on are called
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

import results
import scenario

HERE = Path(__file__).resolve().parent
REPO = scenario.REPO
BUILD = Path(os.environ.get("HARNESS_BUILD", HERE / "build"))
RUNS = Path(os.environ.get("HARNESS_RUNS", HERE / "runs"))


def maps():
    """The solid ground of the maps is too big for Git. It lies in the project's shared folder, and unpacked in harness/maps."""
    for p in (os.environ.get("HARNESS_MAPS"), HERE / "maps"):
        if p and Path(p).exists():
            return Path(p)
    return unpack()


def unpack():
    packed = Path(os.environ.get("HARNESS_PACKED", "/mnt/project-files/harness/maps/"))
    files = sorted(packed.glob("*.xz")) if packed.exists() else []
    if not files:
        raise scenario.Wrong("the solid ground of the maps is missing. docs/harness.md says where to get it")
    out = HERE / "maps"
    out.mkdir(exist_ok=True)
    print("Unpacking the maps, only this once", file=sys.stderr)
    for f in files:
        with open(out / f.stem, "wb") as to:
            subprocess.run(["xz", "-dc", str(f)], stdout=to, check=True)
    return out


def build(quiet=False):
    r = subprocess.run(["make", "-C", str(HERE), f"OUT={BUILD}", f"GAME={REPO}/Game/Source/WipeoutBuggy", f"-j{os.cpu_count() or 2}"], capture_output=True, text=True)
    if r.returncode:
        errors = [l for l in r.stderr.splitlines() if "error:" in l or "undefined" in l]
        print("\n".join(errors[:30] or r.stderr.splitlines()[-30:]))
        sys.exit("\nIt doesn't compile. When the game's code uses something of Unreal for the first time, the small engine in harness/engine has to learn it.")
    if not quiet:
        print(f"Ready: {BUILD / 'play'}")


def folder(path, job):
    """Rounds are kept as long as neither the scenario, the tables nor the game's code changes. So asking for more rounds only plays the new ones."""
    h = hashlib.sha256(json.dumps(job, sort_keys=True).encode())
    for f in sorted((REPO / "data").glob("*.csv")):
        h.update(f.read_bytes())
    if (BUILD / "play").exists():
        h.update((BUILD / "play").read_bytes())
    safe = "".join(c if c.isalnum() else "-" for c in job["name"])[:50].strip("-") or "x"
    return RUNS / Path(path).stem / f"{safe}-{h.hexdigest()[:10]}"


def play(path, s, rounds, first, workers, quiet=False):
    import threading

    todo = []
    for job in s["jobs"]:
        out = folder(path, job)
        out.mkdir(parents=True, exist_ok=True)
        seeds = [i for i in range(first, first + rounds) if not (out / f"{i}.json").exists()]
        todo.append((job, out, seeds))
    pending = [(job, out, seeds) for job, out, seeds in todo if seeds]
    whole, done, start = sum(len(x[2]) for x in pending), 0, time.time()
    lock = threading.Lock()

    def step():
        nonlocal done
        with lock:
            done += 1
            if not quiet and sys.stderr.isatty():
                print(f"\r{done} of {whole} rounds, {done / max(time.time() - start, 0.1) * 60:.0f} a minute ", end="", file=sys.stderr)

    def run_one(job, out, seeds, job_workers):
        if "race" in job:
            import race
            race.play(job, out, seeds, job_workers, sys.modules[__name__], step)
            return
        f = out / "job.json"
        f.write_text(json.dumps({**job, "seeds": seeds, "workers": job_workers}), encoding="utf-8")
        p = subprocess.Popen([str(BUILD / "play"), "job", str(REPO), str(maps()), str(f), str(out)], stdout=subprocess.PIPE, text=True)
        for _ in p.stdout:
            step()
        if p.wait() not in (0, 1):
            raise RuntimeError(f"The rounds of '{job['name']}' couldn't start")

    unique_outs = len({out for _, out, _ in pending}) == len(pending)
    if len(pending) <= 1 or workers <= 1 or not unique_outs:
        for job, out, seeds in pending:
            try:
                run_one(job, out, seeds, min(len(seeds), workers))
            except RuntimeError as e:
                sys.exit(str(e))
    else:
        # Overlap variants within the total worker budget so small variants (e.g. 2 seeds on 4 cores)
        # and tail stragglers do not leave cores idle.
        cap = max(1, workers // 2) if workers >= 4 and len(pending) >= 2 else workers
        cond = threading.Condition()
        free = workers
        errors = []

        def worker_fn(job, out, seeds, slots):
            nonlocal free
            try:
                run_one(job, out, seeds, slots)
            except Exception as e:
                with cond:
                    errors.append(e)
            finally:
                with cond:
                    free += slots
                    cond.notify_all()

        threads = []
        for job, out, seeds in pending:
            slots = min(len(seeds), cap)
            with cond:
                while free < slots and not errors:
                    cond.wait()
                if errors:
                    break
                free -= slots
            t = threading.Thread(target=worker_fn, args=(job, out, seeds, slots))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()
        if errors:
            sys.exit(str(errors[0]))
    if whole and not quiet:
        print(f"\r{whole} rounds in {time.time() - start:.0f} s, {whole / (time.time() - start) * 60:.0f} a minute", file=sys.stderr)


def load(path, s, rounds, first):
    out = []
    for job in s["jobs"]:
        f = folder(path, job)
        rows = [json.loads(p.read_text(encoding="utf-8")) for i in range(first, first + rounds) if (p := f / f"{i}.json").exists()]
        out.append((job, rows))
    return out


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "random":
        import random_player
        sys.exit(random_player.main(sys.argv[2:], sys.modules[__name__]))
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["build", "run", "show", "draw", "real", "mixes", "names", "saves", "mechanics", "random"])
    a.add_argument("files", nargs="*")
    a.add_argument("-n", "--rounds", type=int, help="how many rounds for each variant, instead of what the file says")
    a.add_argument("-j", "--workers", type=int, default=os.cpu_count() or 2)
    a.add_argument("--seed", type=int, help="the first seed")
    a.add_argument("--fps", type=float, help="pictures a second, instead of 60")
    a.add_argument("--frames", type=str, help="uneven frame times, e.g. 'jitter 8-25, spike 50-250 every 4, pause 3 at 15'")
    a.add_argument("-w", "--waves", action="store_true", help="also wave by wave")
    a.add_argument("--json", metavar="FILE", help="the numbers as a file")
    a.add_argument("--results", nargs="+", metavar="FILE", help="real: reports from the real game to compare with")
    m = a.add_argument_group("mixes")
    m.add_argument("--name", default="now", help="one name for each version of the numbers")
    m.add_argument("--data", type=Path, help="a folder with other tables than the ones in data/")
    m.add_argument("--minutes", type=float, default=30)
    m.add_argument("--part", default="1/1", help="2/4 plays the second quarter, for one of four computers")
    m.add_argument("--check", type=int, default=0, metavar="N", help="plays N of the rounds again with the game's own code")
    m.add_argument("--again", type=int, default=0, metavar="N", help="plays the N best and N worst mixes again with the game's own code")
    m.add_argument("--every", type=int, default=0, metavar="N", help="every tower alone and beside three others, N times on every map, with the game's own code")
    m.add_argument("--only", metavar="PLAYERS", help="only some kinds of players, like good,turned,anywhere,average,random")
    m.add_argument("--level", choices=("Easy", "Medium", "Hard"), help="only this difficulty")
    m.add_argument("--garage", type=int, default=0, help="how far the garage is in exact rounds: 0 for a new car, 1 for about 60%% of the upgrades")
    m.add_argument("--report", action="store_true", help="only counts what's there")
    o = a.parse_args()
    try:
        if o.what == "build":
            return build()
        if o.what == "names":
            t = scenario.Tables()
            for n in o.files or ["enemies", "towers", "weapons", "effects", "super_weapons", "cars", "drivers", "difficulties", "maps"]:
                print(f"{n}: {', '.join(t.names(n))}")
            return
        if o.what == "mixes":
            import mixes
            return mixes.main(o, sys.modules[__name__])
        if not (BUILD / "play").exists():
            build(True)
        if o.what == "saves":
            r = subprocess.run([str(BUILD / "play"), "saves", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "mechanics":
            r = subprocess.run([str(BUILD / "play"), "mechanics", str(REPO), str(maps())])
            sys.exit(r.returncode)
        every = {}
        for f in o.files:
            s = scenario.read(f)
            if o.fps is not None:
                if o.fps <= 0:
                    raise scenario.Wrong("fps must be above 0")
                for job in s["jobs"]:
                    job["fps"] = o.fps
            if o.frames is not None:
                checked = scenario.check_frames(o.frames)
                for job in s["jobs"]:
                    job["frames"] = checked
            n, first = o.rounds or s["rounds"], o.seed or s["seed"]
            if o.what in ("draw", "real") and any("race" in job for job in s["jobs"]):
                raise scenario.Wrong("pictures and the comparison with the real game only work for rounds, not for races yet")
            if o.what == "draw":
                import draw
                draw.scenario(f, s, n, first, o, sys.modules[__name__])
                continue
            if o.what == "real":
                import real
                real.scenario(f, s, n, first, o, sys.modules[__name__])
                continue
            if o.what == "run":
                play(f, s, n, first, o.workers)
            got = load(f, s, n, first)
            if any("race" in job for job in s["jobs"]):
                import race
                every[s["title"]] = race.show(s, got)
                continue
            every[s["title"]] = results.show(s, got, o.waves)
        if o.json:
            Path(o.json).write_text(json.dumps(every, indent=1), encoding="utf-8")
    except scenario.Wrong as e:
        sys.exit(f"{e}")


if __name__ == "__main__":
    main()
