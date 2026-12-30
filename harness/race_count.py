"""Counts simulated races for .github/workflows/count-races.yml. What gets counted stands in race-count.json. docs/harness.md has the details.

    python3 harness/race_count.py plan                                   the jobs, as outputs for GitHub
    python3 harness/race_count.py run <number of the set> <maps> <out>   one set of races, one file for each race
    python3 harness/race_count.py report <folder with sets> [<out.json>] all sets as a table
"""
import json, os, shutil, statistics, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "race-count.json"
QUIET = 10  # seconds without anything happening to the player


def plan():
    """One set for each version of a track and each car. Every version of the code is built once."""
    p = json.loads(PLAN.read_text(encoding="utf-8"))
    codes, sets = [], []
    for v in p.get("versions", []):
        code = v.get("code", "")
        if code not in codes:
            codes.append(code)
        for car in v.get("cars", p.get("cars", ["Buggy:new", "Buggy:full"])):
            sets.append(dict(id=len(sets), name=f"{v['name']}, {car}", version=v["name"], car=car, track=v["track"], file=v["file"], build=codes.index(code), code=code,
                             races=v.get("races", p.get("races", 40)), first=v.get("first", p.get("first", 1)), player=v.get("player", p.get("player", "average")), switches=v.get("switches", p.get("switches", "")),
                             metres=str(v.get("metres", "")), route=v.get("route", "")))
    scenarios = []
    for s in p.get("scenarios", []):
        code = s.get("code", "")
        if code not in codes:
            codes.append(code)
        scenarios.append(dict(id=len(scenarios), scenario=s["scenario"], tracks=s["tracks"], build=codes.index(code)))
    return [dict(id=i, code=c) for i, c in enumerate(codes)], sets, scenarios


def outputs():
    builds, sets, scenarios = plan()
    files = sorted({s["file"] for s in sets} | {f for s in scenarios for f in s["tracks"].values()})
    for key, value in (("builds", builds), ("sets", sets), ("scenarios", scenarios)):
        print(f"{key}={json.dumps(value)}")
    print("files=" + " ".join(files))


def run(number, maps, out):
    s = plan()[1][number]
    seeds = [str(x) for x in range(s["first"], s["first"] + s["races"])]
    work = out.parent / (out.name + "-work")
    shutil.rmtree(work, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    switches = ["-RaceTest=1", f"-RacePlayer={s['player']}", f"-RaceGarage={s['car']}", "-RaceTag=race", *s["switches"].split()]
    p = subprocess.run([str(HERE / "build" / "play"), str(HERE.parent), str(maps), s["track"], *switches], capture_output=True, text=True,
                       env={**os.environ, "HARNESS_SAVED": str(work), "HARNESS_SECONDS": "600", "HARNESS_LOG": "1", "HARNESS_WATCH": "1", "HARNESS_SEEDS": " ".join(seeds), "HARNESS_AT_ONCE": str(os.cpu_count() or 2)})
    fine = 0
    for seed in seeds:
        there = work / seed
        race, watch, said = there / "RaceTests" / "race.json", there / "watch.json", there / "stderr.txt"
        row = dict(seed=int(seed), result="broke off", why=(said.read_text(encoding="utf-8", errors="replace") if said.exists() else p.stderr)[-600:])
        if race.exists() and watch.exists():
            row = dict(seed=int(seed), result="raced", race=json.loads(race.read_text(encoding="utf-8"))["races"][0], watch=json.loads(watch.read_text(encoding="utf-8")))
            fine += 1
        else:
            print(f"seed {seed} broke off: {row['why'][-300:]}")
        (out / f"{seed}.json").write_text(json.dumps(row), encoding="utf-8")
    (out / "set.json").write_text(json.dumps(s), encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print(f"{s['name']}: {fine} of {len(seeds)} races")
    print(text(look(out)))
    if fine < len(seeds):
        sys.exit(1)


mean = lambda v: sum(v) / len(v) if v else 0.0
at = lambda v, share: sorted(v)[min(len(v) - 1, int(share * len(v)))] if v else 0.0


def won(racer):
    # RaceTest keeps the running order even when nobody finishes.
    return racer["place"] == 1 and racer["time"] > 0


def look(folder):
    s = json.loads((folder / "set.json").read_text(encoding="utf-8"))
    rows = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(folder.glob("*.json"), key=lambda f: f.stem.zfill(6)) if f.stem.isdigit()]
    fine = [r for r in rows if r["result"] == "raced"]
    out = dict(name=s["name"], version=s["version"], car=s["car"], track=s["track"], races=len(fine), broke_off=len(rows) - len(fine))
    if not fine:
        return out
    w = fine[0]["watch"]
    me = [next(x for x in r["race"]["racers"] if x["name"] == "You") for r in fine]
    times = [x["time"] for x in me if x["time"]]
    out |= dict(length=w["length"], top_kmh=w.get("top", 0) * 3.6, boost_kmh=w.get("boost_top", 0) * 3.6,
                time=statistics.median(times) if times else 0, time_10=at(times, .1), time_90=at(times, .9), kmh=mean([w["length"] / t * 3.6 for t in times]),
                won=mean([won(x) for x in me]), place=mean([x["place"] for x in me]), never_arrives=mean([not x["time"] for x in me]),
                falls=mean([x["falls"] for x in me]), stuck=mean([x["stuck"] for x in me]), wipeouts=mean([x["wipeouts"] for x in me]))
    # RaceDirector calls StartFall for a stuck car too, so falls includes those rescues.
    out["put_back"] = out["falls"]
    out |= jumps(fine, me) | gaps(fine) | quiet(fine) | crawls(fine) | locked(fine, me) | overlaps(fine)
    out["missed_plane"] = mean([bool(r["watch"].get("missed_end")) for r in fine])
    spots = {}
    for x in me:
        for t in x["troubles"]:
            what, _, where = t.partition(" at ")
            key = f"{what} near {round(float(where.split()[0]) / 25) * 25} m"
            spots[key] = spots.get(key, 0) + 1
    out["trouble"] = dict(sorted(spots.items(), key=lambda k: -k[1])[:8])
    return out


def jumps(fine, me):
    """How the player comes down behind each jump of the main road: missed it, or beside the road, which is further from its middle than half its width."""
    count, missed, beside, spots = 0, 0, 0, {}
    for r, x in zip(fine, me):
        w = r["watch"]
        for lip, gap in zip(w["lips"], w["gaps"]):
            # Who, second, from, to, seconds in the air, m/s, sideways before and after, half the road's width, shortcut before and after, fell, was hit.
            # A fast car can be in the air from a crest before the edge, or leave the ground a few metres behind it.
            mine = [a for a in w["air"] if a[0] and a[9] < 0 and lip - 20 <= a[2] <= lip + min(gap * .6, 10) and a[3] > lip and a[4] > .5]
            fell = any(t.startswith("missed") and lip - 10 <= float(t.split(" at ")[1].split()[0]) <= lip + gap + 40 for t in x["troubles"])
            if not mine and not fell:
                continue
            count += 1
            spot = spots.setdefault(round(lip), [0, 0, 0, []])
            spot[0] += 1
            a = max(mine, key=lambda q: q[4], default=None)
            if fell or a[11]:
                missed += 1
                spot[1] += 1
            else:
                spot[3].append(a[3])
                if abs(a[7]) > a[8]:
                    beside += 1
                    spot[2] += 1
    return dict(jumps=count, missed=missed / max(count, 1), beside=beside / max(count, 1),
                jump_spots={k: dict(jumps=n, missed=m, beside=b, lands_at=round(mean(to))) for k, (n, m, b, to) in sorted(spots.items())})


def gaps(fine):
    """Metres from the player to the first rival, the next one ahead and the next one behind, for each fifth of the player's way. The middle one of all seconds."""
    parts = [dict(first=[], ahead=[], behind=[], place=[], near=[]) for _ in range(5)]
    for r in fine:
        w = r["watch"]
        me = w["who"].index("You")
        for row in w["at"]:
            s = row[1 + me]
            others = [v for i, v in enumerate(row[1:]) if i != me]
            if not others or not 0 <= s < w["length"] - 1:
                continue
            p = parts[min(int(s / w["length"] * 5), 4)]
            ahead, behind = [v - s for v in others if v > s], [s - v for v in others if v <= s]
            p["first"].append(max(others) - s)
            p["place"].append(len(ahead) + 1)
            p["near"].append(min(abs(v - s) for v in others) < 30)
            if ahead:
                p["ahead"].append(min(ahead))
            if behind:
                p["behind"].append(min(behind))
    middle = lambda v: round(statistics.median(v), 1) if v else None
    return dict(gaps=[dict(first=middle(p["first"]), ahead=middle(p["ahead"]), behind=middle(p["behind"]), place=round(mean(p["place"]), 1), near=round(mean(p["near"]), 2)) for p in parts])


def quiet(fine):
    """Stretches of more than 10 seconds with no jump, item box, hit, overtaking or shortcut for the player."""
    found, lost, seconds = [], 0., 0.
    for r in fine:
        w = r["watch"]
        me = w["who"].index("You")
        path = [(row[0], row[1 + me]) for row in w["at"] if row[0] >= 0]
        if not path:
            continue
        time = next(x["time"] for x in r["race"]["racers"] if x["name"] == "You") or path[-1][0]
        where = lambda t: min(path, key=lambda q: abs(q[0] - t))[1]
        marks = [0.] + sorted(e[0] for e in w["events"] if 0 <= e[0] <= time) + [time]
        seconds += time
        for a, b in zip(marks, marks[1:]):
            if b - a > QUIET:
                found.append((b - a, where(a), where(b), r["seed"]))
                lost += b - a
    # Where they pile up: how many of the races are in a quiet stretch at each 50 m.
    piles = {}
    for m in range(0, int(fine[0]["watch"]["length"]), 50):
        n = len({q[3] for q in found if q[1] <= m + 25 <= q[2]})
        if n:
            piles[m] = round(n / len(fine), 2)
    return dict(quiet_per_race=len(found) / len(fine), quiet_share=lost / max(seconds, 1),
                quiet_longest=[dict(seconds=round(q[0], 1), start=round(q[1]), end=round(q[2]), seed=q[3]) for q in sorted(found, reverse=True)[:6]],
                quiet_places=dict(sorted(piles.items(), key=lambda k: -k[1])[:10]))


def crawls(fine):
    """Stretches of 8 seconds and more in which the player's car drives at less than 36 km/h along the road without being put back."""
    found = []
    for r in fine:
        rows, start = r["watch"].get("slow", []), 0
        for i in range(1, len(rows) + 1) if rows else ():
            if i == len(rows) or rows[i][0] - rows[i - 1][0] > 1.2:
                a, b = rows[start], rows[i - 1]
                if b[0] - a[0] >= 8:
                    part = rows[start:i]
                    middle = lambda k: round(statistics.median(x[k] for x in part), 1)
                    things = [x[20] for x in part if x[18] >= 0 and x[18] < 3]
                    found.append(dict(seed=r["seed"], seconds=round(b[0] - a[0], 1), start=round(a[1]), end=round(b[1]), kmh=middle(6), side=middle(2), half=middle(3), wheels=middle(7), ground=middle(8), pace=middle(9), gas=middle(10),
                                      upright=middle(15), health=middle(16), near=max(set(things), key=things.count) if things else ""))
                start = i
    return dict(crawls=sorted(found, key=lambda c: -c["seconds"]), crawl_share=len({c["seed"] for c in found}) / len(fine) if "slow" in fine[0]["watch"] else None)


def locked(fine, me):
    """Races in which the player's car and a rival were inside each other for 4 seconds and more, and how the others went. Half a rival is 1.5 m long, so its body is never within 0.8 m of the middle of another car."""
    if "slow" not in fine[0]["watch"]:
        return dict(locked=None)
    free, hit = [], []
    for r, x in zip(fine, me):
        most = now = 0
        last = None
        for q in r["watch"]["slow"]:
            close = "RaceRival" in q[20] and 0 <= q[18] < .8
            now = (now + 1 if last is not None and q[0] - last < 1.2 else 1) if close else 0
            last = q[0]
            most = max(most, now)
        (hit if most >= 8 else free).append(x)
    times = [x["time"] for x in free if x["time"]]
    return dict(locked=len(hit), locked_seeds=[r["seed"] for r, x in zip(fine, me) if any(x is h for h in hit)], free_races=len(free),
                free_won=mean([won(x) for x in free]), free_time=statistics.median(times) if times else 0)


def overlaps(fine):
    """How often the player's car and a rival were inside each other for a second and more, how that began, and how long a rival that was put back could be driven through."""
    if "inside" not in fine[0]["watch"]:
        return dict(inside=None)
    long_ = [o for r in fine for o in r["watch"]["inside"] if o[3] >= 1]
    ghosts = [g[3] for r in fine for g in r["watch"].get("ghosts", [])]
    return dict(inside=len(long_), inside_4=sum(o[3] >= 4 for o in long_), inside_longest=max([o[3] for o in long_] or [0]), inside_began=[sum(o[6] == k and o[3] >= 1 for o in long_) for k in range(3)],
                ghosts=len(ghosts), ghosts_3=sum(g > 3 for g in ghosts), ghosts_10=sum(g > 10 for g in ghosts), ghost_longest=max(ghosts or [0]))


clock = lambda t: f"{int(t // 60)}:{t % 60:04.1f}" if t else "never"
pct = lambda v: f"{v * 100:.0f}%"


def text(x):
    if not x["races"]:
        return f"{x['name']}: no race went through"
    lines = [f"{x['name']}: {x['races']} races over {x['length']:.0f} m, top speed {x['top_kmh']:.0f} km/h, with boost {x['boost_kmh']:.0f}",
             f"  time {clock(x['time'])} (80% between {clock(x['time_10'])} and {clock(x['time_90'])}), {x['kmh']:.0f} km/h on average, never arrives {pct(x['never_arrives'])}",
             f"  won {pct(x['won'])}, place {x['place']:.1f}, put back {x['put_back']:.2f} times including {x['stuck']:.2f} for getting stuck, wipeouts {x['wipeouts']:.1f} for each race",
             f"  {x['jumps']} jumps, missed {pct(x['missed'])}, beside the road {pct(x['beside'])}: " + ", ".join(f"at {k} m {v['missed']} missed and {v['beside']} beside of {v['jumps']}, lands at {v['lands_at']} m" for k, v in x["jump_spots"].items()),
             "  each fifth of the way, metres to the first rival / the next ahead / the next behind, place: " + "; ".join(f"{g['first']} / {g['ahead']} / {g['behind']}, {g['place']}" for g in x["gaps"]),
             f"  nothing happens for over {QUIET} s: {x['quiet_per_race']:.1f} times a race, {pct(x['quiet_share'])} of the time. Longest: " + ", ".join(f"{q['seconds']} s from {q['start']} to {q['end']} m" for q in x["quiet_longest"][:3]),
             f"  most often quiet at: " + ", ".join(f"{k} m ({pct(v)})" for k, v in x["quiet_places"].items()),
             "  crawls: not recorded" if x["crawl_share"] is None else f"  crawls for 8 s or more in {pct(x['crawl_share'])} of the races: " + "; ".join(f"seed {c['seed']}, {c['seconds']} s from {c['start']} to {c['end']} m, {c['kmh']} km/h, {c['side']} m to the side of {c['half']}, {c['wheels']} wheels down, ground allows {c['pace']}, gas {c['gas']}, next to {c['near'] or 'nothing'}" for c in x["crawls"][:5]),
             "  cars inside each other: not recorded" if x["locked"] is None else f"  stuck inside a rival for 4 s or more in {x['locked']} races. Without them {pct(x['free_won'])} won, time {clock(x['free_time'])}",
             "  overlaps: not recorded" if x["inside"] is None else f"  inside each other for 1 s or more {x['inside']} times, 4 s or more {x['inside_4']} times, at most {x['inside_longest']:.1f} s. Began on the road {x['inside_began'][0]}, as a put-back rival turned solid {x['inside_began'][1]}, as the player was put back {x['inside_began'][2]}. "
             f"Rivals could be driven through {x['ghosts']} times, over 3 s {x['ghosts_3']}, over 10 s {x['ghosts_10']}, at most {x['ghost_longest']:.1f} s",
             f"  missed the plane: {pct(x['missed_plane'])}" if x["track"] == "FinalBoardingCall" else f"  finished: {pct(1 - x['never_arrives'])}",
             f"  trouble: " + ", ".join(f"{k} ({v})" for k, v in x["trouble"].items())]
    return "\n".join(lines) + (f"\n  {x['broke_off']} broke off and don't count" if x["broke_off"] else "")


def report(folder, target=None):
    all_ = [look(f.parent) for f in sorted(folder.rglob("set.json"), key=lambda f: json.loads(f.read_text(encoding="utf-8"))["id"])]
    print("| Track and car | Length | Time | 80% of races | Won | Place | Beside the road | Missed jumps | Put back | Of those, stuck | Never arrives | Won without cars inside each other |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for x in all_:
        if x["races"]:
            print(f"| {x['name']} | {x['length']:.0f} m | {clock(x['time'])} | {clock(x['time_10'])} to {clock(x['time_90'])} | {pct(x['won'])} | {x['place']:.1f} | {pct(x['beside'])} | {pct(x['missed'])} | {x['put_back']:.2f} | {x['stuck']:.2f} | {pct(x['never_arrives'])} | {'not recorded' if x['locked'] is None else pct(x['free_won'])} |")
        else:
            print(f"| {x['name']} | no race went through |")
    print("\n```\n" + "\n\n".join(text(x) for x in all_) + "\n```")
    if target:
        Path(target).write_text(json.dumps(all_, indent=1), encoding="utf-8")


if __name__ == "__main__":
    what, more = (sys.argv + [""])[1], sys.argv[2:]
    if what == "plan" and not more:
        outputs()
    elif what == "run" and len(more) == 3:
        run(int(more[0]), Path(more[1]), Path(more[2]).resolve())
    elif what == "report" and more:
        report(Path(more[0]), *more[1:2])
    else:
        sys.exit(__doc__)
