"""Thousands of different ways to play, a few rounds each: every tower alone, every pair, where to put them, few or many, what to upgrade, which weapons.

harness.py mixes --name v35 --minutes 30               plays as many as fit, and goes on where it stopped
harness.py mixes --name v35 --data folder              with other tables than the ones in data/
harness.py mixes --name v35 --part 2/4                 a quarter of them, for one of four computers. All parts end up in the same place
harness.py mixes --name v35 --check 100                plays 100 of them again with the game's own code and says how well both agree
harness.py mixes --name v35 --report                   only counts, plays nothing

The rounds are played by the rough stage, rough.mjs, which only moves numbers. Every round is one line in rounds.jsonl, with the mix that was played and what came of it. So later questions need no new rounds.
"""
import concurrent.futures, csv, hashlib, itertools, json, os, random, shutil, subprocess, sys, threading, time
from pathlib import Path

import scenario

HERE = Path(__file__).resolve().parent
TASK = ("group", "n", "map", "difficulty", "seed", "mix")
MAPS, LEVELS = ("Coast", "Redwater", "Dam"), ("Easy", "Medium", "Hard")
# The simple simulation doesn't know the six newest towers. Only the exact stage can try those.
UNKNOWN = ("MaxVolume", "UrchinNursery", "HermitCrab", "ShirtCannon", "Signpost", "Bank")
HOLDS = ("Freezer", "Whirlpool", "Decoy", "LifeguardPost", "Signpost")
# How much the player cares about driving into crowds, chests, stars and keeping away, from only the car to only towers. Towers: how many at most.
SPLIT = {
    "only car": {"fight": 1, "chests": 1, "stars": 0.35, "keep_away": 7, "towers": 3},
    "more car": {"fight": 1, "chests": 1, "stars": 0.5, "keep_away": 7},
    "both": {"fight": 0.7, "chests": 0.65, "stars": 0.8, "keep_away": 7},
    "more towers": {"fight": 0.35, "chests": 0.35, "stars": 1.1, "keep_away": 9},
    "only towers": {"fight": 0.02, "chests": 0, "stars": 1.3, "keep_away": 14},
}
# Out of 100 mixes. Most of them make sense, and only a few are nonsense.
SHARES = [("sense", 50), ("planner", 10), ("average", 10), ("random", 7), ("pair", 13), ("alone", 6), ("nonsense", 4)]
# How well they drive and how fast they decide, from 0 to 1.
SKILL = {"planner": 0.85, "random": 0.4, "nonsense": 0.3}


class Things:
    """What a mix can be made of, from the tables of this version."""

    def __init__(self, t):
        def col(table, name):
            return t.get(table)[0].index(name)
        rows = t.get("towers")[1:]
        self.towers = [r[0] for r in rows if r[0] not in UNKNOWN]
        self.ready = [r[0] for r in rows if r[col("towers", "Ready")] == "True"]
        self.paths = {r[0]: (r[col("towers", "PathA")], r[col("towers", "PathB")]) for r in rows}
        w = t.get("weapons")
        self.weapons = [r[0] for r in w[1:] if r[col("weapons", "Kind")] == "Weapon" and r[col("weapons", "Ready")] == "True"]
        s = t.get("super_weapons")
        at = {h: i for i, h in enumerate(s[0])}
        self.merges = [(r[0], r[at["Weapon1"]], r[at["Weapon2"]], [e for e in (r[at["EffectNeeded"]], r[at["Effect2"]]) if e != "None"], r[at["Ready"]] == "True") for r in s[1:]]
        self.effects = t.names("effects")
        self.keys = {x: {e for m in self.merges if x in m[1:3] for e in m[3]} for x in self.weapons}


def mix(group, n, th):
    """Mix number n of a group. The same number always is the same mix, as long as the game has the same towers and weapons."""
    d = random.Random(f"{group} {n}")
    kinds = lambda pool, k: d.sample(pool, min(k, len(pool)))
    pool = th.ready if d.random() < 0.5 else th.towers
    m = {"skill": SKILL.get(group, 0.6), "towers": 30, "full": 15, "per_wave": 2, "place": "robot", "next": "even", "order": "half", "cards": "plan", "split": "both", "wants": [], "hold_at": "", "hold_near": ""}
    if group == "sense":
        m["kinds"] = kinds(pool, 4)
        m.update(towers=d.choice([6, 10, 15, 20, 25, 30, 35]), per_wave=d.choice([1, 1.5, 2, 3]), place=d.choice(["robot", "smart"]), next=d.choice(["even", "fits"]), order=d.choice(["half", "one", "good"]),
                 cards=d.choice(["robot", "plan", "plan"]), split=d.choices(list(SPLIT), [1, 3, 4, 3, 1])[0], hold_at=d.choice(["", "start", "middle", "end"]), hold_near=d.choice(["", "close", "apart"]))
        if m["cards"] == "plan":
            m["wants"] = kinds(th.weapons, 4) + kinds(th.effects, 2)
    elif group == "planner":
        # One or two kinds that hold a crowd, the rest beat it. They stand together where the most enemies come by, and the weapons share their effects or merge.
        pool = th.ready if n % 2 else th.towers
        hold = [k for k in pool if k in HOLDS]
        m["kinds"] = kinds(hold, 1) + kinds([k for k in pool if k not in HOLDS], 3)
        m.update(place="smart", next=d.choice(["even", "fits"]), hold_near="close", split=d.choice(["more car", "both"]), per_wave=d.choice([2, 2.5]))
        first = d.choice([x for x in th.merges if x[4]] or th.merges)
        want = [w for w in first[1:3] if w in th.weapons]
        keys = set().union(*(th.keys[w] for w in want)) if want else set()
        rest = sorted((w for w in th.weapons if w not in want), key=lambda w: (-len(th.keys[w] & keys), d.random()))
        m["wants"] = want + rest[:4 - len(want)]
    elif group == "average":
        m["kinds"] = kinds(th.ready, 4)
        m.update(towers=d.choice([20, 25, 30]), per_wave=d.choice([1.5, 2]), order=d.choice(["half", "good"]), cards="robot", split=d.choice(["more car", "both", "both", "more towers"]))
    elif group in ("random", "nonsense"):
        # random picks everything by chance, but builds beside roads. nonsense doesn't even do that.
        m["kinds"] = kinds(th.ready if group == "random" else th.towers, 4)
        m.update(towers=d.randint(10, 35), full=35, per_wave=d.choice([1, 1.5, 2, 3]), place="robot" if group == "random" else "random", next="random", order="random", cards="random", split=d.choice(["more car", "both", "more towers"]))
    elif group in ("pair", "alone"):
        m["kinds"] = list(n)
    m["paths"] = {k: d.choice("ab") for k in m["kinds"]}
    return m


def orders(m, seed):
    """The mix as the harness understands it."""
    s = SPLIT[m["split"]]
    p = {"weapons": 4, "careless": 0, **{k: m[k] for k in ("skill", "towers", "full", "per_wave", "place", "next", "order", "cards", "hold_at", "hold_near", "wants", "paths")}, **{k: s[k] for k in ("fight", "chests", "stars", "keep_away")}}
    p["towers"] = min(p["towers"], s.get("towers", 99))
    p["full"] = max(1, min(p["full"], (p["towers"] + 1) // 2 if m["order"] == "half" else p["towers"]))
    # Every round of a mix has its own small tastes, but no strong ones.
    d = random.Random(seed)
    p["likes"] = {k: round(0.8 + 0.4 * d.random(), 2) for k in m["kinds"]}
    return {"style": "mixed", "player": p, "state": {"picked": m["kinds"], "kinds": m["kinds"]}}


def line_up(th):
    """All mixes in the order they are played. It never ends: whoever has more time plays more of them."""
    alone = [(k,) for k in th.towers]
    pairs = list(itertools.combinations(th.towers, 2))
    random.Random(7).shuffle(pairs)
    of = {"alone": itertools.cycle(alone), "pair": itertools.cycle(pairs)}
    count, dice = dict.fromkeys((g for g, _ in SHARES), 0), random.Random(11)
    done = 0
    while True:
        # The groups take turns, so that every moment is a good one to stop.
        done += 1
        g = max(SHARES, key=lambda x: x[1] * done / 100 - count[x[0]])[0]
        n = next(of[g]) if g in of else count[g]
        turn = count[g] // {"alone": len(alone), "pair": len(pairs)}[g] if g in of else 0
        count[g] += 1
        if g in ("planner", "average", "random"):
            # Easy is won nearly every time, and those long rounds cost the most, so one of them has to do.
            where = [(m, l) for m in MAPS for l in ("Medium", "Hard")] + [(MAPS[count[g] % 3], "Easy")]
        elif g == "nonsense":
            where = [(MAPS[count[g] % 3], "Medium")]
        else:
            where = [(m, "Medium") for m in MAPS] + [(dice.choice(MAPS), "Hard")]
        for i, (m, l) in enumerate(where):
            yield {"group": g, "n": "+".join(n) if g in of else n, "map": m, "difficulty": l, "seed": int(hashlib.md5(f"{g} {n} {turn} {m} {l}".encode()).hexdigest()[:7], 16) + 1, "mix": mix(g, n, th)}


def short(r):
    """What's kept of a round."""
    whole = (r["car_damage"] + r["tower_damage"] + r["item_damage"]) or 1
    held = [0, 0, 0, 0]
    for s in r.get("sides", []):
        by = s["by"]
        all_ = sum(by.values())
        if s["wave"] < 8 or all_ < 40:
            continue
        car = sum(v for k, v in by.items() if k in ("car", "ram")) / all_
        top = sorted((v / all_ for k, v in by.items() if k.isdigit()), reverse=True) + [0, 0]
        held[0] += 1
        held[1] += car >= 0.7
        held[2] += top[0] >= 0.7
        held[3] += top[0] < 0.7 <= top[0] + top[1]
    earned = {}
    for s in r.get("stands", []):
        earned.setdefault(s["kind"], []).append(s["earned"])
    keep = {k: r.get(k) for k in ("result", "wave", "seconds", "tank", "least_car", "kills", "xp_earned", "xp_left", "repairs", "chests", "speed", "damage_by", "tower_damage_by", "tank_lost_by", "car_lost_by", "towers", "carries", "supers", "car_beat", "notes", "took")}
    return {**keep, "won": r.get("result") == "won", "stood": (r.get("stood") or [[0] * 7])[-1][1:], "by_wave": [x[:3] for x in r.get("stood", [])], "lost": [[round(w["tank_lost"], 1), round(w["car_lost"]), w["kills"], round(w["seconds"]), w["xp_earned"]] for w in r.get("waves", [])], "car_share": round(r["car_damage"] / whole, 3), "held": held, "earned": {k: [len(v), round(sum(v))] for k, v in earned.items()}}


def key(t):
    return f"{t['group']} {t['n']} {t['map']} {t['difficulty']} {t['seed']}"


def mix_key(r):
    return f"{r['group']} {r['n']} {json.dumps(r['mix'], sort_keys=True)}"


def rows(folder, what="rounds"):
    """Every round of all parts, each one once."""
    out = {}
    for f in sorted(folder.glob(f"{what}*.jsonl")):
        for l in f.open(encoding="utf-8"):
            if l.endswith("\n"):
                r = json.loads(l)
                out[key(r)] = r
    return list(out.values())


def stage(folder, h, t):
    """The simple simulation with the tables of this version, in a place of its own. So nothing changes when somebody works on data/ in the meantime."""
    out, repo = folder / "stage", h.REPO
    if out.exists():
        return out
    new = folder / "stage-new"
    shutil.rmtree(new, ignore_errors=True)
    shutil.copytree(repo / "sim", new / "sim")
    shutil.copytree(repo / "data", new / "data")
    for name in t.changed:
        with (new / "data" / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(t.get(name))
    for f in [Path("Game/Source/WipeoutBuggy/BuggyTuning.h"), *(p.relative_to(repo) for p in (repo / "Game/Config").glob("Default*.ini"))]:
        (new / f.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / f, new / f)
    new.rename(out)
    return out


def rough(tasks, folder, h, t, workers, minutes, most, part=(1, 1)):
    """Plays the tasks that aren't played yet until the time or the number is up. One node for every core, each gets a new round as soon as it has finished one."""
    where, have, lock = stage(folder, h, t), {key(r) for r in rows(folder)}, threading.Lock()
    file = folder / (f"rounds-{part[0]}.jsonl" if part[1] > 1 else "rounds.jsonl")
    start = time.time()
    end, count, broken = start + minutes * 60, 0, 0
    mine = (x for i, x in enumerate(tasks) if i % part[1] == part[0] - 1 and key(x) not in have)
    todo = iter(itertools.islice(mine, most) if most else mine)
    out = file.open("a", encoding="utf-8")

    def work():
        nonlocal count, broken
        p = subprocess.Popen(["node", "--max-semi-space-size=32", str(HERE / "rough.mjs"), str(where)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

        def give():
            with lock:
                x = next(todo, None) if time.time() < end else None
            if x:
                p.stdin.write(json.dumps({**x, "play": orders(x["mix"], x["seed"])}) + "\n")
            return bool(x)

        # Two at once, so that nobody waits for the next one.
        open_ = give() + give()
        while open_:
            line = p.stdout.readline()
            if not line:
                raise RuntimeError("node stopped in the middle of a round")
            open_ -= 1
            with lock:
                out.write(line)
                count += 1
                broken += '"broken":true' in line
                if count % 500 == 0:
                    out.flush()
                    print(f"{count} rounds, {count / (time.time() - start) * 60:.0f} a minute", file=sys.stderr, flush=True)
            open_ += give()
        p.stdin.close()
        p.wait()

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for f in [pool.submit(work) for _ in range(workers)]:
            f.result()
    out.close()
    spent = max(time.time() - start, 0.1)
    print(f"{count} full maps in {spent / 60:.1f} minutes, {count / spent * 60:.0f} a minute" + (f". {broken} of them broke off with an error" if broken else ""))
    return count


def everything(t):
    """The same tables with every tower ready, because the game leaves out the ones that aren't."""
    t = scenario.Tables(t)
    for k in t.names("towers"):
        t.set(f"towers.{k}.Ready", "True")
    return t


def exact(tasks, folder, h, t, workers, minutes):
    """Plays tasks with the game's own code. The results go into exact.jsonl."""
    files = everything(t).files()
    have, groups = {key(r) for r in rows(folder, "exact")}, {}
    for x in tasks:
        if key(x) not in have:
            groups.setdefault((x["map"], x["difficulty"]), []).append(x)
    # Each program opens a map once and then plays a few rounds on it.
    todo, lock, end = [l[i:i + 4] for l in groups.values() for i in range(0, len(l), 4)], threading.Lock(), time.time() + minutes * 60
    random.Random(1).shuffle(todo)

    def work(number):
        while time.time() < end:
            with lock:
                b = todo.pop() if todo else None
            if not b:
                return
            out = folder / f"work-{os.getpid()}-{number}"
            shutil.rmtree(out, ignore_errors=True)
            out.mkdir(parents=True)
            job = {"name": "mixes", "map": b[0]["map"], "switches": f"-Waves=Normal -Difficulty={b[0]['difficulty']}", "last_wave": 0, "garage": 0, "fast": True, "steps": 2, "style": "mixed", "player": {"skill": 0.6}, "first": [], "then": [],
                   "state": {"difficulty": b[0]["difficulty"], "driver": "NanaNitro", "acting": "NanaNitro", "car": "Buggy", "wave": 0, "mode": "Normal"}, "each": {str(x["seed"]): orders(x["mix"], x["seed"]) for x in b}, "seeds": [x["seed"] for x in b], "workers": 1, "files": files}
            (out / "job.json").write_text(json.dumps(job), encoding="utf-8")
            subprocess.run([str(h.BUILD / "play"), "job", str(h.REPO), str(h.maps()), str(out / "job.json"), str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for x in b:
                f = out / f"{x['seed']}.json"
                r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"result": "missing"}
                row = {**{k: x[k] for k in TASK}, **(short(r) if "car_damage" in r else {"result": r.get("result"), "won": False, "broken": True, "notes": r.get("notes")})}
                with lock, (folder / "exact.jsonl").open("a", encoding="utf-8") as to:
                    to.write(json.dumps(row, separators=(",", ":")) + "\n")
            shutil.rmtree(out, ignore_errors=True)

    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for f in [pool.submit(work, i) for i in range(workers)]:
            f.result()
    print(f"The exact rounds took {(time.time() - start) / 60:.1f} minutes")


def main(o, h):
    import mixes_report
    folder = h.RUNS / "mixes" / o.name
    folder.mkdir(parents=True, exist_ok=True)
    t = scenario.Tables(folder=o.data)
    part = tuple(int(x) for x in o.part.split("/"))
    if o.check or o.again:
        if not (h.BUILD / "play").exists():
            h.build(True)
        done = rows(folder)
        if not done:
            raise scenario.Wrong(f"there are no rounds called {o.name} yet")
        tasks = mixes_report.sample(done, o.check) if o.check else mixes_report.extremes(done, o.again)
        exact(tasks, folder, h, t, o.workers, o.minutes)
    elif not o.report:
        rough(line_up(Things(t)), folder, h, t, o.workers, o.minutes, o.rounds, part)
    mixes_report.show(folder, rows(folder), rows(folder, "exact"))
