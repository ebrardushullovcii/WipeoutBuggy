"""Reads scenario files. What can stand in one is described in docs/harness.md."""
import csv, io, itertools, os, re
from pathlib import Path

REPO = Path(os.environ.get("HARNESS_REPO") or Path(__file__).resolve().parent.parent)  # another checkout, to compare two versions of the game
DATA = REPO / "data"


class Wrong(Exception):
    """Something in a scenario that can't be meant like that. The text is for whoever wrote it."""


# ---------------------------------------------------------------- the game's tables

class Tables:
    """data/*.csv with changes on top. Only what changed is handed to the game."""

    def __init__(self, changed=None, folder=None):
        self.rows, self.changed = {}, set(changed.changed) if changed else set()
        if folder:
            if not folder.is_dir():
                raise Wrong(f"there is no folder {folder}")
            for f in folder.glob("*.csv"):
                if not (DATA / f.name).exists() or f.read_text(encoding="utf-8-sig") != (DATA / f.name).read_text(encoding="utf-8-sig"):
                    self.rows[f.stem] = [r for r in csv.reader(io.StringIO(f.read_text(encoding="utf-8-sig"))) if r]
                    self.changed.add(f.stem)
        if changed:
            self.rows = {k: [list(r) for r in v] for k, v in changed.rows.items()}

    def get(self, name):
        if name not in self.rows:
            f = DATA / f"{name}.csv"
            if not f.exists():
                near = ", ".join(sorted(p.stem for p in DATA.glob("*.csv") if name[:4].lower() in p.stem.lower()))
                raise Wrong(f"there is no table data/{name}.csv" + (f", maybe {near}" if near else ""))
            self.rows[name] = [r for r in csv.reader(io.StringIO(f.read_text(encoding="utf-8-sig"))) if r]
        return self.rows[name]

    def names(self, name):
        return [r[0] for r in self.get(name)[1:]]

    def cell(self, table, row, column):
        t = self.get(table)
        if column not in t[0]:
            raise Wrong(f"{table} has no column {column}. It has {', '.join(t[0])}")
        if table == "rules" and column == "Value":
            pass
        found = [r for r in t[1:] if r[0].lower() == row.lower()]
        if not found:
            raise Wrong(f"{table} has no row {row}." + near(row, self.names(table)))
        return found[0][t[0].index(column)]

    def set(self, path, value):
        """enemies.Surfer.Health, or rules.TankHealth. A star stands for every row. The value is a new number, or *1.5, +3, -10%."""
        if " and " in path:
            for one in path.split(" and "):
                self.set(one.strip(), value)
            return
        parts = path.split(".")
        if len(parts) == 2 and parts[0] in ("rules", "endless", "surprises"):
            parts.append("Value")
        if len(parts) != 3:
            raise Wrong(f"'{path}' should be table.row.column, like enemies.Surfer.Health")
        table, row, column = parts
        t = self.get(table)
        heads = {h.lower(): i for i, h in enumerate(t[0])}
        if column.lower() not in heads:
            raise Wrong(f"{table} has no column {column}. It has {', '.join(t[0][1:])}")
        i, hits = heads[column.lower()], 0
        pattern = re.compile("^" + re.escape(row).replace(r"\*", ".*") + "$", re.I)
        for r in t[1:]:
            if pattern.match(r[0]):
                r[i] = changed(r[i], value)
                hits += 1
        if not hits:
            raise Wrong(f"{table} has no row {row}." + near(row, self.names(table)))
        self.changed.add(table)

    def files(self, only=None):
        out = {}
        for name in sorted(self.changed if only is None else only):
            f = io.StringIO()
            csv.writer(f, lineterminator="\n").writerows(self.rows[name])
            out[name + ".csv"] = f.getvalue()
        return out


def near(word, names):
    import difflib
    close = difflib.get_close_matches(word, names, 3, 0.5)
    return f" Maybe {' or '.join(close)}?" if close else ""


def changed(old, new):
    new = new.strip()
    m = re.fullmatch(r"([*+-])\s*([\d.]+)(%?)", new)
    if not m or (new[0] == "-" and not m[3]):
        return new
    try:
        was = float(old)
    except ValueError:
        raise Wrong(f"'{old}' isn't a number, so {new} can't be worked out")
    by = float(m[2])
    v = was * by if m[1] == "*" else was * (1 + (by if m[1] == "+" else -by) / 100) if m[3] else was + by
    return f"{v:.6g}"


# ---------------------------------------------------------------- players

# What the robot in RoundTest.cpp can be told. "game" ones are its own, the others are made from them.
# By itself it stops at 9 towers, or 5 and 15 for car and tower, however much XP it has. The owner wants three to four times as many by the end of a round
# (23 December), and there is enough XP for them, so players here go on building. "like the game's robot" still stops where the robot does.
# At the end of a map there should be about 30 towers, half of them fully upgraded and the rest about half, and on the car about 4 weapons with their mini
# evolution or 1 or 2 merged ones (also 23 December). mixed, tower and expert play towards that: "full" and "weapons" are the plan in Rounds.cpp.
MANY = {"mixed": {"towers": 30, "per_wave": 2, "full": 15, "weapons": 4}, "car": {"towers": 12, "per_wave": 0.8}, "tower": {"towers": 35, "per_wave": 2.5, "full": 17, "weapons": 4}, "idle": {}}
PLAYERS = {
    "mixed": ("mixed", {}), "car": ("car", {}), "tower": ("tower", {}), "idle": ("idle", {}),
    "rammer": ("car", {"towers": 0, "per_wave": 0, "fight": 1, "keep_away": 0, "chests": 0, "stars": 0.2}),
    "driver": ("car", {"towers": 0, "per_wave": 0, "fight": 1, "keep_away": 6, "chests": 1, "stars": 0.3}),
    "builder": ("tower", {"fight": 0.02, "keep_away": 14, "chests": 0.1, "stars": 1.3}),
    "beginner": ("mixed", {"skill": 0.15, "careless": 0.5, "chests": 0.4, "towers": 18, "per_wave": 1.2, "weapons": 0}),
    "expert": ("mixed", {"skill": 0.95, "chests": 0.9, "towers": 35, "per_wave": 2.5, "full": 17}),
    "goal builder": ("mixed", {**MANY["mixed"], "skill": 0.6, "goal_paths": 2, "goal_wallet": 0, "buy_between": 1}),
    # The three that mixes.py plays most. random takes everything by chance, average is the plan above, and planner looks at what comes, builds where most of them walk and takes cards that belong together.
    "random": ("mixed", {"skill": 0.4, "careless": 0, "full": 35, "next": "random", "order": "random", "cards": "random"}),
    "average": ("mixed", {"skill": 0.6, "careless": 0, "fight": 0.7, "chests": 0.65, "stars": 0.8, "keep_away": 7}),
    "planner": ("mixed", {"skill": 0.85, "careless": 0, "fight": 0.7, "chests": 0.65, "stars": 0.8, "keep_away": 7, "place": "smart", "next": "fits", "cards": "plan", "hold_near": "close"}),
}
KNOBS = {"between waves": "buy_between", "goal paths": "goal_paths", "goal wallet": "goal_wallet", "skill": "skill", "towers": "towers", "towers per wave": "per_wave", "stars": "stars", "fight": "fight", "keep away": "keep_away", "chests": "chests", "careless": "careless", "full towers": "full", "weapons": "weapons", "to crowd": "to_crowd", "special squares": "special", "tricks": "tricks"}


def player(text, into):
    words = [w.strip() for w in text.split(",") if w.strip()]
    for w in words:
        if w.lower() in PLAYERS:
            into["style"], extra = PLAYERS[w.lower()][0], PLAYERS[w.lower()][1]
            into["player"].update(extra)
            into["who"] = w.lower()
            continue
        m = re.fullmatch(r"likes\s+(\w+)(?:\s+([\d.]+))?", w, re.I)
        if m:
            into["player"].setdefault("likes", {})[m[1]] = float(m[2] or 5)
            continue
        m = re.fullmatch(r"avoids\s+(\w+)", w, re.I)
        if m:
            into["player"].setdefault("likes", {})[m[1]] = 0.01
            continue
        m = re.fullmatch(r"path\s+(\w+)\s+([ab])", w, re.I)
        if m:
            into["player"].setdefault("paths", {})[m[1]] = m[2].lower()
            continue
        m = re.fullmatch(r"builds only\s+(.+)", w, re.I)
        if m:
            into["player"]["builds"] = m[1].split()
            continue
        m = re.fullmatch(r"([a-z ]+?)\s+(-?[\d.]+)", w, re.I)
        if m and m[1].lower() in KNOBS:
            into["player"][KNOBS[m[1].lower()]] = float(m[2])
            continue
        raise Wrong(f"the player can't be '{w}'. Known are {', '.join(PLAYERS)}, and {', '.join(KNOBS)} with a number, likes X, avoids X, path Tower a, builds only X Y")


# ---------------------------------------------------------------- things that happen

def number(s):
    return float(s.replace(",", ""))


def action(text, tables):
    """One thing to do, as the C++ side wants it. New numbers in the middle of a round come with the whole table."""
    word, _, rest = text.strip().partition(" ")
    word, rest = word.rstrip(":").lower(), rest.strip()
    n = r"(-?[\d.]+)"
    if word == "tower":
        m = re.fullmatch(rf"(\w+)(?:\s+(\d)/(\d))?(?:\s+(?:at\s+{n}[\s,]+{n}|on square\s+(\d+)))?", rest)
        if not m:
            raise Wrong(f"a tower looks like 'WaterCannon 3/2 at 47 135' or 'Freezer 0/4 on square 3', not '{rest}'")
        known(m[1], tables, "towers")
        a = {"do": "tower", "kind": m[1], "a": int(m[2] or 0), "b": int(m[3] or 0)}
        if m[4]:
            a.update(x=float(m[4]), y=float(m[5]))
        if m[6]:
            a["square"] = int(m[6])
        return a
    if word == "upgrade":
        m = re.fullmatch(r"(?:tower )?(\d+) to (\d)/(\d)", rest)
        if not m:
            raise Wrong(f"an upgrade looks like 'upgrade 2 to 3/2', where 2 is the second tower, not '{rest}'")
        return {"do": "upgrade", "tower": int(m[1]), "a": int(m[2]), "b": int(m[3])}
    if word == "merge":
        m = re.fullmatch(r"(\d+)(?: and| with)? (\d+)", rest)
        if not m:
            raise Wrong("a merge looks like 'merge 1 and 2', the first and the second tower")
        return {"do": "merge", "tower": int(m[1]), "with": int(m[2])}
    if word == "knock":
        return {"do": "knock", "tower": int(rest.split()[-1])}
    if word in ("weapon", "effect"):
        m = re.fullmatch(r"(\w+)(?:\s+(\d+))?", rest)
        if not m:
            raise Wrong(f"a {word} looks like '{word} SharkPack 3', not '{rest}'")
        if word == "weapon" and m[1] in tables.names("super_weapons"):
            pass
        else:
            known(m[1], tables, word + "s")
        return {"do": word, "name": m[1], "level": int(m[2] or 1)}
    if word == "drop":
        # A car with no weapon left gets its own back at level 1, as the real game does with such a start file. ", none instead" keeps it bare,
        # for a scene that measures something else. The real game can't play that.
        name, comma, more = rest.partition(",")
        if comma and more.strip().lower() != "none instead":
            raise Wrong(f"a drop looks like 'drop: SharkPack' or 'drop: SquirtGun, none instead', not '{rest}'")
        return {"do": "drop", "name": name.strip(), **({"bare": True} if comma else {})}
    if word == "item":
        known(rest, tables, "items")
        return {"do": "item", "name": rest}
    if word in ("xp", "tank", "health"):
        m = re.fullmatch(r"([+-]?)\s*([\d.]+)%?", rest)
        if not m:
            raise Wrong(f"'{text}' needs a number")
        return {"do": word, "to": float(m[1] + m[2]), "add": bool(m[1])}
    if word in ("enemies", "spawn"):
        m = re.fullmatch(rf"(\d+)\s+(\w+)(?:\s+on road\s+(\d+))?(?:\s+at\s+{n})?(?:\s+near\s+{n}[\s,]+{n})?(?:\s+health\s+{n})?", rest)
        if not m:
            raise Wrong(f"enemies look like '30 Surfer on road 1 at 100' or '5 TowerBreaker near 20 -40', not '{rest}'")
        known(m[2], tables, "enemies")
        a = {"do": "spawn", "count": int(m[1]), "kind": m[2], "road": int(m[3] or 0), "along": float(m[4] or 0)}
        if m[5]:
            a.update(x=float(m[5]), y=float(m[6]))
        if m[7]:
            a["health"] = float(m[7])
        return a
    if word == "set":
        path, value = split(rest)
        tables.set(path, value)
        return {"do": "numbers", "files": tables.files()}
    if word == "f1":
        path, value = split(rest) if "=" in rest else (rest, "")
        return {"do": "f1", "line": path, "to": value}
    if word in ("driver", "car"):
        known(rest, tables, word + "s")
        return {"do": word, "name": rest}
    if word == "player":
        into = {"player": {}}
        player(rest, into)
        return {"do": "player", **into["player"]}
    if word == "place":
        v = [float(x) for x in re.findall(r"-?[\d.]+", rest)]
        return {"do": "place", "x": v[0], "y": v[1], "yaw": v[2] if len(v) > 2 else 0, "speed": v[3] if len(v) > 3 else 0}
    if word == "clear":
        return {"do": "clear"}
    if word == "photo":
        return {"do": "photo", "name": rest or "photo"}
    raise Wrong(f"nobody knows how to do '{text}'")


def split(text):
    if "=" not in text:
        raise Wrong(f"'{text}' needs a =")
    a, b = text.split("=", 1)
    return a.strip(), b.strip()


def known(name, tables, table):
    if name not in tables.names(table):
        raise Wrong(f"{table} has no {name}." + near(name, tables.names(table)))


# ---------------------------------------------------------------- a whole file

def wave_line(text, wave, mode, tables, fresh):
    """40 Surfer in groups of 10 on road 1 from 5 over 30. The first line for a wave throws out what was in it."""
    m = re.fullmatch(r"(\d+)\s+(\w+)(?:\s+in groups of\s+(\d+))?(?:\s+on road\s+(\d+))?(?:\s+from\s+([\d.]+))?(?:\s+over\s+([\d.]+))?", text)
    if not m:
        raise Wrong(f"a wave looks like '40 Surfer in groups of 10 on road 1 from 5 over 30', not '{text}'")
    known(m[2], tables, "enemies")
    t = tables.get("waves")
    at = {h: i for i, h in enumerate(t[0])}
    if fresh:
        t[1:] = [r for r in t[1:] if not (r[at["Mode"]] == mode and r[at["Wave"]] == str(wave))]
    row = [""] * len(t[0])
    for k, v in dict(Name=f"X{wave}_{len(t)}_{m[2]}", Mode=mode, Wave=wave, Enemy=m[2], Count=m[1], GroupSize=m[3] or min(int(m[1]), 8), Road=m[4] or 0, StartSecond=m[5] or 0, OverSeconds=m[6] or 20).items():
        row[at[k]] = str(v)
    t.append(row)
    tables.changed.add("waves")


SHORT = {"test": "Playtest"}


def check_frames(spec):
    """Validates a 'frames:' spec: steady, jitter <lo>-<hi> (ms), spike <lo>-<hi> every <sec>, pause <sec> at <when>, unclamped."""
    for raw in re.split(r"[,+;]", spec):
        part = raw.strip().lower()
        if not part or part in ("steady", "unclamped"):
            continue
        if m := re.fullmatch(r"jitter\s+(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?", part):
            lo = float(m[1])
            hi = float(m[2]) if m[2] is not None else lo
            if lo <= 0 or hi <= 0:
                raise Wrong(f"frames '{raw.strip()}': jitter values must be above 0")
            continue
        if m := re.fullmatch(r"spike\s+(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?\s+every\s+(\d+(?:\.\d+)?)", part):
            lo = float(m[1])
            hi = float(m[2]) if m[2] is not None else lo
            period = float(m[3])
            if lo <= 0 or hi <= 0 or period <= 0:
                raise Wrong(f"frames '{raw.strip()}': spike size and period must be above 0")
            continue
        if m := re.fullmatch(r"pause\s+(\d+(?:\.\d+)?)\s+at\s+(\d+(?:\.\d+)?)", part):
            dur, when = float(m[1]), float(m[2])
            if dur <= 0 or when < 0:
                raise Wrong(f"frames '{raw.strip()}': pause duration must be above 0")
            continue
        raise Wrong(f"frames doesn't know '{raw.strip()}'. Use steady, jitter 8-25, spike 50-250 every 4, pause 3 at 15, or unclamped")
    return spec.strip()


def build(lines, name, beside=Path()):
    """The lines of one variant, turned into a job for the C++ side."""
    other = next((v for _, k, v in reversed(lines) if k == "data"), None)
    tables, job = Tables(folder=beside / other if other else None), {"name": name, "player": {}, "style": "mixed", "first": [], "then": []}
    state, one, seen_waves, plain = {}, {}, set(), False
    # First everything that other lines depend on.
    for no, key, value in lines:
        if key in ("map", "difficulty", "waves", "car", "driver", "garage", "bring", "film", "moments", "seconds", "rounds", "seed", "fps", "frames", "loot", "reroll", "checksum", "like the game's robot", "thumbs", "flip_jumps"):
            one[key] = value
    race_ = {k: v for _, k, v in lines}
    if "race" in race_:
        import race
        return race.build(race_, lines, name, tables)
    where = one.get("map", "Coast")
    known(where, tables, "maps")
    known(one.get("difficulty", "Medium"), tables, "difficulties")
    known(one.get("car", "Buggy"), tables, "cars")
    known(one.get("driver", "NanaNitro"), tables, "drivers")
    waves = one.get("waves", "all").lower()
    own = tables.cell("maps", where, "WaveMode")
    mode = "Playtest" if waves.startswith("test") else "First" if waves == "first" else "Normal"
    listed = mode if mode != "Normal" else own
    first, last = 1, 0
    m = re.fullmatch(r"(?:(\d+)\s*-\s*)?(\d+)", waves)
    if m:
        first, last = int(m[1] or 1), int(m[2])
    elif m := re.fullmatch(r"(\d+)\s*-\s*(end|all)", waves):
        first = int(m[1])
    elif m := re.fullmatch(r"endless(?:\s+(\d+))?", waves):
        job["endless"], last = True, 15 + int(m[1] or 10)
    elif waves not in ("all", "test", "first"):
        raise Wrong(f"waves can be 8, 5-15, all, test, first or endless 10, not '{waves}'")
    job.update(map=where, switches=f"-Waves={mode} -Difficulty={one.get('difficulty', 'Medium')}", last_wave=last, garage=int(one.get("garage", 1)))
    for no, key, value in lines:
        try:
            if key in one or key in ("name", "data"):
                continue
            if key == "player":
                player(value, job)
            elif key == "set":
                path, v = split(value)
                tables.set(path, v)
            elif key == "f1":
                job["first"].append(action("f1 " + value, tables))
            elif m := re.fullmatch(r"wave (\d+)", key):
                wave_line(value, int(m[1]), listed, tables, int(m[1]) not in seen_waves)
                seen_waves.add(int(m[1]))
            elif m := re.fullmatch(r"in wave (\d+)(?: after ([\d.]+))?", key):
                job["then"].append(("later", {"wave": int(m[1]), "second": float(m[2] or 0)}, value))
            elif m := re.fullmatch(r"before wave (\d+)", key):
                job["then"].append(("later", {"wave": int(m[1]), "before": True}, value))
            elif m := re.fullmatch(r"after ([\d.]+)", key):
                job["then"].append(("later", {"wave": 0, "second": float(m[1])}, value))
            elif key in ("xp", "tank", "health", "tower", "merge", "upgrade", "knock", "weapon", "effect", "drop", "item", "enemies", "place", "clear"):
                a = action(f"{key} {value}", tables)
                if a["do"] == "spawn":
                    a["wave"], a["second"] = first, 0
                    job["then"].append(("done", a, None))
                else:
                    job["first"].append(a)
            else:
                raise Wrong(f"nobody knows what '{key}' means")
        except Wrong as e:
            raise Wrong(f"line {no}: {e}")
    job["files"] = tables.files()
    # What changes on the way changes the tables as they are by then.
    later, then = Tables(tables), []
    for kind, a, text in job["then"]:
        then.append(a if kind == "done" else {**action(text, later), **a})
    job["then"] = then
    if "like the game's robot" not in one:
        driver = one.get("driver", "NanaNitro")
        state = {"difficulty": one.get("difficulty", "Medium"), "driver": driver, "acting": "" if driver == "Kevin" else driver, "car": one.get("car", "Buggy"), "wave": first - 1, "mode": mode}
        kinds = re.split(r"[\s,]+", one.get("bring", "WaterCannon Freezer GiantFan LightningTower").strip())
        for k in kinds:
            known(k, tables, "towers")
        state["picked"] = state["kinds"] = kinds
        job["state"] = state
        job["player"] = {**MANY[job["style"]], **job["player"]}
    elif first > 1:
        raise Wrong("the game's own robot starts with wave 1")
    if "film" in one:
        job["film"] = float(one["film"])
    if one.get("moments", "no").lower() in ("yes", "on"):
        job["moments"] = True
    if "seconds" in one:
        job["seconds"] = float(one["seconds"])
    if "fps" in one:
        fps = float(one["fps"])
        if fps <= 0:
            raise Wrong("fps must be above 0")
        job["fps"] = fps
    if "frames" in one:
        job["frames"] = check_frames(one["frames"])
    if "checksum" in one:
        ck = int(one["checksum"])
        if ck < 0:
            raise Wrong("checksum must be 0 or above")
        if ck > 0:
            job["checksum"] = ck
    if "reroll" in one:
        if one["reroll"].lower() not in ("on", "off"):
            raise Wrong(f"reroll can be on or off, not '{one['reroll']}'")
        job["player"]["reroll"] = one["reroll"].lower() == "on"
    if "loot" in one:
        lv = one["loot"].lower()
        if lv in ("off", "no", "none", "0"):
            job["no_loot"] = True
        elif lv not in ("on", "yes", "1"):
            raise Wrong(f"loot can be on or off, not '{one['loot']}'")
    if "thumbs" in one:
        tv = one["thumbs"].lower()
        if tv not in ("off", "no", "none", "0"):
            if tv not in ("normal", "good", "better", "clumsy", "clumsier", "on", "yes", "1"):
                raise Wrong(f"thumbs can be normal, good, clumsy, or off, not '{one['thumbs']}'")
            job["thumbs"] = "normal" if tv in ("on", "yes", "1") else tv
            if "-faketouches" not in job["switches"]:
                job["switches"] += " -faketouches"
    if one.get("flip_jumps", "no").lower() in ("yes", "on", "1"):
        job["flip_jumps"] = True
    return job


def read(path):
    """Everything in a file: its title, how many rounds, and one job for each variant."""
    return parse(Path(path).read_text(encoding="utf-8"), Path(path).stem, Path(path).parent)


def parse(text, title, beside=Path()):
    base, variants, sweeps, here = [], [], [], None
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if m := re.fullmatch(r"\[(.+)\]", line):
            here = []
            variants.append((m[1].strip(), here))
            continue
        key, colon, value = line.partition(":")
        if not colon:
            raise Wrong(f"line {no}: '{line}' has no colon")
        key, value = re.sub(r"\s+", " ", key.strip().lower()), value.strip()
        if key == "sweep":
            path, values = split(re.sub(r"^set\s+", "", value))
            sweeps.append((no, path, [v.strip() for v in values.split("|")]))
        else:
            (base if here is None else here).append((no, key, value))
    top = {k: v for _, k, v in base}
    title = top.get("name", title)
    out = []
    for name, own in variants or [("", [])]:
        for mix in itertools.product(*[[(no, p, v) for v in vs] for no, p, vs in sweeps]):
            # A variant's line takes the place of the same line above, except for those that can stand there many times.
            many = {"set", "tower", "merge", "weapon", "effect", "enemies", "f1", "upgrade", "knock", "drop", "item"}
            keys = {k for _, k, _ in own if k not in many and not re.match(r"(in |before |after |wave )", k)}
            lines = [x for x in base if x[1] not in keys] + own + [sweep(no, p, v) for no, p, v in mix]
            label = ", ".join([name] * bool(name) + [f"{p.split(' and ')[0].split('.', 1)[-1]} {v}" for _, p, v in mix]) or title
            out.append(build(lines, label, beside))
    return {"title": title, "rounds": int(top.get("rounds", 40)), "seed": int(top.get("seed", 1)), "jobs": out}


def sweep(no, path, value):
    return (no, "set", f"{path} = {value}") if "." in path else (no, path.lower(), value)
