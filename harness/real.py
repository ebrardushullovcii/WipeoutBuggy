"""The same start in the real game: files that -RoundFrom= opens, and what both sides say in the end."""
import json, math, shutil
from pathlib import Path

import results

KEYS = (("seconds", "seconds"), ("tank", "tank left, %"), ("car", "car's health"), ("kills", "beaten"), ("peak", "most at once"), ("car_damage", "car's damage"), ("tower_damage", "towers' damage"), ("tank_lost", "tank lost"), ("car_lost", "car lost"), ("xp_earned", "XP earned"), ("chests", "chests"), ("speed", "speed, m/s"), ("air_percent", "in the air, %"), ("drift_percent", "drifting, %"), ("resets", "put back on the road"))


def scenario(path, s, rounds, first, o, tool):
    if o.results:
        return compare(path, s, rounds, first, o, tool)
    # The start of every seed, just before the first wave, with every tower exactly where it stands.
    want = {**s, "jobs": [{**j, "moments": True, "then": [x for x in j["then"] if x["do"] == "spawn"], "seconds": 0.05} for j in s["jobs"]]}
    tool.play(path, want, rounds, first, o.workers, True)
    out = tool.RUNS / Path(path).stem / "real"
    shutil.rmtree(out, ignore_errors=True)
    print("On a computer with Unreal, one line for each variant. Folders are as they are here, so change them there:\n")
    for i, (job, rows) in enumerate(tool.load(path, want, rounds, first), 1):
        folder = out / f"{i}"
        (folder / "moments").mkdir(parents=True)
        shutil.copytree(tool.REPO / "data", folder / "data")
        for f, text in job["files"].items():
            (folder / "data" / f).write_text(text, encoding="utf-8")
        for r in rows:
            for m in r.get("moments", [])[:1]:
                m["moment"].update(what="start", after=0.5)
                m["moment"].pop("car", None)
                (folder / "moments" / f"{r['seed']:05}.json").write_text(json.dumps({"version": 1, "round": m}), encoding="utf-8")
        skill = job["player"].get("skill")
        print(f"UnrealEditor-Cmd.exe WipeoutBuggy.uproject -game -windowed -ResX=640 -ResY=360 -RenderOffscreen -nosound -unattended -benchmark -UseFixedTimeStep -FPS=60 -RoundTest={job['style']}" + (f" -Skill={skill}" if skill is not None else "") + f" -RoundFrom={folder / 'moments'} -DataDir={folder / 'data'} -MomentView=above -RoundMoments -RoundTag=harness-{i}\n")
        for what in unlike(job):
            print(f"  Careful, {job['name']}: {what}")
    print(f"Then: harness.py real {path} --results harness-1.json harness-2.json ...")


def unlike(job):
    """What the real game can't do from a file, so the two sides would play something else."""
    if set(job["player"]) - {"skill"}:
        yield "the real robot only knows mixed, car, tower and skill. This player drives or builds differently"
    if [x for x in job["then"] if x["do"] != "spawn"]:
        yield "what happens in the middle of the round only happens here"
    if job.get("last_wave"):
        yield f"the real game plays on after wave {job['last_wave']}, so only compare rounds wave by wave"


def compare(path, s, rounds, first, o, tool):
    tool.play(path, s, rounds, first, o.workers)
    for (job, here), f in zip(tool.load(path, s, rounds, first), o.results):
        there = [r for r in json.loads(Path(f).read_text(encoding="utf-8"))["rounds"] if "kills" in r]
        beside(job["name"], here, there)


def beside(name, here, there):
    print(f"\n{name}: {len(here)} rounds here, {len(there)} in the real game")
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


def verdict(lo, hi):
    return "certainly different" if lo > 0 or hi < 0 else "could be chance"
