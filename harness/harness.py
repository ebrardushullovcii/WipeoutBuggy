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
import argparse, hashlib, json, os, subprocess, sys, threading, time
from pathlib import Path

from worker_limits import default_workers

import problem_zip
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
    r = subprocess.run(["make", "-C", str(HERE), f"OUT={BUILD}", f"GAME={REPO}/Game/Source/WipeoutBuggy", f"-j{default_workers('HARNESS_BUILD_JOBS')}"], capture_output=True, text=True)
    if r.returncode:
        errors = [l for l in r.stderr.splitlines() if "error:" in l or "undefined" in l]
        print("\n".join(errors[:30] or r.stderr.splitlines()[-30:]))
        sys.exit("\nIt doesn't compile. When the game's code uses something of Unreal for the first time, the small engine in harness/engine has to learn it.")
    if not quiet:
        print(f"Ready: {BUILD / 'play'}")


CACHE_ENV = ("HARNESS_FPS", "HARNESS_FRAMES", "HARNESS_SWITCHES", "HARNESS_CHECKSUM")
_BIG_DIGESTS = {}


def _file_digest(p):
    st = p.stat()
    if st.st_size >= 2 * 1024 * 1024:
        sig = (str(p), st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
        hit = _BIG_DIGESTS.get(sig)
        if hit is not None:
            return hit
        with p.open("rb") as f:
            d = hashlib.file_digest(f, "sha256").digest()
        _BIG_DIGESTS[sig] = d
        return d
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").digest()


def _append_file(inputs, tag, p):
    inputs.extend(f"\0{tag}\0".encode())
    if p.is_file():
        inputs.extend(b"1")
        inputs.extend(_file_digest(p))
    else:
        inputs.extend(b"0")


def _map_dir():
    for p in (os.environ.get("HARNESS_MAPS"), HERE / "maps"):
        if p and Path(p).exists():
            return Path(p)
    return None


def _folder_inputs(map_name):
    """The bytes after the job in the cache key, in their original order."""
    inputs = bytearray()
    for var in CACHE_ENV:
        inputs.extend(f"\0env:{var}={os.environ.get(var, '')}\0".encode())
    for f in sorted((REPO / "data").glob("*.csv")):
        _append_file(inputs, f"data/{f.name}", f)
    config_dir = REPO / "Game" / "Config"
    if config_dir.is_dir():
        for f in sorted(config_dir.glob("Default*.ini")):
            _append_file(inputs, f"config/{f.name}", f)
    content_data = REPO / "Game" / "Content" / "Data"
    if content_data.is_dir():
        for f in sorted(content_data.glob("*.json")):
            _append_file(inputs, f"content-data/{f.name}", f)
    art_dir = HERE / "art"
    if art_dir.is_dir():
        for f in sorted(art_dir.glob("*.json")):
            _append_file(inputs, f"art/{f.name}", f)
    md = _map_dir()
    if map_name and md is not None:
        for ext in (".bin", ".json"):
            _append_file(inputs, f"map/{map_name}{ext}", md / f"{map_name}{ext}")
    _append_file(inputs, "bin/play", BUILD / "play")
    return inputs


def folder(path, job, inputs_by_map=None):
    """Keep rounds until the job or one of its inputs changes."""
    # Only share inputs within one play or load. The next call must see file and env changes.
    map_name = job.get("race") or job.get("map")
    if inputs_by_map is None:
        inputs_by_map = {}
    if map_name not in inputs_by_map:
        inputs_by_map[map_name] = _folder_inputs(map_name)
    h = hashlib.sha256(json.dumps(job, sort_keys=True).encode())
    h.update(inputs_by_map[map_name])
    safe = "".join(c if c.isalnum() else "-" for c in job["name"])[:50].strip("-") or "x"
    return RUNS / Path(path).stem / f"{safe}-{h.hexdigest()[:10]}"


def play(path, s, rounds, first, workers, quiet=False):
    maps()
    todo = []
    inputs_by_map = {}
    for job in s["jobs"]:
        out = folder(path, job, inputs_by_map)
        out.mkdir(parents=True, exist_ok=True)
        seeds = [i for i in range(first, first + rounds) if not (out / f"{i}.json").exists()]
        todo.append((job, out, seeds))
    whole, done, start, lock = sum(len(x[2]) for x in todo), 0, time.time(), threading.Lock()

    def step():
        nonlocal done
        with lock:
            done += 1
            if not quiet and sys.stderr.isatty():
                print(f"\r{done} of {whole} rounds, {done / max(time.time() - start, 0.1) * 60:.0f} a minute ", end="", file=sys.stderr)

    for job, out, seeds in todo:
        if not seeds:
            continue
        if "race" in job:
            import race
            race.play(job, out, seeds, workers, sys.modules[__name__], step)
            continue
        f = out / "job.json"
        f.write_text(json.dumps({**job, "seeds": seeds, "workers": workers}), encoding="utf-8")
        p = subprocess.Popen([str(BUILD / "play"), "job", str(REPO), str(maps()), str(f), str(out)], stdout=subprocess.PIPE, text=True)
        for line in p.stdout:
            step()
        if p.wait() not in (0, 1):
            sys.exit(f"The rounds of '{job['name']}' couldn't start")
    if whole and not quiet:
        print(f"\r{whole} rounds in {time.time() - start:.0f} s, {whole / (time.time() - start) * 60:.0f} a minute", file=sys.stderr)


def load(path, s, rounds, first):
    out = []
    inputs_by_map = {}
    for job in s["jobs"]:
        f = folder(path, job, inputs_by_map)
        rows = [json.loads(p.read_text(encoding="utf-8")) for i in range(first, first + rounds) if (p := f / f"{i}.json").exists()]
        out.append((job, rows))
    return out


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "random":
        import random_player
        sys.exit(random_player.main(sys.argv[2:], sys.modules[__name__]))
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["build", "run", "show", "draw", "real", "mixes", "names", "saves", "mechanics", "risk", "gaps", "firsthour", "trophies", "problemzip", "flyers", "loot", "chests", "specials", "heights", "surprises", "random"])
    a.add_argument("files", nargs="*")
    a.add_argument("-n", "--rounds", type=int, help="how many rounds for each variant, instead of what the file says")
    a.add_argument("-j", "--workers", type=int, default=default_workers())
    a.add_argument("--seed", type=int, help="the first seed")
    a.add_argument("--fps", type=float, help="pictures a second, instead of 60")
    a.add_argument("--frames", type=str, help="uneven frame times, e.g. 'jitter 8-25, spike 50-250 every 4, pause 3 at 15'")
    a.add_argument("--checksum", type=int, metavar="N", help="record a state checksum every N steps into each round's JSON (0 is off)")
    a.add_argument("-w", "--waves", action="store_true", help="also wave by wave")
    a.add_argument("--json", metavar="FILE", help="the numbers as a file")
    a.add_argument("--results", nargs="+", metavar="FILE", help="real: reports from the real game to compare with")
    a.add_argument("--together", action="store_true", help="real: one start of the game for all variants that share their tables, robot and time")
    a.add_argument("--find", action="store_true", help="chests: look for the nearest better place for each spot that fails")
    a.add_argument("--write", action="store_true", help="chests: note in data/loot-checked.json what passed")
    m = a.add_argument_group("mixes")
    m.add_argument("--name", default="now", help="one name for each version of the numbers")
    m.add_argument("--data", type=Path, help="a folder with other tables than the ones in data/")
    m.add_argument("--minutes", type=float, default=30)
    m.add_argument("--part", default="1/1", help="2/4 plays the second quarter, for one of four computers. With run: the second quarter of the variants")
    m.add_argument("--check", type=int, default=0, metavar="N", help="plays N of the rounds again with the game's own code")
    m.add_argument("--again", type=int, default=0, metavar="N", help="plays the N best and N worst mixes again with the game's own code")
    m.add_argument("--every", type=int, default=0, metavar="N", help="every tower alone and beside three others, N times on every map, with the game's own code")
    m.add_argument("--only", metavar="PLAYERS", help="only some kinds of players, like good,turned,anywhere,average,random")
    m.add_argument("--level", choices=("Easy", "Medium", "Hard"), help="only this difficulty")
    m.add_argument("--garage", type=int, default=0, help="how far the garage is in exact rounds: 0 for a new car, 1 for about 60%% of the upgrades")
    m.add_argument("--report", action="store_true", help="only counts what's there")
    m.add_argument("--fresh", action="store_true", help="move aside old rounds from another build/fingerprint and start fresh")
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
        if o.what == "flyers":
            r = subprocess.run([str(BUILD / "play"), "flyers", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "loot":
            r = subprocess.run([str(BUILD / "play"), "loot", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "chests":
            import chests
            sys.exit(chests.main(sys.modules[__name__], o.files, o.find, o.write, o.workers))
        if o.what == "specials":
            r = subprocess.run([str(BUILD / "play"), "specials", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "heights":
            r = subprocess.run([str(BUILD / "play"), "heights", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "surprises":
            r = subprocess.run([str(BUILD / "play"), "surprises", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "problemzip":
            sys.exit(problem_zip.test(BUILD / "play"))
        if o.what == "firsthour":
            r = subprocess.run([str(BUILD / "play"), "firsthour", str(REPO), str(maps())])
            sys.exit(r.returncode)
        if o.what == "trophies":
            sys.exit(subprocess.run([str(BUILD / "play"), "trophies", str(REPO), *(o.files[:1])]).returncode)
        if o.what == "risk":
            r = subprocess.run([str(BUILD / "play"), "risk", str(REPO), str(maps()), *o.files])
            sys.exit(r.returncode)
        if o.what == "gaps":
            r = subprocess.run([str(BUILD / "play"), "gaps", str(REPO), str(maps()), *o.files])
            sys.exit(r.returncode)
        every = {}
        for f in o.files:
            s = scenario.read(f)
            if o.what == "run" and o.part != "1/1":
                # One of several machines plays only its share of the variants. Their seeds stay the same.
                try:
                    k, m = (int(x) for x in o.part.split("/"))
                except ValueError:
                    raise scenario.Wrong("--part is written like 2/4")
                if not 1 <= k <= m:
                    raise scenario.Wrong("--part is written like 2/4, with the first number from 1 to the second")
                s["jobs"] = [job for i, job in enumerate(s["jobs"]) if i % m == k - 1]
                if not s["jobs"]:
                    raise scenario.Wrong(f"{f} has fewer variants than parts, so part {o.part} is empty")
            if o.fps is not None:
                if o.fps <= 0:
                    raise scenario.Wrong("fps must be above 0")
                for job in s["jobs"]:
                    job["fps"] = o.fps
            if o.frames is not None:
                checked = scenario.check_frames(o.frames)
                for job in s["jobs"]:
                    job["frames"] = checked
            if o.checksum is not None:
                if o.checksum < 0:
                    raise scenario.Wrong("checksum must be 0 or above")
                for job in s["jobs"]:
                    if o.checksum > 0:
                        job["checksum"] = o.checksum
                    else:
                        job.pop("checksum", None)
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
