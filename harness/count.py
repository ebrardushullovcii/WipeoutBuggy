"""The count of how hard the game is, the same for everybody who plays a part of it.

    python3 harness/count.py list                 the versions
    python3 harness/count.py play good            plays one version: 24 rounds on each of the eight maps, at 120 pictures a second
    python3 harness/count.py play good --rounds 48    fewer, for a trial. Rounds that are played are kept
    python3 harness/count.py show good hard ...   the numbers, also from result files of other machines
    python3 harness/count.py lost good hard ...   what the lost rounds die of, map by map

The seeds are fixed, so two machines play the same rounds. Results: harness/counts/<version>.jsonl, one line a round.
It needs all eight maps where the harness looks for them (HARNESS_MAPS, see docs/harness.md).
"""
import argparse, collections, csv, io, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MAPS = "Coast Redwater Dam Ship Corn Airport Ski Moon"
OUT = HERE / "counts"


def armor(scale):
    """Changes how many surfers in kitchen armor come in each wave. scale(list, wave, counts) gives the factor."""
    def change(folder):
        p = folder / "waves.csv"
        raw = p.read_text(encoding="utf-8-sig")
        rows = [r for r in csv.reader(io.StringIO(raw))]
        h = rows[0]
        m, w, e, c = h.index("Mode"), h.index("Wave"), h.index("Enemy"), h.index("Count")
        had = collections.Counter()
        for r in rows[1:]:
            if r and r[e] == "SurferKitchen":
                had[(r[m], int(r[w]))] += int(r[c])
        for r in rows[1:]:
            if r and r[e] == "SurferKitchen" and r[m] not in ("Off", "Playtest"):
                r[c] = str(max(1, round(int(r[c]) * scale(r[m], int(r[w]), had))))
        to = io.StringIO()
        csv.writer(to, lineterminator="\n").writerows(rows)
        p.write_text(to.getvalue(), encoding="utf-8")
    return change


def wave(number, enemy=None, scale=0.0):
    """Changes one wave on every list: scales the count of one kind (0 takes it out), or of everybody but the boss when no kind is given."""
    def change(folder):
        p = folder / "waves.csv"
        rows = [r for r in csv.reader(io.StringIO(p.read_text(encoding="utf-8-sig")))]
        h = rows[0]
        m, w, e, c = h.index("Mode"), h.index("Wave"), h.index("Enemy"), h.index("Count")
        out = [h]
        for r in rows[1:]:
            if r and r[m] not in ("Off", "Playtest") and int(r[w]) == number and (r[e] == enemy if enemy else r[e] not in ("MidBoss", "EndBoss")):
                n = round(int(r[c]) * scale)
                if n < 1:
                    continue
                r[c] = str(n)
            out.append(r)
        to = io.StringIO()
        csv.writer(to, lineterminator="\n").writerows(out)
        p.write_text(to.getvalue(), encoding="utf-8")
    return change


def rule(key, value):
    def change(folder):
        p = folder / "rules.csv"
        lines, found = p.read_text(encoding="utf-8-sig").split("\n"), 0
        for i, l in enumerate(lines):
            if l.startswith(key + ","):
                a = l.split(",", 2)
                a[1] = str(value)
                lines[i], found = ",".join(a), found + 1
        if found != 1:
            sys.exit(f"rules.csv has no row {key}")
        p.write_text("\n".join(lines), encoding="utf-8")
    return change


# name: (what it is, players, difficulty, the robot always drives into the crowd, changes to the tables)
VERSIONS = {
    "good": ("The good setup on medium, as the game is", "good", "Medium", 0, []),
    "average": ("An average player on medium", "average", "Medium", 0, []),
    "crowd": ("The good setup with a robot that always drives into the biggest crowd, like the owner does", "good", "Medium", 1, []),
    "hard": ("The good setup on hard", "good", "Hard", 0, []),
    "flush-rest": ("Royal Flush takes each boss only once in 120 seconds", "good", "Medium", 0, [rule("RoyalFlushRest", 120)]),
    "give-up": ("The last 40 of the last wave give up once no boss is left", "good", "Medium", 0, [rule("LastWaveGivesUp", 40)]),
    "reach": ("Surfers out of reach are brought back after 8 seconds", "good", "Medium", 0, [rule("OutOfReachSeconds", 8)]),
    "no-riders": ("Without the riders between the big crowds", "good", "Medium", 0, [rule("SurfOn", 0)]),
    "w16-no-boss": ("Wave 16 without its boss, the good setup", "good", "Medium", 0, [wave(16, "MidBoss")]),
    "w16-no-boss-average": ("Wave 16 without its boss, an average player", "average", "Medium", 0, [wave(16, "MidBoss")]),
    "w16-lighter": ("Wave 16 with seven of ten surfers and its boss, the good setup", "good", "Medium", 0, [wave(16, None, 0.7)]),
    "w16-lighter-average": ("Wave 16 with seven of ten surfers and its boss, an average player", "average", "Medium", 0, [wave(16, None, 0.7)]),
    "riders-half": ("Half as many riders, the good setup", "good", "Medium", 0, [rule("SurfPerSecond", 4), rule("SurfLimit", 28)]),
    "riders-half-average": ("Half as many riders, an average player", "average", "Medium", 0, [rule("SurfPerSecond", 4), rule("SurfLimit", 28)]),
    "crowd-xp": ("A quarter more XP for surfers beaten within 15 m of the car, the robot that drives into the crowd", "good", "Medium", 1, [rule("CloseKillXp", 0.25)]),
    "crowd-health": ("A tenth of a percent of car health back for each surfer beaten within 15 m, the robot that drives into the crowd", "good", "Medium", 1, [rule("CloseKillHealth", 0.001)]),
    "close-xp": ("A quarter more XP for surfers beaten within 15 m of the car, the good setup", "good", "Medium", 0, [rule("CloseKillXp", 0.25)]),
    "close-health": ("A tenth of a percent of car health back for each surfer beaten within 15 m, the good setup", "good", "Medium", 0, [rule("CloseKillHealth", 0.001)]),
    "riders-17": ("Riders from wave 17 on instead of 14, the good setup", "good", "Medium", 0, [rule("SurfFromWave", 17)]),
    "riders-17-average": ("Riders from wave 17 on instead of 14, an average player", "average", "Medium", 0, [rule("SurfFromWave", 17)]),
    "close-health-half": ("Half of that: a twentieth of a percent of car health back, the good setup", "good", "Medium", 0, [rule("CloseKillHealth", 0.0005)]),
    "armor-later": ("Kitchen armor comes two waves later, from wave 17 on", "good", "Medium", 0, [armor(lambda m, w, had: had[(m, w - 2)] / had[(m, w)] if w >= 17 and had[(m, w)] else 1)]),
    "armor-fewer": ("Six of ten surfers in kitchen armor in waves 17 to 22", "good", "Medium", 0, [armor(lambda m, w, had: 0.6 if 17 <= w <= 22 else 1)]),
    "armor-softer": ("Twice as much gets through kitchen armor without upgrades (ArmorLeast 0.4)", "good", "Medium", 0, [rule("ArmorLeast", 0.4)]),
}


def play(name, rounds):
    what, players, level, crowd, changes = VERSIONS[name]
    runs = Path(os.environ.get("HARNESS_RUNS", HERE / "runs"))
    data = runs / "count-data" / name
    shutil.rmtree(data, ignore_errors=True)
    shutil.copytree(REPO / "data", data, ignore=shutil.ignore_patterns("*.gz", "*.md"))
    for change in changes:
        change(data)
    env = {**os.environ, "MIX_MAPS": MAPS, "MIX_STEPS": "1", "MIX_CROWD": str(crowd)}
    print(f"{name}: {what}. {rounds} rounds, {level}", flush=True)
    r = subprocess.run([sys.executable, str(HERE / "harness.py"), "mixes", "--name", f"count-{name}", "--data", str(data), "--only", players, "--level", level, "--minutes", "600", "--check", str(rounds)], env=env)
    done = runs / "mixes" / f"count-{name}" / "exact.jsonl"
    if not done.exists():
        sys.exit(f"No results for {name}")
    OUT.mkdir(exist_ok=True)
    # Only what the count reads: with every mix and every tower a version would be two megabytes.
    keep = ("map", "seed", "n", "difficulty", "result", "won", "wave", "seconds", "tank", "kills", "repairs", "car_share", "tank_lost_by", "car_lost_by", "tank_half_seconds", "lost")
    with (OUT / f"{name}.jsonl").open("w", encoding="utf-8") as to:
        for l in done.read_text(encoding="utf-8").splitlines():
            if l.strip():
                row = json.loads(l)
                to.write(json.dumps({k: row[k] for k in ("broken", *keep) if k in row}, separators=(",", ":")) + "\n")
    print(f"Results: {OUT / (name + '.jsonl')}")
    return r.returncode


def show(names):
    maps = MAPS.split()
    print(f"{'version':<13}{'won':>11}  " + "".join(f"{m:>9}" for m in maps) + "   wave   lost by wave 16 / 17-22 / 23-29 / 30   last wave")
    for name in names:
        f = Path(name) if name.endswith(".jsonl") else OUT / f"{name}.jsonl"
        if not f.exists():
            print(f"{name:<13} not played yet")
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [r for r in rows if not r.get("broken")]
        by = {m: [r for r in rows if r["map"] == m] for m in maps}
        lost = [r["wave"] for r in rows if not r["won"]]
        last = sorted(r["lost"][-1][3] for r in rows if r["won"] and r.get("lost"))
        print(f"{f.stem:<13}{sum(r['won'] for r in rows):>4} of {len(rows):<4} " + "".join(f"{sum(r['won'] for r in by[m]):>4} of {len(by[m]):<2}" for m in maps)
              + f"  {sum(r['wave'] for r in rows) / max(len(rows), 1):5.1f}   {sum(w <= 16 for w in lost)} / {sum(17 <= w <= 22 for w in lost)} / {sum(23 <= w <= 29 for w in lost)} / {sum(w >= 30 for w in lost)}"
              + (f"   {last[len(last) // 2]:.0f} s" if last else ""))


def lost(names):
    """Where and of what the lost rounds die: one place or one enemy on a map needs a fix there, not a new number for everybody."""
    for name in names:
        f = Path(name) if name.endswith(".jsonl") else OUT / f"{name}.jsonl"
        if not f.exists():
            print(f"{name}: not played yet")
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [r for r in rows if not r.get("broken")]
        print(f"\n{f.stem}: what the lost rounds die of")
        for m in MAPS.split():
            mine = [r for r in rows if r["map"] == m]
            gone = [r for r in mine if not r["won"]]
            if not mine:
                continue
            ends = collections.Counter("tank" if "tank" in r["result"] else "car" if "car" in r["result"] else r["result"] for r in gone)
            by, car = collections.Counter(), collections.Counter()
            for r in gone:
                for k, v in (r.get("tank_lost_by") or {}).items():
                    by[k] += v
                for k, v in (r.get("car_lost_by") or {}).items():
                    car[k] += v
            share = lambda c: ", ".join(f"{k} {100 * v / max(sum(c.values()), 1):.0f}%" for k, v in c.most_common(3))
            # The wave that took the most off the tank in each lost round says where it tipped, which is often earlier than where it ended.
            worst = collections.Counter(max(range(len(r["lost"])), key=lambda i: r["lost"][i][0]) + 1 for r in gone if r.get("lost"))
            print(f"  {m:<9} lost {len(gone):>2} of {len(mine):<2}  " + " ".join(f"{k}: {v}" for k, v in ends.most_common()))
            if gone:
                print(f"            ended in waves {' '.join(str(w) for w in sorted(r['wave'] for r in gone))}")
                print(f"            the wave that cost the tank most: {', '.join(f'{w} ({n} times)' for w, n in sorted(worst.items()))}")
                print(f"            the tank lost to: {share(by)}")
                if ends.get("car"):
                    print(f"            the car lost to: {share(car)}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["list", "play", "show", "lost"])
    a.add_argument("names", nargs="*")
    a.add_argument("--rounds", type=int, default=192, help="all of them together: 192 is 24 on each map")
    o = a.parse_args()
    if o.what == "list":
        for n, v in VERSIONS.items():
            print(f"{n:<13}{v[0]}")
        return
    names = o.names or list(VERSIONS)
    wrong = [n for n in names if n not in VERSIONS and not (o.what in ("show", "lost") and n.endswith(".jsonl"))]
    if wrong:
        sys.exit(f"There is no version {', '.join(wrong)}. There are: {', '.join(VERSIONS)}")
    if o.what == "show":
        return show(names)
    if o.what == "lost":
        return lost(names)
    for n in names:
        play(n, o.rounds)
    show(names)


if __name__ == "__main__":
    main()
