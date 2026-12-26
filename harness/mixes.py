"""Thousands of different ways to play, a few rounds each: every tower alone, every pair, where to put them, few or many, what to upgrade, which weapons.

harness.py mixes --name v35 --minutes 30               plays as many as fit, and goes on where it stopped
harness.py mixes --name v35 --data folder              with other tables than the ones in data/
harness.py mixes --name v35 --part 2/4                 a quarter of them, for one of four computers. All parts end up in the same place
harness.py mixes --name v35 --check 100                plays 100 of them again with the game's own code and says how well both agree
harness.py mixes --name v35 --every 2                 every tower, alone and beside three others, twice on every map with the game's own code
harness.py mixes --name v35 --report                   only counts, plays nothing

The rounds are played by the rough stage, rough.mjs, which only moves numbers. Every round is one line in rounds.jsonl, with the mix that was played and what came of it. So later questions need no new rounds.
"""
import concurrent.futures, csv, hashlib, itertools, json, os, random, re, shutil, subprocess, sys, threading, time
from pathlib import Path

import scenario

HERE = Path(__file__).resolve().parent
TASK = ("group", "n", "map", "difficulty", "waves", "seed", "mix")
# MIX_MAPS="Corn Moon" plays other maps, and MIX_HAS=Whirlpool only the mixes with that tower.
MAPS, LEVELS, HAS = tuple(os.environ.get("MIX_MAPS", "Coast Redwater Dam").split()), ("Easy", "Medium", "Hard"), os.environ.get("MIX_HAS")
# MIX_STEPS=1 plays the exact rounds at 120 pictures a second, 2 at 60. The owner plays at about 110, and weapons hit differently at 60.
STEPS = int(os.environ.get("MIX_STEPS", 2))
# MIX_BEST=1 with --only good --garage 2 plays only the player who squeezes everything out: three setups, 14 rounds a map with --check 768.
# MIX_SWAP with it plays only the freezer setup, with one part changed: keep, "Freezer>Whirlpool", split=both, wants=crab or wants=other.
# MIX_REROLL=1 lets everybody roll for new cards once per wave and throw one thing out per round, as a player can. Only the exact rounds know it.
REROLL = os.environ.get("MIX_REROLL", "0") == "1"
# MIX_PAIRS=1 lets everybody build for a merged tower on purpose: two that fit side by side, and both finished first. Only the exact rounds know it.
PAIRS = os.environ.get("MIX_PAIRS", "0") == "1"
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
SHARES = [("sense", 46), ("planner", 10), ("average", 10), ("random", 7), ("pair", 13), ("alone", 6), ("nonsense", 4), ("good", 1), ("turned", 1), ("anywhere", 1), ("lean", 1)]
# The owner's own plan for a normal map (24 December): slowing towers and lasting damage close to where they land, then area damage and towers for big ones.
# good builds like that, turned stands the same towers the other way round, and anywhere puts them wherever they reach the most road. All three play and shop like the expert.
# lean is good with only three towers until wave 5, and everything into finishing one of them. clam is good with Clamantha as the second tower. Only the exact stage knows her.
PLAN, FRONT = ("good", "turned", "anywhere", "lean", "clam"), ("Freezer", "Whirlpool", "Lighthouse")
# How well they drive and how fast they decide, from 0 to 1.
SKILL = {"planner": 0.85, "random": 0.4, "nonsense": 0.3}


class Things:
    """What a mix can be made of, from the tables of this version."""

    def __init__(self, t, unknown=()):
        """unknown: towers that nobody may pick, although they are ready."""
        def col(table, name):
            return t.get(table)[0].index(name)
        rows = t.get("towers")[1:]
        self.towers = [r[0] for r in rows if r[0] not in UNKNOWN]
        self.ready = [r[0] for r in rows if r[col("towers", "Ready")] == "True" and r[0] not in unknown]
        self.paths = {r[0]: (r[col("towers", "PathA")], r[col("towers", "PathB")]) for r in rows}
        w = t.get("weapons")
        self.weapons = [r[0] for r in w[1:] if r[col("weapons", "Kind")] == "Weapon" and r[col("weapons", "Ready")] == "True"]
        s = t.get("super_weapons")
        at = {h: i for i, h in enumerate(s[0])}
        self.merges = [(r[0], r[at["Weapon1"]], r[at["Weapon2"]], [e for e in (r[at["EffectNeeded"]], r[at["Effect2"]]) if e != "None"], r[at["Ready"]] == "True") for r in s[1:]]
        self.effects = t.names("effects")
        # How many waves every map has. Some have their own ones.
        self.waves = {m[0]: sum(r[col("wave_scaling", "Mode")] == m[col("maps", "WaveMode")] for r in t.get("wave_scaling")[1:]) for m in t.get("maps")[1:]}
        self.keys = {x: {e for m in self.merges if x in m[1:3] for e in m[3]} for x in self.weapons}


def together(d, th):
    """Four weapons that share their effects, two of them for a merge."""
    first = d.choice([x for x in th.merges if x[4]] or th.merges)
    want = [w for w in first[1:3] if w in th.weapons]
    keys = set().union(*(th.keys[w] for w in want)) if want else set()
    rest = sorted((w for w in th.weapons if w not in want), key=lambda w: (-len(th.keys[w] & keys), d.random()))
    return want + rest[:4 - len(want)]


def mix(group, n, th):
    """Mix number n of a group. The same number always is the same mix, as long as the game has the same towers and weapons."""
    d = random.Random(f"{'plan' if group in PLAN else group} {n}")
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
        m["wants"] = together(d, th)
    elif group == "average":
        m["kinds"] = kinds(th.ready, 4)
        # Nobody who thinks a little builds five of those who only help the others.
        m["at_most"] = {"Bank": 2, "MaxVolume": 2}
        m.update(towers=d.choice([20, 25, 30]), per_wave=d.choice([1.5, 2]), order=d.choice(["half", "good"]), cards="robot", split=d.choice(["more car", "both", "both", "more towers"]))
    elif group in ("random", "nonsense"):
        # random picks everything by chance, but builds beside roads. nonsense doesn't even do that.
        m["kinds"] = kinds(th.ready if group == "random" else th.towers, 4)
        m.update(towers=d.randint(10, 35), full=35, per_wave=d.choice([1, 1.5, 2, 3]), place="robot" if group == "random" else "random", next="random", order="random", cards="random", split=d.choice(["more car", "both", "more towers"]))
    elif group in ("pair", "alone"):
        m["kinds"] = list(n)
    elif group in PLAN:
        front = [d.choice(["Freezer", "Whirlpool"]), "Lighthouse"]
        behind = ["WaterCannon", d.choice(["RampTower", "LightningTower", "GiantFan"])]
        m["kinds"] = front + behind
        m.update(skill=0.95, towers=35, per_wave=2.5, full=17, split=d.choice(["more car", "both"]), cards=d.choice(["robot", "plan"]))
        if m["cards"] == "plan":
            m["wants"] = together(d, th)
        m["spots"] = {} if group == "anywhere" else {k: "start" if (k in front) == (group != "turned") else "behind" for k in m["kinds"]}
        if group == "lean":
            m["lean"] = 5
        if group == "clam":
            m["second"] = "Bank"
            m["kinds"].append("Bank")
    m["paths"] = {k: d.choice("ab") for k in m["kinds"]}
    if group in PLAN:
        # Boiling water burns and aims at the strongest. The others are the paths that won more often.
        m["paths"].update({k: v for k, v in (("WaterCannon", "b"), ("Freezer", "a"), ("Lighthouse", "b")) if k in m["paths"]})
    return m


def orders(m, seed):
    """The mix as the harness understands it."""
    s = SPLIT[m["split"]]
    p = {"to_crowd": float(os.environ.get("MIX_CROWD", 0)), "weapons": 4, "careless": 0, **{k: m[k] for k in ("skill", "towers", "full", "per_wave", "place", "next", "order", "cards", "hold_at", "hold_near", "wants", "paths")}, "spots": m.get("spots", {}), "at_most": m.get("at_most", {}), "lean": m.get("lean", 0), **({"second": m["second"]} if "second" in m else {}), **{k: s[k] for k in ("fight", "chests", "stars", "keep_away")}}
    if REROLL:
        p["reroll"] = True
    if PAIRS:
        p["pairs"] = True
    p["towers"] = min(p["towers"], s.get("towers", 99))
    p["full"] = max(1, min(p["full"], (p["towers"] + 1) // 2 if m["order"] == "half" else p["towers"]))
    # Every round of a mix has its own small tastes, but no strong ones.
    d = random.Random(seed)
    p["likes"] = {k: round(0.8 + 0.4 * d.random(), 2) for k in m["kinds"]}
    if "second" in m:
        # One of them is enough.
        p["likes"][m["second"]] = 0.05
    return {"style": "mixed", "player": p, "state": {"picked": m["kinds"], "kinds": m["kinds"]}}


def line_up(th, only=None, level=None):
    """All mixes in the order they are played. It never ends: whoever has more time plays more of them."""
    shares = [(g, 100 / len(only)) for g in only] if only else SHARES
    alone = [(k,) for k in th.towers]
    pairs = list(itertools.combinations(th.towers, 2))
    random.Random(7).shuffle(pairs)
    of = {"alone": itertools.cycle(alone), "pair": itertools.cycle(pairs)}
    count, dice = dict.fromkeys((g for g, _ in shares), 0), random.Random(11)
    done = 0
    while True:
        # The groups take turns, so that every moment is a good one to stop.
        done += 1
        g = max(shares, key=lambda x: x[1] * done / 100 - count[x[0]])[0]
        n = next(of[g]) if g in of else count[g]
        turn = count[g] // {"alone": len(alone), "pair": len(pairs)}[g] if g in of else 0
        count[g] += 1
        if level:
            where = [(m, level) for m in MAPS]
        elif g in ("planner", "average", "random", *PLAN):
            # Easy is won nearly every time, and those long rounds cost the most, so one of them has to do.
            where = [(m, l) for m in MAPS for l in ("Medium", "Hard")] + [(MAPS[count[g] % 3], "Easy")]
        elif g == "nonsense":
            where = [(MAPS[count[g] % 3], "Medium")]
        else:
            where = [(m, "Medium") for m in MAPS] + [(dice.choice(MAPS), "Hard")]
        for i, (m, l) in enumerate(where):
            yield {"group": g, "n": "+".join(n) if g in of else n, "map": m, "difficulty": l, "waves": th.waves[m], "seed": int(hashlib.md5(f"{g} {n} {turn} {m} {l}".encode()).hexdigest()[:7], 16) + 1, "mix": mix(g, n, th)}


# Whoever stands next to the tower that is tried. All of them are ordinary ones that hit crowds.
BESIDE = ("WaterCannon", "RampTower", "LightningTower")


def every(t, times):
    """Every tower there is, for the exact stage: only that one, and that one together with three others."""
    waves = Things(t).waves
    for k in t.names("towers"):
        for g, kinds in ("only", [k]), ("beside", [k, *[x for x in BESIDE if x != k]]):
            for turn in range(times):
                for m in MAPS:
                    # The same dice for every tower, so that they all get the same chances.
                    d = random.Random(f"{turn} {m}")
                    x = {"skill": 0.6, "towers": 30, "full": 15, "per_wave": 2, "place": "robot", "next": "even", "order": "half", "cards": "plan", "split": "both", "wants": [], "hold_at": "", "hold_near": "", "kinds": kinds, "paths": {q: d.choice("ab") for q in kinds}}
                    # The paths take turns, so both get their chance.
                    x["paths"][k] = "ab"[(turn + MAPS.index(m)) % 2]
                    yield {"group": g, "n": k, "map": m, "difficulty": "Medium", "waves": waves[m], "seed": int(hashlib.md5(f"{g} {k} {turn} {m}".encode()).hexdigest()[:7], 16) + 1, "mix": x}


def by_wave(r, prices):
    """What every kind of tower did in every wave: how many stood, what they are worth with all their upgrades, and their damage."""
    now, out, events = {}, [], sorted((e for e in r.get("events", []) if e.get("what") in ("built", "upgraded")), key=lambda e: e["t"])
    for w in r.get("waves", []):
        while events and events[0]["wave"] <= w["wave"]:
            e = events.pop(0)
            kind, _, level = e["tower"].partition(" ")
            now[e["tower_x"], e["tower_y"]] = kind, prices.get((kind, *(int(x) for x in level.split("/")))) if re.fullmatch(r"\d/\d", level) else None
        kinds = {}
        for kind, worth in now.values():
            x = kinds.setdefault(kind, [0, 0, round(w["done_by"].get(kind, 0))])
            x[0] += 1
            x[1] += worth or 0
        out.append(kinds)
    return out


def worth(t):
    """What a tower costs with its upgrades, for every kind and level."""
    up, out = {}, {}
    for r in t.get("tower_upgrades")[1:]:
        up[r[1], r[2], int(r[3])] = float(r[5])
    head = t.get("towers")[0]
    for r in t.get("towers")[1:]:
        x = dict(zip(head, r))
        for a in range(7):
            for b in range(7):
                out[x["Name"], a, b] = float(x["BuildXp"]) + sum(up.get((x["Name"], x["PathA"], i), 0) for i in range(1, a + 1)) + sum(up.get((x["Name"], x["PathB"], i), 0) for i in range(1, b + 1))
    return out


def short(r, prices):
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
    keep = {k: r.get(k) for k in ("result", "wave", "seconds", "tank", "around", "car_damage", "tower_damage", "least_car", "kills", "xp_earned", "xp_left", "repairs", "chests", "speed", "damage_by", "tower_damage_by", "tank_lost_by", "tank_half_seconds", "car_lost_by", "towers", "carries", "supers", "car_beat", "notes", "took", "bosses", "stands", "pair_from", "merged_in", "merged_into")}
    return {**keep, "won": r.get("result") == "won", "stood": (r.get("stood") or [[0] * 7])[-1][1:], "by_wave": [x[:3] for x in r.get("stood", [])], "lost": [[round(w["tank_lost"], 1), round(w["car_lost"]), w["kills"], round(w["seconds"]), w["xp_earned"]] for w in r.get("waves", [])], "car_share": round(r["car_damage"] / whole, 3), "held": held, "work": by_wave(r, prices), "earned": {k: [len(v), round(sum(v))] for k, v in earned.items()}}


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


def stage(folder, h, t, data_dir=None):
    """The simple simulation with the tables of this version, in a place of its own. Rebuilt whenever inputs change."""
    import run_guard
    out, repo = folder / "stage", h.REPO
    sfp, sparts = run_guard.stage_fingerprint(h, t, data_dir)
    marker = out / "fingerprint.json"
    if out.exists() and marker.is_file():
        try:
            if json.loads(marker.read_text(encoding="utf-8")).get("fingerprint") == sfp:
                return out
        except (OSError, json.JSONDecodeError):
            pass
    new = folder / "stage-new"
    shutil.rmtree(new, ignore_errors=True)
    shutil.copytree(repo / "sim", new / "sim")
    shutil.copytree(repo / "data", new / "data")
    if data_dir and Path(data_dir).is_dir():
        for f in Path(data_dir).glob("*.csv"):
            shutil.copy(f, new / "data" / f.name)
    for name in t.changed:
        with (new / "data" / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(t.get(name))
    for f in [Path("Game/Source/WipeoutBuggy/BuggyTuning.h"), *(p.relative_to(repo) for p in (repo / "Game/Config").glob("Default*.ini"))]:
        (new / f.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / f, new / f)
    (new / "fingerprint.json").write_text(json.dumps({"fingerprint": sfp, "parts": sparts}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    shutil.rmtree(out, ignore_errors=True)
    new.rename(out)
    return out


def rough(tasks, folder, h, t, workers, minutes, most, part=(1, 1), data_dir=None, fresh=False):
    """Plays the tasks that aren't played yet until the time or the number is up. One node for every core, each gets a new round as soon as it has finished one."""
    import run_guard
    fp, parts = run_guard.rough_fingerprint(h, t, maps=MAPS, crowd=float(os.environ.get("MIX_CROWD", 0)), data_dir=data_dir)
    run_guard.guard_jsonl(folder, "rounds", fp, parts, fresh=fresh)
    where, have, lock = stage(folder, h, t, data_dir), {key(r) for r in rows(folder)}, threading.Lock()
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
            row = json.loads(line)
            row["fingerprint"] = fp
            stamped = json.dumps(row, separators=(",", ":")) + "\n"
            with lock:
                out.write(stamped)
                count += 1
                broken += bool(row.get("broken"))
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


def exact(tasks, folder, h, t, workers, minutes, garage=0, data_dir=None, fresh=False):
    """Plays tasks with the game's own code. The results go into exact.jsonl."""
    import run_guard
    if tasks:
        h.maps()
    fp, parts = run_guard.exact_fingerprint(h, t, maps=MAPS, steps=STEPS, crowd=float(os.environ.get("MIX_CROWD", 0)), garage=garage, data_dir=data_dir)
    info = run_guard.guard_jsonl(folder, "exact", fp, parts, fresh=fresh)
    if info["archived"]:
        print(f"Moved {len(info['archived'])} old file(s) to {folder / 'archive'} (new fingerprint {fp})", flush=True)
    files, prices = everything(t).files(), worth(t)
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
            job = {"name": "mixes", "map": b[0]["map"], "switches": f"-Waves=Normal -Difficulty={b[0]['difficulty']}", "last_wave": 0, "garage": garage, "fast": True, "steps": STEPS, "style": "mixed", "player": {"skill": 0.6}, "first": [], "then": [],
                   "state": {"difficulty": b[0]["difficulty"], "driver": "NanaNitro", "acting": "NanaNitro", "car": "Buggy", "wave": 0, "mode": "Normal"}, "each": {str(x["seed"]): orders(x["mix"], x["seed"]) for x in b}, "seeds": [x["seed"] for x in b], "workers": 1, "files": files}
            (out / "job.json").write_text(json.dumps(job), encoding="utf-8")
            subprocess.run([str(h.BUILD / "play"), "job", str(h.REPO), str(h.maps()), str(out / "job.json"), str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for x in b:
                f = out / f"{x['seed']}.json"
                r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"result": "missing"}
                row = {"fingerprint": fp, **{k: x[k] for k in TASK}, **(short(r, prices) if "car_damage" in r else {"result": r.get("result"), "won": False, "broken": True, "notes": r.get("notes")})}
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
    fresh = getattr(o, "fresh", False)
    if o.check or o.again or o.every:
        if not (h.BUILD / "play").exists():
            h.build(True)
        done = rows(folder)
        if not done and not o.every and not o.only:
            raise scenario.Wrong(f"there are no rounds called {o.name} yet")
        tasks = every(t, o.every) if o.every else list(itertools.islice(line_up(Things(t), o.only.split(","), o.level), o.check)) if o.check and o.only else mixes_report.sample(done, o.check) if o.check else mixes_report.extremes(done, o.again)
        tasks = [x for x in tasks if not HAS or HAS in x["mix"]["kinds"]]
        if os.environ.get("MIX_BEST"):  # a count's min-maxer: the two setups that won most so far with a plan for the cards, and one around Big Phony
            import copy
            best = {("Whirlpool", "Lighthouse", "WaterCannon", "LightningTower", "both"), ("Freezer", "Lighthouse", "WaterCannon", "GiantFan", "more car")}
            tasks = [x for x in tasks if x["mix"]["cards"] == "plan" and (*x["mix"]["kinds"], x["mix"]["split"]) in best]
            more = []
            for x in tasks:
                if "LightningTower" in x["mix"]["kinds"]:
                    y = copy.deepcopy(x); m = y["mix"]; m["kinds"] = ["Decoy" if k == "LightningTower" else k for k in m["kinds"]]
                    m["spots"] = {("Decoy" if k == "LightningTower" else k): ("start" if k == "LightningTower" else v) for k, v in m["spots"].items()}
                    m["paths"] = {("Decoy" if k == "LightningTower" else k): ("a" if k == "LightningTower" else v) for k, v in m["paths"].items()}
                    y["n"] = y.get("n", 0) + 100; more.append(y)
            tasks = tasks + more if os.environ["MIX_BEST"] != "phony" else more
            sw = os.environ.get("MIX_SWAP")  # the freezer setup with one part swapped, to see which part carries it
            if sw:
                tasks = [copy.deepcopy(x) for x in tasks if "Freezer" in x["mix"]["kinds"]]
                for x in tasks:
                    m = x["mix"]
                    for part in sw.split(","):
                        if ">" in part:
                            a, b = part.split(">"); pa = {"Whirlpool": "a", "LightningTower": "b"}[b]
                            m["kinds"] = [b if k == a else k for k in m["kinds"]]
                            m["spots"] = {(b if k == a else k): v for k, v in m["spots"].items()}
                            m["paths"] = {(b if k == a else k): (pa if k == a else v) for k, v in m["paths"].items()}
                        elif part == "split=both": m["split"] = "both"
                        elif part == "wants=crab": m["wants"] = ["CrabCrew", "PopcornCannon", "FlipFlopLauncher", "SawWheels"]
                        elif part == "wants=other": m["wants"] = ["PopcornCannon", "FlipFlopLauncher", "LaserHeadlights", "LightningLink"]
                    x["n"] = x.get("n", 0) + 1000 + sum(map(ord, sw))
        exact(tasks, folder, h, t, o.workers, o.minutes, o.garage, data_dir=o.data, fresh=fresh)
    elif not o.report:
        rough(line_up(Things(t, UNKNOWN), o.only and o.only.split(","), o.level), folder, h, t, o.workers, o.minutes, o.rounds, part, data_dir=o.data, fresh=fresh)
    mixes_report.show(folder, rows(folder), rows(folder, "exact"))
