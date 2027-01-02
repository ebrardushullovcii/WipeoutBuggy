"""Which cars win how often, when everybody plays the same rounds and uses their car's trick.

    python3 harness/count_cars.py play now --rounds 200            every car, with both robots. Goes on where it stopped
    python3 harness/count_cars.py play now --cars MonsterTruck Buggy --maps Coast Dam --level Medium Hard
    python3 harness/count_cars.py play idea --data folder          with other tables, to compare with the same rounds
    python3 harness/count_cars.py show now idea                    the numbers, and round by round what changed from the first name to the others

Round n is the same map, seed and towers for every car, so two cars or two versions can be compared round by round.
Each car starts with its own weapon and with what a player owns when they first get to the map (docs/numbers-13.md): so many garage points,
spent on the cheapest parts, and a draw from the towers that are open by then. Results: runs/cars/<name>.jsonl, one line a round.
It needs the maps where the harness looks for them (HARNESS_MAPS, see docs/harness.md).
"""
import argparse, collections, concurrent.futures, csv, json, math, os, random, shutil, subprocess, sys, threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness, mixes, scenario

# Garage points, stars and places for towers when a player first gets there.
OWNED = {"Coast": (0, 0, 4), "Redwater": (1400, 2, 4), "Dam": (2600, 4, 5), "Ship": (3800, 6, 6), "Corn": (5000, 8, 6), "Airport": (6200, 10, 7), "Ski": (7400, 12, 7), "Moon": (8600, 14, 8)}
FIRST = ("WaterCannon", "Freezer", "GiantFan", "LightningTower")
ROBOTS = ("expert", "goal builder")
SEED = 970000


def levels(t, car, points):
    """The cheapest parts first, as far as the points go. The shopping cart is a copy of the buggy."""
    car = "Buggy" if car == "ShoppingCart" else car
    head, *rows = t.get("garage_upgrades")
    at = {h: i for i, h in enumerate(head)}
    offers = sorted((int(r[at["Cost"]]), r[at["Part"]], int(r[at["Level"]])) for r in rows if r[at["Car"]] == car)
    got = {p: 0 for p in ("Engine", "Suspension", "Tires", "Armor")}
    while True:
        can = [o for o in offers if got[o[1]] + 1 == o[2] and o[0] <= points]
        if not can:
            return got
        points -= can[0][0]
        got[can[0][1]] = can[0][2]


def towers(t, where, seed):
    points, stars, places = OWNED[where]
    head, *rows = t.get("unlocks")
    at = {h: i for i, h in enumerate(head)}
    pool = list(FIRST) + [r[at["Unlocks"]] for r in rows if r[at["Kind"]] == "Tower" and int(r[at["Amount"]]) <= stars and r[at["Unlocks"]] not in FIRST]
    if len(pool) <= 4:
        return pool
    others = [k for k in pool if k not in FIRST[:2]]
    return list(FIRST[:2]) + random.Random(f"towers {where} {seed}").sample(others, min(3, places - 2, len(others)))


def cars(t):
    head, *rows = t.get("cars")
    return [r[0] for r in rows] + ["ShoppingCart"]


def each(t, x, tricks, extra, start=None):
    weapon = start or t.cell("cars", "Buggy" if x["car"] == "ShoppingCart" else x["car"], "StartingWeapon")
    style, more = scenario.PLAYERS[x["robot"]]
    kinds = towers(t, x["map"], x["seed"])
    return {"style": style, "player": {**scenario.MANY[style], **more, "tricks": int(tricks), **extra},
            "state": {"difficulty": x["level"], "driver": "NanaNitro", "acting": "NanaNitro", "car": x["car"], "wave": 0, "mode": "Normal", "picked": kinds, "kinds": kinds,
                      "levels": levels(t, x["car"], OWNED[x["map"]][0]), "cameWith": weapon, "weapons": [{"name": weapon, "level": 1}]}}


def key(x):
    return f"{x['car']} {x['robot']} {x['map']} {x['level']} {x['seed']}"


def load(path):
    out = {}
    if path.exists():
        for l in path.open(encoding="utf-8"):
            if l.endswith("\n"):
                r = json.loads(l)
                out[key(r)] = r
    return out


def play(o):
    t = scenario.Tables(folder=o.data)
    play_ = harness.BUILD / "play"
    if not play_.exists():
        harness.build(True)
    maps, folder = harness.maps(), harness.RUNS / "cars"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{o.name}.jsonl"
    have = load(out)
    extra = dict((k, float(v)) for k, v in (p.split("=") for p in o.player))
    todo = collections.defaultdict(list)
    for n in range(o.first, o.first + o.rounds):
        where = o.maps[n % len(o.maps)]
        if o.here and where not in o.here:
            continue
        for level in o.level:
            for robot in o.robots:
                for car in o.cars or cars(t):
                    x = {"car": car, "robot": robot, "map": where, "level": level, "seed": SEED + n}
                    if key(x) not in have:
                        todo[(n // (len(o.maps) * 2), where, level)].append(x)
    # A program opens one map and then plays a few rounds on it. Early rounds of every car come first, so a count that stops early is still a fair one.
    jobs = [l[i:i + 4] for _, l in sorted(todo.items()) for i in range(0, len(l), 4)]
    jobs.reverse()
    files, lock, start, done = mixes.everything(t).files(), threading.Lock(), time.time(), [0]
    whole = sum(len(j) for j in jobs)

    def work(number):
        while time.time() - start < o.minutes * 60:
            with lock:
                if not jobs:
                    return
                b = jobs.pop()
            to = folder / f"work-{os.getpid()}-{number}"
            shutil.rmtree(to, ignore_errors=True)
            to.mkdir(parents=True)
            # Several cars share a seed, and the program names its rounds by the seed. So each gets a number of its own, and the seed goes along.
            job = {"name": "cars", "map": b[0]["map"], "switches": f"-Waves=Normal -Difficulty={b[0]['level']}", "last_wave": 0, "garage": 0, "fast": True, "steps": o.steps, "style": "mixed", "player": {}, "first": [], "then": [], "state": {}, "workers": 1, "files": files}
            for i, x in enumerate(b):
                one = to / str(i)
                one.mkdir()
                e = each(t, x, not o.no_tricks, extra, o.start)
                (one / "job.json").write_text(json.dumps({**job, "state": e["state"], "each": {str(x["seed"]): e}, "seeds": [x["seed"]]}), encoding="utf-8")
                subprocess.run([str(play_), "job", str(harness.REPO), str(maps), str(one / "job.json"), str(one)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                f = one / f"{x['seed']}.json"
                r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
                row = {**x, "broken": True, "notes": r.get("notes")} if "car_damage" not in r else {
                    **x, "won": r["result"] == "won", **{k: r.get(k) for k in ("result", "wave", "seconds", "tank", "kills", "repairs", "car_damage", "tower_damage", "damage_by", "car_lost_by", "trick", "tricks_used", "tricks_refused", "trick_waits", "trick_on", "fight_seconds", "boost_seconds", "speed", "chests", "xp_earned", "car_beat", "took")}}
                with lock, out.open("a", encoding="utf-8") as to_:
                    to_.write(json.dumps(row, separators=(",", ":")) + "\n")
                    done[0] += 1
                    if done[0] % 50 == 0:
                        print(f"{done[0]} of {whole}, {(time.time() - start) / 60:.0f} min", flush=True)
            shutil.rmtree(to, ignore_errors=True)

    with concurrent.futures.ThreadPoolExecutor(o.workers) as pool:
        for f in [pool.submit(work, i) for i in range(o.workers)]:
            f.result()
    print(f"{done[0]} rounds in {(time.time() - start) / 60:.1f} minutes: {out}")


def share(won, n):
    return f"{100 * won / n:5.1f}% ±{100 * 1.96 * math.sqrt(max(won / n * (1 - won / n), .25 / n) / n):4.1f}" if n else "    -      "


def show(o):
    sets = [(n, load(Path(n) if n.endswith(".jsonl") else harness.RUNS / "cars" / f"{n}.jsonl")) for n in o.names]
    for name, rows in sets:
        good = [r for r in rows.values() if not r.get("broken")]
        print(f"\n{name}: {len(good)} rounds, {len(rows) - len(good)} broken")
        groups = sorted({(r["robot"], r["level"]) for r in good})
        print(f"{'car':<18}{'all':>14}   " + "".join(f"{f'{a[:6]} {b}':>15}" for a, b in groups) + f"{'wave':>7}{'tricks':>8}{'car':>6}{'trick':>7}")
        by = collections.defaultdict(list)
        for r in good:
            by[r["car"]].append(r)
        for car, l in sorted(by.items(), key=lambda x: -sum(r["won"] for r in x[1]) / len(x[1])):
            mean = lambda f: sum(f(r) for r in l) / len(l)
            print(f"{car:<18}{share(sum(r['won'] for r in l), len(l))}   " + "".join(f"{share(sum(r['won'] for r in l if (r['robot'], r['level']) == g), sum((r['robot'], r['level']) == g for r in l)):>15}" for g in groups)
                  + f"{mean(lambda r: r['wave']):7.1f}{mean(lambda r: r.get('tricks_used') or 0):8.1f}{100 * mean(lambda r: r['car_damage'] / max(r['car_damage'] + r['tower_damage'], 1)):5.0f}%{100 * mean(lambda r: (r.get('damage_by') or {}).get('Trick', 0) / max(r['car_damage'] + r['tower_damage'], 1)):6.1f}%")
    for name, rows in sets[1:]:
        print(f"\nThe same rounds, {sets[0][0]} → {name}")
        for car in sorted({r["car"] for r in rows.values()}):
            both = [(sets[0][1][k], r) for k, r in rows.items() if r["car"] == car and k in sets[0][1] and not r.get("broken") and not sets[0][1][k].get("broken")]
            if not both:
                continue
            up, down, n = sum(b["won"] > a["won"] for a, b in both), sum(b["won"] < a["won"] for a, b in both), len(both)
            print(f"{car:<18}{n:4} rounds  {100 * sum(a['won'] for a, _ in both) / n:5.1f}% → {100 * sum(b['won'] for _, b in both) / n:5.1f}%   {100 * (up - down) / n:+5.1f} ±{196 * math.sqrt(max(up + down - (up - down) ** 2 / n, 1)) / n:.1f} points   newly won {up}, newly lost {down}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["play", "show"])
    a.add_argument("names", nargs="+")
    a.add_argument("--rounds", type=int, default=200, help="for each car, robot and difficulty, spread over the maps")
    a.add_argument("--first", type=int, default=0)
    a.add_argument("--cars", nargs="*")
    a.add_argument("--maps", nargs="*", default=list(OWNED))
    a.add_argument("--here", nargs="*", help="only the rounds on these maps, to share one count between machines")
    a.add_argument("--level", nargs="*", default=["Medium"])
    a.add_argument("--robots", nargs="*", default=list(ROBOTS))
    a.add_argument("--player", nargs="*", default=[], help="change the robots, for example keep_away=0")
    a.add_argument("--start", help="this weapon for every car instead of its own, to see what the own one is worth")
    a.add_argument("--no-tricks", action="store_true")
    a.add_argument("--data", type=Path)
    a.add_argument("--steps", type=int, default=2, help="1 plays 120 pictures a second, 2 plays 60")
    a.add_argument("--minutes", type=float, default=600)
    a.add_argument("-j", "--workers", type=int, default=harness.default_workers("WORKERS") if hasattr(harness, "default_workers") else 2)
    o = a.parse_args()
    if o.what == "show":
        return show(o)
    o.name = o.names[0]
    play(o)


if __name__ == "__main__":
    main()
