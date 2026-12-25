"""The same start in the real game: files that -RoundFrom= opens, and what both sides say in the end."""
import hashlib, json, math, shutil, subprocess, sys, time
from pathlib import Path

import results

FITS = "fits.json"

KEYS = (("seconds", "seconds"), ("tank", "tank left, %"), ("car", "car's health"), ("kills", "beaten"), ("peak", "most at once"), ("car_damage", "car's damage"), ("tower_damage", "towers' damage"), ("tank_lost", "tank lost"), ("car_lost", "car lost"), ("xp_earned", "XP earned"), ("chests", "chests"), ("speed", "speed, m/s"), ("air_percent", "in the air, %"), ("drift_percent", "drifting, %"), ("resets", "put back on the road"))


def scenario(path, s, rounds, first, o, tool):
    if o.results:
        return compare(path, s, rounds, first, o, tool)
    # The start of every seed, just before the first wave, with every tower exactly where it stands.
    want = {**s, "jobs": [{**j, "moments": True, "then": [x for x in j["then"] if x["do"] == "spawn"], "seconds": 0.05} for j in s["jobs"]]}
    tool.play(path, want, rounds, first, o.workers, True)
    out = tool.RUNS / Path(path).stem / "real"
    shutil.rmtree(out, ignore_errors=True)
    print("On a computer with Unreal, one line for each start of the game. Folders are as they are here, so change them there:\n")
    loaded = tool.load(path, want, rounds, first)
    made = version(tool.REPO)
    for g, members in enumerate(groups(s["jobs"], o.together), 1):
        folder, job = out / f"{g}", s["jobs"][members[0]]
        (folder / "moments").mkdir(parents=True)
        shutil.copytree(tool.REPO / "data", folder / "data")
        for f, text in job["files"].items():
            (folder / "data" / f).write_text(text, encoding="utf-8")
        stamp(folder, tool.REPO, job["files"])
        for i in members:
            placed = any(x["do"] == "place" for x in s["jobs"][i]["first"])
            for r in loaded[i][1]:
                for m in r.get("moments", [])[:1]:
                    m["moment"].update(what="start", after=0.5)
                    car = m["moment"].pop("car", None)
                    # Where the scenario put the car, it stands in the real game too. The real ground decides how high.
                    if placed and car:
                        m["moment"]["car"] = {"x": car["x"], "y": car["y"], "yaw": car.get("yaw", 0), "speed": 0}
                    (folder / "moments" / f"{i + 1:02}-{r['seed']:05}.json").write_text(json.dumps({"version": 1, "round": m}), encoding="utf-8")
        skill, seconds = job["player"].get("skill"), job.get("seconds")
        print(f"UnrealEditor-Cmd.exe WipeoutBuggy.uproject -game -windowed -ResX=640 -ResY=360 -RenderOffscreen -nosound -unattended -benchmark -UseFixedTimeStep -FPS=60 -RoundTest={job['style']}" + (f" -Skill={skill}" if skill is not None else "") + (f" -RoundSeconds={seconds:g}" if seconds else "") + f" -RoundFrom={folder / 'moments'} -DataDir={folder / 'data'} -MomentView=above -RoundMoments -RoundTag=harness-{g}")
        print(f"  plays {', '.join(s['jobs'][i]['name'] for i in members)}\n" if len(members) > 1 else "")
        for i in members:
            for what in unlike(s["jobs"][i]):
                print(f"  Careful, {s['jobs'][i]['name']}: {what}")
    print(f"Then: harness.py real {path}" + (" --together" if o.together else "") + " --results harness-1.json harness-2.json ...")
    print(f"\nThese files fit the game at {made}. A later version can read a table that these folders don't have, and then the game doesn't start.\nOn that version, this says what is missing and what changed, without a build: python3 harness/real.py {out}")


def mark(name, path):
    """A table's fingerprint. Line ends don't count, because Windows checks the same table out with other ones."""
    b = path.read_bytes()
    return hashlib.sha256(b.replace(b"\r\n", b"\n") if name.endswith((".csv", ".json")) else b).hexdigest()[:16]


def tables(folder):
    return {f.name: f for f in sorted(folder.iterdir()) if f.is_file() and f.suffix != ".md"}


def version(repo):
    """The commit the tables come from, in words. Changes in data/ that no commit has are said too, because nobody else has those."""
    def git(*a):
        try:
            r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
        except OSError:
            return None
        return r.stdout.strip() if r.returncode == 0 else None
    commit = git("rev-parse", "--short=8", "HEAD")
    if not commit:
        return "an unknown commit"
    return f"commit {commit}" + (", with changes in data/ that no commit has" if git("status", "--porcelain", "--", "data") else "")


def stamp(folder, repo, own):
    """Writes down which version's tables a folder of start files holds, so a later version can say what it lacks."""
    made = version(repo)
    (folder / FITS).write_text(json.dumps({"made_at": made, "day": time.strftime("%Y-%m-%d"), "own": sorted(own), "tables": {n: mark(n, f) for n, f in tables(repo / "data").items()}}, indent=1), encoding="utf-8")
    return made


def fits(folder, repo, add=False):
    """Does a folder of start files still fit the tables of this version? Says what is missing, what changed and what is no longer read.
    With add, tables the folder never had are copied in. Returns the lines to print and whether it fits now."""
    folder = Path(folder)
    now, have = tables(Path(repo) / "data"), tables(folder / "data")
    try:
        was = json.loads((folder / FITS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        was = None
    then = (was or {}).get("tables", {})
    says = [f"{folder}: made at {was['made_at']} on {was['day']}" if was else f"{folder}: has no {FITS}, so it was made before the export wrote one"]
    missing, changed, unsure = [], [], []
    for name, f in now.items():
        if name not in have:
            if add:
                shutil.copyfile(f, folder / "data" / name)
                says.append(f"  added {name} from data/")
            else:
                missing.append(name)
        elif name in then:
            if then[name] != mark(name, f):
                changed.append(name)
        elif mark(name, have[name]) != mark(name, f):
            # Without the note, a table that differs is either the scenario's own or an older one. Nobody can tell which.
            (unsure if not was else changed).append(name)
    gone = [n for n in have if n not in now]
    for name in missing:
        says.append(f"  MISSING {name}: this version reads it, and the game doesn't start without it")
    for name in changed:
        says.append(f"  CHANGED {name}: the folder has it as it was then")
    if unsure:
        says.append(f"  differs from data/: {', '.join(unsure)}. Each is the scenario's own or an older one, and without {FITS} nobody can tell which")
    if gone:
        says.append(f"  no longer in data/, which does no harm: {', '.join(gone)}")
    if changed:
        says.append("  So the two sides would not play the same tables. Make the files again at this version: harness.py real <scenario>")
    elif missing:
        says.append("  The real game won't start from this folder. Make the files again at this version: harness.py real <scenario>")
        says.append("  Or, if the missing tables only hold words, --add copies them in from data/ and no number changes.")
    elif unsure:
        says.append(f"  nothing is missing for this version, {version(repo)}. Whether those tables are older, only a new export can say")
    else:
        says.append(f"  fits this version, {version(repo)}: all {len(now)} files of data/" + (f", {len(was['own'])} of them the scenario's own" if was and was["own"] else ""))
    return says, not (missing or changed)


def main(args):
    """python3 harness/real.py [--add] <folder> ...   A folder is one start of the game, or the 'real' folder with all of them."""
    add, repo, good = "--add" in args, Path(__file__).resolve().parent.parent, True
    given = [Path(a) for a in args if a != "--add"]
    if not given:
        print(main.__doc__)
        return 2
    for g in given:
        each = [g] if (g / "data").is_dir() else sorted(d for d in g.iterdir() if (d / "data").is_dir()) if g.is_dir() else []
        if not each:
            print(f"{g}: no start files here. A start's folder has 'data' and 'moments' in it")
            good = False
        for folder in each:
            says, ok = fits(folder, repo, add)
            print("\n".join(says))
            good = good and ok
    return 0 if good else 1


def groups(jobs, together):
    """Which variants one start of the game can play: with --together all that share their tables, robot and time, otherwise each by itself."""
    if not together:
        return [[i] for i in range(len(jobs))]
    by = {}
    for i, j in enumerate(jobs):
        by.setdefault(json.dumps([j["files"], j["style"], j["player"].get("skill"), j.get("seconds")], sort_keys=True), []).append(i)
    return list(by.values())


def unlike(job):
    """What the real game can't do from a file, so the two sides would play something else."""
    if set(job["player"]) - {"skill"}:
        yield "the real robot only knows mixed, car, tower, idle and skill. This player drives or builds differently"
    if [x for x in job["then"] if x["do"] != "spawn"]:
        yield "what happens in the middle of the round only happens here"
    if [x for x in job["then"] if x["do"] == "spawn"]:
        # Not even a crowd dropped in at the start is in the start file: it only holds towers, weapons and the car.
        yield "crowds dropped in with 'enemies:' only come here. Put them into the wave with a 'wave' line"
    if any(x["do"] == "drop" and x.get("bare") for x in job["first"]):
        yield "a car kept without a weapon only exists here. The real game gives a start file with none the car's own at level 1"
    if job.get("last_wave") and not job.get("seconds"):
        yield f"the real game plays on after wave {job['last_wave']}, so only compare rounds wave by wave, or give the scenario 'seconds'"


def compare(path, s, rounds, first, o, tool):
    tool.play(path, s, rounds, first, o.workers)
    loaded = tool.load(path, s, rounds, first)
    there = [r for f in o.results for r in json.loads(Path(f).read_text(encoding="utf-8"))["rounds"] if "kills" in r]
    named = [r for r in there if len(r.get("from", "")) > 3 and r["from"][:2].isdigit() and r["from"][2] == "-"]
    if named:
        # Every round says which start file it came from, and the file's name starts with its variant's number.
        for i, (job, here) in enumerate(loaded, 1):
            beside(job["name"], here, [r for r in named if int(r["from"][:2]) == i])
        return
    # Reports from before the files had the variant's number: one report for each variant, in order.
    for (job, here), f in zip(loaded, o.results):
        beside(job["name"], here, [r for r in json.loads(Path(f).read_text(encoding="utf-8"))["rounds"] if "kills" in r])


def beside(name, here, there):
    print(f"\n{name}: {len(here)} rounds here, {len(there)} in the real game")
    if not there:
        print("  no round of this variant is in the reports")
        return
    print(f"{'':24}{'here':>12}{'real':>12}   difference")
    k1, k2 = sum(map(results.won, there)), sum(map(results.won, here))
    d, lo, hi = results.between(k1, len(there), k2, len(here))
    print(f"{'won':24}{results.pct(k2 / max(len(here), 1)):>12}{results.pct(k1 / max(len(there), 1)):>12}   {verdict(lo, hi)}")
    for key, text in KEYS:
        a, b = [r.get(key, 0) or 0 for r in here], [r.get(key, 0) or 0 for r in there]
        m1, m2 = results.mean(a), results.mean(b)
        off = math.hypot(results.spread(a), results.spread(b)) if len(b) > 1 else None
        if off is None:
            low, high = min(a, default=0), max(a, default=0)
            print(f"{text:24}{m1:12,.1f}{m2:12,.1f}   {'inside' if low <= m2 <= high else 'OUTSIDE'} what we see here ({low:,.0f} to {high:,.0f})")
        else:
            print(f"{text:24}{m1:12,.1f}{m2:12,.1f}   {m1 - m2:+,.1f}, {verdict(m1 - m2 - off, m1 - m2 + off)}")
    # Who did the damage: every weapon and every tower by itself.
    for key, word in (("damage_by", ""), ("tower_damage_by", "tower ")):
        for who in sorted({k for r in here + there for k in (r.get(key) or {})}):
            m1, m2 = results.mean([(r.get(key) or {}).get(who, 0) for r in here]), results.mean([(r.get(key) or {}).get(who, 0) for r in there]) if there else 0
            print(f"{'  ' + word + who:24}{m1:12,.1f}{m2:12,.1f}   {m1 - m2:+,.1f}" + (f", {(m1 / m2 - 1) * 100:+.0f}%" if m2 else ""))
    team(here, there)


TEAM = (("shirts", "shirts"), ("hits", "hits"), ("beaten", "beaten"), ("reach_seconds", "s in reach"), ("after_seconds", "s after one"), ("steps_refused", "steps refused"))


def team(here, there):
    """Tank Topps' team, where a round's report has it: the shirts, and how often the team got to somebody."""
    if not any(r.get("topps") for r in here + there):
        return
    for key, text in TEAM:
        a, b = [r["topps"].get(key, 0) for r in here if r.get("topps")], [r["topps"].get(key, 0) for r in there if r.get("topps")]
        print(f"{'  team: ' + text:24}{results.mean(a) if a else 0:12,.1f}" + (f"{results.mean(b):12,.1f}   {results.mean(a) - results.mean(b):+,.1f}" if b else f"{'-':>12}   the real game's report doesn't have it"))


def verdict(lo, hi):
    return "certainly different" if lo > 0 or hi < 0 else "could be chance"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
