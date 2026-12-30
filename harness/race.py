"""Whole races with the game's own race test: the player's stand-in against all rivals, one race for each seed."""
import json, os, shutil, statistics, subprocess
from collections import Counter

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
    if "garage" in one:
        # "new", "full", or how many garage points were spent on the buggy, always on the cheapest upgrade.
        what = one["garage"].strip()
        if what not in ("new", "full") and not what.isdigit():
            raise scenario.Wrong(f"in a race, garage is new, full or a number of points, not '{what}'")
        switches += f" -RaceGarage=Buggy:{what}"
    if "stand" in one:
        # After which share of the way, and for how many seconds: "stand: 0.5 25"
        where, seconds = one["stand"].split()
        switches += f" -RaceStandAt={float(where)}:{float(seconds)}"
    if "crash" in one:
        switches += f" -RaceCrashAt={float(one['crash'])}"
    if "boost" in one:
        if one["boost"].strip() not in ("full", "none"):
            raise scenario.Wrong(f"in a race, boost is full or none, not '{one['boost']}'")
        switches += " -RaceFullBoost" if one["boost"].strip() == "full" else " -RaceNoBoost"
    if "rams" in one:
        switches += f" -RaceRams={float(one['rams'])}"
    for no, key, value in lines:
        if key == "set":
            tables.set(*scenario.split(value))
        elif key not in ("race", "player", "speed", "garage", "rivals", "stand", "crash", "boost", "rams", "name", "data", "rounds", "seed", "fps", "frames", "checksum"):
            raise scenario.Wrong(f"line {no}: a race doesn't know '{key}'. It knows player, speed, garage, rivals, stand, crash, boost, rams, set, data, rounds, seed, fps, frames and checksum")
    job = {"name": name, "race": track, "switches": switches, "files": tables.files()}
    if "fps" in one:
        fps = float(one["fps"])
        if fps <= 0:
            raise scenario.Wrong("fps must be above 0")
        job["fps"] = fps
    if "frames" in one:
        job["frames"] = scenario.check_frames(one["frames"])
    if "checksum" in one:
        ck = int(one["checksum"])
        if ck < 0:
            raise scenario.Wrong("checksum must be 0 or above")
        if ck > 0:
            job["checksum"] = ck
    return job


def play(job, out, seeds, workers, tool, done):
    """Every race is a start of its own, because the test in the game keeps its dice between two races."""
    data = out / "data"
    if job["files"]:
        shutil.copytree(tool.REPO / "data", data, dirs_exist_ok=True)
        for f, text in job["files"].items():
            (data / f).write_text(text, encoding="utf-8")
    more = [f"-DataDir={data}"] if job["files"] else []
    extra_env = {}
    if "fps" in job:
        extra_env["HARNESS_FPS"] = str(job["fps"])
    if "frames" in job:
        extra_env["HARNESS_FRAMES"] = str(job["frames"])
    if "checksum" in job:
        extra_env["HARNESS_CHECKSUM"] = str(job["checksum"])

    work = out / "work"
    shutil.rmtree(work, ignore_errors=True)
    # The program loads the track once and splits off a process of its own for each race. It prints a seed as soon as its race is over.
    p = subprocess.Popen([str(tool.BUILD / "play"), str(tool.REPO), str(tool.maps()), job["race"], *job["switches"].split(), "-RaceTag=race", *more],
                         env={**os.environ, "HARNESS_SAVED": str(work), "HARNESS_SECONDS": "900", "HARNESS_LOG": "1", "HARNESS_SEEDS": " ".join(map(str, seeds)), "HARNESS_AT_ONCE": str(workers), **extra_env},
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def keep(seed, why=""):
        saved = work / str(seed)
        f = saved / "RaceTests" / "race.json"
        said = saved / "stderr.txt"
        row = {"seed": seed, "result": "crashed", "why": (said.read_text(encoding="utf-8", errors="replace") if said.exists() else why)[-300:]}
        if f.exists() and (races := json.loads(f.read_text(encoding="utf-8"))["races"]):
            row = {"seed": seed, "result": "raced", **races[0]}
        ck = saved / "checksums.json"
        if ck.exists():
            row["checksums"] = json.loads(ck.read_text(encoding="utf-8"))
        (out / f"{seed}.json").write_text(json.dumps(row), encoding="utf-8")
        shutil.rmtree(saved, ignore_errors=True)
        done()

    left = set(seeds)
    for line in p.stdout:
        if line.strip().isdigit() and int(line) in left:
            left.remove(int(line))
            keep(int(line))
    why = p.communicate()[1]
    for seed in sorted(left):
        keep(seed, why or "the program stopped before this race")
    shutil.rmtree(work, ignore_errors=True)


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
    out["last_third"], out["gap"], out["passed"] = tension(fine)
    for key in ("clean_ahead", "clean_chaser"):
        out[key] = results.mean([r[key] for r in fine if r.get(key)] or [0])
    out["course"] = course(fine)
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


def tension(races):
    """How often the lead changes in the last third, the seconds between the player and the best rival, and how many races have the player passed after half of it."""
    changes, gaps, passed = [], [], 0
    for r in races:
        racers = r["racers"]
        first, place = [], []
        for k in range(2, max(len(x["splits"]) for x in racers)):
            there = sorted((x["splits"][k], x["name"]) for x in racers if len(x["splits"]) > k)
            first.append(there[0][1])
            place.append(next((i for i, x in enumerate(there) if x[1] == "You"), len(there)))
        changes.append(sum(a != b for a, b in zip(first[len(first) * 2 // 3:], first[len(first) * 2 // 3 + 1:])))
        half = place[len(place) // 2:]
        passed += any(b > a for a, b in zip(half, half[1:]))
        me, others = next((x["time"] for x in racers if x["name"] == "You"), 0), [x["time"] for x in racers if x["time"] and x["name"] != "You"]
        if me and others:
            gaps.append(abs(me - min(others)))
    return results.mean(changes or [0]), statistics.median(gaps or [0]), passed / max(len(races), 1)


def course(races):
    """How a race develops, for each tenth of the way: the player's place, seconds to the best rival (above 0 is behind it), how fast rivals ahead and the
    nearest one behind went next to the player, and how often whoever led there won. Without the last tenth's end, which is the finish itself."""
    rows = []
    for tenth in range(1, 11):
        place, gap, ahead, behind, leader, mine = [], [], [], [], [], []
        for r in races:
            you = next((x for x in r["racers"] if x["name"] == "You"), None)
            if not you or not you["time"]:
                continue
            last = len(you["splits"]) - 1
            k = round(last * tenth / 10)
            j = round(last * (tenth - 1) / 10)
            there = [x for x in r["racers"] if len(x["splits"]) > k]
            if k <= j or you not in there or len(there) < 2:
                continue
            at = {x["name"]: x["splits"][k] for x in there}
            order = sorted(at, key=at.get)
            place.append(order.index("You") + 1)
            gap.append(at["You"] - min(v for n, v in at.items() if n != "You"))
            took = at["You"] - you["splits"][j]
            before = {x["name"]: x["splits"][j] for x in there}
            front = [n for n in at if n != "You" and before[n] < before["You"]]
            back = [n for n in at if n != "You" and before[n] >= before["You"]]
            ahead += [took / max(at[n] - before[n], 0.1) for n in front]
            if back:
                near = min(back, key=before.get)
                behind.append(took / max(at[near] - before[near], 0.1))
            winner = min((x for x in r["racers"] if x["time"]), key=lambda x: x["time"])["name"]
            leader.append(order[0] == winner)
            if order[0] == "You":
                mine.append(winner == "You")
        middle = lambda v: statistics.median(v) if v else 0.0
        rows.append({"tenth": tenth, "place": results.mean(place or [0]), "gap": middle(gap), "gap_low": sorted(gap)[len(gap) // 10] if gap else 0, "gap_high": sorted(gap)[len(gap) * 9 // 10] if gap else 0,
                     "ahead": middle(ahead), "behind": middle(behind), "leader_wins": results.mean(leader or [0]), "led": len(mine) / max(len(place), 1), "led_won": results.mean(mine or [0])})
    return rows


def one(x):
    n = len(x["places"])
    print(f"\n{x['name']}: {x['rounds']} races" + (f", {x['broken']} broke off and don't count" if x["broken"] else ""))
    if n:
        p, lo, hi = x["win_rate"]
        print(f"  You won {x['won']} of {n}, {results.pct(p)}. The true rate is between {results.pct(lo)} and {results.pct(hi)}. On average place {results.mean(x['places']):.1f}, in the top three {results.pct(sum(v <= 3 for v in x['places']) / n)}")
        print(f"  {x['time'][0]:.1f} s, the winner took {x['best']:.1f} s. For each race {x['falls'][0]:.1f} falls, {x['stuck'][0]:.1f} times stuck, {x['wipeouts'][0]:.1f} wipeouts, {x['overtakes'][0]:.0f} overtakes, {x['cuts'][0]:.1f} shortcuts, hit others {x['hits'][0]:.0f} times and got hit {x['taken'][0]:.0f} times")
    if x["rounds"]:
        print(f"  The lead changed {x['lead_changes']:.1f} times, {x['last_third']:.1f} of them in the last third. In {results.pct(x['passed'])} of the races somebody passed you in the second half, and {x['gap']:.1f} s lay between you and the best rival (the middle one of all races)")
        if x["clean_ahead"]:
            print(f"  While you drove cleanly, rivals ahead went at {results.pct(x['clean_ahead'])} of your speed and the nearest one behind at {results.pct(x['clean_chaser'])}")
        print("  Way  Place  Behind the best rival (middle, 80% of races)  Rivals ahead  Nearest behind  You led, and then won  Leader won")
        for c in x["course"]:
            print(f"  {c['tenth'] * 10:3d}%  {c['place']:4.1f}   {c['gap']:+5.1f} s ({c['gap_low']:+.1f} to {c['gap_high']:+.1f}){'':12} {results.pct(c['ahead']):>8} {results.pct(c['behind']):>14}   {results.pct(c['led']):>8}, {results.pct(c['led_won'])} {results.pct(c['leader_wins']):>14}")
        print("  Rivals by place: " + ", ".join(f"{a} {v:.1f}" for a, v in sorted(x["rivals"].items(), key=lambda k: k[1])))
        print("  Trouble spots, everybody together: " + ", ".join(f"{t} ({k})" for t, k in x["troubles"].most_common(6)))


def compare(a, b):
    if not a["places"] or not b["places"]:
        return
    d, lo, hi = results.between(a["won"], len(a["places"]), b["won"], len(b["places"]))
    sure = "not chance" if lo > 0 or hi < 0 else "could be chance"
    t, wide = b["time"][0] - a["time"][0], (a["time"][1] ** 2 + b["time"][1] ** 2) ** 0.5
    print(f"\n{b['name']} against {a['name']}: wins {d * 100:+.0f} points, {sure} (from {lo * 100:+.0f} to {hi * 100:+.0f}). Time {t:+.1f} s, {'not chance' if abs(t) > wide else 'could be chance'}.")
