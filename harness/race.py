"""Whole races with the game's own race test: the player's stand-in against all rivals, one race for each seed."""
import json, os, shutil, statistics, subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import results
import scenario

RACERS = ("average", "careful", "good", "steady", "none")


def build(one, lines, name, tables):
    """The lines of one variant of a race, turned into a job."""
    track = one["race"]
    scenario.known(track, tables, "race_tracks")
    who = one.get("player", "average").strip()
    if who not in RACERS:
        raise scenario.Wrong(f"a race can be driven by {', '.join(RACERS)}, not '{who}'")
    switches = f"-RaceTest=1 -RacePlayer={who}"
    if "speed" in one:
        switches += f" -RaceCar={float(one['speed'])}"
    if "rivals" in one:
        switches += f" -RaceRivals={int(one['rivals'])}"
    for no, key, value in lines:
        if key == "set":
            tables.set(*scenario.split(value))
        elif key not in ("race", "player", "speed", "rivals", "name", "data", "rounds", "seed", "fps", "frames"):
            raise scenario.Wrong(f"line {no}: a race doesn't know '{key}'. It knows player, speed, rivals, set, data, rounds, seed, fps and frames")
    job = {"name": name, "race": track, "switches": switches, "files": tables.files()}
    if "fps" in one:
        fps = float(one["fps"])
        if fps <= 0:
            raise scenario.Wrong("fps must be above 0")
        job["fps"] = fps
    if "frames" in one:
        job["frames"] = scenario.check_frames(one["frames"])
    return job


def play(job, out, seeds, workers, tool, done):
    """Loads the track once and forks one clean child per seed before FStage::Open(), keeping every race independent."""
    data = out / "data"
    if job["files"]:
        shutil.copytree(tool.REPO / "data", data, dirs_exist_ok=True)
        for f, text in job["files"].items():
            (data / f).write_text(text, encoding="utf-8")
    spec = {
        "race": job["race"],
        "switches": job["switches"],
        "seeds": seeds,
        "workers": max(1, workers),
        "seconds": 900,
    }
    if job["files"]:
        spec["data_dir"] = str(data)
    if "fps" in job:
        spec["fps"] = job["fps"]
    extra_env = {"HARNESS_LOG": "1"}
    if "frames" in job:
        extra_env["HARNESS_FRAMES"] = str(job["frames"])
    job_file = out / "race-job.json"
    job_file.write_text(json.dumps(spec), encoding="utf-8")
    p = subprocess.Popen(
        [str(tool.BUILD / "play"), "race", str(tool.REPO), str(tool.maps()), str(job_file), str(out)],
        env={**os.environ, **extra_env},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    seen = set()
    for line in p.stdout:
        parts = line.strip().split()
        if not parts:
            continue
        seed = int(parts[0])
        seen.add(seed)
        saved = out / f"work-{seed}"
        f = saved / "RaceTests" / "race.json"
        row = {"seed": seed, "result": "crashed", "why": f"exit {parts[1] if len(parts) > 1 else '?'}"}
        if f.exists() and (races := json.loads(f.read_text(encoding="utf-8"))["races"]):
            row = {"seed": seed, "result": "raced", **races[0]}
        (out / f"{seed}.json").write_text(json.dumps(row), encoding="utf-8")
        shutil.rmtree(saved, ignore_errors=True)
        done()
    stderr = p.stderr.read()
    p.wait()
    for seed in seeds:
        if seed not in seen:
            saved = out / f"work-{seed}"
            (out / f"{seed}.json").write_text(json.dumps({"seed": seed, "result": "crashed", "why": stderr[-300:]}), encoding="utf-8")
            shutil.rmtree(saved, ignore_errors=True)
            done()


def show(s, got):
    print(f"\n{s['title']}\n{'=' * len(s['title'])}")
    all_ = [look(job, rows) for job, rows in got]
    for x in all_:
        one(x)
    for x in all_[1:]:
        compare(all_[0], x)
    return all_


def look(job, rows):
    fine = [r for r in rows if r["result"] == "raced"]
    out = {"name": job["name"], "rounds": len(fine), "broken": len(rows) - len(fine)}
    me = [next((x for x in r["racers"] if x["name"] == "You"), None) for r in fine]
    me = [x for x in me if x]
    out["places"] = [x["place"] for x in me]
    out["won"], out["win_rate"] = out["places"].count(1), results.share(out["places"].count(1), len(me))
    for key in ("time", "falls", "stuck", "wipeouts", "hits", "taken", "overtakes", "cuts"):
        v = [x[key] or 0 for x in me if key != "time" or x["time"]]
        out[key] = (results.mean(v), results.spread(v))
    out["best"] = results.mean(min(x["time"] for x in r["racers"] if x["time"]) for r in fine if any(x["time"] for x in r["racers"]))
    out["lead_changes"] = results.mean(r["lead_changes"] for r in fine)
    out["troubles"] = Counter()
    for r in fine:
        for x in r["racers"]:
            for t in x["troubles"]:
                what, _, where = t.partition(" at ")
                out["troubles"][f"{what} near {round(float(where.split()[0]) / 25) * 25} m"] += 1
    out["rivals"] = {}
    for n in {x["name"] for r in fine for x in r["racers"]} - {"You"}:
        out["rivals"][n] = statistics.mean(x["place"] for r in fine for x in r["racers"] if x["name"] == n)
    return out


def one(x):
    n = len(x["places"])
    print(f"\n{x['name']}: {x['rounds']} races" + (f", {x['broken']} broke off and don't count" if x["broken"] else ""))
    if n:
        p, lo, hi = x["win_rate"]
        print(f"  You won {x['won']} of {n}, {results.pct(p)}. The true rate is between {results.pct(lo)} and {results.pct(hi)}. On average place {results.mean(x['places']):.1f}, in the top three {results.pct(sum(v <= 3 for v in x['places']) / n)}")
        print(f"  {x['time'][0]:.1f} s, the winner took {x['best']:.1f} s. For each race {x['falls'][0]:.1f} falls, {x['stuck'][0]:.1f} times stuck, {x['wipeouts'][0]:.1f} wipeouts, {x['overtakes'][0]:.0f} overtakes, {x['cuts'][0]:.1f} shortcuts, hit others {x['hits'][0]:.0f} times and got hit {x['taken'][0]:.0f} times")
    if x["rounds"]:
        print(f"  The lead changed {x['lead_changes']:.1f} times. Rivals by place: " + ", ".join(f"{a} {v:.1f}" for a, v in sorted(x["rivals"].items(), key=lambda k: k[1])))
        print("  Trouble spots, everybody together: " + ", ".join(f"{t} ({k})" for t, k in x["troubles"].most_common(6)))


def compare(a, b):
    if not a["places"] or not b["places"]:
        return
    d, lo, hi = results.between(a["won"], len(a["places"]), b["won"], len(b["places"]))
    sure = "not chance" if lo > 0 or hi < 0 else "could be chance"
    t, wide = b["time"][0] - a["time"][0], (a["time"][1] ** 2 + b["time"][1] ** 2) ** 0.5
    print(f"\n{b['name']} against {a['name']}: wins {d * 100:+.0f} points, {sure} (from {lo * 100:+.0f} to {hi * 100:+.0f}). Time {t:+.1f} s, {'not chance' if abs(t) > wide else 'could be chance'}.")
